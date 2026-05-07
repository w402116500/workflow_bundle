from __future__ import annotations

from pathlib import Path
from typing import Any


def classify_phase(
    ctx: dict[str, Any],
    preflight: dict[str, Any],
    queue: dict[str, Any],
    writing_paths: dict[str, Path],
    material_paths: dict[str, Path],
    *,
    next_chapter_action_fn,
    release_action_fn,
    read_optional_json,
    summary_paths_fn,
    review_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    config_path = ctx["config_path"]
    workspace_root = ctx["workspace_root"]
    review_state = review_state or {}
    review_type = str(review_state.get("review_type") or "").strip()

    if review_state.get("active") and review_type:
        review_stage_map = {
            "intake_pending_review": "intake-review",
            "project_profile_pending_review": "project-profile-review",
            "outline_pending_review": "outline-review",
            "chapter_review_required": "chapter-review-required",
            "figure_review_required": "figure-review-required",
            "final_delivery_pending_review": "final-delivery-review",
        }
        files_to_read: list[str] = []
        if review_type == "intake_pending_review":
            files_to_read = [str(material_paths["intake_report_md"])]
        elif review_type == "project_profile_pending_review":
            files_to_read = [str(writing_paths["project_profile_md"]), str(material_paths["material_pack_md"])]
        elif review_type == "outline_pending_review":
            files_to_read = [str(writing_paths["thesis_outline_md"]), str(writing_paths["chapter_queue_json"])]
        elif review_type == "chapter_review_required":
            files_to_read = [str(writing_paths["chapter_queue_json"])]
        elif review_type == "figure_review_required":
            files_to_read = [str(summary_paths_fn(ctx["config"], workspace_root)["figure_prepare_summary_json"])]
        elif review_type == "final_delivery_pending_review":
            summary_paths = summary_paths_fn(ctx["config"], workspace_root)
            files_to_read = [
                str(summary_paths["build_summary_json"]),
                str(summary_paths["release_summary_json"]),
                str(summary_paths["final_summary_json"]),
            ]
        return {
            "phase": review_stage_map.get(review_type, "manual-review"),
            "reason": str(review_state.get("reason") or f"{review_type} is pending"),
            "commands": [f"python3 workflow_bundle/tools/cli.py review-state clear --config {config_path}"],
            "files_to_read": [path for path in files_to_read if path],
        }

    if not material_paths["code_evidence_pack_json"].exists():
        return {
            "phase": "workspace-initialized",
            "reason": "code evidence pack is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py extract-code --config {config_path}"],
            "files_to_read": [str(material_paths["intake_report_md"])],
        }

    if not material_paths["material_pack_json"].exists():
        return {
            "phase": "workspace-initialized",
            "reason": "material pack is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py extract --config {config_path}"],
            "files_to_read": [str(material_paths["intake_report_md"])],
        }

    if not writing_paths["project_profile_json"].exists():
        return {
            "phase": "materials-prepared",
            "reason": "project profile is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py scaffold --config {config_path}"],
            "files_to_read": [str(material_paths["material_pack_md"])],
        }

    if not writing_paths["literature_pack_json"].exists() or not writing_paths["reference_registry_json"].exists():
        return {
            "phase": "materials-prepared",
            "reason": "literature pack or reference registry is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py literature --config {config_path}"],
            "files_to_read": [str(writing_paths["project_profile_md"])],
        }

    if not writing_paths["thesis_outline_json"].exists():
        return {
            "phase": "materials-prepared",
            "reason": "thesis outline is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py prepare-outline --config {config_path}"],
            "files_to_read": [str(writing_paths["project_profile_md"])],
        }

    if not writing_paths["chapter_queue_json"].exists():
        return {
            "phase": "materials-prepared",
            "reason": "chapter queue is missing",
            "commands": [f"python3 workflow_bundle/tools/cli.py prepare-writing --config {config_path}"],
            "files_to_read": [str(writing_paths["thesis_outline_md"])],
        }

    chapter_action = next_chapter_action_fn(queue, preflight)
    if chapter_action["stage"] != "chapters-reviewed":
        nonterminal_entries = [
            entry
            for entry in queue.get("chapters", [])
            if str(entry.get("status") or "") not in {"reviewed", "managed"}
        ]
        reviewed_exists = any(str(entry.get("status") or "") == "reviewed" for entry in queue.get("chapters", []))
        started = reviewed_exists or any(str(entry.get("status") or "") != "pending" for entry in nonterminal_entries)
        files_to_read = [str(writing_paths["thesis_outline_md"]), str(writing_paths["chapter_queue_json"])]
        chapter_name = chapter_action.get("chapter", "")
        if chapter_name:
            entry = next((item for item in queue.get("chapters", []) if item.get("chapter") == chapter_name), {})
            brief_md = entry.get("brief_md")
            if brief_md:
                files_to_read.append(str(workspace_root / brief_md))
            if entry.get("literature_required") and writing_paths["research_index_md"].exists():
                files_to_read.append(str(writing_paths["research_index_md"]))
            if writing_paths["citation_audit_md"].exists():
                files_to_read.append(str(writing_paths["citation_audit_md"]))
        return {
            "phase": "chapter-in-progress" if started else "writing-prepared",
            "reason": chapter_action["reason"],
            "commands": chapter_action["commands"],
            "files_to_read": files_to_read,
            "chapter": chapter_name,
        }

    release_action = release_action_fn(config_path, ctx["config"], workspace_root, writing_paths)
    files_to_read = [str(writing_paths["chapter_queue_json"])]
    summary_paths = summary_paths_fn(ctx["config"], workspace_root)
    if summary_paths["build_summary_json"].exists():
        files_to_read.append(str(summary_paths["build_summary_json"]))
    if summary_paths["release_summary_json"].exists():
        files_to_read.append(str(summary_paths["release_summary_json"]))
    if summary_paths["final_summary_json"].exists():
        files_to_read.append(str(summary_paths["final_summary_json"]))
    return {
        "phase": release_action["stage"],
        "reason": release_action["reason"],
        "commands": release_action["commands"],
        "files_to_read": files_to_read,
    }
