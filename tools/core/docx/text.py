from __future__ import annotations

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.shared import Pt


def _add_markdown_heading_paragraph(
    doc,
    level_key: str,
    style_name: str,
    text: str,
    *,
    heading_cfg: dict[str, object],
    use_workflow_body_styles: bool,
    is_center_title,
    set_run_rfonts,
    set_run_color_black,
    clear_paragraph_numbering,
) -> None:
    p = doc.add_paragraph(style=style_name)
    clear_paragraph_numbering(p)
    r = p.add_run(text)
    if use_workflow_body_styles:
        set_run_rfonts(
            r,
            east_asia=str(heading_cfg.get("font_cn", "SimHei")),
            ascii_font=str(heading_cfg.get("font_en", "Times New Roman")),
        )
    set_run_color_black(r)
    if level_key == "1" and is_center_title(text):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def _add_exact_line_spacing_paragraph(doc, *, style_name: str | None, line_spacing_pt: float):
    p = doc.add_paragraph(style=style_name) if style_name else doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p.paragraph_format.line_spacing = Pt(line_spacing_pt)
    return p


def _add_markdown_list_paragraph(doc, style_name: str, text: str, ref_nums: set[str], *, add_exact_line_spacing_paragraph, line_spacing_pt: float, add_text_with_cite_links) -> None:
    p = add_exact_line_spacing_paragraph(doc, style_name=style_name, line_spacing_pt=line_spacing_pt)
    add_text_with_cite_links(p, text, ref_nums)


def _add_body_text_paragraph(doc, text: str, ref_nums: set[str], *, indent: bool, add_text_with_cite_links, apply_body_paragraph_format) -> None:
    p = doc.add_paragraph()
    apply_body_paragraph_format(p, indent=indent)
    add_text_with_cite_links(p, text, ref_nums)


def _style_reference_run(run, *, set_run_rfonts) -> None:
    run.font.size = Pt(10.5)
    run.font.bold = False
    set_run_rfonts(run, east_asia="SimSun", ascii_font="Times New Roman")


def _style_simsun_times_body_run(run, *, size_pt: float = 10.5, bold: bool = False, set_run_rfonts, set_run_color_black) -> None:
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    set_run_rfonts(run, east_asia="SimSun", ascii_font="Times New Roman")
    set_run_color_black(run)


def _add_text_with_cite_links(
    paragraph,
    text: str,
    ref_nums: set[str],
    *,
    body_cn_font: str,
    body_en_font: str,
    normalize_inline_reference_value,
    cite_re,
    format_cite_no,
    add_ref_field,
    add_superscript_text,
    set_run_rfonts,
    set_run_color_black,
) -> None:
    s = normalize_inline_reference_value(text.strip().replace("`", "").replace("**", ""))
    if not s:
        return
    pos = 0
    for m in cite_re.finditer(s):
        start, end = m.span()
        if start > pos:
            r = paragraph.add_run(s[pos:start])
            set_run_rfonts(r, east_asia=body_cn_font, ascii_font=body_en_font)
            set_run_color_black(r)
        num = m.group(1)
        cite_text = format_cite_no(num)
        if num in ref_nums:
            add_ref_field(paragraph, f"ref_{num}", cite_text)
        else:
            add_superscript_text(
                paragraph,
                cite_text,
                set_run_rfonts=set_run_rfonts,
                set_run_color_black=set_run_color_black,
            )
        pos = end
    if pos < len(s):
        r = paragraph.add_run(s[pos:])
        set_run_rfonts(r, east_asia=body_cn_font, ascii_font=body_en_font)
        set_run_color_black(r)
