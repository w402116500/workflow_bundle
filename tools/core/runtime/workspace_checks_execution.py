from __future__ import annotations

from pathlib import Path
from typing import Any, Callable


def collect_workspace_check_report_inputs(
    config_path: Path,
    *,
    load_workspace_context: Callable[..., dict[str, Any]],
    writing_output_paths_fn: Callable[..., dict[str, Path]],
    build_workspace_check_context_fn: Callable[..., dict[str, Any]],
    ai_override_blocking_entries_fn: Callable[..., list[dict[str, Any]]],
    required_ai_mainline_blocking_entries_fn: Callable[..., list[dict[str, Any]]],
    figure_runtime_blocking_entries_fn: Callable[..., list[dict[str, Any]]],
    figure_integration_blocking_entries_fn: Callable[..., list[dict[str, Any]]],
    chapter5_page_screenshot_blocking_entries_fn: Callable[..., list[dict[str, Any]]],
    mermaid_deprecation_warning_entries_fn: Callable[..., list[dict[str, str]]],
    semantic_compatibility_warning_entries_fn: Callable[..., list[dict[str, str]]],
    load_review_warning_summary_fn: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    ctx = load_workspace_context(config_path)
    cfg_path = ctx["config_path"]
    config = ctx["config"]
    workspace_root = ctx["workspace_root"]
    build = config.get("build", {})
    writing_paths = writing_output_paths_fn(config, workspace_root)
    runtime_context = build_workspace_check_context_fn(
        ctx=ctx,
        build=build,
        writing_paths=writing_paths,
        cfg_path=cfg_path,
    )
    checks = runtime_context["checks"]

    warning_summary = load_review_warning_summary_fn(
        chapter_queue_json=checks["chapter_queue_json"],
        reference_file=build.get("reference_file", "REFERENCES.md"),
    )

    return {
        "checks": checks,
        "signature": runtime_context["signature"],
        "mutation_safety": runtime_context["mutation_safety"],
        "lock_status": runtime_context["lock_status"],
        "packet_status_counter": warning_summary["packet_status_counter"],
        "packet_kind_counter": warning_summary["packet_kind_counter"],
        "blocking_entries": warning_summary["blocking_entries"],
        "workspace_mutation_blocking_entries": [],
        "style_warning_entries": warning_summary["style_warning_entries"],
        "placeholder_entries": warning_summary["placeholder_entries"],
        "style_subject_entries": warning_summary["style_subject_entries"],
        "style_source_entries": warning_summary["style_source_entries"],
        "style_repository_entries": warning_summary["style_repository_entries"],
        "style_leadin_entries": warning_summary["style_leadin_entries"],
        "style_opening_entries": warning_summary["style_opening_entries"],
        "style_summary_entries": warning_summary["style_summary_entries"],
        "citation_order_entries": warning_summary["citation_order_entries"],
        "citation_reuse_entries": warning_summary["citation_reuse_entries"],
        "citation_sentence_entries": warning_summary["citation_sentence_entries"],
        "ai_figure_blocking_entries": [
            *ai_override_blocking_entries_fn(cfg_path),
            *required_ai_mainline_blocking_entries_fn(config, ctx["manifest"], workspace_root),
        ],
        "figure_runtime_entries": figure_runtime_blocking_entries_fn(config, ctx["manifest"], workspace_root),
        "figure_integration_blocking_entries": figure_integration_blocking_entries_fn(
            config,
            ctx["manifest"],
            workspace_root,
            writing_paths,
        ),
        "chapter5_page_screenshot_blocking_entries": chapter5_page_screenshot_blocking_entries_fn(
            config,
            workspace_root,
            writing_paths,
        ),
        "mermaid_deprecation_entries": mermaid_deprecation_warning_entries_fn(ctx["manifest"]),
        "semantic_compatibility_entries": semantic_compatibility_warning_entries_fn(config, workspace_root),
    }


def run_workspace_check(
    config_path: Path,
    *,
    collect_workspace_check_report_inputs_fn: Callable[..., dict[str, Any]],
    build_workspace_check_result_fn: Callable[..., dict[str, Any]],
    summarize_counter_fn: Callable[..., str],
    status_line_fn: Callable[..., str],
) -> dict[str, Any]:
    report_inputs = collect_workspace_check_report_inputs_fn(config_path)
    return build_workspace_check_result_fn(
        **report_inputs,
        summarize_counter_fn=summarize_counter_fn,
        status_line_fn=status_line_fn,
    )
