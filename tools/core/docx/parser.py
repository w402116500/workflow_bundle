from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from core.document_format import normalize_internal_figure_number
from core.docx.markdown_rules import (
    FIG_CAPTION_RE,
    FIG_HIDDEN_MARKER_RE,
    FIG_PLACEHOLDER_RE,
    FIG_RE,
    HEADING_RE,
    MARKDOWN_REFERENCE_DEF_RE,
    TABLE_CAPTION_RE,
    TABLE_ROW_RE,
    _caption_mentions_figure,
    _collect_markdown_reference_definitions,
    _extract_figure_number,
    _has_reference_heading,
    _heading_style_for_level,
    _is_fenced_code_delimiter,
    _is_references_markdown,
    _is_unordered_list_item,
    _match_numbered_list_item,
    _match_reference_entry,
    _next_nonempty_line,
    _normalize_markdown_image_line,
    _parse_markdown_image_line,
    _prev_nonempty_line,
    _sanitize_heading,
    _starts_markdown_table,
    _strip_markdown_inline_markup,
)


@dataclass
class ParserContext:
    settings: object
    add_doc_title: object
    add_reference_paragraph: object
    add_body_text_paragraph: object
    add_markdown_list_paragraph: object
    add_text_code_block: object
    render_code_images: object
    add_code_image_paragraph: object
    add_markdown_heading_paragraph: object
    process_image: object
    resolve_markdown_image_source: object
    append_figure_item: object
    add_table: object
    is_code_screenshot_image: object
    normalize_table_caption_text: object
    normalize_figure_caption_text: object
    normalize_inline_reference_value: object
    numbering_format: object


def _resolve_numbered_figure_override(settings, *, extract_figure_number, caption_mentions_figure, normalize_figure_caption_text, markdown_src, alt: str, pending_fig_caption: str | None) -> tuple[str | None, object | None]:
    candidates = []
    if pending_fig_caption and pending_fig_caption.strip():
        candidates.append(pending_fig_caption.strip())
    if alt.strip():
        candidates.append(alt.strip())
    for candidate in candidates:
        fig_num = extract_figure_number(candidate)
        if not fig_num:
            continue
        mapped = settings.figure_map.get(fig_num)
        if not mapped:
            continue
        cap_text, mapped_src = mapped
        if caption_mentions_figure(candidate, fig_num):
            cap_text = candidate
        return normalize_figure_caption_text(cap_text), mapped_src
    return None, None


def _collect_reference_numbers(reference_path, *, match_reference_entry) -> set[str]:
    ref_nums: set[str] = set()
    if not reference_path.exists():
        return ref_nums
    for line in reference_path.read_text(encoding="utf-8").splitlines():
        match = match_reference_entry(line)
        if match:
            ref_nums.add(match.group(1))
    return ref_nums


def _parse_md_and_add(doc, md_path: Path, figures: list, page_state: dict, ref_nums: set[str], bookmark_state: dict, *, ctx: ParserContext):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    reference_definitions = _collect_markdown_reference_definitions(lines)
    is_references = _is_references_markdown(md_path)
    i = 0
    pending_table_caption: str | None = None
    pending_fig_caption: str | None = None
    code_block_index = 0
    inserted_reference_title = False

    if is_references:
        if not _has_reference_heading(lines):
            ctx.add_doc_title(doc, "参考文献", font="SimHei", bold=False, style="Heading 1")
            inserted_reference_title = True

    def add_paragraph(text: str):
        text = text.strip()
        if not text:
            return
        if is_references and _match_reference_entry(text):
            ctx.add_reference_paragraph(doc, text, bookmark_state)
            return
        ctx.add_body_text_paragraph(doc, text, ref_nums, indent=True)

    while i < len(lines):
        line = lines[i].rstrip()

        if is_references and _match_reference_entry(line):
            ctx.add_reference_paragraph(doc, line.strip(), bookmark_state)
            i += 1
            continue

        if _is_unordered_list_item(line):
            while i < len(lines) and _is_unordered_list_item(lines[i]):
                item = lines[i].lstrip()[2:].strip()
                if item:
                    ctx.add_markdown_list_paragraph(doc, "List Bullet", item, ref_nums)
                i += 1
            continue

        m_num = _match_numbered_list_item(line)
        if m_num:
            while i < len(lines):
                m2 = _match_numbered_list_item(lines[i].rstrip())
                if not m2:
                    break
                item = m2.group(2).strip()
                if item:
                    ctx.add_markdown_list_paragraph(doc, "List Number", item, ref_nums)
                i += 1
            continue

        if _is_fenced_code_delimiter(line):
            i += 1
            code_lines = []
            while i < len(lines) and not _is_fenced_code_delimiter(lines[i]):
                code_lines.append(lines[i].rstrip("\n"))
                i += 1
            if i < len(lines) and _is_fenced_code_delimiter(lines[i]):
                i += 1

            if code_lines:
                if str(ctx.settings.document_format.get("code_blocks", {}).get("render_mode", "image") or "image").strip().lower() == "text":
                    ctx.add_text_code_block(doc, code_lines)
                else:
                    code_block_index += 1
                    img_name = f"codeblock_{md_path.stem}_{code_block_index}.png"
                    img_path = ctx.settings.processed_img_dir / img_name
                    rendered_paths = ctx.render_code_images(code_lines, img_path)
                    for part_index, rendered_path in enumerate(rendered_paths, start=1):
                        ctx.add_code_image_paragraph(
                            doc,
                            rendered_path,
                            part_index=part_index,
                            total_parts=len(rendered_paths),
                        )
            continue

        m_h = HEADING_RE.match(line)
        if m_h:
            level = len(m_h.group("level"))
            text = _strip_markdown_inline_markup(_sanitize_heading(m_h.group("text")))
            if is_references and level >= 2:
                i += 1
                continue
            if is_references and inserted_reference_title and level == 1 and text == "参考文献":
                i += 1
                continue
            heading_style = _heading_style_for_level(level)
            if heading_style is None:
                add_paragraph(text)
            else:
                level_key, style_name = heading_style
                ctx.add_markdown_heading_paragraph(doc, level_key, style_name, text)
            i += 1
            continue

        if TABLE_CAPTION_RE.match(line.strip()):
            pending_table_caption = ctx.normalize_table_caption_text(line.strip())
            i += 1
            continue

        if FIG_CAPTION_RE.match(line.strip()):
            s = ctx.normalize_figure_caption_text(line.strip())
            if "。" not in s and len(s) <= 40:
                fig_num = _extract_figure_number(s)
                next_nonempty = _next_nonempty_line(lines, i + 1)
                next_normalized = _normalize_markdown_image_line(next_nonempty) if next_nonempty else ""
                prev_nonempty = _prev_nonempty_line(lines, i - 1)
                prev_normalized = _normalize_markdown_image_line(prev_nonempty) if prev_nonempty else ""
                prev_fig_match = FIG_RE.search(prev_normalized) if prev_normalized else None
                prev_is_same_figure = False
                if prev_fig_match:
                    prev_alt = prev_fig_match.group("alt").strip()
                    prev_num = _extract_figure_number(prev_alt) if FIG_CAPTION_RE.match(prev_alt) else None
                    prev_is_same_figure = prev_num == fig_num
                if fig_num and prev_is_same_figure:
                    pending_fig_caption = None
                    i += 1
                    continue
                has_followup_figure = bool(
                    (next_nonempty and (FIG_HIDDEN_MARKER_RE.match(next_nonempty) or FIG_PLACEHOLDER_RE.match(next_nonempty)))
                    or _parse_markdown_image_line(next_normalized, reference_definitions)
                )
                if fig_num and not has_followup_figure and fig_num in ctx.settings.figure_map:
                    cap_text, src = ctx.settings.figure_map[fig_num]
                    if _caption_mentions_figure(s, fig_num):
                        cap_text = s
                    processed = ctx.process_image(src)
                    ctx.append_figure_item(doc, figures, caption=cap_text, source_path=src, processed_path=processed)
                    pending_fig_caption = None
                    i += 1
                    continue
                if fig_num and not has_followup_figure:
                    add_paragraph(s)
                    pending_fig_caption = None
                    i += 1
                    continue
                pending_fig_caption = s
                i += 1
                continue

        m_fig_marker = FIG_HIDDEN_MARKER_RE.match(line.strip()) or FIG_PLACEHOLDER_RE.match(line.strip())
        if m_fig_marker:
            figs_raw = m_fig_marker.group("figs")
            fig_nums = re.findall(r"\d+\.\d+", figs_raw)
            inserted_any = False
            missing = []
            for fig_num in fig_nums:
                if fig_num in ctx.settings.figure_map:
                    cap_text, src = ctx.settings.figure_map[fig_num]
                    if _caption_mentions_figure(pending_fig_caption, fig_num):
                        cap_text = pending_fig_caption
                    processed = ctx.process_image(src)
                    ctx.append_figure_item(doc, figures, caption=cap_text, source_path=src, processed_path=processed)
                    inserted_any = True
                else:
                    missing.append(fig_num)
            pending_fig_caption = None
            if not inserted_any:
                add_paragraph(ctx.normalize_inline_reference_value(line.strip()))
            elif missing:
                figure_style = str(ctx.numbering_format().get("figure", "dot") or "dot")
                remain = "、".join(
                    [
                        f"图{normalize_internal_figure_number(n).replace('.', '-') if figure_style == 'hyphen' else normalize_internal_figure_number(n)}"
                        for n in missing
                    ]
                )
                add_paragraph(f"（配图占位，终稿插入{remain}）")
            i += 1
            continue

        normalized_line = _normalize_markdown_image_line(line)
        if MARKDOWN_REFERENCE_DEF_RE.match(line.strip()):
            i += 1
            continue

        parsed_image = _parse_markdown_image_line(normalized_line, reference_definitions)
        if parsed_image:
            alt, rel = parsed_image
            src = ctx.resolve_markdown_image_source(md_path, rel)
            cap_override, src_override = _resolve_numbered_figure_override(
                ctx.settings,
                extract_figure_number=_extract_figure_number,
                caption_mentions_figure=_caption_mentions_figure,
                normalize_figure_caption_text=ctx.normalize_figure_caption_text,
                markdown_src=src,
                alt=alt,
                pending_fig_caption=pending_fig_caption,
            )
            if src_override is not None:
                src = src_override
            processed = ctx.process_image(src)
            cap = cap_override or (pending_fig_caption.strip() if pending_fig_caption else alt)
            show_caption = not ctx.is_code_screenshot_image(src, alt)
            ctx.append_figure_item(doc, figures, caption=cap, source_path=src, processed_path=processed, show_caption=show_caption)
            pending_fig_caption = None
            i += 1
            continue

        if _starts_markdown_table(lines, i):
            header_cells = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            body_rows: list[list[str]] = []
            while i < len(lines) and TABLE_ROW_RE.match(lines[i].rstrip()):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if len(row_cells) < len(header_cells):
                    row_cells += [""] * (len(header_cells) - len(row_cells))
                body_rows.append(row_cells[: len(header_cells)])
                i += 1
            ctx.add_table(doc, pending_table_caption, header_cells, body_rows)
            pending_table_caption = None
            continue

        if not line.strip():
            i += 1
            continue

        para_lines = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i].rstrip()
            if not nxt.strip():
                break
            if _is_fenced_code_delimiter(nxt):
                break
            normalized_nxt = _normalize_markdown_image_line(nxt)
            if (
                HEADING_RE.match(nxt)
                or TABLE_CAPTION_RE.match(nxt.strip())
                or MARKDOWN_REFERENCE_DEF_RE.match(nxt.strip())
                or _parse_markdown_image_line(normalized_nxt, reference_definitions)
            ):
                break
            if _starts_markdown_table(lines, i):
                break
            para_lines.append(nxt)
            i += 1

        add_paragraph(" ".join([p.strip() for p in para_lines]))
