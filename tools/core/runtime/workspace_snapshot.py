from __future__ import annotations

from typing import Any


def build_workspace_snapshot(
    config_path=None,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    writing_output_paths,
    material_output_paths,
    summary_paths_fn,
    read_active_workspace_pointer_fn,
    workflow_signature_status_fn,
    workspace_mutation_safety_fn,
    get_workspace_lock_status_fn,
    load_review_state_fn,
    read_optional_json,
    classify_phase_fn,
    chapter_status_summary_fn,
    path_stat_fn,
    resolve_input_path_fn,
    now_iso,
    primary_workflow_root,
    active_workspace_pointer_path,
    read_bundle_version,
    bundle_version_file,
):
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    config = ctx["config"]
    workspace_root = ctx["workspace_root"]
    state_paths = workflow_state_paths(config, workspace_root)
    writing_paths = writing_output_paths(config, workspace_root)
    material_paths = material_output_paths(config, workspace_root)
    summary_paths = summary_paths_fn(config, workspace_root)
    active_pointer = read_active_workspace_pointer_fn()
    signature = workflow_signature_status_fn(resolved_config)
    mutation_safety = workspace_mutation_safety_fn(resolved_config)
    lock_status = get_workspace_lock_status_fn(resolved_config)
    review_state = load_review_state_fn(state_paths["review_state_json"])
    from core.workspace_checks import run_workspace_check

    preflight = run_workspace_check(resolved_config)
    queue = read_optional_json(writing_paths["chapter_queue_json"])
    queue["config_path"] = str(resolved_config)
    phase = classify_phase_fn(ctx, preflight, queue, writing_paths, material_paths)
    source_input_dir = resolve_input_path_fn(config.get("build", {}).get("input_dir"), workspace_root, "polished_v3")
    next_commands = list(phase.get("commands", []))
    read_first = list(dict.fromkeys(phase.get("files_to_read", [])))
    if signature["status"] != "current":
        sync_command = f"python3 workflow_bundle/tools/cli.py sync-workflow-assets --config {resolved_config}"
        next_commands = [sync_command, *[command for command in next_commands if command != sync_command]]
        read_first = list(
            dict.fromkeys(
                [
                    str(workspace_root / "workflow" / "README.md"),
                    signature["assets_state_path"],
                    *read_first,
                ]
            )
        )
    if mutation_safety["status"] != "safe":
        next_commands = [
            "python3 workflow_bundle/tools/cli.py intake --project-root <project-root> --title <title> --out <workspace-dir>",
            "python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace-dir>/workflow/configs/workspace.json>",
        ]
        read_first = list(
            dict.fromkeys(
                [
                    str(resolved_config),
                    str(primary_workflow_root / "workflow" / "README.md"),
                    str(primary_workflow_root / "workflow" / "WORKSPACE_SPEC.md"),
                    str(primary_workflow_root / "workflow" / "references" / "command-map.md"),
                    *read_first,
                ]
            )
        )
    blocking_issues = list(preflight.get("blocking_entries", []))
    blocking_issues.extend(preflight.get("workspace_mutation_blocking_entries", []))
    return {
        "generated_at": now_iso(),
        "trigger": "manual",
        "command": "",
        "workspace": {
            "config_path": str(resolved_config),
            "workspace_root": str(workspace_root),
            "workspace_name": config.get("workspace_name", ""),
            "title": config.get("metadata", {}).get("title") or ctx["manifest"].get("title", ""),
            "chain_platform": config.get("metadata", {}).get("chain_platform") or ctx["manifest"].get("chain_platform", ""),
            "project_root": config.get("metadata", {}).get("project_root") or ctx["manifest"].get("project_root", ""),
        },
        "active_workspace": {
            "pointer_path": str(active_workspace_pointer_path),
            "config_path": active_pointer.get("config_path", ""),
            "matches_current": active_pointer.get("config_path", "") == str(resolved_config),
        },
        "bundle": {
            "root": str(primary_workflow_root),
            "version": read_bundle_version(),
            "version_file": str(bundle_version_file),
            "signature": signature["current_signature"],
            "recorded_signature": signature["recorded_signature"],
            "signature_status": signature["status"],
            "assets_state_path": signature["assets_state_path"],
            "synced_at": signature["synced_at"],
            "missing_items": signature["missing_items"],
        },
        "mutation_safety": mutation_safety,
        "lock": lock_status,
        "review_state": review_state,
        "phase": {
            "name": phase["phase"],
            "reason": phase["reason"],
        },
        "next_commands": next_commands,
        "read_first": read_first,
        "skills": {
            "orchestrator_skill_path": str(writing_paths["orchestrator_skill_path"]),
            "resume_skill_path": str(writing_paths["resume_skill_path"]),
            "local_skill_path": str(writing_paths["local_skill_path"]),
            "research_skill_path": str(writing_paths["research_skill_path"]),
            "paper_reader_skill_path": str(writing_paths["paper_reader_skill_path"]),
        },
        "source_of_truth": {
            "thesis": str(source_input_dir),
            "materials": str(material_paths["material_pack_json"]),
            "chapter_queue": str(writing_paths["chapter_queue_json"]),
            "citation_audit": str(writing_paths["citation_audit_md"]),
            "review_state": str(state_paths["review_state_json"]),
            "workflow_assets_state": str(state_paths["workflow_assets_state_json"]),
            "handoff_json": str(state_paths["handoff_json"]),
            "handoff_md": str(state_paths["handoff_md"]),
            "release_summary": str(summary_paths["release_summary_json"]),
            "final_summary": str(summary_paths["final_summary_json"]),
        },
        "chapter_status": chapter_status_summary_fn(queue),
        "preflight": {
            "status": preflight["status"],
            "packet_status_counter": preflight["packet_status_counter"],
            "packet_kind_counter": preflight["packet_kind_counter"],
        },
        "blocking_issues": blocking_issues,
        "style_warnings": {
            "style": preflight.get("style_warning_entries", []),
            "placeholder": preflight.get("placeholder_entries", []),
            "citation_order": preflight.get("citation_order_entries", []),
            "citation_reuse": preflight.get("citation_reuse_entries", []),
            "citation_sentence": preflight.get("citation_sentence_entries", []),
        },
        "artifacts": {
            "build_summary": path_stat_fn(summary_paths["build_summary_json"]),
            "release_summary": path_stat_fn(summary_paths["release_summary_json"]),
            "final_summary": path_stat_fn(summary_paths["final_summary_json"]),
            "figure_prepare_summary": path_stat_fn(summary_paths["figure_prepare_summary_json"]),
        },
        "constraints": [
            "polished_v3 is the only thesis source of truth",
            "read chapter_briefs before chapter_packets",
            "sync workflow assets when workflow_signature_status is drifted",
            "do not continue chapter writing when packet_outline_status is stale/legacy/missing",
            "chapter 5 must consume code_evidence_pack, inline code snippets, and staged page screenshots when available",
            "drafted chapters must be polished with academic-paper-crafter before reviewed status",
            "do not run mutation commands against bundle example configs or workspaces rooted inside workflow_bundle",
        ],
    }
