from __future__ import annotations

import re
from typing import Any

from core.shared.project_common import ASSET_BUCKET_ORDER, MATERIAL_SECTION_ORDER


def _empty_assets() -> dict[str, list[dict[str, Any]]]:
    return {bucket: [] for bucket in ASSET_BUCKET_ORDER}


def _clean_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())


def _normalize_summary_items(items: list[str] | None) -> list[str]:
    normalized: list[str] = []
    for item in items or []:
        clean = _clean_text(item)
        if clean and clean not in normalized:
            normalized.append(clean)
    return normalized


def _normalize_evidence_items(items: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        evidence = {
            "claim": _clean_text(item.get("claim")),
            "path": _clean_text(item.get("path")),
            "symbol": _clean_text(item.get("symbol")),
            "evidence_type": _clean_text(item.get("evidence_type")) or "derived",
        }
        if not any(evidence.values()):
            continue
        normalized.append(evidence)
    return normalized


def _asset_dedupe_key(asset: dict[str, Any]) -> tuple[str, str, str, str, str]:
    return (
        _clean_text(asset.get("id")),
        _clean_text(asset.get("asset_type")),
        _clean_text(asset.get("kind")),
        _clean_text(asset.get("title")),
        _clean_text(asset.get("source_path")),
    )


def _normalize_assets(asset_map: dict[str, list[dict[str, Any]]] | None) -> dict[str, list[dict[str, Any]]]:
    normalized = _empty_assets()
    for bucket in ASSET_BUCKET_ORDER:
        seen: set[tuple[str, str, str, str, str]] = set()
        for asset in (asset_map or {}).get(bucket, []) or []:
            if not isinstance(asset, dict):
                continue
            dedupe_key = _asset_dedupe_key(asset)
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)
            normalized[bucket].append(asset)
    return normalized


def merge_section_assets(*asset_maps: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    merged = _empty_assets()
    seen_by_bucket: dict[str, set[tuple[str, str, str, str, str]]] = {bucket: set() for bucket in ASSET_BUCKET_ORDER}
    for asset_map in asset_maps:
        normalized_map = _normalize_assets(asset_map)
        for bucket in ASSET_BUCKET_ORDER:
            for asset in normalized_map[bucket]:
                dedupe_key = _asset_dedupe_key(asset)
                if dedupe_key in seen_by_bucket[bucket]:
                    continue
                seen_by_bucket[bucket].add(dedupe_key)
                merged[bucket].append(asset)
    return merged


def build_section(
    summary: list[str],
    evidence: list[dict[str, Any]],
    assets: dict[str, list[dict[str, Any]]] | None = None,
    *,
    fallback_summary: str | list[str] | None = None,
) -> dict[str, Any]:
    normalized_summary = _normalize_summary_items(summary)
    if not normalized_summary and fallback_summary is not None:
        fallback_items = [fallback_summary] if isinstance(fallback_summary, str) else fallback_summary
        normalized_summary = _normalize_summary_items(fallback_items)
    return {
        "summary": normalized_summary,
        "evidence": _normalize_evidence_items(evidence),
        "assets": _normalize_assets(assets),
    }


def asset_count_summary(sections: dict[str, dict[str, Any]]) -> dict[str, int]:
    counts = {bucket: 0 for bucket in ASSET_BUCKET_ORDER}
    for section in sections.values():
        assets = _normalize_assets(section.get("assets"))
        for bucket in ASSET_BUCKET_ORDER:
            counts[bucket] += len(assets[bucket])
    return counts


def validate_pack_sections(sections: dict[str, dict[str, Any]]) -> dict[str, Any]:
    counts = asset_count_summary(sections)
    issues: list[str] = []
    if counts["figures"] == 0:
        issues.append("no figure assets extracted; design and implementation chapters may degrade to prose-only output")
    if counts["tables"] == 0:
        issues.append("no table assets extracted; database/test chapters may miss structured tables")
    if counts["code_artifacts"] == 0:
        issues.append("no code artifacts extracted; chapter 5 may miss implementation evidence")
    if counts["test_artifacts"] == 0:
        issues.append("no test artifacts extracted; testing chapter may lose evidence-oriented content")
    return {
        "status": "ok" if not issues else "warn",
        "asset_counts": counts,
        "issues": issues,
    }


def build_material_pack(metadata: dict[str, Any], sections: dict[str, dict[str, Any]]) -> dict[str, Any]:
    normalized_sections: dict[str, dict[str, Any]] = {}
    blockchain_enabled = bool((metadata.get("project_capabilities") or {}).get("blockchain"))
    ordered_section_names = [
        section_name
        for section_name in MATERIAL_SECTION_ORDER
        if blockchain_enabled or section_name != "blockchain_design"
    ]
    for section_name in ordered_section_names:
        raw_section = sections.get(section_name, {})
        normalized_sections[section_name] = build_section(
            raw_section.get("summary", []),
            raw_section.get("evidence", []),
            raw_section.get("assets"),
        )
    for section_name, raw_section in sections.items():
        if section_name in normalized_sections:
            continue
        normalized_sections[section_name] = build_section(
            raw_section.get("summary", []),
            raw_section.get("evidence", []),
            raw_section.get("assets"),
        )
    return {
        "metadata": metadata,
        "sections": normalized_sections,
        "validation": validate_pack_sections(normalized_sections),
    }


def render_source_inventory(manifest: dict[str, Any]) -> str:
    lines = ["# Source Inventory", "", "## Source Paths"]
    for key, value in manifest.get("source_paths", {}).items():
        lines.append(f"- {key}: `{value or 'MISSING'}`")
    lines.extend(["", "## Document Paths"])
    for key, values in manifest.get("document_paths", {}).items():
        lines.append(f"- {key}:")
        if values:
            lines.extend([f"  - `{value}`" for value in values])
        else:
            lines.append("  - `MISSING`")
    return "\n".join(lines) + "\n"


def render_missing_items(missing_inputs: list[str]) -> str:
    lines = ["# Missing Items", ""]
    lines.extend([f"- {item}" for item in missing_inputs] or ["- none"])
    return "\n".join(lines) + "\n"


def _render_asset_bucket_md(bucket: str, assets: list[dict[str, Any]]) -> list[str]:
    lines = [f"### {bucket}", ""]
    if not assets:
        lines.append("- no assets")
        lines.append("")
        return lines
    lines.append(f"- count: {len(assets)}")
    lines.append("")
    lines.append("| title | kind | chapter_candidates | source_path | evidence_level |")
    lines.append("|---|---|---|---|---|")
    for asset in assets[:12]:
        chapter_candidates = asset.get("chapter_candidates") or []
        lines.append(
            f"| {asset.get('title', '')} | {asset.get('kind', '')} | {', '.join(chapter_candidates) or '-'} | "
            f"`{asset.get('source_path') or '-'}` | {asset.get('evidence_level') or '-'} |"
        )
    if len(assets) > 12:
        lines.append(f"| ... truncated ... | - | - | - | total {len(assets)} |")
    lines.append("")
    return lines


def render_material_pack_md(pack: dict[str, Any]) -> str:
    blockchain_enabled = bool((pack.get("metadata", {}).get("project_capabilities") or {}).get("blockchain"))
    ordered_section_names = [
        section_name
        for section_name in MATERIAL_SECTION_ORDER
        if blockchain_enabled or section_name != "blockchain_design"
    ]
    lines = [
        "# Material Pack",
        "",
        f"- schema_version: {pack['metadata']['schema_version']}",
        f"- title: {pack['metadata']['title']}",
        f"- chain_platform: {pack['metadata']['chain_platform']}",
        f"- project_root: `{pack['metadata']['project_root']}`",
        f"- asset_validation: {pack['validation']['status']}",
        "",
        "## Asset Summary",
        "",
    ]
    for bucket, count in pack["validation"]["asset_counts"].items():
        lines.append(f"- {bucket}: {count}")
    if pack["validation"]["issues"]:
        lines.extend(["", "## Validation Issues", ""])
        lines.extend([f"- {issue}" for issue in pack["validation"]["issues"]])
    lines.append("")
    for section_name in ordered_section_names:
        section = pack["sections"].get(section_name) or build_section([], [], None)
        lines.append(f"## {section_name}")
        lines.append("")
        lines.extend([f"- {item}" for item in section["summary"]] or ["- no summary"])
        lines.append("")
        lines.append("| claim | path | symbol | evidence_type |")
        lines.append("|---|---|---|---|")
        for evidence in section["evidence"]:
            lines.append(
                f"| {evidence['claim']} | `{evidence['path']}` | `{evidence['symbol']}` | {evidence['evidence_type']} |"
            )
        if not section["evidence"]:
            lines.append("| no evidence | - | - | - |")
        lines.append("")
        for bucket in ASSET_BUCKET_ORDER:
            lines.extend(_render_asset_bucket_md(bucket, section.get("assets", {}).get(bucket, [])))
    return "\n".join(lines)
