from __future__ import annotations

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def _paragraph_style_name(paragraph) -> str:
    try:
        return str(paragraph.style.name or "").strip().casefold()
    except Exception:
        return ""


def _is_template_content_start(paragraph) -> bool:
    style_name = _paragraph_style_name(paragraph)
    if style_name in {"heading 1", "heading1"}:
        return True
    text = " ".join((paragraph.text or "").split())
    return text in {"摘 要", "Abstract", "目 录", "1 绪论"}


def _paragraph_has_sectpr(paragraph) -> bool:
    p_pr = paragraph._p.find(qn("w:pPr"))
    if p_pr is None:
        return False
    return p_pr.find(qn("w:sectPr")) is not None


def _prepare_template_body(doc: Document):
    summary_start = next((paragraph for paragraph in doc.paragraphs if " ".join((paragraph.text or "").split()) == "摘 要"), None)
    if summary_start is None:
        summary_start = next((paragraph for paragraph in doc.paragraphs if _is_template_content_start(paragraph)), None)
    if summary_start is None:
        raise RuntimeError("template_docx must contain a visible 摘要 or other content start marker")

    body = doc._element.body
    body_children = list(body)
    try:
        summary_index = body_children.index(summary_start._p)
    except ValueError as exc:
        raise RuntimeError("failed to resolve template_docx front-matter anchors") from exc

    body_anchor = None
    anchor_index = None
    for paragraph in doc.paragraphs:
        if not _paragraph_has_sectpr(paragraph):
            continue
        try:
            paragraph_index = body_children.index(paragraph._p)
        except ValueError:
            continue
        if paragraph_index > summary_index:
            body_anchor = paragraph
            anchor_index = paragraph_index
            break

    front_clear_end = anchor_index if anchor_index is not None else len(body_children)
    for child in body_children[summary_index:front_clear_end]:
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)

    if body_anchor is not None:
        body_children = list(body)
        anchor_index = body_children.index(body_anchor._p)
        for child in body_children[anchor_index + 1 :]:
            if child.tag == qn("w:sectPr"):
                continue
            body.remove(child)

    return body_anchor


def _move_appended_nodes_before_anchor(doc: Document, anchor_paragraph) -> None:
    body = doc._element.body
    body_children = list(body)
    try:
        anchor_index = body_children.index(anchor_paragraph._p)
    except ValueError as exc:
        raise RuntimeError("template_docx insertion anchor disappeared during rebuild") from exc

    tail_sectpr_index = next((idx for idx, child in reversed(list(enumerate(body_children))) if child.tag == qn("w:sectPr")), None)
    if tail_sectpr_index is None:
        raise RuntimeError("template_docx body is missing the trailing sectPr")

    movable = body_children[anchor_index + 1 : tail_sectpr_index]
    for child in movable:
        body.remove(child)
        anchor_paragraph._p.addprevious(child)


def _create_base_document(template_docx) -> Document:
    if template_docx is None:
        return Document()
    if not template_docx.exists():
        raise FileNotFoundError(f"template_docx not found: {template_docx}")
    return Document(str(template_docx))


def _clear_paragraph(paragraph) -> None:
    p = paragraph._element
    for child in list(p):
        p.remove(child)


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


def _force_style_element_color_black_by_id(doc: Document, style_id: str) -> None:
    for style_el in doc.styles.element.findall(qn("w:style")):
        if style_el.get(qn("w:styleId")) != style_id:
            continue
        rpr = style_el.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            style_el.append(rpr)
        _force_rpr_color_black(rpr)
        return
