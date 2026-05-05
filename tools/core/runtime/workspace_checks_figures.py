from __future__ import annotations

from pathlib import Path
from typing import Any


def chapter_has_required_figure_reference(
    chapter_path: Path,
    chapter_text: str,
    figure_no: str,
    expected_source_path: Path,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
    *,
    chapter_markdown_image_entries_fn,
    extract_figure_no_fn,
    figure_marker_re,
    figure_placeholder_re,
    parse_figure_nos_fn,
    same_file_fn,
) -> tuple[bool, str, str, str]:
    lines = chapter_text.splitlines()
    image_entries = chapter_markdown_image_entries_fn(
        chapter_path,
        chapter_text,
        workspace_root,
        diagram_dir,
        output_dir,
        processed_image_dir,
    )
    valid_reference_kind = ""
    mismatched_reference_path = ""
    mismatched_reference_kind = ""

    for raw_line in lines:
        line = raw_line.strip()
        marker = figure_marker_re.match(line) or figure_placeholder_re.match(line)
        if marker and figure_no in parse_figure_nos_fn(marker.group("figs")):
            if not valid_reference_kind:
                valid_reference_kind = "marker"
            continue

    for image in image_entries:
        match_kind = ""
        rel_path = str(image.get("rel_path") or "").strip()
        alt = str(image.get("alt") or "").strip()
        line_index = max(0, int(image.get("line_no", 1) or 1) - 1)
        if extract_figure_no_fn(alt) == figure_no:
            match_kind = "markdown-image-alt"

        if not match_kind:
            for back_index in range(line_index - 1, -1, -1):
                previous = lines[back_index].strip()
                if not previous:
                    continue
                if extract_figure_no_fn(previous) == figure_no:
                    match_kind = "markdown-image-after-caption"
                break

        if not match_kind:
            continue

        resolved_path = str(image.get("resolved_path") or "").strip()
        resolved = Path(resolved_path) if resolved_path else None
        if resolved is None:
            mismatched_reference_path = rel_path
            mismatched_reference_kind = f"{match_kind}-unresolved"
            continue

        if same_file_fn(resolved, expected_source_path):
            if not valid_reference_kind:
                valid_reference_kind = match_kind
            continue

        mismatched_reference_path = str(resolved)
        mismatched_reference_kind = match_kind

    if mismatched_reference_path:
        return False, valid_reference_kind, mismatched_reference_path, mismatched_reference_kind
    return bool(valid_reference_kind), valid_reference_kind, "", ""


def figure_integration_blocking_entries(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    writing_paths: dict[str, Path],
    *,
    read_json,
    resolve_workspace_member_fn,
    resolved_figure_map_fn,
    chapter_has_required_figure_reference_fn,
) -> list[dict[str, str]]:
    project_profile_path = writing_paths["project_profile_json"]
    if not project_profile_path.exists():
        return []

    project_profile = read_json(project_profile_path)
    chapter_profile = project_profile.get("chapter_profile", {})
    build = config.get("build", {}) or {}
    input_dir = workspace_root / build.get("input_dir", "polished_v3")
    diagram_dir = resolve_workspace_member_fn(workspace_root, build.get("diagram_dir"), "docs/images")
    output_dir = resolve_workspace_member_fn(workspace_root, build.get("output_dir"), "word_output")
    processed_image_dir = resolve_workspace_member_fn(
        output_dir,
        build.get("processed_image_dir"),
        "processed_images",
    )
    raw_figure_map = config.get("figure_map") or {}
    final_figure_map = resolved_figure_map_fn(config, manifest, workspace_root)

    blocking_entries: list[dict[str, str]] = []

    for chapter_name, chapter_info in chapter_profile.items():
        required_assets = chapter_info.get("required_assets", [])
        if not required_assets:
            continue

        chapter_path = input_dir / str(chapter_name)
        chapter_text = chapter_path.read_text(encoding="utf-8", errors="replace") if chapter_path.exists() else ""

        for asset in required_assets:
            if str(asset.get("asset_type", "")) != "figures":
                continue

            title = str(asset.get("title") or asset.get("marker") or "").strip()
            figure_no = title.split()[0].replace("图", "", 1).strip() if title.startswith("图") else ""
            if "." not in figure_no:
                continue

            resolved_entry = final_figure_map.get(figure_no)
            figure_cfg = raw_figure_map.get(figure_no)
            if resolved_entry is None and not isinstance(figure_cfg, dict):
                blocking_entries.append(
                    {
                        "chapter": str(chapter_name),
                        "figure_no": figure_no,
                        "title": title,
                        "section": str(asset.get("section") or ""),
                        "figure_path": "",
                        "reference_kind": "",
                        "mismatched_reference_path": "",
                        "mismatched_reference_kind": "",
                        "issue_type": "missing-mapped-figure-asset",
                    }
                )
                continue

            active_caption = title
            raw_path = ""
            if resolved_entry is not None:
                active_caption = resolved_entry.caption or title
                raw_path = resolved_entry.path
            elif isinstance(figure_cfg, dict):
                active_caption = str(figure_cfg.get("caption") or title).strip() or title
                raw_path = str(figure_cfg.get("path") or "").strip()

            if not raw_path:
                blocking_entries.append(
                    {
                        "chapter": str(chapter_name),
                        "figure_no": figure_no,
                        "title": title,
                        "section": str(asset.get("section") or ""),
                        "figure_path": "",
                        "reference_kind": "",
                        "mismatched_reference_path": "",
                        "mismatched_reference_kind": "",
                        "issue_type": "missing-mapped-figure-asset",
                    }
                )
                continue

            source_path = resolve_workspace_member_fn(workspace_root, raw_path, raw_path)
            if resolved_entry is not None and resolved_entry.source_kind == "ai-image" and not resolved_entry.ready:
                blocking_entries.append(
                    {
                        "chapter": str(chapter_name),
                        "figure_no": figure_no,
                        "title": active_caption,
                        "section": str(asset.get("section") or ""),
                        "figure_path": raw_path,
                        "reference_kind": "",
                        "mismatched_reference_path": "",
                        "mismatched_reference_kind": "",
                        "issue_type": "blocked-ai-figure-asset",
                    }
                )
                continue

            if not source_path.exists() and (resolved_entry is None or resolved_entry.source_kind == "ai-image"):
                blocking_entries.append(
                    {
                        "chapter": str(chapter_name),
                        "figure_no": figure_no,
                        "title": active_caption,
                        "section": str(asset.get("section") or ""),
                        "figure_path": str(source_path),
                        "reference_kind": "",
                        "mismatched_reference_path": "",
                        "mismatched_reference_kind": "",
                        "issue_type": "mapped-figure-asset-missing-on-disk",
                    }
                )
                continue

            has_reference, reference_kind, mismatched_reference_path, mismatched_reference_kind = chapter_has_required_figure_reference_fn(
                chapter_path,
                chapter_text,
                figure_no,
                source_path,
                workspace_root,
                diagram_dir,
                output_dir,
                processed_image_dir,
            )
            if has_reference:
                continue

            blocking_entries.append(
                {
                    "chapter": str(chapter_name),
                    "figure_no": figure_no,
                    "title": title,
                    "section": str(asset.get("section") or ""),
                    "figure_path": str(source_path),
                    "reference_kind": reference_kind,
                    "mismatched_reference_path": mismatched_reference_path,
                    "mismatched_reference_kind": mismatched_reference_kind,
                    "issue_type": "missing-figure-reference" if not mismatched_reference_path else "mismatched-figure-reference",
                }
            )

    return blocking_entries
