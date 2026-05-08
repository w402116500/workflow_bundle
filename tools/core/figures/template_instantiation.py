from __future__ import annotations

from pathlib import Path
from typing import Any

from core.figures.payloads import _sequence_payload_to_plantuml


def reference_instantiated_source_path(spec, workspace_root: Path) -> Path | None:
    record = getattr(spec, "reference_record", None)
    if record is None:
        return None
    extension = {
        "dbdia": ".dbdia",
        "plantuml": ".puml",
    }.get(str(record.source_format or "").strip().lower())
    if extension is None:
        return None
    stem = Path(spec.output_name).stem
    return workspace_root / "docs" / "images" / "generated_src" / f"{stem}.reference-instantiated{extension}"


def instantiate_reference_source(spec, reference_template_payload: dict[str, Any], workspace_root: Path) -> Path | None:
    record = getattr(spec, "reference_record", None)
    if record is None:
        return None
    source_format = str(record.source_format or "").strip().lower()
    if source_format == "drawio":
        raise RuntimeError(
            "drawio reference-source instantiation has been retired from the formal figure pipeline; "
            "use ai_figure_specs + prepare-ai-figures for drawio-family thesis figures, "
            "or register an explicit PNG through static_figure_specs."
        )

    output_path = reference_instantiated_source_path(spec, workspace_root)
    if output_path is None:
        return None

    template_input = reference_template_payload.get("template_input") or {}
    if not isinstance(template_input, dict):
        return None

    source_paths = tuple(getattr(spec, "source_paths", ()) or ())
    if source_format == "dbdia" and source_paths and source_paths[0].suffix.lower() == ".dbdia":
        source_path = source_paths[0]
        if source_path.exists():
            _write_text_if_changed(output_path, source_path.read_text(encoding="utf-8", errors="replace").rstrip() + "\n")
            return output_path
    if source_format == "plantuml" and source_paths and source_paths[0].suffix.lower() == ".puml":
        source_path = source_paths[0]
        if source_path.exists():
            _write_text_if_changed(output_path, source_path.read_text(encoding="utf-8", errors="replace").rstrip() + "\n")
            return output_path

    diagram_type = str(record.diagram_type or "").strip()
    content: str | None = None
    if source_format == "dbdia" and diagram_type == "er_diagram":
        content = _instantiate_er_dbdia(template_input)
    elif source_format == "plantuml" and diagram_type == "sequence_diagram":
        content = _instantiate_sequence_plantuml(template_input)

    if not content:
        return None
    _write_text_if_changed(output_path, content.rstrip() + "\n")
    return output_path


def _instantiate_er_dbdia(template_input: dict[str, Any]) -> str:
    lines: list[str] = []
    entities = template_input.get("entities") or []
    relationships = template_input.get("relationships") or []
    for entity in entities:
        name = str((entity or {}).get("name") or "").strip()
        if not name:
            continue
        attrs = []
        for attr in (entity.get("attributes") or []):
            attr_name = str((attr or {}).get("name") or "").strip()
            if not attr_name:
                continue
            if attr.get("is_primary_key"):
                attrs.append(f"_{attr_name}_")
            else:
                attrs.append(attr_name)
        if not attrs:
            attrs = ["_id_"]
        lines.append(f"{name}({', '.join(attrs)})")
    if relationships:
        lines.append("")
    for relation in relationships:
        rel_name = str((relation or {}).get("name") or "关联").strip() or "关联"
        from_entity = str((relation or {}).get("from_entity") or "").strip()
        to_entity = str((relation or {}).get("to_entity") or "").strip()
        if not from_entity or not to_entity:
            continue
        from_card = str((relation or {}).get("from_cardinality") or "1").strip() or "1"
        to_card = str((relation or {}).get("to_cardinality") or "N").strip() or "N"
        lines.append(f"{from_entity} --- {from_card} --- < {rel_name} > --- {to_card} --- {to_entity}")
    return "\n".join(lines)


def _instantiate_sequence_plantuml(template_input: dict[str, Any]) -> str:
    return _sequence_payload_to_plantuml(template_input)


def _write_text_if_changed(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            if path.read_text(encoding="utf-8") == text:
                return
        except Exception:
            pass
    path.write_text(text, encoding="utf-8")
