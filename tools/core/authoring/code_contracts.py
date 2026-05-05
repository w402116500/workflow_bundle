from __future__ import annotations

from pathlib import Path
from typing import Any


def load_code_evidence_pack(
    config: dict[str, Any],
    workspace_root: Path,
    *,
    material_output_paths,
    read_json,
) -> dict[str, Any]:
    material_paths = material_output_paths(config, workspace_root)
    code_pack_path = material_paths["code_evidence_pack_json"]
    if not code_pack_path.exists():
        return {"metadata": {}, "modules": [], "entries": []}
    return read_json(code_pack_path)


def code_entry_payload(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": entry.get("id", ""),
        "module_key": entry.get("module_key", ""),
        "module_label": entry.get("module_label", ""),
        "side": entry.get("side", ""),
        "language": entry.get("language", ""),
        "source_path": entry.get("source_path", ""),
        "symbol": entry.get("symbol", ""),
        "line_start": entry.get("line_start", 0),
        "line_end": entry.get("line_end", 0),
        "snippet_path": entry.get("snippet_path", ""),
        "screenshot_path": entry.get("screenshot_path", ""),
        "caption": entry.get("caption", ""),
        "selected_reason": entry.get("selected_reason", ""),
    }


def entry_match_text(entry: dict[str, Any]) -> str:
    return " ".join(
        str(entry.get(key, ""))
        for key in ["id", "module_label", "side", "source_path", "symbol", "caption"]
    ).lower()


def select_preferred_entry_count(entries: list[dict[str, Any]], min_required: int, preferred: int) -> int:
    if not entries:
        return 0
    return min(len(entries), max(min_required, preferred))


def select_entries_for_subfunction_coverage(
    entries: list[dict[str, Any]],
    subfunctions: list[dict[str, Any]],
    min_required: int,
    preferred: int,
) -> list[dict[str, Any]]:
    if not entries:
        return []

    target_count = select_preferred_entry_count(entries, min_required, preferred)
    selected: list[dict[str, Any]] = []
    used_ids: set[str] = set()

    def _best_match(entry: dict[str, Any]) -> tuple[int | None, int]:
        if not subfunctions:
            return None, 0
        text = entry_match_text(entry)
        best_index = 0
        best_score = -1
        for index, subfunction in enumerate(subfunctions):
            score = sum(1 for keyword in subfunction.get("keywords", []) if keyword and keyword in text)
            if score > best_score:
                best_index = index
                best_score = score
        return best_index, max(best_score, 0)

    for subfunction in subfunctions:
        keywords = [keyword for keyword in subfunction.get("keywords", []) if keyword]
        if not keywords:
            continue
        ranked: list[tuple[int, int, dict[str, Any]]] = []
        for original_index, entry in enumerate(entries):
            entry_id = entry.get("id", "")
            if entry_id in used_ids:
                continue
            text = entry_match_text(entry)
            score = sum(1 for keyword in keywords if keyword in text)
            if score <= 0:
                continue
            ranked.append((score, original_index, entry))
        if not ranked:
            continue
        ranked.sort(key=lambda item: (-item[0], item[1]))
        chosen = ranked[0][2]
        selected.append(chosen)
        used_ids.add(chosen.get("id", ""))
        if len(selected) >= target_count:
            return selected

    subfunction_loads = [0 for _ in subfunctions]
    for entry in selected:
        best_index, best_score = _best_match(entry)
        if best_index is not None and best_score > 0:
            subfunction_loads[best_index] += 1

    ranked_remaining: list[tuple[int, int, int, dict[str, Any], int | None]] = []
    for original_index, entry in enumerate(entries):
        entry_id = entry.get("id", "")
        if entry_id in used_ids:
            continue
        best_index, best_score = _best_match(entry)
        load = subfunction_loads[best_index] if best_index is not None and best_score > 0 else 10**6
        ranked_remaining.append((best_score, load, original_index, entry, best_index))

    ranked_remaining.sort(key=lambda item: (-item[0], item[1], item[2]))
    for best_score, _, _, entry, best_index in ranked_remaining:
        entry_id = entry.get("id", "")
        if entry_id in used_ids:
            continue
        selected.append(entry)
        used_ids.add(entry_id)
        if best_index is not None and best_score > 0:
            subfunction_loads[best_index] += 1
        if len(selected) >= target_count:
            break
    return selected


def module_subfunction_contracts(module: dict[str, Any], module_index: int) -> list[dict[str, Any]]:
    prefix = f"5.{module_index}"
    subfunctions = module.get("subfunctions", [])
    contracts: list[dict[str, Any]] = []
    for sub_index, subfunction in enumerate(subfunctions, start=1):
        if isinstance(subfunction, dict):
            label = str(subfunction.get("label", f"子功能{sub_index}")).strip()
            keywords = [str(keyword).lower() for keyword in subfunction.get("keywords", [])]
        else:
            label = str(subfunction).strip()
            keywords = []
        contracts.append(
            {
                "label": label,
                "keywords": keywords,
                "section": f"{prefix}.{sub_index} {label}",
                "entries": [],
                "backend_entries": [],
                "frontend_entries": [],
            }
        )
    return contracts


def pick_best_subfunction_index(entry: dict[str, Any], subfunctions: list[dict[str, Any]]) -> int:
    text = entry_match_text(entry)
    best_index = 0
    best_score = -1
    best_load = 10**6
    for index, subfunction in enumerate(subfunctions):
        score = sum(1 for keyword in subfunction.get("keywords", []) if keyword and keyword in text)
        load = len(subfunction.get("entries", []))
        if score > best_score or (score == best_score and load < best_load):
            best_index = index
            best_score = score
            best_load = load
    return best_index


def remove_subfunction_entry(subfunction: dict[str, Any], entry_id: str) -> dict[str, Any] | None:
    removed: dict[str, Any] | None = None
    kept_entries: list[dict[str, Any]] = []
    for entry in subfunction.get("entries", []):
        if removed is None and entry.get("id") == entry_id:
            removed = entry
            continue
        kept_entries.append(entry)
    subfunction["entries"] = kept_entries
    if removed is None:
        return None
    key = "backend_entries" if removed.get("side") == "backend" else "frontend_entries"
    subfunction[key] = [entry for entry in subfunction.get(key, []) if entry.get("id") != entry_id]
    return removed


def rebalance_subfunction_contracts(subfunctions: list[dict[str, Any]]) -> None:
    empty_subfunctions = [subfunction for subfunction in subfunctions if not subfunction.get("entries")]
    for target in empty_subfunctions:
        donor = max(subfunctions, key=lambda item: len(item.get("entries", [])), default=None)
        if donor is None or donor is target or len(donor.get("entries", [])) <= 1:
            break
        moved = remove_subfunction_entry(donor, donor["entries"][-1].get("id", ""))
        if not moved:
            continue
        target["entries"].append(moved)
        key = "backend_entries" if moved.get("side") == "backend" else "frontend_entries"
        target[key].append(moved)


def resolve_chapter5_code_contract(
    project_profile: dict[str, Any],
    code_pack: dict[str, Any],
    *,
    chapter_module_implementation_policy,
) -> dict[str, Any]:
    policy = chapter_module_implementation_policy(project_profile, "05-系统实现.md")
    if not policy:
        return {
            "required_code_evidence": [],
            "code_evidence_to_section_map": [],
            "required_code_screenshot_count": 0,
            "module_implementation_contract": [],
            "validation": {"status": "ok", "issues": []},
        }

    modules = project_profile.get("core_modules", [])
    entries = code_pack.get("entries", [])
    required_code_evidence: list[dict[str, Any]] = []
    code_evidence_to_section_map: list[dict[str, Any]] = []
    module_contracts: list[dict[str, Any]] = []
    issues: list[str] = []
    required_code_screenshot_count = 0

    min_backend = int(policy.get("min_backend_entries_per_module", 1) or 1)
    min_frontend = int(policy.get("min_frontend_entries_per_module", 1) or 1)
    preferred_backend = int(policy.get("preferred_backend_entries_per_module", min_backend) or min_backend)
    preferred_frontend = int(policy.get("preferred_frontend_entries_per_module", min_frontend) or min_frontend)
    require_code_screenshot_section = bool(policy.get("require_code_screenshot_section", False))
    min_screenshots = int(policy.get("min_code_screenshots_per_module", 0) or 0)

    for idx, module in enumerate(modules, start=2):
        module_key = module.get("key", "")
        module_label = module.get("label", module_key)
        parent_section = f"5.{idx} {module_label}模块实现"
        subfunction_contracts = module_subfunction_contracts(module, idx)
        screenshot_section = f"5.{idx}.{len(subfunction_contracts) + 1} 关键代码截图" if require_code_screenshot_section else None

        backend_entries = [entry for entry in entries if entry.get("module_key") == module_key and entry.get("side") == "backend"]
        frontend_entries = [entry for entry in entries if entry.get("module_key") == module_key and entry.get("side") == "frontend"]
        selected_backend = select_entries_for_subfunction_coverage(
            backend_entries,
            subfunction_contracts,
            min_backend,
            preferred_backend,
        )
        selected_frontend = select_entries_for_subfunction_coverage(
            frontend_entries,
            subfunction_contracts,
            min_frontend,
            preferred_frontend,
        )
        screenshot_entries: list[dict[str, Any]] = []
        if require_code_screenshot_section and min_screenshots > 0:
            screenshot_entries = selected_backend[:1] + selected_frontend[:1]
            if len(screenshot_entries) < min_screenshots:
                extra_pool = [entry for entry in backend_entries + frontend_entries if entry not in screenshot_entries]
                screenshot_entries.extend(extra_pool[: max(0, min_screenshots - len(screenshot_entries))])
            screenshot_entries = screenshot_entries[:min_screenshots]

        if len(selected_backend) < min_backend:
            issues.append(f"chapter 5 module {module_label} missing backend code evidence")
        if len(selected_frontend) < min_frontend:
            issues.append(f"chapter 5 module {module_label} missing frontend code evidence")
        if require_code_screenshot_section and len(screenshot_entries) < min_screenshots:
            issues.append(f"chapter 5 module {module_label} missing code screenshots")

        required_code_evidence.extend(
            [
                {
                    "module_key": module_key,
                    "module_label": module_label,
                    "side": "backend",
                    "min_count": min_backend,
                    "section": parent_section,
                },
                {
                    "module_key": module_key,
                    "module_label": module_label,
                    "side": "frontend",
                    "min_count": min_frontend,
                    "section": parent_section,
                },
            ]
        )
        required_code_screenshot_count += min_screenshots if require_code_screenshot_section else 0

        for entry in selected_backend + selected_frontend:
            if subfunction_contracts:
                target_subfunction = subfunction_contracts[pick_best_subfunction_index(entry, subfunction_contracts)]
                target_subfunction["entries"].append(code_entry_payload(entry))
                if entry.get("side") == "backend":
                    target_subfunction["backend_entries"].append(code_entry_payload(entry))
                else:
                    target_subfunction["frontend_entries"].append(code_entry_payload(entry))
        if subfunction_contracts:
            rebalance_subfunction_contracts(subfunction_contracts)

        for subfunction in subfunction_contracts:
            for entry in subfunction.get("entries", []):
                code_evidence_to_section_map.append(
                    {
                        "entry_id": entry.get("id", ""),
                        "module_key": module_key,
                        "module_label": module_label,
                        "target_section": subfunction["section"],
                        "render_as": "implementation-source",
                        "required": True,
                        "side": entry.get("side", ""),
                        "source_path": entry.get("source_path", ""),
                        "screenshot_path": entry.get("screenshot_path", ""),
                        "snippet_path": entry.get("snippet_path", ""),
                        "symbol": entry.get("symbol", ""),
                    }
                )

        if require_code_screenshot_section and screenshot_section:
            for entry in screenshot_entries:
                code_evidence_to_section_map.append(
                    {
                        "entry_id": entry.get("id", ""),
                        "module_key": module_key,
                        "module_label": module_label,
                        "target_section": screenshot_section,
                        "render_as": "code-screenshot",
                        "required": True,
                        "side": entry.get("side", ""),
                        "source_path": entry.get("source_path", ""),
                        "screenshot_path": entry.get("screenshot_path", ""),
                        "snippet_path": entry.get("snippet_path", ""),
                        "symbol": entry.get("symbol", ""),
                    }
                )

        module_contracts.append(
            {
                "module_key": module_key,
                "module_label": module_label,
                "parent_section": parent_section,
                "subfunctions": subfunction_contracts,
                "code_screenshot_section": screenshot_section,
                "backend_entries": [code_entry_payload(entry) for entry in selected_backend],
                "frontend_entries": [code_entry_payload(entry) for entry in selected_frontend],
                "code_screenshots": [code_entry_payload(entry) for entry in screenshot_entries],
            }
        )

    return {
        "required_code_evidence": required_code_evidence,
        "code_evidence_to_section_map": code_evidence_to_section_map,
        "required_code_screenshot_count": required_code_screenshot_count,
        "module_implementation_contract": module_contracts,
        "validation": {
            "status": "ok" if not issues else "warn",
            "issues": issues,
        },
    }
