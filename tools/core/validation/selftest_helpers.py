from __future__ import annotations

import re
from pathlib import Path


def now_iso(now_fn) -> str:
    return now_fn().astimezone().isoformat(timespec="seconds")


def slugify_name(text: str) -> str:
    slug = re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower()
    return slug or "selftest"


def tail_lines(text: str, limit: int = 20) -> list[str]:
    lines = [line for line in text.splitlines() if line.strip()]
    return lines[-limit:]


def figure_no_slug(text: str) -> str:
    slug = re.sub(r"[^0-9A-Za-z]+", "-", str(text)).strip("-").lower()
    return slug or "figure"


def default_er_output_name(figure_no: str) -> str:
    return f"generated/fig{figure_no_slug(figure_no)}-er-diagram.png"


def default_plantuml_output_name(figure_no: str) -> str:
    return f"generated/fig{figure_no_slug(figure_no)}-plantuml.png"


def default_static_output_name(figure_no: str) -> str:
    return f"generated/fig{figure_no_slug(figure_no)}-static.png"


def enabled_er_specs(config: dict) -> dict[str, dict]:
    raw = config.get("er_figure_specs") or {}
    if not isinstance(raw, dict):
        return {}
    enabled: dict[str, dict] = {}
    for raw_figure_no, raw_spec in raw.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no or not isinstance(raw_spec, dict) or raw_spec.get("enabled", True) is False:
            continue
        enabled[figure_no] = raw_spec
    return enabled


def enabled_plantuml_specs(config: dict) -> dict[str, dict]:
    raw = config.get("plantuml_figure_specs") or {}
    if not isinstance(raw, dict):
        return {}
    enabled: dict[str, dict] = {}
    for raw_figure_no, raw_spec in raw.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no or not isinstance(raw_spec, dict) or raw_spec.get("enabled", True) is False:
            continue
        enabled[figure_no] = raw_spec
    return enabled


def enabled_static_specs(config: dict) -> dict[str, dict]:
    raw = config.get("static_figure_specs") or {}
    if not isinstance(raw, dict):
        return {}
    enabled: dict[str, dict] = {}
    for raw_figure_no, raw_spec in raw.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no or not isinstance(raw_spec, dict) or raw_spec.get("enabled", True) is False:
            continue
        enabled[figure_no] = raw_spec
    return enabled


def iter_generic_scope_files(root: Path, *, generic_scope_text_suffixes: set[str]) -> list[Path]:
    candidates: list[Path] = []
    for relative in ("tools", "workflow", "docs", "README.md", "CHANGELOG.md", "VERSION", "AGENTS.md"):
        path = root / relative
        if not path.exists():
            continue
        if path.is_file():
            candidates.append(path)
            continue
        for file_path in sorted(path.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.name in {"task_plan.md", "findings.md", "progress.md"}:
                continue
            if file_path.suffix.lower() not in generic_scope_text_suffixes:
                continue
            candidates.append(file_path)
    return candidates


def scan_generic_scope_markers(root: Path, *, generic_scope_prohibited_markers: tuple[str, ...], generic_scope_text_suffixes: set[str]) -> list[dict[str, str]]:
    hits: list[dict[str, str]] = []
    template_dir = root / "workflow" / "templates" / "docx"
    if template_dir.exists():
        hits.append({"path": str(template_dir), "marker": "workflow/templates/" + "docx"})
    for path in iter_generic_scope_files(root, generic_scope_text_suffixes=generic_scope_text_suffixes):
        text = path.read_text(encoding="utf-8", errors="replace")
        for marker in generic_scope_prohibited_markers:
            if marker in text:
                hits.append({"path": str(path), "marker": marker})
    return hits
