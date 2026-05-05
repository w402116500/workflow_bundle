from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path
from typing import Any


def run_command(command: list[str], log_basename: str, logs_dir: Path, *, tail_lines_fn) -> tuple[dict[str, Any], str, str]:
    logs_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = logs_dir / f"{log_basename}.stdout.log"
    stderr_path = logs_dir / f"{log_basename}.stderr.log"
    started = time.monotonic()
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    duration = round(time.monotonic() - started, 3)
    stdout_text = completed.stdout or ""
    stderr_text = completed.stderr or ""
    stdout_path.write_text(stdout_text, encoding="utf-8")
    stderr_path.write_text(stderr_text, encoding="utf-8")
    result = {
        "command": command,
        "returncode": int(completed.returncode),
        "duration_seconds": duration,
        "stdout_log": str(stdout_path),
        "stderr_log": str(stderr_path),
        "stdout_tail": tail_lines_fn(stdout_text),
        "stderr_tail": tail_lines_fn(stderr_text),
    }
    return result, stdout_text, stderr_text


def with_isolated_active_workspace_pointer(pointer_path: Path):
    class _PointerScope:
        def __enter__(self) -> None:
            self._previous = os.environ.get("WORKFLOW_ACTIVE_WORKSPACE_POINTER")
            os.environ["WORKFLOW_ACTIVE_WORKSPACE_POINTER"] = str(pointer_path)

        def __exit__(self, exc_type, exc, tb) -> None:
            if self._previous is None:
                os.environ.pop("WORKFLOW_ACTIVE_WORKSPACE_POINTER", None)
            else:
                os.environ["WORKFLOW_ACTIVE_WORKSPACE_POINTER"] = self._previous

    return _PointerScope()


def load_active_workspace_pointer(active_workspace_pointer_path: Path) -> tuple[bool, bytes]:
    if active_workspace_pointer_path.exists():
        return True, active_workspace_pointer_path.read_bytes()
    return False, b""


def restore_active_workspace_pointer(active_workspace_pointer_path: Path, existed: bool, content: bytes) -> None:
    active_workspace_pointer_path.parent.mkdir(parents=True, exist_ok=True)
    if existed:
        active_workspace_pointer_path.write_bytes(content)
        return
    if active_workspace_pointer_path.exists():
        active_workspace_pointer_path.unlink()
