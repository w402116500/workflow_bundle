from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.shared.project_common import (
    CHAIN_LABELS,
    DEFAULT_PROJECT_TYPE,
    SEMANTIC_PROFILE_SCHEMA_VERSION,
    build_workspace_config,
    make_relative,
    read_text_safe,
    slugify_name,
    write_json,
    write_text,
)
from core.shared.semantic_profile import DEFAULT_SEMANTIC_PROFILE_JSON, semantic_profile_paths
from core.shared.sql_filters import sql_table_name_score
from core.runtime_state import append_workspace_execution_log, refresh_workspace_handoff, set_active_workspace, sync_workspace_workflow_assets


TEXT_SUFFIXES = {".md", ".txt", ".java", ".go", ".sol", ".js", ".ts", ".tsx", ".json", ".yaml", ".yml", ".sh", ".properties", ".xml", ".sql"}
IGNORED_PARTS = {"node_modules", ".git", "__pycache__", "word_output"}


def _read_small_text(path: Path) -> str:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return ""
    try:
        if path.stat().st_size > 256_000:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def _is_ignored(path: Path, project_root: Path) -> bool:
    try:
        rel = path.relative_to(project_root)
    except Exception:
        return False
    if any(part in IGNORED_PARTS for part in rel.parts):
        return True
    if any(part.startswith("unpacked_") for part in rel.parts):
        return True
    rel_str = str(rel).replace("\\", "/")
    if rel_str.startswith("workflow/fixtures/"):
        return True
    return False


def _score_chain_platform(project_root: Path) -> tuple[dict[str, int], list[str]]:
    scores = {"fisco": 0, "fabric": 0}
    reasons: list[str] = []
    for path in project_root.rglob("*"):
        if not path.is_file():
            continue
        if _is_ignored(path, project_root):
            continue
        text = _read_small_text(path)
        rel = path.relative_to(project_root)
        rel_str = str(rel).lower()

        if path.suffix.lower() == ".sol":
            scores["fisco"] += 4
            reasons.append(f"FISCO indicator: Solidity contract {rel}")
        if "fisco bcos" in text.lower() or "web3sdk" in text.lower() or "org.fisco" in text.lower():
            scores["fisco"] += 3
            reasons.append(f"FISCO indicator in {rel}")

        if "hyperledger fabric" in text.lower() or "fabric-samples" in text.lower():
            scores["fabric"] += 3
            reasons.append(f"Fabric indicator in {rel}")
        if "contractapi" in text.lower() or "peer chaincode" in text.lower() or "orderer" in text.lower():
            scores["fabric"] += 3
            reasons.append(f"Fabric indicator in {rel}")
        if "chaincode" in rel_str or rel.name.lower() == "network.sh":
            scores["fabric"] += 2
            reasons.append(f"Fabric path indicator: {rel}")
    return scores, reasons


def detect_project_capabilities(project_root: Path) -> dict[str, bool]:
    scores, _ = _score_chain_platform(project_root)
    return {
        "blockchain": (scores["fisco"] + scores["fabric"]) > 0,
    }


def detect_chain_platform(project_root: Path, requested: str) -> tuple[str, str, list[str]]:
    if requested in {"fisco", "fabric"}:
        return requested, "explicit", [f"chain platform fixed by user: {requested}"]

    scores, reasons = _score_chain_platform(project_root)
    if scores["fisco"] == 0 and scores["fabric"] == 0:
        return "", "none", ["no strong chain indicator found; treated as ordinary information system"]
    platform = "fisco" if scores["fisco"] >= scores["fabric"] else "fabric"
    confidence = "high" if abs(scores["fisco"] - scores["fabric"]) >= 3 else "medium"
    return platform, confidence, reasons


def _find_candidate_dirs(project_root: Path, names: list[str]) -> list[Path]:
    found: list[Path] = []
    for path in project_root.rglob("*"):
        if _is_ignored(path, project_root):
            continue
        if path.is_dir() and path.name.lower() in names:
            found.append(path)
    return sorted(found, key=lambda p: (len(p.parts), str(p)))


def _find_first_matching_file(project_root: Path, patterns: list[str]) -> Path | None:
    for pattern in patterns:
        matches = sorted(path for path in project_root.rglob(pattern) if not _is_ignored(path, project_root))
        if matches:
            return matches[0]
    return None


def _find_best_sql_file(project_root: Path) -> Path | None:
    candidates = sorted(path for path in project_root.rglob("*.sql") if not _is_ignored(path, project_root))
    if not candidates:
        return None
    scored: list[tuple[int, int, int, str, Path]] = []
    for path in candidates:
        name_bonus = 0
        lowered_name = path.name.lower()
        if lowered_name in {"init.sql", "schema.sql"}:
            name_bonus += 3
        if "quartz" in lowered_name:
            name_bonus -= 8
        try:
            size = path.stat().st_size
        except OSError:
            size = 0
        scored.append((sql_table_name_score(path), name_bonus, size, str(path), path))
    scored.sort(key=lambda item: (-item[0], -item[1], -item[2], item[3]))
    best = scored[0]
    if best[0] <= 0:
        return _find_first_matching_file(project_root, ["init.sql", "schema.sql", "*.sql"])
    return best[4]


def _iter_files(root: Path, project_root: Path, suffixes: set[str] | None = None, limit: int = 600):
    count = 0
    for path in sorted(root.rglob("*")):
        if count >= limit:
            break
        if not path.is_file() or _is_ignored(path, project_root):
            continue
        if suffixes is not None and path.suffix.lower() not in suffixes:
            continue
        count += 1
        yield path


def _has_file_with_suffix(root: Path, project_root: Path, suffixes: set[str]) -> bool:
    return any(True for _ in _iter_files(root, project_root, suffixes, limit=200))


def _has_text_under(root: Path, project_root: Path, suffixes: set[str], tokens: list[str]) -> bool:
    lowered_tokens = [token.lower() for token in tokens if token]
    if not lowered_tokens:
        return False
    for path in _iter_files(root, project_root, suffixes, limit=300):
        text = _read_small_text(path).lower()
        if any(token in text for token in lowered_tokens):
            return True
    return False


def _marker_candidate_dirs(project_root: Path) -> set[Path]:
    candidates: set[Path] = set()
    marker_names = {"package.json", "pom.xml", "build.gradle", "build.gradle.kts", "go.mod"}
    for path in project_root.rglob("*"):
        if not path.is_file() or _is_ignored(path, project_root):
            continue
        if path.name in marker_names:
            candidates.add(path.parent)
        if path.name.endswith("Controller.java"):
            for parent in path.parents:
                if parent == project_root.parent:
                    break
                if parent == project_root or (parent / "pom.xml").exists() or (parent / "build.gradle").exists():
                    candidates.add(parent)
                    break
    for candidate in _find_candidate_dirs(
        project_root,
        ["frontend", "web", "ui", "client", "backend", "server", "api", "app"],
    ):
        candidates.add(candidate)
    return {path for path in candidates if path.exists() and not _is_ignored(path, project_root)}


def _package_text(candidate: Path) -> str:
    package_file = candidate / "package.json"
    return _read_small_text(package_file).lower() if package_file.exists() else ""


def _score_frontend_candidate(candidate: Path, project_root: Path) -> int:
    name = candidate.name.lower()
    package_text = _package_text(candidate)
    score = 0
    if package_text:
        if any(token in package_text for token in ('"vue"', '"@vue/', "vue-router", "element-ui", "ant-design-vue")):
            score += 80
        elif any(token in package_text for token in ('"react"', '"next"', '"vite"', '"@angular/')):
            score += 70
        elif any(token in package_text for token in ("webpack", "axios", "babel", "eslint-plugin-vue")):
            score += 35
    if _has_file_with_suffix(candidate, project_root, {".vue"}):
        score += 35
    if _has_file_with_suffix(candidate, project_root, {".tsx", ".jsx"}):
        score += 20
    if any((candidate / rel).exists() for rel in ("src/main.js", "src/main.ts", "src/App.vue", "public/index.html")):
        score += 20
    if any(token in name for token in ("frontend", "web", "ui", "client", "vue", "react")):
        score += 18
    if (candidate / "pom.xml").exists() or (candidate / "go.mod").exists():
        score -= 70
    return score


def _score_backend_candidate(candidate: Path, project_root: Path) -> int:
    name = candidate.name.lower()
    package_text = _package_text(candidate)
    score = 0
    pom_text = _read_small_text(candidate / "pom.xml").lower() if (candidate / "pom.xml").exists() else ""
    gradle_text = ""
    for gradle_name in ("build.gradle", "build.gradle.kts"):
        gradle_file = candidate / gradle_name
        if gradle_file.exists():
            gradle_text += "\n" + _read_small_text(gradle_file).lower()
    if pom_text:
        score += 45
        if "spring-boot" in pom_text or "mybatis" in pom_text:
            score += 35
    if gradle_text:
        score += 35
        if "spring-boot" in gradle_text:
            score += 35
    if (candidate / "go.mod").exists():
        score += 35
        if _has_text_under(candidate, project_root, {".go"}, ["gin-gonic/gin", "gin.default()", "gin.new()"]):
            score += 35
    if _has_text_under(candidate, project_root, {".java"}, ["@SpringBootApplication", "@RestController", "@Controller"]):
        score += 45
    if any(True for _ in _iter_files(candidate, project_root, {".java"}, limit=300) if _.name.endswith("Controller.java")):
        score += 25
    if package_text and any(token in package_text for token in ('"express"', '"@nestjs/', '"koa"', '"fastify"')):
        score += 60
    elif package_text and _score_frontend_candidate(candidate, project_root) >= 60:
        score -= 90
    if _has_text_under(candidate, project_root, {".js", ".ts"}, ["express(", "koa(", "fastify(", "nestjs"]):
        score += 35
    if any(token in name for token in ("backend", "server", "java", "service")):
        score += 18
    elif name == "api":
        score += 8
    return score


def _select_best_candidate(project_root: Path, score_fn, *, minimum_score: int) -> Path | None:
    scored: list[tuple[int, int, str, Path]] = []
    for candidate in _marker_candidate_dirs(project_root):
        score = score_fn(candidate, project_root)
        if score < minimum_score:
            continue
        try:
            depth = len(candidate.relative_to(project_root).parts)
        except Exception:
            depth = len(candidate.parts)
        scored.append((score, -depth, str(candidate), candidate))
    if not scored:
        return None
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return scored[0][3]


def detect_source_paths(project_root: Path, chain_platform: str) -> dict[str, str]:
    frontend = _select_best_candidate(project_root, _score_frontend_candidate, minimum_score=45)
    backend = _select_best_candidate(project_root, _score_backend_candidate, minimum_score=35)
    chain_path = None

    if chain_platform == "fisco":
        for candidate in _find_candidate_dirs(project_root, ["contracts", "contract"]):
            if list(candidate.rglob("*.sol")):
                chain_path = candidate
                break
        if chain_path is None:
            sol_file = _find_first_matching_file(project_root, ["*.sol"])
            chain_path = sol_file.parent if sol_file else None
    elif chain_platform == "fabric":
        for candidate in _find_candidate_dirs(project_root, ["chaincode", "chaincodes"]):
            if list(candidate.rglob("*.go")) or list(candidate.rglob("*.js")):
                chain_path = candidate
                break
        if chain_path is None:
            go_file = _find_first_matching_file(project_root, ["*chaincode*.go", "*.go"])
            if go_file and "contractapi" in _read_small_text(go_file).lower():
                chain_path = go_file.parent

    database = _find_best_sql_file(project_root)
    ops_doc = project_root / "README.md" if (project_root / "README.md").exists() else _find_first_matching_file(
        project_root,
        [
            "network.sh",
            "docker-compose.yml",
            "docker-compose.yaml",
            "project-start.sh",
            "*部署说明*.md",
            "*启动脚本说明*.md",
        ],
    )
    overview_docs = sorted((project_root / "docs").glob("*.md")) if (project_root / "docs").exists() else []
    if not overview_docs:
        overview_docs = sorted(
            path
            for path in project_root.glob("*.md")
            if path.name not in {"AGENTS.md", "README.md"} and "测试" not in path.name
        )

    source_paths = {
        "frontend": make_relative(frontend, project_root) if frontend else "",
        "backend": make_relative(backend, project_root) if backend else "",
        "database": make_relative(database, project_root) if database else "",
        "contracts": "",
        "chaincode": "",
        "ops_docs": make_relative(ops_doc, project_root) if ops_doc else "",
        "overview_docs": "docs" if overview_docs else (make_relative(project_root / "README.md", project_root) if (project_root / "README.md").exists() else ""),
    }
    if chain_platform == "fisco":
        source_paths["contracts"] = make_relative(chain_path, project_root) if chain_path else ""
    elif chain_platform == "fabric":
        source_paths["chaincode"] = make_relative(chain_path, project_root) if chain_path else ""
    return source_paths


def detect_document_paths(project_root: Path) -> dict[str, list[str]]:
    docs: list[Path] = []
    if (project_root / "docs").exists():
        docs.extend(sorted((project_root / "docs").rglob("*.md")))
    if (project_root / "README.md").exists():
        docs.append(project_root / "README.md")
    docs.extend(
        sorted(
            path
            for path in project_root.glob("*.md")
            if path.name not in {"AGENTS.md", "README.md"}
        )
    )

    rel_docs = list(dict.fromkeys(make_relative(path, project_root) for path in docs))
    requirements = [p for p in rel_docs if re.search(r"requirement|需求|任务书|功能模块|规划", p, re.IGNORECASE)]
    design = [p for p in rel_docs if re.search(r"design|架构|计划|方案|设计|接口|数据库|链码|部署说明|启动脚本说明|总体项目文档", p, re.IGNORECASE)]
    references = [p for p in rel_docs if re.search(r"reference|文献|研究现状", p, re.IGNORECASE)]
    writing_rules = [p for p in rel_docs if re.search(r"writing|论文|guide|规范|任务书", p, re.IGNORECASE)]

    if not requirements and rel_docs:
        requirements = rel_docs[:1]
    if not design and len(rel_docs) > 1:
        design = rel_docs[1:3]

    return {
        "requirements": requirements,
        "design": design,
        "references": references,
        "writing_rules": writing_rules,
    }


def detect_stack(project_root: Path, source_paths: dict[str, str], chain_platform: str) -> dict[str, str]:
    frontend_framework = "unknown"
    backend_framework = "unknown"
    database_kind = "unknown"
    chain_sdk = ""

    frontend_dir = project_root / source_paths["frontend"] if source_paths.get("frontend") else None
    if frontend_dir and frontend_dir.exists():
        if list(frontend_dir.rglob("*.vue")):
            frontend_framework = "vue"
        elif list(frontend_dir.rglob("*.tsx")) or list(frontend_dir.rglob("*.jsx")):
            frontend_framework = "react"

    backend_dir = project_root / source_paths["backend"] if source_paths.get("backend") else None
    if backend_dir and backend_dir.exists():
        go_text = "\n".join(_read_small_text(p) for p in backend_dir.rglob("*.go"))
        java_text = "\n".join(_read_small_text(p) for p in backend_dir.rglob("*.java"))
        if "@springbootapplication" in java_text.lower() or "@restcontroller" in java_text.lower():
            backend_framework = "spring-boot"
        elif "github.com/gin-gonic/gin" in go_text.lower() or "gin.default()" in go_text.lower() or "gin.new()" in go_text.lower():
            backend_framework = "gin"
        elif "express(" in java_text.lower():
            backend_framework = "express"

    database_file = project_root / source_paths["database"] if source_paths.get("database") else None
    if database_file and database_file.exists():
        sql_text = _read_small_text(database_file).lower()
        if "innodb" in sql_text or "mysql" in sql_text:
            database_kind = "mysql"
        elif "postgres" in sql_text:
            database_kind = "postgresql"
        else:
            database_kind = "sql"

    if chain_platform == "fisco":
        chain_sdk = "fisco-java-sdk" if backend_dir and "fisco" in "\n".join(_read_small_text(p) for p in backend_dir.rglob("*.java")).lower() else "fisco-bcos"
    elif chain_platform == "fabric":
        chain_sdk = "fabric-contract-api" if source_paths.get("chaincode") else "hyperledger-fabric"

    return {
        "frontend_framework": frontend_framework,
        "backend_framework": backend_framework,
        "database_kind": database_kind,
        "chain_sdk": chain_sdk,
    }


def _collect_missing_inputs(
    source_paths: dict[str, str],
    document_paths: dict[str, list[str]],
    chain_platform: str,
    project_capabilities: dict[str, bool],
) -> list[str]:
    missing: list[str] = []
    required_sources = ["frontend", "backend", "database", "ops_docs"]
    if project_capabilities.get("blockchain"):
        required_sources.append("contracts" if chain_platform == "fisco" else "chaincode")
    for key in required_sources:
        if not source_paths.get(key):
            missing.append(f"missing source path: {key}")
    if project_capabilities.get("blockchain"):
        blockchain_path = source_paths.get("contracts") or source_paths.get("chaincode")
        if not blockchain_path:
            missing.append("blockchain capability detected but no contract/chaincode source path resolved")
    for key in ["requirements", "design"]:
        if not document_paths.get(key):
            missing.append(f"missing document category: {key}")
    return missing


def _render_intake_report(title: str, project_root: Path, workspace_root: Path, chain_platform: str, confidence: str, reasons: list[str], source_paths: dict[str, str], doc_paths: dict[str, list[str]], stack: dict[str, str], missing: list[str]) -> str:
    lines = [
        f"# Intake Report",
        "",
        f"- title: {title}",
        f"- project_root: {project_root}",
        f"- workspace_root: {workspace_root}",
        f"- chain_platform: {chain_platform}",
        f"- detection_confidence: {confidence}",
        "",
        "## Detection Reasons",
    ]
    lines.extend([f"- {reason}" for reason in reasons] or ["- no detection reason captured"])
    lines.extend(["", "## Source Paths"])
    lines.extend([f"- {key}: `{value or 'MISSING'}`" for key, value in source_paths.items()])
    lines.extend(["", "## Document Paths"])
    for key, values in doc_paths.items():
        lines.append(f"- {key}:")
        if values:
            lines.extend([f"  - `{value}`" for value in values])
        else:
            lines.append("  - `MISSING`")
    lines.extend(["", "## Detected Stack"])
    lines.extend([f"- {key}: `{value}`" for key, value in stack.items()])
    lines.extend(["", "## Missing Inputs"])
    lines.extend([f"- {item}" for item in missing] or ["- none"])
    return "\n".join(lines) + "\n"


def _initial_semantic_profile(title: str, discipline: str | None, chain_platform: str) -> dict[str, Any]:
    return {
        "schema_version": SEMANTIC_PROFILE_SCHEMA_VERSION,
        "domain": {
            "key": "",
            "label": "",
            "base_profile": "general_system",
            "notes": "按当前项目填写，例如 online_exam / 在线考试系统；未填写时工作流只做中性推断。",
        },
        "roles": [],
        "modules": [],
        "entities": {},
        "fields": {},
        "relationships": [],
        "preferred_resources": [],
        "figures": {
            "forbidden_terms": [],
            "semantic_labels": {},
        },
        "writing": {
            "core_flows": [],
        },
        "metadata": {
            "title": title,
            "discipline": discipline or "计算机类",
            "chain_platform": chain_platform,
            "owner": "workspace",
        },
    }


def _render_semantic_profile_md(profile_json_rel: str) -> str:
    return "\n".join(
        [
            "# Semantic Profile",
            "",
            "本文件说明当前工作区的语义配置。领域词、实体名、字段名、关系名、角色、模块和生图禁词都应写入工作区配置，不应改 workflow_bundle 核心代码。",
            "",
            f"- JSON 配置：`{profile_json_rel}`",
            "- `domain`：项目族与论文领域名称。",
            "- `roles`：论文用例图、需求分析和写作章节使用的角色。",
            "- `modules`：第 3、5、6 章的功能模块与子功能。",
            "- `entities` / `fields` / `relationships`：E-R 图和 AI 生图使用的实体、字段、关系中文标签。",
            "- `figures.forbidden_terms`：AI 生图必须排除的外域旧项目词。",
            "- `figures.semantic_labels`：按图号补充允许出现的中文短标签。",
            "",
        ]
    )


def run_intake(project_root: Path, title: str, out_dir: Path, discipline: str | None = None, chain: str = "auto") -> dict[str, Any]:
    project_root = project_root.resolve()
    workspace_root = out_dir.resolve()
    chain_platform, confidence, reasons = detect_chain_platform(project_root, chain)
    project_capabilities = detect_project_capabilities(project_root)
    source_paths = detect_source_paths(project_root, chain_platform)
    document_paths = detect_document_paths(project_root)
    stack = detect_stack(project_root, source_paths, chain_platform)
    missing_inputs = _collect_missing_inputs(source_paths, document_paths, chain_platform, project_capabilities)

    workspace_root.mkdir(parents=True, exist_ok=True)
    for rel in [
        "workflow/configs",
        "workflow/skills/academic-paper-crafter",
        "workflow/skills/thesis-workflow-resume",
        "workflow/skills/thesis-workflow-orchestrator",
        "workflow/skills/paper-research-agent",
        "workflow/skills/paper-reader",
        "docs/materials",
        "docs/workflow",
        "docs/tasks",
        "docs/writing/chapter_packets",
        "docs/writing/chapter_briefs",
        "docs/writing/review",
        "docs/writing/research",
        "docs/images",
        "polished_v3",
        "word_output",
    ]:
        (workspace_root / rel).mkdir(parents=True, exist_ok=True)

    manifest = {
        "project_id": slugify_name(title),
        "title": title,
        "discipline": discipline or "计算机类",
        "project_type": DEFAULT_PROJECT_TYPE,
        "project_root": str(project_root),
        "chain_platform": chain_platform,
        "detection_confidence": confidence,
        "source_of_truth": {
            "thesis": "polished_v3",
            "evidence_docs": "docs/materials",
            "evidence_code": str(project_root),
            "generated_output": "word_output",
        },
        "source_paths": source_paths,
        "document_paths": document_paths,
        "project_capabilities": project_capabilities,
        "detected_stack": stack,
        "missing_inputs": missing_inputs,
    }
    config = build_workspace_config(project_root, title, workspace_root, chain_platform, discipline)

    manifest_path = workspace_root / "workflow" / "configs" / "project_manifest.json"
    config_path = workspace_root / "workflow" / "configs" / "workspace.json"
    report_path = workspace_root / "docs" / "materials" / "intake_report.md"
    write_json(manifest_path, manifest)
    write_json(config_path, config)
    semantic_paths = semantic_profile_paths(config, workspace_root)
    if not semantic_paths["profile_json"].exists():
        write_json(semantic_paths["profile_json"], _initial_semantic_profile(title, discipline, chain_platform))
    if not semantic_paths["profile_md"].exists():
        try:
            profile_json_rel = make_relative(semantic_paths["profile_json"], workspace_root)
        except Exception:
            profile_json_rel = DEFAULT_SEMANTIC_PROFILE_JSON
        write_text(semantic_paths["profile_md"], _render_semantic_profile_md(profile_json_rel))
    sync_result = sync_workspace_workflow_assets(config_path)
    write_text(
        report_path,
        _render_intake_report(title, project_root, workspace_root, chain_platform, confidence, reasons, source_paths, document_paths, stack, missing_inputs),
    )
    set_active_workspace(config_path)
    refresh_workspace_handoff(config_path, trigger="intake", command="intake")
    append_workspace_execution_log(
        config_path,
        "intake",
        {
            "workspace_root": str(workspace_root),
            "project_root": str(project_root),
            "title": title,
            "chain_platform": chain_platform,
            "workflow_assets_state_json": sync_result["workflow_assets_state_json"],
            "bundle_signature": sync_result["bundle_signature"],
        },
    )

    return {
        "workspace_root": workspace_root,
        "config_path": config_path,
        "manifest_path": manifest_path,
        "report_path": report_path,
        "chain_platform": chain_platform,
    }
