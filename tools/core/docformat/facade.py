from __future__ import annotations

from typing import Any, Mapping

from core.docformat.profiles import (
    DEFAULT_DOCUMENT_FORMAT_PROFILE,
    deep_merge_dict as _deep_merge_dict,
    load_document_format_profiles,
    resolve_document_format_profile,
)
from core.docformat.rules import (
    FIGURE_CAPTION_RE,
    FIGURE_TABLE_NUMBER_TOKEN_RE,
    INVALID_FIGURE_TABLE_NUMBER_RE,
    NUMBER_TOKEN_RE,
    TABLE_CAPTION_RE,
    normalize_caption_text,
    normalize_inline_reference_text,
    normalize_internal_figure_number,
    normalize_number_token as _normalize_number_token,
    resolve_numbered_caption,
)


def _load_document_format_profiles() -> dict[str, dict[str, Any]]:
    return load_document_format_profiles()


DOCUMENT_FORMAT_PROFILES = _load_document_format_profiles()


def resolve_document_format(config: Mapping[str, Any] | None) -> dict[str, Any]:
    return resolve_document_format_profile(config, DOCUMENT_FORMAT_PROFILES)
