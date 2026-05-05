from __future__ import annotations

import re
from typing import Mapping


NUMBER_TOKEN_RE = r"\d+(?:[.-]\d+)+"
FIGURE_TABLE_NUMBER_TOKEN_RE = r"\d+[.-]\d+(?![.-]\d)"
INVALID_FIGURE_TABLE_NUMBER_RE = r"\d+(?:[.-]\d+){2,}"
FIGURE_CAPTION_RE = re.compile(rf"^(?P<label>图)(?P<num>{FIGURE_TABLE_NUMBER_TOKEN_RE})(?P<rest>\s+.+)$")
TABLE_CAPTION_RE = re.compile(rf"^(?P<label>表)(?P<num>{FIGURE_TABLE_NUMBER_TOKEN_RE})(?P<rest>\s+.+)$")


def normalize_internal_figure_number(token: str) -> str:
    return str(token or "").strip().replace("-", ".")


def normalize_number_token(token: str, style: str) -> str:
    token = normalize_internal_figure_number(token)
    if style == "hyphen":
        return token.replace(".", "-")
    return token


def normalize_caption_text(text: str, kind: str, document_format: Mapping[str, object]) -> str:
    if not text:
        return text
    numbering = document_format.get("numbering", {})
    style = str(numbering.get(kind, "dot") or "dot")
    pattern = FIGURE_CAPTION_RE if kind == "figure" else TABLE_CAPTION_RE
    match = pattern.match(text.strip())
    if not match:
        return text
    normalized = normalize_number_token(match.group("num"), style)
    return f"{match.group('label')}{normalized}{match.group('rest')}"


def normalize_inline_reference_text(text: str, document_format: Mapping[str, object]) -> str:
    if not text:
        return text

    numbering = document_format.get("numbering", {})
    figure_style = str(numbering.get("figure", "dot") or "dot")
    table_style = str(numbering.get("table", "dot") or "dot")
    equation_style = str(numbering.get("equation", "dot") or "dot")
    equation_parens = str(numbering.get("equation_parentheses", "ascii") or "ascii")

    def _replace_figure(match: re.Match[str]) -> str:
        return f"图{normalize_number_token(match.group('num'), figure_style)}"

    def _replace_table(match: re.Match[str]) -> str:
        return f"表{normalize_number_token(match.group('num'), table_style)}"

    def _replace_equation(match: re.Match[str]) -> str:
        left = "（" if equation_parens == "fullwidth" else "("
        right = "）" if equation_parens == "fullwidth" else ")"
        label = match.group("label")
        return f"{label}{left}{normalize_number_token(match.group('num'), equation_style)}{right}"

    value = re.sub(rf"图(?P<num>{FIGURE_TABLE_NUMBER_TOKEN_RE})", _replace_figure, text)
    value = re.sub(rf"表(?P<num>{FIGURE_TABLE_NUMBER_TOKEN_RE})", _replace_table, value)
    value = re.sub(rf"(?P<label>式|公式)\s*[（(](?P<num>{NUMBER_TOKEN_RE})[）)]", _replace_equation, value)
    return value


def resolve_numbered_caption(text: str, kind: str, document_format: Mapping[str, object]) -> str:
    normalized = normalize_caption_text(text, kind, document_format)
    return normalize_inline_reference_text(normalized, document_format)
