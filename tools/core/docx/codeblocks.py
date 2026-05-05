from __future__ import annotations

import os
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.shared import Pt

from core.shared.code_image_renderer import (
    build_bundled_font_candidates,
    prepare_code_image_layout,
    render_prepared_code_lines_image,
    split_code_image_lines,
)


def _render_code_images(
    code_lines: list[str],
    output_path: Path,
    *,
    font_size: int,
    code_render_font_env_var: str,
    code_render_bundled_font_relative_paths: list[Path],
    code_render_font_path_candidates: list[Path],
    code_render_max_content_width_px: int,
    code_render_max_display_height_mm: float,
    code_render_mm_per_px: float,
    code_render_image_pad_y_px: int,
    code_render_line_pad_px: int,
    code_render_border_px: int,
    code_render_image_pad_x_px: int,
    code_render_fixed_canvas_width_px: int,
) -> list[Path]:
    font_candidates: list[Path] = []
    custom_font = os.environ.get(code_render_font_env_var, "").strip()
    if custom_font:
        font_candidates.append(Path(custom_font))
    font_candidates.extend(build_bundled_font_candidates(Path(__file__), code_render_bundled_font_relative_paths))
    font_candidates.extend(code_render_font_path_candidates)

    layout = prepare_code_image_layout(
        code_lines,
        font_candidates=font_candidates,
        font_size=font_size,
        max_content_width_px=code_render_max_content_width_px,
    )

    max_image_height_px = max(240, int(round(code_render_max_display_height_mm / code_render_mm_per_px)))
    chunks = split_code_image_lines(
        layout,
        padding_y=code_render_image_pad_y_px,
        line_pad=code_render_line_pad_px,
        border_px=code_render_border_px,
        max_image_height_px=max_image_height_px,
    )

    rendered_paths: list[Path] = []
    stem = output_path.stem
    suffix = output_path.suffix or ".png"
    for idx, chunk_lines in enumerate(chunks, start=1):
        chunk_path = output_path if len(chunks) == 1 else output_path.with_name(f"{stem}_part{idx}{suffix}")
        render_prepared_code_lines_image(
            chunk_lines,
            chunk_path,
            font=layout.font,
            padding_x=code_render_image_pad_x_px,
            padding_y=code_render_image_pad_y_px,
            line_pad=code_render_line_pad_px,
            border_px=code_render_border_px,
            fixed_canvas_width_px=code_render_fixed_canvas_width_px,
        )
        rendered_paths.append(chunk_path)
    return rendered_paths


def _add_text_code_block(
    doc,
    code_lines: list[str],
    *,
    code_cfg: dict[str, object],
    line_spacing_pt: float,
    normalize_code_line_text,
    set_run_rfonts,
    set_run_color_black,
) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent = Pt(float(code_cfg.get("left_indent_pt", 10.0)))
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(float(code_cfg.get("space_before_pt", 6.0)))
    pf.space_after = Pt(float(code_cfg.get("space_after_pt", 6.0)))
    if str(code_cfg.get("line_spacing", "single") or "single").strip().lower() == "single":
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    else:
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(float(code_cfg.get("line_spacing_pt", line_spacing_pt)))

    font_cn = str(code_cfg.get("font_cn", "SimSun") or "SimSun")
    font_en = str(code_cfg.get("font_en", "Times New Roman") or "Times New Roman")
    font_size = Pt(float(code_cfg.get("size_pt", 10.5)))
    tab_size = int(code_cfg.get("tab_size", 4) or 4)

    for index, line in enumerate(code_lines):
        run = p.add_run(normalize_code_line_text(line, tab_size))
        run.font.size = font_size
        run.font.bold = False
        run.font.italic = False
        run.font.name = font_en
        set_run_rfonts(run, east_asia=font_cn, ascii_font=font_en)
        set_run_color_black(run)
        if index < len(code_lines) - 1:
            run.add_break()
