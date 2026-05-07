from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from core.figures.renderers import (
    dbdia_runtime_issue_messages,
    has_required_sidecars,
    plantuml_runtime_issue_messages,
)
from core.shared.project_common import make_relative, read_json, writing_output_paths


def resolved_entry_from_spec(
    spec,
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    *,
    resolved_entry_cls,
    figure_spec_hash,
) -> Any:
    output_dir = workspace_root / config.get("build", {}).get("diagram_dir", "docs/images")
    output_path = output_dir / spec.output_name
    ready = output_path.exists() and has_required_sidecars(spec, workspace_root)
    if spec.renderer not in {"dbdia-er", "graphviz-dot", "plantuml"} and output_path.exists():
        ready = True
    return resolved_entry_cls(
        figure_no=spec.figure_no,
        caption=spec.caption,
        path=make_relative(output_path, workspace_root),
        output_path=output_path,
        renderer=spec.renderer,
        spec_hash=figure_spec_hash(spec, config, manifest, workspace_root),
        status="ready" if ready else "needs-render",
        source_kind="deterministic",
        ready=ready,
        spec=spec,
    )


def resolved_entry_from_ai(raw: dict[str, Any], *, resolved_entry_cls) -> Any:
    ready = bool(raw.get("ready"))
    blocking_reason = str(raw.get("blocking_reason", "") or "")
    is_builtin_override = bool(raw.get("builtin_override"))
    return resolved_entry_cls(
        figure_no=str(raw.get("figure_no") or ""),
        caption=str(raw.get("caption") or ""),
        path=str(raw.get("path") or ""),
        output_path=Path(raw["output_path"]),
        renderer=str(raw.get("renderer") or "ai-image"),
        spec_hash=str(raw.get("spec_hash") or ""),
        status="preserved-ai" if ready and is_builtin_override else ("ready-ai" if ready else "blocked-ai"),
        source_kind="ai-image",
        ready=ready,
        blocking_reason=blocking_reason,
        spec=None,
    )


def figure_spec_hash(
    spec,
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    *,
    function_structure_renderer_version: str,
    dbdia_er_renderer_version: str,
    use_case_renderer_version: str,
    architecture_renderer_version: str,
    plantuml_renderer_version: str,
    heading_l2_re,
    heading_l3_re,
    shorten_label,
    preferred_dbdia_font_name,
    extract_chapter5_modules,
) -> str:
    payload: dict[str, Any] = {
        "figure_no": spec.figure_no,
        "caption": spec.caption,
        "output_name": spec.output_name,
        "renderer": spec.renderer,
        "diagram_type": str(getattr(spec, "diagram_type", "") or ""),
    }
    reference_record = getattr(spec, "reference_record", None)
    if reference_record is not None:
        payload["reference_record"] = {
            "library_id": reference_record.library_id,
            "diagram_id": reference_record.diagram_id,
            "diagram_type": reference_record.diagram_type,
            "template_level": reference_record.template_level,
            "layout_family": reference_record.layout_family,
            "primary_export": reference_record.primary_export,
        }
    if spec.renderer == "pillow":
        chapter5_path = workspace_root / config.get("build", {}).get("input_dir", "polished_v3") / "05-系统实现.md"
        project_title = config.get("metadata", {}).get("title") or manifest.get("title", "系统功能结构图")
        payload["renderer_version"] = function_structure_renderer_version
        payload["project_title"] = project_title
        payload["modules"] = extract_chapter5_modules(chapter5_path, heading_l2_re, heading_l3_re, shorten_label) if chapter5_path.exists() else []
    elif spec.renderer == "dbdia-er":
        payload["renderer_version"] = dbdia_er_renderer_version
        payload["project_title"] = config.get("metadata", {}).get("title") or manifest.get("title", "系统图")
        payload["font_name"] = preferred_dbdia_font_name()
        payload["code"] = spec.code
        payload["render_options"] = spec.render_options
    elif spec.renderer == "use_case":
        payload["renderer_version"] = use_case_renderer_version
        payload["use_case_payload"] = json.loads(spec.code) if spec.code else {}
    elif spec.renderer == "pillow-architecture":
        payload["renderer_version"] = architecture_renderer_version
        payload["architecture_payload"] = json.loads(spec.code) if spec.code else {}
    elif spec.renderer == "plantuml":
        payload["renderer_version"] = plantuml_renderer_version
        payload["plantuml_code"] = spec.code
    elif spec.renderer == "graphviz-dot":
        payload["renderer_version"] = "v1-local-graphviz-dot-flowchart"
        payload["dot_code"] = spec.code
    elif spec.renderer == "static-image":
        source_path = spec.source_paths[0] if spec.source_paths else None
        payload["renderer_version"] = "v1-static-image-source-driven"
        payload["source_path"] = str(source_path.resolve()) if source_path else spec.code
        payload["source_sha1"] = hashlib.sha1(source_path.read_bytes()).hexdigest() if source_path and source_path.exists() else ""
    else:
        payload["code"] = spec.code
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(serialized.encode("utf-8")).hexdigest()[:16]


def can_adopt_existing_output(spec, output_path: Path) -> bool:
    if not output_path.exists():
        return False
    if spec.renderer in {"pillow", "use_case", "pillow-architecture", "dbdia-er", "graphviz-dot", "plantuml"}:
        return False
    if not spec.source_paths:
        return True
    output_mtime = output_path.stat().st_mtime
    for source_path in spec.source_paths:
        if source_path.exists() and source_path.stat().st_mtime > output_mtime:
            return False
    return True


def dbdia_runtime_issue_messages_wrapped(
    *,
    dbdia_source_root: Path,
    dbdia_antlr_runtime_jar: Path,
    graphviz_render_script: Path,
    graphviz_vendor_root: Path,
) -> list[str]:
    return dbdia_runtime_issue_messages(
        dbdia_source_root=dbdia_source_root,
        dbdia_antlr_runtime_jar=dbdia_antlr_runtime_jar,
        graphviz_render_script=graphviz_render_script,
        graphviz_vendor_root=graphviz_vendor_root,
    )


def plantuml_runtime_issue_messages_wrapped(*, plantuml_lib_dir: Path) -> list[str]:
    return plantuml_runtime_issue_messages(plantuml_lib_dir=plantuml_lib_dir)


def load_chapter5_packet_assets(workspace_root: Path) -> list[dict[str, Any]]:
    packet_path = workspace_root / "docs" / "writing" / "chapter_packets" / "05-系统实现.json"
    if not packet_path.exists():
        return []
    packet = read_json(packet_path)
    return list(packet.get("chapter_assets", []))


def load_project_profile(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    profile_path = writing_output_paths(config, workspace_root)["project_profile_json"]
    if not profile_path.exists():
        return {}
    return read_json(profile_path)


def iter_manifest_documents(manifest: dict[str, Any]) -> list[Path]:
    project_root = Path(manifest["project_root"]).resolve()
    seen: set[Path] = set()
    docs: list[Path] = []
    for bucket in ("design", "requirements", "writing_rules", "references"):
        for rel in manifest.get("document_paths", {}).get(bucket, []) or []:
            path = (project_root / rel).resolve()
            if path.exists() and path not in seen:
                seen.add(path)
                docs.append(path)
    return docs
