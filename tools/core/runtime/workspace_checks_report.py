from __future__ import annotations

from collections import Counter
from typing import Any, Callable


REQUIRED_CHECK_NAMES = {"config", "workspace_root", "input_dir", "chapter_queue_json"}


def _append_simple_block(lines: list[str], header: str, entries: list[str]) -> None:
    lines.extend(["", header + ":"])
    if entries:
        lines.extend(f"  - {entry}" for entry in entries)
    else:
        lines.append("  - none")


def _append_count_block(lines: list[str], label: str, entries: list[dict[str, Any]], key: str) -> None:
    if entries:
        lines.append(f"  {label}:")
        for entry in entries:
            lines.append(f"    - {entry['chapter']}: {entry[key]}")
    else:
        lines.append(f"  {label}: none")


def build_workspace_check_result(
    *,
    checks: dict[str, Any],
    signature: dict[str, Any],
    mutation_safety: dict[str, Any],
    lock_status: dict[str, Any],
    packet_status_counter: Counter[str],
    packet_kind_counter: Counter[str],
    blocking_entries: list[dict[str, str]],
    workspace_mutation_blocking_entries: list[dict[str, str]],
    style_warning_entries: list[dict[str, Any]],
    placeholder_entries: list[dict[str, Any]],
    style_subject_entries: list[dict[str, Any]],
    style_source_entries: list[dict[str, Any]],
    style_repository_entries: list[dict[str, Any]],
    style_leadin_entries: list[dict[str, Any]],
    style_opening_entries: list[dict[str, Any]],
    style_summary_entries: list[dict[str, Any]],
    citation_order_entries: list[dict[str, Any]],
    citation_reuse_entries: list[dict[str, Any]],
    citation_sentence_entries: list[dict[str, Any]],
    ai_figure_blocking_entries: list[dict[str, Any]],
    figure_runtime_entries: list[dict[str, Any]],
    figure_integration_blocking_entries: list[dict[str, Any]],
    chapter5_page_screenshot_blocking_entries: list[dict[str, Any]],
    mermaid_deprecation_entries: list[dict[str, str]],
    semantic_compatibility_entries: list[dict[str, str]],
    summarize_counter_fn: Callable[[Counter[str]], str],
    status_line_fn: Callable[[bool, str, str], str],
) -> dict[str, Any]:
    lines: list[str] = []
    status = 0

    for label, path in checks.items():
        exists = path.exists()
        lines.append(status_line_fn(exists, label, str(path)))
        if label in REQUIRED_CHECK_NAMES and not exists:
            status = 1

    lines.extend(
        [
            "",
            "Source of truth:",
            f"  thesis: {checks['input_dir']}",
            f"  generated: {checks['output_dir']}",
            "",
            "Workflow runtime:",
            f"  workflow_signature_status: {signature['status']}",
            f"  workspace_mutation_safety: {mutation_safety['status']}",
            f"  workspace_mutation_reason_codes: {', '.join(mutation_safety['reason_codes']) or 'none'}",
            f"  current_bundle_signature: {signature['current_signature']}",
            f"  recorded_bundle_signature: {signature['recorded_signature'] or 'none'}",
            f"  workflow_assets_state: {signature['assets_state_path']}",
            f"  workflow_assets_synced_at: {signature['synced_at'] or 'unknown'}",
            f"  lock_status: {lock_status['state']}",
            f"  lock_holder: {lock_status['holder'] or 'none'}",
            f"  orchestrator_skill: {checks['orchestrator_skill']}",
            f"  resume_skill: {checks['resume_skill']}",
            "",
            "Packet sync summary:",
            f"  packet_outline_status: {summarize_counter_fn(packet_status_counter)}",
            f"  packet_kind: {summarize_counter_fn(packet_kind_counter)}",
        ]
    )

    mutation_entries = list(workspace_mutation_blocking_entries)
    if mutation_safety["status"] != "safe":
        status = 1
        mutation_entries.append(
            {
                "config_path": mutation_safety["config_path"],
                "workspace_root": mutation_safety["workspace_root"],
                "message": mutation_safety["message"],
            }
        )

    _append_simple_block(lines, "Blocking workspace mutation issues", [entry["message"] for entry in mutation_entries])

    if blocking_entries:
        status = 1
        _append_simple_block(
            lines,
            "Blocking packet sync issues",
            [
                f"{entry['chapter']}: packet_outline_status={entry['packet_outline_status']}, packet_kind={entry['packet_kind']}"
                for entry in blocking_entries
            ],
        )
    else:
        _append_simple_block(lines, "Blocking packet sync issues", [])

    if ai_figure_blocking_entries:
        status = 1
        rendered_ai_entries: list[str] = []
        for entry in ai_figure_blocking_entries:
            reason = str(entry.get("reason") or "").strip()
            guide_name = str(entry.get("guide_name") or "").strip()
            if reason == "missing-ai-image":
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: missing prepared AI asset at {entry['expected_path']}"
                )
            elif reason == "stale-ai-image":
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: prepared AI asset is stale for the current prompt/spec; "
                    f"rerun prepare-ai-figures to refresh {entry['expected_path']}"
                )
            elif reason == "missing-reference-guide":
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: reference guide {guide_name or '<unknown>'} is missing; "
                    f"run prepare-reference-guides to create {entry['expected_path']}"
                )
            elif reason == "stale-reference-guide":
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: reference guide {guide_name or '<unknown>'} is stale; "
                    f"rerun prepare-reference-guides to refresh {entry['expected_path']}"
                )
            elif reason == "invalid-reference-guide":
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: reference guide {guide_name or '<unknown>'} is invalid; "
                    f"rerun prepare-reference-guides to rebuild {entry['expected_path']}"
                )
            else:
                detail = str(entry.get("detail") or "").strip()
                expected_path = str(entry.get("expected_path") or entry.get("path") or "").strip()
                suffix = f"; {detail}" if detail else ""
                rendered_ai_entries.append(
                    f"图{entry['figure_no']}: AI mainline asset is blocked ({reason or 'unknown'}) at {expected_path or '<unknown>'}{suffix}"
                )
        _append_simple_block(lines, "Blocking AI mainline figure issues", rendered_ai_entries)
    else:
        _append_simple_block(lines, "Blocking AI mainline figure issues", [])

    if figure_runtime_entries:
        status = 1
        _append_simple_block(
            lines,
            "Blocking figure runtime issues",
            [f"图{entry['figure_no']} [{entry['renderer']}]: {entry['message']}" for entry in figure_runtime_entries],
        )
    else:
        _append_simple_block(lines, "Blocking figure runtime issues", [])

    if figure_integration_blocking_entries:
        status = 1
        rendered_figure_integration_entries: list[str] = []
        for entry in figure_integration_blocking_entries:
            section = f", section={entry['section']}" if entry.get("section") else ""
            mismatch_path = str(entry.get("mismatched_reference_path") or "").strip()
            mismatch_kind = str(entry.get("mismatched_reference_kind") or "").strip()
            issue_type = str(entry.get("issue_type") or "").strip()
            if issue_type == "missing-mapped-figure-asset":
                rendered_figure_integration_entries.append(
                    f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) is required but no mapped figure asset is present{section}"
                )
            elif issue_type == "mapped-figure-asset-missing-on-disk":
                rendered_figure_integration_entries.append(
                    f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) maps to a missing file{section}; figure_path={entry['figure_path']}"
                )
            elif issue_type == "blocked-ai-figure-asset":
                rendered_figure_integration_entries.append(
                    f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) requires a prepared AI asset before release{section}; figure_path={entry['figure_path']}"
                )
            elif mismatch_path:
                if mismatch_kind.endswith("-unresolved"):
                    rendered_figure_integration_entries.append(
                        f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) has markdown image reference {mismatch_path} but it does not resolve to the mapped asset{section}; figure_path={entry['figure_path']}"
                    )
                else:
                    rendered_figure_integration_entries.append(
                        f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) uses markdown image {mismatch_path} instead of the mapped asset{section}; figure_path={entry['figure_path']}"
                    )
            else:
                rendered_figure_integration_entries.append(
                    f"{entry['chapter']}: 图{entry['figure_no']} ({entry['title']}) has mapped asset but no figure marker or markdown image reference{section}; figure_path={entry['figure_path']}"
                )
        _append_simple_block(lines, "Blocking figure integration issues", rendered_figure_integration_entries)
    else:
        _append_simple_block(lines, "Blocking figure integration issues", [])

    if chapter5_page_screenshot_blocking_entries:
        status = 1
        rendered_chapter5_entries: list[str] = []
        for entry in chapter5_page_screenshot_blocking_entries:
            issue_type = str(entry.get("issue_type") or "").strip()
            if issue_type == "missing-required-page-screenshot":
                rendered_chapter5_entries.append(
                    f"{entry['chapter']}: section={entry['section']} missing required page screenshot {entry['expected_path']}"
                )
            elif issue_type == "cross-section-page-screenshot":
                rendered_chapter5_entries.append(
                    f"{entry['chapter']}: section={entry['section']} uses page screenshot {entry['actual_path']} assigned to another section (expected asset: {entry['expected_path']})"
                )
            elif issue_type == "stale-representative-page-screenshot":
                rendered_chapter5_entries.append(
                    f"{entry['chapter']}: section={entry['section']} still contains stale representative screenshot {entry['actual_path']}"
                )
            else:
                rendered_chapter5_entries.append(
                    f"{entry['chapter']}: {entry.get('message', 'chapter 5 page screenshot mismatch')}"
                )
        _append_simple_block(lines, "Blocking chapter 5 page screenshot issues", rendered_chapter5_entries)
    else:
        _append_simple_block(lines, "Blocking chapter 5 page screenshot issues", [])

    lines.extend(["", "Figure input warnings:"])
    if mermaid_deprecation_entries:
        lines.append("  mermaid_deprecated_input:")
        for entry in mermaid_deprecation_entries:
            lines.append(f"    - {entry['message']}")
    else:
        lines.append("  mermaid_deprecated_input: none")
    if semantic_compatibility_entries:
        lines.append("  semantic_compatibility:")
        for entry in semantic_compatibility_entries:
            lines.append(f"    - {entry['message']}")
    else:
        lines.append("  semantic_compatibility: none")

    lines.extend(["", "Review warning summary:"])
    _append_count_block(lines, "style_issue_count", style_warning_entries, "style_issue_count")
    _append_count_block(lines, "placeholder_count", placeholder_entries, "placeholder_count")
    _append_count_block(
        lines,
        "style_preferred_subject_warning_count",
        style_subject_entries,
        "style_preferred_subject_warning_count",
    )
    _append_count_block(
        lines,
        "style_source_narration_warning_count",
        style_source_entries,
        "style_source_narration_warning_count",
    )
    _append_count_block(
        lines,
        "style_repository_voice_warning_count",
        style_repository_entries,
        "style_repository_voice_warning_count",
    )
    _append_count_block(lines, "style_weak_leadin_warning_count", style_leadin_entries, "style_weak_leadin_warning_count")
    _append_count_block(
        lines,
        "style_opening_rhythm_warning_count",
        style_opening_entries,
        "style_opening_rhythm_warning_count",
    )
    _append_count_block(
        lines,
        "style_summary_recap_warning_count",
        style_summary_entries,
        "style_summary_recap_warning_count",
    )
    _append_count_block(lines, "citation_order_warning_count", citation_order_entries, "citation_order_warning_count")
    _append_count_block(lines, "citation_reuse_warning_count", citation_reuse_entries, "citation_reuse_warning_count")
    _append_count_block(
        lines,
        "citation_sentence_warning_count",
        citation_sentence_entries,
        "citation_sentence_warning_count",
    )

    return {
        "status": status,
        "lines": lines,
        "blocking_entries": blocking_entries,
        "workspace_mutation_safety": mutation_safety["status"],
        "workspace_mutation_reason_codes": mutation_safety["reason_codes"],
        "workspace_mutation_blocking_entries": mutation_entries,
        "workflow_signature_status": signature["status"],
        "workflow_assets_state_path": signature["assets_state_path"],
        "workflow_assets_synced_at": signature["synced_at"],
        "lock_status": lock_status["state"],
        "packet_status_counter": dict(packet_status_counter),
        "packet_kind_counter": dict(packet_kind_counter),
        "style_warning_entries": style_warning_entries,
        "placeholder_entries": placeholder_entries,
        "style_subject_entries": style_subject_entries,
        "style_source_entries": style_source_entries,
        "style_repository_entries": style_repository_entries,
        "style_leadin_entries": style_leadin_entries,
        "style_opening_entries": style_opening_entries,
        "style_summary_entries": style_summary_entries,
        "citation_order_entries": citation_order_entries,
        "citation_reuse_entries": citation_reuse_entries,
        "citation_sentence_entries": citation_sentence_entries,
        "ai_figure_blocking_entries": ai_figure_blocking_entries,
        "figure_runtime_entries": figure_runtime_entries,
        "figure_integration_blocking_entries": figure_integration_blocking_entries,
        "chapter5_page_screenshot_blocking_entries": chapter5_page_screenshot_blocking_entries,
        "mermaid_deprecation_entries": mermaid_deprecation_entries,
        "semantic_compatibility_entries": semantic_compatibility_entries,
    }
