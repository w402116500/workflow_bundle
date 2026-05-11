from __future__ import annotations

from collections import Counter
from typing import Any


def status_line(ok: bool, label: str, value: str) -> str:
    return f"[{'PASS' if ok else 'WARN'}] {label}: {value}"


def summarize_counter(counter: Counter[str]) -> str:
    if not counter:
        return "none"
    return ", ".join(f"{key}={counter[key]}" for key in sorted(counter))


def collect_review_warning_entries(queue: dict[str, Any], *, reference_file: str) -> dict[str, Any]:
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

    for entry in queue.get("chapters", []):
        chapter = str(entry.get("chapter", ""))
        if chapter == reference_file:
            continue
        packet_status = str(entry.get("packet_outline_status") or "missing")
        packet_kind = str(entry.get("packet_kind") or "missing")
        packet_status_counter[packet_status] += 1
        packet_kind_counter[packet_kind] += 1
        if packet_status in {"stale", "legacy", "missing"}:
            blocking_entries.append(
                {
                    "chapter": chapter,
                    "packet_outline_status": packet_status,
                    "packet_kind": packet_kind,
                }
            )
        style_issue_count = int(entry.get("style_issue_count", 0) or 0)
        placeholder_count = int(entry.get("placeholder_count", 0) or 0)
        style_preferred_subject_warning_count = int(entry.get("style_preferred_subject_warning_count", 0) or 0)
        style_source_narration_warning_count = int(entry.get("style_source_narration_warning_count", 0) or 0)
        style_repository_voice_warning_count = int(entry.get("style_repository_voice_warning_count", 0) or 0)
        style_weak_leadin_warning_count = int(entry.get("style_weak_leadin_warning_count", 0) or 0)
        style_opening_rhythm_warning_count = int(entry.get("style_opening_rhythm_warning_count", 0) or 0)
        style_summary_recap_warning_count = int(entry.get("style_summary_recap_warning_count", 0) or 0)
        citation_order_ok = entry.get("citation_order_ok")
        citation_order_warning_count = int(entry.get("citation_order_warning_count", 0) or 0)
        citation_reuse_warning_count = int(entry.get("citation_reuse_warning_count", 0) or 0)
        citation_sentence_warning_count = int(entry.get("citation_sentence_warning_count", 0) or 0)
        if style_issue_count > 0:
            style_warning_entries.append({"chapter": chapter, "style_issue_count": style_issue_count})
        if placeholder_count > 0:
            placeholder_entries.append({"chapter": chapter, "placeholder_count": placeholder_count})
        if style_preferred_subject_warning_count > 0:
            style_subject_entries.append(
                {"chapter": chapter, "style_preferred_subject_warning_count": style_preferred_subject_warning_count}
            )
        if style_source_narration_warning_count > 0:
            style_source_entries.append(
                {"chapter": chapter, "style_source_narration_warning_count": style_source_narration_warning_count}
            )
        if style_repository_voice_warning_count > 0:
            style_repository_entries.append(
                {"chapter": chapter, "style_repository_voice_warning_count": style_repository_voice_warning_count}
            )
        if style_weak_leadin_warning_count > 0:
            style_leadin_entries.append(
                {"chapter": chapter, "style_weak_leadin_warning_count": style_weak_leadin_warning_count}
            )
        if style_opening_rhythm_warning_count > 0:
            style_opening_entries.append(
                {"chapter": chapter, "style_opening_rhythm_warning_count": style_opening_rhythm_warning_count}
            )
        if style_summary_recap_warning_count > 0:
            style_summary_entries.append(
                {"chapter": chapter, "style_summary_recap_warning_count": style_summary_recap_warning_count}
            )
        if citation_order_ok is False or citation_order_warning_count > 0:
            citation_order_entries.append(
                {"chapter": chapter, "citation_order_warning_count": citation_order_warning_count}
            )
        if citation_reuse_warning_count > 0:
            citation_reuse_entries.append(
                {"chapter": chapter, "citation_reuse_warning_count": citation_reuse_warning_count}
            )
        if citation_sentence_warning_count > 0:
            citation_sentence_entries.append(
                {"chapter": chapter, "citation_sentence_warning_count": citation_sentence_warning_count}
            )

    return {
        "packet_status_counter": packet_status_counter,
        "packet_kind_counter": packet_kind_counter,
        "blocking_entries": blocking_entries,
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
    }
