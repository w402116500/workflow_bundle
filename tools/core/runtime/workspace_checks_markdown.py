from __future__ import annotations

from pathlib import Path
import re
from typing import Any


FIGURE_TITLE_RE = re.compile(r"^图(?P<figure_no>\d+\.\d+)\s*(?P<title>.*)$")
FIGURE_MARKER_RE = re.compile(r"<!--\s*figure:\s*(?P<figs>.+?)\s*-->")
FIGURE_PLACEHOLDER_RE = re.compile(r"^（配图占位，终稿插入图(?P<figs>.+?)）\s*$")
MARKDOWN_IMAGE_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<path>[^)\s]+)(?:\s+\"[^\"]*\")?\)")
MARKDOWN_REF_IMAGE_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\[(?P<label>[^\]]*)\]")
MARKDOWN_REFERENCE_DEF_RE = re.compile(r"^\[(?P<label>[^\]]+)\]:\s*(?P<path><[^>]+>|[^\s]+)")
HEADING_RE = re.compile(r"^(?P<level>#+)\s+(?P<title>.+?)\s*$")


def extract_figure_no(text: str) -> str:
    match = FIGURE_TITLE_RE.match(str(text or "").strip())
    return str(match.group("figure_no") if match else "").strip()


def parse_figure_nos(raw: str) -> list[str]:
    return re.findall(r"\d+\.\d+", str(raw or ""))


def resolve_workspace_member(workspace_root: Path, raw_path: str | None, fallback_name: str) -> Path:
    path = Path(raw_path or fallback_name)
    if path.is_absolute():
        return path
    return workspace_root / path


def extract_markdown_target(raw: str) -> str:
    value = str(raw or "").strip()
    if not value:
        return ""
    if value.startswith("<") and ">" in value:
        return value[1 : value.index(">")].strip()
    return value.split()[0]


def normalize_markdown_ref_label(raw: str) -> str:
    return re.sub(r"\s+", " ", str(raw or "").strip()).casefold()


def collect_markdown_reference_definitions(chapter_text: str) -> dict[str, str]:
    reference_definitions: dict[str, str] = {}
    for raw_line in chapter_text.splitlines():
        match = MARKDOWN_REFERENCE_DEF_RE.match(raw_line.strip())
        if not match:
            continue
        label = normalize_markdown_ref_label(match.group("label"))
        target = extract_markdown_target(match.group("path"))
        if label and target:
            reference_definitions[label] = target
    return reference_definitions


def resolve_markdown_image_source(
    md_path: Path,
    rel_path: str,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
) -> Path | None:
    candidate = (md_path.parent / rel_path).resolve()
    if candidate.exists():
        return candidate

    basename = Path(rel_path).name
    search_roots = [
        diagram_dir,
        workspace_root / "images",
        workspace_root / "docs",
        output_dir / "processed_images",
        processed_image_dir,
    ]

    for root in search_roots:
        direct = root / basename
        if direct.exists():
            return direct

    for root in search_roots:
        if not root.exists():
            continue
        matches = list(root.rglob(basename))
        if matches:
            return matches[0]
    return None


def same_file(path_a: Path, path_b: Path) -> bool:
    try:
        if path_a.exists() and path_b.exists():
            return path_a.samefile(path_b)
    except Exception:
        pass
    try:
        return path_a.resolve() == path_b.resolve()
    except Exception:
        return False


def same_file_or_bytes(path_a: Path, path_b: Path) -> bool:
    if same_file(path_a, path_b):
        return True
    try:
        return path_a.exists() and path_b.exists() and path_a.read_bytes() == path_b.read_bytes()
    except Exception:
        return False


def markdown_section_ranges(chapter_text: str) -> dict[str, tuple[int, int]]:
    lines = chapter_text.splitlines()
    headings: list[dict[str, Any]] = []
    for index, raw_line in enumerate(lines, start=1):
        match = HEADING_RE.match(raw_line.strip())
        if not match:
            continue
        headings.append(
            {
                "line": index,
                "level": len(match.group("level")),
                "title": str(match.group("title") or "").strip(),
            }
        )

    ranges: dict[str, tuple[int, int]] = {}
    for idx, heading in enumerate(headings):
        end_line = len(lines)
        for candidate in headings[idx + 1 :]:
            if int(candidate["level"]) <= int(heading["level"]):
                end_line = int(candidate["line"]) - 1
                break
        ranges[str(heading["title"])] = (int(heading["line"]), end_line)
    return ranges


def chapter_markdown_image_entries(
    chapter_path: Path,
    chapter_text: str,
    workspace_root: Path,
    diagram_dir: Path,
    output_dir: Path,
    processed_image_dir: Path,
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    reference_definitions = collect_markdown_reference_definitions(chapter_text)
    for line_no, raw_line in enumerate(chapter_text.splitlines(), start=1):
        for match in MARKDOWN_IMAGE_RE.finditer(raw_line):
            rel_path = extract_markdown_target(match.group("path"))
            if not rel_path:
                continue
            resolved = resolve_markdown_image_source(
                chapter_path,
                rel_path,
                workspace_root,
                diagram_dir,
                output_dir,
                processed_image_dir,
            )
            entries.append(
                {
                    "line_no": line_no,
                    "alt": str(match.group("alt") or "").strip(),
                    "rel_path": rel_path,
                    "resolved_path": str(resolved) if resolved else "",
                }
            )
        for match in MARKDOWN_REF_IMAGE_RE.finditer(raw_line):
            alt = str(match.group("alt") or "").strip()
            label = normalize_markdown_ref_label(match.group("label") or alt)
            rel_path = reference_definitions.get(label, "")
            if not rel_path:
                continue
            resolved = resolve_markdown_image_source(
                chapter_path,
                rel_path,
                workspace_root,
                diagram_dir,
                output_dir,
                processed_image_dir,
            )
            entries.append(
                {
                    "line_no": line_no,
                    "alt": alt,
                    "rel_path": rel_path,
                    "resolved_path": str(resolved) if resolved else "",
                }
            )
    return entries


def is_chapter5_page_screenshot_ref(rel_path: str) -> bool:
    normalized = str(rel_path or "").replace("\\", "/").strip().lower()
    if not normalized or "docs/materials/code_screenshots/" in normalized:
        return False
    basename = Path(normalized).name
    if "docs/images/chapter5/" in normalized:
        return True
    return basename.startswith("ch5-") and "/docs/images/" in normalized
