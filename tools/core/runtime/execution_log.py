from __future__ import annotations

import json
from typing import Any


def append_workspace_execution_log(
    config_path,
    command: str,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    read_text_safe,
    write_text,
    now_iso,
    details: dict[str, Any] | None = None,
) -> dict[str, str]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    log_path = state_paths["execution_log_md"]
    if log_path.exists():
        content = read_text_safe(log_path)
    else:
        content = "# Workspace Execution Log\n\n"

    lines = [
        f"## {now_iso()}",
        "",
        f"- command: `{command}`",
        f"- config: `{resolved_config}`",
    ]
    if details:
        for key in sorted(details):
            value = details[key]
            if value is None or value == "" or value == [] or value == {}:
                continue
            if isinstance(value, (dict, list)):
                rendered = json.dumps(value, ensure_ascii=False)
            else:
                rendered = str(value)
            lines.append(f"- {key}: `{rendered}`")
    lines.extend(["", ""])
    write_text(log_path, content + "\n".join(lines))
    return {"execution_log_md": str(log_path)}
