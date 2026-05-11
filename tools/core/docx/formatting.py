from __future__ import annotations

from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


def _alignment_from_name(name: str | None) -> WD_ALIGN_PARAGRAPH:
    mapping = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }
    return mapping.get(str(name or "left").lower(), WD_ALIGN_PARAGRAPH.LEFT)


def _set_style_rfonts(style, east_asia: str, ascii_font: str):
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        try:
            rfonts.attrib.pop(qn(k), None)
        except Exception:
            pass
    rfonts.set(qn("w:eastAsia"), east_asia)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:cs"), ascii_font)


def _force_rpr_color_black(rpr) -> None:
    color = rpr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        rpr.append(color)
    for attr in ("w:themeColor", "w:themeTint", "w:themeShade"):
        try:
            color.attrib.pop(qn(attr), None)
        except Exception:
            pass
    color.set(qn("w:val"), "000000")


def _set_run_rfonts(run, east_asia: str, ascii_font: str):
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        try:
            rfonts.attrib.pop(qn(k), None)
        except Exception:
            pass
    rfonts.set(qn("w:eastAsia"), east_asia)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:cs"), ascii_font)


def _set_style_color_black(style) -> None:
    style.font.color.rgb = RGBColor(0, 0, 0)
    _force_rpr_color_black(style.element.get_or_add_rPr())


def _set_run_color_black(run) -> None:
    run.font.color.rgb = RGBColor(0, 0, 0)
    _force_rpr_color_black(run._element.get_or_add_rPr())


def _add_field_run(paragraph, instruction: str, *, set_run_rfonts, set_run_color_black) -> None:
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    run_begin = paragraph.add_run()
    run_begin._element.append(begin)

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instruction
    run_instr = paragraph.add_run()
    run_instr._element.append(instr_text)
    set_run_rfonts(run_instr, east_asia="SimSun", ascii_font="Times New Roman")
    set_run_color_black(run_instr)

    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    run_sep = paragraph.add_run()
    run_sep._element.append(separate)

    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run_end = paragraph.add_run()
    run_end._element.append(end)


def _apply_header_footer(
    doc,
    *,
    using_template_docx: bool,
    header_footer_cfg: dict[str, object],
    line_spacing_pt: float,
    clear_paragraph,
    set_run_rfonts,
    set_run_color_black,
    add_field_run,
) -> None:
    if using_template_docx:
        return
    if not header_footer_cfg.get("enabled"):
        return

    header_text = str(header_footer_cfg.get("header_text", "") or "").strip()
    header_font_cn = str(header_footer_cfg.get("header_font_cn", "SimSun"))
    header_font_en = str(header_footer_cfg.get("header_font_en", "Times New Roman"))
    header_size = float(header_footer_cfg.get("header_size_pt", 10.5))
    footer_size = float(header_footer_cfg.get("footer_size_pt", 10.5))

    for section in doc.sections:
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False

        header_para = section.header.paragraphs[0] if section.header.paragraphs else section.header.add_paragraph()
        clear_paragraph(header_para)
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        header_para.paragraph_format.space_before = Pt(0)
        header_para.paragraph_format.space_after = Pt(0)
        header_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        header_para.paragraph_format.line_spacing = Pt(line_spacing_pt)
        if header_text:
            run = header_para.add_run(header_text)
            run.font.size = Pt(header_size)
            set_run_rfonts(run, east_asia=header_font_cn, ascii_font=header_font_en)
            set_run_color_black(run)

        footer_para = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
        clear_paragraph(footer_para)
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_para.paragraph_format.space_before = Pt(0)
        footer_para.paragraph_format.space_after = Pt(0)
        footer_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        footer_para.paragraph_format.line_spacing = Pt(line_spacing_pt)

        text_run = footer_para.add_run("第")
        text_run.font.size = Pt(footer_size)
        set_run_rfonts(text_run, east_asia="SimSun", ascii_font="Times New Roman")
        set_run_color_black(text_run)
        add_field_run(footer_para, " PAGE ")

        text_run = footer_para.add_run("页 共")
        text_run.font.size = Pt(footer_size)
        set_run_rfonts(text_run, east_asia="SimSun", ascii_font="Times New Roman")
        set_run_color_black(text_run)
        add_field_run(footer_para, " NUMPAGES ")

        text_run = footer_para.add_run("页")
        text_run.font.size = Pt(footer_size)
        set_run_rfonts(text_run, east_asia="SimSun", ascii_font="Times New Roman")
        set_run_color_black(text_run)


def _configure_page(doc, *, using_template_docx: bool, page_cfg: dict[str, object]) -> None:
    if using_template_docx:
        return
    for section in doc.sections:
        section.page_width = Mm(float(page_cfg.get("width_mm", 210.0)))
        section.page_height = Mm(float(page_cfg.get("height_mm", 297.0)))
        section.orientation = WD_ORIENT.PORTRAIT
        section.top_margin = Mm(float(page_cfg.get("top_margin_mm", 25.0)))
        section.bottom_margin = Mm(float(page_cfg.get("bottom_margin_mm", 20.0)))
        section.left_margin = Mm(float(page_cfg.get("left_margin_mm", 25.0)))
        section.right_margin = Mm(float(page_cfg.get("right_margin_mm", 20.0)))


def _configure_styles(
    doc,
    *,
    use_template_body_styles: bool,
    body_cfg: dict[str, object],
    headings_cfg: dict[str, object],
    toc_cfg: dict[str, object],
    captions_cfg: dict[str, object],
    line_spacing_pt: float,
    title_spacing_pt: float,
    alignment_from_name,
    set_style_rfonts,
    set_style_color_black,
    force_style_element_color_black_by_id,
) -> None:
    if use_template_body_styles:
        return

    normal = doc.styles["Normal"]
    normal.font.size = Pt(float(body_cfg.get("size_pt", 12.0)))
    normal.font.bold = False
    set_style_rfonts(normal, east_asia=str(body_cfg.get("font_cn", "SimSun")), ascii_font=str(body_cfg.get("font_en", "Times New Roman")))
    set_style_color_black(normal)
    ppf = normal.paragraph_format
    ppf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    ppf.line_spacing = Pt(line_spacing_pt)
    ppf.space_before = Pt(0)
    ppf.space_after = Pt(0)

    def add_heading_style(name: str, level_key: str, size_pt: float, align: WD_ALIGN_PARAGRAPH):
        cfg = dict(headings_cfg.get(level_key, {}))
        if name in doc.styles:
            st = doc.styles[name]
        else:
            st = doc.styles.add_style(name, 1)
        st.font.size = Pt(float(cfg.get("size_pt", size_pt)))
        st.font.bold = bool(cfg.get("bold", False))
        east_asia = str(cfg.get("font_cn", "SimHei"))
        ascii_font = str(cfg.get("font_en", "Times New Roman"))
        set_style_rfonts(st, east_asia=east_asia, ascii_font=ascii_font)
        set_style_color_black(st)
        pf = st.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(line_spacing_pt)
        pf.space_before = Pt(float(cfg.get("space_before_pt", title_spacing_pt)))
        pf.space_after = Pt(float(cfg.get("space_after_pt", title_spacing_pt)))
        pf.alignment = alignment_from_name(str(cfg.get("align", ""))) if cfg.get("align") else align
        try:
            linked = doc.styles[f"{name} Char"]
        except Exception:
            linked = None
        if linked is not None:
            linked.font.bold = bool(cfg.get("bold", False))
            set_style_rfonts(linked, east_asia=east_asia, ascii_font=ascii_font)
            set_style_color_black(linked)
        return st

    add_heading_style("Heading 1", "1", 18, WD_ALIGN_PARAGRAPH.LEFT)
    add_heading_style("Heading 2", "2", 15, WD_ALIGN_PARAGRAPH.LEFT)
    add_heading_style("Heading 3", "3", 14, WD_ALIGN_PARAGRAPH.LEFT)
    add_heading_style("Heading 4", "4", 12, WD_ALIGN_PARAGRAPH.LEFT)
    for style_id in ("Heading1", "Heading2", "Heading3", "Heading4", "Heading1Char", "Heading2Char", "Heading3Char", "Heading4Char"):
        force_style_element_color_black_by_id(doc, style_id)

    def _configure_toc_style(name: str, level_key: str, east_asia: str, size_pt: float):
        cfg = dict(toc_cfg.get(level_key, {}))
        try:
            st = doc.styles[name]
        except Exception:
            return
        st.font.size = Pt(float(cfg.get("size_pt", size_pt)))
        st.font.bold = bool(cfg.get("bold", False))
        set_style_rfonts(st, east_asia=str(cfg.get("font_cn", east_asia)), ascii_font=str(cfg.get("font_en", "Times New Roman")))
        set_style_color_black(st)
        pf = st.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(line_spacing_pt)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)

    _configure_toc_style("TOC 1", "1", east_asia="SimHei", size_pt=14)
    _configure_toc_style("TOC 2", "2", east_asia="SimSun", size_pt=12)
    _configure_toc_style("TOC 3", "3", east_asia="SimSun", size_pt=12)

    cap = doc.styles.add_style("FigureCaption", 1) if "FigureCaption" not in doc.styles else doc.styles["FigureCaption"]
    fig_cap = dict(captions_cfg.get("figure", {}))
    cap.font.size = Pt(float(fig_cap.get("size_pt", 12.0)))
    cap.font.bold = bool(fig_cap.get("bold", True))
    set_style_rfonts(cap, east_asia=str(fig_cap.get("font_cn", "SimHei")), ascii_font=str(fig_cap.get("font_en", "Times New Roman")))
    set_style_color_black(cap)
    cap_pf = cap.paragraph_format
    cap_pf.alignment = alignment_from_name(str(fig_cap.get("align", "center")))
    cap_pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    cap_pf.line_spacing = Pt(float(fig_cap.get("line_spacing_pt", line_spacing_pt)))
    cap_pf.space_before = Pt(0)
    cap_pf.space_after = Pt(0)

    tcap = doc.styles.add_style("TableCaption", 1) if "TableCaption" not in doc.styles else doc.styles["TableCaption"]
    tbl_cap = dict(captions_cfg.get("table", {}))
    tcap.font.size = Pt(float(tbl_cap.get("size_pt", 12.0)))
    tcap.font.bold = bool(tbl_cap.get("bold", True))
    set_style_rfonts(tcap, east_asia=str(tbl_cap.get("font_cn", "SimHei")), ascii_font=str(tbl_cap.get("font_en", "Times New Roman")))
    set_style_color_black(tcap)
    tcap_pf = tcap.paragraph_format
    tcap_pf.alignment = alignment_from_name(str(tbl_cap.get("align", "center")))
    tcap_pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    tcap_pf.line_spacing = Pt(float(tbl_cap.get("line_spacing_pt", line_spacing_pt)))
    tcap_pf.space_before = Pt(0)
    tcap_pf.space_after = Pt(0)


def _apply_body_paragraph_format(
    paragraph,
    *,
    use_template_body_styles: bool,
    line_spacing_pt: float,
    body_first_line_indent_pt: float,
    indent: bool = True,
):
    if use_template_body_styles:
        if not indent:
            paragraph.paragraph_format.first_line_indent = Pt(0)
        return
    pf = paragraph.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(line_spacing_pt)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(body_first_line_indent_pt) if indent else Pt(0)


def _fix_zoom_percent(doc) -> None:
    settings = doc.settings.element
    zoom = settings.find(qn("w:zoom"))
    if zoom is None:
        zoom = OxmlElement("w:zoom")
        zoom.set(qn("w:val"), "bestFit")
        settings.insert(0, zoom)
    if zoom.get(qn("w:percent")) is None:
        zoom.set(qn("w:percent"), "100")


def _ensure_update_fields_on_open(doc) -> None:
    settings = doc.settings.element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        settings.append(update)
    else:
        update.set(qn("w:val"), "true")
