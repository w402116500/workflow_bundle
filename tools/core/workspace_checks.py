from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from core.figures.ai_image_generation import ai_override_blocking_entries
from core.figures.orchestrator import figure_runtime_blocking_entries, resolved_figure_map
from core.runtime.workspace_checks_markdown import (
    FIGURE_MARKER_RE,
    FIGURE_PLACEHOLDER_RE,
    extract_figure_no as _extract_figure_no_impl,
    is_chapter5_page_screenshot_ref as _is_chapter5_page_screenshot_ref_impl,
    chapter_markdown_image_entries as _chapter_markdown_image_entries_impl,
    collect_markdown_reference_definitions as _collect_markdown_reference_definitions_impl,
    extract_markdown_target as _extract_markdown_target_impl,
    markdown_section_ranges as _markdown_section_ranges_impl,
    normalize_markdown_ref_label as _normalize_markdown_ref_label_impl,
    parse_figure_nos as _parse_figure_nos_impl,
    resolve_markdown_image_source as _resolve_markdown_image_source_impl,
    resolve_workspace_member as _resolve_workspace_member_impl,
    same_file as _same_file_impl,
    same_file_or_bytes as _same_file_or_bytes_impl,
)
from core.runtime.workspace_checks_figures import (
    chapter_has_required_figure_reference as _chapter_has_required_figure_reference_impl,
    figure_integration_blocking_entries as _figure_integration_blocking_entries_impl,
)
from core.runtime.workspace_checks_ch5 import (
    chapter5_page_screenshot_blocking_entries as _chapter5_page_screenshot_blocking_entries_impl,
)
from core.runtime.workspace_checks_warnings import (
    collect_review_warning_entries as _collect_review_warning_entries_impl,
    status_line as _status_line_impl,
    summarize_counter as _summarize_counter_impl,
)
from core.runtime.workspace_checks_orchestrator import (
    build_workspace_check_context as _build_workspace_check_context_impl,
    mermaid_deprecation_warning_entries as _mermaid_deprecation_warning_entries_impl,
)
from core.runtime.workspace_checks_queue import load_review_warning_summary as _load_review_warning_summary_impl
from core.runtime.workspace_checks_report import build_workspace_check_result as _build_workspace_check_result_impl
from core.shared.project_common import load_workspace_context, read_json, read_text_safe, writing_output_paths
from core.runtime_state import get_workspace_lock_status, workflow_signature_status, workspace_mutation_safety


def _extract_figure_no(text: str) -> str:
    return _extract_figure_no_impl(text)


def _parse_figure_nos(raw: str) -> list[str]:
    return _parse_figure_nos_impl(raw)


def _resolve_workspace_member(workspace_root: Path, raw_path: str | None, fallback_name: str) -> Path:
    return _resolve_workspace_member_impl(workspace_root, raw_path, fallback_name)


def _extract_markdown_target(raw: str) -> str:
    return _extract_markdown_target_impl(raw)


def _normalize_markdown_ref_label(raw: str) -> str:
    return _normalize_markdown_ref_label_impl(raw)


def _collect_markdown_reference_definitions(chapter_text: str) -> dict[str, str]:
    return _collect_markdown_reference_definitions_impl(chapter_text)


def _resolve_markdown_image_source(
    md_path: Path,
    rel_path: str,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
) -> Path | None:
    return _resolve_markdown_image_source_impl(
        md_path,
        rel_path,
        workspace_root,
        diagram_dir,
        output_dir,
        processed_image_dir,
    )


def _same_file(path_a: Path, path_b: Path) -> bool:
    return _same_file_impl(path_a, path_b)


def _same_file_or_bytes(path_a: Path, path_b: Path) -> bool:
    return _same_file_or_bytes_impl(path_a, path_b)


def _mermaid_deprecation_warning_entries(manifest: dict[str, Any]) -> list[dict[str, str]]:
    return _mermaid_deprecation_warning_entries_impl(manifest, read_text_safe=read_text_safe)


def _markdown_section_ranges(chapter_text: str) -> dict[str, tuple[int, int]]:
    return _markdown_section_ranges_impl(chapter_text)


def _chapter_markdown_image_entries(
    chapter_path: Path,
    chapter_text: str,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
) -> list[dict[str, Any]]:
    return _chapter_markdown_image_entries_impl(
        chapter_path,
        chapter_text,
        workspace_root,
        diagram_dir,
        output_dir,
        processed_image_dir,
    )


def _is_chapter5_page_screenshot_ref(rel_path: str) -> bool:
    return _is_chapter5_page_screenshot_ref_impl(rel_path)


def _chapter_has_required_figure_reference(
    chapter_path: Path,
    chapter_text: str,
    figure_no: str,
    expected_source_path: Path,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
) -> tuple[bool, str, str, str]:
    return _chapter_has_required_figure_reference_impl(
        chapter_path,
        chapter_text,
        figure_no,
        expected_source_path,
        workspace_root,
        diagram_dir,
        output_dir,
        processed_image_dir,
        chapter_markdown_image_entries_fn=_chapter_markdown_image_entries,
        extract_figure_no_fn=_extract_figure_no,
        figure_marker_re=FIGURE_MARKER_RE,
        figure_placeholder_re=FIGURE_PLACEHOLDER_RE,
        parse_figure_nos_fn=_parse_figure_nos,
        same_file_fn=_same_file,
    )


def _figure_integration_blocking_entries(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    writing_paths: dict[str, Path],
) -> list[dict[str, str]]:
    return _figure_integration_blocking_entries_impl(
        config,
        manifest,
        workspace_root,
        writing_paths,
        read_json=read_json,
        resolve_workspace_member_fn=_resolve_workspace_member,
        resolved_figure_map_fn=resolved_figure_map,
        chapter_has_required_figure_reference_fn=_chapter_has_required_figure_reference,
    )


def _chapter5_page_screenshot_blocking_entries(
    config: dict[str, Any],
    workspace_root: Path,
    writing_paths: dict[str, Path],
) -> list[dict[str, str]]:
    return _chapter5_page_screenshot_blocking_entries_impl(
        config,
        workspace_root,
        writing_paths,
        read_json=read_json,
        read_text_safe=read_text_safe,
        resolve_workspace_member_fn=_resolve_workspace_member,
        markdown_section_ranges_fn=_markdown_section_ranges,
        chapter_markdown_image_entries_fn=_chapter_markdown_image_entries,
        is_chapter5_page_screenshot_ref_fn=_is_chapter5_page_screenshot_ref,
        same_file_or_bytes_fn=_same_file_or_bytes,
    )


def _status_line(ok: bool, label: str, value: str) -> str:
    return _status_line_impl(ok, label, value)


def _summarize_counter(counter: Counter[str]) -> str:
    return _summarize_counter_impl(counter)


def _build_workspace_check_result(**kwargs: Any) -> dict[str, Any]:
    return _build_workspace_check_result_impl(**kwargs)


def _load_review_warning_summary(*, chapter_queue_json: Path, reference_file: str) -> dict[str, Any]:
    return _load_review_warning_summary_impl(
        chapter_queue_json=chapter_queue_json,
        reference_file=reference_file,
        read_json=read_json,
        collect_review_warning_entries=_collect_review_warning_entries_impl,
    )


def _build_workspace_check_context(
    *,
    ctx: dict[str, Any],
    build: dict[str, Any],
    writing_paths: dict[str, Path],
    cfg_path: Path,
) -> dict[str, Any]:
    return _build_workspace_check_context_impl(
        ctx=ctx,
        build=build,
        writing_paths=writing_paths,
        cfg_path=cfg_path,
        workflow_signature_status_fn=workflow_signature_status,
        workspace_mutation_safety_fn=workspace_mutation_safety,
        get_workspace_lock_status_fn=get_workspace_lock_status,
    )


def run_workspace_check(config_path: Path) -> dict[str, Any]:
    ctx = load_workspace_context(config_path)
    cfg_path = ctx["config_path"]
    config = ctx["config"]
    workspace_root = ctx["workspace_root"]
    build = config.get("build", {})
    writing_paths = writing_output_paths(config, workspace_root)
    runtime_context = _build_workspace_check_context(
        ctx=ctx,
        build=build,
        writing_paths=writing_paths,
        cfg_path=cfg_path,
    )
    checks = runtime_context["checks"]
    signature = runtime_context["signature"]
    mutation_safety = runtime_context["mutation_safety"]
    lock_status = runtime_context["lock_status"]

    packet_status_counter: Counter[str] = Counter()
    packet_kind_counter: Counter[str] = Counter()
    blocking_entries: list[dict[str, str]] = []
    style_warning_entries: list[dict[str, Any]] = []
    placeholder_entries: list[dict[str, Any]] = []
    style_subject_entries: list[dict[str, Any]] = []
    style_source_entries: list[dict[str, Any]] = []
    style_repository_entries: list[dict[str, Any]] = []
    style_leadin_entries: list[dict[str, Any]] = []
    style_opening_entries: list[dict[str, Any]] = []
    style_summary_entries: list[dict[str, Any]] = []
    citation_order_entries: list[dict[str, Any]] = []
    citation_reuse_entries: list[dict[str, Any]] = []
    citation_sentence_entries: list[dict[str, Any]] = []
    workspace_mutation_blocking_entries: list[dict[str, str]] = []
    ai_figure_blocking_entries = ai_override_blocking_entries(cfg_path)
    figure_runtime_entries = figure_runtime_blocking_entries(config, ctx["manifest"], workspace_root)
    figure_integration_blocking_entries = _figure_integration_blocking_entries(config, ctx["manifest"], workspace_root, writing_paths)
    chapter5_page_screenshot_blocking_entries = _chapter5_page_screenshot_blocking_entries(config, workspace_root, writing_paths)
    mermaid_deprecation_entries = _mermaid_deprecation_warning_entries(ctx["manifest"])

    warning_summary = _load_review_warning_summary(
        chapter_queue_json=checks["chapter_queue_json"],
        reference_file=build.get("reference_file", "REFERENCES.md"),
    )
    packet_status_counter = warning_summary["packet_status_counter"]
    packet_kind_counter = warning_summary["packet_kind_counter"]
    blocking_entries = warning_summary["blocking_entries"]
    style_warning_entries = warning_summary["style_warning_entries"]
    placeholder_entries = warning_summary["placeholder_entries"]
    style_subject_entries = warning_summary["style_subject_entries"]
    style_source_entries = warning_summary["style_source_entries"]
    style_repository_entries = warning_summary["style_repository_entries"]
    style_leadin_entries = warning_summary["style_leadin_entries"]
    style_opening_entries = warning_summary["style_opening_entries"]
    style_summary_entries = warning_summary["style_summary_entries"]
    citation_order_entries = warning_summary["citation_order_entries"]
    citation_reuse_entries = warning_summary["citation_reuse_entries"]
    citation_sentence_entries = warning_summary["citation_sentence_entries"]
    return _build_workspace_check_result(
        checks=checks,
        signature=signature,
        mutation_safety=mutation_safety,
        lock_status=lock_status,
        packet_status_counter=packet_status_counter,
        packet_kind_counter=packet_kind_counter,
        blocking_entries=blocking_entries,
        workspace_mutation_blocking_entries=workspace_mutation_blocking_entries,
        style_warning_entries=style_warning_entries,
        placeholder_entries=placeholder_entries,
        style_subject_entries=style_subject_entries,
        style_source_entries=style_source_entries,
        style_repository_entries=style_repository_entries,
        style_leadin_entries=style_leadin_entries,
        style_opening_entries=style_opening_entries,
        style_summary_entries=style_summary_entries,
        citation_order_entries=citation_order_entries,
        citation_reuse_entries=citation_reuse_entries,
        citation_sentence_entries=citation_sentence_entries,
        ai_figure_blocking_entries=ai_figure_blocking_entries,
        figure_runtime_entries=figure_runtime_entries,
        figure_integration_blocking_entries=figure_integration_blocking_entries,
        chapter5_page_screenshot_blocking_entries=chapter5_page_screenshot_blocking_entries,
        mermaid_deprecation_entries=mermaid_deprecation_entries,
        summarize_counter_fn=_summarize_counter,
        status_line_fn=_status_line,
    )
