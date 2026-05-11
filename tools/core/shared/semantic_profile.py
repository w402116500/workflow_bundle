from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


SEMANTIC_PROFILE_SCHEMA_VERSION = 1
DEFAULT_SEMANTIC_PROFILE_JSON = "docs/writing/semantic_profile.json"
DEFAULT_SEMANTIC_PROFILE_MD = "docs/writing/semantic_profile.md"


def normalize_semantic_key(text: Any) -> str:
    raw = str(text or "").strip().strip("/")
    if not raw:
        return ""
    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    key = re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()
    return key


def semantic_lookup_keys(text: Any) -> list[str]:
    raw = str(text or "").strip()
    normalized = normalize_semantic_key(raw)
    candidates = [raw, raw.lower(), normalized, normalized.replace("_", "")]
    if normalized.endswith("ies") and len(normalized) > 3:
        candidates.append(normalized[:-3] + "y")
    if normalized.endswith("s") and normalized not in {"classes"} and len(normalized) > 1:
        candidates.append(normalized[:-1])
    deduped: list[str] = []
    for candidate in candidates:
        if candidate and candidate not in deduped:
            deduped.append(candidate)
    return deduped


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _normalize_text_items(value: Any, *, limit: int = 80) -> list[str]:
    normalized: list[str] = []
    for raw in _as_list(value):
        if isinstance(raw, dict):
            text = str(raw.get("label") or raw.get("name") or raw.get("title") or "").strip()
        else:
            text = str(raw or "").strip()
        if text and text not in normalized:
            normalized.append(text)
        if len(normalized) >= limit:
            break
    return normalized


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def semantics_config(config: dict[str, Any]) -> dict[str, Any]:
    raw = config.get("semantics")
    if isinstance(raw, dict):
        return raw
    legacy = config.get("semantic_profile")
    return legacy if isinstance(legacy, dict) else {}


def semantic_profile_paths(config: dict[str, Any], workspace_root: Path) -> dict[str, Path]:
    semantics = semantics_config(config)
    profile_json = str(semantics.get("profile_json") or semantics.get("path") or DEFAULT_SEMANTIC_PROFILE_JSON)
    profile_md = str(semantics.get("profile_md") or DEFAULT_SEMANTIC_PROFILE_MD)
    json_path = Path(profile_json)
    md_path = Path(profile_md)
    return {
        "profile_json": json_path if json_path.is_absolute() else (workspace_root / json_path).resolve(),
        "profile_md": md_path if md_path.is_absolute() else (workspace_root / md_path).resolve(),
    }


def empty_semantic_profile(*, source_path: Path | None = None, exists: bool = False, error: str = "") -> dict[str, Any]:
    metadata: dict[str, Any] = {
        "schema_version": SEMANTIC_PROFILE_SCHEMA_VERSION,
        "exists": exists,
    }
    if source_path is not None:
        metadata["source_path"] = str(source_path)
    if error:
        metadata["error"] = error
    return {
        "schema_version": SEMANTIC_PROFILE_SCHEMA_VERSION,
        "metadata": metadata,
        "domain": {},
        "entities": {},
        "fields": {},
        "relationships": [],
        "roles": [],
        "modules": [],
        "figures": {},
        "writing": {},
    }


def load_semantic_profile(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    paths = semantic_profile_paths(config, workspace_root)
    profile_path = paths["profile_json"]
    profile = empty_semantic_profile(source_path=profile_path, exists=profile_path.exists())
    if profile_path.exists():
        try:
            loaded = json.loads(profile_path.read_text(encoding="utf-8"))
        except Exception as exc:
            profile["metadata"]["error"] = f"{type(exc).__name__}: {exc}"
            return profile
        if isinstance(loaded, dict):
            profile = _deep_merge(profile, loaded)
        else:
            profile["metadata"]["error"] = "semantic profile root must be a JSON object"
            return profile

    semantics = semantics_config(config)
    inline_profile: dict[str, Any] = {}
    for key in (
        "domain",
        "entities",
        "fields",
        "relationships",
        "roles",
        "modules",
        "figures",
        "writing",
        "aliases",
        "resource_aliases",
        "priorities",
        "preferred_resources",
    ):
        if key in semantics:
            inline_profile[key] = semantics[key]
    overrides = semantics.get("overrides")
    if isinstance(overrides, dict):
        inline_profile = _deep_merge(inline_profile, overrides)
    if inline_profile:
        profile = _deep_merge(profile, inline_profile)

    metadata = _as_dict(profile.get("metadata"))
    metadata["schema_version"] = profile.get("schema_version") or metadata.get("schema_version") or SEMANTIC_PROFILE_SCHEMA_VERSION
    metadata["exists"] = bool(metadata.get("exists") or profile_path.exists() or inline_profile)
    metadata["source_path"] = str(profile_path)
    metadata["profile_md"] = str(paths["profile_md"])
    if "enable_builtin_domain_packs" in semantics:
        metadata["enable_builtin_domain_packs"] = bool(semantics.get("enable_builtin_domain_packs"))
    profile["metadata"] = metadata
    return profile


def semantic_profile_is_configured(profile: dict[str, Any] | None) -> bool:
    if not isinstance(profile, dict):
        return False
    domain = semantic_domain(profile)
    if domain.get("key") or domain.get("label"):
        return True
    return any(profile.get(key) for key in ("entities", "fields", "relationships", "roles", "modules"))


def semantic_profile_review_status(profile: dict[str, Any] | None) -> dict[str, Any]:
    metadata = _as_dict((profile or {}).get("metadata"))
    status = str(metadata.get("review_status") or metadata.get("status") or "").strip()
    if status not in {"pending_review", "reviewed", "accepted", "manual"}:
        status = ""
    return {
        "status": status,
        "review_required": status == "pending_review" or bool(metadata.get("review_required")),
        "reason": str(metadata.get("review_reason") or "").strip(),
        "source": str(metadata.get("source") or "").strip(),
    }


def semantic_builtin_domain_packs_enabled(config: dict[str, Any] | None = None, profile: dict[str, Any] | None = None) -> bool:
    if isinstance(config, dict):
        semantics = semantics_config(config)
        if "enable_builtin_domain_packs" in semantics:
            return bool(semantics.get("enable_builtin_domain_packs"))
    if isinstance(profile, dict):
        metadata = _as_dict(profile.get("metadata"))
        if "enable_builtin_domain_packs" in metadata:
            return bool(metadata.get("enable_builtin_domain_packs"))
    return False


def semantic_builtin_domain_pack_warning(config: dict[str, Any] | None = None, profile: dict[str, Any] | None = None) -> dict[str, str]:
    if not semantic_builtin_domain_packs_enabled(config, profile):
        return {}
    return {
        "kind": "builtin-domain-packs-enabled",
        "severity": "warning",
        "message": (
            "semantics.enable_builtin_domain_packs=true enables legacy health-record/traceability compatibility packs. "
            "Use this only for explicit historical workspaces or fixtures; new ordinary-system semantics should live in "
            "docs/writing/semantic_profile.json."
        ),
    }


def semantic_domain(profile: dict[str, Any] | None) -> dict[str, str]:
    domain = _as_dict((profile or {}).get("domain"))
    if not domain and isinstance((profile or {}).get("domain"), str):
        raw = str((profile or {}).get("domain") or "").strip()
        domain = {"key": normalize_semantic_key(raw), "label": raw}
    return {
        "key": str(domain.get("key") or "").strip(),
        "label": str(domain.get("label") or domain.get("name") or "").strip(),
        "base_profile": str(domain.get("base_profile") or domain.get("asset_profile") or "").strip(),
    }


def _entity_items(profile: dict[str, Any] | None) -> list[tuple[str, dict[str, Any]]]:
    entities = (profile or {}).get("entities") or (profile or {}).get("resources")
    items: list[tuple[str, dict[str, Any]]] = []
    if isinstance(entities, dict):
        for key, value in entities.items():
            if isinstance(value, dict):
                record = dict(value)
            elif isinstance(value, str):
                record = {"label": value}
            else:
                record = {}
            record.setdefault("key", key)
            items.append((str(key), record))
    elif isinstance(entities, list):
        for value in entities:
            if not isinstance(value, dict):
                continue
            key = str(value.get("key") or value.get("id") or value.get("name") or "").strip()
            if key:
                items.append((key, dict(value)))
    return items


def semantic_resource_alias(profile: dict[str, Any] | None, raw_key: Any) -> str:
    if not isinstance(profile, dict):
        return ""
    alias_maps = [
        _as_dict(profile.get("resource_aliases")),
        _as_dict(_as_dict(profile.get("aliases")).get("resources")),
    ]
    for lookup in semantic_lookup_keys(raw_key):
        for alias_map in alias_maps:
            if lookup in alias_map:
                return normalize_semantic_key(alias_map[lookup])
    for key, record in _entity_items(profile):
        aliases = _as_list(record.get("aliases")) + _as_list(record.get("alias"))
        alias_keys = set()
        for alias in aliases:
            alias_keys.update(semantic_lookup_keys(alias))
        if any(lookup in alias_keys for lookup in semantic_lookup_keys(raw_key)):
            return normalize_semantic_key(record.get("key") or key)
    return ""


def _entity_record(profile: dict[str, Any] | None, raw_key: Any) -> tuple[str, dict[str, Any]]:
    if not isinstance(profile, dict):
        return "", {}
    canonical = semantic_resource_alias(profile, raw_key) or normalize_semantic_key(raw_key)
    lookups = set(semantic_lookup_keys(raw_key) + semantic_lookup_keys(canonical))
    for key, record in _entity_items(profile):
        entity_key = str(record.get("key") or key).strip()
        entity_lookups = set(semantic_lookup_keys(key) + semantic_lookup_keys(entity_key))
        if lookups & entity_lookups:
            return normalize_semantic_key(entity_key or key), record
    return canonical, {}


def semantic_entity_label(profile: dict[str, Any] | None, raw_key: Any, fallback: str = "") -> str:
    _, record = _entity_record(profile, raw_key)
    label = str(record.get("label") or record.get("title") or record.get("name_cn") or "").strip()
    if label:
        return label
    labels = _as_dict(_as_dict((profile or {}).get("labels")).get("entities"))
    for lookup in semantic_lookup_keys(raw_key):
        if lookup in labels:
            return str(labels[lookup]).strip()
    return fallback


def semantic_entity_functions(profile: dict[str, Any] | None, raw_key: Any) -> list[str]:
    _, record = _entity_record(profile, raw_key)
    return _normalize_text_items(
        record.get("functions") or record.get("subfunctions") or record.get("actions") or record.get("use_cases"),
        limit=40,
    )


def semantic_entity_columns(profile: dict[str, Any] | None, raw_key: Any) -> list[dict[str, Any]]:
    _, record = _entity_record(profile, raw_key)
    raw_columns = record.get("columns") or record.get("fields") or []
    columns: list[dict[str, Any]] = []
    if isinstance(raw_columns, dict):
        iterable = [{"name": key, **(_as_dict(value) if isinstance(value, dict) else {"label": value})} for key, value in raw_columns.items()]
    else:
        iterable = _as_list(raw_columns)
    for raw in iterable:
        if isinstance(raw, dict):
            name = str(raw.get("name") or raw.get("key") or raw.get("id") or "").strip()
            label = str(raw.get("label") or raw.get("title") or "").strip()
            is_primary = bool(raw.get("is_primary") or raw.get("primary") or raw.get("pk"))
        else:
            name = str(raw or "").strip()
            label = ""
            is_primary = False
        if name or label:
            columns.append({"name": name or label, "label": label, "is_primary": is_primary})
    return columns


def semantic_field_label(profile: dict[str, Any] | None, raw_key: Any, fallback: str = "", *, entity: Any = "") -> str:
    if not isinstance(profile, dict):
        return fallback
    field_maps = [_as_dict(profile.get("fields")), _as_dict(_as_dict(profile.get("labels")).get("fields"))]
    lookup_candidates = semantic_lookup_keys(raw_key)
    if entity:
        lookup_candidates = [f"{normalize_semantic_key(entity)}.{lookup}" for lookup in lookup_candidates] + lookup_candidates
    for field_map in field_maps:
        for lookup in lookup_candidates:
            value = field_map.get(lookup)
            if isinstance(value, dict):
                label = str(value.get("label") or value.get("title") or "").strip()
            else:
                label = str(value or "").strip()
            if label:
                return label
    for column in semantic_entity_columns(profile, entity):
        name = str(column.get("name") or "").strip()
        if any(lookup in semantic_lookup_keys(name) for lookup in semantic_lookup_keys(raw_key)):
            return str(column.get("label") or "").strip() or fallback
    return fallback


def semantic_resource_priority(profile: dict[str, Any] | None, raw_key: Any, default: int = 10_000) -> int:
    priorities = _as_dict((profile or {}).get("priorities"))
    for lookup in semantic_lookup_keys(raw_key):
        value = priorities.get(lookup)
        if value is not None:
            try:
                return int(value)
            except Exception:
                return default
    _, record = _entity_record(profile, raw_key)
    if "priority" in record:
        try:
            return int(record.get("priority"))
        except Exception:
            return default
    return default


def semantic_preferred_resources(profile: dict[str, Any] | None) -> list[str]:
    raw_items = (
        (profile or {}).get("preferred_resources")
        or _as_dict((profile or {}).get("er")).get("preferred_resources")
        or _as_dict(_as_dict((profile or {}).get("figures")).get("er")).get("preferred_resources")
    )
    return [normalize_semantic_key(item) for item in _normalize_text_items(raw_items, limit=40)]


def semantic_entity_keys(profile: dict[str, Any] | None) -> list[str]:
    keys: list[str] = []
    for key, record in _entity_items(profile):
        normalized = normalize_semantic_key(record.get("key") or key)
        if normalized and normalized not in keys:
            keys.append(normalized)
    return keys


def semantic_relationship_label(
    profile: dict[str, Any] | None,
    target_label: str,
    current_label: str,
    *,
    target_key: str = "",
    current_key: str = "",
    fallback: str = "",
) -> str:
    relationships = (profile or {}).get("relationships")
    if isinstance(relationships, dict):
        pair_keys = [
            f"{target_key}->{current_key}",
            f"{target_label}->{current_label}",
            f"{normalize_semantic_key(target_key)}->{normalize_semantic_key(current_key)}",
        ]
        for key in pair_keys:
            label = str(relationships.get(key) or "").strip()
            if label:
                return label
    for item in _as_list(relationships):
        if not isinstance(item, dict):
            continue
        from_key = str(item.get("from") or item.get("source") or item.get("parent") or "").strip()
        to_key = str(item.get("to") or item.get("target") or item.get("child") or "").strip()
        label = str(item.get("label") or item.get("name") or "").strip()
        if not label:
            continue
        from_matches = {from_key, normalize_semantic_key(from_key)} & {
            target_label,
            target_key,
            normalize_semantic_key(target_label),
            normalize_semantic_key(target_key),
        }
        to_matches = {to_key, normalize_semantic_key(to_key)} & {
            current_label,
            current_key,
            normalize_semantic_key(current_label),
            normalize_semantic_key(current_key),
        }
        if from_matches and to_matches:
            return label
    return fallback


def semantic_forbidden_terms(profile: dict[str, Any] | None) -> list[str]:
    raw_terms = (
        (profile or {}).get("forbidden_terms")
        or _as_dict((profile or {}).get("figures")).get("forbidden_terms")
        or _as_dict((profile or {}).get("ai_figures")).get("forbidden_terms")
        or _as_dict((profile or {}).get("image_generation")).get("forbidden_terms")
    )
    return _normalize_text_items(raw_terms, limit=80)


def semantic_roles(profile: dict[str, Any] | None) -> list[str]:
    return _normalize_text_items((profile or {}).get("roles") or _as_dict((profile or {}).get("writing")).get("roles"), limit=30)


def semantic_modules(profile: dict[str, Any] | None) -> list[dict[str, Any]]:
    raw_modules = (profile or {}).get("modules") or _as_dict((profile or {}).get("writing")).get("modules")
    modules: list[dict[str, Any]] = []
    for item in _as_list(raw_modules):
        if isinstance(item, dict):
            modules.append(dict(item))
        elif str(item or "").strip():
            label = str(item).strip()
            modules.append({"key": normalize_semantic_key(label), "label": label, "sections": []})
    return modules


def semantic_core_flows(profile: dict[str, Any] | None) -> list[str]:
    return _normalize_text_items((profile or {}).get("core_flows") or _as_dict((profile or {}).get("writing")).get("core_flows"), limit=12)
