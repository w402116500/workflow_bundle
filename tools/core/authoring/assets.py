from __future__ import annotations

import re
from typing import Any


def packet_slug(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower() or "asset"


def flatten_material_assets(
    material_pack: dict[str, Any],
    section_names: list[str],
    *,
    asset_bucket_order: list[str],
) -> list[dict[str, Any]]:
    assets: list[dict[str, Any]] = []
    seen: set[str] = set()
    for section_name in section_names:
        section = material_pack.get("sections", {}).get(section_name, {})
        for bucket in asset_bucket_order:
            for asset in section.get("assets", {}).get(bucket, []):
                asset_id = asset.get("id") or f"{bucket}-{packet_slug(asset.get('title', 'asset'))}"
                if asset_id in seen:
                    continue
                seen.add(asset_id)
                assets.append(dict(asset))
    return assets


def asset_matches_requirement(asset: dict[str, Any], requirement: dict[str, Any], chapter: str) -> bool:
    if asset.get("asset_type") != requirement.get("asset_type"):
        return False
    if requirement.get("kind") and asset.get("kind") != requirement["kind"]:
        return False
    chapters = asset.get("chapter_candidates") or []
    if chapters and chapter not in chapters:
        return False
    return True


def section_number_prefix(section: str) -> str:
    match = re.match(r"^(\d+(?:\.\d+)*)", str(section or "").strip())
    return match.group(1) if match else ""


def asset_section_match_score(asset: dict[str, Any], requirement: dict[str, Any]) -> int:
    target_section = str(requirement.get("section", "")).strip()
    if not target_section:
        return 0
    candidates = [str(item).strip() for item in asset.get("section_candidates") or [] if str(item).strip()]
    if target_section in candidates:
        return 3
    target_prefix = section_number_prefix(target_section)
    if target_prefix:
        for candidate in candidates:
            candidate_prefix = section_number_prefix(candidate)
            if candidate_prefix and (candidate_prefix.startswith(target_prefix) or target_prefix.startswith(candidate_prefix)):
                return 2
    return 0


def asset_selection_sort_key(asset: dict[str, Any], requirement: dict[str, Any] | None = None) -> tuple[int, int, int, str]:
    section_score = asset_section_match_score(asset, requirement or {})
    auto_select_score = 1 if asset.get("auto_select", True) else 0
    selection_score = int(asset.get("selection_score", 0) or 0)
    title = str(asset.get("title", "") or "")
    return (-section_score, -auto_select_score, -selection_score, title)


def pick_ranked_asset(
    matches: list[dict[str, Any]],
    requirement: dict[str, Any],
    selected_ids: set[str],
    used_groups: set[str] | None = None,
) -> dict[str, Any] | None:
    remaining_matches = [
        asset
        for asset in sorted(matches, key=lambda item: asset_selection_sort_key(item, requirement))
        if not asset.get("id") or asset.get("id") not in selected_ids
    ]
    if not remaining_matches:
        return None
    if used_groups is None:
        return remaining_matches[0]
    for asset in remaining_matches:
        group = str(asset.get("selection_group", "") or "")
        if group and group in used_groups:
            continue
        return asset
    return remaining_matches[0]


def placeholder_asset(chapter: str, requirement: dict[str, Any], index: int = 0) -> dict[str, Any]:
    title = requirement.get("title", "待补资产")
    asset_type = requirement.get("asset_type", "figures")
    placeholder_text = ""
    if asset_type == "figures":
        placeholder_text = f"（配图占位，终稿插入{title}）"
    elif asset_type == "tables":
        placeholder_text = f"{title}\n\n| 待补 | 说明 |\n|---|---|\n| 待补 | 根据资产抽取结果补齐 |"
    elif asset_type == "appendix_items":
        placeholder_text = title
    return {
        "id": f"placeholder-{packet_slug(chapter)}-{packet_slug(title)}-{index + 1}",
        "asset_type": asset_type,
        "kind": requirement.get("kind", ""),
        "title": title,
        "source_path": "",
        "chapter_candidates": [chapter],
        "section_candidates": [requirement.get("section", "")] if requirement.get("section") else [],
        "evidence_level": "placeholder",
        "note": requirement.get("note", ""),
        "table_headers": [],
        "table_rows": [],
        "appendix_lines": [],
        "placeholder_text": placeholder_text,
    }


def needs_literal_output_marker(requirement: dict[str, Any]) -> bool:
    title = str(requirement.get("title", "")).strip()
    if not title:
        return False
    if requirement.get("asset_type") == "figures" and requirement.get("kind") == "test-screenshot":
        return False
    if int(requirement.get("min_count", 1) or 1) > 1 and any(token in title for token in ["至少插入", "至少引用", "at least"]):
        return False
    return True


def resolve_chapter_assets(
    material_pack: dict[str, Any],
    project_profile: dict[str, Any],
    chapter: str,
    *,
    asset_bucket_order: list[str],
    chapter_material_sections,
    chapter_required_assets,
    chapter_preferred_assets,
    chapter_required_appendix_items,
    chapter_placeholder_policy,
    chapter5_test_screenshot_workspace_relpath,
) -> dict[str, Any]:
    section_names = chapter_material_sections(project_profile, chapter)
    available_assets = flatten_material_assets(material_pack, section_names, asset_bucket_order=asset_bucket_order)
    required = chapter_required_assets(project_profile, chapter)
    preferred = chapter_preferred_assets(project_profile, chapter)

    selected_assets: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    asset_to_section_map: list[dict[str, Any]] = []
    required_output_markers: list[str] = []
    table_specs: list[dict[str, Any]] = []
    appendix_titles: list[str] = []
    issues: list[str] = []

    def add_asset(asset: dict[str, Any], requirement: dict[str, Any], required_flag: bool) -> None:
        selected_asset = dict(asset)
        workspace_image_path = chapter5_test_screenshot_workspace_relpath(selected_asset)
        if workspace_image_path:
            selected_asset["workspace_image_path"] = workspace_image_path
        asset_id = selected_asset.get("id", "")
        if asset_id and asset_id not in selected_ids:
            selected_assets.append(selected_asset)
            selected_ids.add(asset_id)
        asset_to_section_map.append(
            {
                "asset_id": selected_asset.get("id", ""),
                "asset_type": selected_asset.get("asset_type", ""),
                "title": selected_asset.get("title", ""),
                "source_path": selected_asset.get("source_path", ""),
                "workspace_image_path": selected_asset.get("workspace_image_path", ""),
                "selection_group": selected_asset.get("selection_group", ""),
                "target_section": requirement.get("section", ""),
                "required": required_flag,
                "evidence_level": selected_asset.get("evidence_level", "unknown"),
            }
        )
        if selected_asset.get("asset_type") == "tables":
            table_specs.append(
                {
                    "title": selected_asset.get("title", ""),
                    "kind": selected_asset.get("kind", ""),
                    "headers": selected_asset.get("table_headers", []),
                    "rows": selected_asset.get("table_rows", []),
                    "source_path": selected_asset.get("source_path", ""),
                    "placeholder_text": selected_asset.get("placeholder_text", ""),
                }
            )
        if selected_asset.get("asset_type") == "appendix_items":
            appendix_titles.append(selected_asset.get("title", ""))

    for requirement in required:
        matches = [asset for asset in available_assets if asset_matches_requirement(asset, requirement, chapter)]
        count = max(1, int(requirement.get("min_count", 1)))
        if needs_literal_output_marker(requirement):
            required_output_markers.append(requirement.get("marker", requirement.get("title", "")))
        used_groups: set[str] = set()
        for idx in range(count):
            asset = pick_ranked_asset(matches, requirement, selected_ids, used_groups)
            if asset is not None:
                group = str(asset.get("selection_group", "") or "")
                if group:
                    used_groups.add(group)
            else:
                asset = placeholder_asset(chapter, requirement, idx)
                issues.append(f"missing required asset: {requirement.get('title', '')}")
            add_asset(asset, requirement, True)

    for requirement in preferred:
        matches = [asset for asset in available_assets if asset_matches_requirement(asset, requirement, chapter)]
        count = max(1, int(requirement.get("min_count", 1)))
        used_groups: set[str] = set()
        for _ in range(count):
            match = pick_ranked_asset(matches, requirement, selected_ids, used_groups)
            if match is None:
                break
            group = str(match.get("selection_group", "") or "")
            if group:
                used_groups.add(group)
            add_asset(match, requirement, False)

    auto_add_enabled = chapter not in {"05-系统实现.md", "06-系统测试.md"}
    for asset in sorted(available_assets, key=asset_selection_sort_key):
        chapters = asset.get("chapter_candidates") or []
        if chapters and chapter not in chapters:
            continue
        asset_id = asset.get("id", "")
        if asset_id in selected_ids:
            continue
        if not auto_add_enabled:
            continue
        auto_asset_types = {"figures", "code_artifacts", "test_artifacts"}
        if chapter == "05-系统实现.md":
            auto_asset_types = {"figures", "test_artifacts"}
        if asset.get("asset_type") in auto_asset_types:
            selected_assets.append(asset)
            selected_ids.add(asset_id)

    asset_counts = {bucket: 0 for bucket in asset_bucket_order}
    for asset in selected_assets:
        bucket = asset.get("asset_type")
        if bucket in asset_counts:
            asset_counts[bucket] += 1

    appendix_contract = {
        "required_titles": chapter_required_appendix_items(project_profile, chapter),
        "selected_titles": appendix_titles,
        "placeholder_policy": chapter_placeholder_policy(project_profile, chapter),
    }
    return {
        "chapter_assets": selected_assets,
        "asset_to_section_map": asset_to_section_map,
        "required_output_markers": [marker for marker in required_output_markers if marker],
        "table_specs": table_specs,
        "appendix_contract": appendix_contract,
        "validation": {
            "status": "ok" if not issues else "warn",
            "issues": issues,
            "asset_counts": asset_counts,
        },
    }
