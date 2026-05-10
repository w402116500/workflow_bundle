from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.shared.project_common import SEMANTIC_PROFILE_SCHEMA_VERSION, read_text_safe
from core.shared.semantic_profile import (
    empty_semantic_profile,
    load_semantic_profile,
    normalize_semantic_key,
    semantic_entity_label,
    semantic_profile_is_configured,
)


SQL_TECHNICAL_TABLES = {
    "hibernate_sequence",
    "flyway_schema_history",
    "qrtz_blob_triggers",
    "qrtz_calendars",
    "qrtz_cron_triggers",
    "qrtz_fired_triggers",
    "qrtz_job_details",
    "qrtz_locks",
    "qrtz_paused_trigger_grps",
    "qrtz_scheduler_state",
    "qrtz_simple_triggers",
    "qrtz_simprop_triggers",
    "qrtz_triggers",
}


def _compact_label(text: Any, fallback: str = "") -> str:
    label = str(text or "").strip()
    label = re.sub(r"[`\"'（）()【】\[\]{}]", "", label)
    label = re.split(r"[，,；;。.!！?？:：、]", label, maxsplit=1)[0]
    label = re.sub(r"[^\w\u4e00-\u9fff]+", "", label, flags=re.UNICODE)
    label = re.sub(r"\s+", "", label)
    label = re.sub(r"(数据表|信息表|关系表|明细表|表)$", "", label)
    if not label:
        return fallback
    if len(label) > 12:
        return fallback
    if label in {"主键", "外键"}:
        return fallback
    if re.search(r"(?i)id$", label):
        return fallback
    if "主键" in label and len(label) > 4:
        return fallback
    if any(token in label for token in ("当前", "对应", "可以用于", "连在一起", "比如")):
        return fallback
    return label


def _has_filled_semantic_profile(profile: dict[str, Any] | None) -> bool:
    if not isinstance(profile, dict):
        return False
    domain = profile.get("domain") if isinstance(profile.get("domain"), dict) else {}
    if str(domain.get("key") or "").strip() or str(domain.get("label") or "").strip():
        return True
    if profile.get("entities") or profile.get("roles") or profile.get("modules") or profile.get("relationships"):
        return True
    figures = profile.get("figures") if isinstance(profile.get("figures"), dict) else {}
    writing = profile.get("writing") if isinstance(profile.get("writing"), dict) else {}
    return bool(figures.get("semantic_labels") or figures.get("forbidden_terms") or writing.get("core_flows"))


def _fallback_cn_label(identifier: str) -> str:
    key = normalize_semantic_key(identifier)
    if not key:
        return ""
    parts = [part for part in key.split("_") if part]
    if not parts:
        return key
    return "".join(part.title() for part in parts)


def _extract_sql_comment(text: str) -> str:
    match = re.search(r"COMMENT\s+['\"](.+?)['\"]", text, flags=re.IGNORECASE)
    return match.group(1).strip() if match else ""


def _split_sql_columns(body: str) -> list[str]:
    columns: list[str] = []
    current: list[str] = []
    depth = 0
    quote = ""
    for char in body:
        if quote:
            current.append(char)
            if char == quote:
                quote = ""
            continue
        if char in {"'", '"', "`"}:
            quote = char
            current.append(char)
            continue
        if char == "(":
            depth += 1
        elif char == ")" and depth > 0:
            depth -= 1
        if char == "," and depth == 0:
            columns.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    if current:
        columns.append("".join(current).strip())
    return columns


def _parse_sql_entities(database_file: Path | None) -> dict[str, dict[str, Any]]:
    if database_file is None or not database_file.exists() or database_file.is_dir():
        return {}
    text = read_text_safe(database_file)
    entities: dict[str, dict[str, Any]] = {}
    table_re = re.compile(
        r"CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+`?([A-Za-z0-9_]+)`?\s*\((.*?)\)\s*(.*?);",
        flags=re.IGNORECASE | re.DOTALL,
    )
    for match in table_re.finditer(text):
        table = normalize_semantic_key(match.group(1))
        if not table or table in SQL_TECHNICAL_TABLES:
            continue
        table_tail = match.group(3) or ""
        table_label = _compact_label(_extract_sql_comment(table_tail), "")
        columns: list[dict[str, Any]] = []
        primary_keys = set(re.findall(r"PRIMARY\s+KEY\s*\(([^)]+)\)", match.group(2), flags=re.IGNORECASE))
        primary_text = ",".join(primary_keys).replace("`", "")
        for raw_column in _split_sql_columns(match.group(2)):
            stripped = raw_column.strip()
            if not stripped or stripped.upper().startswith(("PRIMARY ", "KEY ", "UNIQUE ", "INDEX ", "CONSTRAINT ", "FOREIGN ")):
                continue
            column_match = re.match(r"`?([A-Za-z0-9_]+)`?\s+(.+)", stripped, flags=re.DOTALL)
            if not column_match:
                continue
            column_name = normalize_semantic_key(column_match.group(1))
            if not column_name:
                continue
            column_tail = column_match.group(2) or ""
            columns.append(
                {
                    "name": column_name,
                    "label": _compact_label(_extract_sql_comment(column_tail), ""),
                    "is_primary": "primary key" in column_tail.lower() or column_name in primary_text,
                }
            )
        entities[table] = {
            "key": table,
            "label": table_label or _fallback_cn_label(table),
            "columns": columns[:8],
            "priority": len(entities) + 10,
            "source": "sql",
        }
    return entities


def _resource_from_api(api_item: str) -> str:
    raw = str(api_item or "").strip()
    match = re.search(r"/api/([A-Za-z0-9_\-]+)", raw)
    if match:
        return normalize_semantic_key(match.group(1))
    parts = re.findall(r"[A-Za-z0-9_]+", raw)
    return normalize_semantic_key(parts[-1] if parts else raw)


def _merge_entity(entities: dict[str, dict[str, Any]], key: str, *, source: str, label: str = "") -> None:
    key = normalize_semantic_key(key)
    if not key or key in SQL_TECHNICAL_TABLES:
        return
    current = entities.setdefault(
        key,
        {
            "key": key,
            "label": label or _fallback_cn_label(key),
            "columns": [],
            "priority": len(entities) + 50,
            "source": source,
        },
    )
    if label and not current.get("label"):
        current["label"] = label
    if source not in str(current.get("source") or ""):
        current["source"] = f"{current.get('source') or source},{source}".strip(",")


def _extract_domain_label(title: str) -> str:
    compact = re.sub(r"\s+", "", str(title or "").strip())
    compact = re.sub(r"(设计与实现|系统设计与实现|的设计与实现|平台设计与实现)$", "", compact)
    return compact or "通用信息系统"


def _module_from_label(label: str, index: int) -> dict[str, Any]:
    clean = _compact_label(label, "") or str(label or "").strip() or f"功能模块{index}"
    return {
        "key": normalize_semantic_key(clean) or f"module_{index}",
        "label": clean,
        "sections": ["business_flows", "api_interfaces", "database_design"],
        "subfunctions": [
            {"label": f"{clean}信息维护", "keywords": [clean]},
            {"label": f"{clean}流程处理", "keywords": [clean]},
        ],
    }


def _default_modules_from_entities(entities: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    labels = [str(item.get("label") or item.get("key") or "").strip() for item in entities.values()]
    modules: list[dict[str, Any]] = []
    for index, label in enumerate(labels[:5], start=1):
        modules.append(_module_from_label(label, index))
    return modules


def _relationship_candidates(entities: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    relationships: list[dict[str, str]] = []
    entity_keys = set(entities)
    for key, record in entities.items():
        for column in record.get("columns", []):
            name = normalize_semantic_key(column.get("name"))
            if not name.endswith("_id") or name == "id":
                continue
            target = name[:-3]
            if target in entity_keys and target != key:
                relationships.append({"from": target, "to": key, "label": "关联"})
    return relationships[:12]


def build_semantic_profile_draft(
    manifest: dict[str, Any],
    section_inputs: dict[str, Any],
    semantic_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    profile = semantic_profile if isinstance(semantic_profile, dict) else empty_semantic_profile()
    entities = _parse_sql_entities(section_inputs.get("database_file"))
    for table in section_inputs.get("tables") or []:
        _merge_entity(entities, table, source="database")
    for api_item in section_inputs.get("api_items") or []:
        _merge_entity(entities, _resource_from_api(api_item), source="api")
    for page_name in section_inputs.get("page_names") or []:
        _merge_entity(entities, page_name, source="frontend")

    existing_entities = profile.get("entities") if isinstance(profile.get("entities"), dict) else {}
    for key, value in existing_entities.items():
        if isinstance(value, dict):
            merged = dict(entities.get(key, {}))
            merged.update(value)
            entities[key] = merged
        elif isinstance(value, str):
            _merge_entity(entities, key, source="existing", label=value)

    title = str(manifest.get("title") or "").strip()
    domain = profile.get("domain") if isinstance(profile.get("domain"), dict) else {}
    if not domain or not (domain.get("key") or domain.get("label")):
        domain = {
            "key": "general_system",
            "label": _extract_domain_label(title),
            "base_profile": "general_system",
            "source": "workspace-draft",
        }

    roles = list(profile.get("roles") or [])
    if not roles:
        roles = list(section_inputs.get("normalized_roles") or [])
    if not roles:
        roles = ["用户", "管理员"]

    modules = list(profile.get("modules") or [])
    if not modules:
        modules = _default_modules_from_entities(entities)
    if not modules:
        modules = [
            _module_from_label("用户与权限管理", 1),
            _module_from_label("核心业务处理", 2),
            _module_from_label("查询统计与反馈", 3),
        ]

    semantic_labels: dict[str, list[str]] = {}
    entity_labels = [
        semantic_entity_label({"entities": entities}, key, str(record.get("label") or key))
        for key, record in entities.items()
    ]
    function_labels = []
    for module in modules:
        function_labels.append(str(module.get("label") or "").strip())
        for subfunction in module.get("subfunctions") or []:
            if isinstance(subfunction, dict):
                function_labels.append(str(subfunction.get("label") or "").strip())
            else:
                function_labels.append(str(subfunction or "").strip())
    semantic_labels["4.2"] = [label for label in entity_labels if label][:40]
    semantic_labels["5.1"] = [label for label in function_labels if label][:60]

    flows = [
        str(item).strip()
        for item in section_inputs.get("flows") or []
        if str(item).strip()
        and len(str(item).strip()) <= 32
        and not str(item).strip().startswith("-")
        and ":" not in str(item).strip()
    ]
    return {
        "schema_version": SEMANTIC_PROFILE_SCHEMA_VERSION,
        "domain": domain,
        "roles": roles[:20],
        "modules": modules[:8],
        "entities": entities,
        "fields": profile.get("fields") if isinstance(profile.get("fields"), dict) else {},
        "relationships": profile.get("relationships") or _relationship_candidates(entities),
        "preferred_resources": list(entities)[:12],
        "figures": {
            **(profile.get("figures") if isinstance(profile.get("figures"), dict) else {}),
            "semantic_labels": semantic_labels,
            "forbidden_terms": (profile.get("figures") or {}).get("forbidden_terms", []) if isinstance(profile.get("figures"), dict) else [],
        },
        "writing": {
            **(profile.get("writing") if isinstance(profile.get("writing"), dict) else {}),
            "core_flows": flows[:6],
        },
        "metadata": {
            **(profile.get("metadata") if isinstance(profile.get("metadata"), dict) else {}),
            "title": title,
            "owner": "workspace",
            "source": "extract",
            "review_status": "pending_review",
            "review_required": True,
            "review_reason": "semantic profile was generated from extracted project evidence and should be reviewed before formal writing/figure decisions",
        },
    }


def update_semantic_profile_if_needed(
    config: dict[str, Any],
    workspace_root: Path,
    manifest: dict[str, Any],
    section_inputs: dict[str, Any],
    *,
    write_json,
    write_text,
) -> dict[str, Any]:
    profile = load_semantic_profile(config, workspace_root)
    paths = {
        "semantic_profile_json": Path(profile.get("metadata", {}).get("source_path") or workspace_root / "docs/writing/semantic_profile.json"),
        "semantic_profile_md": Path(profile.get("metadata", {}).get("profile_md") or workspace_root / "docs/writing/semantic_profile.md"),
    }
    if semantic_profile_is_configured(profile) and _has_filled_semantic_profile(profile):
        return {**paths, "changed": False, "review_required": False}

    draft = build_semantic_profile_draft(manifest, section_inputs, profile)
    write_json(paths["semantic_profile_json"], draft)
    write_text(
        paths["semantic_profile_md"],
        "\n".join(
            [
                "# Semantic Profile",
                "",
                "本文件由 extract 阶段基于当前项目证据生成，是工作区专属配置。",
                "后续如需调整领域词、实体名、字段名、关系名、角色、模块或生图禁词，请修改同目录 JSON，不要修改 workflow_bundle 核心代码。",
                "",
                f"- JSON: `{paths['semantic_profile_json'].name}`",
                f"- domain: {draft.get('domain', {}).get('label', '')}",
                f"- roles: {'、'.join(draft.get('roles', []))}",
                f"- entities: {len(draft.get('entities', {}))}",
                f"- modules: {len(draft.get('modules', []))}",
                "- review_status: pending_review",
                "- next: review `semantic_profile.json`, adjust project/domain vocabulary if needed, then clear the workflow review gate.",
                "",
            ]
        ),
    )
    return {**paths, "changed": True, "review_required": True}
