from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def outline_signature(payload: dict[str, Any]) -> str:
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(serialized.encode("utf-8")).hexdigest()[:12]


def build_chapter_outline_snapshot(
    chapter: str,
    title: str,
    required_subsections: list[str],
    required_assets: list[str],
    section_outline: list[dict[str, Any]],
) -> dict[str, Any]:
    snapshot = {
        "chapter": chapter,
        "title": title,
        "required_subsections": list(required_subsections),
        "required_assets": list(required_assets),
        "section_outline": list(section_outline),
    }
    snapshot["signature"] = outline_signature(snapshot)
    return snapshot


def chapter_outline_snapshot(
    thesis_outline: dict[str, Any],
    chapter: str,
    fallback_title: str = "",
    fallback_required_subsections: list[str] | None = None,
    fallback_required_assets: list[str] | None = None,
    fallback_section_outline: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    chapter_entry = next((item for item in thesis_outline.get("chapters", []) if item.get("chapter") == chapter), None)
    if chapter_entry:
        return build_chapter_outline_snapshot(
            chapter_entry.get("chapter", chapter),
            chapter_entry.get("title", fallback_title),
            list(chapter_entry.get("required_subsections", [])),
            list(chapter_entry.get("required_assets", [])),
            list(chapter_entry.get("section_outline", [])),
        )
    return build_chapter_outline_snapshot(
        chapter,
        fallback_title,
        fallback_required_subsections or [],
        fallback_required_assets or [],
        fallback_section_outline or [],
    )


def detect_packet_kind(packet: dict[str, Any]) -> str:
    if packet.get("input_files") and packet.get("output_contract"):
        return "full"
    return packet.get("packet_kind", "stub")


def resolve_packet_outline_sync(
    packet_path: Path,
    current_snapshot: dict[str, Any],
    current_outline_generated_at: str,
    *,
    read_json,
) -> dict[str, Any]:
    sync_info = {
        "packet_exists": packet_path.exists(),
        "packet_kind": "missing",
        "packet_generated_at": "",
        "packet_outline_generated_at": "",
        "packet_outline_signature": "",
        "current_outline_generated_at": current_outline_generated_at,
        "current_outline_signature": current_snapshot["signature"],
        "status": "missing",
        "warning": "未找到章节 packet，需执行 prepare-chapter 生成写作包。",
    }
    if not packet_path.exists():
        return sync_info

    packet = read_json(packet_path)
    packet_kind = detect_packet_kind(packet)
    outline_sync = packet.get("outline_sync", {})
    packet_signature = outline_sync.get("outline_signature") or packet.get("outline_snapshot", {}).get("signature", "")
    packet_outline_generated_at = outline_sync.get("outline_generated_at", "")

    sync_info.update(
        {
            "packet_kind": packet_kind,
            "packet_generated_at": packet.get("generated_at", ""),
            "packet_outline_generated_at": packet_outline_generated_at,
            "packet_outline_signature": packet_signature,
        }
    )

    if not packet_signature:
        sync_info["status"] = "legacy"
        sync_info["warning"] = "现有 packet 不含大纲快照，需重新执行 prepare-chapter 以建立目录同步信息。"
        return sync_info

    if packet_signature != current_snapshot["signature"]:
        sync_info["status"] = "stale"
        sync_info["warning"] = "当前大纲已变化，现有 packet 与最新目录不一致，需重新执行 prepare-chapter。"
        return sync_info

    sync_info["status"] = "current"
    sync_info["warning"] = ""
    return sync_info
