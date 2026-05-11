from __future__ import annotations


def refresh_workspace_handoff(
    config_path=None,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    build_workspace_snapshot_fn,
    write_json,
    write_text,
    render_handoff_md_fn,
    trigger: str = "manual",
    command: str = "",
) -> dict[str, str]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    handoff = build_workspace_snapshot_fn(resolved_config, trigger=trigger, command=command, persist_signature=True)
    write_json(state_paths["handoff_json"], handoff)
    write_text(state_paths["handoff_md"], render_handoff_md_fn(handoff))
    return {
        "config_path": str(resolved_config),
        "handoff_json": str(state_paths["handoff_json"]),
        "handoff_md": str(state_paths["handoff_md"]),
        "phase": handoff["phase"]["name"],
        "workflow_signature_status": handoff["bundle"]["signature_status"],
        "workspace_mutation_safety": handoff["mutation_safety"]["status"],
        "lock_status": handoff["lock"]["state"],
    }
