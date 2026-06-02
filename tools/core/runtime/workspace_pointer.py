from __future__ import annotations

import os
from pathlib import Path
from typing import Any


def active_workspace_pointer_path(primary_workflow_root: Path) -> Path:
    override = os.environ.get("WORKFLOW_ACTIVE_WORKSPACE_POINTER", "").strip()
    if override:
        override_path = Path(override).expanduser()
        if not override_path.is_absolute():
            override_path = primary_workflow_root / override_path
        return override_path.resolve()
    return primary_workflow_root / "workflow" / "configs" / "active_workspace.json"


def resolve_default_config_path(
    config_path: Path | None,
    *,
    active_workspace_pointer_path: Path,
    repo_root: Path,
    read_json,
) -> Path:
    if config_path:
        return Path(config_path).resolve()

    if not active_workspace_pointer_path.exists():
        raise FileNotFoundError(
            "No active workspace configured. Run `python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace.json>` first."
        )

    pointer = read_json(active_workspace_pointer_path)
    raw_path = str(pointer.get("config_path") or "").strip()
    if not raw_path:
        raise FileNotFoundError(
            f"Active workspace pointer is invalid: {active_workspace_pointer_path}"
        )

    resolved = Path(raw_path)
    if not resolved.is_absolute():
        resolved = (repo_root / resolved).resolve()

    if not resolved.exists():
        raise FileNotFoundError(
            f"Active workspace config does not exist: {resolved}"
        )
    return resolved


def read_active_workspace_pointer(active_workspace_pointer_path: Path, *, read_json) -> dict[str, Any]:
    if not active_workspace_pointer_path.exists():
        return {}
    return read_json(active_workspace_pointer_path)


def set_active_workspace(
    config_path: Path,
    *,
    ensure_workspace_mutation_allowed,
    resolve_default_config_path_fn,
    load_workspace_context,
    write_json,
    active_workspace_pointer_path: Path,
    now_iso,
) -> dict[str, str]:
    ensure_workspace_mutation_allowed(config_path, "set-active-workspace")
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    payload = {
        "updated_at": now_iso(),
        "config_path": str(ctx["config_path"]),
        "workspace_root": str(ctx["workspace_root"]),
        "title": ctx["config"].get("metadata", {}).get("title") or ctx["manifest"].get("title", ""),
        "chain_platform": ctx["config"].get("metadata", {}).get("chain_platform") or ctx["manifest"].get("chain_platform", ""),
        "workspace_name": ctx["config"].get("workspace_name", ""),
    }
    write_json(active_workspace_pointer_path, payload)
    return {
        "active_workspace_json": str(active_workspace_pointer_path),
        "config_path": str(ctx["config_path"]),
        "workspace_root": str(ctx["workspace_root"]),
    }
