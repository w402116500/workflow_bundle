from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from core.figures.ai_image_generation import ai_figure_output_paths
from core.shared.bundle_version import bundle_version_info
from core.docx.build import resolve_output_docx_path
from core.docformat.facade import _load_document_format_profiles
from core.figures.orchestrator import _build_generic_er_dsl, figure_runtime_blocking_entries
from core.shared.project_common import MATERIAL_SECTION_ORDER, load_workspace_context, read_json, write_json
from core.runtime_state import ACTIVE_WORKSPACE_POINTER_PATH
from core.validation.selftest_assertions import (
    assert_contains as _assert_contains_impl,
    record_assertion as _record_assertion_impl,
    record_path_exists_assertion as _record_path_exists_assertion_impl,
    require as _require_impl,
)
from core.validation.selftest_docx import (
    create_template_fixture_docx as _create_template_fixture_docx_impl,
    docx_paragraph_xml_for_text as _docx_paragraph_xml_for_text_impl,
    duplicate_bookmark_start_ids as _duplicate_bookmark_start_ids_impl,
    extract_docx_image_extents_cm as _extract_docx_image_extents_cm_impl,
    inspect_docx_part as _inspect_docx_part_impl,
    inspect_docx_xml as _inspect_docx_xml_impl,
    sha1_path as _sha1_path_impl,
)
from core.validation.selftest_helpers import (
    default_er_output_name as _default_er_output_name_impl,
    default_plantuml_output_name as _default_plantuml_output_name_impl,
    default_static_output_name as _default_static_output_name_impl,
    enabled_er_specs as _enabled_er_specs_impl,
    enabled_plantuml_specs as _enabled_plantuml_specs_impl,
    enabled_static_specs as _enabled_static_specs_impl,
    figure_no_slug as _figure_no_slug_impl,
    now_iso as _now_iso_impl,
    scan_generic_scope_markers as _scan_generic_scope_markers_impl,
    slugify_name as _slugify_name_impl,
    tail_lines as _tail_lines_impl,
)
from core.validation.selftest_runtime import (
    load_active_workspace_pointer as _load_active_workspace_pointer_impl,
    restore_active_workspace_pointer as _restore_active_workspace_pointer_impl,
    run_command as _run_command_impl,
    with_isolated_active_workspace_pointer as _with_isolated_active_workspace_pointer_impl,
)
from core.validation.selftest_stage_figures import run_figure_runtime_prepare_checks as _run_figure_runtime_prepare_checks_impl
from core.validation.selftest_stage_ai_figures import run_ai_figure_guide_override_checks as _run_ai_figure_guide_override_checks_impl
from core.validation.selftest_stage_chapter_packets import run_chapter_packet_checks as _run_chapter_packet_checks_impl
from core.validation.selftest_stage_template import run_template_backed_build_checks as _run_template_backed_build_checks_impl
from core.validation.selftest_stage_checks import run_bundle_example_readonly_checks as _run_bundle_example_readonly_checks_impl
from core.validation.selftest_workspace_stage import run_workspace_stage as _run_workspace_stage_impl
from core.validation.selftest_orchestrator import (
    run_fixture_stage as _run_fixture_stage_impl,
    run_selftest_suite as _run_selftest_suite_impl,
)


THIS_ROOT = Path(__file__).resolve().parents[2]
if THIS_ROOT.name == "workflow_bundle":
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT
else:
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT / "workflow_bundle" if (THIS_ROOT / "workflow_bundle").exists() else THIS_ROOT

FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "fabric_trace_demo"
CURRENT_WORKSPACE_EXAMPLE_CONFIG = PRIMARY_WORKFLOW_ROOT / "workflow" / "configs" / "current_workspace.json"
SELFTEST_DOCX_NAME = "selftest_release.docx"
CHAPTER5_BRIEF_EXPECTED = [
    "代码截图仅作为可选实现证据插图使用，不编号，不写“图5.x”题注，也不单独形成图题段落。",
    "若使用代码截图，只能作为可选实现证据，并且必须紧跟在对应的后端或前端代码块之后插入，不能单独生成“关键代码截图”小节。",
]
CHAPTER5_PACKET_EXPECTED = [
    "Code screenshots in chapter 5 are optional inline implementation evidence only; do not assign figure numbers, `图5.x` captions, or separate caption paragraphs to them.",
    "If code screenshots are used, treat them as optional evidence only, insert them immediately after the matching backend or frontend code block inside that same subfunction, and do not create a standalone `关键代码截图` subsection.",
]
CHAPTER6_BRIEF_EXPECTED = [
    "第 6 章按样稿式测试章节来写，不写成压缩版测试总结。",
    "6.1 环境配置、6.2 功能测试、6.3 非功能测试均应优先保留真实表格。",
]
CHAPTER6_PACKET_EXPECTED = [
    "For chapter 6, keep a full thesis testing chapter structure rather than a compressed summary style.",
    "Section 6.2 must keep one dedicated function-test subsection per core module, and each subsection must contain its required table as an actual markdown table before the explanatory paragraph.",
]
SELFTEST_ER_DSL = """实体甲(_实体甲编号_, 实体甲名称)\n实体乙(_实体乙编号_, 实体乙名称)\n\n实体甲 --- 1 --- < 关联 > --- N --- 实体乙\n"""
SELFTEST_GENERIC_ER_TABLE_DETAILS = [
    {
        "table": "device",
        "columns": [
            {"name": "device_id", "is_primary": True},
            {"name": "device_name", "is_primary": False},
        ],
    },
    {
        "table": "alert",
        "columns": [
            {"name": "alert_id", "is_primary": True},
            {"name": "device_id", "is_primary": False},
        ],
    },
    {
        "table": "work_order",
        "columns": [
            {"name": "order_id", "is_primary": True},
            {"name": "device_id", "is_primary": False},
            {"name": "source_alert_id", "is_primary": False},
        ],
    },
    {
        "table": "part_replacement",
        "columns": [
            {"name": "record_id", "is_primary": True},
            {"name": "order_id", "is_primary": False},
            {"name": "device_id", "is_primary": False},
        ],
    },
    {
        "table": "monitor_record",
        "columns": [
            {"name": "record_id", "is_primary": True},
            {"name": "device_id", "is_primary": False},
        ],
    },
]
GENERIC_SCOPE_PROHIBITED_MARKERS = (
    "cqcst" + "-undergrad-zh",
    "workflow/templates/" + "docx",
    "front_matter.cover_" + "pages",
    "template_layout_" + "source",
    "\u91cd\u5e86\u57ce\u5e02\u79d1\u6280\u5b66\u9662",
)
GENERIC_SCOPE_TEXT_SUFFIXES = {".py", ".md", ".json", ".sh", ".ps1", ".txt"}


class SelftestFailure(RuntimeError):
    pass


def _now_iso() -> str:
    return _now_iso_impl(datetime.now)


def _slugify_name(text: str) -> str:
    return _slugify_name_impl(text)


def _tail_lines(text: str, limit: int = 20) -> list[str]:
    return _tail_lines_impl(text, limit)


def _iter_generic_scope_files(root: Path) -> list[Path]:
    from core.validation.selftest_helpers import iter_generic_scope_files as _iter_generic_scope_files_impl

    return _iter_generic_scope_files_impl(root, generic_scope_text_suffixes=GENERIC_SCOPE_TEXT_SUFFIXES)


def _scan_generic_scope_markers(root: Path) -> list[dict[str, str]]:
    return _scan_generic_scope_markers_impl(
        root,
        generic_scope_prohibited_markers=GENERIC_SCOPE_PROHIBITED_MARKERS,
        generic_scope_text_suffixes=GENERIC_SCOPE_TEXT_SUFFIXES,
    )


def _run_command(command: list[str], log_basename: str, logs_dir: Path) -> tuple[dict[str, Any], str, str]:
    return _run_command_impl(command, log_basename, logs_dir, tail_lines_fn=_tail_lines)


def _with_isolated_active_workspace_pointer(pointer_path: Path):
    return _with_isolated_active_workspace_pointer_impl(pointer_path)


def _require(condition: bool, message: str) -> None:
    return _require_impl(condition, message, failure_cls=SelftestFailure)


def _assert_contains(text: str, expected: str, label: str) -> dict[str, Any]:
    return _assert_contains_impl(text, expected, label)


def _record_assertion(stage: dict[str, Any], label: str, ok: bool, actual: Any, failure_message: str) -> None:
    return _record_assertion_impl(stage, label, ok, actual, failure_message, require_fn=_require)


def _record_path_exists_assertion(stage: dict[str, Any], label: str, path: Path, failure_message: str) -> None:
    return _record_path_exists_assertion_impl(stage, label, path, failure_message, require_fn=_require)


def _figure_no_slug(text: str) -> str:
    return _figure_no_slug_impl(text)


def _default_er_output_name(figure_no: str) -> str:
    return _default_er_output_name_impl(figure_no)


def _default_plantuml_output_name(figure_no: str) -> str:
    return _default_plantuml_output_name_impl(figure_no)


def _default_static_output_name(figure_no: str) -> str:
    return _default_static_output_name_impl(figure_no)


def _enabled_er_specs(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return _enabled_er_specs_impl(config)


def _enabled_plantuml_specs(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return _enabled_plantuml_specs_impl(config)


def _enabled_static_specs(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return _enabled_static_specs_impl(config)


def _inspect_docx_xml(docx_path: Path) -> str:
    return _inspect_docx_xml_impl(docx_path)


def _inspect_docx_part(docx_path: Path, member: str) -> str:
    return _inspect_docx_part_impl(docx_path, member)


def _docx_paragraph_xml_for_text(docx_xml: str, text: str) -> str:
    return _docx_paragraph_xml_for_text_impl(docx_xml, text)


def _duplicate_bookmark_start_ids(docx_xml: str) -> list[str]:
    return _duplicate_bookmark_start_ids_impl(docx_xml)


def _sha1_path(path: Path) -> str:
    return _sha1_path_impl(path)


def _create_template_fixture_docx(path: Path) -> None:
    return _create_template_fixture_docx_impl(path)


def _extract_docx_image_extents_cm(docx_xml: str) -> list[tuple[float, float]]:
    return _extract_docx_image_extents_cm_impl(docx_xml)


def _bundle_cli_path() -> Path:
    return PRIMARY_WORKFLOW_ROOT / "tools" / "cli.py"


def _load_active_workspace_pointer() -> tuple[bool, bytes]:
    return _load_active_workspace_pointer_impl(ACTIVE_WORKSPACE_POINTER_PATH)


def _restore_active_workspace_pointer(existed: bool, content: bytes) -> None:
    return _restore_active_workspace_pointer_impl(ACTIVE_WORKSPACE_POINTER_PATH, existed, content)


def _run_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_fixture_stage_impl(
        out_root,
        cli_path=_bundle_cli_path(),
        python_executable=sys.executable,
        fixture_project_root=FIXTURE_PROJECT_ROOT,
        current_workspace_example_config=CURRENT_WORKSPACE_EXAMPLE_CONFIG,
        material_section_order=MATERIAL_SECTION_ORDER,
        selftest_er_dsl=SELFTEST_ER_DSL,
        selftest_generic_er_table_details=SELFTEST_GENERIC_ER_TABLE_DETAILS,
        chapter5_brief_expected=CHAPTER5_BRIEF_EXPECTED,
        chapter5_packet_expected=CHAPTER5_PACKET_EXPECTED,
        chapter6_brief_expected=CHAPTER6_BRIEF_EXPECTED,
        chapter6_packet_expected=CHAPTER6_PACKET_EXPECTED,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        with_isolated_active_workspace_pointer=_with_isolated_active_workspace_pointer,
        require_fn=_require,
        run_command_fn=_run_command,
        record_path_exists_assertion_fn=_record_path_exists_assertion,
        record_assertion_fn=_record_assertion,
        read_json=read_json,
        write_json=write_json,
        load_workspace_context=load_workspace_context,
        run_bundle_example_readonly_checks_fn=_run_bundle_example_readonly_checks_impl,
        run_figure_runtime_prepare_checks_fn=_run_figure_runtime_prepare_checks_impl,
        run_template_backed_build_checks_fn=_run_template_backed_build_checks_impl,
        load_document_format_profiles_fn=_load_document_format_profiles,
        create_template_fixture_docx_fn=_create_template_fixture_docx,
        sha1_path_fn=_sha1_path,
        inspect_docx_xml_fn=_inspect_docx_xml,
        docx_paragraph_xml_for_text_fn=_docx_paragraph_xml_for_text,
        inspect_docx_part_fn=_inspect_docx_part,
        duplicate_bookmark_start_ids_fn=_duplicate_bookmark_start_ids,
        run_ai_figure_guide_override_checks_fn=_run_ai_figure_guide_override_checks_impl,
        ai_figure_output_paths_fn=ai_figure_output_paths,
        run_chapter_packet_checks_fn=_run_chapter_packet_checks_impl,
        default_er_output_name_fn=_default_er_output_name,
        default_plantuml_output_name_fn=_default_plantuml_output_name,
        build_generic_er_dsl_fn=_build_generic_er_dsl,
        figure_runtime_blocking_entries_fn=figure_runtime_blocking_entries,
        slugify_name_fn=_slugify_name,
        assert_contains_fn=_assert_contains,
        failure_cls=SelftestFailure,
    )


def _run_workspace_stage(config_path: Path, out_root: Path) -> dict[str, Any]:
    return _run_workspace_stage_impl(
        config_path,
        out_root,
        cli_path=cli_path,
        python_executable=sys.executable,
        selftest_docx_name=SELFTEST_DOCX_NAME,
        run_command_fn=_run_command,
        require_fn=_require,
        record_assertion_fn=_record_assertion,
        record_path_exists_assertion_fn=_record_path_exists_assertion,
        load_workspace_context=load_workspace_context,
        read_json=read_json,
        resolve_output_docx_path_fn=resolve_output_docx_path,
        enabled_static_specs_fn=_enabled_static_specs,
        enabled_er_specs_fn=_enabled_er_specs,
        enabled_plantuml_specs_fn=_enabled_plantuml_specs,
        default_static_output_name_fn=_default_static_output_name,
        default_er_output_name_fn=_default_er_output_name,
        default_plantuml_output_name_fn=_default_plantuml_output_name,
        inspect_docx_xml_fn=_inspect_docx_xml,
        extract_docx_image_extents_cm_fn=_extract_docx_image_extents_cm,
    )


def run_selftest(workspace_config: Path | None = None, out_root: Path | None = None) -> dict[str, Any]:
    return _run_selftest_suite_impl(
        workspace_config=workspace_config,
        out_root=out_root,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        bundle_version_info_fn=bundle_version_info,
        now_iso_fn=_now_iso,
        load_active_workspace_pointer_fn=_load_active_workspace_pointer,
        restore_active_workspace_pointer_fn=_restore_active_workspace_pointer,
        write_json=write_json,
        scan_generic_scope_markers_fn=_scan_generic_scope_markers,
        run_fixture_stage_fn=_run_fixture_stage,
        run_workspace_stage_fn=_run_workspace_stage,
        failure_cls=SelftestFailure,
    )
