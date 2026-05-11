from __future__ import annotations

from typing import Any


def render_handoff_md(handoff: dict[str, Any]) -> str:
    lines = [
        "# Workflow Handoff",
        "",
        f"- generated_at: {handoff['generated_at']}",
        f"- workspace_title: {handoff['workspace']['title']}",
        f"- config_path: `{handoff['workspace']['config_path']}`",
        f"- workspace_root: `{handoff['workspace']['workspace_root']}`",
        f"- chain_platform: `{handoff['workspace']['chain_platform']}`",
        f"- active_workspace_match: `{handoff['active_workspace']['matches_current']}`",
        f"- bundle_version: `{handoff['bundle']['version']}`",
        f"- bundle_version_file: `{handoff['bundle']['version_file']}`",
        f"- bundle_signature: `{handoff['bundle']['signature']}`",
        f"- recorded_bundle_signature: `{handoff['bundle']['recorded_signature'] or 'none'}`",
        f"- workflow_signature_status: `{handoff['bundle']['signature_status']}`",
        f"- workspace_mutation_safety: `{handoff['mutation_safety']['status']}`",
        f"- lock_status: `{handoff['lock']['state']}`",
        f"- review_state_status: `{handoff['review_state']['status']}`",
        f"- review_state_type: `{handoff['review_state']['review_type'] or 'none'}`",
        f"- phase: `{handoff['phase']['name']}`",
        f"- phase_reason: {handoff['phase']['reason']}",
        "",
        "## Next Commands",
        "",
    ]
    if handoff["next_commands"]:
        lines.extend([f"- `{command}`" for command in handoff["next_commands"]])
    else:
        lines.append("- none")
    lines.extend(["", "## Read First", ""])
    lines.extend([f"- `{path}`" for path in handoff["read_first"]] or ["- none"])
    lines.extend(
        [
            "",
            "## Skills",
            "",
            f"- orchestrator: `{handoff['skills']['orchestrator_skill_path']}`",
            f"- resume: `{handoff['skills']['resume_skill_path']}`",
            f"- local_polish: `{handoff['skills']['local_skill_path']}`",
            f"- research: `{handoff['skills']['research_skill_path']}`",
            f"- paper_reader: `{handoff['skills']['paper_reader_skill_path']}`",
            "",
            "## Source Of Truth",
            "",
            f"- thesis: `{handoff['source_of_truth']['thesis']}`",
            f"- materials: `{handoff['source_of_truth']['materials']}`",
            f"- writing_state: `{handoff['source_of_truth']['chapter_queue']}`",
            f"- review_state: `{handoff['source_of_truth']['review_state']}`",
            f"- workflow_assets_state: `{handoff['source_of_truth']['workflow_assets_state']}`",
            f"- linux_release: `{handoff['source_of_truth']['release_summary']}`",
            f"- windows_final: `{handoff['source_of_truth']['final_summary']}`",
            "",
            "## Pending Review",
            "",
            f"- status: `{handoff['review_state']['status']}`",
            f"- type: `{handoff['review_state']['review_type'] or 'none'}`",
            f"- reason: {handoff['review_state']['reason'] or 'none'}",
            f"- requested_by: `{handoff['review_state']['requested_by_command'] or 'none'}`",
            "",
            "## Runtime Status",
            "",
            f"- lock_path: `{handoff['lock']['path']}`",
            f"- lock_holder: `{handoff['lock']['holder'] or 'none'}`",
            f"- workspace_mutation_reason_codes: `{', '.join(handoff['mutation_safety']['reason_codes']) or 'none'}`",
            f"- workspace_mutation_message: `{handoff['mutation_safety']['message']}`",
            f"- workflow_assets_synced_at: `{handoff['bundle']['synced_at'] or 'unknown'}`",
            f"- workflow_assets_state_path: `{handoff['bundle']['assets_state_path']}`",
            "",
            "## Chapter Status",
            "",
        ]
    )
    for key, value in sorted(handoff["chapter_status"]["status_counter"].items()):
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## Blocking Issues", ""])
    if handoff["blocking_issues"]:
        for entry in handoff["blocking_issues"]:
            if entry.get("message"):
                lines.append(f"- {entry['message']}")
            else:
                lines.append(
                    f"- {entry.get('chapter', '')}: packet_outline_status={entry.get('packet_outline_status', '')}, packet_kind={entry.get('packet_kind', '')}"
                )
    else:
        lines.append("- none")
    return "\n".join(lines).rstrip() + "\n"
