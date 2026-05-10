from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.authoring.chapter_profile import (
    _chapter5_screenshot_requirements,
    build_project_profile,
    chapter_definition,
    chapter_material_sections,
    chapter_module_implementation_policy,
    chapter_placeholder_policy,
    chapter_preferred_assets,
    chapter_required_appendix_items,
    chapter_required_assets,
    chapter_required_subsections,
    chapter_required_table_types,
    chapter_structure_source,
    chapter_title,
    flatten_section_outline,
    render_project_profile_md,
)
from core.shared.project_common import (
    ASSET_BUCKET_ORDER,
    CHAPTER_PACKET_SCHEMA_VERSION,
    CHAIN_LABELS,
    CHAPTER_BLUEPRINT,
    PROJECT_PROFILE_SCHEMA_VERSION,
    WRITING_ORDER,
    load_workspace_context,
    material_output_paths,
    read_json,
    read_text_safe,
    write_json,
    write_text,
    writing_output_paths,
)
from core.shared.semantic_profile import empty_semantic_profile, load_semantic_profile
from core.figures.page_screenshots import chapter5_test_screenshot_workspace_relpath, stage_chapter5_test_screenshots
from core.authoring.research_sidecar import (
    build_registry_fallback_index,
    build_research_index,
    research_papers_to_registry_entries,
    run_research_sidecar,
)
from core.authoring import assets as assets_mod
from core.authoring import citation_orchestrator as citation_orchestrator_mod
from core.authoring import chapter_finalizer as chapter_finalizer_mod
from core.authoring import chapter_orchestrator as chapter_orchestrator_mod
from core.authoring import chapter_packet_orchestrator as chapter_packet_orchestrator_mod
from core.authoring import code_contracts as code_contracts_mod
from core.authoring import outline_preparer as outline_preparer_mod
from core.authoring import outline_sync as outline_sync_mod
from core.authoring import packet_builder as packet_builder_mod
from core.authoring import writing_preparer as writing_preparer_mod
from core.authoring import literature as literature_mod
from core.authoring import diagnostics as diagnostics_mod
from core.authoring import packets as packets_mod

CHAPTER_THEME_MAP = {
    "01-绪论.md": {"domain", "platform", "access_control", "privacy"},
    "02-系统开发工具及技术介绍.md": {"platform", "smart_contract", "storage"},
    "03-需求分析.md": {"domain", "access_control"},
    "04-系统设计.md": {"platform", "access_control", "storage", "privacy"},
    "05-系统实现.md": {"platform", "smart_contract", "access_control"},
    "06-系统测试.md": {"platform"},
    "07-结论与展望.md": {"domain", "platform"},
    "00-摘要.md": {"domain", "platform", "access_control"},
    "00-Abstract.md": {"domain", "platform", "access_control"},
}

CHAPTER_WORD_GUIDANCE = {
    "00-摘要.md": "300-500 汉字",
    "00-Abstract.md": "200-350 English words",
    "01-绪论.md": "1500-2500 字",
    "02-系统开发工具及技术介绍.md": "1200-2200 字",
    "03-需求分析.md": "1500-2500 字",
    "04-系统设计.md": "2500-4000 字",
    "05-系统实现.md": "2500-4000 字",
    "06-系统测试.md": "1500-2500 字",
    "07-结论与展望.md": "800-1500 字",
}

PLACEHOLDER_MARKERS = [
    "待补",
    "TODO",
    "本文件由 scaffold 自动生成",
    "根据材料包补充",
    "Fill the English abstract",
    "补充研究现状与参考文献",
    "配图占位",
    "待按抽取资产生成表格",
]

STYLE_AVOID_PHRASES = [
    "本文",
    "本项目",
    "证据路径",
    "需要说明的是",
    "进行了说明",
    "展开说明",
    "主要说明",
    "总体设计说明",
    "进一步说明",
    "从运行环境看",
    "从系统职责看",
    "从接口组织方式看",
    "从当前代码目录看",
    "从接口分组看",
    "从目录结构看",
    "从应用意义上看",
    "从分层落点看",
    "从概念模型看",
    "从业务流程看",
    "从测试结果看",
]

MATERIAL_VOICE_PHRASES = [
    "后端测试报告",
    "测试报告",
    "测试记录",
    "测试文档",
    "联调文档",
    "联调记录",
    "项目总体说明",
    "部署说明",
    "启动说明",
    "现有项目代码",
    "代码证据",
]

OPENING_RECITAL_PATTERNS = [
    r"^本章主要",
    r"^本章详细",
    r"^本章介绍",
    r"^本章说明",
    r"^本章阐述",
]

SUMMARY_RECAP_PATTERNS = [
    r"本章首先",
    r"本章先",
    r"其次",
    r"然后",
    r"最后",
    r"分别对",
]

AUTO_TRANSITIONS = {
    "pending": {"prepared"},
    "prepared": {"drafted"},
    "drafted": {"polished"},
    "polished": {"reviewed"},
    "reviewed": set(),
}

MANUAL_TRANSITIONS = {
    "manual_pending": {"reviewed"},
    "reviewed": set(),
}

MODE_STATUS_MAP = {
    "auto": {"pending", "prepared", "drafted", "polished", "reviewed"},
    "manual": {"manual_pending", "reviewed"},
    "registry": {"managed"},
}

OUTLINE_SYNC_BLOCKING_STATUSES = {"stale", "legacy", "missing"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _default_chapter_title_map() -> dict[str, str]:
    return outline_preparer_mod.default_chapter_title_map(CHAPTER_BLUEPRINT)


def _load_or_build_project_profile(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    writing_paths: dict[str, Path],
    config: dict[str, Any] | None = None,
    workspace_root: Path | None = None,
) -> dict[str, Any]:
    semantic_profile_path = writing_paths.get("semantic_profile_json")
    semantic_profile = empty_semantic_profile(source_path=semantic_profile_path, exists=False)
    if semantic_profile_path is not None:
        semantics_config = dict(((config or {}).get("semantics") or {}))
        semantics_config["profile_json"] = str(semantic_profile_path)
        semantic_profile = load_semantic_profile({"semantics": semantics_config}, workspace_root or semantic_profile_path.parent)
    semantic_profile_signature = hashlib.sha256(
        json.dumps(semantic_profile, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()

    def build_with_semantics(profile_manifest: dict[str, Any], profile_material_pack: dict[str, Any]) -> dict[str, Any]:
        profile = build_project_profile(profile_manifest, profile_material_pack, semantic_profile)
        profile.setdefault("metadata", {})["semantic_profile_signature"] = semantic_profile_signature
        return profile

    def project_profile_needs_refresh_with_semantics(profile: dict[str, Any]) -> bool:
        if profile.get("metadata", {}).get("semantic_profile_signature") != semantic_profile_signature:
            return True
        return _project_profile_needs_refresh(profile)

    return outline_preparer_mod.load_or_build_project_profile(
        manifest,
        material_pack,
        writing_paths,
        read_json=read_json,
        write_json=write_json,
        write_text=write_text,
        build_project_profile_fn=build_with_semantics,
        render_project_profile_md_fn=render_project_profile_md,
        project_profile_needs_refresh_fn=project_profile_needs_refresh_with_semantics,
    )


def _project_profile_needs_refresh(profile: dict[str, Any]) -> bool:
    return outline_preparer_mod.project_profile_needs_refresh(
        profile,
        project_profile_schema_version=PROJECT_PROFILE_SCHEMA_VERSION,
        chapter_required_subsections_fn=chapter_required_subsections,
        chapter_definition_fn=chapter_definition,
        chapter_module_implementation_policy_fn=chapter_module_implementation_policy,
        chapter_required_assets_fn=chapter_required_assets,
        chapter5_screenshot_requirements_fn=_chapter5_screenshot_requirements,
    )


def _chapter_title_map(project_profile: dict[str, Any] | None = None) -> dict[str, str]:
    return outline_preparer_mod.chapter_title_map(
        project_profile,
        chapter_blueprint=CHAPTER_BLUEPRINT,
        chapter_title_fn=chapter_title,
    )


def _final_chapter_order(config: dict[str, Any]) -> list[str]:
    return outline_preparer_mod.final_chapter_order(config, chapter_blueprint=CHAPTER_BLUEPRINT)


def _render_outline_tree(sections: list[dict[str, Any]], depth: int = 0) -> list[str]:
    return outline_preparer_mod._render_outline_tree(sections, depth)


def _build_outline_tree(flat_outline: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return outline_preparer_mod._build_outline_tree(flat_outline)


def _build_thesis_outline(
    workspace_root: Path,
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    writing_paths: dict[str, Path],
) -> dict[str, Any]:
    return outline_preparer_mod.build_thesis_outline(
        workspace_root,
        config,
        manifest,
        project_profile,
        writing_paths,
        chapter_title_map_fn=_chapter_title_map,
        final_chapter_order_fn=_final_chapter_order,
        initial_queue_entry_fn=_initial_queue_entry,
        chapter_structure_source_fn=chapter_structure_source,
        chapter_definition_fn=chapter_definition,
        chapter_required_assets_fn=chapter_required_assets,
        chapter_required_subsections_fn=chapter_required_subsections,
        flatten_section_outline_fn=flatten_section_outline,
        now_iso_fn=_now_iso,
        writing_order=list(WRITING_ORDER),
    )


def _render_thesis_outline_md(outline: dict[str, Any]) -> str:
    return outline_preparer_mod.render_thesis_outline_md(outline)


def _markdown_bullet_lines(items: list[str] | None, *, fallback: str = "- none") -> list[str]:
    cleaned = [f"- {item}" for item in (items or []) if str(item).strip()]
    return cleaned or [fallback]


def _research_contract(chapter: str) -> dict[str, bool]:
    return packets_mod.research_contract(chapter)


def _chapter_execution_steps(chapter: str, queue_entry: dict[str, Any], skill_rel_path: str, target_path: str) -> list[str]:
    return packets_mod.chapter_execution_steps(chapter, queue_entry, skill_rel_path, target_path)


def _output_contract(chapter: str, title: str, target_path: str, queue_entry: dict[str, Any], project_profile: dict[str, Any]) -> dict[str, Any]:
    return packets_mod.output_contract(
        chapter,
        title,
        target_path,
        queue_entry,
        project_profile,
        chapter_structure_source=chapter_structure_source,
        chapter_required_subsections=chapter_required_subsections,
        chapter_required_assets=chapter_required_assets,
        chapter_required_table_types=chapter_required_table_types,
        chapter_required_appendix_items=chapter_required_appendix_items,
        chapter_placeholder_policy=chapter_placeholder_policy,
        chapter_module_implementation_policy=chapter_module_implementation_policy,
    )


def _finalize_contract(queue_entry: dict[str, Any]) -> dict[str, str]:
    return packets_mod.finalize_contract(queue_entry)


def _validate_prepare_mode(queue_entry: dict[str, Any], chapter: str) -> None:
    packets_mod.validate_prepare_mode(queue_entry, chapter)


def _validate_transition(queue_entry: dict[str, Any], new_status: str, chapter: str) -> None:
    packets_mod.validate_transition(
        queue_entry,
        new_status,
        chapter,
        auto_transitions=AUTO_TRANSITIONS,
        manual_transitions=MANUAL_TRANSITIONS,
    )


def _initial_queue_entry(filename: str, title: str, structure_source: str, workspace_root: Path, writing_paths: dict[str, Path], config: dict[str, Any]) -> dict[str, Any]:
    return packets_mod.initial_queue_entry(
        filename,
        title,
        structure_source,
        workspace_root,
        writing_paths,
        config,
        writing_order=WRITING_ORDER,
        relative_to_workspace=_relative_to_workspace,
    )


def _merge_queue_entry(existing: dict[str, Any] | None, fresh: dict[str, Any]) -> dict[str, Any]:
    return packets_mod.merge_queue_entry(existing, fresh, mode_status_map=MODE_STATUS_MAP)


def _write_packet_stub_if_missing(packet_path: Path, packet_stub: dict[str, Any]) -> None:
    packets_mod.write_packet_stub_if_missing(packet_path, packet_stub, write_json=write_json)


def _write_review_stub_if_missing(review_path: Path, review_content: str) -> None:
    packets_mod.write_review_stub_if_missing(review_path, review_content, write_text=write_text)


def _write_brief_stub_if_missing(brief_path: Path, chapter: str, title: str, target_path: str) -> None:
    packets_mod.write_brief_stub_if_missing(brief_path, chapter, title, target_path, write_text=write_text)


def _select_references_for_chapter(registry: dict[str, Any], chapter: str) -> list[dict[str, Any]]:
    return packets_mod.select_references_for_chapter(registry, chapter, CHAPTER_THEME_MAP)


def _brief_style_rules(chapter: str, research_contract: dict[str, Any]) -> list[str]:
    return packets_mod.brief_style_rules(chapter, research_contract)


def _brief_entry_ids(entries: list[dict[str, Any]]) -> str:
    return packets_mod.brief_entry_ids(entries)


def _render_table_spec_for_brief(table_spec: dict[str, Any]) -> list[str]:
    return packets_mod.render_table_spec_for_brief(table_spec)


def _render_chapter_brief_md(packet: dict[str, Any], debug_packet_md_rel_path: str) -> str:
    packet = dict(packet)
    packet.setdefault("asset_bucket_order", ASSET_BUCKET_ORDER)
    return packets_mod.render_chapter_brief_md(packet, debug_packet_md_rel_path, markdown_bullet_lines=_markdown_bullet_lines)


def _render_chapter_packet_md(packet: dict[str, Any]) -> str:
    return packets_mod.render_chapter_packet_md(packet, markdown_bullet_lines=_markdown_bullet_lines, asset_bucket_order=ASSET_BUCKET_ORDER)


def _render_chapter_start_md(packet: dict[str, Any], brief_rel_path: str, debug_packet_rel_path: str) -> str:
    return packets_mod.render_chapter_start_md(packet, brief_rel_path, debug_packet_rel_path, markdown_bullet_lines=_markdown_bullet_lines)


def _format_references_md(registry: dict[str, Any]) -> str:
    return diagnostics_mod.format_references_md(registry, render_reference_text=_render_reference_text)


def _collect_placeholders(text: str) -> list[str]:
    return diagnostics_mod.collect_placeholders(text, PLACEHOLDER_MARKERS)


def _strip_markdown_for_diagnostics(text: str) -> str:
    return diagnostics_mod.strip_markdown_for_diagnostics(text)


def _extract_heading_section(text: str, heading_title: str) -> str:
    return diagnostics_mod.extract_heading_section(text, heading_title)


def _first_body_paragraph(text: str) -> str:
    return diagnostics_mod.first_body_paragraph(text)


def _extract_citation_sequence(text: str) -> list[int]:
    return diagnostics_mod.extract_citation_sequence(text)


def _citation_diagnostics(sequence: list[int], text: str = "") -> dict[str, Any]:
    return diagnostics_mod.citation_diagnostics(sequence, text)


def _style_diagnostics(text: str) -> list[str]:
    return diagnostics_mod.style_diagnostics(text, style_avoid_phrases=STYLE_AVOID_PHRASES, material_voice_phrases=MATERIAL_VOICE_PHRASES)


def _style_diagnostic_summary(chapter: str, text: str) -> dict[str, Any]:
    return diagnostics_mod.style_diagnostic_summary(
        chapter,
        text,
        style_avoid_phrases=STYLE_AVOID_PHRASES,
        material_voice_phrases=MATERIAL_VOICE_PHRASES,
        opening_recital_patterns=OPENING_RECITAL_PATTERNS,
        summary_recap_patterns=SUMMARY_RECAP_PATTERNS,
    )


def _workspace_citation_state(workspace_root: Path, config: dict[str, Any]) -> list[dict[str, Any]]:
    return diagnostics_mod.workspace_citation_state(
        workspace_root,
        config,
        final_chapter_order=_final_chapter_order,
        read_text_safe=read_text_safe,
    )


def _normalize_workspace_citations(
    workspace_root: Path,
    config: dict[str, Any],
    writing_paths: dict[str, Path],
    registry: dict[str, Any],
) -> dict[str, Any]:
    return diagnostics_mod.normalize_workspace_citations(
        workspace_root,
        config,
        writing_paths,
        registry,
        final_chapter_order=_final_chapter_order,
        now_iso=_now_iso,
        write_json=write_json,
        write_text=write_text,
        read_text_safe=read_text_safe,
        markdown_bullet_lines=_markdown_bullet_lines,
        render_reference_text=_render_reference_text,
    )


def _write_thesis_outline(
    workspace_root: Path,
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    writing_paths: dict[str, Path],
) -> dict[str, Path]:
    return outline_preparer_mod.write_thesis_outline(
        workspace_root,
        config,
        manifest,
        project_profile,
        writing_paths,
        build_thesis_outline_fn=_build_thesis_outline,
        render_thesis_outline_md_fn=_render_thesis_outline_md,
        write_json=write_json,
        write_text=write_text,
    )


def _outline_signature(payload: dict[str, Any]) -> str:
    return outline_sync_mod.outline_signature(payload)


def _build_chapter_outline_snapshot(
    chapter: str,
    title: str,
    required_subsections: list[str],
    required_assets: list[str],
    section_outline: list[dict[str, Any]],
) -> dict[str, Any]:
    return outline_sync_mod.build_chapter_outline_snapshot(
        chapter,
        title,
        required_subsections,
        required_assets,
        section_outline,
    )


def _chapter_outline_snapshot(
    thesis_outline: dict[str, Any],
    chapter: str,
    fallback_title: str = "",
    fallback_required_subsections: list[str] | None = None,
    fallback_required_assets: list[str] | None = None,
    fallback_section_outline: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return outline_sync_mod.chapter_outline_snapshot(
        thesis_outline,
        chapter,
        fallback_title,
        fallback_required_subsections,
        fallback_required_assets,
        fallback_section_outline,
    )


def _detect_packet_kind(packet: dict[str, Any]) -> str:
    return outline_sync_mod.detect_packet_kind(packet)


def _resolve_packet_outline_sync(
    packet_path: Path,
    current_snapshot: dict[str, Any],
    current_outline_generated_at: str,
) -> dict[str, Any]:
    return outline_sync_mod.resolve_packet_outline_sync(
        packet_path,
        current_snapshot,
        current_outline_generated_at,
        read_json=read_json,
    )


def run_prepare_outline(config_path: Path) -> dict[str, Path]:
    def load_or_build_project_profile_with_context(
        manifest: dict[str, Any],
        material_pack: dict[str, Any],
        writing_paths: dict[str, Path],
    ) -> dict[str, Any]:
        ctx = load_workspace_context(config_path)
        return _load_or_build_project_profile(
            manifest,
            material_pack,
            writing_paths,
            config=ctx["config"],
            workspace_root=ctx["workspace_root"],
        )

    return outline_preparer_mod.prepare_outline(
        config_path,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        material_output_paths=material_output_paths,
        read_json=read_json,
        load_or_build_project_profile_fn=load_or_build_project_profile_with_context,
        write_thesis_outline_fn=_write_thesis_outline,
    )


def _normalize_chapter_name(chapter: str) -> str:
    return Path(chapter).name


def _extract_theme_keywords(text: str) -> set[str]:
    return literature_mod.extract_theme_keywords(text)


def _generate_queries(manifest: dict[str, Any], material_pack: dict[str, Any]) -> list[str]:
    return literature_mod.generate_queries(manifest, material_pack, chain_labels=CHAIN_LABELS)


def _chapter1_section11_prompt(project_profile: dict[str, Any]) -> str:
    return literature_mod.chapter1_section11_prompt(project_profile)


def _strip_html_tags(text: str) -> str:
    return literature_mod.strip_html_tags(text)


def _crossref_search(query: str, rows: int = 8, from_year: int = 2019) -> list[dict[str, Any]]:
    return literature_mod.crossref_search(query, rows=rows, from_year=from_year)


def _dedupe_references(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return literature_mod.dedupe_references(entries)


def _render_literature_md(pack: dict[str, Any]) -> str:
    return literature_mod.render_literature_md(pack, markdown_bullet_lines=_markdown_bullet_lines)


def _render_reference_text(entry: dict[str, Any]) -> str:
    return literature_mod.render_reference_text(entry)


def _build_reference_registry(entries: list[dict[str, Any]]) -> dict[str, Any]:
    return literature_mod.build_reference_registry(entries, now_iso=_now_iso)


def run_literature(
    config_path: Path,
    min_refs: int = 15,
    max_refs: int = 18,
    enable_research_sidecar: bool = True,
) -> dict[str, Path]:
    return literature_mod.run_literature(
        config_path,
        min_refs=min_refs,
        max_refs=max_refs,
        enable_research_sidecar=enable_research_sidecar,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        material_output_paths=material_output_paths,
        read_json=read_json,
        write_json=write_json,
        write_text=write_text,
        relative_to_workspace=_relative_to_workspace,
        now_iso=_now_iso,
        markdown_bullet_lines=_markdown_bullet_lines,
        run_research_sidecar=run_research_sidecar,
        build_research_index=build_research_index,
        build_registry_fallback_index=build_registry_fallback_index,
        research_papers_to_registry_entries=research_papers_to_registry_entries,
        chain_labels=CHAIN_LABELS,
    )

def _relative_to_workspace(path: Path, workspace_root: Path) -> str:
    try:
        return str(path.relative_to(workspace_root))
    except Exception:
        return str(path)


def _packet_slug(text: str) -> str:
    return assets_mod.packet_slug(text)


def _flatten_material_assets(material_pack: dict[str, Any], section_names: list[str]) -> list[dict[str, Any]]:
    return assets_mod.flatten_material_assets(material_pack, section_names, asset_bucket_order=ASSET_BUCKET_ORDER)


def _asset_matches_requirement(asset: dict[str, Any], requirement: dict[str, Any], chapter: str) -> bool:
    return assets_mod.asset_matches_requirement(asset, requirement, chapter)


def _section_number_prefix(section: str) -> str:
    return assets_mod.section_number_prefix(section)


def _asset_section_match_score(asset: dict[str, Any], requirement: dict[str, Any]) -> int:
    return assets_mod.asset_section_match_score(asset, requirement)


def _asset_selection_sort_key(asset: dict[str, Any], requirement: dict[str, Any] | None = None) -> tuple[int, int, int, str]:
    return assets_mod.asset_selection_sort_key(asset, requirement)


def _pick_ranked_asset(
    matches: list[dict[str, Any]],
    requirement: dict[str, Any],
    selected_ids: set[str],
    used_groups: set[str] | None = None,
) -> dict[str, Any] | None:
    return assets_mod.pick_ranked_asset(matches, requirement, selected_ids, used_groups)


def _placeholder_asset(chapter: str, requirement: dict[str, Any], index: int = 0) -> dict[str, Any]:
    return assets_mod.placeholder_asset(chapter, requirement, index)


def _needs_literal_output_marker(requirement: dict[str, Any]) -> bool:
    return assets_mod.needs_literal_output_marker(requirement)


def _resolve_chapter_assets(
    material_pack: dict[str, Any],
    project_profile: dict[str, Any],
    chapter: str,
) -> dict[str, Any]:
    return assets_mod.resolve_chapter_assets(
        material_pack,
        project_profile,
        chapter,
        asset_bucket_order=ASSET_BUCKET_ORDER,
        chapter_material_sections=chapter_material_sections,
        chapter_required_assets=chapter_required_assets,
        chapter_preferred_assets=chapter_preferred_assets,
        chapter_required_appendix_items=chapter_required_appendix_items,
        chapter_placeholder_policy=chapter_placeholder_policy,
        chapter5_test_screenshot_workspace_relpath=chapter5_test_screenshot_workspace_relpath,
    )


def _load_code_evidence_pack(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    return code_contracts_mod.load_code_evidence_pack(
        config,
        workspace_root,
        material_output_paths=material_output_paths,
        read_json=read_json,
    )


def _code_entry_payload(entry: dict[str, Any]) -> dict[str, Any]:
    return code_contracts_mod.code_entry_payload(entry)


def _entry_match_text(entry: dict[str, Any]) -> str:
    return code_contracts_mod.entry_match_text(entry)


def _select_preferred_entry_count(entries: list[dict[str, Any]], min_required: int, preferred: int) -> int:
    return code_contracts_mod.select_preferred_entry_count(entries, min_required, preferred)


def _select_entries_for_subfunction_coverage(
    entries: list[dict[str, Any]],
    subfunctions: list[dict[str, Any]],
    min_required: int,
    preferred: int,
) -> list[dict[str, Any]]:
    return code_contracts_mod.select_entries_for_subfunction_coverage(entries, subfunctions, min_required, preferred)


def _module_subfunction_contracts(module: dict[str, Any], module_index: int) -> list[dict[str, Any]]:
    return code_contracts_mod.module_subfunction_contracts(module, module_index)


def _pick_best_subfunction_index(entry: dict[str, Any], subfunctions: list[dict[str, Any]]) -> int:
    return code_contracts_mod.pick_best_subfunction_index(entry, subfunctions)


def _remove_subfunction_entry(subfunction: dict[str, Any], entry_id: str) -> dict[str, Any] | None:
    return code_contracts_mod.remove_subfunction_entry(subfunction, entry_id)


def _rebalance_subfunction_contracts(subfunctions: list[dict[str, Any]]) -> None:
    code_contracts_mod.rebalance_subfunction_contracts(subfunctions)


def _resolve_chapter5_code_contract(project_profile: dict[str, Any], code_pack: dict[str, Any]) -> dict[str, Any]:
    return code_contracts_mod.resolve_chapter5_code_contract(
        project_profile,
        code_pack,
        chapter_module_implementation_policy=chapter_module_implementation_policy,
    )




def run_prepare_writing(config_path: Path) -> dict[str, Path]:
    return writing_preparer_mod.prepare_writing(
        config_path,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        material_output_paths=material_output_paths,
        read_json=read_json,
        write_json=write_json,
        now_iso_fn=_now_iso,
        relative_to_workspace_fn=_relative_to_workspace,
        load_or_build_project_profile_fn=_load_or_build_project_profile,
        write_thesis_outline_fn=_write_thesis_outline,
        chapter_title_map_fn=_chapter_title_map,
        merge_queue_entry_fn=_merge_queue_entry,
        initial_queue_entry_fn=_initial_queue_entry,
        chapter_structure_source_fn=chapter_structure_source,
        write_packet_stub_if_missing_fn=_write_packet_stub_if_missing,
        chapter_packet_schema_version=CHAPTER_PACKET_SCHEMA_VERSION,
        chapter_required_assets_fn=chapter_required_assets,
        research_contract_fn=_research_contract,
        chapter_execution_steps_fn=_chapter_execution_steps,
        write_brief_stub_if_missing_fn=_write_brief_stub_if_missing,
        write_review_stub_if_missing_fn=_write_review_stub_if_missing,
        chapter_outline_snapshot_fn=_chapter_outline_snapshot,
        resolve_packet_outline_sync_fn=_resolve_packet_outline_sync,
        writing_order=list(WRITING_ORDER),
    )


def _chapter_packet(
    chapter: str,
    title: str,
    queue_entry: dict[str, Any],
    thesis_outline: dict[str, Any],
    material_pack: dict[str, Any],
    code_pack: dict[str, Any],
    registry: dict[str, Any],
    project_profile: dict[str, Any],
    skill_rel_path: str,
    target_path: str,
    project_profile_rel_path: str,
    code_evidence_pack_rel_path: str,
    code_snippets_dir_rel_path: str,
    code_screenshots_dir_rel_path: str,
    thesis_outline_json_rel_path: str,
    thesis_outline_md_rel_path: str,
    research_index_json_rel_path: str,
    research_index_md_rel_path: str,
    research_dir_rel_path: str,
    research_skill_rel_path: str,
    paper_reader_skill_rel_path: str,
) -> dict[str, Any]:
    return chapter_packet_orchestrator_mod.build_chapter_packet(
        chapter,
        title,
        queue_entry,
        thesis_outline,
        material_pack,
        code_pack,
        registry,
        project_profile,
        skill_rel_path,
        target_path,
        project_profile_rel_path,
        code_evidence_pack_rel_path,
        code_snippets_dir_rel_path,
        code_screenshots_dir_rel_path,
        thesis_outline_json_rel_path,
        thesis_outline_md_rel_path,
        research_index_json_rel_path,
        research_index_md_rel_path,
        research_dir_rel_path,
        research_skill_rel_path,
        paper_reader_skill_rel_path,
        now_iso_fn=_now_iso,
        chapter_definition_fn=chapter_definition,
        chapter_material_sections_fn=chapter_material_sections,
        flatten_section_outline_fn=flatten_section_outline,
        resolve_chapter_assets_fn=_resolve_chapter_assets,
        resolve_chapter5_code_contract_fn=_resolve_chapter5_code_contract,
        select_references_for_chapter_fn=_select_references_for_chapter,
        research_contract_fn=_research_contract,
        chapter_required_subsections_fn=chapter_required_subsections,
        chapter_required_assets_fn=chapter_required_assets,
        chapter_outline_snapshot_fn=_chapter_outline_snapshot,
        chapter1_section11_prompt_fn=_chapter1_section11_prompt,
        chapter_structure_source_fn=chapter_structure_source,
        chapter_execution_steps_fn=_chapter_execution_steps,
        output_contract_fn=_output_contract,
        finalize_contract_fn=_finalize_contract,
        packet_builder_mod=packet_builder_mod,
        chapter_packet_schema_version=CHAPTER_PACKET_SCHEMA_VERSION,
        chapter_word_guidance=CHAPTER_WORD_GUIDANCE,
    )




def run_prepare_chapter(config_path: Path, chapter: str) -> dict[str, Path]:
    return chapter_orchestrator_mod.prepare_chapter(
        config_path,
        chapter,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        material_output_paths=material_output_paths,
        read_json=read_json,
        write_json=write_json,
        write_text=write_text,
        now_iso_fn=_now_iso,
        relative_to_workspace_fn=_relative_to_workspace,
        normalize_chapter_name_fn=_normalize_chapter_name,
        chapter_title_map_fn=_chapter_title_map,
        validate_prepare_mode_fn=_validate_prepare_mode,
        chapter_packet_fn=_chapter_packet,
        load_code_evidence_pack_fn=_load_code_evidence_pack,
        load_or_build_project_profile_fn=_load_or_build_project_profile,
        render_chapter_packet_md_fn=_render_chapter_packet_md,
        render_chapter_brief_md_fn=_render_chapter_brief_md,
        stage_chapter5_test_screenshots_fn=stage_chapter5_test_screenshots,
    )


def run_start_chapter(config_path: Path, chapter: str) -> dict[str, Path]:
    return chapter_orchestrator_mod.start_chapter(
        config_path,
        chapter,
        prepare_chapter_fn=run_prepare_chapter,
        load_workspace_context=load_workspace_context,
        read_json=read_json,
        write_text=write_text,
        render_chapter_start_md_fn=_render_chapter_start_md,
        relative_to_workspace_fn=_relative_to_workspace,
    )




def run_normalize_citations(config_path: Path) -> dict[str, Path]:
    return citation_orchestrator_mod.normalize_citations(
        config_path,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        read_json=read_json,
        normalize_workspace_citations_fn=_normalize_workspace_citations,
    )


def run_finalize_chapter(config_path: Path, chapter: str, status: str = "polished") -> dict[str, Path]:
    return chapter_finalizer_mod.finalize_chapter(
        config_path,
        chapter,
        status=status,
        load_workspace_context=load_workspace_context,
        writing_output_paths=writing_output_paths,
        read_json=read_json,
        read_text_safe=read_text_safe,
        write_json=write_json,
        write_text=write_text,
        now_iso_fn=_now_iso,
        relative_to_workspace_fn=_relative_to_workspace,
        normalize_chapter_name_fn=_normalize_chapter_name,
        validate_transition_fn=_validate_transition,
        chapter_outline_snapshot_fn=_chapter_outline_snapshot,
        resolve_packet_outline_sync_fn=_resolve_packet_outline_sync,
        normalize_workspace_citations_fn=_normalize_workspace_citations,
        extract_citation_sequence_fn=_extract_citation_sequence,
        citation_diagnostics_fn=_citation_diagnostics,
        collect_placeholders_fn=lambda text: _collect_placeholders(text),
        style_diagnostic_summary_fn=_style_diagnostic_summary,
        markdown_bullet_lines_fn=_markdown_bullet_lines,
        outline_sync_blocking_statuses=OUTLINE_SYNC_BLOCKING_STATUSES,
    )
