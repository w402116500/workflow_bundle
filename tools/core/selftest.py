from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from core.figures.ai_image_generation import (
    AI_FIGURE_PROMPT_CONTRACT_VERSION,
    ai_figure_output_paths,
    resolved_ai_figure_entries,
)
from core.figures.payloads import _build_use_case_payload
from core.authoring.chapter_profile import _chapter5_screenshot_module_order, build_project_profile, derive_roles
from core.shared.bundle_version import bundle_version_info
from core.docx.build import resolve_output_docx_path
from core.docformat.facade import _load_document_format_profiles
from core.figures.orchestrator import figure_runtime_blocking_entries
from core.figures.specs import (
    _backend_entity_class_details,
    _build_generic_er_dsl,
    _er_relationship_label,
    _frontend_api_entity_details,
    _normalize_frontend_api_resource,
    _parse_sql_table_details,
    _select_sql_er_table_details,
    _translate_identifier_label,
)
from core.figures.reference_library import load_reference_library_records, summarize_reference_library
from core.intake import detect_source_paths, detect_stack
from core.shared.project_common import MATERIAL_SECTION_ORDER, load_workspace_context, read_json, write_json
from core.shared.semantic_profile import empty_semantic_profile, load_semantic_profile
from core.runtime_state import ACTIVE_WORKSPACE_POINTER_PATH
from core.workspace_checks import run_workspace_check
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
from core.extraction.specs import page_role_candidates, role_alias_groups, role_patterns
from core.extraction.discovery import add_evidence as _add_evidence_impl
from core.extraction.sources import extract_sql_tables as _extract_sql_tables_impl
from core.extraction.summaries import (
    extract_business_flows as _extract_business_flows_impl,
    extract_roles as _extract_roles_impl,
    normalize_role_labels as _normalize_role_labels_impl,
)
from core.extraction.compatibility_domain_packs import ROLE_DOMAIN_ORDERS


THIS_ROOT = Path(__file__).resolve().parents[2]
if THIS_ROOT.name == "workflow_bundle":
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT
else:
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT / "workflow_bundle" if (THIS_ROOT / "workflow_bundle").exists() else THIS_ROOT

FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "fabric_trace_demo"
GENERAL_SYSTEM_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_system_demo"
GENERAL_LIBRARY_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_library_demo"
GENERAL_REPAIR_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_repair_demo"
GENERAL_RESERVATION_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_reservation_demo"
GENERAL_DORMITORY_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_dormitory_demo"
GENERAL_DASHBOARD_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_dashboard_demo"
GENERAL_APPROVAL_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_approval_demo"
GENERAL_ANALYTICS_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_analytics_demo"
GENERAL_CROSS_APPROVAL_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_cross_approval_demo"
GENERAL_PUBLIC_SERVICE_FIXTURE_PROJECT_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "general_public_service_demo"
FIXTURE_PROFILE_EXAMPLES_ROOT = PRIMARY_WORKFLOW_ROOT / "workflow" / "fixtures" / "profile_examples"
GENERAL_SYSTEM_MODULE_FAMILIES = ["identity", "service", "content", "query", "security"]
GENERAL_SYSTEM_TEST_TABLE_FAMILIES = [
    "identity-test-table",
    "service-test-table",
    "content-test-table",
    "query-test-table",
    "security-test-table",
    "core-flow-test-table",
    "nonfunctional-test-table",
]
AI_MAINLINE_FIGURES = ("3.1", "4.1", "4.3", "4.4", "4.5", "5.1")
FIXTURE_SEMANTIC_PROFILE_JSON = "semantic_profile.json"


def _write_offline_ai_fixture_image(path: Path, figure_no: str, size: tuple[int, int] = (1200, 800)) -> None:
    width, height = size
    image = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(image)
    margin = 80
    draw.rectangle((margin, margin, width - margin, height - margin), outline=(0, 0, 0), width=4)
    draw.line((margin, 180, width - margin, 180), fill=(0, 0, 0), width=3)
    for index in range(4):
        x0 = margin + 90 + index * 250
        y0 = 270
        x1 = x0 + 170
        y1 = y0 + 90
        draw.rectangle((x0, y0, x1, y1), outline=(0, 0, 0), width=3)
        draw.line((x0 + 85, 180, x0 + 85, y0), fill=(0, 0, 0), width=3)
        for child_index in range(3):
            cy0 = 450 + child_index * 75
            cy1 = cy0 + 42
            draw.rectangle((x0 + 15, cy0, x1 - 15, cy1), outline=(0, 0, 0), width=2)
            draw.line((x0 + 85, y1, x0 + 85, cy0), fill=(0, 0, 0), width=2)
    draw.text((margin + 20, margin + 25), f"AI fixture {figure_no}", fill=(0, 0, 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", compress_level=0)


def _prepare_offline_ai_mainline_assets(config_path: Path, workspace_root: Path) -> None:
    config = read_json(config_path)
    image_generation = dict(config.get("image_generation") or {})
    image_generation["enabled"] = True
    config["image_generation"] = image_generation
    ai_specs = dict(config.get("ai_figure_specs") or {})
    for figure_no in AI_MAINLINE_FIGURES:
        spec = dict(ai_specs.get(figure_no) or {})
        spec["enabled"] = True
        spec["override_builtin"] = True
        ai_specs[figure_no] = spec
        _, output_path = ai_figure_output_paths(config, workspace_root, figure_no)
        if not output_path.exists():
            _write_offline_ai_fixture_image(output_path, figure_no)
    config["ai_figure_specs"] = ai_specs
    write_json(config_path, config)

    manifest_path = workspace_root / "docs" / "images" / "generated_ai" / "prompt_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    existing = read_json(manifest_path) if manifest_path.exists() else {"schema_version": 1, "figures": {}}
    figures = dict(existing.get("figures") or {})
    ai_entries = resolved_ai_figure_entries(config, workspace_root)
    for figure_no in AI_MAINLINE_FIGURES:
        rel, _ = ai_figure_output_paths(config, workspace_root, figure_no)
        entry = ai_entries.get(figure_no) or {}
        figures[figure_no] = {
            "figure_no": figure_no,
            "caption": str(((config.get("ai_figure_specs") or {}).get(figure_no) or {}).get("caption") or f"图{figure_no} AI 图"),
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "path": rel,
            "prompt": str(entry.get("prompt") or ""),
            "spec_hash": str(entry.get("spec_hash") or ""),
            "status": "generated",
            "override_builtin": True,
        }
    write_json(
        manifest_path,
        {
            "schema_version": 1,
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "provider": str(image_generation.get("provider", "") or ""),
            "base_url": str(image_generation.get("base_url", "") or ""),
            "output_dir": "docs/images/generated_ai",
            "figures": figures,
        },
    )
GENERAL_SYSTEM_FIXTURE_COVERAGE = [
    {
        "stage_name": "general_system_fixture",
        "fixture_slug": "general_system_demo",
        "fixture_title": "Workflow Bundle General System Fixture",
        "project_family": "asset-management",
        "coverage_focus": [
            "core CRUD information-system baseline",
            "asset records and ownership state",
            "campus administration style ordinary workflow",
        ],
    },
    {
        "stage_name": "general_library_fixture",
        "fixture_slug": "general_library_demo",
        "fixture_title": "Workflow Bundle General Library Fixture",
        "project_family": "library-management",
        "coverage_focus": [
            "catalog and inventory management",
            "borrow and return service flow",
            "query-driven circulation records",
        ],
    },
    {
        "stage_name": "general_repair_fixture",
        "fixture_slug": "general_repair_demo",
        "fixture_title": "Workflow Bundle General Repair Fixture",
        "project_family": "repair-work-order",
        "coverage_focus": [
            "ticket submission and dispatch",
            "status circulation and processing feedback",
            "service-operation ordinary workflow",
        ],
    },
    {
        "stage_name": "general_reservation_fixture",
        "fixture_slug": "general_reservation_demo",
        "fixture_title": "Workflow Bundle General Reservation Fixture",
        "project_family": "reservation-booking",
        "coverage_focus": [
            "time-slot booking workflow",
            "capacity and availability feedback",
            "reservation-oriented result query",
        ],
    },
    {
        "stage_name": "general_dormitory_fixture",
        "fixture_slug": "general_dormitory_demo",
        "fixture_title": "Workflow Bundle General Dormitory Fixture",
        "project_family": "dormitory-property",
        "coverage_focus": [
            "property and accommodation administration",
            "logistics-style campus operations",
            "resident query and feedback loop",
        ],
    },
    {
        "stage_name": "general_dashboard_fixture",
        "fixture_slug": "general_dashboard_demo",
        "fixture_title": "Workflow Bundle General Dashboard Fixture",
        "project_family": "dashboard-backoffice",
        "coverage_focus": [
            "analytics-first backoffice workflow",
            "dashboard publication and warning rules",
            "report query and export feedback",
        ],
    },
    {
        "stage_name": "general_approval_fixture",
        "fixture_slug": "general_approval_demo",
        "fixture_title": "Workflow Bundle General Approval Fixture",
        "project_family": "approval-workflow",
        "coverage_focus": [
            "template and approval-node maintenance",
            "submit, approve, reject, and resubmit flow",
            "approval-first progress query and result feedback",
        ],
    },
    {
        "stage_name": "general_analytics_fixture",
        "fixture_slug": "general_analytics_demo",
        "fixture_title": "Workflow Bundle General Analytics Fixture",
        "project_family": "analytics-heavy-backoffice",
        "coverage_focus": [
            "analytics-heavy information system beyond dashboard publishing",
            "indicator catalogs, warnings, and report export",
            "decision-support ordinary workflow",
        ],
    },
    {
        "stage_name": "general_cross_approval_fixture",
        "fixture_slug": "general_cross_approval_demo",
        "fixture_title": "Workflow Bundle General Cross Approval Fixture",
        "project_family": "multi-step-cross-department-approval",
        "coverage_focus": [
            "multi-step approval system with role escalation",
            "parallel countersign and cross-department routing",
            "approval progress query and resubmission feedback",
        ],
    },
    {
        "stage_name": "general_public_service_fixture",
        "fixture_slug": "general_public_service_demo",
        "fixture_title": "Workflow Bundle General Public Service Fixture",
        "project_family": "non-campus-public-service",
        "coverage_focus": [
            "non-campus public-service systems with weaker teacher-student role symmetry",
            "citizen, customer-service, and operations roles",
            "service request assignment, handling, and evaluation",
        ],
    },
]


def _fixture_semantic_profile_path(project_root: Path) -> Path:
    return project_root / FIXTURE_SEMANTIC_PROFILE_JSON


def _profile_example_path(name: str) -> Path:
    return FIXTURE_PROFILE_EXAMPLES_ROOT / f"{name}.semantic_profile.json"


def _load_fixture_semantic_profile(project_root: Path) -> dict[str, Any]:
    profile_path = _fixture_semantic_profile_path(project_root)
    if not profile_path.exists():
        return {}
    return read_json(profile_path)


def _load_profile_example(name: str) -> dict[str, Any]:
    return read_json(_profile_example_path(name))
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


def _record_role_alias_activation_assertions(stage: dict[str, Any]) -> None:
    legacy_page_names = ["DoctorDashboard.vue", "PatientRecordPage.vue", "ProducerTracePage.vue"]
    default_roles, default_evidence = _extract_roles_impl(
        [],
        legacy_page_names,
        THIS_ROOT,
        role_patterns=role_patterns(include_legacy=False),
        page_role_candidates=page_role_candidates(include_legacy=False),
        add_evidence=lambda *args, **kwargs: None,
    )
    default_labels = _normalize_role_labels_impl(
        default_roles,
        default_evidence,
        "general_system",
        role_alias_groups=role_alias_groups(include_legacy=False),
        role_domain_orders=ROLE_DOMAIN_ORDERS,
    )
    legacy_roles, legacy_evidence = _extract_roles_impl(
        [],
        legacy_page_names,
        THIS_ROOT,
        role_patterns=role_patterns(include_legacy=True),
        page_role_candidates=page_role_candidates(include_legacy=True),
        add_evidence=lambda *args, **kwargs: None,
    )
    legacy_labels = _normalize_role_labels_impl(
        legacy_roles,
        legacy_evidence,
        "health_record",
        role_alias_groups=role_alias_groups(include_legacy=True),
        role_domain_orders=ROLE_DOMAIN_ORDERS,
    )
    _record_assertion(
        stage,
        "role_alias_default_no_legacy_page_roles",
        not ({"患者", "医生", "生产方"} & set(default_labels)),
        {"roles": default_roles, "labels": default_labels},
        "default ordinary-system role extraction still activates legacy health/traceability page roles",
    )
    _record_assertion(
        stage,
        "role_alias_legacy_gate_keeps_compatibility_roles",
        {"患者", "医生"}.issubset(set(legacy_labels)),
        {"roles": legacy_roles, "labels": legacy_labels},
        "explicit legacy role extraction no longer keeps health-record compatibility roles",
    )


def _record_chapter_hint_activation_assertions(stage: dict[str, Any]) -> None:
    material_pack = {
        "sections": {
            "roles_permissions": {
                "summary": [
                    "系统包含 patient、doctor、producer 等历史兼容领域词，但普通系统默认不应据此生成旧领域角色。",
                ]
            }
        }
    }
    default_roles = derive_roles(material_pack, include_legacy_aliases=False)
    legacy_roles = derive_roles(material_pack, include_legacy_aliases=True)
    health_profile = _load_profile_example("health_record")
    health_project_profile = build_project_profile(
        {
            "title": "Health Record Explicit Profile Fixture",
            "chain_platform": "fabric",
            "project_capabilities": {"blockchain": True},
        },
        {"sections": {}},
        health_profile,
    )
    health_chapter5_assets = (
        health_project_profile.get("chapter_profile", {})
        .get("05-系统实现.md", {})
        .get("required_assets", [])
    )
    modules = [
        {"key": "identity", "label": "用户与身份管理", "subfunctions": []},
        {"key": "service", "label": "服务管理", "subfunctions": []},
        {"key": "legacy", "label": "溯源码管理", "subfunctions": []},
    ]
    default_order = _chapter5_screenshot_module_order(modules, include_legacy_hints=False)
    legacy_order = _chapter5_screenshot_module_order(modules, include_legacy_hints=True)
    _record_assertion(
        stage,
        "chapter_hint_default_no_legacy_role_aliases",
        not ({"患者", "医生", "生产方"} & set(default_roles)),
        default_roles,
        "default chapter role derivation still activates legacy health/traceability aliases",
    )
    _record_assertion(
        stage,
        "chapter_hint_legacy_gate_keeps_legacy_role_aliases",
        {"患者", "医生", "生产方"}.issubset(set(legacy_roles)),
        legacy_roles,
        "explicit legacy chapter role derivation no longer keeps compatibility aliases",
    )
    _record_assertion(
        stage,
        "chapter_hint_default_no_trace_priority",
        default_order[:2] == [0, 1],
        default_order,
        "default Chapter 5 screenshot module order still prioritizes legacy trace modules",
    )
    _record_assertion(
        stage,
        "chapter_hint_legacy_gate_keeps_trace_priority",
        default_order != legacy_order and legacy_order[:2] == [0, 2],
        {"default": default_order, "legacy": legacy_order},
        "explicit legacy Chapter 5 screenshot ordering no longer prioritizes trace modules",
    )
    _record_assertion(
        stage,
        "chapter_hint_health_record_profile_example_keeps_compatibility_contract",
        (health_project_profile.get("metadata") or {}).get("domain_key") == "health_record"
        and {"患者", "医生"}.issubset(set(health_project_profile.get("roles") or []))
        and any("健康档案" in str(module.get("label") or "") for module in health_project_profile.get("core_modules") or [])
        and any("档案" in str(asset.get("section") or "") or "医生" in str(asset.get("section") or "") for asset in health_chapter5_assets),
        {
            "metadata": health_project_profile.get("metadata"),
            "roles": health_project_profile.get("roles"),
            "modules": health_project_profile.get("core_modules"),
            "chapter5_assets": health_chapter5_assets,
        },
        "explicit health-record profile example no longer activates the legacy health-record chapter contract",
    )


def _record_figure_semantic_compatibility_assertions(stage: dict[str, Any]) -> None:
    default_label = _translate_identifier_label("exam_record", "实体", enable_builtin_domain_packs=False)
    legacy_label = _translate_identifier_label("exam_record", "实体", enable_builtin_domain_packs=True)
    default_relationship = _er_relationship_label("考试", "考试记录", enable_builtin_domain_packs=False)
    legacy_relationship = _er_relationship_label("考试", "考试记录", enable_builtin_domain_packs=True)
    default_alias = _normalize_frontend_api_resource("examRecord", enable_builtin_domain_packs=False)
    legacy_alias = _normalize_frontend_api_resource("examRecord", enable_builtin_domain_packs=True)
    _record_assertion(
        stage,
        "figure_semantic_default_no_builtin_er_label",
        default_label == "实体",
        default_label,
        "default E-R translation still activates builtin ordinary-system semantic labels",
    )
    _record_assertion(
        stage,
        "figure_semantic_legacy_gate_keeps_er_label",
        legacy_label == "考试记录",
        legacy_label,
        "explicit builtin-domain-pack E-R translation no longer keeps compatibility labels",
    )
    _record_assertion(
        stage,
        "figure_semantic_default_no_builtin_relationship",
        default_relationship == "关联",
        default_relationship,
        "default E-R relationship naming still activates builtin ordinary-system relationship labels",
    )
    _record_assertion(
        stage,
        "figure_semantic_legacy_gate_keeps_relationship",
        legacy_relationship == "产生记录",
        legacy_relationship,
        "explicit builtin-domain-pack E-R relationship naming no longer keeps compatibility labels",
    )
    _record_assertion(
        stage,
        "figure_semantic_default_no_builtin_alias",
        default_alias == "exam_record",
        default_alias,
        "default frontend API resource normalization should only do neutral normalization without builtin aliases",
    )
    _record_assertion(
        stage,
        "figure_semantic_legacy_gate_keeps_alias",
        legacy_alias == "exam_record",
        legacy_alias,
        "explicit builtin-domain-pack frontend API resource normalization broke compatibility aliases",
    )


def _artifact_text(path: Path) -> str:
    if not path.exists() or not path.is_file():
        return ""
    if path.suffix.lower() == ".json":
        return json.dumps(read_json(path), ensure_ascii=False, sort_keys=True)
    if path.suffix.lower() in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="replace")
    return ""


def _record_ordinary_artifact_isolation_assertions(
    stage: dict[str, Any],
    *,
    stage_name: str,
    workspace_root: Path,
    config_path: Path,
    include_ordinary_family_terms: bool = False,
) -> None:
    output_dir = workspace_root / "word_output"
    config_payload = read_json(config_path)
    artifact_sources: list[tuple[str, str]] = []
    for path in [
        workspace_root / "docs" / "images" / "generated_ai" / "prompt_manifest.json",
        workspace_root / "docs" / "materials" / "material_pack.json",
        workspace_root / "docs" / "materials" / "material_pack.md",
        workspace_root / "docs" / "writing" / "thesis_outline.json",
        workspace_root / "docs" / "writing" / "thesis_outline.md",
        output_dir / "build_summary.json",
        output_dir / "release_summary.json",
    ]:
        artifact_sources.append((str(path.relative_to(workspace_root)) if path.exists() else str(path), _artifact_text(path)))
    packet_dir = workspace_root / "docs" / "writing" / "chapter_packets"
    if packet_dir.exists():
        for path in sorted(packet_dir.glob("*")):
            if path.suffix.lower() in {".json", ".md"}:
                artifact_sources.append((str(path.relative_to(workspace_root)), _artifact_text(path)))
    artifact_sources.append(("workflow/configs/workspace.json::figure_map", json.dumps(config_payload.get("figure_map") or {}, ensure_ascii=False, sort_keys=True)))

    prohibited_markers = [
        "Hyperledger Fabric",
        "FISCO BCOS",
        "chaincode",
        "链码",
        "智能合约",
        "健康档案",
        "病历",
        "患者",
        "医生",
        "溯源码",
        "生产方",
        "加工厂",
        "质检机构",
        "物流商",
        "经销商",
        "监管方",
    ]
    if include_ordinary_family_terms:
        prohibited_markers.extend(
            [
                "图书管理",
                "借阅登记",
                "借阅记录",
                "宿舍管理",
                "床位分配",
                "调宿申请",
                "报修工单",
                "考试管理",
                "考试记录",
                "题目管理",
                "题目选项",
            ]
        )

    hits: list[dict[str, str]] = []
    for source_name, text in artifact_sources:
        if not text:
            continue
        for marker in prohibited_markers:
            if marker in text:
                hits.append({"artifact": source_name, "marker": marker})
    _record_assertion(
        stage,
        f"{stage_name}_artifact_semantic_isolation_grep",
        not hits,
        hits[:30],
        f"{stage_name} generated formal artifacts leaked old-domain or unrelated semantic markers",
    )


def _has_5_1_three_layer_contract(prompt: str) -> bool:
    text = str(prompt or "")
    return (
        "只能有三层" in text
        and "第一层" in text
        and "系统名称" in text
        and "第二层" in text
        and "一级功能模块" in text
        and "第三层" in text
        and "子功能点" in text
        and not any(term in text for term in ("中间为角色或功能分组", "角色/功能分组"))
    )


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


def _run_general_system_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_SYSTEM_FIXTURE_PROJECT_ROOT,
        workspace_name="general_system_fixture_workspace",
        pointer_name="active_workspace.general_system_fixture.json",
        stage_name="general_system_fixture",
        fixture_title="Workflow Bundle General System Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="asset-management",
        coverage_focus=[
            "core CRUD information-system baseline",
            "asset records and ownership state",
            "campus administration style ordinary workflow",
        ],
    )


def _run_general_library_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_LIBRARY_FIXTURE_PROJECT_ROOT,
        workspace_name="general_library_fixture_workspace",
        pointer_name="active_workspace.general_library_fixture.json",
        stage_name="general_library_fixture",
        fixture_title="Workflow Bundle General Library Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="library-management",
        coverage_focus=[
            "catalog and inventory management",
            "borrow and return service flow",
            "query-driven circulation records",
        ],
    )


def _run_general_repair_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_REPAIR_FIXTURE_PROJECT_ROOT,
        workspace_name="general_repair_fixture_workspace",
        pointer_name="active_workspace.general_repair_fixture.json",
        stage_name="general_repair_fixture",
        fixture_title="Workflow Bundle General Repair Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="repair-work-order",
        coverage_focus=[
            "ticket submission and dispatch",
            "status circulation and processing feedback",
            "service-operation ordinary workflow",
        ],
    )


def _run_general_reservation_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_RESERVATION_FIXTURE_PROJECT_ROOT,
        workspace_name="general_reservation_fixture_workspace",
        pointer_name="active_workspace.general_reservation_fixture.json",
        stage_name="general_reservation_fixture",
        fixture_title="Workflow Bundle General Reservation Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="reservation-booking",
        coverage_focus=[
            "time-slot booking workflow",
            "capacity and availability feedback",
            "reservation-oriented result query",
        ],
    )


def _run_general_dormitory_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_DORMITORY_FIXTURE_PROJECT_ROOT,
        workspace_name="general_dormitory_fixture_workspace",
        pointer_name="active_workspace.general_dormitory_fixture.json",
        stage_name="general_dormitory_fixture",
        fixture_title="Workflow Bundle General Dormitory Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="dormitory-property",
        coverage_focus=[
            "property and accommodation administration",
            "logistics-style campus operations",
            "resident query and feedback loop",
        ],
    )


def _run_general_dashboard_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_DASHBOARD_FIXTURE_PROJECT_ROOT,
        workspace_name="general_dashboard_fixture_workspace",
        pointer_name="active_workspace.general_dashboard_fixture.json",
        stage_name="general_dashboard_fixture",
        fixture_title="Workflow Bundle General Dashboard Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="dashboard-backoffice",
        coverage_focus=[
            "analytics-first backoffice workflow",
            "dashboard publication and warning rules",
            "report query and export feedback",
        ],
    )


def _run_general_approval_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_APPROVAL_FIXTURE_PROJECT_ROOT,
        workspace_name="general_approval_fixture_workspace",
        pointer_name="active_workspace.general_approval_fixture.json",
        stage_name="general_approval_fixture",
        fixture_title="Workflow Bundle General Approval Fixture",
        required_roles={"管理员", "教师", "学生"},
        project_family="approval-workflow",
        coverage_focus=[
            "template and approval-node maintenance",
            "submit, approve, reject, and resubmit flow",
            "approval-first progress query and result feedback",
        ],
    )


def _run_general_analytics_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_ANALYTICS_FIXTURE_PROJECT_ROOT,
        workspace_name="general_analytics_fixture_workspace",
        pointer_name="active_workspace.general_analytics_fixture.json",
        stage_name="general_analytics_fixture",
        fixture_title="Workflow Bundle General Analytics Fixture",
        required_roles={"管理员", "运营员", "审计员"},
        project_family="analytics-heavy-backoffice",
        coverage_focus=[
            "analytics-heavy information system beyond dashboard publishing",
            "indicator catalogs, warnings, and report export",
            "decision-support ordinary workflow",
        ],
    )


def _run_general_cross_approval_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_CROSS_APPROVAL_FIXTURE_PROJECT_ROOT,
        workspace_name="general_cross_approval_fixture_workspace",
        pointer_name="active_workspace.general_cross_approval_fixture.json",
        stage_name="general_cross_approval_fixture",
        fixture_title="Workflow Bundle General Cross Approval Fixture",
        required_roles={"管理员", "申请人", "审核员", "部门负责人", "会签人"},
        project_family="multi-step-cross-department-approval",
        coverage_focus=[
            "multi-step approval system with role escalation",
            "parallel countersign and cross-department routing",
            "approval progress query and resubmission feedback",
        ],
    )


def _run_general_public_service_fixture_stage(out_root: Path) -> dict[str, Any]:
    return _run_generic_general_system_fixture_stage(
        out_root=out_root,
        project_root=GENERAL_PUBLIC_SERVICE_FIXTURE_PROJECT_ROOT,
        workspace_name="general_public_service_fixture_workspace",
        pointer_name="active_workspace.general_public_service_fixture.json",
        stage_name="general_public_service_fixture",
        fixture_title="Workflow Bundle General Public Service Fixture",
        required_roles={"管理员", "市民", "客服", "运营员"},
        project_family="non-campus-public-service",
        coverage_focus=[
            "non-campus public-service systems with weaker teacher-student role symmetry",
            "citizen, customer-service, and operations roles",
            "service request assignment, handling, and evaluation",
        ],
    )


def _run_generic_general_system_fixture_stage(
    *,
    out_root: Path,
    project_root: Path,
    workspace_name: str,
    pointer_name: str,
    stage_name: str,
    fixture_title: str,
    required_roles: set[str],
    project_family: str,
    coverage_focus: list[str],
) -> dict[str, Any]:
    logs_dir = out_root / "logs" / stage_name.replace("_", "-")
    fixture_workspace = out_root / workspace_name
    isolated_pointer = out_root / pointer_name
    stage: dict[str, Any] = {
        "name": stage_name,
        "project_root": str(project_root),
        "workspace_root": str(fixture_workspace),
        "config_path": str(fixture_workspace / "workflow" / "configs" / "workspace.json"),
        "project_family": project_family,
        "coverage_focus": coverage_focus,
        "commands": [],
        "assertions": [],
        "status": 0,
        "error": "",
    }

    try:
        with _with_isolated_active_workspace_pointer(isolated_pointer):
            _require(
                project_root.exists(),
                f"{stage_name} project not found: {project_root}",
            )
            smoke_cmd = [
                sys.executable,
                str(_bundle_cli_path()),
                "smoke-intake",
                "--project-root",
                str(project_root),
                "--title",
                fixture_title,
                "--out",
                str(fixture_workspace),
                "--chain",
                "auto",
                "--min-refs",
                "1",
                "--max-refs",
                "1",
                "--skip-research-sidecar",
            ]
            smoke_result, _, _ = _run_command(smoke_cmd, "01-smoke-intake-general-system", logs_dir)
            stage["commands"].append(smoke_result)
            _require(smoke_result["returncode"] == 0, "smoke-intake failed for general-system fixture")

        config_path = Path(stage["config_path"])
        _require(config_path.exists(), f"general-system fixture workspace config missing: {config_path}")
        ctx = load_workspace_context(config_path)
        manifest = ctx["manifest"]
        workspace_root = ctx["workspace_root"]
        fixture_profile_source_path = _fixture_semantic_profile_path(project_root)
        fixture_semantic_profile = _load_fixture_semantic_profile(project_root)
        if fixture_semantic_profile.get("entities"):
            semantic_profile_path = workspace_root / "docs" / "writing" / "semantic_profile.json"
            write_json(semantic_profile_path, fixture_semantic_profile)
            for step_index, refresh_cmd in enumerate(("extract", "scaffold", "prepare-outline"), start=1):
                refresh_with_profile_cmd = [
                    sys.executable,
                    str(_bundle_cli_path()),
                    refresh_cmd,
                    "--config",
                    str(config_path),
                ]
                refresh_with_profile_result, _, _ = _run_command(
                    refresh_with_profile_cmd,
                    f"02{chr(96 + step_index)}-{refresh_cmd}-with-semantic-profile",
                    logs_dir,
                )
                stage["commands"].append(refresh_with_profile_result)
                _require(
                    refresh_with_profile_result["returncode"] == 0,
                    f"{refresh_cmd} failed after fixture semantic profile injection",
                )
            review_clear_after_profile_cmd = [
                sys.executable,
                str(_bundle_cli_path()),
                "review-state",
                "clear",
                "--config",
                str(config_path),
                "--notes",
                "selftest semantic profile accepted",
            ]
            review_clear_after_profile_result, _, _ = _run_command(review_clear_after_profile_cmd, "02c-review-clear-after-semantic-profile", logs_dir)
            stage["commands"].append(review_clear_after_profile_result)
            _require(review_clear_after_profile_result["returncode"] == 0, "review-state clear failed after fixture semantic profile injection")
            ctx = load_workspace_context(config_path)
            workspace_root = ctx["workspace_root"]
        material_pack = read_json(workspace_root / "docs" / "materials" / "material_pack.json")
        code_evidence_pack = read_json(workspace_root / "docs" / "materials" / "code_evidence_pack.json")
        project_profile = read_json(workspace_root / "docs" / "writing" / "project_profile.json")
        thesis_outline = read_json(workspace_root / "docs" / "writing" / "thesis_outline.json")
        literature_plan = (workspace_root / "docs" / "tasks" / "literature_plan.md").read_text(encoding="utf-8")
        active_semantic_profile = read_json(workspace_root / "docs" / "writing" / "semantic_profile.json")
        review_state_after_extract = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_role_alias_activation_assertions(stage)
        _record_chapter_hint_activation_assertions(stage)
        _record_figure_semantic_compatibility_assertions(stage)
        if fixture_semantic_profile.get("entities"):
            active_semantic_metadata = active_semantic_profile.get("metadata") if isinstance(active_semantic_profile.get("metadata"), dict) else {}
            _record_assertion(
                stage,
                f"{stage_name}_semantic_profile_from_fixture_file",
                fixture_profile_source_path.exists()
                and active_semantic_metadata.get("owner") == "fixture"
                and active_semantic_metadata.get("project_family") == project_family
                and active_semantic_metadata.get("review_status") == "reviewed"
                and active_semantic_metadata.get("review_required") is False,
                {
                    "source_path": str(fixture_profile_source_path),
                    "metadata": active_semantic_metadata,
                },
                f"{stage_name} should consume an explicit fixture-owned semantic profile instead of builtin compatibility data",
            )

        _record_assertion(
            stage,
            f"{stage_name}_blockchain_capability",
            manifest.get("project_capabilities", {}).get("blockchain") is False,
            manifest.get("project_capabilities", {}).get("blockchain"),
            f"{stage_name} still detected as blockchain-enabled",
        )
        _record_assertion(
            stage,
            f"{stage_name}_chain_platform_empty_for_ordinary_system",
            str(manifest.get("chain_platform") or "") == "" and str(ctx["config"].get("metadata", {}).get("chain_platform") or "") == "",
            {
                "manifest": manifest.get("chain_platform"),
                "config": ctx["config"].get("metadata", {}).get("chain_platform"),
            },
            f"{stage_name} still carries a chain_platform default for an ordinary system",
        )
        _record_assertion(
            stage,
            f"{stage_name}_no_chain_missing_inputs",
            not any("contracts" in item or "chaincode" in item for item in manifest.get("missing_inputs", [])),
            manifest.get("missing_inputs", []),
            f"{stage_name} still reports chain-specific missing inputs",
        )
        _record_assertion(
            stage,
            f"{stage_name}_material_pack_has_no_blockchain_section",
            "blockchain_design" not in (material_pack.get("sections") or {}),
            list((material_pack.get("sections") or {}).keys()),
            f"{stage_name} material_pack still contains blockchain_design section",
        )
        deployment_summary = " ".join(
            str(item)
            for item in (((material_pack.get("sections") or {}).get("deployment_runtime") or {}).get("summary") or [])
        )
        _record_assertion(
            stage,
            f"{stage_name}_deployment_summary_no_chain_setup",
            not any(token in deployment_summary for token in ("链码部署", "合约或链码部署", "链上测试环境")),
            deployment_summary,
            f"{stage_name} deployment summary still carries chain-specific setup text",
        )
        _record_assertion(
            stage,
            f"{stage_name}_domain_profile",
            str(project_profile.get("metadata", {}).get("domain_key") or "") == "general_system",
            project_profile.get("metadata", {}).get("domain_key"),
            f"{stage_name} project profile did not resolve to general_system",
        )
        _record_assertion(
            stage,
            f"{stage_name}_role_detection",
            required_roles.issubset(set(project_profile.get("roles", []) or [])),
            project_profile.get("roles", []),
            f"{stage_name} role detection did not keep the required ordinary-system roles",
        )
        _record_assertion(
            stage,
            f"{stage_name}_code_evidence_domain",
            str((code_evidence_pack.get("metadata") or {}).get("domain_key") or "") == "general_system",
            (code_evidence_pack.get("metadata") or {}).get("domain_key"),
            f"{stage_name} code evidence pack still falls back to a non-general-system domain",
        )
        code_module_keys = [str(item.get("key") or "") for item in code_evidence_pack.get("modules", [])]
        fixture_profile_entities = set((active_semantic_profile.get("entities") or {}).keys())
        semantic_metadata = active_semantic_profile.get("metadata") if isinstance(active_semantic_profile.get("metadata"), dict) else {}
        if not fixture_semantic_profile.get("entities"):
            _record_assertion(
                stage,
                f"{stage_name}_semantic_profile_pending_review",
                semantic_metadata.get("review_status") == "pending_review"
                and review_state_after_extract.get("status") == "pending"
                and review_state_after_extract.get("review_type") == "project_profile_pending_review",
                {
                    "semantic_metadata": semantic_metadata,
                    "review_state": review_state_after_extract,
                },
                f"{stage_name} generated semantic profile did not request project-profile review",
            )
            review_clear_after_generated_profile_cmd = [
                sys.executable,
                str(_bundle_cli_path()),
                "review-state",
                "clear",
                "--config",
                str(config_path),
                "--notes",
                "selftest generated semantic profile accepted",
            ]
            review_clear_after_generated_profile_result, _, _ = _run_command(
                review_clear_after_generated_profile_cmd,
                "02d-review-clear-after-generated-semantic-profile",
                logs_dir,
            )
            stage["commands"].append(review_clear_after_generated_profile_result)
            _require(
                review_clear_after_generated_profile_result["returncode"] == 0,
                "review-state clear failed after generated semantic profile",
            )
            reviewed_semantic_profile = read_json(workspace_root / "docs" / "writing" / "semantic_profile.json")
            reviewed_metadata = reviewed_semantic_profile.get("metadata") if isinstance(reviewed_semantic_profile.get("metadata"), dict) else {}
            _record_assertion(
                stage,
                f"{stage_name}_semantic_profile_reviewed_after_clear",
                reviewed_metadata.get("review_status") == "reviewed" and reviewed_metadata.get("review_required") is False,
                reviewed_metadata,
                f"{stage_name} review-state clear did not mark generated semantic profile as reviewed",
            )
        if fixture_profile_entities:
            _record_assertion(
                stage,
                f"{stage_name}_code_evidence_profile_modules",
                bool(fixture_profile_entities & set(code_module_keys)),
                {
                    "expected_any": sorted(fixture_profile_entities),
                    "actual": code_module_keys,
                },
                f"{stage_name} code evidence modules did not consume the workspace semantic profile",
            )
            _record_assertion(
                stage,
                f"{stage_name}_code_evidence_no_legacy_domain_modules",
                not ({"batch", "record", "trace", "regulator", "access"} & set(code_module_keys)),
                code_module_keys,
                f"{stage_name} code evidence modules leaked legacy health/traceability domain modules",
            )
        else:
            _record_assertion(
                stage,
                f"{stage_name}_code_evidence_modules",
                set(GENERAL_SYSTEM_MODULE_FAMILIES).issubset(set(code_module_keys)),
                code_module_keys,
                f"{stage_name} code evidence modules do not align with the neutral-system chapter-5 module contract",
            )
        no_chain_health_payload = _build_use_case_payload(
            {"metadata": {"title": f"{fixture_title} 医疗患者系统"}},
            {"title": f"{fixture_title} 医疗患者系统", "project_capabilities": {"blockchain": False}},
            workspace_root,
            {
                "metadata": {"domain_key": "health_record"},
                "roles": ["患者", "医生", "管理员"],
                "core_modules": project_profile.get("core_modules", []),
            },
        )
        no_chain_trace_payload = _build_use_case_payload(
            {"metadata": {"title": f"{fixture_title} 供应链溯源系统"}},
            {"title": f"{fixture_title} 供应链溯源系统", "project_capabilities": {"blockchain": False}},
            workspace_root,
            {
                "metadata": {"domain_key": "traceability"},
                "roles": ["生产方", "管理员", "用户"],
                "core_modules": project_profile.get("core_modules", []),
            },
        )
        no_chain_payload_text = f"{no_chain_health_payload} {no_chain_trace_payload}"
        _record_assertion(
            stage,
            f"{stage_name}_figure_payload_domain_guard",
            not any(token in no_chain_payload_text for token in ("健康档案", "链上身份绑定", "溯源码绑定", "公开追溯查询")),
            no_chain_payload_text,
            f"{stage_name} no-chain figure payload still resolves to a blockchain-specific domain template",
        )
        chapter4_sections = [
            str(item.get("title") or "")
            for item in (((project_profile.get("chapter_profile") or {}).get("04-系统设计.md") or {}).get("sections") or [])
        ]
        _record_assertion(
            stage,
            f"{stage_name}_no_blockchain_chapter4_block",
            not any("区块链" in title or "链码" in title or "合约" in title for title in chapter4_sections),
            chapter4_sections,
            f"{stage_name} still emits blockchain chapter-4 blocks",
        )
        _record_assertion(
            stage,
            f"{stage_name}_outline_metadata_blockchain_false",
            thesis_outline.get("project_capabilities", {}).get("blockchain") is False,
            thesis_outline.get("project_capabilities", {}),
            f"{stage_name} thesis outline metadata still marks blockchain enabled",
        )
        _record_assertion(
            stage,
            f"{stage_name}_literature_plan_no_blockchain_terms",
            ("blockchain" not in literature_plan.lower() and "fabric" not in literature_plan.lower() and "fisco" not in literature_plan.lower()),
            literature_plan,
            f"{stage_name} literature plan still contains blockchain retrieval defaults",
        )
        demo_test_assets = (((material_pack.get("sections") or {}).get("demo_test_evidence") or {}).get("assets") or {}).get("tables") or []
        demo_test_kinds = [str(item.get("kind") or "") for item in demo_test_assets]
        _record_assertion(
            stage,
            f"{stage_name}_test_table_contracts",
            set(GENERAL_SYSTEM_TEST_TABLE_FAMILIES).issubset(set(demo_test_kinds)),
            demo_test_kinds,
            f"{stage_name} test asset kinds are not aligned with the neutral-system chapter-6 contract",
        )
        expected_reference_contracts = {
            "3.1": ("drawio", "use_case", "candidate"),
            "4.1": ("drawio", "system_architecture", "stable"),
            "4.2": ("dbdia-er", "er_diagram", "stable"),
            "4.3": ("drawio", "flowchart", "stable"),
            "4.4": ("drawio", "flowchart", "stable"),
            "4.5": ("drawio", "flowchart", "stable"),
            "4.6": ("plantuml", "sequence_diagram", "stable"),
            "5.1": ("drawio", "function_structure", "stable"),
        }
        ai_mainline_figures = {"3.1", "4.1", "4.3", "4.4", "4.5", "5.1"}
        review_set_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "review-state",
            "set",
            "--config",
            str(config_path),
            "--type",
            "outline_pending_review",
            "--reason",
            "selftest outline review gate",
        ]
        review_set_result, _, _ = _run_command(review_set_cmd, "05-review-state-set", logs_dir)
        stage["commands"].append(review_set_result)
        _require(review_set_result["returncode"] == 0, "review-state set failed for general-system fixture")
        review_state_after_set = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_review_state_pending",
            review_state_after_set.get("status") == "pending" and review_state_after_set.get("review_type") == "outline_pending_review",
            review_state_after_set,
            f"{stage_name} did not persist outline_pending_review state",
        )
        resume_cmd = [sys.executable, str(_bundle_cli_path()), "resume", "--config", str(config_path), "--json"]
        resume_result, resume_stdout, _ = _run_command(resume_cmd, "06-resume-review-state", logs_dir)
        stage["commands"].append(resume_result)
        _require(resume_result["returncode"] == 0, "resume failed after review-state set")
        resume_payload = json.loads(resume_stdout)
        _record_assertion(
            stage,
            f"{stage_name}_resume_phase_review_gate",
            str(resume_payload.get("phase", {}).get("name") or "") == "outline-review",
            resume_payload.get("phase"),
            "resume phase did not switch to outline-review while review state was pending",
        )
        _record_assertion(
            stage,
            f"{stage_name}_resume_next_command_review_clear",
            any("review-state clear" in str(cmd) for cmd in (resume_payload.get("next_commands") or [])),
            resume_payload.get("next_commands"),
            "resume did not surface review-state clear as the next action",
        )
        review_clear_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "review-state",
            "clear",
            "--config",
            str(config_path),
            "--notes",
            "selftest clear",
        ]
        review_clear_result, _, _ = _run_command(review_clear_cmd, "07-review-state-clear", logs_dir)
        stage["commands"].append(review_clear_result)
        _require(review_clear_result["returncode"] == 0, "review-state clear failed for general-system fixture")
        review_state_after_clear = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_review_state_cleared",
            review_state_after_clear.get("status") == "clear" and not review_state_after_clear.get("active"),
            review_state_after_clear,
            f"{stage_name} review state did not clear back to non-pending",
        )
        prepare_outline_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "prepare-outline",
            "--config",
            str(config_path),
        ]
        prepare_outline_result, _, _ = _run_command(prepare_outline_cmd, "08-prepare-outline-auto-review", logs_dir)
        stage["commands"].append(prepare_outline_result)
        _require(prepare_outline_result["returncode"] == 0, "prepare-outline failed while checking automatic review-state request")
        review_state_after_outline = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_prepare_outline_auto_review",
            review_state_after_outline.get("status") == "pending" and review_state_after_outline.get("review_type") == "outline_pending_review",
            review_state_after_outline,
            "prepare-outline did not automatically request outline_pending_review",
        )
        outline_clear_result, _, _ = _run_command(review_clear_cmd, "09-review-state-clear-after-outline", logs_dir)
        stage["commands"].append(outline_clear_result)
        _require(outline_clear_result["returncode"] == 0, "review-state clear failed after automatic prepare-outline review request")
        prepare_writing_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "prepare-writing",
            "--config",
            str(config_path),
        ]
        prepare_writing_result, _, _ = _run_command(prepare_writing_cmd, "10-prepare-writing-auto-review", logs_dir)
        stage["commands"].append(prepare_writing_result)
        _require(prepare_writing_result["returncode"] == 0, "prepare-writing failed while checking automatic review-state request")
        review_state_after_prepare_writing = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_prepare_writing_auto_review",
            review_state_after_prepare_writing.get("status") == "pending" and review_state_after_prepare_writing.get("review_type") == "outline_pending_review",
            review_state_after_prepare_writing,
            "prepare-writing did not automatically request outline_pending_review",
        )
        scaffold_refresh_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "scaffold",
            "--config",
            str(config_path),
        ]
        scaffold_refresh_result, scaffold_refresh_stdout, _ = _run_command(scaffold_refresh_cmd, "10a-scaffold-refresh-stub", logs_dir)
        stage["commands"].append(scaffold_refresh_result)
        _require(scaffold_refresh_result["returncode"] == 0, "scaffold refresh failed while checking refreshable stub behavior")
        _record_assertion(
            stage,
            f"{stage_name}_scaffold_refreshable_stub",
            "refreshed_chapters:" in scaffold_refresh_stdout,
            scaffold_refresh_stdout,
            "scaffold did not report refreshable chapter behavior",
        )
        writing_clear_result, _, _ = _run_command(review_clear_cmd, "11-review-state-clear-after-writing", logs_dir)
        stage["commands"].append(writing_clear_result)
        _require(writing_clear_result["returncode"] == 0, "review-state clear failed after automatic prepare-writing review request")
        _prepare_offline_ai_mainline_assets(config_path, workspace_root)
        ai_entries = resolved_ai_figure_entries(read_json(config_path), workspace_root)
        prompt_4_1 = str((ai_entries.get("4.1") or {}).get("prompt") or "")
        prompt_5_1 = str((ai_entries.get("5.1") or {}).get("prompt") or "")
        semantic_4_1 = [str(item) for item in ((ai_entries.get("4.1") or {}).get("semantic_labels") or [])]
        forbidden_4_1 = [str(item) for item in ((ai_entries.get("4.1") or {}).get("forbidden_text_markers") or [])]
        _record_assertion(
            stage,
            f"{stage_name}_ai_5_1_three_layer_contract",
            _has_5_1_three_layer_contract(prompt_5_1),
            prompt_5_1,
            f"{stage_name} figure 5.1 prompt did not enforce the three-layer function-structure contract",
        )
        if stage_name == "general_library_fixture":
            _record_assertion(
                stage,
                "general_library_ai_prompt_allows_library_terms",
                any("图书" in label for label in semantic_4_1) and any("借阅" in label for label in semantic_4_1),
                {"semantic_labels": semantic_4_1[:40], "forbidden_text_markers": forbidden_4_1[:40]},
                "library fixture AI prompt did not keep library-domain labels in the semantic allowlist",
            )
            _record_assertion(
                stage,
                "general_library_ai_prompt_does_not_forbid_library_terms",
                not any(term in forbidden_4_1 for term in ("图书", "借阅", "归还")),
                forbidden_4_1,
                "library fixture AI prompt incorrectly forbids legitimate library-domain terms",
            )
            _record_assertion(
                stage,
                "general_library_ai_prompt_has_no_dormitory_leakage",
                not any(term in semantic_4_1 for term in ("宿舍管理员", "床位分配服务", "调宿申请服务", "申请调宿")),
                {"semantic_labels": semantic_4_1[:40], "forbidden_text_markers": forbidden_4_1[:40], "prompt": prompt_4_1[:800]},
                "library fixture AI semantic allowlist leaked dormitory-specific default labels",
            )
        elif stage_name == "general_dormitory_fixture":
            _record_assertion(
                stage,
                "general_dormitory_ai_prompt_allows_dormitory_terms",
                any("宿舍" in label for label in semantic_4_1) and any("报修" in label for label in semantic_4_1),
                {"semantic_labels": semantic_4_1[:40], "forbidden_text_markers": forbidden_4_1[:40]},
                "dormitory fixture AI prompt did not keep dormitory-domain labels in the semantic allowlist",
            )
            _record_assertion(
                stage,
                "general_dormitory_ai_prompt_forbids_library_leakage",
                all(term in forbidden_4_1 for term in ("图书", "借阅", "归还")),
                forbidden_4_1,
                "dormitory fixture AI prompt no longer blocks library-domain leakage terms",
            )
        prepare_figures_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "prepare-figures",
            "--config",
            str(config_path),
        ]
        prepare_figures_result, _, _ = _run_command(prepare_figures_cmd, "12-prepare-figures-auto-review", logs_dir)
        stage["commands"].append(prepare_figures_result)
        _require(prepare_figures_result["returncode"] == 0, "prepare-figures failed while checking automatic review-state request")
        refreshed_ctx_after_figures = load_workspace_context(config_path)
        refreshed_figure_map = refreshed_ctx_after_figures["config"].get("figure_map") or {}
        prompt_manifest_path = workspace_root / "docs" / "images" / "generated_ai" / "prompt_manifest.json"
        prompt_manifest_payload = read_json(prompt_manifest_path) if prompt_manifest_path.exists() else {"figures": {}}
        for figure_no in sorted(ai_mainline_figures):
            figure_cfg = refreshed_figure_map.get(figure_no) or {}
            _record_assertion(
                stage,
                f"{stage_name}_ai_renderer_mainline::{figure_no}",
                str(figure_cfg.get("renderer") or "") == "ai-image",
                figure_cfg.get("renderer"),
                f"{stage_name} figure {figure_no} did not switch to the AI image renderer mainline",
            )
            prompt_entry = ((prompt_manifest_payload.get("figures") or {}).get(figure_no) or {})
            _record_assertion(
                stage,
                f"{stage_name}_ai_prompt_manifest_entry::{figure_no}",
                bool(prompt_entry),
                prompt_entry,
                f"{stage_name} figure {figure_no} did not keep a prompt manifest entry for the AI mainline",
            )
            if figure_no == "5.1":
                prompt_manifest_text = str(prompt_entry.get("prompt") or "")
                _record_assertion(
                    stage,
                    f"{stage_name}_ai_prompt_manifest_5_1_three_layer_contract",
                    _has_5_1_three_layer_contract(prompt_manifest_text),
                    prompt_manifest_text,
                    f"{stage_name} figure 5.1 prompt manifest did not preserve the three-layer contract",
                )
        for figure_no in ("4.2", "4.6"):
            figure_cfg = refreshed_figure_map.get(figure_no) or {}
            library_id, diagram_type, template_level = expected_reference_contracts[figure_no]
            _record_assertion(
                stage,
                f"{stage_name}_reference_library_id::{figure_no}",
                str(figure_cfg.get("reference_library_id") or "") == library_id,
                figure_cfg.get("reference_library_id"),
                f"{stage_name} figure {figure_no} did not bind to the expected reference library",
            )
            _record_assertion(
                stage,
                f"{stage_name}_reference_diagram_type::{figure_no}",
                str(figure_cfg.get("reference_diagram_type") or "") == diagram_type,
                figure_cfg.get("reference_diagram_type"),
                f"{stage_name} figure {figure_no} did not bind to the expected reference diagram type",
            )
            _record_assertion(
                stage,
                f"{stage_name}_reference_template_level::{figure_no}",
                str(figure_cfg.get("reference_template_level") or "") == template_level,
                figure_cfg.get("reference_template_level"),
                f"{stage_name} figure {figure_no} did not keep the expected reference template level",
            )
            template_input_rel = str(figure_cfg.get("reference_template_input") or "").strip()
            template_input_path = workspace_root / template_input_rel if template_input_rel else workspace_root / "__missing__"
            _record_assertion(
                stage,
                f"{stage_name}_reference_template_input_present::{figure_no}",
                bool(template_input_rel) and template_input_path.exists(),
                template_input_rel,
                f"{stage_name} figure {figure_no} did not emit a reference template input sidecar",
            )
            if template_input_rel and template_input_path.exists():
                template_input = read_json(template_input_path)
                _record_assertion(
                    stage,
                    f"{stage_name}_reference_template_input_type::{figure_no}",
                    str(template_input.get("diagram_type") or "") == diagram_type,
                    template_input.get("diagram_type"),
                    f"{stage_name} figure {figure_no} emitted a mismatched reference template input type",
                )
            instantiated_source_rel = str(figure_cfg.get("reference_instantiated_source") or "").strip()
            instantiated_source_path = workspace_root / instantiated_source_rel if instantiated_source_rel else workspace_root / "__missing__"
            _record_assertion(
                stage,
                f"{stage_name}_reference_instantiated_source_present::{figure_no}",
                bool(instantiated_source_rel) and instantiated_source_path.exists(),
                instantiated_source_rel,
                f"{stage_name} figure {figure_no} did not emit an instantiated reference source file",
            )
            _record_assertion(
                stage,
                f"{stage_name}_retained_deterministic_renderer::{figure_no}",
                str(figure_cfg.get("renderer") or "") == "reference-source",
                figure_cfg.get("renderer"),
                f"{stage_name} figure {figure_no} did not keep the retained deterministic reference-source mainline",
            )
            if figure_no == "4.6" and instantiated_source_rel and instantiated_source_path.exists():
                plantuml_svg_path = instantiated_source_path.with_suffix(".svg")
                svg_text = plantuml_svg_path.read_text(encoding="utf-8", errors="replace") if plantuml_svg_path.exists() else ""
                _record_assertion(
                    stage,
                    f"{stage_name}_sequence_svg_cjk_font_stack::{figure_no}",
                    "font-family=\"WenQuanYi Zen Hei, DejaVu Sans, sans-serif\"" in svg_text,
                    plantuml_svg_path.name if plantuml_svg_path.exists() else "__missing__",
                    f"{stage_name} figure {figure_no} svg did not preserve the patched CJK font stack",
                )
        review_state_after_prepare_figures = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_prepare_figures_auto_review",
            review_state_after_prepare_figures.get("status") == "pending" and review_state_after_prepare_figures.get("review_type") == "figure_review_required",
            review_state_after_prepare_figures,
            "prepare-figures did not automatically request figure_review_required",
        )
        figures_clear_result, _, _ = _run_command(review_clear_cmd, "13-review-state-clear-after-figures", logs_dir)
        stage["commands"].append(figures_clear_result)
        _require(figures_clear_result["returncode"] == 0, "review-state clear failed after automatic prepare-figures review request")
        start_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "start-chapter",
            "--config",
            str(config_path),
            "--chapter",
            "02-系统开发工具及技术介绍.md",
        ]
        start_result, _, _ = _run_command(start_cmd, "14-start-chapter-prereq", logs_dir)
        stage["commands"].append(start_result)
        _require(start_result["returncode"] == 0, "start-chapter failed while preparing chapter review auto-hook check")
        draft_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "finalize-chapter",
            "--config",
            str(config_path),
            "--chapter",
            "02-系统开发工具及技术介绍.md",
            "--status",
            "drafted",
        ]
        draft_result, _, _ = _run_command(draft_cmd, "15-finalize-chapter-drafted-prereq", logs_dir)
        stage["commands"].append(draft_result)
        _require(draft_result["returncode"] == 0, "finalize-chapter --status drafted failed while preparing chapter review auto-hook check")
        polish_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "finalize-chapter",
            "--config",
            str(config_path),
            "--chapter",
            "02-系统开发工具及技术介绍.md",
            "--status",
            "polished",
        ]
        polish_result, _, _ = _run_command(polish_cmd, "16-finalize-chapter-polished-auto-review", logs_dir)
        stage["commands"].append(polish_result)
        _require(polish_result["returncode"] == 0, "finalize-chapter --status polished failed while checking automatic chapter review request")
        review_state_after_polish = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_finalize_chapter_polished_auto_review",
            review_state_after_polish.get("status") == "pending" and review_state_after_polish.get("review_type") == "chapter_review_required",
            review_state_after_polish,
            "finalize-chapter --status polished did not automatically request chapter_review_required",
        )
        reviewed_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "finalize-chapter",
            "--config",
            str(config_path),
            "--chapter",
            "02-系统开发工具及技术介绍.md",
            "--status",
            "reviewed",
        ]
        reviewed_result, _, _ = _run_command(reviewed_cmd, "17-finalize-chapter-reviewed-auto-clear", logs_dir)
        stage["commands"].append(reviewed_result)
        _require(reviewed_result["returncode"] == 0, "finalize-chapter --status reviewed failed while checking chapter review auto-clear")
        review_state_after_reviewed = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_finalize_chapter_reviewed_auto_clear",
            review_state_after_reviewed.get("status") == "clear" and not review_state_after_reviewed.get("active"),
            review_state_after_reviewed,
            "finalize-chapter --status reviewed did not clear the matching chapter review gate",
        )
        prepare_figures_blocking_result, _, _ = _run_command(prepare_figures_cmd, "18-prepare-figures-auto-review-blocking-release", logs_dir)
        stage["commands"].append(prepare_figures_blocking_result)
        _require(prepare_figures_blocking_result["returncode"] == 0, "prepare-figures failed while preparing release review priority checks")
        release_build_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "release-build",
            "--config",
            str(config_path),
        ]
        release_build_result, _, release_build_stderr = _run_command(release_build_cmd, "19-release-build-blocked-by-figure-review", logs_dir)
        stage["commands"].append(release_build_result)
        _record_assertion(
            stage,
            f"{stage_name}_release_build_blocked_by_figure_review",
            release_build_result["returncode"] != 0 and "figure review gate" in release_build_stderr,
            {
                "returncode": release_build_result["returncode"],
                "stderr": release_build_stderr,
            },
            "release-build should stop while figure_review_required is still pending",
        )
        figures_clear_result, _, _ = _run_command(review_clear_cmd, "20-review-state-clear-before-release-verify", logs_dir)
        stage["commands"].append(figures_clear_result)
        _require(figures_clear_result["returncode"] == 0, "review-state clear failed before release-verify priority check")
        prepare_figures_again_result, _, _ = _run_command(prepare_figures_cmd, "21-prepare-figures-auto-review-before-release-verify", logs_dir)
        stage["commands"].append(prepare_figures_again_result)
        _require(prepare_figures_again_result["returncode"] == 0, "prepare-figures failed before release-verify priority check")
        release_verify_cmd = [
            sys.executable,
            str(_bundle_cli_path()),
            "release-verify",
            "--config",
            str(config_path),
        ]
        release_verify_blocked_result, _, release_verify_blocked_stderr = _run_command(
            release_verify_cmd,
            "22-release-verify-blocked-by-figure-review",
            logs_dir,
        )
        stage["commands"].append(release_verify_blocked_result)
        _record_assertion(
            stage,
            f"{stage_name}_release_verify_blocked_by_figure_review",
            release_verify_blocked_result["returncode"] != 0 and "pending review gate" in release_verify_blocked_stderr,
            {
                "returncode": release_verify_blocked_result["returncode"],
                "stderr": release_verify_blocked_stderr,
            },
            "release-verify should stop while figure_review_required is still pending",
        )
        figures_clear_again_result, _, _ = _run_command(review_clear_cmd, "23-review-state-clear-before-final-delivery", logs_dir)
        stage["commands"].append(figures_clear_again_result)
        _require(figures_clear_again_result["returncode"] == 0, "review-state clear failed before final delivery review check")
        release_verify_result, _, _ = _run_command(release_verify_cmd, "24-release-verify-final-delivery-review", logs_dir)
        stage["commands"].append(release_verify_result)
        _require(release_verify_result["returncode"] == 0, "release-verify failed while checking final delivery review request")
        _record_ordinary_artifact_isolation_assertions(
            stage,
            stage_name=stage_name,
            workspace_root=workspace_root,
            config_path=config_path,
            include_ordinary_family_terms=stage_name == "general_system_fixture",
        )
        review_state_after_release_verify = read_json(workspace_root / "docs" / "workflow" / "review_state.json")
        _record_assertion(
            stage,
            f"{stage_name}_release_verify_final_delivery_review",
            review_state_after_release_verify.get("status") == "pending"
            and review_state_after_release_verify.get("review_type") == "final_delivery_pending_review",
            review_state_after_release_verify,
            "release-verify did not request final_delivery_pending_review after earlier review gates were cleared",
        )
        final_clear_result, _, _ = _run_command(review_clear_cmd, "25-review-state-clear-after-release-verify", logs_dir)
        stage["commands"].append(final_clear_result)
        _require(final_clear_result["returncode"] == 0, "review-state clear failed after final delivery review request")
    except SelftestFailure as exc:
        stage["status"] = 1
        stage["error"] = str(exc)

    return stage


def _ordinary_system_coverage_summary(result: dict[str, Any]) -> dict[str, Any]:
    stage_names = [entry["stage_name"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    stage_status: dict[str, int | None] = {}
    for stage_name in stage_names:
        if stage_name not in result:
            stage_status[stage_name] = None
            continue
        stage_status[stage_name] = int((result.get(stage_name) or {}).get("status") or 0)
    all_passed = all(status == 0 for status in stage_status.values())
    covered_families = [entry["project_family"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    return {
        "status": 0 if all_passed else 1,
        "validated_fixture_count": len(GENERAL_SYSTEM_FIXTURE_COVERAGE),
        "covered_project_families": covered_families,
        "stable_module_families": list(GENERAL_SYSTEM_MODULE_FAMILIES),
        "stable_test_table_contract": list(GENERAL_SYSTEM_TEST_TABLE_FAMILIES),
        "fixture_stages": GENERAL_SYSTEM_FIXTURE_COVERAGE,
        "stage_status": stage_status,
        "pending_edge_families": [],
    }


def ordinary_system_coverage_contract_summary() -> dict[str, Any]:
    covered_families = [entry["project_family"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    return {
        "validated_fixture_count": len(GENERAL_SYSTEM_FIXTURE_COVERAGE),
        "covered_project_families": covered_families,
        "stable_module_families": list(GENERAL_SYSTEM_MODULE_FAMILIES),
        "stable_test_table_contract": list(GENERAL_SYSTEM_TEST_TABLE_FAMILIES),
        "fixture_stages": GENERAL_SYSTEM_FIXTURE_COVERAGE,
        "pending_edge_families": [],
    }


def _write_selftest_summary_checkpoint(result: dict[str, Any]) -> None:
    stage_names = [entry["stage_name"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    if any(stage_name in result for stage_name in stage_names):
        result["ordinary_system_coverage_summary"] = _ordinary_system_coverage_summary(result)
    write_json(Path(result["summary_json"]), result)


def _finalize_selftest_summary(result: dict[str, Any]) -> None:
    stage_names = [entry["stage_name"] for entry in GENERAL_SYSTEM_FIXTURE_COVERAGE]
    if any(stage_name in result for stage_name in stage_names):
        result["ordinary_system_coverage_summary"] = _ordinary_system_coverage_summary(result)


def _run_reference_library_stage(out_root: Path) -> dict[str, Any]:
    stage: dict[str, Any] = {
        "name": "reference_library",
        "assertions": [],
        "status": 0,
        "error": "",
    }
    try:
        records = load_reference_library_records()
        summary = summarize_reference_library()
        _record_assertion(
            stage,
            "reference_library_record_count",
            len(records) == 8,
            len(records),
            "reference library record count regressed",
        )
        _record_assertion(
            stage,
            "reference_library_workflow_ready_count",
            summary.get("workflow_ready_count") == 8,
            summary.get("workflow_ready_count"),
            "reference library workflow-ready count regressed",
        )
        _record_assertion(
            stage,
            "reference_library_distribution",
            summary.get("libraries") == {"drawio": 6, "dbdia-er": 1, "plantuml": 1},
            summary.get("libraries"),
            "reference library distribution regressed",
        )
        for record in records:
            _record_assertion(
                stage,
                f"reference_library_primary_export_present::{record.diagram_slug}",
                bool(record.primary_export),
                record.primary_export,
                f"reference library primary export missing for {record.diagram_slug}",
            )
            _record_assertion(
                stage,
                f"reference_library_sample_input_present::{record.diagram_slug}",
                isinstance(record.sample_input, dict) and len(record.sample_input) > 0,
                record.sample_input,
                f"reference library sample_input missing for {record.diagram_slug}",
            )
            _record_assertion(
                stage,
                f"reference_library_template_level_present::{record.diagram_slug}",
                bool(record.template_level),
                record.template_level,
                f"reference library template_level missing for {record.diagram_slug}",
            )
    except SelftestFailure:
        raise
    except Exception as exc:
        raise SelftestFailure(str(exc)) from exc
    return stage


def _run_intake_detection_stage(out_root: Path) -> dict[str, Any]:
    stage: dict[str, Any] = {
        "name": "intake_detection",
        "assertions": [],
        "status": 0,
        "error": "",
    }
    edge_project = out_root / "split_layout_detection_fixture_project"
    try:
        frontend_root = edge_project / "student-dormitory-vue"
        backend_root = edge_project / "student-dormitory-java"
        (frontend_root / "src" / "api").mkdir(parents=True, exist_ok=True)
        (frontend_root / "src" / "layout").mkdir(parents=True, exist_ok=True)
        (backend_root / "src" / "main" / "java" / "com" / "example" / "web" / "major" / "controller").mkdir(
            parents=True,
            exist_ok=True,
        )
        (backend_root / "src" / "main" / "java" / "com" / "example" / "web" / "major" / "entity").mkdir(
            parents=True,
            exist_ok=True,
        )
        (frontend_root / "package.json").write_text(
            json.dumps(
                {
                    "dependencies": {
                        "vue": "2.6.10",
                        "vue-router": "3.0.6",
                        "axios": "0.18.1",
                        "element-ui": "2.13.2",
                    }
                },
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        (frontend_root / "src" / "api" / "major.js").write_text(
            "import request from '@/utils/request'\nexport function listMajor() { return request({ url: '/api/major/list' }) }\n",
            encoding="utf-8",
        )
        (frontend_root / "src" / "api" / "dormRoom.js").write_text(
            "import request from '@/utils/request'\n"
            "export function listDormRoom() { return request({ url: '/api/dormRoom/list' }) }\n"
            "export function listRepair() { return request({ url: '/api/repair/list' }) }\n",
            encoding="utf-8",
        )
        (frontend_root / "src" / "layout" / "index.vue").write_text("<template><div>layout</div></template>\n", encoding="utf-8")
        (backend_root / "pom.xml").write_text(
            "\n".join(
                [
                    "<project>",
                    "  <parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>2.4.4</version></parent>",
                    "  <dependencies>",
                    "    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>",
                    "    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-boot-starter</artifactId><version>3.4.2</version></dependency>",
                    "  </dependencies>",
                    "</project>",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        (backend_root / "src" / "main" / "java" / "com" / "example" / "DemoApplication.java").write_text(
            "package com.example;\nimport org.springframework.boot.autoconfigure.SpringBootApplication;\n@SpringBootApplication\npublic class DemoApplication {}\n",
            encoding="utf-8",
        )
        (backend_root / "src" / "main" / "java" / "com" / "example" / "web" / "major" / "controller" / "MajorController.java").write_text(
            "package com.example.web.major.controller;\n"
            "import org.springframework.web.bind.annotation.GetMapping;\n"
            "import org.springframework.web.bind.annotation.RequestMapping;\n"
            "import org.springframework.web.bind.annotation.RestController;\n"
            "@RestController\n@RequestMapping(\"/api/major\")\n"
            "public class MajorController {\n"
            "  @GetMapping(\"/list\") public String list() { return \"ok\"; }\n"
            "}\n",
            encoding="utf-8",
        )
        (backend_root / "src" / "main" / "java" / "com" / "example" / "web" / "major" / "entity" / "SchoolMajor.java").write_text(
            "package com.example.web.major.entity;\n"
            "import com.baomidou.mybatisplus.annotation.TableField;\n"
            "import com.baomidou.mybatisplus.annotation.TableId;\n"
            "import com.baomidou.mybatisplus.annotation.TableName;\n"
            "@TableName(\"school_major\")\n"
            "public class SchoolMajor {\n"
            "  @TableId private Long majorId;\n"
            "  private Long collageId;\n"
            "  private String majorName;\n"
            "  @TableField(exist = false) private String collageName;\n"
            "}\n",
            encoding="utf-8",
        )

        source_paths = detect_source_paths(edge_project, "")
        stack = detect_stack(edge_project, source_paths, "")
        entity_details = _backend_entity_class_details(edge_project, source_paths.get("backend"))
        frontend_entity_details = _frontend_api_entity_details(edge_project, source_paths.get("frontend"))
        school_major = next((item for item in entity_details if item.get("table") == "school_major"), {})
        column_names = [str(item.get("name") or "") for item in school_major.get("columns") or []]
        frontend_entity_labels = [str(item.get("label") or "") for item in frontend_entity_details]

        exam_project = out_root / "online_exam_detection_fixture_project"
        (exam_project / "backend" / "src" / "main" / "java" / "com" / "example" / "controller").mkdir(
            parents=True,
            exist_ok=True,
        )
        (exam_project / "frontend").mkdir(parents=True, exist_ok=True)
        (exam_project / "doc" / "sql").mkdir(parents=True, exist_ok=True)
        (exam_project / "frontend" / "package.json").write_text(
            json.dumps({"dependencies": {"vue": "2.6.14", "axios": "0.21.1"}}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        (exam_project / "backend" / "pom.xml").write_text(
            "\n".join(
                [
                    "<project>",
                    "  <parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>2.3.12.RELEASE</version></parent>",
                    "  <dependencies><dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency></dependencies>",
                    "</project>",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        (exam_project / "backend" / "src" / "main" / "java" / "com" / "example" / "controller" / "ExamController.java").write_text(
            "package com.example.controller;\n"
            "import org.springframework.web.bind.annotation.RequestMapping;\n"
            "import org.springframework.web.bind.annotation.RestController;\n"
            "@RestController\n@RequestMapping(\"/api/exam\")\n"
            "public class ExamController {}\n",
            encoding="utf-8",
        )
        (exam_project / "doc" / "sql" / "exam.sql").write_text(
            "\n".join(
                [
                    "CREATE TABLE exam (exam_id bigint primary key, exam_name varchar(255));",
                    "CREATE TABLE question (question_id bigint primary key, question_name varchar(255), question_type_id bigint);",
                    "CREATE TABLE question_type (type_id bigint primary key, type_name varchar(255));",
                    "CREATE TABLE question_option (option_id bigint primary key, question_id bigint, option_name varchar(255));",
                    "CREATE TABLE exam_record (exam_record_id bigint, exam_id bigint, exam_joiner_id bigint, PRIMARY KEY USING BTREE (exam_record_id)) COMMENT='考试记录表';",
                    "CREATE TABLE exam_record_level (level_id bigint primary key, level_name varchar(255));",
                    "CREATE TABLE product (product_id bigint primary key comment '主键,编号', product_name varchar(255) comment '商品,名称', category_id bigint comment '分类ID') COMMENT='商品表';",
                    "CREATE TABLE category (category_id bigint primary key, category_name varchar(255)) DEFAULT CHARSET=utf8mb4 COMMENT='分类表;业务''分类';",
                    "CREATE TABLE `demo`.`audit_log` (log_id bigint primary key, exam_id bigint, action_name varchar(255)) ENGINE=InnoDB COMMENT='审计日志表';",
                    "-- CREATE TABLE ghost (ghost_id bigint primary key, user_id bigint) COMMENT='幽灵表';",
                    "/* CREATE TABLE shadow_log (shadow_id bigint primary key) COMMENT='影子日志表'; */",
                    "CREATE TABLE hibernate_sequence (next_val bigint);",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        exam_workspace = out_root / "online_exam_detection_fixture_workspace"
        (exam_workspace / "workflow" / "configs").mkdir(parents=True, exist_ok=True)
        write_json(
            exam_workspace / "workflow" / "configs" / "project_manifest.json",
            {
                "project_root": str(exam_project),
                "source_paths": {
                    "frontend": "frontend",
                    "backend": "backend",
                    "database": "doc/sql/exam.sql",
                },
            },
        )
        exam_config = {
            "metadata": {"title": "在线考试系统"},
            "project_manifest": "workflow/configs/project_manifest.json",
            "image_generation": {"enabled": True},
            "semantics": {
                "profile_json": "docs/writing/semantic_profile.json",
                "enable_builtin_domain_packs": False,
            },
        }
        exam_semantic_profile_path = exam_workspace / "docs" / "writing" / "semantic_profile.json"
        write_json(exam_semantic_profile_path, _load_profile_example("online_exam"))
        exam_semantic_profile = load_semantic_profile(exam_config, exam_workspace)
        exam_frontend_details = _frontend_api_entity_details(
            exam_project,
            "frontend",
            exam_semantic_profile,
            enable_builtin_domain_packs=False,
        )
        exam_entity_labels = [str(item.get("label") or "") for item in exam_frontend_details]
        exam_ai_specs = resolved_ai_figure_entries(exam_config, exam_workspace)
        exam_ai_labels = [str(item) for item in exam_ai_specs.get("4.1", {}).get("semantic_labels") or []]
        exam_ai_text = "\n".join(exam_ai_labels)
        exam_5_1_prompt = str(exam_ai_specs.get("5.1", {}).get("prompt") or "")
        exam_sql_details = _parse_sql_table_details(exam_project / "doc" / "sql" / "exam.sql")
        exam_sql_selected = _select_sql_er_table_details(
            exam_sql_details,
            exam_semantic_profile,
            enable_builtin_domain_packs=False,
        )
        exam_sql_dsl = _build_generic_er_dsl(
            exam_sql_selected,
            [],
            max_relationships=8,
            max_columns_per_entity=4,
            semantic_profile=exam_semantic_profile,
            enable_builtin_domain_packs=False,
        )
        generic_sql_selected = _select_sql_er_table_details(exam_sql_details)
        generic_sql_dsl = _build_generic_er_dsl(
            generic_sql_selected,
            [],
            max_relationships=8,
            max_columns_per_entity=4,
        )
        question_no_profile_config = {
            "metadata": {"title": "Question Feedback System"},
            "project_manifest": "workflow/configs/project_manifest.json",
            "image_generation": {"enabled": True},
            "semantics": {
                "profile_json": "docs/writing/semantic_profile.json",
                "enable_builtin_domain_packs": False,
            },
        }
        question_no_profile_workspace = out_root / "question_feedback_no_profile_workspace"
        (question_no_profile_workspace / "workflow" / "configs").mkdir(parents=True, exist_ok=True)
        write_json(
            question_no_profile_workspace / "workflow" / "configs" / "project_manifest.json",
            {
                "project_root": str(exam_project),
                "source_paths": {
                    "frontend": "frontend",
                    "backend": "backend",
                    "database": "doc/sql/exam.sql",
                },
            },
        )
        question_no_profile = empty_semantic_profile(
            source_path=question_no_profile_workspace / "docs" / "writing" / "semantic_profile.json",
            exists=False,
        )
        question_no_profile_details = _frontend_api_entity_details(
            exam_project,
            "frontend",
            question_no_profile,
            enable_builtin_domain_packs=False,
        )
        question_no_profile_labels = [str(item.get("label") or "") for item in question_no_profile_details]
        question_no_profile_ai_specs = resolved_ai_figure_entries(question_no_profile_config, question_no_profile_workspace)
        question_no_profile_ai_labels = [
            str(item)
            for item in (question_no_profile_ai_specs.get("4.1", {}).get("semantic_labels") or [])
        ]
        product_sql_detail = next((item for item in exam_sql_details if item.get("table") == "product"), {})
        category_sql_detail = next((item for item in exam_sql_details if item.get("table") == "category"), {})
        audit_sql_detail = next((item for item in exam_sql_details if item.get("table") == "audit_log"), {})
        ruoyi_project = out_root / "ruoyi_like_sql_detection_fixture_project"
        (ruoyi_project / "sql").mkdir(parents=True, exist_ok=True)
        ruoyi_quartz_sql = ruoyi_project / "sql" / "quartz.sql"
        ruoyi_business_sql = ruoyi_project / "sql" / "ry_20260417.sql"
        ruoyi_readme = ruoyi_project / "README.md"
        ruoyi_quartz_sql.write_text(
            "\n".join(
                [
                    "CREATE TABLE QRTZ_JOB_DETAILS (SCHED_NAME varchar(120), JOB_NAME varchar(200));",
                    "CREATE TABLE QRTZ_TRIGGERS (SCHED_NAME varchar(120), TRIGGER_NAME varchar(200));",
                    "CREATE TABLE QRTZ_CRON_TRIGGERS (SCHED_NAME varchar(120), TRIGGER_NAME varchar(200));",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        ruoyi_business_sql.write_text(
            "\n".join(
                [
                    "CREATE TABLE sys_user (user_id bigint primary key, user_name varchar(64));",
                    "CREATE TABLE sys_role (role_id bigint primary key, role_name varchar(64));",
                    "CREATE TABLE sys_menu (menu_id bigint primary key, menu_name varchar(64));",
                    "CREATE TABLE sys_user_role (user_id bigint, role_id bigint);",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        ruoyi_readme.write_text(
            "User management flow: create user account; grant role permissions; query system menu.\n",
            encoding="utf-8",
        )
        ruoyi_source_paths = detect_source_paths(ruoyi_project, "")
        ruoyi_business_tables, _ruoyi_business_table_evidence = _extract_sql_tables_impl(
            ruoyi_project,
            ruoyi_business_sql,
        )
        ruoyi_quartz_tables, ruoyi_quartz_table_evidence = _extract_sql_tables_impl(
            ruoyi_project,
            ruoyi_quartz_sql,
        )
        ruoyi_quartz_er_details = _parse_sql_table_details(ruoyi_quartz_sql)
        ruoyi_flows, ruoyi_flow_evidence = _extract_business_flows_impl(
            [
                (ruoyi_quartz_sql, ruoyi_quartz_sql.read_text(encoding="utf-8")),
                (ruoyi_readme, ruoyi_readme.read_text(encoding="utf-8")),
            ],
            [],
            ["GetMapping /system/user/list"],
            ruoyi_project,
            add_evidence=_add_evidence_impl,
        )
        ruoyi_flow_text = "\n".join(
            [str(item) for item in ruoyi_flows]
            + [str(item.get("claim") or "") for item in ruoyi_flow_evidence]
            + [str(item.get("symbol") or "") for item in ruoyi_flow_evidence]
        )
        embedded_config = {
            "metadata": {"title": "Embedded Device Monitoring System"},
            "project_manifest": "workflow/configs/project_manifest.json",
            "image_generation": {"enabled": True},
            "semantics": {
                "profile_json": "docs/writing/semantic_profile.json",
                "enable_builtin_domain_packs": False,
            },
        }
        embedded_workspace = out_root / "embedded_monitoring_detection_fixture_workspace"
        (embedded_workspace / "workflow" / "configs").mkdir(parents=True, exist_ok=True)
        write_json(
            embedded_workspace / "workflow" / "configs" / "project_manifest.json",
            {
                "project_root": str(exam_project),
                "source_paths": {
                    "frontend": "frontend",
                    "backend": "backend",
                    "database": "doc/sql/exam.sql",
                },
            },
        )
        embedded_ai_specs = resolved_ai_figure_entries(embedded_config, embedded_workspace)
        embedded_forbidden = [str(item) for item in embedded_ai_specs.get("4.1", {}).get("forbidden_text_markers") or []]
        legacy_pack_workspace = out_root / "legacy_builtin_pack_warning_workspace"
        (legacy_pack_workspace / "workflow" / "configs").mkdir(parents=True, exist_ok=True)
        (legacy_pack_workspace / "polished_v3").mkdir(parents=True, exist_ok=True)
        (legacy_pack_workspace / "docs" / "writing").mkdir(parents=True, exist_ok=True)
        (legacy_pack_workspace / "docs" / "workflow").mkdir(parents=True, exist_ok=True)
        write_json(
            legacy_pack_workspace / "workflow" / "configs" / "project_manifest.json",
            {
                "project_root": str(exam_project),
                "title": "Legacy Traceability Fixture",
                "chain_platform": "fabric",
                "source_paths": {},
                "document_paths": {},
            },
        )
        write_json(
            legacy_pack_workspace / "workflow" / "configs" / "workspace.json",
            {
                "workspace_root": "../..",
                "project_manifest": "workflow/configs/project_manifest.json",
                "build": {"input_dir": "polished_v3"},
                "writing": {
                    "chapter_queue_json": "docs/writing/chapter_queue.json",
                    "orchestrator_skill_path": "workflow/skills/thesis-workflow-orchestrator/SKILL.md",
                    "resume_skill_path": "workflow/skills/thesis-workflow-resume/SKILL.md",
                },
                "semantics": {
                    "profile_json": "docs/writing/semantic_profile.json",
                    "enable_builtin_domain_packs": True,
                },
            },
        )
        write_json(legacy_pack_workspace / "docs" / "writing" / "chapter_queue.json", {"chapters": []})
        write_json(legacy_pack_workspace / "docs" / "workflow" / "review_state.json", {"active": False})
        legacy_check = run_workspace_check(legacy_pack_workspace / "workflow" / "configs" / "workspace.json")
        legacy_check_text = "\n".join(str(line) for line in legacy_check.get("lines") or [])

        for label, ok, actual, message in (
            (
                "split_layout_frontend_root",
                source_paths.get("frontend") == "student-dormitory-vue",
                source_paths,
                "split frontend root detection regressed",
            ),
            (
                "split_layout_backend_root",
                source_paths.get("backend") == "student-dormitory-java",
                source_paths,
                "split backend root detection regressed",
            ),
            (
                "split_layout_no_vue_api_as_backend",
                source_paths.get("backend") != "student-dormitory-vue/src/api",
                source_paths,
                "Vue src/api was incorrectly selected as backend",
            ),
            (
                "split_layout_frontend_stack",
                stack.get("frontend_framework") == "vue",
                stack,
                "split frontend stack detection regressed",
            ),
            (
                "split_layout_backend_stack",
                stack.get("backend_framework") == "spring-boot",
                stack,
                "split backend stack detection regressed",
            ),
            (
                "split_layout_entity_er_source",
                "majorId" in column_names and "majorName" in column_names and "collageName" not in column_names,
                {"entity_details": entity_details, "columns": column_names},
                "split backend entity scan cannot support generic E-R fallback",
            ),
            (
                "split_layout_frontend_api_er_fallback",
                "宿舍" in frontend_entity_labels and "报修" in frontend_entity_labels and "专业" in frontend_entity_labels,
                {"frontend_entity_details": frontend_entity_details, "labels": frontend_entity_labels},
                "frontend API route scan cannot support generic E-R fallback when database/backend entities are missing",
            ),
            (
                "online_exam_frontend_api_er_fallback",
                "考试" in exam_entity_labels and "题目" in exam_entity_labels and "考试记录" in exam_entity_labels,
                {"frontend_entity_details": exam_frontend_details, "labels": exam_entity_labels},
                "exam/question ordinary-system entities were not localized for generic E-R fallback",
            ),
            (
                "online_exam_ai_prompt_semantics",
                all(token in exam_ai_text for token in ("考试管理", "题目管理", "考试记录"))
                and "审计日志表" in exam_ai_text
                and "分类表" in exam_ai_text
                and "exam_record" not in exam_ai_text
                and "question_type" not in exam_ai_text
                and "category表" not in exam_ai_text
                and "hibernate_sequence" not in exam_ai_text,
                {"semantic_labels": exam_ai_labels},
                "exam/question AI figure semantics leaked raw table names or system sequence tables",
            ),
            (
                "online_exam_ai_5_1_three_layer_contract",
                _has_5_1_three_layer_contract(exam_5_1_prompt),
                exam_5_1_prompt,
                "online exam figure 5.1 prompt did not enforce the three-layer function-structure contract",
            ),
            (
                "online_exam_profile_example_source",
                ((exam_semantic_profile.get("metadata") or {}).get("owner") == "fixture-example")
                and ((exam_semantic_profile.get("metadata") or {}).get("project_family") == "online-exam")
                and ((exam_semantic_profile.get("metadata") or {}).get("review_status") == "reviewed"),
                exam_semantic_profile.get("metadata"),
                "online exam semantic profile should come from a fixture/example profile, not selftest hardcoded runtime defaults",
            ),
            (
                "question_no_profile_does_not_mean_exam_question",
                not any(label in question_no_profile_labels for label in ("考试", "题目", "考试记录", "题目选项"))
                and not any(label in question_no_profile_ai_labels for label in ("考试管理", "题目管理", "考试记录", "题目选项")),
                {
                    "frontend_labels": question_no_profile_labels,
                    "ai_labels": question_no_profile_ai_labels,
                },
                "a no-profile workspace containing question-like names should not inherit exam semantic labels",
            ),
            (
                "online_exam_sql_er_inline_primary_keys",
                all(
                    any(str(column.get("name") or "") == key and column.get("is_primary") for column in detail.get("columns") or [])
                    for detail, key in (
                        (next((item for item in exam_sql_details if item.get("table") == "exam"), {}), "exam_id"),
                        (next((item for item in exam_sql_details if item.get("table") == "question"), {}), "question_id"),
                        (next((item for item in exam_sql_details if item.get("table") == "exam_record"), {}), "exam_record_id"),
                    )
                ),
                {"sql_details": exam_sql_details},
                "inline SQL primary keys were not marked correctly for generic E-R source generation",
            ),
            (
                "online_exam_sql_er_ignores_commented_tables",
                all(str(item.get("table") or "") not in {"ghost", "shadow_log"} for item in exam_sql_details),
                {"sql_details": exam_sql_details},
                "SQL E-R parser incorrectly parsed CREATE TABLE statements inside SQL comments",
            ),
            (
                "online_exam_sql_er_core_dsl",
                all(token in exam_sql_dsl for token in ("考试(", "题目(", "考试记录(", "题目选项(", "题目类型("))
                and "hibernate_sequence" not in exam_sql_dsl
                and "考试记录 --- 1 --- < 记录 > --- N --- 考试" not in exam_sql_dsl
                and "考试 --- 1 --- < 产生记录 > --- N --- 考试记录" in exam_sql_dsl
                and "题目 --- 1 --- < 设置选项 > --- N --- 题目选项" in exam_sql_dsl,
                exam_sql_dsl,
                "online exam SQL E-R DSL did not preserve core Chinese entities and valid foreign-key relationships",
            ),
            (
                "generic_sql_er_table_comment_not_column_comment",
                product_sql_detail.get("label") == "商品表"
                and any(
                    str(column.get("name") or "") == "product_id" and str(column.get("label") or "") == "主键,编号"
                    for column in product_sql_detail.get("columns") or []
                ),
                {"product_sql_detail": product_sql_detail},
                "SQL E-R parser confused column COMMENT with table COMMENT",
            ),
            (
                "generic_sql_er_primary_comment_falls_back_to_identifier",
                "商品(_商品ID_" in generic_sql_dsl and "商品(_主键_" not in generic_sql_dsl,
                generic_sql_dsl,
                "SQL E-R display label should not use generic primary-key comments as entity attributes",
            ),
            (
                "generic_sql_er_default_charset_table",
                category_sql_detail.get("table") == "category" and category_sql_detail.get("label") == "分类表;业务'分类",
                {"category_sql_detail": category_sql_detail},
                "SQL E-R parser failed to parse table options that start with DEFAULT CHARSET or contain semicolons inside comments",
            ),
            (
                "generic_sql_er_record_table_label_not_over_compacted",
                "考试记录(" in exam_sql_dsl and "考试记录ID" in exam_sql_dsl,
                exam_sql_dsl,
                "SQL E-R compact label logic over-trimmed record-table labels such as 考试记录表",
            ),
            (
                "generic_sql_er_schema_qualified_table",
                audit_sql_detail.get("table") == "audit_log" and audit_sql_detail.get("label") == "审计日志表",
                {"audit_sql_detail": audit_sql_detail},
                "SQL E-R parser failed to parse schema-qualified table names",
            ),
            (
                "ruoyi_like_sql_intake_prefers_business_schema",
                ruoyi_source_paths.get("database") == "sql/ry_20260417.sql",
                {"source_paths": ruoyi_source_paths},
                "intake selected Quartz scheduler SQL instead of the business schema SQL",
            ),
            (
                "ruoyi_like_business_sql_table_extraction",
                {"sys_user", "sys_role", "sys_menu"}.issubset(set(ruoyi_business_tables)),
                {"business_tables": ruoyi_business_tables},
                "business SQL table extraction no longer sees ordinary RuoYi-style tables",
            ),
            (
                "ruoyi_like_quartz_sql_table_extraction_filtered",
                not ruoyi_quartz_tables and not ruoyi_quartz_table_evidence,
                {"quartz_tables": ruoyi_quartz_tables, "evidence": ruoyi_quartz_table_evidence},
                "Quartz scheduler tables leaked into database design table extraction",
            ),
            (
                "ruoyi_like_quartz_sql_er_parser_filtered",
                not ruoyi_quartz_er_details,
                {"quartz_er_details": ruoyi_quartz_er_details},
                "Quartz scheduler tables leaked into SQL E-R parser output",
            ),
            (
                "ruoyi_like_quartz_sql_business_flow_filtered",
                "QRTZ_" not in ruoyi_flow_text
                and "CREATE TABLE" not in ruoyi_flow_text
                and any("grant role permissions" in item for item in ruoyi_flows),
                {"flows": ruoyi_flows, "evidence": ruoyi_flow_evidence},
                "Quartz DDL leaked into business-flow extraction or README business hints were lost",
            ),
            (
                "embedded_title_does_not_trigger_dormitory_domain",
                not any(term in embedded_forbidden for term in ("宿舍", "床位", "调宿")),
                {"forbidden_text_markers": embedded_forbidden},
                "default no-profile AI semantics should not inject dormitory-domain forbidden terms",
            ),
            (
                "builtin_domain_pack_warning_visible",
                "semantic_compatibility:" in legacy_check_text
                and "enable_builtin_domain_packs=true" in legacy_check_text
                and "legacy health-record/traceability compatibility packs" in legacy_check_text,
                legacy_check_text,
                "check-workspace did not surface builtin-domain-pack compatibility warning",
            ),
        ):
            _record_assertion(stage, label, ok, actual, message)
    except SelftestFailure as exc:
        stage["status"] = 1
        stage["error"] = str(exc)
    except Exception as exc:
        stage["status"] = 1
        stage["error"] = str(exc)
    return stage


def _run_workspace_stage(config_path: Path, out_root: Path) -> dict[str, Any]:
    return _run_workspace_stage_impl(
        config_path,
        out_root,
        cli_path=_bundle_cli_path(),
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
    result = _run_selftest_suite_impl(
        workspace_config=workspace_config,
        out_root=out_root,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        bundle_version_info_fn=bundle_version_info,
        now_iso_fn=_now_iso,
        load_active_workspace_pointer_fn=_load_active_workspace_pointer,
        restore_active_workspace_pointer_fn=_restore_active_workspace_pointer,
        write_json=write_json,
        scan_generic_scope_markers_fn=_scan_generic_scope_markers,
        run_reference_library_stage_fn=_run_reference_library_stage,
        run_fixture_stage_fn=_run_fixture_stage,
        run_workspace_stage_fn=_run_workspace_stage,
        finalize_summary_fn=_finalize_selftest_summary,
        failure_cls=SelftestFailure,
    )
    intake_detection_stage = _run_intake_detection_stage(Path(result["out_root"]))
    result["intake_detection"] = intake_detection_stage
    _write_selftest_summary_checkpoint(result)
    if intake_detection_stage["status"] != 0:
        result["status"] = 1
        result["error"] = intake_detection_stage["error"] or "intake detection selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_system_fixture_stage = _run_general_system_fixture_stage(Path(result["out_root"]))
    result["general_system_fixture"] = general_system_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_system_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_system_fixture_stage["error"] or "general-system fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_library_fixture_stage = _run_general_library_fixture_stage(Path(result["out_root"]))
    result["general_library_fixture"] = general_library_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_library_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_library_fixture_stage["error"] or "general-library fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_repair_fixture_stage = _run_general_repair_fixture_stage(Path(result["out_root"]))
    result["general_repair_fixture"] = general_repair_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_repair_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_repair_fixture_stage["error"] or "general-repair fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_reservation_fixture_stage = _run_general_reservation_fixture_stage(Path(result["out_root"]))
    result["general_reservation_fixture"] = general_reservation_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_reservation_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_reservation_fixture_stage["error"] or "general-reservation fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_dormitory_fixture_stage = _run_general_dormitory_fixture_stage(Path(result["out_root"]))
    result["general_dormitory_fixture"] = general_dormitory_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_dormitory_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_dormitory_fixture_stage["error"] or "general-dormitory fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_dashboard_fixture_stage = _run_general_dashboard_fixture_stage(Path(result["out_root"]))
    result["general_dashboard_fixture"] = general_dashboard_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_dashboard_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_dashboard_fixture_stage["error"] or "general-dashboard fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_approval_fixture_stage = _run_general_approval_fixture_stage(Path(result["out_root"]))
    result["general_approval_fixture"] = general_approval_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_approval_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_approval_fixture_stage["error"] or "general-approval fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_analytics_fixture_stage = _run_general_analytics_fixture_stage(Path(result["out_root"]))
    result["general_analytics_fixture"] = general_analytics_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_analytics_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_analytics_fixture_stage["error"] or "general-analytics fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_cross_approval_fixture_stage = _run_general_cross_approval_fixture_stage(Path(result["out_root"]))
    result["general_cross_approval_fixture"] = general_cross_approval_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_cross_approval_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_cross_approval_fixture_stage["error"] or "general-cross-approval fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    general_public_service_fixture_stage = _run_general_public_service_fixture_stage(Path(result["out_root"]))
    result["general_public_service_fixture"] = general_public_service_fixture_stage
    _write_selftest_summary_checkpoint(result)
    if general_public_service_fixture_stage["status"] != 0:
        result["status"] = 1
        result["error"] = general_public_service_fixture_stage["error"] or "general-public-service fixture selftest failed"
        _write_selftest_summary_checkpoint(result)
    _write_selftest_summary_checkpoint(result)
    return result
