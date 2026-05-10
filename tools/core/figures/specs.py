from __future__ import annotations

from pathlib import Path
from typing import Any

from core.shared.project_common import material_output_paths, read_json, read_text_safe
from core.shared.semantic_profile import (
    load_semantic_profile,
    semantic_builtin_domain_packs_enabled,
    semantic_entity_columns,
    semantic_entity_label,
    semantic_field_label,
    semantic_preferred_resources,
    semantic_relationship_label,
    semantic_resource_alias,
    semantic_resource_priority,
)
from core.figures.semantic_compatibility_packs import (
    ER_EXACT_LABELS,
    ER_TOKEN_LABELS,
    FRONTEND_API_ER_PREFERRED_RESOURCES,
    FRONTEND_API_RESOURCE_ALIASES,
    FRONTEND_API_RESOURCE_COLUMNS,
    FRONTEND_API_RESOURCE_PRIORITY,
    compatibility_er_relationship_label,
)

ER_TECHNICAL_TABLE_NAMES = frozenset(
    {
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
)


def _figure_no_slug(figure_no: str) -> str:
    import re

    return re.sub(r"[^0-9A-Za-z]+", "-", str(figure_no)).strip("-").lower() or "figure"


def _resolve_workspace_path(workspace_root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    return candidate.resolve() if candidate.is_absolute() else (workspace_root / candidate).resolve()


def _default_er_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-er-diagram.png"


def _default_plantuml_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-plantuml.png"


def _default_static_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-static.png"


def _contains_cjk(text: str) -> bool:
    import re

    return bool(re.search(r"[\u4e00-\u9fff]", str(text or "")))


def _extract_sql_comment(text: str) -> str:
    import re

    match = re.search(r"COMMENT\s*=?\s*(['\"])", text, flags=re.IGNORECASE)
    if not match:
        return ""
    quote = match.group(1)
    chars: list[str] = []
    index = match.end()
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text) and text[index + 1] == quote:
            chars.append(quote)
            index += 2
            continue
        if char == quote:
            if index + 1 < len(text) and text[index + 1] == quote:
                chars.append(quote)
                index += 2
                continue
            break
        chars.append(char)
        index += 1
    return "".join(chars).strip()


def _compact_chinese_label(text: str) -> str:
    import re

    label = str(text or "").strip()
    label = re.sub(r"[`\"'（）()【】\[\]{}]", "", label)
    label = re.split(r"[，,；;。.!！?？:：、]", label, maxsplit=1)[0]
    label = re.sub(r"[^\w\u4e00-\u9fff]+", "", label, flags=re.UNICODE)
    label = re.sub(r"\s+", "", label)
    label = re.sub(r"(数据表|信息表|关系表|明细表|表)$", "", label)
    if len(label) > 12:
        return ""
    if label in {"主键", "外键"}:
        return ""
    if re.search(r"(?i)id$", label):
        return ""
    if "主键" in label and len(label) > 4:
        return ""
    if any(token in label for token in ("当前", "对应", "可以用于", "连在一起", "比如")):
        return ""
    return label


def _identifier_parts(text: str) -> list[str]:
    import re

    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(text or "").strip())
    return [part.lower() for part in re.findall(r"[A-Za-z0-9]+", raw) if part]


def _translate_identifier_label(
    text: str,
    fallback: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    entity: str = "",
    enable_builtin_domain_packs: bool = True,
) -> str:
    raw = str(text or "").strip()
    if not raw:
        return fallback
    profile_label = semantic_field_label(semantic_profile, raw, "", entity=entity) if entity else ""
    if not profile_label:
        profile_label = semantic_entity_label(semantic_profile, raw, "")
    if profile_label:
        return _compact_chinese_label(profile_label) or profile_label
    if _contains_cjk(raw):
        return _compact_chinese_label(raw) or fallback
    if not enable_builtin_domain_packs:
        return fallback
    exact = ER_EXACT_LABELS.get(raw.lower())
    if exact:
        return exact
    parts = _identifier_parts(raw)
    labels: list[str] = []
    unknown = False
    for part in parts:
        label = ER_TOKEN_LABELS.get(part)
        if label:
            labels.append(label)
        elif part.isdigit():
            labels.append(part)
        else:
            unknown = True
    if labels and not unknown:
        return "".join(labels)
    return fallback


def _unique_chinese_label(
    text: str,
    fallback: str,
    used: set[str],
    preferred: str = "",
    semantic_profile: dict[str, Any] | None = None,
    *,
    entity: str = "",
    enable_builtin_domain_packs: bool = True,
) -> str:
    base = _compact_chinese_label(preferred) if preferred and _contains_cjk(preferred) else ""
    if not base:
        base = _translate_identifier_label(
            text,
            fallback,
            semantic_profile,
            entity=entity,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
    candidate = base
    index = 2
    while candidate in used:
        candidate = f"{base}{index}"
        index += 1
    used.add(candidate)
    return candidate


def _er_relationship_label(
    target_label: str,
    current_label: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    target_key: str = "",
    current_key: str = "",
    enable_builtin_domain_packs: bool = True,
) -> str:
    profile_label = semantic_relationship_label(
        semantic_profile,
        target_label,
        current_label,
        target_key=target_key,
        current_key=current_key,
    )
    if profile_label:
        return profile_label
    pair = (target_label, current_label)
    if not enable_builtin_domain_packs:
        return "关联"
    compatibility_label = compatibility_er_relationship_label(target_label, current_label)
    if compatibility_label:
        return compatibility_label
    return "关联"


def _unique_relationship_label(base_label: str, target_label: str, current_label: str, used: set[str]) -> str:
    label = _sanitize_dbdia_identifier(base_label, fallback="关联")
    if label not in used:
        used.add(label)
        return label
    expanded = _sanitize_dbdia_identifier(f"{target_label}{base_label}{current_label}", fallback="关联")
    if expanded not in used:
        used.add(expanded)
        return expanded
    index = 2
    while f"{expanded}{index}" in used:
        index += 1
    unique = f"{expanded}{index}"
    used.add(unique)
    return unique


def _normalize_dbdia_render_options(raw_options: Any, figure_no: str) -> dict[str, Any]:
    import math

    if raw_options in (None, ""):
        return {}
    if not isinstance(raw_options, dict):
        raise RuntimeError(f"er_figure_specs.{figure_no}.render_options must be an object")

    allowed_keys = {
        "rankdir",
        "splines",
        "fontsize",
        "nodesep",
        "ranksep",
        "pad",
        "margin",
        "svg_width",
        "normalize_to_reference_canvas",
    }
    unknown_keys = sorted(set(raw_options) - allowed_keys)
    if unknown_keys:
        raise RuntimeError(
            f"er_figure_specs.{figure_no}.render_options contains unsupported keys: {', '.join(unknown_keys)}"
        )

    normalized: dict[str, Any] = {}

    if "rankdir" in raw_options:
        rankdir = str(raw_options.get("rankdir") or "").strip().upper()
        if rankdir not in {"LR", "RL", "TB", "BT"}:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.rankdir must be one of LR/RL/TB/BT")
        normalized["rankdir"] = rankdir

    if "splines" in raw_options:
        splines = str(raw_options.get("splines") or "").strip().lower()
        if not splines:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.splines must not be empty")
        normalized["splines"] = splines

    if "normalize_to_reference_canvas" in raw_options:
        normalized["normalize_to_reference_canvas"] = bool(raw_options.get("normalize_to_reference_canvas"))

    for key in ("fontsize", "svg_width"):
        if key not in raw_options:
            continue
        try:
            value = int(raw_options.get(key))
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be an integer") from exc
        if value <= 0:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be > 0")
        normalized[key] = value

    for key in ("nodesep", "ranksep", "pad", "margin"):
        if key not in raw_options:
            continue
        try:
            value = float(raw_options.get(key))
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be a number") from exc
        if not math.isfinite(value) or value < 0:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be a finite number >= 0")
        normalized[key] = f"{value:g}"

    return normalized


def _build_configured_static_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    raw_specs = config.get("static_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("static_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("static_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"static_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"static_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"static_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"static_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_static_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"static_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=str(source_path),
            renderer="static-image",
            source_paths=(source_path,),
            override_builtin=raw_spec.get("override_builtin", True) is not False,
        )
    return explicit_specs


def _build_configured_er_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import load_reference_library_records

    raw_specs = config.get("er_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("er_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    reference_record = next(
        (
            record
            for record in load_reference_library_records(diagram_type="er_diagram", workflow_ready_only=True)
            if record.recommended_for_workflow and record.template_level == "stable"
        ),
        None,
    )
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("er_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"er_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"er_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"er_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"er_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_er_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"er_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        render_options = _normalize_dbdia_render_options(raw_spec.get("render_options"), figure_no)

        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=source_path.read_text(encoding="utf-8", errors="replace"),
            renderer="reference-source",
            source_paths=(source_path,),
            render_options=render_options,
            diagram_type="er_diagram",
            reference_record=reference_record,
        )
    return explicit_specs


def _build_configured_plantuml_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import FigureReferenceRecord

    raw_specs = config.get("plantuml_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("plantuml_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("plantuml_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"plantuml_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_plantuml_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        source_text = source_path.read_text(encoding="utf-8", errors="replace")
        reference_record = FigureReferenceRecord(
            library_id="plantuml",
            source_format="plantuml",
            formal_export_format="png",
            root_dir="docs/plantuml_workflow_reference",
            diagram_dir="docs/plantuml_workflow_reference/01-sequence-diagram",
            diagram_slug=f"workspace-plantuml-{_figure_no_slug(figure_no)}",
            diagram_id=f"workspace::plantuml::{figure_no}",
            diagram_type="sequence_diagram",
            title=caption,
            source_file=None,
            xml_file=None,
            runtime_file=None,
            primary_export=None,
            native_png=None,
            native_svg=None,
            preview_png=None,
            trimmed_png=None,
            formal_exports=[],
            helper_assets=[],
            workflow_ready=True,
            template_level="workspace-explicit",
            recommended_for_workflow=True,
            layout_family="workspace-plantuml-source",
            fixed_layout_rules=[],
            parameter_fields=[],
            repeatable_blocks=[],
            non_parameterized_elements=[],
            manual_adjustment_risk="low",
            default_generation_order=[],
            notes=["workspace explicit plantuml source passthrough"],
            sample_input={},
            export_manifest={},
            template_manifest={},
        )
        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=source_text,
            renderer="reference-source",
            source_paths=(source_path,),
            override_builtin=raw_spec.get("override_builtin", True) is not False,
            diagram_type="sequence_diagram",
            reference_record=reference_record,
        )
    return explicit_specs


def _merge_explicit_specs(default_specs, explicit_specs):
    merged: list[Any] = []
    replaced: set[str] = set()
    default_numbers = {spec.figure_no for spec in default_specs}
    for spec in default_specs:
        override = explicit_specs.get(spec.figure_no)
        if override is not None and override.override_builtin:
            merged.append(override)
            replaced.add(spec.figure_no)
        else:
            merged.append(spec)

    for figure_no, spec in explicit_specs.items():
        if figure_no in replaced:
            continue
        if figure_no in default_numbers and not spec.override_builtin:
            continue
        if figure_no not in default_numbers:
            merged.append(spec)
    return merged


def _resolve_project_member(project_root: Path, raw_path: str | None) -> Path | None:
    candidate = str(raw_path or "").strip()
    if not candidate:
        return None
    path = Path(candidate)
    return path.resolve() if path.is_absolute() else (project_root / path).resolve()


def _iter_sql_create_table_blocks(sql_text: str):
    import re

    def strip_sql_comments(text: str) -> str:
        chars: list[str] = []
        quote: str | None = None
        index = 0
        while index < len(text):
            char = text[index]
            next_char = text[index + 1] if index + 1 < len(text) else ""
            if quote:
                chars.append(char)
                if char == "\\" and next_char == quote:
                    chars.append(next_char)
                    index += 2
                    continue
                if char == quote:
                    if next_char == quote:
                        chars.append(next_char)
                        index += 2
                        continue
                    quote = None
                index += 1
                continue
            if char in {"'", '"', "`"}:
                quote = char
                chars.append(char)
                index += 1
                continue
            if char == "-" and next_char == "-":
                while index < len(text) and text[index] not in "\r\n":
                    chars.append(" ")
                    index += 1
                continue
            if char == "#":
                while index < len(text) and text[index] not in "\r\n":
                    chars.append(" ")
                    index += 1
                continue
            if char == "/" and next_char == "*":
                chars.extend("  ")
                index += 2
                while index < len(text):
                    if text[index] == "*" and index + 1 < len(text) and text[index + 1] == "/":
                        chars.extend("  ")
                        index += 2
                        break
                    chars.append("\n" if text[index] in "\r\n" else " ")
                    index += 1
                continue
            chars.append(char)
            index += 1
        return "".join(chars)

    def unquote_identifier(raw: str) -> str:
        value = str(raw or "").strip()
        if value.startswith("`") and value.endswith("`") and len(value) >= 2:
            value = value[1:-1]
        return value.strip()

    def find_statement_end(start_index: int) -> int:
        quote: str | None = None
        index = start_index
        while index < len(sql_text):
            char = sql_text[index]
            if quote:
                if char == quote and (index == 0 or sql_text[index - 1] != "\\"):
                    quote = None
            elif char in {"'", '"', "`"}:
                quote = char
            elif char == ";":
                return index
            index += 1
        return len(sql_text)

    sql_text = strip_sql_comments(sql_text)
    create_re = re.compile(r"\bCREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+", flags=re.IGNORECASE)
    position = 0
    while True:
        match = create_re.search(sql_text, position)
        if not match:
            break
        cursor = match.end()
        paren_index = sql_text.find("(", cursor)
        if paren_index < 0:
            break
        raw_name = sql_text[cursor:paren_index].strip()
        raw_name = re.sub(r"\s+", "", raw_name)
        if not raw_name:
            position = paren_index + 1
            continue
        table_name = unquote_identifier(raw_name.split(".")[-1])

        depth = 0
        quote: str | None = None
        close_index: int | None = None
        index = paren_index
        while index < len(sql_text):
            char = sql_text[index]
            if quote:
                if char == quote and (index == 0 or sql_text[index - 1] != "\\"):
                    quote = None
            elif char in {"'", '"', "`"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    close_index = index
                    break
            index += 1
        if close_index is None:
            break

        option_end = find_statement_end(close_index + 1)
        body = sql_text[paren_index + 1 : close_index]
        options = sql_text[close_index + 1 : option_end]
        yield table_name, body, options
        position = option_end + 1


def parse_sql_table_names(database_file: Path | None) -> list[str]:
    if database_file is None or not database_file.exists() or database_file.is_dir():
        return []
    text = read_text_safe(database_file)
    names: list[str] = []
    for table_name, _body, _options in _iter_sql_create_table_blocks(text):
        table_name = str(table_name or "").strip()
        if not table_name or table_name.lower() in ER_TECHNICAL_TABLE_NAMES or table_name in names:
            continue
        names.append(table_name)
    return names


def _parse_sql_table_details(database_file: Path | None) -> list[dict[str, Any]]:
    import re

    if database_file is None or not database_file.exists():
        return []
    text = read_text_safe(database_file)

    def split_table_items(body: str) -> list[str]:
        items: list[str] = []
        current: list[str] = []
        depth = 0
        quote: str | None = None
        index = 0
        while index < len(body):
            char = body[index]
            current.append(char)
            if quote:
                if char == quote and (index == 0 or body[index - 1] != "\\"):
                    quote = None
            elif char in {"'", '"', "`"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth = max(0, depth - 1)
            elif char == "," and depth == 0:
                current.pop()
                item = "".join(current).strip()
                if item:
                    items.append(item)
                current = []
            index += 1
        tail = "".join(current).strip()
        if tail:
            items.append(tail)
        return items

    def extract_primary_key_names(raw_item: str) -> list[str]:
        names: list[str] = []
        key_match = re.search(r"PRIMARY\s+KEY(?:\s+USING\s+\w+)?\s*\(([^)]*)\)", raw_item, flags=re.IGNORECASE)
        if not key_match:
            return names
        raw_names = key_match.group(1)
        for backtick_name in re.findall(r"`([A-Za-z0-9_]+)`", raw_names):
            if backtick_name not in names:
                names.append(backtick_name)
        for bare_name in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", re.sub(r"`[^`]+`", " ", raw_names)):
            upper = bare_name.upper()
            if upper in {"ASC", "DESC", "KEY", "PRIMARY", "USING", "BTREE", "HASH"}:
                continue
            if bare_name not in names:
                names.append(bare_name)
        return names

    details: list[dict[str, Any]] = []
    for table_name, body, options in _iter_sql_create_table_blocks(text):
        if str(table_name).strip().lower() in ER_TECHNICAL_TABLE_NAMES:
            continue
        primary_keys: set[str] = set()
        table_items = split_table_items(body)
        for item in table_items:
            primary_keys.update(extract_primary_key_names(item))
        columns: list[dict[str, Any]] = []
        for raw_item in table_items:
            clean = raw_item.strip().rstrip(",")
            upper = clean.upper()
            if not clean or upper.startswith(("PRIMARY KEY", "KEY ", "UNIQUE KEY", "CONSTRAINT", "INDEX ", "UNIQUE INDEX", "FOREIGN KEY")):
                continue
            match = re.match(r"`?([A-Za-z0-9_]+)`?\s+([A-Za-z]+(?:\([^)]+\))?)\s*(.*)", clean)
            if not match:
                continue
            column_name = str(match.group(1) or "").strip()
            column_tail = str(match.group(3) or "")
            is_primary = column_name in primary_keys or bool(re.search(r"\bPRIMARY\s+KEY\b", column_tail, flags=re.IGNORECASE))
            columns.append(
                {
                    "name": column_name,
                    "is_primary": is_primary,
                    "label": _extract_sql_comment(column_tail),
                }
            )
        if columns:
            table_comment = _extract_sql_comment(options)
            details.append({"table": table_name, "label": table_comment, "columns": columns})
    return details


def _material_pack_database_table_names(config: dict[str, Any], workspace_root: Path) -> list[str]:
    import re

    material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
    if not material_pack_path.exists():
        return []
    material_pack = read_json(material_pack_path)
    tables = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("tables", [])
    )
    names: list[str] = []
    for item in tables:
        for row in item.get("table_rows", []):
            if not row:
                continue
            table_name = str(row[0] or "").strip()
            if table_name and table_name not in names:
                names.append(table_name)
    if names:
        return names

    figure_assets = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("figures", [])
    )
    for item in figure_assets:
        placeholder = str(item.get("placeholder_text") or "")
        for table_name in re.findall(r"核心实体:\s*([A-Za-z0-9_]+)", placeholder):
            if table_name not in names:
                names.append(table_name)
    return names


def _material_pack_er_placeholder_entities(config: dict[str, Any], workspace_root: Path) -> list[str]:
    import re

    material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
    if not material_pack_path.exists():
        return []
    material_pack = read_json(material_pack_path)
    figures = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("figures", [])
    )
    names: list[str] = []
    for item in figures:
        if str(item.get("kind") or "").strip() != "er-diagram":
            continue
        placeholder = str(item.get("placeholder_text") or "")
        for table_name in re.findall(r"核心实体:\s*([A-Za-z0-9_]+)", placeholder):
            if table_name and table_name not in names:
                names.append(table_name)
    return names


def _backend_entity_class_details(project_root: Path, backend_path: str | None) -> list[dict[str, Any]]:
    import re

    backend_dir = _resolve_project_member(project_root, backend_path)
    if backend_dir is None or not backend_dir.exists():
        return []

    entity_files: list[Path] = []
    for java_file in backend_dir.rglob("*.java"):
        normalized = str(java_file).replace("\\", "/").lower()
        if any(part in normalized for part in ("/entity/", "/domain/", "/model/")):
            entity_files.append(java_file)

    details: list[dict[str, Any]] = []
    table_name_re = re.compile(r'@TableName\("([^"]+)"\)')
    class_name_re = re.compile(r"\bclass\s+([A-Za-z0-9_]+)\b")
    field_re = re.compile(r"private\s+[A-Za-z0-9_<>?, ]+\s+([A-Za-z0-9_]+)\s*;")
    table_field_false_re = re.compile(r"@TableField\s*\(\s*exist\s*=\s*false\s*\)")
    table_id_re = re.compile(r"@TableId\b")

    for java_file in entity_files:
        text = read_text_safe(java_file)
        table_name_match = table_name_re.search(text)
        class_name_match = class_name_re.search(text)
        table_name = str(table_name_match.group(1)).strip() if table_name_match else ""
        class_name = str(class_name_match.group(1)).strip() if class_name_match else ""
        if not table_name and not class_name:
            continue

        columns: list[dict[str, Any]] = []
        pending_primary = False
        skip_next_field = False
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            has_table_field_false = bool(table_field_false_re.search(line))
            has_table_id = bool(table_id_re.search(line))
            field_match = field_re.search(line)
            if has_table_field_false and not field_match:
                skip_next_field = True
                pending_primary = False
                continue
            if has_table_id:
                pending_primary = True
            if not field_match:
                continue
            if skip_next_field or has_table_field_false:
                skip_next_field = False
                pending_primary = False
                continue
            field_name = str(field_match.group(1)).strip()
            if not field_name:
                continue
            columns.append(
                {
                    "name": field_name,
                    "is_primary": pending_primary or field_name == "id" or field_name.endswith("Id"),
                }
            )
            pending_primary = False

        if not columns:
            columns = [{"name": "id", "is_primary": True}]

        resolved_table_name = table_name or class_name
        if resolved_table_name:
            details.append({"table": resolved_table_name, "columns": columns})

    return details


FRONTEND_API_ER_MAX_ENTITIES = 7
FRONTEND_API_ER_MIN_CLOSED_CORE_ENTITIES = 5
FRONTEND_API_ER_MAX_COLUMNS = 3
FRONTEND_API_ER_MAX_RELATIONSHIPS = 8
SQL_ER_MAX_ENTITIES = 8
SQL_ER_MIN_CLOSED_CORE_ENTITIES = 5
SQL_ER_MAX_COLUMNS = 4
SQL_ER_MAX_RELATIONSHIPS = 8
FRONTEND_API_RESOURCE_SKIP = {
    "captcha",
    "common",
    "download",
    "export",
    "file",
    "hibernate_sequence",
    "import",
    "upload",
}


def _normalize_frontend_api_resource(
    raw_resource: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = True,
) -> str:
    import re

    raw = str(raw_resource or "").strip().strip("/")
    if not raw:
        return ""
    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    key = re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()
    if not key:
        return ""
    compact = key.replace("_", "")
    semantic_alias = semantic_resource_alias(semantic_profile, key) or semantic_resource_alias(semantic_profile, compact)
    normalized = semantic_alias or (
        FRONTEND_API_RESOURCE_ALIASES.get(key) or FRONTEND_API_RESOURCE_ALIASES.get(compact) if enable_builtin_domain_packs else ""
    ) or key
    if normalized.endswith("ies") and len(normalized) > 3:
        normalized = normalized[:-3] + "y"
    elif normalized.endswith("s") and normalized not in {"classes"} and len(normalized) > 1:
        normalized = normalized[:-1]
    if semantic_resource_alias(semantic_profile, normalized):
        return semantic_resource_alias(semantic_profile, normalized)
    if enable_builtin_domain_packs:
        return FRONTEND_API_RESOURCE_ALIASES.get(normalized, normalized)
    return normalized


def _frontend_api_resource_names(
    project_root: Path,
    frontend_path: str | None,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = True,
) -> list[str]:
    import re

    resources: list[str] = []
    seen: set[str] = set()

    def collect(raw_resource: str) -> None:
        resource = _normalize_frontend_api_resource(
            raw_resource,
            semantic_profile,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
        if not resource or resource in FRONTEND_API_RESOURCE_SKIP or resource in seen:
            return
        seen.add(resource)
        resources.append(resource)

    for database_file in sorted(project_root.rglob("*.sql")):
        for table_name in parse_sql_table_names(database_file):
            collect(table_name)

    for source_file in sorted(project_root.rglob("*Controller.java")):
        stem = re.sub(r"Controller$", "", source_file.stem)
        collect(re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", stem).lower())

    frontend_dir = _resolve_project_member(project_root, frontend_path)
    if frontend_dir is None or not frontend_dir.exists():
        resources.sort(
            key=lambda item: (
                semantic_resource_priority(
                    semantic_profile,
                    item,
                    FRONTEND_API_RESOURCE_PRIORITY.get(item, 10_000) if enable_builtin_domain_packs else 10_000,
                ),
                item,
            )
        )
        return resources[:14]

    scan_root = frontend_dir / "src" / "api"
    if not scan_root.exists():
        scan_root = frontend_dir
    api_path_re = re.compile(r"""["'](/api/[A-Za-z0-9_/\-]+)["']""")
    for source_file in sorted(scan_root.rglob("*")):
        if source_file.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx", ".vue"}:
            continue
        text = read_text_safe(source_file)
        for match in api_path_re.finditer(text):
            path = str(match.group(1) or "").strip("/")
            parts = [part for part in path.split("/") if part]
            if len(parts) < 2 or parts[0] != "api":
                continue
            collect(parts[1])

    resources.sort(
        key=lambda item: (
            semantic_resource_priority(
                semantic_profile,
                item,
                FRONTEND_API_RESOURCE_PRIORITY.get(item, 10_000) if enable_builtin_domain_packs else 10_000,
            ),
            item,
        )
    )
    return resources[:14]


def _select_frontend_er_resources(
    resources: list[str],
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = True,
) -> list[str]:
    selected: list[str] = []
    preferred_resources = semantic_preferred_resources(semantic_profile)
    if not preferred_resources and enable_builtin_domain_packs:
        preferred_resources = list(FRONTEND_API_ER_PREFERRED_RESOURCES)
    for resource in preferred_resources:
        if resource in resources and resource not in selected:
            selected.append(resource)
    if len(selected) >= FRONTEND_API_ER_MIN_CLOSED_CORE_ENTITIES:
        return selected[:FRONTEND_API_ER_MAX_ENTITIES]
    for resource in resources:
        if resource in selected:
            continue
        selected.append(resource)
        if len(selected) >= FRONTEND_API_ER_MAX_ENTITIES:
            break
    return selected[:FRONTEND_API_ER_MAX_ENTITIES]


def _select_sql_er_table_details(
    table_details: list[dict[str, Any]],
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = True,
) -> list[dict[str, Any]]:
    by_table = {str(item.get("table") or "").strip(): item for item in table_details if str(item.get("table") or "").strip()}
    selected: list[dict[str, Any]] = []
    preferred_resources = semantic_preferred_resources(semantic_profile)
    if not preferred_resources and enable_builtin_domain_packs:
        preferred_resources = list(FRONTEND_API_ER_PREFERRED_RESOURCES)
    for resource in preferred_resources:
        detail = by_table.get(resource) or by_table.get(semantic_resource_alias(semantic_profile, resource))
        if detail and detail not in selected:
            selected.append(detail)
        if len(selected) >= SQL_ER_MAX_ENTITIES:
            return selected
    if len(selected) >= SQL_ER_MIN_CLOSED_CORE_ENTITIES:
        return selected[:SQL_ER_MAX_ENTITIES]
    for detail in table_details:
        if detail in selected:
            continue
        selected.append(detail)
        if len(selected) >= SQL_ER_MAX_ENTITIES:
            break
    return selected[:SQL_ER_MAX_ENTITIES]


def _frontend_api_entity_details(
    project_root: Path,
    frontend_path: str | None,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = True,
) -> list[dict[str, Any]]:
    details: list[dict[str, Any]] = []
    resources = _frontend_api_resource_names(
        project_root,
        frontend_path,
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    )
    for resource in _select_frontend_er_resources(
        resources,
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    ):
        profile_columns = semantic_entity_columns(semantic_profile, resource)
        columns = FRONTEND_API_RESOURCE_COLUMNS.get(resource) if enable_builtin_domain_packs else None
        if profile_columns:
            detail_columns = [
                {
                    "name": str(column.get("name") or column.get("label") or "").strip(),
                    "label": str(column.get("label") or "").strip(),
                    "is_primary": bool(column.get("is_primary")),
                }
                for column in profile_columns[:FRONTEND_API_ER_MAX_COLUMNS]
            ]
        elif not columns:
            columns = [f"{resource}_id", f"{resource}_name", "status", "create_time"]
            detail_columns = []
            for index, column_name in enumerate(columns[:FRONTEND_API_ER_MAX_COLUMNS]):
                detail_columns.append({"name": column_name, "is_primary": index == 0 or column_name.endswith("_id") and index == 0})
        else:
            detail_columns = []
            for index, column_name in enumerate(columns[:FRONTEND_API_ER_MAX_COLUMNS]):
                detail_columns.append({"name": column_name, "is_primary": index == 0 or column_name.endswith("_id") and index == 0})
        label = _translate_identifier_label(
            resource,
            "",
            semantic_profile,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
        if not label:
            continue
        details.append({"table": resource, "label": label, "columns": detail_columns})
    return details


def _is_placeholder_er_name(raw_name: str) -> bool:
    import re

    name = str(raw_name or "").strip()
    if not name:
        return True
    return bool(re.fullmatch(r"(实体|实体\d+|字段|字段\d+|entity\d*|field\d*|table\d*)", name, flags=re.IGNORECASE))


def _table_aliases(table_name: str) -> list[str]:
    normalized = str(table_name or "").strip().lower()
    if not normalized:
        return []
    aliases: list[str] = [normalized]
    parts = [part for part in normalized.split("_") if part]
    if parts:
        aliases.append(parts[-1])
    if len(parts) >= 2:
        aliases.append("_".join(parts[-2:]))
    singularized: list[str] = []
    for alias in aliases:
        if alias.endswith("ies") and len(alias) > 3:
            singularized.append(alias[:-3] + "y")
        elif alias.endswith("s") and len(alias) > 1:
            singularized.append(alias[:-1])
    for alias in singularized:
        if alias not in aliases:
            aliases.append(alias)
    deduped: list[str] = []
    for alias in aliases:
        if alias and alias not in deduped:
            deduped.append(alias)
    return deduped


def _infer_relationship_target(current_table: str, column_name: str, table_names: list[str]) -> str | None:
    column = str(column_name or "").strip().lower()
    if not column.endswith("_id") or column == "id":
        return None
    stem = column[:-3]
    candidates: list[tuple[int, str]] = []
    for table_name in table_names:
        if table_name == current_table:
            continue
        aliases = _table_aliases(table_name)
        score = 0
        if stem in aliases:
            score = 5
        elif any(alias.endswith(f"_{stem}") for alias in aliases):
            score = 4
        elif any(alias.startswith(f"{stem}_") for alias in aliases):
            score = 3
        elif any(stem in alias for alias in aliases):
            score = 2
        if score > 0:
            candidates.append((score, table_name))
    if not candidates:
        return None
    candidates.sort(key=lambda item: (-item[0], item[1]))
    return candidates[0][1]


def _sanitize_dbdia_identifier(text: str, fallback: str = "关联") -> str:
    import re

    raw = str(text or "").strip()
    normalized = re.sub(r"\s+", "_", raw)
    normalized = re.sub(r"[^\w]+", "_", normalized, flags=re.UNICODE)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    if not normalized:
        normalized = fallback
    first = normalized[0]
    if not (first.isalpha() or first == "_"):
        normalized = f"R_{normalized}"
    return normalized


def _generic_er_relationship_name(
    target_label: str,
    current_label: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    target_key: str = "",
    current_key: str = "",
    enable_builtin_domain_packs: bool = True,
) -> str:
    return _sanitize_dbdia_identifier(
        _er_relationship_label(
            target_label,
            current_label,
            semantic_profile,
            target_key=target_key,
            current_key=current_key,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        ),
        fallback="关联",
    )


def _build_generic_er_dsl(
    table_details: list[dict[str, Any]],
    fallback_table_names: list[str],
    *,
    max_relationships: int | None = None,
    max_columns_per_entity: int = 6,
    semantic_profile: dict[str, Any] | None = None,
    enable_builtin_domain_packs: bool = True,
) -> str:
    entity_lines: list[str] = []
    table_names: list[str] = []
    entity_labels: dict[str, str] = {}
    seen_tables: set[str] = set()
    used_entity_labels: set[str] = set()
    for detail in table_details:
        table_name = str(detail.get("table") or "").strip()
        if not table_name or table_name in seen_tables:
            continue
        seen_tables.add(table_name)
        table_names.append(table_name)
        entity_label = _unique_chinese_label(
            table_name,
            "实体",
            used_entity_labels,
            str(detail.get("label") or ""),
            semantic_profile,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
        entity_labels[table_name] = entity_label
        attributes: list[str] = []
        used_attribute_labels: set[str] = set()
        for column in detail.get("columns", [])[:max_columns_per_entity]:
            name = str(column.get("name") or "").strip()
            if not name:
                continue
            attribute_label = _unique_chinese_label(
                name,
                "字段",
                used_attribute_labels,
                str(column.get("label") or ""),
                semantic_profile,
                entity=table_name,
                enable_builtin_domain_packs=enable_builtin_domain_packs,
            )
            attributes.append(f"_{attribute_label}_" if column.get("is_primary") else attribute_label)
        if not attributes:
            attributes = ["_ID_"]
        entity_lines.append(f"{entity_label}({', '.join(attributes)})")

    for table_name in fallback_table_names:
        table_name = str(table_name or "").strip()
        if not table_name or table_name in seen_tables:
            continue
        seen_tables.add(table_name)
        table_names.append(table_name)
        entity_label = _unique_chinese_label(
            table_name,
            "实体",
            used_entity_labels,
            semantic_profile=semantic_profile,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
        entity_labels[table_name] = entity_label
        entity_lines.append(f"{entity_label}(_ID_)")

    relation_lines: list[str] = []
    relation_seen: set[tuple[str, str]] = set()
    used_relation_labels: set[str] = set()
    for detail in table_details:
        current_table = str(detail.get("table") or "").strip()
        if not current_table:
            continue
        for column in detail.get("columns", []):
            if column.get("is_primary"):
                continue
            target = _infer_relationship_target(current_table, str(column.get("name") or ""), table_names)
            if not target:
                continue
            pair = (target, current_table)
            if pair in relation_seen:
                continue
            relation_seen.add(pair)
            target_label = entity_labels.get(
                target,
                _translate_identifier_label(
                    target,
                    "实体",
                    semantic_profile,
                    enable_builtin_domain_packs=enable_builtin_domain_packs,
                ),
            )
            current_label = entity_labels.get(
                current_table,
                _translate_identifier_label(
                    current_table,
                    "实体",
                    semantic_profile,
                    enable_builtin_domain_packs=enable_builtin_domain_packs,
                ),
            )
            relation_base = _generic_er_relationship_name(
                target_label,
                current_label,
                semantic_profile,
                target_key=target,
                current_key=current_table,
                enable_builtin_domain_packs=enable_builtin_domain_packs,
            )
            relation_name = _unique_relationship_label(relation_base, target_label, current_label, used_relation_labels)
            relation_lines.append(f"{target_label} --- 1 --- < {relation_name} > --- N --- {current_label}")
            if max_relationships is not None and len(relation_lines) >= max_relationships:
                break
        if max_relationships is not None and len(relation_lines) >= max_relationships:
            break

    return "\n".join([*entity_lines, *([""] if relation_lines else []), *relation_lines]).strip()


def _build_generic_er_spec(config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import load_reference_library_records

    project_root = Path(manifest.get("project_root") or workspace_root).resolve()
    semantic_profile = load_semantic_profile(config, workspace_root)
    enable_builtin_domain_packs = semantic_builtin_domain_packs_enabled(config, semantic_profile)
    source_paths = manifest.get("source_paths", {}) or {}
    database_file = _resolve_project_member(project_root, source_paths.get("database"))
    table_details = _parse_sql_table_details(database_file)
    fallback_table_names = _material_pack_database_table_names(config, workspace_root)
    fallback_table_names = [name for name in fallback_table_names if not _is_placeholder_er_name(name)]
    frontend_details = _frontend_api_entity_details(
        project_root,
        source_paths.get("frontend"),
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    )
    used_frontend_fallback = False
    if not table_details:
        table_details = _backend_entity_class_details(project_root, source_paths.get("backend"))
    else:
        table_details = _select_sql_er_table_details(
            table_details,
            semantic_profile,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
    if not table_details:
        table_details = frontend_details
        used_frontend_fallback = bool(frontend_details)
    elif not (database_file and database_file.exists()) and len(frontend_details) >= max(4, len(table_details) * 2):
        table_details = frontend_details
        used_frontend_fallback = True
    if not fallback_table_names:
        fallback_table_names = _material_pack_er_placeholder_entities(config, workspace_root)
        fallback_table_names = [name for name in fallback_table_names if not _is_placeholder_er_name(name)]
    if frontend_details and len(table_details) >= 4:
        fallback_table_names = []
    dsl = _build_generic_er_dsl(
        table_details,
        fallback_table_names,
        max_relationships=FRONTEND_API_ER_MAX_RELATIONSHIPS if used_frontend_fallback else SQL_ER_MAX_RELATIONSHIPS,
        max_columns_per_entity=FRONTEND_API_ER_MAX_COLUMNS if used_frontend_fallback else SQL_ER_MAX_COLUMNS,
        semantic_profile=semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    )
    if not dsl:
        return None

    source_paths_for_hash: tuple[Path, ...] = ()
    if database_file and database_file.exists():
        source_paths_for_hash = (database_file,)
    else:
        material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
        if material_pack_path.exists():
            source_paths_for_hash = (material_pack_path,)

    reference_record = None
    for record in load_reference_library_records(diagram_type="er_diagram", workflow_ready_only=True):
        if record.recommended_for_workflow and record.template_level == "stable":
            reference_record = record
            break

    return figure_spec_cls(
        "4.2",
        "图4.2 数据库E-R图",
        "generated/fig4-2-er-diagram.png",
        dsl,
        renderer="reference-source",
        source_paths=source_paths_for_hash,
        diagram_type="er_diagram",
        reference_record=reference_record,
        render_options={"normalize_to_reference_canvas": False},
    )
