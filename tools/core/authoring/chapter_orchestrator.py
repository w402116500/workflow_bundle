from __future__ import annotations

from pathlib import Path
from typing import Any, Callable


def prepare_chapter(
    config_path: Path,
    chapter: str,
    *,
    load_workspace_context,
    writing_output_paths,
    material_output_paths,
    read_json,
    write_json,
    write_text,
    now_iso_fn,
    relative_to_workspace_fn,
    normalize_chapter_name_fn,
    chapter_title_map_fn,
    validate_prepare_mode_fn,
    chapter_packet_fn,
    load_code_evidence_pack_fn,
    load_or_build_project_profile_fn,
    render_chapter_packet_md_fn,
    render_chapter_brief_md_fn,
    stage_chapter5_test_screenshots_fn,
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    config = ctx["config"]
    manifest = ctx["manifest"]
    writing_paths = writing_output_paths(config, workspace_root)
    material_paths = material_output_paths(config, workspace_root)
    queue = read_json(writing_paths["chapter_queue_json"])
    thesis_outline = read_json(writing_paths["thesis_outline_json"])
    material_pack = read_json(material_paths["material_pack_json"])
    code_pack = load_code_evidence_pack_fn(config, workspace_root)
    project_profile = load_or_build_project_profile_fn(manifest, material_pack, writing_paths)
    registry = read_json(writing_paths["reference_registry_json"]) if writing_paths["reference_registry_json"].exists() else {"entries": []}

    chapter_name = normalize_chapter_name_fn(chapter)
    chapter_map = chapter_title_map_fn(project_profile)
    if chapter_name not in chapter_map:
        raise FileNotFoundError(f"unknown chapter: {chapter_name}")

    queue_entry = next((entry for entry in queue["chapters"] if entry["chapter"] == chapter_name), None)
    if queue_entry is None:
        raise FileNotFoundError(f"chapter not found in queue: {chapter_name}")
    validate_prepare_mode_fn(queue_entry, chapter_name)

    packet = chapter_packet_fn(
        chapter_name,
        chapter_map[chapter_name],
        queue_entry,
        thesis_outline,
        material_pack,
        code_pack,
        registry,
        project_profile,
        relative_to_workspace_fn(writing_paths["local_skill_path"], workspace_root),
        queue_entry["target_path"],
        relative_to_workspace_fn(writing_paths["project_profile_json"], workspace_root),
        relative_to_workspace_fn(material_paths["code_evidence_pack_json"], workspace_root),
        relative_to_workspace_fn(material_paths["code_snippets_dir"], workspace_root),
        relative_to_workspace_fn(material_paths["code_screenshots_dir"], workspace_root),
        relative_to_workspace_fn(writing_paths["thesis_outline_json"], workspace_root),
        relative_to_workspace_fn(writing_paths["thesis_outline_md"], workspace_root),
        relative_to_workspace_fn(writing_paths["research_index_json"], workspace_root),
        relative_to_workspace_fn(writing_paths["research_index_md"], workspace_root),
        relative_to_workspace_fn(writing_paths["research_dir"], workspace_root),
        relative_to_workspace_fn(writing_paths["research_skill_path"], workspace_root),
        relative_to_workspace_fn(writing_paths["paper_reader_skill_path"], workspace_root),
    )
    packet["staged_page_screenshots"] = stage_chapter5_test_screenshots_fn(
        workspace_root,
        Path(manifest["project_root"]).resolve(),
        packet.get("chapter_assets", []),
    )
    packet_json_path = workspace_root / queue_entry["packet_json"]
    packet_md_path = workspace_root / queue_entry["packet_md"]
    brief_md_path = workspace_root / queue_entry["brief_md"]
    write_json(packet_json_path, packet)
    write_text(packet_md_path, render_chapter_packet_md_fn(packet))
    write_text(brief_md_path, render_chapter_brief_md_fn(packet, queue_entry["packet_md"]))

    if queue_entry["status"] == "pending":
        queue_entry["status"] = "prepared"
        queue_entry["prepared_at"] = now_iso_fn()
    queue_entry["packet_generated_at"] = packet.get("generated_at", "")
    queue_entry["brief_generated_at"] = packet.get("generated_at", "")
    queue_entry["packet_kind"] = packet.get("packet_kind", "")
    queue_entry["packet_outline_generated_at"] = packet.get("outline_sync", {}).get("outline_generated_at", "")
    queue_entry["packet_outline_signature"] = packet.get("outline_sync", {}).get("outline_signature", "")
    queue_entry["packet_outline_status"] = packet.get("outline_sync", {}).get("status", "")
    write_json(writing_paths["chapter_queue_json"], queue)
    return {"packet_json": packet_json_path, "packet_md": packet_md_path, "brief_md": brief_md_path}


def start_chapter(
    config_path: Path,
    chapter: str,
    *,
    prepare_chapter_fn,
    load_workspace_context,
    read_json,
    write_text,
    render_chapter_start_md_fn,
    relative_to_workspace_fn,
) -> dict[str, Path]:
    prepared = prepare_chapter_fn(config_path, chapter)
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    packet = read_json(prepared["packet_json"])
    start_md_path = prepared["packet_md"].with_name(f"{prepared['packet_md'].stem}.start.md")
    write_text(
        start_md_path,
        render_chapter_start_md_fn(
            packet,
            relative_to_workspace_fn(prepared["brief_md"], workspace_root),
            relative_to_workspace_fn(prepared["packet_md"], workspace_root),
        ),
    )
    target_path = workspace_root / packet["target_path"]
    return {
        "packet_json": prepared["packet_json"],
        "packet_md": prepared["packet_md"],
        "brief_md": prepared["brief_md"],
        "start_md": start_md_path,
        "target_chapter": target_path,
    }
