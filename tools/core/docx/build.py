from __future__ import annotations

import argparse
import csv
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from core.docx.assets import _process_image, _resolve_markdown_image_source
from core.docx.blocks import (
    _add_caption_paragraph,
    _add_code_image_paragraph,
    _add_image_with_caption,
    _add_table,
    _apply_three_line_table,
    _append_figure_item,
    _apply_table_cell_styles,
    _clear_table_style,
)
from core.docx.codeblocks import _add_text_code_block, _render_code_images
from core.docx.front_matter import (
    _add_front_matter_abstract,
    _add_front_matter_toc,
    _add_keywords_paragraph,
    _add_title,
    _add_toc,
)
from core.docx.formatting import (
    _add_field_run,
    _alignment_from_name,
    _apply_body_paragraph_format,
    _apply_header_footer,
    _configure_page,
    _configure_styles,
    _ensure_update_fields_on_open,
    _fix_zoom_percent,
    _set_run_color_black,
    _set_run_rfonts,
    _set_style_color_black,
    _set_style_rfonts,
)
from core.docx.markdown_rules import (
    CITE_RE,
    INVALID_FIGURE_REF_RE,
    INVALID_TABLE_REF_RE,
    _format_cite_no,
    _is_center_title,
    _match_reference_entry,
    _read_markdown_abstract,
    _strip_markdown_inline_markup,
    _validate_two_level_figure_table_line,
)
from core.docx.parser import ParserContext, _collect_reference_numbers, _parse_md_and_add, _resolve_numbered_figure_override
from core.docx.references import (
    _add_ref_field,
    _add_reference_paragraph,
    _add_superscript_text,
    _configure_page_number_footers,
)
from core.docx.template_mode import (
    _clear_paragraph,
    _create_base_document,
    _force_rpr_color_black,
    _force_style_element_color_black_by_id,
    _move_appended_nodes_before_anchor,
    _prepare_template_body,
)
from core.docx.text import (
    _add_body_text_paragraph as _text_add_body_text_paragraph,
    _add_markdown_heading_paragraph as _text_add_markdown_heading_paragraph,
    _add_markdown_list_paragraph as _text_add_markdown_list_paragraph,
    _add_text_with_cite_links as _text_add_text_with_cite_links,
    _style_reference_run as _text_style_reference_run,
    _style_simsun_times_body_run as _text_style_simsun_times_body_run,
)
from core.docx.text import (
    _add_body_text_paragraph,
    _add_exact_line_spacing_paragraph,
    _add_markdown_heading_paragraph,
    _add_markdown_list_paragraph,
    _add_text_with_cite_links,
    _style_reference_run,
    _style_simsun_times_body_run,
)
from core.document_format import (
    FIGURE_TABLE_NUMBER_TOKEN_RE,
    INVALID_FIGURE_TABLE_NUMBER_RE,
    normalize_caption_text,
    normalize_inline_reference_text,
    normalize_internal_figure_number,
    resolve_document_format,
)

WORKSPACE_DEFAULT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = None


LINE_SPACING_PT = 23
TITLE_SPACING_HALF_LINE = LINE_SPACING_PT / 2
BODY_FIRST_LINE_INDENT_PT = 24


TABLE_CAPTION_RE = re.compile(rf"^表{FIGURE_TABLE_NUMBER_TOKEN_RE}\s+.+")
FIG_CAPTION_RE = re.compile(rf"^图{FIGURE_TABLE_NUMBER_TOKEN_RE}\s+.+")


DEFAULT_CHAPTER_ORDER = [
    "01-绪论.md",
    "02-系统开发工具及技术介绍.md",
    "03-需求分析.md",
    "04-系统设计.md",
    "05-系统实现.md",
    "06-系统测试.md",
    "07-结论与展望.md",
    "08-致谢.md",
    "REFERENCES.md",
]
DEFAULT_KEYWORDS_CN = "系统设计；系统实现；软件工程；本科毕业设计；计算机应用"
DEFAULT_KEYWORDS_EN = "system design; system implementation; software engineering; undergraduate thesis; computer application"
CODE_RENDER_FONT_ENV_VAR = "THESIS_CODE_SCREENSHOT_FONT"
CODE_RENDER_FONT_SIZE_PX = 13
CODE_RENDER_BORDER_PX = 1
CODE_RENDER_IMAGE_PAD_X_PX = 12
CODE_RENDER_IMAGE_PAD_Y_PX = 10
CODE_RENDER_LINE_PAD_PX = 0
CODE_RENDER_PARAGRAPH_LEFT_INDENT_PT = 10
CODE_RENDER_MM_PER_PX = 0.25
CODE_RENDER_MAX_DISPLAY_WIDTH_MM = 148.0
CODE_RENDER_MAX_DISPLAY_HEIGHT_MM = 135.0
CODE_RENDER_MAX_CONTENT_WIDTH_PX = max(
    240,
    int(round(CODE_RENDER_MAX_DISPLAY_WIDTH_MM / CODE_RENDER_MM_PER_PX))
    - (CODE_RENDER_IMAGE_PAD_X_PX * 2)
    - (CODE_RENDER_BORDER_PX * 2),
)
CODE_RENDER_FIXED_CANVAS_WIDTH_PX = CODE_RENDER_MAX_CONTENT_WIDTH_PX
CODE_RENDER_BUNDLED_FONT_RELATIVE_PATHS = [
    Path("assets/fonts/sarasa-mono-sc/SarasaMonoSC-Regular.ttf"),
    Path("assets/fonts/siyuan-heiti/SourceHanSansSC-Regular-2.otf"),
]
CODE_RENDER_FONT_PATH_CANDIDATES = [
    Path("C:/Windows/Fonts/consola.ttf"),
    Path("C:/Windows/Fonts/consolab.ttf"),
    Path("C:/Windows/Fonts/Consolas.ttf"),
    Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
    Path("/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf"),
    Path("C:/Windows/Fonts/msyh.ttc"),
    Path("C:/Windows/Fonts/msyhbd.ttc"),
    Path("C:/Windows/Fonts/Deng.ttf"),
    Path("C:/Windows/Fonts/simsun.ttc"),
    Path("C:/Windows/Fonts/simsunb.ttf"),
    Path("C:/Windows/Fonts/Arial.ttf"),
]
CODE_BLOCK_TEXT_STYLE_PRESETS: dict[str, dict[str, object]] = {
    "plain-paper": {
        "font_cn": "SimSun",
        "font_en": "Times New Roman",
        "size_pt": 10.5,
        "line_spacing": "single",
        "left_indent_pt": 10.0,
        "space_before_pt": 6.0,
        "space_after_pt": 6.0,
        "tab_size": 4,
    },
    "mono-block": {
        "font_cn": "SimSun",
        "font_en": "Consolas",
        "size_pt": 10.5,
        "line_spacing": "single",
        "left_indent_pt": 10.0,
        "space_before_pt": 6.0,
        "space_after_pt": 6.0,
        "tab_size": 4,
    },
}


def _resolve_default_config_path(config_path: Path | None = None) -> Path:
    if config_path:
        return Path(config_path).resolve()

    if WORKSPACE_DEFAULT_ROOT.name == "workflow_bundle":
        active_pointer = WORKSPACE_DEFAULT_ROOT / "workflow" / "configs" / "active_workspace.json"
    else:
        active_pointer = WORKSPACE_DEFAULT_ROOT / "workflow_bundle" / "workflow" / "configs" / "active_workspace.json"

    if not active_pointer.exists():
        raise FileNotFoundError(
            "No active workspace configured. Run `python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace.json>` first."
        )

    payload = json.loads(active_pointer.read_text(encoding="utf-8"))
    raw_path = str(payload.get("config_path") or "").strip()
    if not raw_path:
        raise FileNotFoundError(f"Active workspace pointer is invalid: {active_pointer}")
    resolved = Path(raw_path)
    if not resolved.is_absolute():
        base_root = WORKSPACE_DEFAULT_ROOT.parent if WORKSPACE_DEFAULT_ROOT.name == "workflow_bundle" else WORKSPACE_DEFAULT_ROOT
        resolved = (base_root / resolved).resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"Active workspace config does not exist: {resolved}")
    return resolved


@dataclass
class FigureItem:
    caption: str
    source_path: Path
    processed_path: Path
    show_caption: bool = True
    inserted_page: int | None = None


@dataclass
class BuildSettings:
    workspace_root: Path
    config_path: Path | None
    input_dir: Path
    diagram_dir: Path
    output_dir: Path
    output_docx: Path
    processed_img_dir: Path
    figure_log: Path
    reference_file: str
    abstract_cn_file: str
    abstract_en_file: str
    chapter_order: list[str]
    default_keywords_cn: str
    default_keywords_en: str
    figure_map: dict[str, tuple[str, Path]]
    document_format: dict[str, object]
    template_docx: Path | None


def _resolve_path(base: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (base / path).resolve()


def _resolve_optional_path(base: Path, raw_path: str | None, fallback: Path) -> Path:
    if not raw_path:
        return fallback
    return _resolve_path(base, raw_path)


def _resolve_output_member(base: Path, raw_path: str | None, fallback_name: str) -> Path:
    if not raw_path:
        return base / fallback_name
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return base / path


def _default_settings(workspace_root: Path | None = None) -> BuildSettings:
    root = (workspace_root or WORKSPACE_DEFAULT_ROOT).resolve()
    diagram_dir = root / "docs" / "images"
    output_dir = root / "word_output"
    return BuildSettings(
        workspace_root=root,
        config_path=None,
        input_dir=root / "polished_v3",
        diagram_dir=diagram_dir,
        output_dir=output_dir,
        output_docx=output_dir / "论文_润色版_规范排版_含配图_v29.docx",
        processed_img_dir=output_dir / "processed_images",
        figure_log=output_dir / "figure_insert_log_v29.csv",
        reference_file="REFERENCES.md",
        abstract_cn_file="00-摘要.md",
        abstract_en_file="00-Abstract.md",
        chapter_order=list(DEFAULT_CHAPTER_ORDER),
        default_keywords_cn=DEFAULT_KEYWORDS_CN,
        default_keywords_en=DEFAULT_KEYWORDS_EN,
        figure_map={
            "3.1": ("图3.1 系统用例图", diagram_dir / "image.png"),
            "4.1": ("图4.1 系统总体架构图", diagram_dir / "image-5.png"),
            "4.2": ("图4.2 数据库E-R图", diagram_dir / "image-4.png"),
            "4.3": ("图4.3 核心业务处理流程图", diagram_dir / "image-2.png"),
            "4.4": ("图4.4 授权撤销权限校验流程图", diagram_dir / "image-6.png"),
            "4.5": ("图4.5 带权限查询与审计追溯流程图", diagram_dir / "image-3.png"),
            "5.1": ("图5.1 系统功能结构图", diagram_dir / "image-1.png"),
        },
        document_format=resolve_document_format({}),
        template_docx=None,
    )


def _load_settings(config_path: Path | None) -> BuildSettings:
    if config_path is None or not config_path.exists():
        return _default_settings()

    raw = json.loads(config_path.read_text(encoding="utf-8"))
    workspace_root_raw = raw.get("workspace_root")
    workspace_root = (
        _resolve_path(config_path.parent, workspace_root_raw)
        if workspace_root_raw
        else WORKSPACE_DEFAULT_ROOT.resolve()
    )
    defaults = _default_settings(workspace_root)
    build_cfg = raw.get("build", {})
    defaults_cfg = raw.get("defaults", {})
    document_format = resolve_document_format(raw)
    raw_template_docx = str(document_format.get("template_docx", "") or "").strip()
    template_docx = _resolve_path(workspace_root, raw_template_docx) if raw_template_docx else None

    output_dir = _resolve_optional_path(workspace_root, build_cfg.get("output_dir"), defaults.output_dir)
    raw_figure_map = raw.get("figure_map")
    settings = BuildSettings(
        workspace_root=workspace_root,
        config_path=config_path.resolve(),
        input_dir=_resolve_optional_path(workspace_root, build_cfg.get("input_dir"), defaults.input_dir),
        diagram_dir=_resolve_optional_path(workspace_root, build_cfg.get("diagram_dir"), defaults.diagram_dir),
        output_dir=output_dir,
        output_docx=_resolve_output_member(output_dir, build_cfg.get("output_docx"), defaults.output_docx.name),
        processed_img_dir=_resolve_output_member(
            output_dir,
            build_cfg.get("processed_image_dir"),
            defaults.processed_img_dir.name,
        ),
        figure_log=_resolve_output_member(output_dir, build_cfg.get("figure_log"), defaults.figure_log.name),
        reference_file=build_cfg.get("reference_file", defaults.reference_file),
        abstract_cn_file=build_cfg.get("abstract_cn_file", defaults.abstract_cn_file),
        abstract_en_file=build_cfg.get("abstract_en_file", defaults.abstract_en_file),
        chapter_order=list(build_cfg.get("chapter_order") or defaults.chapter_order),
        default_keywords_cn=defaults_cfg.get("keywords_cn", defaults.default_keywords_cn),
        default_keywords_en=defaults_cfg.get("keywords_en", defaults.default_keywords_en),
        # Do not inherit legacy template figures when a workspace config is present.
        # Configured workspaces should opt in only to the figure assets they actually stage.
        figure_map={},
        document_format=document_format,
        template_docx=template_docx,
    )

    for fig_num, fig_cfg in (raw_figure_map or {}).items():
        if not isinstance(fig_cfg, dict):
            continue
        caption = fig_cfg.get("caption")
        path = fig_cfg.get("path")
        if not caption or not path:
            continue
        settings.figure_map[fig_num] = (caption, _resolve_path(workspace_root, path))

    return settings


def _using_template_docx() -> bool:
    return SETTINGS.template_docx is not None


def _template_body_style_source() -> str:
    return _document_format_scalar("template_body_style_source", "template")


def _use_workflow_body_styles() -> bool:
    if not _using_template_docx():
        return True
    return _template_body_style_source() in {"workflow", "profile", "document_format"}


def _use_template_body_styles() -> bool:
    return _using_template_docx() and not _use_workflow_body_styles()


def _flush_to_template_anchor(doc: Document, template_body_anchor) -> None:
    if template_body_anchor is not None:
        _move_appended_nodes_before_anchor(doc, template_body_anchor)


def _next_bookmark_id(doc: Document) -> int:
    max_id = 0
    for node in doc._element.iter(qn("w:bookmarkStart")):
        raw = node.get(qn("w:id"))
        try:
            max_id = max(max_id, int(raw))
        except (TypeError, ValueError):
            continue
    return max_id + 1


def _clear_paragraph_numbering(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    num_pr = p_pr.find(qn("w:numPr"))
    if num_pr is not None:
        p_pr.remove(num_pr)


def _validate_workspace_caption_numbering(md_files: list[Path]) -> None:
    for path in md_files:
        for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            _validate_two_level_figure_table_line(line, str(path), idx)


def _validate_docx_caption_numbering(docx_path: Path) -> None:
    with zipfile.ZipFile(docx_path) as archive:
        document_xml = archive.read("word/document.xml").decode("utf-8", "ignore")
    _validate_two_level_figure_table_line(document_xml, str(docx_path), 1)


SETTINGS = _default_settings()


def _activate_settings(settings: BuildSettings) -> None:
    global SETTINGS
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_img_dir.mkdir(parents=True, exist_ok=True)
    for stale in settings.processed_img_dir.glob("codeblock_*"):
        if stale.is_file():
            stale.unlink()
    SETTINGS = settings


def _document_format() -> dict[str, object]:
    return SETTINGS.document_format


def _document_format_section(name: str) -> dict[str, object]:
    return dict(_document_format().get(name, {}))


def _document_format_scalar(name: str, default: object = "") -> str:
    return str(_document_format().get(name, default) or default).strip().lower()


def _heading_format(level_key: str) -> dict[str, object]:
    return dict(_document_format_section("headings").get(level_key, {}))


def _numbering_format() -> dict[str, object]:
    return _document_format_section("numbering")


def _normalize_figure_caption_text(text: str) -> str:
    return normalize_caption_text(text, "figure", _document_format())


def _normalize_table_caption_text(text: str) -> str:
    return normalize_caption_text(text, "table", _document_format())


def _normalize_inline_reference_value(text: str) -> str:
    return normalize_inline_reference_text(text, _document_format())


def _body_format() -> dict[str, object]:
    return _document_format_section("body")


def _code_block_format() -> dict[str, object]:
    raw = _document_format_section("code_blocks")
    text_style = str(raw.get("text_style", "plain-paper") or "plain-paper").strip().lower()
    preset = dict(CODE_BLOCK_TEXT_STYLE_PRESETS.get(text_style, CODE_BLOCK_TEXT_STYLE_PRESETS["plain-paper"]))
    for key, value in raw.items():
        if key in {"render_mode", "text_style"}:
            continue
        preset[key] = value
    preset["text_style"] = text_style
    return preset


def _line_spacing_pt() -> float:
    body = _body_format()
    return float(body.get("line_spacing_pt", LINE_SPACING_PT))


def _title_spacing_pt() -> float:
    return _line_spacing_pt() / 2


def _body_first_line_indent_pt() -> float:
    body = _body_format()
    return float(body.get("first_line_indent_pt", BODY_FIRST_LINE_INDENT_PT))


def _add_page_break(doc: Document):
    doc.add_page_break()


def _add_section_break(doc: Document):
    doc.add_section(WD_SECTION_START.NEW_PAGE)


def _add_doc_title(doc: Document, text: str, font: str, bold: bool, style: str | None = None):
    return _add_title(
        doc,
        text,
        font,
        bold,
        style=style,
        use_template_body_styles=_use_template_body_styles(),
        heading_cfg=_heading_format("1"),
        line_spacing_pt=_line_spacing_pt(),
        title_spacing_pt=_title_spacing_pt(),
        set_run_rfonts=_set_run_rfonts,
        set_run_color_black=_set_run_color_black,
    )


def _add_keywords_cn(doc: Document, keywords: str):
    body = _body_format()
    body_cn_font = str(body.get("font_cn", "SimSun"))
    body_en_font = str(body.get("font_en", "Times New Roman"))
    _add_keywords_paragraph(
        doc,
        "关键词：",
        keywords,
        label_bold=False,
        label_cn_font="SimHei",
        label_en_font=body_en_font,
        value_cn_font=body_cn_font,
        value_en_font=body_en_font,
        normalize_value=True,
        body_cfg=body,
        line_spacing_pt=_line_spacing_pt(),
        normalize_inline_reference_value=_normalize_inline_reference_value,
        set_run_rfonts=_set_run_rfonts,
        set_run_color_black=_set_run_color_black,
    )


def _add_keywords_en(doc: Document, keywords: str):
    body = _body_format()
    body_en_font = str(body.get("font_en", "Times New Roman"))
    _add_keywords_paragraph(
        doc,
        "Key words: ",
        keywords,
        label_bold=True,
        label_cn_font=body_en_font,
        label_en_font=body_en_font,
        value_cn_font=body_en_font,
        value_en_font=body_en_font,
        normalize_value=False,
        body_cfg=body,
        line_spacing_pt=_line_spacing_pt(),
        normalize_inline_reference_value=_normalize_inline_reference_value,
        set_run_rfonts=_set_run_rfonts,
        set_run_color_black=_set_run_color_black,
    )


def _is_code_screenshot_image(src: Path, alt: str) -> bool:
    path_parts = {part.lower() for part in src.parts}
    alt_text = alt.strip()
    return "code_screenshots" in path_parts or "代码截图" in alt_text


def _read_abstract_file(path: Path) -> tuple[str, str] | None:
    if not path.exists():
        return None
    return _read_markdown_abstract(path.read_text(encoding="utf-8"))


def build():
    doc = _create_base_document(SETTINGS.template_docx)
    template_body_anchor = _prepare_template_body(doc) if _using_template_docx() else None
    _configure_page(
        doc,
        using_template_docx=_using_template_docx(),
        page_cfg=_document_format_section("page"),
    )
    _configure_styles(
        doc,
        use_template_body_styles=_use_template_body_styles(),
        body_cfg=_body_format(),
        headings_cfg=_document_format_section("headings"),
        toc_cfg=_document_format_section("toc"),
        captions_cfg=_document_format_section("captions"),
        line_spacing_pt=_line_spacing_pt(),
        title_spacing_pt=_title_spacing_pt(),
        alignment_from_name=_alignment_from_name,
        set_style_rfonts=_set_style_rfonts,
        set_style_color_black=_set_style_color_black,
        force_style_element_color_black_by_id=_force_style_element_color_black_by_id,
    )
    _fix_zoom_percent(doc)
    _ensure_update_fields_on_open(doc)

    page_state = {"page": 1}
    bookmark_state = {"next_id": _next_bookmark_id(doc)}

    ref_path = SETTINGS.input_dir / SETTINGS.reference_file
    ref_nums = _collect_reference_numbers(ref_path, match_reference_entry=_match_reference_entry)
    parser_ctx = ParserContext(
        settings=SETTINGS,
        add_doc_title=_add_doc_title,
        add_reference_paragraph=lambda _doc, text, bookmark_state: _add_reference_paragraph(
            _doc,
            text,
            bookmark_state,
            apply_body_paragraph_format=lambda paragraph, indent=False: _apply_body_paragraph_format(
                paragraph,
                use_template_body_styles=_use_template_body_styles(),
                line_spacing_pt=_line_spacing_pt(),
                body_first_line_indent_pt=_body_first_line_indent_pt(),
                indent=indent,
            ),
            style_reference_run=lambda run: _text_style_reference_run(run, set_run_rfonts=_set_run_rfonts),
        ),
        add_body_text_paragraph=lambda _doc, text, refs, indent=True: _text_add_body_text_paragraph(
            _doc,
            text,
            refs,
            indent=indent,
            add_text_with_cite_links=lambda paragraph, paragraph_text, paragraph_ref_nums: _text_add_text_with_cite_links(
                paragraph,
                paragraph_text,
                paragraph_ref_nums,
                body_cn_font=str(_body_format().get("font_cn", "SimSun")),
                body_en_font=str(_body_format().get("font_en", "Times New Roman")),
                normalize_inline_reference_value=_normalize_inline_reference_value,
                cite_re=CITE_RE,
                format_cite_no=_format_cite_no,
                add_ref_field=_add_ref_field,
                add_superscript_text=_add_superscript_text,
                set_run_rfonts=_set_run_rfonts,
                set_run_color_black=_set_run_color_black,
            ),
            apply_body_paragraph_format=lambda paragraph, indent=True: _apply_body_paragraph_format(
                paragraph,
                use_template_body_styles=_use_template_body_styles(),
                line_spacing_pt=_line_spacing_pt(),
                body_first_line_indent_pt=_body_first_line_indent_pt(),
                indent=indent,
            ),
        ),
        add_markdown_list_paragraph=lambda _doc, style_name, text, refs: _text_add_markdown_list_paragraph(
            _doc,
            style_name,
            text,
            refs,
            add_exact_line_spacing_paragraph=_add_exact_line_spacing_paragraph,
            line_spacing_pt=_line_spacing_pt(),
            add_text_with_cite_links=lambda paragraph, paragraph_text, paragraph_ref_nums: _text_add_text_with_cite_links(
                paragraph,
                paragraph_text,
                paragraph_ref_nums,
                body_cn_font=str(_body_format().get("font_cn", "SimSun")),
                body_en_font=str(_body_format().get("font_en", "Times New Roman")),
                normalize_inline_reference_value=_normalize_inline_reference_value,
                cite_re=CITE_RE,
                format_cite_no=_format_cite_no,
                add_ref_field=_add_ref_field,
                add_superscript_text=_add_superscript_text,
                set_run_rfonts=_set_run_rfonts,
                set_run_color_black=_set_run_color_black,
            ),
        ),
        add_text_code_block=lambda _doc, code_lines: _add_text_code_block(
            _doc,
            code_lines,
            code_cfg=_code_block_format(),
            line_spacing_pt=_line_spacing_pt(),
            normalize_code_line_text=_normalize_code_line_text,
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
        render_code_images=lambda code_lines, img_path: _render_code_images(
            code_lines,
            img_path,
            font_size=CODE_RENDER_FONT_SIZE_PX,
            code_render_font_env_var=CODE_RENDER_FONT_ENV_VAR,
            code_render_bundled_font_relative_paths=CODE_RENDER_BUNDLED_FONT_RELATIVE_PATHS,
            code_render_font_path_candidates=CODE_RENDER_FONT_PATH_CANDIDATES,
            code_render_max_content_width_px=CODE_RENDER_MAX_CONTENT_WIDTH_PX,
            code_render_max_display_height_mm=CODE_RENDER_MAX_DISPLAY_HEIGHT_MM,
            code_render_mm_per_px=CODE_RENDER_MM_PER_PX,
            code_render_image_pad_y_px=CODE_RENDER_IMAGE_PAD_Y_PX,
            code_render_line_pad_px=CODE_RENDER_LINE_PAD_PX,
            code_render_border_px=CODE_RENDER_BORDER_PX,
            code_render_image_pad_x_px=CODE_RENDER_IMAGE_PAD_X_PX,
            code_render_fixed_canvas_width_px=CODE_RENDER_FIXED_CANVAS_WIDTH_PX,
        ),
        add_code_image_paragraph=_add_code_image_paragraph,
        add_markdown_heading_paragraph=lambda _doc, level_key, style_name, text: _text_add_markdown_heading_paragraph(
            _doc,
            level_key,
            style_name,
            text,
            heading_cfg=_heading_format(level_key),
            use_workflow_body_styles=_use_workflow_body_styles(),
            is_center_title=_is_center_title,
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
            clear_paragraph_numbering=_clear_paragraph_numbering,
        ),
        process_image=lambda src: _process_image(src, processed_img_dir=SETTINGS.processed_img_dir),
        resolve_markdown_image_source=lambda md_path, rel: _resolve_markdown_image_source(
            md_path,
            rel,
            diagram_dir=SETTINGS.diagram_dir,
            workspace_root=SETTINGS.workspace_root,
            output_dir=SETTINGS.output_dir,
            processed_img_dir=SETTINGS.processed_img_dir,
        ),
        append_figure_item=lambda _doc, figures, **kwargs: _append_figure_item(
            _doc,
            figures,
            figure_item_cls=FigureItem,
            add_image_with_caption=lambda __doc, fig: _add_image_with_caption(
                __doc,
                fig,
                normalize_figure_caption_text=_normalize_figure_caption_text,
                add_caption_paragraph=_add_caption_paragraph,
            ),
            **kwargs,
        ),
        add_table=lambda _doc, caption, headers, rows: _add_table(
            _doc,
            caption,
            headers,
            rows,
            normalize_table_caption_text=_normalize_table_caption_text,
            strip_markdown_inline_markup=_strip_markdown_inline_markup,
            add_caption_paragraph=_add_caption_paragraph,
            clear_table_style=_clear_table_style,
            apply_table_cell_styles=lambda table: _apply_table_cell_styles(
                table,
                line_spacing_pt=_line_spacing_pt(),
                style_simsun_times_body_run=lambda run: _text_style_simsun_times_body_run(
                    run,
                    set_run_rfonts=_set_run_rfonts,
                    set_run_color_black=_set_run_color_black,
                ),
            ),
            apply_three_line_table=_apply_three_line_table,
        ),
        is_code_screenshot_image=_is_code_screenshot_image,
        normalize_table_caption_text=_normalize_table_caption_text,
        normalize_figure_caption_text=_normalize_figure_caption_text,
        normalize_inline_reference_value=_normalize_inline_reference_value,
        numbering_format=_numbering_format,
    )

    cn = _read_abstract_file(SETTINGS.input_dir / SETTINGS.abstract_cn_file)
    cn_body = cn[0] if cn else f"（请在此处填写中文摘要正文，行间距固定{int(_line_spacing_pt())}磅。）"
    cn_kw = cn[1] if cn and cn[1] else SETTINGS.default_keywords_cn
    _add_front_matter_abstract(
        doc,
        title_text="摘  要",
        title_font="SimHei",
        title_bold=False,
        style_name="Heading 1",
        body_text=_normalize_inline_reference_value(cn_body),
        keywords=cn_kw,
        template_body_anchor=template_body_anchor,
        page_state=page_state,
        add_title=lambda *args, **kwargs: _add_title(
            *args,
            **kwargs,
            use_template_body_styles=_use_template_body_styles(),
            heading_cfg=_heading_format("1"),
            line_spacing_pt=_line_spacing_pt(),
            title_spacing_pt=_title_spacing_pt(),
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
        add_body_text_paragraph=lambda _doc, text, refs, indent=True: _text_add_body_text_paragraph(
            _doc,
            text,
            refs,
            indent=indent,
            add_text_with_cite_links=lambda paragraph, paragraph_text, paragraph_ref_nums: _text_add_text_with_cite_links(
                paragraph,
                paragraph_text,
                paragraph_ref_nums,
                body_cn_font=str(_body_format().get("font_cn", "SimSun")),
                body_en_font=str(_body_format().get("font_en", "Times New Roman")),
                normalize_inline_reference_value=_normalize_inline_reference_value,
                cite_re=CITE_RE,
                format_cite_no=_format_cite_no,
                add_ref_field=_add_ref_field,
                add_superscript_text=_add_superscript_text,
                set_run_rfonts=_set_run_rfonts,
                set_run_color_black=_set_run_color_black,
            ),
            apply_body_paragraph_format=lambda paragraph, indent=True: _apply_body_paragraph_format(
                paragraph,
                use_template_body_styles=_use_template_body_styles(),
                line_spacing_pt=_line_spacing_pt(),
                body_first_line_indent_pt=_body_first_line_indent_pt(),
                indent=indent,
            ),
        ),
        add_keywords_fn=_add_keywords_cn,
        add_page_break=_add_page_break,
        flush_to_template_anchor=_flush_to_template_anchor,
    )

    en = _read_abstract_file(SETTINGS.input_dir / SETTINGS.abstract_en_file)
    en_body = en[0] if en else "(Fill in the English abstract here.)"
    en_kw = en[1] if en and en[1] else SETTINGS.default_keywords_en
    _add_front_matter_abstract(
        doc,
        title_text="Abstract",
        title_font="Times New Roman",
        title_bold=True,
        style_name="Heading 1",
        body_text=en_body,
        keywords=en_kw,
        template_body_anchor=template_body_anchor,
        page_state=page_state,
        add_title=lambda *args, **kwargs: _add_title(
            *args,
            **kwargs,
            use_template_body_styles=_use_template_body_styles(),
            heading_cfg=_heading_format("1"),
            line_spacing_pt=_line_spacing_pt(),
            title_spacing_pt=_title_spacing_pt(),
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
        add_body_text_paragraph=lambda _doc, text, refs, indent=True: _text_add_body_text_paragraph(
            _doc,
            text,
            refs,
            indent=indent,
            add_text_with_cite_links=lambda paragraph, paragraph_text, paragraph_ref_nums: _text_add_text_with_cite_links(
                paragraph,
                paragraph_text,
                paragraph_ref_nums,
                body_cn_font=str(_body_format().get("font_cn", "SimSun")),
                body_en_font=str(_body_format().get("font_en", "Times New Roman")),
                normalize_inline_reference_value=_normalize_inline_reference_value,
                cite_re=CITE_RE,
                format_cite_no=_format_cite_no,
                add_ref_field=_add_ref_field,
                add_superscript_text=_add_superscript_text,
                set_run_rfonts=_set_run_rfonts,
                set_run_color_black=_set_run_color_black,
            ),
            apply_body_paragraph_format=lambda paragraph, indent=True: _apply_body_paragraph_format(
                paragraph,
                use_template_body_styles=_use_template_body_styles(),
                line_spacing_pt=_line_spacing_pt(),
                body_first_line_indent_pt=_body_first_line_indent_pt(),
                indent=indent,
            ),
        ),
        add_keywords_fn=_add_keywords_en,
        add_page_break=_add_page_break,
        flush_to_template_anchor=_flush_to_template_anchor,
    )

    _add_front_matter_toc(
        doc,
        template_body_anchor=template_body_anchor,
        page_state=page_state,
        using_template_docx=_using_template_docx(),
        add_title=lambda *args, **kwargs: _add_title(
            *args,
            **kwargs,
            use_template_body_styles=_use_template_body_styles(),
            heading_cfg=_heading_format("1"),
            line_spacing_pt=_line_spacing_pt(),
            title_spacing_pt=_title_spacing_pt(),
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
        add_toc=lambda _doc: _add_toc(
            _doc,
            line_spacing_pt=_line_spacing_pt(),
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
        add_page_break=_add_page_break,
        add_section_break=_add_section_break,
        flush_to_template_anchor=_flush_to_template_anchor,
    )

    md_files = [SETTINGS.input_dir / n for n in SETTINGS.chapter_order if (SETTINGS.input_dir / n).exists()]
    if not md_files:
        raise RuntimeError(f"no md files found in: {SETTINGS.input_dir}")
    _validate_workspace_caption_numbering(md_files)

    figures: list[FigureItem] = []
    for idx, f in enumerate(md_files):
        _parse_md_and_add(doc, f, figures, page_state, ref_nums, bookmark_state, ctx=parser_ctx)
        if idx != len(md_files) - 1:
            _add_page_break(doc)
            page_state["page"] += 1

    _configure_page_number_footers(doc, using_template_docx=_using_template_docx())
    _apply_header_footer(
        doc,
        using_template_docx=_using_template_docx(),
        header_footer_cfg=_document_format_section("header_footer"),
        line_spacing_pt=_line_spacing_pt(),
        clear_paragraph=_clear_paragraph,
        set_run_rfonts=_set_run_rfonts,
        set_run_color_black=_set_run_color_black,
        add_field_run=lambda paragraph, instruction: _add_field_run(
            paragraph,
            instruction,
            set_run_rfonts=_set_run_rfonts,
            set_run_color_black=_set_run_color_black,
        ),
    )

    out_docx = SETTINGS.output_docx
    try:
        doc.save(str(out_docx))
    except PermissionError:
        out_docx = SETTINGS.output_dir / f"{SETTINGS.output_docx.stem}_v2{SETTINGS.output_docx.suffix}"
        doc.save(str(out_docx))
    _validate_docx_caption_numbering(out_docx)

    with SETTINGS.figure_log.open("w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["figure_caption", "source_path", "processed_path", "inserted_page"])
        for f in figures:
            w.writerow([f.caption, str(f.source_path), str(f.processed_path), f.inserted_page or ""])
    return out_docx


def resolve_output_docx_path(config_path: Path | None = None, output_name: str | None = None) -> Path:
    settings = _load_settings(_resolve_default_config_path(config_path))
    if output_name:
        settings.output_docx = settings.output_dir / output_name
    return settings.output_docx


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build thesis DOCX from a configured workspace.")
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to workspace config JSON. Defaults to the active workspace pointer.",
    )
    parser.add_argument(
        "--output-name",
        help="Override the output DOCX filename inside the configured output directory.",
    )
    parser.add_argument(
        "--print-output-path",
        action="store_true",
        help="Print the resolved output DOCX path and exit without building.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> Path | None:
    args = _parse_args(argv)
    settings = _load_settings(_resolve_default_config_path(args.config))
    if args.output_name:
        settings.output_docx = settings.output_dir / args.output_name
    _activate_settings(settings)

    if args.print_output_path:
        print(SETTINGS.output_docx)
        return SETTINGS.output_docx

    return build()


if __name__ == "__main__":
    main()
