from __future__ import annotations

import hashlib
import json
import shutil
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from core.figures.ai_image_generation import (
    ai_figure_output_paths,
    ai_override_blocking_entries,
    resolved_ai_figure_entries,
    _enabled_ai_specs,
)
from core.figures import integration as _orchestration_mod
from core.figures.payloads import (
    _build_sequence_payload,
    _build_use_case_payload,
    _root_system_label,
    _sequence_payload_to_plantuml,
)
from core.figures.renderers import (
    dbdia_runtime_issue_messages,
    has_required_sidecars,
    plantuml_runtime_issue_messages,
    render_reference_source_png,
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

SVG_RENDER_WIDTH_PX = 1665
AI_REQUIRED_FIGURE_NUMBERS = frozenset({"3.1", "4.1", "4.3", "4.4", "4.5", "5.1"})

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

    project_profile_path = writing_output_paths(config, workspace_root)["project_profile_json"]
    project_profile = _load_project_profile(config, workspace_root)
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
    generic_er_spec = _build_generic_er_spec(config, manifest, workspace_root, FigureSpec)
    if generic_er_spec is not None:
        specs.append(generic_er_spec)
    specs.append(
        FigureSpec(
            "4.6",
            "图4.6 关键交互时序图",
            "generated/fig4-6-sequence-diagram.png",
            _sequence_payload_to_plantuml(sequence_payload),
            renderer="reference-source",
            source_paths=(project_profile_path,) if project_profile_path.exists() else (),
            diagram_type="sequence_diagram",
            reference_record=_reference_record("sequence_diagram"),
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


def _required_ai_figure_defaults(config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path) -> dict[str, dict[str, Any]]:
    project_profile = _load_project_profile(config, workspace_root)
    profile_metadata = (project_profile.get("metadata") or {}) if isinstance(project_profile, dict) else {}
    domain_key = str(profile_metadata.get("domain_key") or "").strip().lower() or "general_system"
    use_case_payload = _build_use_case_payload(config, manifest, workspace_root, project_profile) or {}

    flow_intents: dict[str, str]
    if domain_key == "traceability":
        flow_intents = {
            "4.3": "绘制论文黑白技术流程图，表达批次建档与初始化主流程。",
            "4.4": "绘制论文黑白技术流程图，表达加工记录与流转登记主流程。",
            "4.5": "绘制论文黑白技术流程图，表达追溯查询与结果反馈主流程。",
        }
    else:
        flow_intents = {
            "4.3": "绘制论文黑白技术流程图，表达核心业务受理主流程。",
            "4.4": "绘制论文黑白技术流程图，表达权限校验与状态处理主流程。",
            "4.5": "绘制论文黑白技术流程图，表达查询、反馈与结果展示主流程。",
        }

    actor_label = ""
    left_clusters = list(use_case_payload.get("left_clusters") or [])
    if left_clusters:
        actor_label = str((left_clusters[0] or {}).get("actor") or "").strip()
    use_case_intent = (
        "绘制传统论文黑白 UML 用例图，严格使用参与者、小人、系统边界框、椭圆用例与 include/extend 关系。"
    )
    if actor_label:
        use_case_intent += f" 当前主参与者为“{actor_label}”，请优先围绕该角色组织主用例。"

    system_name = _root_system_label(str(config.get("metadata", {}).get("title") or manifest.get("title") or "系统").strip())
    return {
        "3.1": {
            "caption": "图3.1 系统用例图",
            "chapter": "第三章 需求分析",
            "diagram_type": "use_case",
            "intent": use_case_intent,
        },
        "4.1": {
            "caption": "图4.1 系统总体架构图",
            "chapter": "第四章 系统设计",
            "diagram_type": "system_architecture",
            "intent": (
                f"绘制 {system_name} 的论文黑白总体架构图，采用分层结构，自上而下展示用户层、前端层、服务层与数据支撑层，"
                "版式应接近传统本科毕业论文中的技术架构图。"
            ),
        },
        "4.3": {
            "caption": "图4.3 核心业务流程图一",
            "chapter": "第四章 系统设计",
            "diagram_type": "flowchart",
            "intent": flow_intents["4.3"],
        },
        "4.4": {
            "caption": "图4.4 核心业务流程图二",
            "chapter": "第四章 系统设计",
            "diagram_type": "flowchart",
            "intent": flow_intents["4.4"],
        },
        "4.5": {
            "caption": "图4.5 核心业务流程图三",
            "chapter": "第四章 系统设计",
            "diagram_type": "flowchart",
            "intent": flow_intents["4.5"],
        },
        "5.1": {
            "caption": "图5.1 系统功能结构图",
            "chapter": "第五章 系统实现",
            "diagram_type": "function_structure",
            "intent": (
                f"绘制 {system_name} 的论文黑白功能结构图，只允许三层结构：顶层系统名称、中层一级功能模块、底层子功能模块，"
                "严格保持论文功能结构图版式，不得增加角色层、技术层、数据层或额外分组层。"
            ),
        },
    }


def _missing_required_ai_entries(config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path) -> list[dict[str, Any]]:
    defaults = _required_ai_figure_defaults(config, manifest, workspace_root)
    enabled_specs = _enabled_ai_specs(config, workspace_root)
    ai_entries = resolved_ai_figure_entries(config, workspace_root)
    explicit_static_specs = _build_configured_static_specs(config, workspace_root, FigureSpec)
    missing: list[dict[str, Any]] = []
    for figure_no in sorted(AI_REQUIRED_FIGURE_NUMBERS):
        static_spec = explicit_static_specs.get(figure_no)
        if static_spec is not None and static_spec.override_builtin:
            continue
        spec = enabled_specs.get(figure_no)
        entry = ai_entries.get(figure_no)
        if entry and entry.get("builtin_override"):
            continue
        default_spec = defaults[figure_no]
        reason = "required-ai-mainline-not-ready"
        image_generation = config.get("image_generation") if isinstance(config.get("image_generation"), dict) else {}
        detail = "missing enabled ai_figure_specs entry"
        if image_generation.get("enabled") is False:
            detail = "image_generation.enabled is false"
        if spec and not spec.get("override_builtin"):
            detail = "override_builtin is false"
        elif spec and entry and not entry.get("ready"):
            detail = entry.get("blocking_reason") or "prepared AI image is missing"
        output_rel = str((entry or {}).get("path") or "")
        if not output_rel:
            output_rel, _ = ai_figure_output_paths(config, workspace_root, figure_no)
        missing.append(
            {
                "figure_no": figure_no,
                "caption": default_spec["caption"],
                "chapter": default_spec["chapter"],
                "diagram_type": default_spec["diagram_type"],
                "intent": default_spec["intent"],
                "expected_path": output_rel,
                "reason": reason,
                "detail": detail,
            }
        )
    return missing


def required_ai_mainline_blocking_entries(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
) -> list[dict[str, Any]]:
    return _missing_required_ai_entries(config, manifest, workspace_root)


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
        if spec.renderer == "reference-source":
            source_format = str(getattr(getattr(spec, "reference_record", None), "source_format", "") or "").strip().lower()
            if source_format == "drawio":
                messages = [
                    "drawio reference-source rendering has been retired from the formal figure pipeline; "
                    "use ai_figure_specs + prepare-ai-figures for drawio-family thesis figures, "
                    "or register an explicit PNG through static_figure_specs."
                ]
            elif source_format == "dbdia":
                messages = _dbdia_runtime_issue_messages()
            elif source_format == "plantuml":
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
        rendered = ", ".join(
            (
                f"{item['figure_no']} -> {item['expected_path']} "
                f"({item.get('reason') or 'blocked'}"
                f"{': ' + str(item.get('detail')) if item.get('detail') else ''})"
            )
            for item in override_blockers
        )
        raise RuntimeError(f"missing AI mainline figure assets; run prepare-ai-figures first: {rendered}")

    missing_required_ai = _missing_required_ai_entries(config, manifest, workspace_root)
    if missing_required_ai:
        rendered = "; ".join(
            f"{item['figure_no']} {item['caption']} [{item['diagram_type']}] -> {item['detail']}"
            for item in missing_required_ai
        )
        raise RuntimeError(
            "drawio family figures are now AI-only and must be prepared via ai_figure_specs + prepare-ai-figures before "
            f"prepare-figures can continue: {rendered}"
        )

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
        reference_template_input = build_reference_template_input(spec, config, manifest, workspace_root)
        reference_template_input_relpath = ""
        reference_instantiated_source_relpath = ""
        instantiated_source_path: Path | None = None
        if reference_template_input is not None:
            sidecar_path = reference_template_input_path(spec, workspace_root)
            sidecar_path.parent.mkdir(parents=True, exist_ok=True)
            write_json(sidecar_path, reference_template_input)
            reference_template_input_relpath = make_relative(sidecar_path, workspace_root)
            instantiated_source_path = instantiate_reference_source(spec, reference_template_input, workspace_root)
            if instantiated_source_path is None:
                candidate_path = reference_instantiated_source_path(spec, workspace_root)
                if candidate_path is not None and candidate_path.exists():
                    instantiated_source_path = candidate_path
            if instantiated_source_path is not None and instantiated_source_path.exists():
                reference_instantiated_source_relpath = make_relative(instantiated_source_path, workspace_root)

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
            if spec.renderer == "reference-source":
                if instantiated_source_path is None or not instantiated_source_path.exists():
                    raise RuntimeError(f"reference-source figure {spec.figure_no} is missing instantiated source")
                render_reference_source_png(
                    instantiated_source_path,
                    output_path,
                    workspace_root,
                    dbdia_source_root=DBDIA_SOURCE_ROOT,
                    dbdia_antlr_runtime_jar=DBDIA_ANTLR_RUNTIME_JAR,
                    dbdia_compile_stamp=DBDIA_COMPILE_STAMP,
                    dbdia_classes_dir=DBDIA_CLASSES_DIR,
                    dbdia_build_root=DBDIA_BUILD_ROOT,
                    graphviz_render_script=GRAPHVIZ_RENDER_SCRIPT,
                    graphviz_vendor_root=GRAPHVIZ_WASM_VENDOR_ROOT,
                    plantuml_lib_dir=PLANTUML_LIB_DIR,
                    svg_render_width_px=SVG_RENDER_WIDTH_PX,
                    render_options=spec.render_options,
                    reference_record=spec.reference_record,
                )
            elif spec.renderer == "static-image":
                if not spec.source_paths:
                    raise RuntimeError(f"static-image figure {spec.figure_no} is missing source_paths")
                shutil.copyfile(spec.source_paths[0], output_path)
            else:
                raise RuntimeError(f"unsupported figure renderer: {spec.renderer}")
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
