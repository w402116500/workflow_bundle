from __future__ import annotations

from pathlib import Path
from typing import Any


def prepare_writing(
    config_path: Path,
    *,
    load_workspace_context,
    writing_output_paths,
    material_output_paths,
    read_json,
    write_json,
    now_iso_fn,
    relative_to_workspace_fn,
    load_or_build_project_profile_fn,
    write_thesis_outline_fn,
    chapter_title_map_fn,
    merge_queue_entry_fn,
    initial_queue_entry_fn,
    chapter_structure_source_fn,
    write_packet_stub_if_missing_fn,
    chapter_packet_schema_version: int,
    chapter_required_assets_fn,
    research_contract_fn,
    chapter_execution_steps_fn,
    write_brief_stub_if_missing_fn,
    write_review_stub_if_missing_fn,
    chapter_outline_snapshot_fn,
    resolve_packet_outline_sync_fn,
    writing_order: list[str],
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    config = ctx["config"]
    manifest = ctx["manifest"]
    writing_paths = writing_output_paths(config, workspace_root)
    writing_paths["chapter_packets_dir"].mkdir(parents=True, exist_ok=True)
    writing_paths["chapter_briefs_dir"].mkdir(parents=True, exist_ok=True)
    writing_paths["review_dir"].mkdir(parents=True, exist_ok=True)
    material_pack = read_json(material_output_paths(config, workspace_root)["material_pack_json"])
    project_profile = load_or_build_project_profile_fn(manifest, material_pack, writing_paths)
    write_thesis_outline_fn(workspace_root, config, manifest, project_profile, writing_paths)
    thesis_outline = read_json(writing_paths["thesis_outline_json"])
    titles = chapter_title_map_fn(project_profile)
    existing_queue = read_json(writing_paths["chapter_queue_json"]) if writing_paths["chapter_queue_json"].exists() else {}
    existing_queue_map = {
        entry.get("chapter"): entry
        for entry in existing_queue.get("chapters", [])
        if isinstance(entry, dict) and entry.get("chapter")
    }

    queue = {
        "generated_at": now_iso_fn(),
        "local_skill_path": relative_to_workspace_fn(writing_paths["local_skill_path"], workspace_root),
        "resume_skill_path": relative_to_workspace_fn(writing_paths["resume_skill_path"], workspace_root),
        "orchestrator_skill_path": relative_to_workspace_fn(writing_paths["orchestrator_skill_path"], workspace_root),
        "research_skill_path": relative_to_workspace_fn(writing_paths["research_skill_path"], workspace_root),
        "paper_reader_skill_path": relative_to_workspace_fn(writing_paths["paper_reader_skill_path"], workspace_root),
        "project_profile_json": relative_to_workspace_fn(writing_paths["project_profile_json"], workspace_root),
        "project_profile_md": relative_to_workspace_fn(writing_paths["project_profile_md"], workspace_root),
        "thesis_outline_json": relative_to_workspace_fn(writing_paths["thesis_outline_json"], workspace_root),
        "thesis_outline_md": relative_to_workspace_fn(writing_paths["thesis_outline_md"], workspace_root),
        "research_index_json": relative_to_workspace_fn(writing_paths["research_index_json"], workspace_root),
        "research_index_md": relative_to_workspace_fn(writing_paths["research_index_md"], workspace_root),
        "research_dir": relative_to_workspace_fn(writing_paths["research_dir"], workspace_root),
        "citation_audit_md": relative_to_workspace_fn(writing_paths["citation_audit_md"], workspace_root),
        "chapter_briefs_dir": relative_to_workspace_fn(writing_paths["chapter_briefs_dir"], workspace_root),
        "execution_protocol": "workflow/CHAPTER_EXECUTION.md",
        "chapters": [
            merge_queue_entry_fn(
                existing_queue_map.get(filename),
                initial_queue_entry_fn(
                    filename,
                    titles[filename],
                    chapter_structure_source_fn(project_profile, filename),
                    workspace_root,
                    writing_paths,
                    config,
                ),
            )
            for filename in writing_order
        ],
    }

    for entry in queue["chapters"]:
        outline_snapshot = chapter_outline_snapshot_fn(thesis_outline, entry["chapter"], entry["title"])
        packet_stub = {
            "schema_version": chapter_packet_schema_version,
            "generated_at": queue["generated_at"],
            "packet_kind": "stub",
            "chapter": entry["chapter"],
            "title": entry["title"],
            "status": entry["status"],
            "mode": entry["mode"],
            "structure_source": entry["structure_source"],
            "outline_snapshot": outline_snapshot,
            "outline_sync": {
                "packet_generated_at": queue["generated_at"],
                "outline_generated_at": thesis_outline.get("generated_at", ""),
                "outline_signature": outline_snapshot["signature"],
                "current_outline_generated_at": thesis_outline.get("generated_at", ""),
                "current_outline_signature": outline_snapshot["signature"],
                "status": "current",
                "warning": "",
            },
            "required_assets_count": len(chapter_required_assets_fn(project_profile, entry["chapter"])),
            "research_contract": research_contract_fn(entry["chapter"]),
            "execution_steps": chapter_execution_steps_fn(
                entry["chapter"],
                entry,
                queue["local_skill_path"],
                entry["target_path"],
            ),
            "note": "Run prepare-chapter to build the full writing packet.",
        }
        write_packet_stub_if_missing_fn(workspace_root / entry["packet_json"], packet_stub)
        write_brief_stub_if_missing_fn(
            workspace_root / entry["brief_md"],
            entry["chapter"],
            entry["title"],
            entry["target_path"],
        )
        write_review_stub_if_missing_fn(
            workspace_root / entry["review_md"],
            "\n".join(
                [
                    "# Review Stub",
                    "",
                    f"- chapter: {entry['chapter']}",
                    f"- status: {entry['status']}",
                    f"- mode: {entry['mode']}",
                    f"- structure_source: {entry['structure_source']}",
                    "",
                ]
            )
            + "\n",
        )

    for entry in queue["chapters"]:
        current_snapshot = chapter_outline_snapshot_fn(thesis_outline, entry["chapter"], entry["title"])
        packet_sync = resolve_packet_outline_sync_fn(
            workspace_root / entry["packet_json"],
            current_snapshot,
            thesis_outline.get("generated_at", ""),
        )
        entry["packet_generated_at"] = packet_sync["packet_generated_at"]
        entry["packet_kind"] = packet_sync["packet_kind"]
        entry["packet_outline_generated_at"] = packet_sync["packet_outline_generated_at"]
        entry["packet_outline_signature"] = packet_sync["packet_outline_signature"]
        entry["packet_outline_status"] = packet_sync["status"]

    write_json(writing_paths["chapter_queue_json"], queue)
    return {"chapter_queue_json": writing_paths["chapter_queue_json"]}
