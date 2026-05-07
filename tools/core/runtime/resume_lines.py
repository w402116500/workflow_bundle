from __future__ import annotations

from typing import Any


def build_resume_lines(
    config_path=None,
    *,
    build_workspace_snapshot_fn,
) -> tuple[list[str], dict[str, Any]]:
    handoff = build_workspace_snapshot_fn(config_path, trigger="resume", command="resume", persist_signature=False)
    lines = [
        f"active_workspace: {handoff['workspace']['title']}",
        f"config_path: {handoff['workspace']['config_path']}",
        f"workspace_root: {handoff['workspace']['workspace_root']}",
        f"phase: {handoff['phase']['name']}",
        f"phase_reason: {handoff['phase']['reason']}",
        f"bundle_version: {handoff['bundle']['version']}",
        f"orchestrator_skill_path: {handoff['skills']['orchestrator_skill_path']}",
        f"resume_skill_path: {handoff['skills']['resume_skill_path']}",
        f"workflow_signature_status: {handoff['bundle']['signature_status']}",
        f"workspace_mutation_safety: {handoff['mutation_safety']['status']}",
        f"workspace_mutation_reason_codes: {','.join(handoff['mutation_safety']['reason_codes']) or 'none'}",
        f"lock_status: {handoff['lock']['state']}",
        f"review_state_status: {handoff['review_state']['status']}",
        f"review_state_type: {handoff['review_state']['review_type'] or 'none'}",
        f"handoff_json: {handoff['source_of_truth']['handoff_json']}",
        f"handoff_md: {handoff['source_of_truth']['handoff_md']}",
        "",
        "next_commands:",
    ]
    if handoff["next_commands"]:
        lines.extend([f"  - {command}" for command in handoff["next_commands"]])
    else:
        lines.append("  - none")
    lines.extend(["", "read_first:"])
    if handoff["read_first"]:
        lines.extend([f"  - {path}" for path in handoff["read_first"]])
    else:
        lines.append("  - none")
    lines.extend(["", "blocking_issues:"])
    if handoff["blocking_issues"]:
        for entry in handoff["blocking_issues"]:
            if entry.get("message"):
                lines.append(f"  - {entry['message']}")
            else:
                lines.append(
                    f"  - {entry.get('chapter', '')}: packet_outline_status={entry.get('packet_outline_status', '')}, packet_kind={entry.get('packet_kind', '')}"
                )
    else:
        lines.append("  - none")
    if handoff["lock"]["state"] != "unlocked":
        lines.extend(["", "lock_detail:", f"  - holder: {handoff['lock']['holder'] or 'unknown'}", f"  - command: {handoff['lock']['command'] or 'unknown'}"])
    if handoff["review_state"]["status"] == "pending":
        lines.extend(
            [
                "",
                "pending_review:",
                f"  - type: {handoff['review_state']['review_type']}",
                f"  - reason: {handoff['review_state']['reason'] or 'none'}",
                f"  - requested_by: {handoff['review_state']['requested_by_command'] or 'unknown'}",
            ]
        )
    return lines, handoff
