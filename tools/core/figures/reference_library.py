from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class FigureReferenceLibraryDefinition:
    library_id: str
    root_dir_name: str
    source_format: str
    formal_export_format: str


@dataclass(frozen=True)
class FigureReferenceRecord:
    library_id: str
    source_format: str
    formal_export_format: str
    root_dir: str
    diagram_dir: str
    diagram_slug: str
    diagram_id: str
    diagram_type: str
    title: str
    source_file: str | None
    xml_file: str | None
    runtime_file: str | None
    primary_export: str | None
    native_png: str | None
    native_svg: str | None
    preview_png: str | None
    trimmed_png: str | None
    formal_exports: list[str]
    helper_assets: list[str]
    workflow_ready: bool
    template_level: str | None
    recommended_for_workflow: bool
    layout_family: str | None
    fixed_layout_rules: list[str]
    parameter_fields: list[dict[str, Any]]
    repeatable_blocks: list[dict[str, Any]]
    non_parameterized_elements: list[str]
    manual_adjustment_risk: str | None
    default_generation_order: list[str]
    notes: list[str]
    sample_input: dict[str, Any]
    export_manifest: dict[str, Any]
    template_manifest: dict[str, Any]


DEFAULT_REFERENCE_LIBRARY_DEFINITIONS: tuple[FigureReferenceLibraryDefinition, ...] = (
    FigureReferenceLibraryDefinition(
        library_id="drawio",
        root_dir_name="drawio_workflow_reference",
        source_format="drawio",
        formal_export_format="png",
    ),
    FigureReferenceLibraryDefinition(
        library_id="dbdia-er",
        root_dir_name="dbdia_er_workflow_reference",
        source_format="dbdia",
        formal_export_format="png",
    ),
    FigureReferenceLibraryDefinition(
        library_id="plantuml",
        root_dir_name="plantuml_workflow_reference",
        source_format="plantuml",
        formal_export_format="png",
    ),
)


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _reference_docs_root() -> Path:
    return _repo_root() / "docs"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _normalize_optional_path(value: Any) -> str | None:
    raw = str(value or "").strip()
    return raw or None


def _normalize_string_list(raw_value: Any) -> list[str]:
    if raw_value in (None, ""):
        return []
    if not isinstance(raw_value, list):
        raise RuntimeError("expected a list value while reading reference manifest")
    return [str(item) for item in raw_value]


def _normalize_dict_list(raw_value: Any) -> list[dict[str, Any]]:
    if raw_value in (None, ""):
        return []
    if not isinstance(raw_value, list):
        raise RuntimeError("expected a list value while reading reference manifest")
    normalized: list[dict[str, Any]] = []
    for item in raw_value:
        if not isinstance(item, dict):
            raise RuntimeError("expected an object item while reading reference manifest")
        normalized.append(item)
    return normalized


def _build_record(
    definition: FigureReferenceLibraryDefinition,
    root_dir: Path,
    diagram_dir: Path,
    export_manifest: dict[str, Any],
    template_manifest: dict[str, Any],
    sample_input: dict[str, Any],
) -> FigureReferenceRecord:
    notes: list[str] = []
    export_notes = str(export_manifest.get("notes") or "").strip()
    template_notes = str(template_manifest.get("notes") or "").strip()
    if export_notes:
        notes.append(export_notes)
    if template_notes:
        notes.append(template_notes)

    return FigureReferenceRecord(
        library_id=definition.library_id,
        source_format=definition.source_format,
        formal_export_format=definition.formal_export_format,
        root_dir=str(root_dir),
        diagram_dir=str(diagram_dir),
        diagram_slug=diagram_dir.name,
        diagram_id=str(export_manifest.get("diagram_id") or template_manifest.get("diagram_id") or diagram_dir.name),
        diagram_type=str(export_manifest.get("diagram_type") or template_manifest.get("diagram_type") or diagram_dir.name),
        title=str(export_manifest.get("title") or template_manifest.get("title") or diagram_dir.name),
        source_file=_normalize_optional_path(export_manifest.get("source_file")),
        xml_file=_normalize_optional_path(export_manifest.get("xml_file")),
        runtime_file=_normalize_optional_path(export_manifest.get("runtime_file")),
        primary_export=_normalize_optional_path(export_manifest.get("primary_export")),
        native_png=_normalize_optional_path(export_manifest.get("native_png")),
        native_svg=_normalize_optional_path(export_manifest.get("native_svg")),
        preview_png=_normalize_optional_path(export_manifest.get("preview_png")),
        trimmed_png=_normalize_optional_path(export_manifest.get("trimmed_png")),
        formal_exports=_normalize_string_list(export_manifest.get("formal_exports")),
        helper_assets=_normalize_string_list(export_manifest.get("helper_assets")),
        workflow_ready=bool(export_manifest.get("workflow_ready")),
        template_level=_normalize_optional_path(template_manifest.get("template_level")),
        recommended_for_workflow=bool(template_manifest.get("recommended_for_workflow")),
        layout_family=_normalize_optional_path(template_manifest.get("layout_family")),
        fixed_layout_rules=_normalize_string_list(template_manifest.get("fixed_layout_rules")),
        parameter_fields=_normalize_dict_list(template_manifest.get("parameter_fields")),
        repeatable_blocks=_normalize_dict_list(template_manifest.get("repeatable_blocks")),
        non_parameterized_elements=_normalize_string_list(template_manifest.get("non_parameterized_elements")),
        manual_adjustment_risk=_normalize_optional_path(template_manifest.get("manual_adjustment_risk")),
        default_generation_order=_normalize_string_list(template_manifest.get("default_generation_order")),
        notes=notes,
        sample_input=sample_input,
        export_manifest=export_manifest,
        template_manifest=template_manifest,
    )


def iter_reference_records(
    docs_root: Path | None = None,
    definitions: tuple[FigureReferenceLibraryDefinition, ...] = DEFAULT_REFERENCE_LIBRARY_DEFINITIONS,
) -> list[FigureReferenceRecord]:
    base_docs_root = docs_root or _reference_docs_root()
    records: list[FigureReferenceRecord] = []
    for definition in definitions:
        root_dir = base_docs_root / definition.root_dir_name
        if not root_dir.exists():
            continue
        for export_manifest_path in sorted(root_dir.glob("*/export_manifest.json")):
            diagram_dir = export_manifest_path.parent
            template_manifest_path = diagram_dir / "template_manifest.json"
            sample_input_path = diagram_dir / "sample_input.json"
            if not template_manifest_path.exists():
                raise RuntimeError(f"missing template_manifest.json for reference diagram: {diagram_dir}")
            if not sample_input_path.exists():
                raise RuntimeError(f"missing sample_input.json for reference diagram: {diagram_dir}")
            export_manifest = _read_json(export_manifest_path)
            template_manifest = _read_json(template_manifest_path)
            sample_input = _read_json(sample_input_path)
            records.append(
                _build_record(
                    definition=definition,
                    root_dir=root_dir,
                    diagram_dir=diagram_dir,
                    export_manifest=export_manifest,
                    template_manifest=template_manifest,
                    sample_input=sample_input,
                )
            )
    return records


def load_reference_library_records(
    docs_root: Path | None = None,
    library_id: str | None = None,
    diagram_type: str | None = None,
    workflow_ready_only: bool = False,
) -> list[FigureReferenceRecord]:
    records = iter_reference_records(docs_root=docs_root)
    filtered: list[FigureReferenceRecord] = []
    for record in records:
        if library_id and record.library_id != library_id:
            continue
        if diagram_type and record.diagram_type != diagram_type:
            continue
        if workflow_ready_only and not record.workflow_ready:
            continue
        filtered.append(record)
    return filtered


def load_reference_library_index(
    docs_root: Path | None = None,
    library_id: str | None = None,
    diagram_type: str | None = None,
    workflow_ready_only: bool = False,
) -> list[dict[str, Any]]:
    return [
        asdict(record)
        for record in load_reference_library_records(
            docs_root=docs_root,
            library_id=library_id,
            diagram_type=diagram_type,
            workflow_ready_only=workflow_ready_only,
        )
    ]


def summarize_reference_library(
    docs_root: Path | None = None,
    library_id: str | None = None,
) -> dict[str, Any]:
    records = load_reference_library_records(docs_root=docs_root, library_id=library_id)
    libraries: dict[str, int] = {}
    diagram_types: dict[str, int] = {}
    workflow_ready_count = 0
    for record in records:
        libraries[record.library_id] = libraries.get(record.library_id, 0) + 1
        diagram_types[record.diagram_type] = diagram_types.get(record.diagram_type, 0) + 1
        if record.workflow_ready:
            workflow_ready_count += 1
    return {
        "count": len(records),
        "workflow_ready_count": workflow_ready_count,
        "libraries": libraries,
        "diagram_types": diagram_types,
    }
