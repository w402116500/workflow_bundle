from __future__ import annotations

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


def _clear_paragraph_numbering(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    num_pr = p_pr.find(qn("w:numPr"))
    if num_pr is not None:
        p_pr.remove(num_pr)


def _add_title(
    doc,
    text: str,
    font: str,
    bold: bool,
    *,
    style: str | None = None,
    use_template_body_styles: bool,
    heading_cfg: dict[str, object],
    line_spacing_pt: float,
    title_spacing_pt: float,
    set_run_rfonts,
    set_run_color_black,
):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    _clear_paragraph_numbering(p)
    if use_template_body_styles:
        r = p.add_run(text)
        set_run_color_black(r)
        return p

    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p.paragraph_format.line_spacing = Pt(line_spacing_pt)
    p.paragraph_format.space_before = Pt(float(heading_cfg.get("space_before_pt", title_spacing_pt)))
    p.paragraph_format.space_after = Pt(float(heading_cfg.get("space_after_pt", title_spacing_pt)))
    r = p.add_run(text)
    r.font.size = Pt(float(heading_cfg.get("size_pt", 18.0)))
    r.font.bold = bool(heading_cfg.get("bold", bold))
    r.font.name = str(heading_cfg.get("font_en", "Times New Roman"))
    set_run_rfonts(
        r,
        east_asia=str(heading_cfg.get("font_cn", font)),
        ascii_font=str(heading_cfg.get("font_en", "Times New Roman")),
    )
    set_run_color_black(r)
    return p


def _add_keywords_paragraph(
    doc,
    label_text: str,
    keywords: str,
    *,
    label_bold: bool,
    label_cn_font: str,
    label_en_font: str,
    value_cn_font: str,
    value_en_font: str,
    normalize_value: bool,
    body_cfg: dict[str, object],
    line_spacing_pt: float,
    normalize_inline_reference_value,
    set_run_rfonts,
    set_run_color_black,
) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p.paragraph_format.line_spacing = Pt(line_spacing_pt)

    label_run = p.add_run(label_text)
    label_run.font.size = Pt(float(body_cfg.get("size_pt", 12.0)))
    label_run.font.bold = label_bold
    label_run.font.name = label_en_font
    set_run_rfonts(label_run, east_asia=label_cn_font, ascii_font=label_en_font)
    set_run_color_black(label_run)

    value_text = normalize_inline_reference_value(keywords) if normalize_value else keywords
    value_run = p.add_run(value_text)
    value_run.font.size = Pt(float(body_cfg.get("size_pt", 12.0)))
    value_run.font.bold = False
    value_run.font.name = value_en_font
    set_run_rfonts(value_run, east_asia=value_cn_font, ascii_font=value_en_font)
    set_run_color_black(value_run)


def _add_toc(doc, *, line_spacing_pt: float, set_run_rfonts, set_run_color_black) -> None:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(line_spacing_pt)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)

    container = p._p

    r_begin = OxmlElement("w:r")
    fc_begin = OxmlElement("w:fldChar")
    fc_begin.set(qn("w:fldCharType"), "begin")
    fc_begin.set(qn("w:dirty"), "true")
    r_begin.append(fc_begin)
    container.append(r_begin)

    r_instr = OxmlElement("w:r")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    r_instr.append(instr)
    container.append(r_instr)

    r_sep = OxmlElement("w:r")
    fc_sep = OxmlElement("w:fldChar")
    fc_sep.set(qn("w:fldCharType"), "separate")
    r_sep.append(fc_sep)
    container.append(r_sep)

    hint_run = p.add_run("右键单击此处更新目录")
    hint_run.font.size = Pt(12)
    hint_run.font.bold = False
    set_run_rfonts(hint_run, east_asia="SimSun", ascii_font="Times New Roman")
    set_run_color_black(hint_run)

    r_end = OxmlElement("w:r")
    fc_end = OxmlElement("w:fldChar")
    fc_end.set(qn("w:fldCharType"), "end")
    r_end.append(fc_end)
    container.append(r_end)


def _complete_front_matter_section(
    doc,
    template_body_anchor,
    page_state: dict[str, int],
    *,
    break_mode: str | None,
    add_page_break,
    add_section_break,
    flush_to_template_anchor,
) -> None:
    if break_mode == "page":
        add_page_break(doc)
    elif break_mode == "section":
        add_section_break(doc)
    flush_to_template_anchor(doc, template_body_anchor)
    page_state["page"] += 1


def _advance_front_matter_page(
    doc,
    template_body_anchor,
    page_state: dict[str, int],
    *,
    add_page_break,
    flush_to_template_anchor,
) -> None:
    _complete_front_matter_section(
        doc,
        template_body_anchor,
        page_state,
        break_mode="page",
        add_page_break=add_page_break,
        add_section_break=lambda _doc: None,
        flush_to_template_anchor=flush_to_template_anchor,
    )


def _add_front_matter_abstract(
    doc,
    *,
    title_text: str,
    title_font: str,
    title_bold: bool,
    style_name: str,
    body_text: str,
    keywords: str,
    template_body_anchor,
    page_state: dict[str, int],
    add_title,
    add_body_text_paragraph,
    add_keywords_fn,
    add_page_break,
    flush_to_template_anchor,
) -> None:
    add_title(doc, title_text, title_font, title_bold, style=style_name)
    add_body_text_paragraph(doc, body_text, set(), indent=True)
    add_keywords_fn(doc, keywords)
    _advance_front_matter_page(
        doc,
        template_body_anchor,
        page_state,
        add_page_break=add_page_break,
        flush_to_template_anchor=flush_to_template_anchor,
    )


def _add_front_matter_toc(
    doc,
    *,
    template_body_anchor,
    page_state: dict[str, int],
    using_template_docx: bool,
    add_title,
    add_toc,
    add_page_break,
    add_section_break,
    flush_to_template_anchor,
) -> None:
    add_title(doc, "目  录", "SimHei", False)
    add_toc(doc)
    break_mode = None if using_template_docx else "section"
    _complete_front_matter_section(
        doc,
        template_body_anchor,
        page_state,
        break_mode=break_mode,
        add_page_break=add_page_break,
        add_section_break=add_section_break,
        flush_to_template_anchor=flush_to_template_anchor,
    )
