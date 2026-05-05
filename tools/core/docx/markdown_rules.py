from __future__ import annotations

import re
from pathlib import Path

from core.document_format import (
    FIGURE_TABLE_NUMBER_TOKEN_RE,
    INVALID_FIGURE_TABLE_NUMBER_RE,
    normalize_internal_figure_number,
)


FIG_RE = re.compile(r"!\[(?P<alt>.*?)\]\((?P<path>.*?)\)")
FIG_REF_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\[(?P<label>[^\]]*)\]")
MARKDOWN_REFERENCE_DEF_RE = re.compile(r"^\[(?P<label>[^\]]+)\]:\s*(?P<path><[^>]+>|[^\s]+)")
HEADING_RE = re.compile(r"^(?P<level>#{1,6})\s+(?P<text>.+?)\s*$")
TABLE_SEP_RE = re.compile(r"^\|\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)+\|\s*$")
TABLE_ROW_RE = re.compile(r"^\|.*\|\s*$")
TABLE_CAPTION_RE = re.compile(rf"^表{FIGURE_TABLE_NUMBER_TOKEN_RE}\s+.+")
FIG_CAPTION_RE = re.compile(rf"^图{FIGURE_TABLE_NUMBER_TOKEN_RE}\s+.+")
FIG_PLACEHOLDER_RE = re.compile(r"^（配图占位，终稿插入图(?P<figs>.+?)）\s*$")
FIG_HIDDEN_MARKER_RE = re.compile(r"^<!--\s*figure:\s*(?P<figs>.+?)\s*-->\s*$")
REF_ENTRY_RE = re.compile(r"^\[(\d+)\]\s*")
CITE_RE = re.compile(r"\[(\d+)\]")
TRAILING_URL_RE = re.compile(r"\s+(?:https?|ftp)://\S+\s*$", re.IGNORECASE)
INVALID_FIGURE_REF_RE = re.compile(rf"图(?P<num>{INVALID_FIGURE_TABLE_NUMBER_RE})")
INVALID_TABLE_REF_RE = re.compile(rf"表(?P<num>{INVALID_FIGURE_TABLE_NUMBER_RE})")


def _extract_figure_number(text: str) -> str | None:
    match = re.match(rf"^图(?P<num>{FIGURE_TABLE_NUMBER_TOKEN_RE})\s+.+$", text.strip())
    if not match:
        return None
    return normalize_internal_figure_number(match.group("num"))


def _caption_mentions_figure(text: str | None, fig_num: str) -> bool:
    if not text or not fig_num:
        return False
    extracted = _extract_figure_number(text.strip())
    return extracted == normalize_internal_figure_number(fig_num)


def _next_nonempty_line(lines: list[str], start_index: int) -> str:
    for idx in range(start_index, len(lines)):
        candidate = lines[idx].strip()
        if candidate:
            return candidate
    return ""


def _prev_nonempty_line(lines: list[str], start_index: int) -> str:
    for idx in range(start_index, -1, -1):
        candidate = lines[idx].strip()
        if candidate:
            return candidate
    return ""


def _normalize_code_line_text(text: str, tab_size: int) -> str:
    expanded = str(text).replace("\t", " " * max(1, tab_size))
    leading_spaces = len(expanded) - len(expanded.lstrip(" "))
    if leading_spaces > 0:
        expanded = ("\u00A0" * leading_spaces) + expanded[leading_spaces:]
    return expanded or "\u00A0"


def _sanitize_heading(text: str) -> str:
    return text.replace("（初稿）", "").replace("(初稿)", "").strip()


def _strip_markdown_inline_markup(text: str) -> str:
    return str(text).replace("`", "").replace("**", "")


def _is_center_title(text: str) -> bool:
    normalized = re.sub(r"\s+", "", text)
    return normalized in {"结论", "致谢", "参考文献", "附录"}


def _format_cite_no(num: str) -> str:
    return f"[{num}]"


def _strip_reference_url(text: str) -> str:
    cleaned = TRAILING_URL_RE.sub("", text).rstrip()
    return cleaned


def _match_reference_entry(text: str):
    return REF_ENTRY_RE.match((text or "").strip())


def _is_references_markdown(md_path: Path) -> bool:
    return md_path.name == "REFERENCES.md"


def _has_reference_heading(lines: list[str]) -> bool:
    return any(HEADING_RE.match((line or "").strip()) for line in lines)


def _heading_style_for_level(level: int) -> tuple[str, str] | None:
    if level == 1:
        return "1", "Heading 1"
    if level == 2:
        return "2", "Heading 2"
    if level == 3:
        return "3", "Heading 3"
    if level == 4:
        return "4", "Heading 4"
    return None


def _is_unordered_list_item(text: str) -> bool:
    return text.lstrip().startswith(("- ", "* "))


def _match_numbered_list_item(text: str):
    return re.match(r"^\s*(\d+)\.\s+(.+)$", text)


def _starts_markdown_table(lines: list[str], index: int) -> bool:
    return (
        index + 1 < len(lines)
        and TABLE_ROW_RE.match(lines[index].rstrip())
        and TABLE_SEP_RE.match(lines[index + 1].rstrip())
    )


def _is_fenced_code_delimiter(text: str) -> bool:
    return text.strip().startswith("```")


def _normalize_markdown_image_line(line: str) -> str:
    normalized = (
        line.replace(r"\[", "[")
        .replace(r"\]", "]")
        .replace(r"\(", "(")
        .replace(r"\)", ")")
    )
    normalized = re.sub(r"\s+null\)$", ")", normalized)
    return normalized


def _extract_markdown_target(raw: str) -> str:
    value = str(raw or "").strip()
    if not value:
        return ""
    if value.startswith("<") and ">" in value:
        return value[1 : value.index(">")].strip()
    return value.split()[0]


def _normalize_markdown_ref_label(raw: str) -> str:
    return re.sub(r"\s+", " ", str(raw or "").strip()).casefold()


def _collect_markdown_reference_definitions(lines: list[str]) -> dict[str, str]:
    reference_definitions: dict[str, str] = {}
    for raw_line in lines:
        match = MARKDOWN_REFERENCE_DEF_RE.match(raw_line.strip())
        if not match:
            continue
        label = _normalize_markdown_ref_label(match.group("label"))
        target = _extract_markdown_target(match.group("path"))
        if label and target:
            reference_definitions[label] = target
    return reference_definitions


def _parse_markdown_image_line(line: str, reference_definitions: dict[str, str]) -> tuple[str, str] | None:
    inline_match = FIG_RE.search(line)
    if inline_match:
        alt = str(inline_match.group("alt") or "").strip()
        target = _extract_markdown_target(inline_match.group("path"))
        if target:
            return alt, target

    ref_match = FIG_REF_RE.search(line)
    if not ref_match:
        return None

    alt = str(ref_match.group("alt") or "").strip()
    label = _normalize_markdown_ref_label(ref_match.group("label") or alt)
    target = reference_definitions.get(label, "")
    if not target:
        return None
    return alt, target


def _validate_two_level_figure_table_line(text: str, source_label: str, line_no: int) -> None:
    fig_match = INVALID_FIGURE_REF_RE.search(text)
    if fig_match:
        raise RuntimeError(
            f"{source_label}:{line_no} contains invalid figure numbering `{fig_match.group(0)}`; figure numbers must be two-level"
        )
    table_match = INVALID_TABLE_REF_RE.search(text)
    if table_match:
        raise RuntimeError(
            f"{source_label}:{line_no} contains invalid table numbering `{table_match.group(0)}`; table numbers must be two-level"
        )


def _read_markdown_abstract(text: str) -> tuple[str, str] | None:
    raw = str(text or "").strip()
    if not raw:
        return None
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    keywords = ""
    body_lines: list[str] = []
    for line in lines:
        if HEADING_RE.match(line):
            continue
        if line.lower().startswith("key words:") or line.startswith("关键词："):
            if "：" in line:
                keywords = line.split("：", 1)[-1].strip()
            elif ":" in line:
                keywords = line.split(":", 1)[-1].strip()
            else:
                keywords = line.strip()
        else:
            body_lines.append(line)
    body = " ".join(body_lines).strip()
    return body, keywords
