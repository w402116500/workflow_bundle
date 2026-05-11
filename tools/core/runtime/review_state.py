from __future__ import annotations

from pathlib import Path
from typing import Any


VALID_REVIEW_TYPES = {
    "intake_pending_review",
    "project_profile_pending_review",
    "outline_pending_review",
    "chapter_review_required",
    "figure_review_required",
    "final_delivery_pending_review",
}


def empty_review_state() -> dict[str, Any]:
    return {
        "active": False,
        "review_type": "",
        "reason": "",
        "requested_by_command": "",
        "requested_at": "",
        "reviewed_at": "",
        "review_notes": "",
        "context": {},
        "status": "clear",
    }


def normalize_review_state(raw: dict[str, Any] | None) -> dict[str, Any]:
    state = empty_review_state()
    if not isinstance(raw, dict):
        return state
    state.update(
        {
            "active": bool(raw.get("active")),
            "review_type": str(raw.get("review_type") or "").strip(),
            "reason": str(raw.get("reason") or "").strip(),
            "requested_by_command": str(raw.get("requested_by_command") or "").strip(),
            "requested_at": str(raw.get("requested_at") or "").strip(),
            "reviewed_at": str(raw.get("reviewed_at") or "").strip(),
            "review_notes": str(raw.get("review_notes") or "").strip(),
            "context": raw.get("context") if isinstance(raw.get("context"), dict) else {},
        }
    )
    if state["active"] and state["review_type"] in VALID_REVIEW_TYPES:
        state["status"] = "pending"
        return state
    return empty_review_state() | {
        "reviewed_at": state["reviewed_at"],
        "review_notes": state["review_notes"],
    }


def load_review_state(review_state_path: Path, *, read_optional_json) -> dict[str, Any]:
    return normalize_review_state(read_optional_json(review_state_path))


def request_review_state(
    review_state_path: Path,
    *,
    review_type: str,
    reason: str,
    requested_by_command: str,
    now_iso_fn,
    write_json,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    review_type = str(review_type or "").strip()
    if review_type not in VALID_REVIEW_TYPES:
        raise ValueError(f"unsupported review_type: {review_type}")
    state = {
        "active": True,
        "review_type": review_type,
        "reason": str(reason or "").strip(),
        "requested_by_command": str(requested_by_command or "").strip(),
        "requested_at": now_iso_fn(),
        "reviewed_at": "",
        "review_notes": "",
        "context": dict(context or {}),
        "status": "pending",
    }
    write_json(review_state_path, state)
    return state


def clear_review_state(
    review_state_path: Path,
    *,
    now_iso_fn,
    write_json,
    review_notes: str = "",
) -> dict[str, Any]:
    state = {
        "active": False,
        "review_type": "",
        "reason": "",
        "requested_by_command": "",
        "requested_at": "",
        "reviewed_at": now_iso_fn(),
        "review_notes": str(review_notes or "").strip(),
        "context": {},
        "status": "clear",
    }
    write_json(review_state_path, state)
    return state


def review_state_matches(
    state: dict[str, Any] | None,
    *,
    review_type: str,
    context_filters: dict[str, Any] | None = None,
) -> bool:
    normalized = normalize_review_state(state)
    if normalized.get("status") != "pending":
        return False
    if str(normalized.get("review_type") or "").strip() != str(review_type or "").strip():
        return False
    context_filters = dict(context_filters or {})
    if not context_filters:
        return True
    context = normalized.get("context") if isinstance(normalized.get("context"), dict) else {}
    for key, expected in context_filters.items():
        if context.get(key) != expected:
            return False
    return True
