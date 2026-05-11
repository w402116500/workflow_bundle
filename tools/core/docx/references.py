from __future__ import annotations

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

from core.docx.markdown_rules import _format_cite_no, _match_reference_entry, _strip_reference_url


def _make_superscript_rpr(font_size_half_pt: str = "21"):
    rpr = OxmlElement("w:rPr")

    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:eastAsia"), "SimSun")
    rfonts.set(qn("w:ascii"), "Times New Roman")
    rfonts.set(qn("w:hAnsi"), "Times New Roman")
    rfonts.set(qn("w:cs"), "Times New Roman")
    rpr.append(rfonts)

    v = OxmlElement("w:vertAlign")
    v.set(qn("w:val"), "superscript")
    rpr.append(v)

    u = OxmlElement("w:u")
    u.set(qn("w:val"), "none")
    rpr.append(u)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "000000")
    rpr.append(color)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), font_size_half_pt)
    rpr.append(sz)
    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), font_size_half_pt)
    rpr.append(sz_cs)

    return rpr


def _add_bookmark(paragraph, name: str, bookmark_state: dict | None = None):
    state = bookmark_state if bookmark_state is not None else getattr(_add_bookmark, "_state", None)
    if state is None:
        state = {"next_id": 1}
        setattr(_add_bookmark, "_state", state)
    bid = state["next_id"]
    state["next_id"] = bid + 1

    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bid))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bid))

    p = paragraph._p
    ppr = p.find(qn("w:pPr"))
    insert_at = 1 if ppr is not None else 0
    p.insert(insert_at, start)
    p.append(end)


def _add_bookmark_on_run(run, name: str, bookmark_state: dict):
    bid = bookmark_state["next_id"]
    bookmark_state["next_id"] = bid + 1

    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bid))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bid))

    r = run._r
    p = r.getparent()
    idx = p.index(r)
    p.insert(idx, start)
    p.insert(idx + 2, end)


def _add_ref_field(paragraph, bookmark_name: str, display_text: str):
    p = paragraph._p

    r1 = OxmlElement("w:r")
    r1.append(_make_superscript_rpr())
    fc_begin = OxmlElement("w:fldChar")
    fc_begin.set(qn("w:fldCharType"), "begin")
    r1.append(fc_begin)
    p.append(r1)

    r2 = OxmlElement("w:r")
    r2.append(_make_superscript_rpr())
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" REF {bookmark_name} \\h "
    r2.append(instr)
    p.append(r2)

    r3 = OxmlElement("w:r")
    r3.append(_make_superscript_rpr())
    fc_sep = OxmlElement("w:fldChar")
    fc_sep.set(qn("w:fldCharType"), "separate")
    r3.append(fc_sep)
    p.append(r3)

    r4 = OxmlElement("w:r")
    r4.append(_make_superscript_rpr())
    t = OxmlElement("w:t")
    t.text = display_text
    r4.append(t)
    p.append(r4)

    r5 = OxmlElement("w:r")
    r5.append(_make_superscript_rpr())
    fc_end = OxmlElement("w:fldChar")
    fc_end.set(qn("w:fldCharType"), "end")
    r5.append(fc_end)
    p.append(r5)


def _add_superscript_text(paragraph, text: str, *, set_run_rfonts, set_run_color_black) -> None:
    run = paragraph.add_run(text)
    run.font.superscript = True
    run.font.size = Pt(10.5)
    run.font.size = Pt(10.5)
    set_run_rfonts(run, east_asia="SimSun", ascii_font="Times New Roman")
    set_run_color_black(run)


def _clear_paragraph_content(paragraph) -> None:
    p = paragraph._p
    for child in list(p):
        if child.tag == qn("w:pPr"):
            continue
        p.remove(child)


def _make_field_rpr(
    *,
    font_size_pt: float = 12,
    east_asia: str = "SimSun",
    ascii_font: str = "Times New Roman",
    bold: bool = False,
):
    rpr = OxmlElement("w:rPr")

    bold_el = OxmlElement("w:b")
    bold_el.set(qn("w:val"), "1" if bold else "0")
    rpr.append(bold_el)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "000000")
    rpr.append(color)

    size_half_pt = str(int(round(font_size_pt * 2)))
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), size_half_pt)
    rpr.append(sz)

    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), size_half_pt)
    rpr.append(sz_cs)

    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:eastAsia"), east_asia)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:cs"), ascii_font)
    rpr.append(rfonts)

    return rpr


def _append_simple_field(
    paragraph,
    instruction: str,
    *,
    display_text: str = "",
    font_size_pt: float = 12,
    east_asia: str = "SimSun",
    ascii_font: str = "Times New Roman",
    bold: bool = False,
) -> None:
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instruction)
    fld.set(qn("w:dirty"), "true")

    run = OxmlElement("w:r")
    run.append(
        _make_field_rpr(
            font_size_pt=font_size_pt,
            east_asia=east_asia,
            ascii_font=ascii_font,
            bold=bold,
        )
    )
    if display_text:
        text = OxmlElement("w:t")
        text.text = display_text
        run.append(text)
    fld.append(run)
    paragraph._p.append(fld)


def _configure_page_number_footers(doc, *, using_template_docx: bool) -> None:
    if using_template_docx:
        return
    for idx, section in enumerate(doc.sections):
        footer = section.footer
        if idx > 0 and footer.is_linked_to_previous:
            footer.is_linked_to_previous = False
            footer = section.footer
        paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        _clear_paragraph_content(paragraph)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.line_spacing = 1.0
        _append_simple_field(
            paragraph,
            "PAGE \\* MERGEFORMAT",
            display_text="1",
            font_size_pt=10.5,
            east_asia="Times New Roman",
            ascii_font="Times New Roman",
        )


def _add_reference_paragraph(
    doc,
    text: str,
    bookmark_state: dict,
    *,
    apply_body_paragraph_format,
    style_reference_run,
) -> None:
    m = _match_reference_entry(text)
    ref_no = m.group(1) if m else None
    p = doc.add_paragraph()
    apply_body_paragraph_format(p, indent=False)
    if ref_no:
        rest = _strip_reference_url(text.strip()[m.end():].lstrip())
        r_no = p.add_run(_format_cite_no(ref_no))
        style_reference_run(r_no)
        _add_bookmark_on_run(r_no, f"ref_{ref_no}", bookmark_state)

        if rest:
            r_rest = p.add_run(" " + rest)
            style_reference_run(r_rest)
    else:
        r = p.add_run(_strip_reference_url(text.strip()))
        style_reference_run(r)
