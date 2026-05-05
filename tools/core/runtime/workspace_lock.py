from __future__ import annotations

import os
import socket
from datetime import datetime
from pathlib import Path
from typing import Any


def read_lock_record(lock_path: Path, *, read_json) -> dict[str, Any]:
    if not lock_path.exists():
        return {}
    return read_json(lock_path)


def get_workspace_lock_status(
    config_path: Path | None = None,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    parse_iso,
    read_lock_record_fn,
) -> dict[str, Any]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    lock_path = state_paths["workspace_lock_json"]
    record = read_lock_record_fn(lock_path)
    now = datetime.now().astimezone()
    expires_at = parse_iso(str(record.get("expires_at") or ""))
    state = "unlocked"
    if record:
        state = "expired" if expires_at and expires_at < now else "active"
    holder = ""
    if record:
        holder = f"{record.get('owner', 'unknown')}@{record.get('hostname', 'unknown')} pid={record.get('pid', 'unknown')}"
    return {
        "state": state,
        "path": str(lock_path),
        "owner": str(record.get("owner", "") or ""),
        "hostname": str(record.get("hostname", "") or ""),
        "pid": int(record.get("pid", 0) or 0),
        "command": str(record.get("command", "") or ""),
        "created_at": str(record.get("created_at", "") or ""),
        "expires_at": str(record.get("expires_at", "") or ""),
        "holder": holder,
        "record": record,
    }


def acquire_workspace_lock(
    config_path: Path | None,
    command: str,
    *,
    ensure_workspace_mutation_allowed,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    get_workspace_lock_status_fn,
    append_workspace_execution_log,
    write_json,
    now_iso,
    ttl_hours: int,
    owner: str | None = None,
) -> dict[str, Any]:
    ensure_workspace_mutation_allowed(config_path, command)
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    current_status = get_workspace_lock_status_fn(resolved_config)
    current_record = current_status.get("record", {})
    current_pid = os.getpid()
    current_host = socket.gethostname()

    if current_status["state"] == "active":
        same_process = current_status["pid"] == current_pid and current_status["hostname"] == current_host
        if not same_process:
            append_workspace_execution_log(
                resolved_config,
                "lock-conflict",
                {
                    "attempted_command": command,
                    "lock_state": current_status["state"],
                    "lock_holder": current_status["holder"],
                    "lock_path": current_status["path"],
                },
            )
            raise RuntimeError(
                f"workspace is locked by {current_status['holder']} for `{current_record.get('command', '')}`; "
                f"use `python3 workflow_bundle/tools/cli.py lock-status --config {resolved_config}` to inspect or "
                f"`python3 workflow_bundle/tools/cli.py clear-lock --config {resolved_config} --force` after confirming it is stale."
            )

    now = datetime.now().astimezone()
    payload = {
        "owner": owner or os.environ.get("USER", "unknown"),
        "hostname": current_host,
        "pid": current_pid,
        "command": command,
        "created_at": now_iso(),
        "expires_at": now.replace(microsecond=0).isoformat(timespec="seconds"),
    }
    expires_at = now.timestamp() + ttl_hours * 3600
    payload["expires_at"] = datetime.fromtimestamp(expires_at, tz=now.tzinfo).isoformat(timespec="seconds")
    write_json(state_paths["workspace_lock_json"], payload)
    append_workspace_execution_log(
        resolved_config,
        "lock-acquired",
        {
            "command": command,
            "lock_path": str(state_paths["workspace_lock_json"]),
            "expires_at": payload["expires_at"],
        },
    )
    return {
        "lock_path": str(state_paths["workspace_lock_json"]),
        "state": "active",
        "holder": f"{payload['owner']}@{payload['hostname']} pid={payload['pid']}",
        "expires_at": payload["expires_at"],
    }


def release_workspace_lock(
    config_path: Path | None,
    command: str,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    get_workspace_lock_status_fn,
    append_workspace_execution_log,
    force: bool = False,
) -> dict[str, Any]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    lock_path = state_paths["workspace_lock_json"]
    current_status = get_workspace_lock_status_fn(resolved_config)
    if current_status["state"] == "unlocked":
        return {"lock_path": str(lock_path), "state": "unlocked"}

    same_process = current_status["pid"] == os.getpid() and current_status["hostname"] == socket.gethostname()
    if current_status["state"] == "active" and not same_process and not force:
        raise RuntimeError(
            f"workspace lock is held by {current_status['holder']}; use --force only after confirming that lock is stale."
        )

    if lock_path.exists():
        lock_path.unlink()
    append_workspace_execution_log(
        resolved_config,
        "lock-released",
        {
            "command": command,
            "lock_path": str(lock_path),
            "release_mode": "force" if force else "normal",
        },
    )
    return {"lock_path": str(lock_path), "state": "unlocked"}
