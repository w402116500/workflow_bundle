from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any, Callable


def empty_review_warning_summary() -> dict[str, Any]:
    return {
        "packet_status_counter": Counter(),
        "packet_kind_counter": Counter(),
        "blocking_entries": [],
        "style_warning_entries": [],
        "placeholder_entries": [],
        "style_subject_entries": [],
        "style_source_entries": [],
        "style_repository_entries": [],
        "style_leadin_entries": [],
        "style_opening_entries": [],
        "style_summary_entries": [],
        "citation_order_entries": [],
        "citation_reuse_entries": [],
        "citation_sentence_entries": [],
    }


def load_review_warning_summary(
    *,
    chapter_queue_json: Path,
    reference_file: str,
    read_json: Callable[[Path], dict[str, Any]],
    collect_review_warning_entries: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    if not chapter_queue_json.exists():
        return empty_review_warning_summary()
    queue = read_json(chapter_queue_json)
    return collect_review_warning_entries(queue, reference_file=reference_file)
