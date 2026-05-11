from __future__ import annotations

from pathlib import Path
from typing import Any


def require(condition: bool, message: str, *, failure_cls) -> None:
    if not condition:
        raise failure_cls(message)


def assert_contains(text: str, expected: str, label: str) -> dict[str, Any]:
    ok = expected in text
    return {
        "label": label,
        "ok": ok,
        "expected": expected,
    }


def record_assertion(stage: dict[str, Any], label: str, ok: bool, actual: Any, failure_message: str, *, require_fn) -> None:
    assertion = {"label": label, "ok": ok, "actual": actual}
    stage["assertions"].append(assertion)
    require_fn(assertion["ok"], failure_message)


def record_path_exists_assertion(stage: dict[str, Any], label: str, path: Path, failure_message: str, *, require_fn) -> None:
    assertion = {"label": label, "ok": path.exists(), "path": str(path)}
    stage["assertions"].append(assertion)
    require_fn(assertion["ok"], failure_message)
