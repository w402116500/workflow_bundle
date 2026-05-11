from __future__ import annotations

from pathlib import Path
from typing import Any


def chapter5_page_screenshot_blocking_entries(
    config: dict[str, Any],
    workspace_root: Path,
    writing_paths: dict[str, Path],
    *,
    read_json,
    read_text_safe,
    resolve_workspace_member_fn,
    markdown_section_ranges_fn,
    chapter_markdown_image_entries_fn,
    is_chapter5_page_screenshot_ref_fn,
    same_file_or_bytes_fn,
) -> list[dict[str, str]]:
    packet_json_path = writing_paths["chapter_packets_dir"] / "05-系统实现.json"
    chapter_path = workspace_root / (config.get("build", {}) or {}).get("input_dir", "polished_v3") / "05-系统实现.md"
    if not packet_json_path.exists() or not chapter_path.exists():
        return []

    packet_payload = read_json(packet_json_path)
    required_items = [
        item
        for item in packet_payload.get("asset_to_section_map", [])
        if item.get("asset_type") == "figures" and item.get("required") and str(item.get("workspace_image_path") or "").strip()
    ]
    if not required_items:
        return []

    build = config.get("build", {}) or {}
    diagram_dir = resolve_workspace_member_fn(workspace_root, build.get("diagram_dir"), "docs/images")
    output_dir = resolve_workspace_member_fn(workspace_root, build.get("output_dir"), "word_output")
    processed_image_dir = resolve_workspace_member_fn(output_dir, build.get("processed_image_dir"), "processed_images")
    chapter_text = read_text_safe(chapter_path)
    section_ranges = markdown_section_ranges_fn(chapter_text)
    image_entries = chapter_markdown_image_entries_fn(
        chapter_path,
        chapter_text,
        workspace_root,
        diagram_dir,
        output_dir,
        processed_image_dir,
    )
    page_image_entries = [entry for entry in image_entries if is_chapter5_page_screenshot_ref_fn(str(entry.get("rel_path") or ""))]

    entries_by_section: dict[str, list[dict[str, Any]]] = {}
    for entry in page_image_entries:
        line_no = int(entry.get("line_no", 0) or 0)
        matched_section = ""
        matched_start_line = -1
        for section, (start_line, end_line) in section_ranges.items():
            if start_line <= line_no <= end_line:
                if start_line >= matched_start_line:
                    matched_section = section
                    matched_start_line = start_line
        if matched_section:
            entries_by_section.setdefault(matched_section, []).append(entry)

    expected_by_section: dict[str, list[dict[str, Any]]] = {}
    expected_path_to_section: dict[str, str] = {}
    for item in required_items:
        section = str(item.get("target_section") or "").strip()
        workspace_image_path = str(item.get("workspace_image_path") or "").strip()
        if not section or not workspace_image_path:
            continue
        expected_entry = {
            "title": str(item.get("title") or "").strip(),
            "workspace_image_path": workspace_image_path,
            "expected_path": str((workspace_root / workspace_image_path).resolve()),
        }
        expected_by_section.setdefault(section, []).append(expected_entry)
        expected_path_to_section[expected_entry["expected_path"]] = section

    blocking_entries: list[dict[str, str]] = []

    for section, expected_entries in expected_by_section.items():
        section_images = entries_by_section.get(section, [])
        if section not in section_ranges:
            blocking_entries.append(
                {
                    "chapter": "05-系统实现.md",
                    "section": section,
                    "issue_type": "missing-section-heading",
                    "title": "",
                    "expected_path": "",
                    "actual_path": "",
                    "message": f"required page screenshot section heading not found: {section}",
                }
            )
            continue

        used_image_indexes: set[int] = set()
        for expected in expected_entries:
            matched_index = -1
            expected_path = Path(expected["expected_path"])
            for idx, image in enumerate(section_images):
                if idx in used_image_indexes:
                    continue
                resolved_path = str(image.get("resolved_path") or "").strip()
                if not resolved_path:
                    continue
                if same_file_or_bytes_fn(Path(resolved_path), expected_path):
                    matched_index = idx
                    break
            if matched_index >= 0:
                used_image_indexes.add(matched_index)
            else:
                blocking_entries.append(
                    {
                        "chapter": "05-系统实现.md",
                        "section": section,
                        "issue_type": "missing-required-page-screenshot",
                        "title": str(expected.get("title") or ""),
                        "expected_path": str(expected.get("workspace_image_path") or ""),
                        "actual_path": "",
                        "message": f"required page screenshot missing in section {section}: {expected.get('workspace_image_path', '')}",
                    }
                )

        for image in section_images:
            resolved_path = str(image.get("resolved_path") or "").strip()
            rel_path = str(image.get("rel_path") or "").strip()
            alt = str(image.get("alt") or "").strip()
            if not resolved_path:
                continue
            matched_expected_path = ""
            matched_expected_section = ""
            for expected_path, expected_section in expected_path_to_section.items():
                if same_file_or_bytes_fn(Path(resolved_path), Path(expected_path)):
                    matched_expected_path = expected_path
                    matched_expected_section = expected_section
                    break
            if matched_expected_section and matched_expected_section != section:
                blocking_entries.append(
                    {
                        "chapter": "05-系统实现.md",
                        "section": section,
                        "issue_type": "cross-section-page-screenshot",
                        "title": alt,
                        "expected_path": str(Path(matched_expected_path).relative_to(workspace_root)) if matched_expected_path else "",
                        "actual_path": rel_path,
                        "message": f"page screenshot {rel_path} is assigned to {matched_expected_section} but is used in {section}",
                    }
                )
            elif (
                not matched_expected_section
                and ("representative" in rel_path.lower() or "代表性页面截图" in alt)
            ):
                blocking_entries.append(
                    {
                        "chapter": "05-系统实现.md",
                        "section": section,
                        "issue_type": "stale-representative-page-screenshot",
                        "title": alt,
                        "expected_path": "",
                        "actual_path": rel_path,
                        "message": f"stale representative page screenshot remains in {section}: {rel_path}",
                    }
                )

    return blocking_entries
