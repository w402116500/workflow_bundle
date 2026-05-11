from __future__ import annotations

from pathlib import Path

from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt
from PIL import Image


def _scaled_image_dimensions_mm(image_path: Path, max_width_mm: float, max_height_mm: float) -> tuple[float, float]:
    with Image.open(image_path) as im:
        width_px, height_px = im.size
    aspect = width_px / max(1, height_px)
    width_mm = min(max_width_mm, max_height_mm * aspect)
    height_mm = width_mm / max(1e-6, aspect)
    if height_mm > max_height_mm:
        height_mm = max_height_mm
        width_mm = height_mm * aspect
    return width_mm, height_mm


def _set_border(el, val: str, size: str = "0", color: str = "000000"):
    el.set(qn("w:val"), val)
    if val == "nil":
        for attr in ("w:sz", "w:space", "w:color"):
            try:
                el.attrib.pop(qn(attr), None)
            except Exception:
                pass
        return
    el.set(qn("w:sz"), size)
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), color)


def _set_cell_border(cell, edge: str, val: str, size: str = "0", color: str = "000000"):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.find(qn("w:tcBorders"))
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    border = tc_borders.find(qn(f"w:{edge}"))
    if border is None:
        border = OxmlElement(f"w:{edge}")
        tc_borders.append(border)
    _set_border(border, val=val, size=size, color=color)


def _clear_table_style(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    style = tbl_pr.find(qn("w:tblStyle"))
    if style is not None:
        tbl_pr.remove(style)


def _apply_three_line_table(table, color: str = "000000"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)

    edge_defs = {
        "top": ("single", "8"),
        "bottom": ("single", "8"),
        "left": ("nil", "0"),
        "right": ("nil", "0"),
        "insideH": ("nil", "0"),
        "insideV": ("nil", "0"),
    }
    for edge, (val, size) in edge_defs.items():
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        _set_border(el, val=val, size=size, color=color)

    if table.rows:
        for cell in table.rows[0].cells:
            _set_cell_border(cell, "top", val="single", size="8", color=color)
            _set_cell_border(cell, "bottom", val="single", size="8", color=color)
            for edge in ("left", "right"):
                _set_cell_border(cell, edge, val="nil", color=color)

    for row in table.rows[1:]:
        for cell in row.cells:
            _set_cell_border(cell, "top", val="nil", color=color)
            _set_cell_border(cell, "bottom", val="nil", color=color)
            for edge in ("left", "right"):
                _set_cell_border(cell, edge, val="nil", color=color)

    if len(table.rows) > 1:
        for cell in table.rows[-1].cells:
            _set_cell_border(cell, "bottom", val="single", size="8", color=color)


def _scaled_code_image_dimensions_mm(
    rendered_path: Path,
    *,
    code_render_mm_per_px: float,
    code_render_max_display_width_mm: float,
    code_render_max_display_height_mm: float,
) -> tuple[float, float]:
    with Image.open(rendered_path) as im:
        width_px, height_px = im.size
    width_mm = width_px * code_render_mm_per_px
    height_mm = height_px * code_render_mm_per_px
    scale = min(
        1.0,
        code_render_max_display_width_mm / max(width_mm, 1e-6),
        code_render_max_display_height_mm / max(height_mm, 1e-6),
    )
    width_mm *= scale
    height_mm *= scale
    return width_mm, height_mm


def _add_caption_paragraph(doc, text: str, style_name: str):
    return doc.add_paragraph(text, style=style_name)


def _add_image_with_caption(
    doc,
    fig,
    *,
    normalize_figure_caption_text,
    add_caption_paragraph,
) -> None:
    section = doc.sections[0]
    avail_width_mm = float((section.page_width - section.left_margin - section.right_margin) / Mm(1))
    avail_height_mm = float((section.page_height - section.top_margin - section.bottom_margin) / Mm(1))

    max_width_mm = min(150.0, avail_width_mm)
    max_height_mm = min(150.0, max(80.0, avail_height_mm - 40.0))

    width_mm, height_mm = _scaled_image_dimensions_mm(fig.processed_path, max_width_mm, max_height_mm)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_together = True
    p_img.paragraph_format.keep_with_next = fig.show_caption
    p_img.paragraph_format.space_before = Pt(12)
    p_img.paragraph_format.space_after = Pt(0 if fig.show_caption else 12)
    run = p_img.add_run()
    run.add_picture(str(fig.processed_path), width=Mm(width_mm), height=Mm(height_mm))

    if fig.show_caption and fig.caption.strip():
        p_cap = add_caption_paragraph(doc, normalize_figure_caption_text(fig.caption), "FigureCaption")
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.keep_together = True
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(0)


def _append_figure_item(
    doc,
    figures: list,
    *,
    figure_item_cls,
    caption: str,
    source_path: Path,
    processed_path: Path,
    show_caption: bool = True,
    add_image_with_caption,
) -> None:
    fig = figure_item_cls(
        caption=caption,
        source_path=source_path,
        processed_path=processed_path,
        show_caption=show_caption,
    )
    add_image_with_caption(doc, fig)
    figures.append(fig)


def _add_code_image_paragraph(
    doc,
    rendered_path: Path,
    *,
    part_index: int,
    total_parts: int,
    apply_body_paragraph_format,
    code_render_paragraph_left_indent_pt: float,
    code_render_mm_per_px: float,
    code_render_max_display_width_mm: float,
    code_render_max_display_height_mm: float,
) -> None:
    p = doc.add_paragraph()
    apply_body_paragraph_format(p, indent=False)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Pt(code_render_paragraph_left_indent_pt)
    p.paragraph_format.space_before = Pt(6 if part_index == 1 else 2)
    p.paragraph_format.space_after = Pt(2 if part_index < total_parts else 6)
    p.paragraph_format.keep_together = True
    run = p.add_run()
    width_mm, height_mm = _scaled_code_image_dimensions_mm(
        rendered_path,
        code_render_mm_per_px=code_render_mm_per_px,
        code_render_max_display_width_mm=code_render_max_display_width_mm,
        code_render_max_display_height_mm=code_render_max_display_height_mm,
    )
    run.add_picture(str(rendered_path), width=Mm(width_mm), height=Mm(height_mm))


def _apply_table_cell_styles(table, *, line_spacing_pt: float, style_simsun_times_body_run) -> None:
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                p.paragraph_format.line_spacing = Pt(line_spacing_pt)
                for run in p.runs:
                    style_simsun_times_body_run(run)


def _add_table(
    doc,
    caption: str | None,
    headers: list[str],
    rows: list[list[str]],
    *,
    normalize_table_caption_text,
    strip_markdown_inline_markup,
    add_caption_paragraph,
    clear_table_style,
    apply_table_cell_styles,
    apply_three_line_table,
) -> None:
    if caption:
        add_caption_paragraph(
            doc,
            normalize_table_caption_text(strip_markdown_inline_markup(caption or "")),
            "TableCaption",
        )

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    clear_table_style(table)

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = strip_markdown_inline_markup(h or "")

    for r in rows:
        row_cells = table.add_row().cells
        for i, v in enumerate(r):
            row_cells[i].text = strip_markdown_inline_markup(v or "")

    apply_table_cell_styles(table)
    apply_three_line_table(table)
