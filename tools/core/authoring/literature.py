from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from core.shared.semantic_profile import (
    load_semantic_profile,
    semantic_builtin_domain_packs_enabled,
    semantic_domain,
    semantic_profile_is_configured,
)


REFERENCE_TYPE_MAP = {
    "journal-article": "J",
    "proceedings-article": "C",
    "book-chapter": "M",
    "preprint": "EB",
}


def extract_theme_keywords(text: str) -> set[str]:
    lowered = text.lower()
    themes: set[str] = set()
    theme_rules = {
        "domain": ["health", "medical", "ehr", "record", "医疗", "病历", "档案"],
        "platform": ["fisco", "fabric", "blockchain", "ledger", "联盟链", "区块链"],
        "access_control": ["access control", "authorization", "acl", "permission", "授权", "访问控制", "权限"],
        "audit": ["audit", "审计"],
        "privacy": ["privacy", "secure", "隐私", "安全"],
        "storage": ["storage", "database", "off-chain", "链下", "数据库"],
        "smart_contract": ["smart contract", "chaincode", "solidity", "contractapi", "合约", "链码"],
        "traceability": ["traceability", "logistics", "溯源", "物流", "supply chain"],
    }
    for theme, keywords in theme_rules.items():
        if any(keyword in lowered for keyword in keywords):
            themes.add(theme)
    return themes or {"domain", "platform"}


def generate_queries(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    *,
    chain_labels: dict[str, str],
    semantic_profile: dict[str, Any] | None = None,
    enable_builtin_domain_packs: bool = False,
) -> list[str]:
    title = manifest["title"]
    chain_platform = manifest["chain_platform"]
    chain_label = chain_labels.get(chain_platform, chain_platform)
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    configured = semantic_profile_is_configured(semantic_profile)
    configured_domain = semantic_domain(semantic_profile) if configured else {}
    domain_key = str(configured_domain.get("key") or "").strip()
    domain_label = str(configured_domain.get("label") or "").strip()
    source_text = " ".join(
        [title]
        + material_pack.get("sections", {}).get("project_objective", {}).get("summary", [])
        + material_pack.get("sections", {}).get("business_flows", {}).get("summary", [])
        + material_pack.get("sections", {}).get("blockchain_design", {}).get("summary", [])
    )
    lowered = source_text.lower()
    themes = extract_theme_keywords(source_text)

    queries: list[str] = []
    if blockchain_enabled and chain_platform == "fisco":
        queries.extend(
            [
                "FISCO BCOS system design implementation",
                "FISCO BCOS blockchain application",
                "consortium blockchain access control accountability",
            ]
        )
    elif blockchain_enabled:
        queries.extend(
            [
                "Hyperledger Fabric system design implementation",
                "Hyperledger Fabric chaincode application",
                "Hyperledger Fabric consortium blockchain application",
            ]
        )
    else:
        queries.extend(
            [
                f"{title} system design implementation",
                "web information system design and implementation",
                "management information system architecture and testing",
            ]
        )

    if configured and domain_label:
        queries.append(f"{domain_label} system design implementation")
    if blockchain_enabled and enable_builtin_domain_packs and "domain" in themes and any(token in lowered for token in ["health", "medical", "ehr", "record", "医疗", "病历", "档案"]):
        queries.extend(
            [
                "electronic health record blockchain access control",
                "healthcare blockchain audit consortium",
                "medical data sharing blockchain privacy",
            ]
        )
    if blockchain_enabled and enable_builtin_domain_packs and "traceability" in themes and any(token in lowered for token in ["traceability", "溯源", "supply chain", "供应链", "logistics", "物流"]):
        queries.extend(
            [
                "blockchain traceability system supply chain",
                "Hyperledger Fabric supply chain traceability",
                "product traceability blockchain audit",
            ]
        )
    if "access_control" in themes:
        queries.append("blockchain access control smart contract" if blockchain_enabled else "system access control role permission")
    if "audit" in themes:
        if blockchain_enabled and enable_builtin_domain_packs and (domain_key == "traceability" or "traceability" in themes or any(token in lowered for token in ["traceability", "溯源", "supply chain", "供应链", "logistics", "物流"])):
            queries.append("blockchain audit traceability")
        elif blockchain_enabled and enable_builtin_domain_packs and (domain_key == "health_record" or any(token in lowered for token in ["health", "medical", "ehr", "record", "医疗", "病历", "档案"])):
            queries.append("healthcare blockchain audit access control")
        elif blockchain_enabled:
            queries.append("consortium blockchain accountability and audit")
        else:
            queries.append("information system audit logging and operation monitoring")

    queries.append(f"{chain_label} blockchain system" if blockchain_enabled else "information system design and implementation")
    unique: list[str] = []
    for query in queries:
        if query not in unique:
            unique.append(query)
    return unique[:8]


def chapter1_section11_prompt(project_profile: dict[str, Any]) -> str:
    domain_key = str(project_profile.get("metadata", {}).get("domain_key", "") or "").strip().lower()
    if domain_key == "traceability":
        return "Section 1.1 should open from the real industry/background problem first, then explain why traditional centralized or conventional product-traceability coordination models cannot adequately solve authenticity, collaboration, accountability, and multi-party trust requirements in the target domain.\n"
    if domain_key == "health_record":
        return "Section 1.1 should open from the real medical/health-data background problem first, then explain why traditional centralized or conventional mechanisms cannot adequately solve privacy, authorization, accountability, and multi-party trust requirements in the target domain.\n"
    return "Section 1.1 should open from the real industry/background problem first, then explain why traditional implementations still have limits in collaboration efficiency, permission control, process traceability, maintainability, or operational feedback within the target domain.\n"


def strip_html_tags(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def crossref_search(query: str, rows: int = 8, from_year: int = 2019) -> list[dict[str, Any]]:
    params = {
        "query.bibliographic": query,
        "rows": str(rows),
        "filter": f"from-pub-date:{from_year}-01-01",
        "select": "DOI,title,author,issued,published-print,published-online,container-title,type,URL,abstract,publisher",
    }
    url = "https://api.crossref.org/works?" + urlencode(params)
    req = Request(url, headers={"User-Agent": "thesis-workflow/1.0 (academic writing tooling)"})
    with urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    items = payload.get("message", {}).get("items", [])
    results: list[dict[str, Any]] = []
    for item in items:
        item_type = item.get("type", "")
        if item_type not in {"journal-article", "proceedings-article", "book-chapter"}:
            continue
        title = " ".join(item.get("title") or []).strip()
        if not title:
            continue
        authors = []
        for author in item.get("author", []):
            given = author.get("given", "").strip()
            family = author.get("family", "").strip()
            full = " ".join(part for part in [given, family] if part)
            if full:
                authors.append(full)
        date_parts = (
            item.get("issued", {}).get("date-parts")
            or item.get("published-print", {}).get("date-parts")
            or item.get("published-online", {}).get("date-parts")
            or [[0]]
        )
        year = int(date_parts[0][0]) if date_parts and date_parts[0] else 0
        venue = " ".join(item.get("container-title") or []).strip() or item.get("publisher", "")
        abstract = strip_html_tags(item.get("abstract", ""))[:600]
        text_for_theme = " ".join([title, abstract, venue])
        results.append(
            {
                "title": title,
                "authors": authors,
                "year": year,
                "venue": venue,
                "doi": item.get("DOI", ""),
                "url": item.get("URL", ""),
                "type": item_type,
                "themes": sorted(extract_theme_keywords(text_for_theme)),
                "abstract_excerpt": abstract,
                "source_query": query,
                "source": "crossref",
            }
        )
    return results


def dedupe_references(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str]] = set()
    unique: list[dict[str, Any]] = []
    for entry in entries:
        key = (entry.get("doi", "").lower(), entry.get("title", "").lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(entry)
    return unique


def render_literature_md(pack: dict[str, Any], *, markdown_bullet_lines) -> str:
    lines = [
        "# Literature Pack",
        "",
        f"- generated_at: {pack['metadata']['generated_at']}",
        f"- target_count: {pack['metadata']['target_count']}",
        f"- actual_count: {len(pack['entries'])}",
    ]
    sidecar = pack["metadata"].get("research_sidecar", {})
    if sidecar:
        lines.extend(
            [
                "## Research Sidecar",
                "",
                f"- status: {sidecar.get('status', 'unknown')}",
                f"- papers_found: {sidecar.get('papers_found', 0)}",
                f"- papers_downloaded: {sidecar.get('papers_downloaded', 0)}",
                f"- analysis_count: {sidecar.get('analysis_count', 0)}",
                f"- research_dir: {sidecar.get('research_dir', '')}",
                "",
            ]
        )
    lines.extend(["## Queries", ""])
    lines.extend(markdown_bullet_lines(pack["queries"]))
    lines.extend(["", "## Theme Summary", ""])
    for theme, count in pack.get("theme_counts", {}).items():
        lines.append(f"- {theme}: {count}")
    lines.extend(["", "| id | year | title | venue | doi | themes |", "|---|---:|---|---|---|---|"])
    for entry in pack["entries"]:
        doi = entry["doi"] or entry["url"]
        lines.append(f"| [{entry['id']}] | {entry['year']} | {entry['title']} | {entry['venue']} | {doi} | {', '.join(entry['themes'])} |")
    return "\n".join(lines) + "\n"


def render_reference_text(entry: dict[str, Any]) -> str:
    authors = ",".join(entry.get("authors") or ["Unknown"])
    type_code = REFERENCE_TYPE_MAP.get(entry.get("type", ""), "J")
    title = str(entry.get("title") or "Untitled").strip()
    year = str(entry.get("year") or "").strip()
    venue = re.sub(r"\s+", " ", str(entry.get("venue") or "")).strip()
    venue = re.sub(r"\s*,\s*", ",", venue)
    venue = re.sub(r"\s*:\s*", ":", venue)

    if venue:
        if year and re.search(rf"(^|,){re.escape(year)}(?:,|\(|$)", venue):
            venue_text = venue
        elif year and "," in venue:
            venue_name, rest = venue.split(",", 1)
            venue_name = venue_name.strip()
            rest = rest.strip()
            venue_text = f"{venue_name},{year}"
            if rest:
                venue_text += rest if rest.startswith(("(", "（")) else f",{rest}"
        elif year:
            venue_text = f"{venue},{year}"
        else:
            venue_text = venue
    else:
        venue_text = year or "Unknown venue"

    return f"[{entry['id']}]{authors}.{title}[{type_code}].{venue_text}."


def build_reference_registry(entries: list[dict[str, Any]], *, now_iso) -> dict[str, Any]:
    registry_entries = []
    for idx, entry in enumerate(entries, start=1):
        registry_entry = dict(entry)
        registry_entry["id"] = idx
        registry_entry["used_by"] = []
        registry_entries.append(registry_entry)
    return {
        "style": "numeric",
        "generated_at": now_iso(),
        "entries": registry_entries,
    }


def run_literature(
    config_path: Path,
    min_refs: int = 15,
    max_refs: int = 18,
    enable_research_sidecar: bool = True,
    *,
    load_workspace_context,
    writing_output_paths,
    material_output_paths,
    read_json,
    write_json,
    write_text,
    relative_to_workspace,
    now_iso,
    markdown_bullet_lines,
    run_research_sidecar,
    build_research_index,
    build_registry_fallback_index,
    research_papers_to_registry_entries,
    chain_labels: dict[str, str],
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    manifest = ctx["manifest"]
    output_paths = writing_output_paths(ctx["config"], workspace_root)
    material_pack = read_json(material_output_paths(ctx["config"], workspace_root)["material_pack_json"])

    semantic_profile = load_semantic_profile(ctx["config"], workspace_root)
    queries = generate_queries(
        manifest,
        material_pack,
        chain_labels=chain_labels,
        semantic_profile=semantic_profile,
        enable_builtin_domain_packs=semantic_builtin_domain_packs_enabled(ctx["config"], semantic_profile),
    )
    collected: list[dict[str, Any]] = []
    errors: list[str] = []
    rows_per_query = max(1, min(max_refs, 8))
    for query in queries:
        try:
            collected.extend(crossref_search(query, rows=rows_per_query))
        except Exception as exc:
            errors.append(f"{query}: {exc}")
        if len(dedupe_references(collected)) >= max_refs:
            break

    entries = dedupe_references(collected)
    if enable_research_sidecar:
        research_summary = run_research_sidecar(
            queries=queries,
            research_dir=output_paths["research_dir"],
            max_papers=min(max_refs, 10),
            reader_script_rel="workflow/skills/paper-reader/scripts/read_paper.py",
            standards_rel="workflow/skills/paper-research-agent/references/analysis_standards.md",
        )
        research_index = build_research_index(
            summary=research_summary,
            research_dir=output_paths["research_dir"],
            research_index_json=output_paths["research_index_json"],
            research_index_md=output_paths["research_index_md"],
        )
        if research_index.get("status") == "failed" and entries:
            research_index = build_registry_fallback_index(
                registry_entries=sorted(entries, key=lambda item: (item.get("year", 0), item.get("title", "")), reverse=True),
                research_dir=output_paths["research_dir"],
                research_index_json=output_paths["research_index_json"],
                research_index_md=output_paths["research_index_md"],
                base_errors=research_index.get("errors", []),
            )
    else:
        research_index = build_registry_fallback_index(
            registry_entries=sorted(entries, key=lambda item: (item.get("year", 0), item.get("title", "")), reverse=True),
            research_dir=output_paths["research_dir"],
            research_index_json=output_paths["research_index_json"],
            research_index_md=output_paths["research_index_md"],
            base_errors=["research sidecar skipped by caller"],
        )
    if len(entries) < min_refs:
        entries.extend(research_papers_to_registry_entries(research_index.get("papers", []), extract_theme_keywords))
        entries = dedupe_references(entries)
    entries = sorted(entries, key=lambda item: (item.get("year", 0), item.get("doi") == "", item.get("title", "")), reverse=True)[:max_refs]

    theme_counts: dict[str, int] = {}
    for entry in entries:
        for theme in entry.get("themes", []):
            theme_counts[theme] = theme_counts.get(theme, 0) + 1

    pack = {
        "metadata": {
            "generated_at": now_iso(),
            "target_count": max(min_refs, 15),
            "actual_count": len(entries),
            "chain_platform": manifest["chain_platform"],
            "title": manifest["title"],
            "errors": errors,
            "research_sidecar": {
                "status": research_index.get("status", "failed"),
                "research_dir": relative_to_workspace(output_paths["research_dir"], workspace_root),
                "queries_used": research_index.get("queries_used", []),
                "papers_found": research_index.get("papers_found", 0),
                "papers_downloaded": research_index.get("papers_downloaded", 0),
                "analysis_count": research_index.get("analysis_count", 0),
                "task_count": research_index.get("task_count", 0),
                "errors": research_index.get("errors", []),
            },
        },
        "queries": queries,
        "theme_counts": theme_counts,
        "entries": [],
    }

    registry = build_reference_registry(entries, now_iso=now_iso)
    for entry in registry["entries"]:
        pack["entries"].append(
            {
                "id": entry["id"],
                "title": entry["title"],
                "authors": entry["authors"],
                "year": entry["year"],
                "venue": entry["venue"],
                "doi": entry["doi"],
                "url": entry["url"],
                "type": entry["type"],
                "themes": entry["themes"],
                "abstract_excerpt": entry["abstract_excerpt"],
                "source_query": entry["source_query"],
                "source": entry["source"],
            }
        )

    write_json(output_paths["literature_pack_json"], pack)
    write_text(output_paths["literature_pack_md"], render_literature_md(pack, markdown_bullet_lines=markdown_bullet_lines))
    write_json(output_paths["reference_registry_json"], registry)
    return {
        "literature_pack_json": output_paths["literature_pack_json"],
        "literature_pack_md": output_paths["literature_pack_md"],
        "reference_registry_json": output_paths["reference_registry_json"],
        "research_index_json": output_paths["research_index_json"],
        "research_index_md": output_paths["research_index_md"],
    }
