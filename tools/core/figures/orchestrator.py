from __future__ import annotations

import hashlib
import json
import shutil
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from core.figures.ai_image_generation import ai_override_blocking_entries, resolved_ai_figure_entries
from core.figures import integration as _orchestration_mod
from core.figures.payloads import (
    _build_architecture_payload,
    _build_sequence_payload,
    _build_use_case_payload,
    _root_system_label,
    _sequence_payload_to_plantuml,
    _shorten_label,
)
from core.figures.pillow import _render_architecture_png, _render_use_case_diagram_png
from core.figures.renderers import (
    _extract_chapter5_modules,
    _preferred_dbdia_font_name,
    build_batch_init_flow_dot,
    build_general_system_access_flow_dot,
    build_general_system_core_flow_dot,
    build_general_system_feedback_flow_dot,
    build_record_flow_dot,
    build_trace_query_dot,
    dbdia_runtime_issue_messages,
    has_required_sidecars,
    plantuml_runtime_issue_messages,
    render_dbdia_er_diagram_png,
    render_function_structure_png,
    render_graphviz_dot_png,
    render_plantuml_png,
)
from core.figures.specs import (
    _build_generic_er_dsl,
    _build_generic_er_spec,
    _build_configured_er_specs,
    _build_configured_plantuml_specs,
    _build_configured_static_specs,
    _default_er_output_name,
    _default_plantuml_output_name,
    _default_static_output_name,
    _figure_no_slug,
    _merge_explicit_specs,
    _normalize_dbdia_render_options,
)
from core.figures.page_screenshots import stage_chapter5_test_screenshots
from core.figures.reference_library import FigureReferenceRecord, load_reference_library_records
from core.figures.template_instantiation import instantiate_reference_source, reference_instantiated_source_path
from core.figures.template_inputs import build_reference_template_input, reference_template_input_path
from core.shared.project_common import load_workspace_context, make_relative, material_output_paths, read_json, write_json, writing_output_paths


THIS_ROOT = Path(__file__).resolve().parents[3]
if THIS_ROOT.name == "workflow_bundle":
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT
else:
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT / "workflow_bundle" if (THIS_ROOT / "workflow_bundle").exists() else THIS_ROOT

VENDOR_ROOT = PRIMARY_WORKFLOW_ROOT / "vendor"
DBDIA_VENDOR_ROOT = VENDOR_ROOT / "dbdia"
DBDIA_UPSTREAM_ROOT = DBDIA_VENDOR_ROOT / "upstream"
DBDIA_SOURCE_ROOT = DBDIA_UPSTREAM_ROOT / "src" / "main" / "java"
DBDIA_BUILD_ROOT = DBDIA_VENDOR_ROOT / "build"
DBDIA_CLASSES_DIR = DBDIA_BUILD_ROOT / "classes"
DBDIA_COMPILE_STAMP = DBDIA_BUILD_ROOT / "compile.ok"
DBDIA_ANTLR_RUNTIME_VERSION = "4.8-1"
DBDIA_ANTLR_RUNTIME_JAR = DBDIA_VENDOR_ROOT / "lib" / f"antlr4-runtime-{DBDIA_ANTLR_RUNTIME_VERSION}.jar"
GRAPHVIZ_WASM_VENDOR_ROOT = VENDOR_ROOT / "graphviz_wasm"
GRAPHVIZ_RENDER_SCRIPT = GRAPHVIZ_WASM_VENDOR_ROOT / "render_dot.mjs"
PLANTUML_VENDOR_ROOT = VENDOR_ROOT / "plantuml"
PLANTUML_LIB_DIR = PLANTUML_VENDOR_ROOT / "lib"

HEADING_L2_RE = re.compile(r"^##\s+5\.(?P<num>\d+)\s+(?P<title>.+?)\s*$")
HEADING_L3_RE = re.compile(r"^###\s+5\.\d+\.\d+\s+(?P<title>.+?)\s*$")
FUNCTION_STRUCTURE_RENDERER_VERSION = "v2-monochrome-module-tree"
DBDIA_ER_RENDERER_VERSION = "v3-generic-dbdia-chen-vendor-vizjs-layout-options"
USE_CASE_RENDERER_VERSION = "v3-clustered-uml-use-case"
ARCHITECTURE_RENDERER_VERSION = "v1-layered-domain-fallback-architecture"
PLANTUML_RENDERER_VERSION = "v1-vendored-plantuml-source-driven"
SVG_RENDER_WIDTH_PX = 1665

@dataclass(frozen=True)
class FigureSpec:
    figure_no: str
    caption: str
    output_name: str
    code: str
    renderer: str = "graphviz-dot"
    source_paths: tuple[Path, ...] = ()
    override_builtin: bool = True
    render_options: dict[str, Any] = field(default_factory=dict)
    diagram_type: str = ""
    reference_record: FigureReferenceRecord | None = None


@dataclass(frozen=True)
class ResolvedFigureEntry:
    figure_no: str
    caption: str
    path: str
    output_path: Path
    renderer: str
    spec_hash: str
    status: str
    source_kind: str
    ready: bool
    blocking_reason: str = ""
    spec: FigureSpec | None = None
_load_project_profile = _orchestration_mod.load_project_profile
_iter_manifest_documents = _orchestration_mod.iter_manifest_documents
_resolved_entry_from_spec = lambda spec, config, manifest, workspace_root: _orchestration_mod.resolved_entry_from_spec(
    spec,
    config,
    manifest,
    workspace_root,
    resolved_entry_cls=ResolvedFigureEntry,
    figure_spec_hash=_figure_spec_hash,
)
_resolved_entry_from_ai = lambda raw: _orchestration_mod.resolved_entry_from_ai(
    raw,
    resolved_entry_cls=ResolvedFigureEntry,
)


def _build_specs(config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path) -> list[FigureSpec]:
    explicit_static_specs = _build_configured_static_specs(config, workspace_root, FigureSpec)
    explicit_er_specs = _build_configured_er_specs(config, workspace_root, FigureSpec)
    explicit_plantuml_specs = _build_configured_plantuml_specs(config, workspace_root, FigureSpec)

    chapter5_path = workspace_root / config.get("build", {}).get("input_dir", "polished_v3") / "05-系统实现.md"
    project_profile_path = writing_output_paths(config, workspace_root)["project_profile_json"]
    project_profile = _load_project_profile(config, workspace_root)
    profile_metadata = (project_profile.get("metadata") or {}) if isinstance(project_profile, dict) else {}
    domain_key = str(profile_metadata.get("domain_key") or "").strip().lower() or "general_system"
    use_case_payload = _build_use_case_payload(config, manifest, workspace_root, project_profile)
    architecture_payload = _build_architecture_payload(config, manifest, workspace_root, project_profile)
    sequence_payload = _build_sequence_payload(config, manifest, workspace_root, project_profile)
    reference_index: dict[str, FigureReferenceRecord] = {}
    for record in load_reference_library_records(workflow_ready_only=True):
        if not record.recommended_for_workflow:
            continue
        if record.template_level != "stable":
            continue
        if record.diagram_type not in reference_index:
            reference_index[record.diagram_type] = record

    def _reference_record(diagram_type: str) -> FigureReferenceRecord | None:
        return reference_index.get(diagram_type)

    specs: list[FigureSpec] = []
    if use_case_payload:
        specs.append(
            FigureSpec(
                "3.1",
                "图3.1 系统用例图",
                "generated/fig3-1-use-case-diagram.png",
                json.dumps(use_case_payload, ensure_ascii=False, sort_keys=True),
                renderer="use_case",
                source_paths=(project_profile_path,) if project_profile_path.exists() else (),
                diagram_type="use_case",
            )
        )
    specs.append(
        FigureSpec(
            "4.1",
            "图4.1 系统总体架构图",
            "generated/fig4-1-architecture.png",
            json.dumps(architecture_payload, ensure_ascii=False, sort_keys=True),
            renderer="pillow-architecture",
            source_paths=(project_profile_path,) if project_profile_path.exists() else (),
            diagram_type="system_architecture",
            reference_record=_reference_record("system_architecture"),
        )
    )
    generic_er_spec = _build_generic_er_spec(config, manifest, workspace_root, FigureSpec)
    if generic_er_spec is not None:
        specs.append(generic_er_spec)
    if domain_key == "traceability":
        flow_specs = [
            ("4.3", "图4.3 核心业务流程图一", "generated/fig4-3-batch-flow.png", build_batch_init_flow_dot()),
            ("4.4", "图4.4 核心业务流程图二", "generated/fig4-4-record-flow.png", build_record_flow_dot()),
            ("4.5", "图4.5 核心业务流程图三", "generated/fig4-5-trace-flow.png", build_trace_query_dot()),
        ]
    else:
        flow_specs = [
            ("4.3", "图4.3 核心业务流程图一", "generated/fig4-3-core-flow.png", build_general_system_core_flow_dot()),
            ("4.4", "图4.4 核心业务流程图二", "generated/fig4-4-access-flow.png", build_general_system_access_flow_dot()),
            ("4.5", "图4.5 核心业务流程图三", "generated/fig4-5-feedback-flow.png", build_general_system_feedback_flow_dot()),
        ]
    for figure_no, caption, output_name, code in flow_specs:
        specs.append(
            FigureSpec(
                figure_no,
                caption,
                output_name,
                code,
                renderer="graphviz-dot",
                diagram_type="flowchart",
                reference_record=_reference_record("flowchart"),
            )
        )
    specs.append(
        FigureSpec(
            "4.6",
            "图4.6 关键交互时序图",
            "generated/fig4-6-sequence-diagram.png",
            _sequence_payload_to_plantuml(sequence_payload),
            renderer="plantuml",
            source_paths=(project_profile_path,) if project_profile_path.exists() else (),
            diagram_type="sequence_diagram",
            reference_record=_reference_record("sequence_diagram"),
        )
    )
    specs.append(
        FigureSpec(
            "5.1",
            "图5.1 系统功能结构图",
            "generated/fig5-1-function-structure.png",
            "",
            renderer="pillow",
            source_paths=(chapter5_path,),
            diagram_type="function_structure",
            reference_record=_reference_record("function_structure"),
        )
    )
    merged = _merge_explicit_specs(specs, explicit_static_specs)
    merged = _merge_explicit_specs(merged, explicit_er_specs)
    return _merge_explicit_specs(merged, explicit_plantuml_specs)


def resolve_final_figure_entries(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
) -> list[ResolvedFigureEntry]:
    specs = _build_specs(config, manifest, workspace_root)
    ai_entries = resolved_ai_figure_entries(config, workspace_root)
    resolved: list[ResolvedFigureEntry] = []
    covered_numbers: set[str] = set()

    for spec in specs:
        ai_entry = ai_entries.get(spec.figure_no)
        if ai_entry and ai_entry.get("builtin_override"):
            resolved.append(_resolved_entry_from_ai(ai_entry))
            covered_numbers.add(spec.figure_no)
            continue
        resolved.append(_resolved_entry_from_spec(spec, config, manifest, workspace_root))
        covered_numbers.add(spec.figure_no)

    for figure_no in sorted(ai_entries):
        if figure_no in covered_numbers:
            continue
        resolved.append(_resolved_entry_from_ai(ai_entries[figure_no]))
        covered_numbers.add(figure_no)

    return resolved


def resolved_figure_map(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
) -> dict[str, ResolvedFigureEntry]:
    return {entry.figure_no: entry for entry in resolve_final_figure_entries(config, manifest, workspace_root)}


_figure_spec_hash = lambda spec, config, manifest, workspace_root: _orchestration_mod.figure_spec_hash(
    spec,
    config,
    manifest,
    workspace_root,
    function_structure_renderer_version=FUNCTION_STRUCTURE_RENDERER_VERSION,
    dbdia_er_renderer_version=DBDIA_ER_RENDERER_VERSION,
    use_case_renderer_version=USE_CASE_RENDERER_VERSION,
    architecture_renderer_version=ARCHITECTURE_RENDERER_VERSION,
    plantuml_renderer_version=PLANTUML_RENDERER_VERSION,
    heading_l2_re=HEADING_L2_RE,
    heading_l3_re=HEADING_L3_RE,
    shorten_label=_shorten_label,
    preferred_dbdia_font_name=_preferred_dbdia_font_name,
    extract_chapter5_modules=_extract_chapter5_modules,
)
_can_adopt_existing_output = _orchestration_mod.can_adopt_existing_output
_dbdia_runtime_issue_messages = lambda: _orchestration_mod.dbdia_runtime_issue_messages_wrapped(
    dbdia_source_root=DBDIA_SOURCE_ROOT,
    dbdia_antlr_runtime_jar=DBDIA_ANTLR_RUNTIME_JAR,
    graphviz_render_script=GRAPHVIZ_RENDER_SCRIPT,
    graphviz_vendor_root=GRAPHVIZ_WASM_VENDOR_ROOT,
)
_plantuml_runtime_issue_messages = lambda: _orchestration_mod.plantuml_runtime_issue_messages_wrapped(
    plantuml_lib_dir=PLANTUML_LIB_DIR,
)


def figure_runtime_blocking_entries(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for spec in _build_specs(config, manifest, workspace_root):
        messages: list[str] = []
        if spec.renderer == "dbdia-er":
            messages = _dbdia_runtime_issue_messages()
        elif spec.renderer == "graphviz-dot":
            messages = _dbdia_runtime_issue_messages()
        elif spec.renderer == "plantuml":
            messages = _plantuml_runtime_issue_messages()
        for message in messages:
            key = (spec.renderer, message)
            if key in seen:
                continue
            seen.add(key)
            entries.append(
                {
                    "figure_no": spec.figure_no,
                    "caption": spec.caption,
                    "renderer": spec.renderer,
                    "message": message,
                }
            )
    return entries


_load_chapter5_packet_assets = _orchestration_mod.load_chapter5_packet_assets


def run_prepare_figures(config_path: Path) -> dict[str, Any]:
    context = load_workspace_context(config_path)
    config = context["config"]
    manifest = context["manifest"]
    workspace_root = context["workspace_root"]

    override_blockers = ai_override_blocking_entries(context["config_path"])
    if override_blockers:
        rendered = ", ".join(f"{item['figure_no']} -> {item['expected_path']}" for item in override_blockers)
        raise RuntimeError(f"missing AI override figure assets; run prepare-ai-figures first: {rendered}")

    diagram_dir = workspace_root / config.get("build", {}).get("diagram_dir", "docs/images")
    resolved_entries = resolve_final_figure_entries(config, manifest, workspace_root)
    if not resolved_entries:
        raise RuntimeError("no figure specs could be generated for this workspace")

    generated: list[dict[str, str]] = []
    existing_figure_map = dict(config.get("figure_map") or {})
    figure_map: dict[str, dict[str, Any]] = {}
    for entry in resolved_entries:
        if entry.spec is None:
            if not entry.ready:
                raise RuntimeError(
                    f"figure {entry.figure_no} requires prepared AI assets before prepare-figures can register it: "
                    f"{entry.blocking_reason or entry.path}"
                )
            figure_map[entry.figure_no] = {
                "caption": entry.caption,
                "path": entry.path,
                "renderer": entry.renderer,
                "spec_hash": entry.spec_hash,
            }
            generated.append(
                {
                    "figure_no": entry.figure_no,
                    "caption": entry.caption,
                    "path": str(entry.output_path),
                    "status": entry.status,
                }
            )
            continue

        spec = entry.spec
        output_path = entry.output_path
        spec_hash = entry.spec_hash
        existing_cfg = (
            existing_figure_map.get(spec.figure_no)
            if isinstance(existing_figure_map.get(spec.figure_no), dict)
            else {}
        )
        relative_output_path = entry.path
        status = "rendered"

        if (
            output_path.exists()
            and existing_cfg.get("spec_hash") == spec_hash
            and existing_cfg.get("path") == relative_output_path
            and has_required_sidecars(spec, workspace_root)
        ):
            status = "cached"
        elif output_path.exists() and _can_adopt_existing_output(spec, output_path) and has_required_sidecars(spec, workspace_root):
            status = "adopted"
        else:
            if spec.renderer == "pillow":
                chapter5_path = workspace_root / config.get("build", {}).get("input_dir", "polished_v3") / "05-系统实现.md"
                project_title = config.get("metadata", {}).get("title") or manifest.get("title", "系统功能结构图")
                render_function_structure_png(
                    project_title,
                    chapter5_path,
                    output_path,
                    heading_l2_re=HEADING_L2_RE,
                    heading_l3_re=HEADING_L3_RE,
                    shorten_label=_shorten_label,
                    root_system_label=_root_system_label,
                )
            elif spec.renderer == "dbdia-er":
                render_dbdia_er_diagram_png(
                    spec,
                    output_path,
                    workspace_root,
                    dbdia_source_root=DBDIA_SOURCE_ROOT,
                    dbdia_antlr_runtime_jar=DBDIA_ANTLR_RUNTIME_JAR,
                    dbdia_compile_stamp=DBDIA_COMPILE_STAMP,
                    dbdia_classes_dir=DBDIA_CLASSES_DIR,
                    dbdia_build_root=DBDIA_BUILD_ROOT,
                    graphviz_render_script=GRAPHVIZ_RENDER_SCRIPT,
                    graphviz_vendor_root=GRAPHVIZ_WASM_VENDOR_ROOT,
                    svg_render_width_px=SVG_RENDER_WIDTH_PX,
                )
            elif spec.renderer == "graphviz-dot":
                render_graphviz_dot_png(
                    spec,
                    output_path,
                    workspace_root,
                    GRAPHVIZ_RENDER_SCRIPT,
                    GRAPHVIZ_WASM_VENDOR_ROOT,
                    SVG_RENDER_WIDTH_PX,
                )
            elif spec.renderer == "use_case":
                _render_use_case_diagram_png(json.loads(spec.code), output_path)
            elif spec.renderer == "pillow-architecture":
                _render_architecture_png(json.loads(spec.code), output_path)
            elif spec.renderer == "plantuml":
                render_plantuml_png(
                    spec,
                    output_path,
                    workspace_root,
                    plantuml_lib_dir=PLANTUML_LIB_DIR,
                    svg_render_width_px=SVG_RENDER_WIDTH_PX,
                )
            elif spec.renderer == "static-image":
                if not spec.source_paths:
                    raise RuntimeError(f"static-image figure {spec.figure_no} is missing source_paths")
                shutil.copyfile(spec.source_paths[0], output_path)
            else:
                raise RuntimeError(f"unsupported figure renderer: {spec.renderer}")
        reference_template_input = build_reference_template_input(spec, config, manifest, workspace_root)
        reference_template_input_relpath = ""
        reference_instantiated_source_relpath = ""
        if reference_template_input is not None:
            sidecar_path = reference_template_input_path(spec, workspace_root)
            sidecar_path.parent.mkdir(parents=True, exist_ok=True)
            write_json(sidecar_path, reference_template_input)
            reference_template_input_relpath = make_relative(sidecar_path, workspace_root)
            instantiated_source_path = instantiate_reference_source(spec, reference_template_input, workspace_root)
            if instantiated_source_path is None:
                candidate_path = reference_instantiated_source_path(spec, workspace_root)
                if candidate_path is not None and candidate_path.exists():
                    reference_instantiated_source_relpath = make_relative(candidate_path, workspace_root)
            else:
                reference_instantiated_source_relpath = make_relative(instantiated_source_path, workspace_root)
        figure_map[spec.figure_no] = {
            "caption": spec.caption,
            "path": relative_output_path,
            "renderer": spec.renderer,
            "spec_hash": spec_hash,
            "diagram_type": spec.diagram_type,
        }
        if spec.reference_record is not None:
            figure_map[spec.figure_no]["reference_library_id"] = spec.reference_record.library_id
            figure_map[spec.figure_no]["reference_diagram_id"] = spec.reference_record.diagram_id
            figure_map[spec.figure_no]["reference_diagram_type"] = spec.reference_record.diagram_type
            figure_map[spec.figure_no]["reference_template_level"] = spec.reference_record.template_level
            figure_map[spec.figure_no]["reference_layout_family"] = spec.reference_record.layout_family
        if reference_template_input_relpath:
            figure_map[spec.figure_no]["reference_template_input"] = reference_template_input_relpath
        if reference_instantiated_source_relpath:
            figure_map[spec.figure_no]["reference_instantiated_source"] = reference_instantiated_source_relpath
        generated.append(
            {
                "figure_no": spec.figure_no,
                "caption": spec.caption,
                "path": str(output_path),
                "status": status,
            }
        )

    staged_chapter5_screenshots = stage_chapter5_test_screenshots(
        workspace_root,
        Path(manifest["project_root"]).resolve(),
        _load_chapter5_packet_assets(workspace_root),
    )

    config["figure_map"] = figure_map
    write_json(context["config_path"], config)

    output_dir = workspace_root / config.get("build", {}).get("output_dir", "word_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_prepare_summary = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "config_path": str(context["config_path"]),
        "diagram_dir": str(diagram_dir),
        "generated_figures": generated,
        "staged_chapter5_screenshots": staged_chapter5_screenshots,
    }
    write_json(output_dir / "figure_prepare_summary.json", figure_prepare_summary)

    materials = material_output_paths(config, workspace_root)
    result = {
        "config_path": str(context["config_path"]),
        "diagram_dir": str(diagram_dir),
        "generated_figures": generated,
        "staged_chapter5_screenshots": staged_chapter5_screenshots,
        "material_pack_json": str(materials["material_pack_json"]),
        "figure_prepare_summary_json": str(output_dir / "figure_prepare_summary.json"),
    }
    return result
