from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any


def chapter_status_summary(queue: dict[str, Any]) -> dict[str, Any]:
    chapters = queue.get("chapters", [])
    status_counter: Counter[str] = Counter()
    for entry in chapters:
        status_counter[str(entry.get("status") or "unknown")] += 1
    return {
        "total": len(chapters),
        "status_counter": dict(status_counter),
        "chapters": [
            {
                "chapter": entry.get("chapter", ""),
                "title": entry.get("title", ""),
                "status": entry.get("status", ""),
                "mode": entry.get("mode", ""),
                "packet_outline_status": entry.get("packet_outline_status", ""),
                "brief_md": entry.get("brief_md", ""),
                "target_path": entry.get("target_path", ""),
            }
            for entry in chapters
        ],
    }


def next_chapter_action(queue: dict[str, Any], preflight: dict[str, Any], *, writing_order: list[str]) -> dict[str, Any]:
    chapters_by_name = {str(entry.get("chapter")): entry for entry in queue.get("chapters", [])}

    if preflight.get("blocking_entries"):
        blocking = preflight["blocking_entries"][0]
        chapter = str(blocking.get("chapter", ""))
        return {
            "stage": "packet-sync-blocked",
            "reason": f"{chapter} packet_outline_status={blocking.get('packet_outline_status', 'unknown')}",
            "commands": [
                f"python3 workflow_bundle/tools/cli.py prepare-chapter --config {queue.get('config_path', '<workspace.json>')} --chapter {chapter}"
            ]
            if chapter
            else [f"python3 workflow_bundle/tools/cli.py prepare-writing --config {queue.get('config_path', '<workspace.json>')}"],
            "chapter": chapter,
        }

    for chapter_name in writing_order:
        entry = chapters_by_name.get(chapter_name)
        if not entry:
            continue
        status = str(entry.get("status") or "")
        if status in {"reviewed", "managed"}:
            continue
        config_path = queue.get("config_path", "<workspace.json>")
        chapter = str(entry.get("chapter", ""))
        if status == "pending":
            return {
                "stage": "chapter-preparation",
                "reason": f"{chapter} is still pending",
                "commands": [
                    f"python3 workflow_bundle/tools/cli.py start-chapter --config {config_path} --chapter {chapter}"
                ],
                "chapter": chapter,
            }
        if status == "prepared":
            return {
                "stage": "chapter-drafting",
                "reason": f"{chapter} is prepared and waiting for draft",
                "commands": [
                    f"python3 workflow_bundle/tools/cli.py resume --config {config_path}",
                    f"python3 workflow_bundle/tools/cli.py finalize-chapter --config {config_path} --chapter {chapter} --status drafted",
                ],
                "chapter": chapter,
            }
        if status == "drafted":
            return {
                "stage": "chapter-polish",
                "reason": f"{chapter} needs academic-paper-crafter polish",
                "commands": [
                    f"python3 workflow_bundle/tools/cli.py finalize-chapter --config {config_path} --chapter {chapter} --status polished"
                ],
                "chapter": chapter,
            }
        if status == "polished":
            return {
                "stage": "chapter-review",
                "reason": f"{chapter} is polished and waiting for reviewed status",
                "commands": [
                    f"python3 workflow_bundle/tools/cli.py finalize-chapter --config {config_path} --chapter {chapter} --status reviewed"
                ],
                "chapter": chapter,
            }
        if status == "manual_pending":
            return {
                "stage": "manual-chapter",
                "reason": f"{chapter} must be completed manually",
                "commands": [
                    f"python3 workflow_bundle/tools/cli.py finalize-chapter --config {config_path} --chapter {chapter} --status reviewed"
                ],
                "chapter": chapter,
            }

    return {
        "stage": "chapters-reviewed",
        "reason": "all chapters are reviewed or managed",
        "commands": [],
        "chapter": "",
    }


def release_action(
    config_path: Path,
    config: dict[str, Any],
    workspace_root: Path,
    writing_paths: dict[str, Path],
    *,
    summary_paths_fn,
    read_optional_json,
    source_of_truth_paths_fn,
    latest_modified_at_fn,
    parse_iso,
) -> dict[str, Any]:
    paths = summary_paths_fn(config, workspace_root)
    release_summary = read_optional_json(paths["release_summary_json"])
    final_summary = read_optional_json(paths["final_summary_json"])
    latest_source_at = latest_modified_at_fn(source_of_truth_paths_fn(config, workspace_root, writing_paths))
    release_generated_at = release_summary.get("generated_at", "")
    release_dt = parse_iso(release_generated_at)
    source_dt = parse_iso(latest_source_at)
    release_fresh = bool(release_dt and source_dt and release_dt >= source_dt)

    if not release_summary or not release_fresh:
        return {
            "stage": "content-reviewed",
            "reason": "linux release artifact is missing or older than the latest source-of-truth files",
            "commands": [
                f"python3 workflow_bundle/tools/cli.py release-build --config {config_path}",
                f"python3 workflow_bundle/tools/cli.py release-verify --config {config_path}",
            ],
            "latest_source_at": latest_source_at,
            "release_generated_at": release_generated_at,
            "release_fresh": release_fresh,
        }

    if not final_summary:
        return {
            "stage": "linux-release-ready",
            "reason": "linux delivery artifact is current; windows finalization is optional and not yet completed",
            "commands": [],
            "latest_source_at": latest_source_at,
            "release_generated_at": release_generated_at,
            "release_fresh": release_fresh,
        }

    return {
        "stage": "windows-finalized",
        "reason": "linux release and windows finalization summaries both exist",
        "commands": [],
        "latest_source_at": latest_source_at,
        "release_generated_at": release_generated_at,
        "release_fresh": release_fresh,
    }
