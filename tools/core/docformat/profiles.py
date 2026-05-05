from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any, Mapping


DEFAULT_DOCUMENT_FORMAT_PROFILE = "legacy"
DOCUMENT_FORMAT_PROFILES_PATH = Path(__file__).resolve().parents[3] / "workflow" / "configs" / "document-format-profiles.json"
DOCUMENT_FORMAT_PROFILE_PACKS_DIR = DOCUMENT_FORMAT_PROFILES_PATH.parent / "document-format-profiles"


def load_document_format_profiles() -> dict[str, dict[str, Any]]:
    with DOCUMENT_FORMAT_PROFILES_PATH.open("r", encoding="utf-8") as handle:
        profiles = json.load(handle)
    if DOCUMENT_FORMAT_PROFILE_PACKS_DIR.exists():
        for pack_path in sorted(DOCUMENT_FORMAT_PROFILE_PACKS_DIR.glob("*.json")):
            with pack_path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
            if isinstance(payload, dict):
                profiles.update(payload)
    return profiles


def deep_merge_dict(base: dict[str, Any], override: Mapping[str, Any] | None) -> dict[str, Any]:
    if not override:
        return deepcopy(base)
    result = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(result.get(key), dict):
            result[key] = deep_merge_dict(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def resolve_document_format_profile(config: Mapping[str, Any] | None, profiles: Mapping[str, dict[str, Any]]) -> dict[str, Any]:
    raw = dict((config or {}).get("document_format") or {})
    profile_name = str(raw.get("profile") or DEFAULT_DOCUMENT_FORMAT_PROFILE).strip() or DEFAULT_DOCUMENT_FORMAT_PROFILE
    base = profiles.get(profile_name, profiles[DEFAULT_DOCUMENT_FORMAT_PROFILE])
    overrides = {key: value for key, value in raw.items() if key != "profile"}
    resolved = deep_merge_dict(base, overrides)
    resolved["profile"] = base.get("profile", profile_name)
    return resolved
