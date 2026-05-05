from __future__ import annotations

from pathlib import Path
from typing import Any


def finalize_chapter(
    config_path: Path,
    chapter: str,
    *,
    status: str = "polished",
    load_workspace_context,
    writing_output_paths,
    read_json,
    read_text_safe,
    write_json,
    write_text,
    now_iso_fn,
    relative_to_workspace_fn,
    normalize_chapter_name_fn,
    validate_transition_fn,
    chapter_outline_snapshot_fn,
    resolve_packet_outline_sync_fn,
    normalize_workspace_citations_fn,
    extract_citation_sequence_fn,
    citation_diagnostics_fn,
    collect_placeholders_fn,
    style_diagnostic_summary_fn,
    markdown_bullet_lines_fn,
    outline_sync_blocking_statuses: set[str],
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    config = ctx["config"]
    build = config.get("build", {})
    writing_paths = writing_output_paths(config, workspace_root)
    queue = read_json(writing_paths["chapter_queue_json"])
    registry = read_json(writing_paths["reference_registry_json"])
    chapter_name = normalize_chapter_name_fn(chapter)

    queue_entry = next((entry for entry in queue["chapters"] if entry["chapter"] == chapter_name), None)
    if queue_entry is None:
        raise FileNotFoundError(f"chapter not found in queue: {chapter_name}")
    validate_transition_fn(queue_entry, status, chapter_name)

    chapter_path = workspace_root / build.get("input_dir", "polished_v3") / chapter_name
    thesis_outline = read_json(writing_paths["thesis_outline_json"]) if writing_paths["thesis_outline_json"].exists() else {"chapters": []}
    current_outline_snapshot = chapter_outline_snapshot_fn(thesis_outline, chapter_name, queue_entry.get("title", ""))
    packet_sync = resolve_packet_outline_sync_fn(
        workspace_root / queue_entry["packet_json"],
        current_outline_snapshot,
        thesis_outline.get("generated_at", ""),
    )
    if packet_sync["status"] in outline_sync_blocking_statuses:
        raise RuntimeError(
            f"{chapter_name} packet outline sync is {packet_sync['status']}; "
            "rerun prepare-outline, prepare-writing, and prepare-chapter before finalize-chapter"
        )
    normalize_result = normalize_workspace_citations_fn(workspace_root, config, writing_paths, registry)
    text = read_text_safe(chapter_path) if chapter_path.exists() else ""
    diagnostics = citation_diagnostics_fn(extract_citation_sequence_fn(text), text)
    citation_ids = sorted(set(diagnostics["sequence"]))
    placeholders = collect_placeholders_fn(text)
    style_summary = style_diagnostic_summary_fn(chapter_name, text)
    style_warnings = style_summary["warnings"]

    review_path = workspace_root / queue_entry["review_md"]
    write_text(
        review_path,
        "\n".join(
            [
                f"# Review: {chapter_name}",
                "",
                f"- status: {status}",
                f"- citations_used: {', '.join(f'[{num}]' for num in citation_ids) if citation_ids else 'none'}",
                f"- citation_sequence: {', '.join(f'[{num}]' for num in diagnostics['sequence']) if diagnostics['sequence'] else 'none'}",
                f"- citation_order_ok: {'yes' if diagnostics['order_ok'] else 'no'}",
                f"- placeholder_count: {len(placeholders)}",
                f"- citation_audit_md: {relative_to_workspace_fn(writing_paths['citation_audit_md'], workspace_root)}",
                "",
                "## Citation Order Warnings",
                "",
                *markdown_bullet_lines_fn(diagnostics["order_warnings"]),
                "",
                "## Citation Reuse Warnings",
                "",
                *markdown_bullet_lines_fn(diagnostics["reuse_warnings"]),
                "",
                "## Citation Sentence Warnings",
                "",
                *markdown_bullet_lines_fn(diagnostics["sentence_warnings"]),
                "",
                "## Outline Sync",
                "",
                f"- packet_kind: {packet_sync['packet_kind']}",
                f"- packet_outline_status: {packet_sync['status']}",
                f"- packet_generated_at: {packet_sync['packet_generated_at'] or 'none'}",
                f"- packet_outline_generated_at: {packet_sync['packet_outline_generated_at'] or 'none'}",
                f"- current_outline_generated_at: {packet_sync['current_outline_generated_at'] or 'none'}",
                f"- warning: {packet_sync['warning'] or 'none'}",
                "",
                "## Style Warnings",
                "",
                *markdown_bullet_lines_fn(style_warnings),
                "",
                "## Style Summary",
                "",
                f"- preferred_subject_warning_count: {style_summary['preferred_subject_warning_count']}",
                f"- source_narration_warning_count: {style_summary['source_narration_warning_count']}",
                f"- repository_voice_warning_count: {style_summary['repository_voice_warning_count']}",
                f"- weak_leadin_warning_count: {style_summary['weak_leadin_warning_count']}",
                f"- opening_rhythm_warning_count: {style_summary['opening_rhythm_warning_count']}",
                f"- summary_recap_warning_count: {style_summary['summary_recap_warning_count']}",
                "",
                "## Opening Rhythm Warnings",
                "",
                *markdown_bullet_lines_fn(style_summary["opening_rhythm_warnings"]),
                "",
                "## Summary Recap Warnings",
                "",
                *markdown_bullet_lines_fn(style_summary["summary_recap_warnings"]),
                "",
                "## Placeholders",
                "",
                *markdown_bullet_lines_fn(placeholders),
                "",
            ]
        )
        + "\n",
    )

    queue_entry["status"] = status
    queue_entry["finalized_at"] = now_iso_fn()
    queue_entry["citation_count"] = len(citation_ids)
    queue_entry["citation_order_ok"] = diagnostics["order_ok"]
    queue_entry["citation_order_warning_count"] = len(diagnostics["order_warnings"])
    queue_entry["citation_reuse_warning_count"] = len(diagnostics["reuse_warnings"])
    queue_entry["citation_sentence_warning_count"] = len(diagnostics["sentence_warnings"])
    queue_entry["placeholder_count"] = len(placeholders)
    queue_entry["style_issue_count"] = len(style_warnings)
    queue_entry["style_preferred_subject_warning_count"] = style_summary["preferred_subject_warning_count"]
    queue_entry["style_source_narration_warning_count"] = style_summary["source_narration_warning_count"]
    queue_entry["style_repository_voice_warning_count"] = style_summary["repository_voice_warning_count"]
    queue_entry["style_weak_leadin_warning_count"] = style_summary["weak_leadin_warning_count"]
    queue_entry["style_opening_rhythm_warning_count"] = style_summary["opening_rhythm_warning_count"]
    queue_entry["style_summary_recap_warning_count"] = style_summary["summary_recap_warning_count"]
    queue_entry["packet_generated_at"] = packet_sync["packet_generated_at"]
    queue_entry["packet_kind"] = packet_sync["packet_kind"]
    queue_entry["packet_outline_generated_at"] = packet_sync["packet_outline_generated_at"]
    queue_entry["packet_outline_signature"] = packet_sync["packet_outline_signature"]
    queue_entry["packet_outline_status"] = packet_sync["status"]
    write_json(writing_paths["chapter_queue_json"], queue)
    return {
        "review_md": review_path,
        "references_md": normalize_result["references_md"],
        "citation_audit_md": writing_paths["citation_audit_md"],
        "chapter_queue_json": writing_paths["chapter_queue_json"],
    }
