from __future__ import annotations

import hashlib
import re
import zipfile
from pathlib import Path

from docx import Document as DocxDocument
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


def inspect_docx_xml(docx_path: Path) -> str:
    with zipfile.ZipFile(docx_path) as zf:
        return zf.read("word/document.xml").decode("utf-8", errors="replace")


def inspect_docx_part(docx_path: Path, member: str) -> str:
    with zipfile.ZipFile(docx_path) as zf:
        return zf.read(member).decode("utf-8", errors="replace")


def docx_paragraph_xml_for_text(docx_xml: str, text: str) -> str:
    for paragraph_xml in re.findall(r"<w:p\b.*?</w:p>", docx_xml, flags=re.DOTALL):
        if text in paragraph_xml:
            return paragraph_xml
    return ""


def duplicate_bookmark_start_ids(docx_xml: str) -> list[str]:
    ids = re.findall(r'<w:bookmarkStart\b[^>]*w:id="(\d+)"', docx_xml)
    return sorted({item for item in ids if ids.count(item) > 1}, key=lambda item: int(item))


def sha1_path(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def create_template_fixture_docx(path: Path) -> None:
    doc = DocxDocument()
    section = doc.sections[0]
    section.header.paragraphs[0].text = "自测试模板页眉"

    figure_caption = doc.styles.add_style("FigureCaption", 1) if "FigureCaption" not in doc.styles else doc.styles["FigureCaption"]
    figure_caption.font.size = Pt(12)
    figure_caption.font.bold = True
    figure_caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    table_caption = doc.styles.add_style("TableCaption", 1) if "TableCaption" not in doc.styles else doc.styles["TableCaption"]
    table_caption.font.size = Pt(12)
    table_caption.font.bold = True
    table_caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    template_bookmark_paragraph = doc.add_paragraph("自测试模板声明页")
    bookmark_start = OxmlElement("w:bookmarkStart")
    bookmark_start.set(qn("w:id"), "1")
    bookmark_start.set(qn("w:name"), "_TocSelftest")
    bookmark_end = OxmlElement("w:bookmarkEnd")
    bookmark_end.set(qn("w:id"), "1")
    template_bookmark_paragraph._p.insert(0, bookmark_start)
    template_bookmark_paragraph._p.append(bookmark_end)
    doc.add_page_break()
    doc.add_paragraph("摘 要", style="Heading 1")
    doc.add_paragraph("旧模板摘要占位")
    doc.add_section(WD_SECTION_START.NEW_PAGE)
    doc.add_paragraph("1 绪论", style="Heading 1")
    doc.add_paragraph("旧模板正文占位")
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)


def extract_docx_image_extents_cm(docx_xml: str) -> list[tuple[float, float]]:
    matches = re.findall(r'<wp:extent cx="(\d+)" cy="(\d+)"', docx_xml)
    return [(int(cx) / 360000.0, int(cy) / 360000.0) for cx, cy in matches]
