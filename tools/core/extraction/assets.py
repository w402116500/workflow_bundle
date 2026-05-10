from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from core.extraction.screenshots import prettify_image_title as _prettify_image_title
from core.extraction.compatibility_domain_packs import (
    ROLE_DOMAIN_ORDERS,
    TRACEABILITY_MODULE_MAPPING_SPECS,
    TRACEABILITY_SECURITY_SPECS,
)
from core.extraction.specs import (
    DATABASE_FIELD_TABLE_PRIORITY,
    NON_TEST_ARTIFACT_DOC_KEYWORDS,
    STRONG_TEST_DOC_CONTENT_MARKERS,
    WEAK_TEST_DOC_CONTENT_MARKERS,
)
from core.shared.project_common import ASSET_BUCKET_ORDER, CHAIN_LABELS, make_relative, read_text_safe


def _slug(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower() or "asset"


def _empty_assets() -> dict[str, list[dict[str, Any]]]:
    return {bucket: [] for bucket in ASSET_BUCKET_ORDER}


def _prepend_unique(existing: list[str], prioritized: list[str], limit: int | None = None) -> list[str]:
    merged: list[str] = []
    for item in prioritized + existing:
        clean = re.sub(r"\s+", " ", str(item).strip())
        if clean and clean not in merged:
            merged.append(clean)
        if limit is not None and len(merged) >= limit:
            break
    return merged if limit is None else merged[:limit]


def _find_doc_text(doc_texts: list[tuple[Path, str]], *keywords: str) -> tuple[Path, str] | None:
    lowered_keywords = [keyword.lower() for keyword in keywords]
    for path, text in doc_texts:
        name = path.name.lower()
        if any(keyword in name for keyword in lowered_keywords):
            return path, text
    return None


def _optional_test_doc_priority(path: Path, text: str) -> int | None:
    lowered_name = path.name.lower()
    lowered_text = text.lower()
    if any(keyword.lower() in lowered_name for keyword in NON_TEST_ARTIFACT_DOC_KEYWORDS):
        return None

    score = 0
    priority = 2

    if any(keyword.lower() in lowered_name for keyword in ["test_report", "test-report", "测试报告", "回归", "regression"]):
        score += 4
        priority = 0
    if any(keyword.lower() in lowered_name for keyword in ["测试文档", "测试说明", "验收"]):
        score += 3
        priority = min(priority, 1)

    score += sum(2 for marker in STRONG_TEST_DOC_CONTENT_MARKERS if marker.lower() in lowered_text)
    score += min(2, sum(1 for marker in WEAK_TEST_DOC_CONTENT_MARKERS if marker.lower() in lowered_text))

    if score < 3:
        return None
    return priority


def _join_source_paths(*values: str) -> str:
    merged: list[str] = []
    for value in values:
        clean = re.sub(r"\s+", " ", str(value or "").strip())
        if clean and clean not in merged:
            merged.append(clean)
    return " | ".join(merged)


def _clean_doc_line(line: str) -> str:
    line = re.sub(r"<br\s*/?>", " ", line, flags=re.IGNORECASE)
    line = re.sub(r"\s+", " ", line.strip())
    line = re.sub(r"^[\-\*\u2022]+\s*", "", line)
    line = re.sub(r"^\d+(?:\.\d+)*[\.、]?\s*", "", line)
    return line.strip(" ：:-")


def _extract_heading_labels(text: str, min_level: int = 3, max_level: int = 4) -> list[str]:
    labels: list[str] = []
    for raw in text.splitlines():
        match = re.match(rf"^#{{{min_level},{max_level}}}\s+(.+)", raw.strip())
        if not match:
            continue
        label = re.sub(r"`", "", match.group(1).strip())
        label = re.sub(r"^\d+(?:\.\d+)*\s*", "", label)
        label = re.sub(r"\s+", " ", label)
        if label and label not in labels:
            labels.append(label)
    return labels


def _extract_markdown_section_lines(text: str, heading: str, limit: int = 6) -> list[str]:
    lines = text.splitlines()
    target = heading.strip().lower()
    captured: list[str] = []
    collecting = False
    heading_level = 0
    for raw in lines:
        stripped = raw.strip()
        if re.match(r"^#+\s+", stripped):
            current_heading = re.sub(r"\s+", " ", stripped).lower()
            if current_heading.startswith(target):
                collecting = True
                heading_level = len(stripped) - len(stripped.lstrip("#"))
                continue
            if collecting and (len(stripped) - len(stripped.lstrip("#"))) <= heading_level:
                break
        if not collecting:
            continue
        clean = _clean_doc_line(stripped)
        if clean and clean not in captured:
            captured.append(clean)
        if len(captured) >= limit:
            break
    return captured


def _extract_markdown_numbered_items(text: str, heading: str, limit: int = 6) -> list[str]:
    lines = text.splitlines()
    target = heading.strip().lower()
    items: list[str] = []
    collecting = False
    heading_level = 0
    for raw in lines:
        stripped = raw.strip()
        if re.match(r"^#+\s+", stripped):
            current_heading = re.sub(r"\s+", " ", stripped).lower()
            if current_heading.startswith(target):
                collecting = True
                heading_level = len(stripped) - len(stripped.lstrip("#"))
                continue
            if collecting and (len(stripped) - len(stripped.lstrip("#"))) <= heading_level:
                break
        if not collecting:
            continue
        match = re.match(r"^\d+(?:\.\d+)*[\.、]\s*(.+)", stripped)
        if not match:
            continue
        clean = _clean_doc_line(match.group(1))
        if clean and clean not in items:
            items.append(clean)
        if len(items) >= limit:
            break
    return items


def _extract_markdown_table_rows(text: str, expected_headers: list[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    lines = text.splitlines()
    for idx in range(len(lines) - 1):
        header_line = lines[idx].strip()
        separator_line = lines[idx + 1].strip()
        if not header_line.startswith("|") or not separator_line.startswith("|"):
            continue
        headers = [cell.strip() for cell in header_line.strip("|").split("|")]
        if headers != expected_headers:
            continue
        if not all(set(cell.strip()) <= {"-", ":"} for cell in separator_line.strip("|").split("|")):
            continue
        cursor = idx + 2
        while cursor < len(lines):
            row_line = lines[cursor].strip()
            if not row_line.startswith("|"):
                break
            cells = [cell.strip() for cell in row_line.strip("|").split("|")]
            if len(cells) != len(headers):
                break
            rows.append(dict(zip(headers, cells)))
            cursor += 1
        break
    return rows


def _normalize_api_label(label: str) -> str:
    clean = re.sub(r"`", "", str(label or "").strip())
    if not clean:
        return ""
    parts = re.split(r"\s+", clean, maxsplit=1)
    method = parts[0].upper()
    route = parts[1].strip() if len(parts) > 1 else ""
    route = re.sub(r":([A-Za-z0-9_]+)", r"{\1}", route)
    route = re.sub(r"\s+", "", route)
    return f"{method} {route}".strip()


def _split_api_label(label: str) -> tuple[str, str]:
    normalized = _normalize_api_label(label)
    if not normalized:
        return "", ""
    parts = normalized.split(" ", 1)
    return parts[0], parts[1] if len(parts) > 1 else ""


def _extract_interface_doc_route_entries(
    project_root: Path,
    doc_path: Path,
    text: str,
) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    lines = text.splitlines()
    current_title = ""
    block: list[str] = []

    def flush(title: str, raw_lines: list[str]) -> None:
        if not title:
            return
        permission = ""
        table_hint = ""
        chaincode_hint = ""
        route_labels: list[str] = []
        for raw in raw_lines:
            stripped = raw.strip()
            if stripped.startswith("- 权限："):
                permission = re.sub(r"`", "", stripped.split("：", 1)[1].strip())
            elif stripped.startswith("- 对应表："):
                table_hint = re.sub(r"`", "", stripped.split("：", 1)[1].strip())
            elif stripped.startswith("- 对应链码："):
                chaincode_hint = re.sub(r"`", "", stripped.split("：", 1)[1].strip())
            elif stripped.startswith("- 方法："):
                method_label = re.sub(r"`", "", stripped.split("：", 1)[1].strip())
                if method_label:
                    route_labels.append(_normalize_api_label(method_label))
            else:
                for method_label in re.findall(
                    r"`((?:GET|POST|PUT|DELETE|PATCH)\s+/api/[A-Za-z0-9_:/{}-]+)`",
                    stripped,
                    flags=re.IGNORECASE,
                ):
                    route_labels.append(_normalize_api_label(method_label))
        seen: set[str] = set()
        for route_label in route_labels:
            if not route_label or route_label in seen:
                continue
            seen.add(route_label)
            method, route = _split_api_label(route_label)
            entries.append(
                {
                    "label": route_label,
                    "method": method,
                    "route": route,
                    "title": title,
                    "permission": permission,
                    "tables": table_hint,
                    "chaincode": chaincode_hint,
                    "source_path": make_relative(doc_path, project_root),
                }
            )

    for raw in lines:
        stripped = raw.strip()
        heading_match = re.match(r"####\s+\d+(?:\.\d+)+\s+(.+)", stripped)
        if heading_match:
            flush(current_title, block)
            current_title = heading_match.group(1).strip()
            block = []
            continue
        block.append(raw)
    flush(current_title, block)
    return entries


def _extract_database_doc_table_entries(
    project_root: Path,
    doc_path: Path,
    text: str,
) -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}
    current_table = ""
    in_field_table = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("### "):
            heading_match = re.search(r"`([A-Za-z0-9_]+)`\s+(.+)$", stripped)
            match = re.search(r"`([A-Za-z0-9_]+)`", stripped)
            current_table = match.group(1) if match else ""
            if current_table and current_table not in entries:
                entries[current_table] = {
                    "table": current_table,
                    "purpose": "",
                    "source_path": make_relative(doc_path, project_root),
                    "display_title": heading_match.group(2).strip() if heading_match else current_table,
                    "fields": {},
                }
            in_field_table = False
            continue
        if current_table and stripped.startswith("用途："):
            entries[current_table]["purpose"] = _clean_doc_line(stripped.split("：", 1)[1])
            continue
        if current_table and stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if cells == ["字段名", "类型", "约束", "说明"]:
                in_field_table = True
                continue
            if in_field_table:
                if all(set(cell) <= {"-", ":"} for cell in cells):
                    continue
                if len(cells) >= 4:
                    field_name = cells[0].strip("`")
                    entries[current_table]["fields"][field_name] = {
                        "type": cells[1],
                        "constraint": cells[2],
                        "description": cells[3],
                    }
                continue
        if in_field_table and not stripped.startswith("|"):
            in_field_table = False
    return entries


def _extract_chaincode_doc_function_entries(
    project_root: Path,
    doc_path: Path,
    text: str,
) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    current_name = ""
    for raw in text.splitlines():
        stripped = raw.strip()
        heading_match = re.match(r"####\s+`?([A-Za-z][A-Za-z0-9_]+)`?", stripped)
        if heading_match:
            current_name = heading_match.group(1)
            entries.setdefault(
                current_name,
                {
                    "name": current_name,
                    "purpose": "",
                    "source_path": make_relative(doc_path, project_root),
                },
            )
            continue
        if current_name and stripped.startswith("用途："):
            entries[current_name]["purpose"] = _clean_doc_line(stripped.split("：", 1)[1])
    return entries


def _make_asset(
    project_root: Path,
    asset_type: str,
    kind: str,
    title: str,
    *,
    path: Path | None = None,
    source_path_override: str = "",
    chapter_candidates: list[str] | None = None,
    section_candidates: list[str] | None = None,
    evidence_level: str = "explicit",
    note: str = "",
    table_headers: list[str] | None = None,
    table_rows: list[list[str]] | None = None,
    appendix_lines: list[str] | None = None,
    placeholder_text: str = "",
    module_key: str = "",
    side: str = "",
    language: str = "",
    symbol: str = "",
    line_start: int = 0,
    line_end: int = 0,
    snippet_path: str = "",
    screenshot_path: str = "",
    workspace_filename: str = "",
    selection_score: int = 0,
    selection_group: str = "",
    auto_select: bool = True,
) -> dict[str, Any]:
    source_path = source_path_override or (make_relative(path, project_root) if path else "")
    title_slug = _slug(title)
    if title_slug == "asset":
        fingerprint = hashlib.sha1(
            "|".join(
                [
                    asset_type,
                    kind,
                    title,
                    source_path,
                    symbol,
                    snippet_path,
                    screenshot_path,
                ]
            ).encode("utf-8")
        ).hexdigest()[:10]
        title_slug = f"asset-{fingerprint}"
    return {
        "id": f"{asset_type[:-1] if asset_type.endswith('s') else asset_type}-{_slug(kind)}-{title_slug}",
        "asset_type": asset_type,
        "kind": kind,
        "title": title,
        "source_path": source_path,
        "chapter_candidates": chapter_candidates or [],
        "section_candidates": section_candidates or [],
        "evidence_level": evidence_level,
        "note": note,
        "table_headers": table_headers or [],
        "table_rows": table_rows or [],
        "appendix_lines": appendix_lines or [],
        "placeholder_text": placeholder_text,
        "module_key": module_key,
        "side": side,
        "language": language,
        "symbol": symbol,
        "line_start": line_start,
        "line_end": line_end,
        "snippet_path": snippet_path,
        "screenshot_path": screenshot_path,
        "workspace_filename": workspace_filename,
        "selection_score": selection_score,
        "selection_group": selection_group,
        "auto_select": auto_select,
    }


def _make_table_asset(
    project_root: Path,
    kind: str,
    title: str,
    *,
    path: Path | None = None,
    source_path_override: str = "",
    chapter_candidates: list[str] | None = None,
    section_candidates: list[str] | None = None,
    evidence_level: str = "derived",
    note: str = "",
    table_headers: list[str] | None = None,
    table_rows: list[list[str]] | None = None,
) -> dict[str, Any]:
    return _make_asset(
        project_root,
        "tables",
        kind,
        title,
        path=path,
        source_path_override=source_path_override,
        chapter_candidates=chapter_candidates,
        section_candidates=section_candidates,
        evidence_level=evidence_level,
        note=note,
        table_headers=table_headers,
        table_rows=table_rows,
    )


def _add_asset(section_assets: dict[str, list[dict[str, Any]]], asset: dict[str, Any]) -> None:
    bucket = asset["asset_type"]
    if bucket not in section_assets:
        section_assets[bucket] = []
    if any(existing["id"] == asset["id"] for existing in section_assets[bucket]):
        return
    section_assets[bucket].append(asset)


def _parse_sql_table_details(database_file: Path | None) -> list[dict[str, Any]]:
    if database_file is None or not database_file.exists():
        return []
    text = read_text_safe(database_file)
    pattern = re.compile(
        r"CREATE TABLE(?: IF NOT EXISTS)?\s+`?([A-Za-z0-9_]+)`?\s*\((.*?)\)\s*(?:ENGINE|COMMENT|;)",
        flags=re.IGNORECASE | re.DOTALL,
    )
    details: list[dict[str, Any]] = []
    for table_name, body in pattern.findall(text):
        primary_keys: set[str] = set()
        for key_match in re.findall(r"PRIMARY KEY\s*\(([^)]*)\)", body, flags=re.IGNORECASE):
            for name in re.findall(r"`([A-Za-z0-9_]+)`", key_match):
                primary_keys.add(name)
        columns: list[dict[str, str]] = []
        for raw_line in body.splitlines():
            clean = raw_line.strip().rstrip(",")
            upper = clean.upper()
            if not clean or upper.startswith(("PRIMARY KEY", "KEY ", "UNIQUE KEY", "CONSTRAINT", "INDEX ", "UNIQUE INDEX")):
                continue
            match = re.match(r"`?([A-Za-z0-9_]+)`?\s+([A-Za-z]+(?:\([^)]+\))?)\s*(.*)", clean)
            if not match:
                continue
            column_name = match.group(1)
            type_token = re.sub(r"\s+", " ", match.group(2)).strip().upper()
            remainder = match.group(3).upper()
            length_match = re.search(r"\(([^)]+)\)", type_token)
            columns.append(
                {
                    "name": column_name,
                    "type": type_token.split("(", 1)[0],
                    "length": length_match.group(1) if length_match else "-",
                    "nullable": "否" if "NOT NULL" in remainder else "是",
                    "is_primary": "是" if column_name in primary_keys else "否",
                }
            )
        details.append({"table": table_name, "columns": columns})
    return details


def _generic_role_row(role: str) -> list[str]:
    if role in {"管理员", "监管方"}:
        return [role, "负责平台配置、角色审核、运行监管或审计支撑。", "拥有管理与审计权限，但不直接替代业务角色处理核心业务数据。"]
    if role in {"用户", "患者", "消费者"}:
        return [role, "发起基础业务操作并查看与本人相关的处理结果。", "仅能访问与本人身份或授权关系直接相关的数据与功能入口。"]
    if role in {"医生", "生产方", "加工厂", "质检机构", "物流商", "经销商", "医院"}:
        return [role, "负责所属业务环节的数据录入、状态维护与结果反馈。", "仅能维护本角色负责环节的数据，不可越权修改其他主体的核心记录。"]
    return [role, "参与系统业务流程中的录入、审核或查询等操作。", "只能访问角色授权范围内的功能模块与业务对象。"]


def _role_matrix_rows(domain_key: str, roles: list[str]) -> list[list[str]]:
    if domain_key == "health_record":
        row_map = {
            "患者": ["患者", "核验本人健康档案、确认上链并处理医生访问授权。", "仅可查看本人档案，并决定授权通过、维持或撤销。"],
            "医生": ["医生", "创建健康档案、发起访问申请，并在获权后查看诊疗信息。", "仅能维护本人录入档案，查看明文必须经过患者授权。"],
            "管理员": ["管理员", "负责账户审核、平台配置、运行维护和审计支撑。", "不直接参与患者诊疗内容编辑，只承担平台级治理职责。"],
        }
        ordered_roles = [role for role in ROLE_DOMAIN_ORDERS["health_record"] if role in roles]
    elif domain_key == "traceability":
        row_map = {
            "管理员": ["管理员", "维护平台用户、组织审核、预警处置与审计分析。", "可执行平台级治理与监管操作，但不替代业务主体填报生产流转数据。"],
            "生产方": ["生产方", "登记生产批次、产地/原料和原始生产信息。", "仅维护本人负责批次的基础生产数据。"],
            "加工厂": ["加工厂", "维护加工、包装、入库等生产流转记录。", "仅能更新授权加工环节的信息，不能改写其他主体的历史记录。"],
            "质检机构": ["质检机构", "录入检测结果并输出批次质量结论。", "仅能维护检测相关数据，不参与生产与销售数据改写。"],
            "物流商": ["物流商", "更新运输节点、交接状态和物流追踪信息。", "仅能维护物流环节状态，不能修改批次源头信息。"],
            "经销商": ["经销商", "维护上架、销售和去向记录，支撑终端查询。", "仅能处理销售环节相关数据，不可修改前序生产记录。"],
            "消费者": ["消费者", "查询产品溯源结果并核验关键信息。", "仅具备查询权限，不参与业务数据写入。"],
            "监管方": ["监管方", "查看全流程记录、审计异常并执行监管决策。", "以监管与核查为主，不直接填报普通业务数据。"],
        }
        ordered_roles = [role for role in ROLE_DOMAIN_ORDERS["traceability"] if role in roles]
    else:
        row_map = {}
        ordered_roles = list(roles)

    rows: list[list[str]] = []
    for role in ordered_roles:
        rows.append(list(row_map.get(role, _generic_role_row(role))))
    for role in roles:
        if role not in ordered_roles:
            rows.append(_generic_role_row(role))
    return rows[:12]


def _detect_domain_key(
    title: str,
    api_items: list[str],
    page_names: list[str],
    flow_items: list[str],
    *,
    blockchain_enabled: bool = False,
    allow_legacy_domain_packs: bool = False,
) -> str:
    if not allow_legacy_domain_packs:
        return "generic_blockchain" if blockchain_enabled else "general_system"
    text = " ".join([title] + api_items + page_names + flow_items).lower()
    trace_tokens = ["trace", "traceability", "logistics", "qrcode", "溯源", "二维码", "supply chain", "供应链"]
    health_tokens = ["health", "medical", "ehr", "patient", "doctor", "医疗", "病历", "患者", "医生"]
    trace_score = sum(1 for token in trace_tokens if token in text)
    health_score = sum(1 for token in health_tokens if token in text)
    if blockchain_enabled and trace_score >= 2 and trace_score >= health_score:
        return "traceability"
    if blockchain_enabled and health_score > 0:
        return "health_record"
    return "generic_blockchain" if blockchain_enabled else "general_system"


def _generic_module_test_specs() -> list[dict[str, str]]:
    return [
        {"key": "identity", "kind": "identity-test-table", "label": "用户与身份管理", "section": "6.2.1 用户与身份管理功能测试"},
        {"key": "service", "kind": "service-test-table", "label": "核心业务处理", "section": "6.2.2 核心业务处理功能测试"},
        {"key": "content", "kind": "content-test-table", "label": "信息发布与主数据管理", "section": "6.2.3 信息发布与主数据管理功能测试"},
        {"key": "query", "kind": "query-test-table", "label": "查询统计与结果反馈", "section": "6.2.4 查询统计与结果反馈功能测试"},
        {"key": "security", "kind": "security-test-table", "label": "权限控制与审计保障", "section": "6.2.5 权限控制与审计保障功能测试"},
    ]


def _pick_matches(candidates: list[str], keywords: list[str], limit: int = 4) -> list[str]:
    lowered_keywords = [keyword.lower() for keyword in keywords]
    matches: list[str] = []
    for candidate in candidates:
        lowered = candidate.lower()
        if any(keyword in lowered for keyword in lowered_keywords) and candidate not in matches:
            matches.append(candidate)
        if len(matches) >= limit:
            break
    return matches


def _pick_preferred_values(candidates: list[str], preferred_values: list[str], limit: int = 4) -> list[str]:
    matches: list[str] = []
    lowered_candidates = [(candidate, candidate.lower()) for candidate in candidates]
    for preferred in preferred_values:
        lowered_preferred = preferred.lower()
        for candidate, lowered_candidate in lowered_candidates:
            if lowered_preferred in lowered_candidate and candidate not in matches:
                matches.append(candidate)
                break
        if len(matches) >= limit:
            break
    return matches


def _compact_join(values: list[str], *, limit: int = 4, separator: str = "、") -> str:
    merged: list[str] = []
    for value in values:
        clean = re.sub(r"\s+", " ", str(value or "").strip())
        clean = clean.strip(" ：:-、，,;；")
        if clean and clean not in merged:
            merged.append(clean)
        if len(merged) >= limit:
            break
    return separator.join(merged) if merged else "-"


def _pick_flow_texts(flow_items: list[str], domain_key: str, limit: int = 3) -> list[str]:
    if domain_key == "traceability":
        keyword_groups = [
            ["批次", "上链", "存证", "录入"],
            ["加工", "质检", "物流", "销售", "环节"],
            ["扫码", "查询", "溯源", "二维码", "验证"],
        ]
    elif domain_key == "health_record":
        keyword_groups = [
            ["上传", "确认", "存证", "档案"],
            ["授权", "撤销", "权限", "访问"],
            ["查询", "审计", "追溯", "统计"],
        ]
    else:
        keyword_groups = [
            ["录入", "提交", "上链", "存证"],
            ["授权", "权限", "审核", "校验"],
            ["查询", "审计", "追溯", "统计"],
        ]

    selected: list[str] = []
    for keywords in keyword_groups:
        candidates = [item for item in flow_items if item not in selected and any(keyword in item for keyword in keywords)]
        match = None
        if candidates:
            match = sorted(
                candidates,
                key=lambda item: (
                    -sum(1 for keyword in keywords if keyword in item),
                    abs(len(item) - 18),
                    len(item),
                ),
            )[0]
        if match:
            selected.append(match)

    if len(selected) < limit:
        generic_keywords = ["流程", "录入", "上链", "查询", "扫码", "物流", "销售", "质检", "授权", "审计"]
        ranked = sorted(
            (item for item in flow_items if item not in selected),
            key=lambda item: (
                -sum(2 for keyword in generic_keywords if keyword in item),
                abs(len(item) - 18),
                len(item),
            ),
        )
        for item in ranked:
            if item not in selected:
                selected.append(item)
            if len(selected) >= limit:
                break

    while len(selected) < limit:
        selected.append(f"核心业务流程草案 {len(selected) + 1}")
    return selected[:limit]


def _build_technology_assets(
    project_root: Path,
    manifest: dict[str, Any],
    source_paths: dict[str, str],
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    stack = manifest.get("detected_stack", {})
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    rows = [
        ["前端", stack.get("frontend_framework", "unknown"), "承担页面展示、表单交互、角色操作入口与状态反馈。"],
        ["后端", stack.get("backend_framework", "unknown"), "负责接口提供、业务编排、权限控制与数据处理。"],
        ["数据库", stack.get("database_kind", "unknown"), "保存用户、业务主档、过程记录、测试与运行相关数据。"],
    ]
    if blockchain_enabled:
        rows.extend(
            [
                ["区块链", CHAIN_LABELS.get(manifest["chain_platform"], manifest["chain_platform"]), "保存关键摘要、状态约束与可信凭证。"],
                ["链交互", stack.get("chain_sdk", "unknown"), "完成后端与区块链之间的交易提交、查询与回执处理。"],
            ]
        )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "tech-stack-summary",
            "技术栈与关键组件清单",
            chapter_candidates=["02-系统开发工具及技术介绍.md"],
            section_candidates=["2.1 技术栈与选型概览"],
            evidence_level="derived",
            note="由 manifest.detected_stack 与 source_paths 自动汇总，适合写入技术选型表。",
            table_headers=["层次", "技术/平台", "主要作用"],
            table_rows=rows,
        ),
    )
    return assets


def _build_role_assets(
    project_root: Path,
    roles: list[str],
    domain_key: str,
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    rows = _role_matrix_rows(domain_key, roles)
    if rows:
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                "role-matrix",
                "系统角色与职责摘要",
                chapter_candidates=["03-需求分析.md"],
                section_candidates=["3.3 角色与用例分析"],
                evidence_level="derived",
                note="可直接转为需求分析中的角色职责表；正文不应暴露源文件名、证据路径或调试字段。",
                table_headers=["角色", "主要职责", "权限边界"],
                table_rows=rows,
            ),
        )
    return assets


def _build_derived_diagram_assets(
    project_root: Path,
    manifest: dict[str, Any],
    source_paths: dict[str, str],
    page_names: list[str],
    api_items: list[str],
    table_names: list[str],
    flow_items: list[str],
    *,
    domain_key: str | None = None,
    blockchain_enabled: bool | None = None,
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    section_assets = {
        "architecture": _empty_assets(),
        "database_design": _empty_assets(),
        "business_flows": _empty_assets(),
    }
    stack = manifest.get("detected_stack", {})
    if blockchain_enabled is None:
        blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    if domain_key is None:
        domain_key = _detect_domain_key(
            manifest.get("title", ""),
            api_items,
            page_names,
            flow_items,
            blockchain_enabled=blockchain_enabled,
        )

    architecture_lines = [
        f"表现层: {stack.get('frontend_framework', 'unknown')} | source: {source_paths.get('frontend') or 'missing'}",
        f"业务层: {stack.get('backend_framework', 'unknown')} | source: {source_paths.get('backend') or 'missing'}",
        f"数据层: {stack.get('database_kind', 'unknown')} | source: {source_paths.get('database') or 'missing'}",
    ]
    if blockchain_enabled:
        architecture_lines.append(
            f"区块链层: {CHAIN_LABELS.get(manifest['chain_platform'], manifest['chain_platform'])} | source: {source_paths.get('contracts') or source_paths.get('chaincode') or 'missing'}"
        )
    _add_asset(
        section_assets["architecture"],
        _make_asset(
            project_root,
            "figures",
            "architecture-diagram",
            "系统总体架构图草案",
            chapter_candidates=["04-系统设计.md"],
            section_candidates=["4.1 系统架构设计"],
            evidence_level="derived",
            note="由项目目录和技术栈自动派生的架构图草案；写作时应保留图题，并依据 placeholder_text 绘制或显式占位。",
            placeholder_text="\n".join(architecture_lines),
        ),
    )

    er_lines = [f"核心实体: {name}" for name in table_names[:12]]
    if not er_lines:
        er_lines = ["核心实体待根据数据库脚本补充"]
    _add_asset(
        section_assets["database_design"],
        _make_asset(
            project_root,
            "figures",
            "er-diagram",
            "数据库E-R图草案",
            chapter_candidates=["04-系统设计.md"],
            section_candidates=["4.3.2 概念模型 E-R"],
            evidence_level="derived",
            note="由数据库表清单自动派生的 E-R 图草案；若未补正式配图，正文必须保留图题和占位说明。",
            placeholder_text="\n".join(er_lines),
        ),
    )

    if domain_key == "traceability":
        function_specs = [
            ("用户与权限管理", ["login", "register", "user", "org", "audit"], ["login", "register", "user"]),
            ("批次与主档管理", ["batch", "origin", "material", "category", "product"], ["batch", "batchtrace"]),
            ("生产流转记录管理", ["production", "process", "inspection", "storage", "logistics", "sale"], ["production", "process", "inspection", "storage", "logistics", "sale"]),
            ("溯源码与追溯查询", ["trace", "qrcode"], ["trace", "batchtrace"]),
            ("监管预警与审计分析", ["warning", "freeze", "recall", "history", "dashboard", "log"], ["warning", "dashboard", "audit"]),
        ]
    elif domain_key == "health_record":
        function_specs = [
            ("用户与身份管理", ["login", "register", "user", "doctor", "patient"], ["login", "register", "profile"]),
            ("健康档案管理", ["record", "health", "patient", "diagnosis"], ["record", "health", "patient"]),
            ("访问授权管理", ["grant", "revoke", "permission", "access"], ["grant", "revoke", "access"]),
            ("查询与审计追溯", ["audit", "query", "trace", "stats"], ["audit", "query", "trace"]),
        ]
    else:
        function_specs = [
            ("用户与身份管理", ["login", "register", "user", "auth"], ["login", "register", "user"]),
            ("核心业务管理", ["record", "batch", "data", "business"], ["record", "batch", "data"]),
            ("审计与查询分析", ["audit", "query", "trace", "stats"], ["audit", "query", "trace"]),
        ]

    function_lines: list[str] = []
    for label, api_keywords, page_keywords in function_specs:
        api_matches = _pick_matches(api_items, api_keywords, limit=3)
        page_matches = _pick_matches(page_names, page_keywords, limit=2)
        detail_parts: list[str] = []
        if api_matches:
            detail_parts.append("API: " + ", ".join(api_matches))
        if page_matches:
            detail_parts.append("页面: " + ", ".join(page_matches))
        if not detail_parts:
            detail_parts.append("依据业务流程与角色职责补充")
        function_lines.append(f"{label}: " + " | ".join(detail_parts))
    _add_asset(
        section_assets["business_flows"],
        _make_asset(
            project_root,
            "figures",
            "system-function-structure",
            "系统功能结构图草案",
            chapter_candidates=["05-系统实现.md"],
            section_candidates=["5 系统实现"],
            evidence_level="derived",
            note="由页面和接口线索自动派生的功能结构图草案；写作时应保留图题，并按 placeholder_text 组织图示或显式占位。",
            placeholder_text="\n".join(function_lines),
        ),
    )

    flow_placeholders = _pick_flow_texts(flow_items, domain_key, limit=3)
    for index, flow_text in enumerate(flow_placeholders[:3], start=1):
        _add_asset(
            section_assets["business_flows"],
            _make_asset(
                project_root,
                "figures",
                "flow-diagram",
                f"核心业务流程图草案 {index}",
                chapter_candidates=["04-系统设计.md"],
                section_candidates=[f"4.5.{index}"],
                evidence_level="derived",
                note="由业务流程线索自动派生的流程图草案；正文应保留图题，并根据 placeholder_text 绘制或占位。",
                placeholder_text=flow_text,
            ),
        )
    return section_assets


def _parse_api_rows(
    api_items: list[str],
    backend_evidence: list[dict[str, Any]],
    interface_entries: list[dict[str, str]] | None = None,
) -> list[list[str]]:
    path_by_claim: dict[str, str] = {}
    for item in backend_evidence:
        if item["claim"].startswith("backend api detected: "):
            label = item["claim"].removeprefix("backend api detected: ")
            path_by_claim[_normalize_api_label(label)] = item["path"]
    entry_map = {entry["label"]: entry for entry in interface_entries or []}
    ordered_labels = _prepend_unique(api_items, [entry["label"] for entry in interface_entries or []], limit=20)
    rows: list[list[str]] = []
    for api in ordered_labels[:16]:
        normalized = _normalize_api_label(api)
        method, route = _split_api_label(normalized)
        entry = entry_map.get(normalized, {})
        summary_parts = [entry.get("title", "").strip()]
        if entry.get("permission"):
            summary_parts.append(f"权限：{entry['permission']}")
        rows.append([method, route, "；".join(part for part in summary_parts if part) or "-"])
    return rows


def _build_api_assets(
    project_root: Path,
    api_items: list[str],
    backend_evidence: list[dict[str, Any]],
    backend_api_doc: tuple[Path, str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    interface_entries = (
        _extract_interface_doc_route_entries(project_root, backend_api_doc[0], backend_api_doc[1]) if backend_api_doc else []
    )
    rows = _parse_api_rows(api_items, backend_evidence, interface_entries)
    if rows:
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                "api-index-table",
                "核心接口清单",
                chapter_candidates=["05-系统实现.md"],
                section_candidates=["5 系统实现"],
                evidence_level="derived",
                note="适用于系统实现章节的接口摘要表。",
                source_path_override=backend_api_doc and make_relative(backend_api_doc[0], project_root) or "",
                table_headers=["方法", "路径", "接口说明"],
                table_rows=rows,
            ),
        )
    return assets


def _build_database_assets(
    project_root: Path,
    database_file: Path | None,
    table_names: list[str],
    database_doc: tuple[Path, str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    details = _parse_sql_table_details(database_file)
    details_by_table = {detail["table"]: detail for detail in details}
    doc_entries = (
        _extract_database_doc_table_entries(project_root, database_doc[0], database_doc[1]) if database_doc else {}
    )
    rows: list[list[str]] = []
    for detail in details[:16]:
        key_columns = ", ".join(column["name"] for column in detail["columns"][:5])
        purpose = doc_entries.get(detail["table"], {}).get("purpose", "")
        rows.append([detail["table"], purpose or "-", key_columns or "-"])
    if not rows and table_names:
        for name in table_names[:16]:
            purpose = doc_entries.get(name, {}).get("purpose", "")
            rows.append([name, purpose or "-", "-"])
    if rows:
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                "database-table-summary",
                "核心数据表摘要",
                path=database_file,
                chapter_candidates=["04-系统设计.md"],
                section_candidates=["4.3 主要数据表结构描述"],
                evidence_level="derived",
                note="适用于第 4 章数据库设计表。",
                source_path_override=_join_source_paths(
                    database_doc and make_relative(database_doc[0], project_root) or "",
                    make_relative(database_file, project_root) if database_file else "",
                ),
                table_headers=["数据表", "主要用途", "关键字段"],
                table_rows=rows,
            ),
        )
    selected_tables = [
        table_name
        for table_name in _prepend_unique(table_names, DATABASE_FIELD_TABLE_PRIORITY, limit=8)
        if table_name in details_by_table
    ]
    for table_name in selected_tables:
        detail = details_by_table[table_name]
        doc_entry = doc_entries.get(table_name, {})
        doc_fields = doc_entry.get("fields", {})
        display_title = str(doc_entry.get("display_title") or table_name).strip()
        field_rows: list[list[str]] = []
        for column in detail["columns"]:
            field_meta = doc_fields.get(column["name"], {})
            field_rows.append(
                [
                    column["name"],
                    column["type"],
                    column["length"],
                    column["nullable"],
                    column["is_primary"],
                    field_meta.get("description", "-"),
                ]
            )
        if not field_rows:
            continue
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                f"database-table-structure-{table_name.replace('_', '-')}",
                f"{display_title} {table_name}",
                path=database_file,
                chapter_candidates=["04-系统设计.md"],
                section_candidates=["4.3.3 主要数据表结构描述"],
                evidence_level="derived",
                note="适用于第 4 章数据库设计中的字段级数据字典表。",
                source_path_override=_join_source_paths(
                    database_doc and make_relative(database_doc[0], project_root) or "",
                    make_relative(database_file, project_root) if database_file else "",
                ),
                table_headers=["字段名", "类型", "长度", "允许为空", "是否为主键", "字段描述"],
                table_rows=field_rows,
            ),
        )
    return assets


def _build_traceability_design_table_assets(
    project_root: Path,
    page_names: list[str],
    table_names: list[str],
    blockchain_items: list[str],
    function_doc: tuple[Path, str] | None = None,
    frontend_plan_doc: tuple[Path, str] | None = None,
    backend_plan_doc: tuple[Path, str] | None = None,
    database_doc: tuple[Path, str] | None = None,
    chaincode_doc: tuple[Path, str] | None = None,
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    section_assets = {
        "architecture": _empty_assets(),
        "blockchain_design": _empty_assets(),
    }

    frontend_labels = _extract_heading_labels(frontend_plan_doc[1]) if frontend_plan_doc else []
    backend_labels = _extract_heading_labels(backend_plan_doc[1]) if backend_plan_doc else []
    source_path = _join_source_paths(
        function_doc and make_relative(function_doc[0], project_root) or "",
        frontend_plan_doc and make_relative(frontend_plan_doc[0], project_root) or "",
        backend_plan_doc and make_relative(backend_plan_doc[0], project_root) or "",
        database_doc and make_relative(database_doc[0], project_root) or "",
        chaincode_doc and make_relative(chaincode_doc[0], project_root) or "",
    )

    module_rows: list[list[str]] = []
    for spec in TRACEABILITY_MODULE_MAPPING_SPECS:
        frontend_hits = _pick_matches(frontend_labels or page_names, spec["frontend_keywords"], limit=4)
        backend_hits = _pick_matches(backend_labels, spec["backend_keywords"], limit=3)
        table_hits = _pick_preferred_values(table_names, spec["table_keywords"], limit=4)
        chain_hits = _pick_preferred_values(blockchain_items, spec["chain_keywords"], limit=3)
        frontend_output = spec.get("frontend_output") or _compact_join(frontend_hits or spec["frontend_fallback"], limit=4)
        backend_output = spec.get("backend_output") or _compact_join(backend_hits or spec["backend_fallback"], limit=3)
        data_output = spec.get("data_output") or _compact_join(table_hits + chain_hits, limit=5)
        module_rows.append(
            [
                spec["label"],
                spec["responsibility"],
                frontend_output,
                backend_output,
                data_output,
            ]
        )

    if module_rows:
        _add_asset(
            section_assets["architecture"],
            _make_table_asset(
                project_root,
                "module-design-mapping-table",
                "表4.1 功能模块—设计落点映射",
                chapter_candidates=["04-系统设计.md"],
                section_candidates=["4.2.1 模块划分与分层落点"],
                evidence_level="derived",
                note="依据功能模块规划、前端页面规划、后端模块规划、数据库设计与链路能力设计汇总生成。",
                source_path_override=source_path,
                table_headers=["功能模块", "主要职责", "前端落点", "后端/服务落点", "数据与链上落点"],
                table_rows=module_rows,
            ),
        )

    security_rows: list[list[str]] = []
    for spec in TRACEABILITY_SECURITY_SPECS:
        table_hits = _pick_preferred_values(table_names, spec["table_keywords"], limit=3)
        chain_hits = _pick_preferred_values(blockchain_items, spec["chain_keywords"], limit=3)
        location_output = spec.get("location_output") or _compact_join(table_hits + chain_hits, limit=5)
        security_rows.append(
            [
                spec["risk"],
                spec["manifestation"],
                spec["mechanism"],
                location_output,
            ]
        )

    if security_rows:
        _add_asset(
            section_assets["blockchain_design"],
            _make_table_asset(
                project_root,
                "security-risk-summary-table",
                "表4.4 安全机制—风险—落点汇总",
                chapter_candidates=["04-系统设计.md"],
                section_candidates=["4.6.2 安全机制汇总"],
                evidence_level="derived",
                note="依据功能模块规划、后端权限规划、数据库设计与链码权限设计汇总生成。",
                source_path_override=source_path,
                table_headers=["风险", "主要表现", "设计机制", "落点"],
                table_rows=security_rows,
            ),
        )
    return section_assets


def _build_blockchain_assets(
    project_root: Path,
    blockchain_items: list[str],
    blockchain_evidence: list[dict[str, Any]],
    chaincode_doc: tuple[Path, str] | None = None,
    chain_platform: str = "auto",
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    doc_entries = (
        _extract_chaincode_doc_function_entries(project_root, chaincode_doc[0], chaincode_doc[1]) if chaincode_doc else {}
    )
    evidence_map: dict[str, dict[str, Any]] = {}
    for item in blockchain_evidence:
        claim = item["claim"]
        if claim.startswith(("chaincode transaction detected: ", "contract function detected: ")):
            name = claim.split(": ", 1)[1]
            if re.match(r"^[A-Z][A-Za-z0-9_]+$", name) and name not in evidence_map:
                evidence_map[name] = item
    ordered_names = _prepend_unique(
        blockchain_items,
        list(doc_entries),
        limit=20,
    )
    tx_rows: list[list[str]] = []
    for name in ordered_names:
        if not re.match(r"^[A-Z][A-Za-z0-9_]+$", name):
            continue
        entry = doc_entries.get(name, {})
        evidence_item = evidence_map.get(name, {})
        symbol = evidence_item.get("symbol", name)
        purpose = entry.get("purpose", "")
        tx_rows.append([name, purpose or "-", symbol])
    if not tx_rows:
        tx_rows = [[item, "-", item] for item in blockchain_items[:16] if re.match(r"^[A-Z][A-Za-z0-9_]+$", item)]
    if tx_rows:
        if chain_platform == "fisco":
            tx_title = "合约事务与关键链上能力清单"
            section_title = "4.4 区块链与合约设计"
            tx_note = "适用于区块链设计章节的合约函数清单。"
        else:
            tx_title = "链码事务与关键链上能力清单"
            section_title = "4.4 区块链与链码设计"
            tx_note = "适用于区块链设计章节的链码事务清单。"
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                "blockchain-transaction-table",
                tx_title,
                chapter_candidates=["04-系统设计.md"],
                section_candidates=[section_title],
                evidence_level="derived",
                note=tx_note,
                source_path_override=chaincode_doc and make_relative(chaincode_doc[0], project_root) or "",
                table_headers=["事务/函数", "主要用途", "符号"],
                table_rows=tx_rows[:16],
            ),
        )
    return assets


def _pick_test_candidate(
    candidates: list[dict[str, str]],
    keywords: list[str],
) -> dict[str, str] | None:
    best: dict[str, str] | None = None
    best_score = 0
    for candidate in candidates:
        haystack = candidate["match_text"]
        score = sum(2 for keyword in keywords if keyword.lower() in haystack)
        score += int(candidate.get("priority", "0"))
        if score > best_score:
            best = candidate
            best_score = score
    return best


def _test_module_case_specs(domain_key: str) -> list[dict[str, Any]]:
    if domain_key == "traceability":
        return [
            {
                "label": "用户与权限管理",
                "keywords": ["login", "register", "auth", "审核", "权限", "role", "msp", "account"],
                "focus": "验证注册登录、机构审核、角色分配与越权拦截是否正确生效。",
            },
            {
                "label": "批次与主档管理",
                "keywords": ["batch", "origin", "material", "category", "producer", "批次", "品类", "产地", "原料"],
                "focus": "验证品类、产地/原料、批次建档及批次历史查询是否能够贯通。",
            },
            {
                "label": "生产流转记录管理",
                "keywords": ["production", "process", "inspection", "storage", "logistics", "sale", "lifecycle", "流转"],
                "focus": "验证生产、加工、质检、仓储、物流、销售等环节能否按阶段推进。",
            },
            {
                "label": "溯源码与追溯查询",
                "keywords": ["trace", "qrcode", "public query", "anti_fake", "溯源", "扫码", "query_count"],
                "focus": "验证溯源码绑定、公开查询、防伪标记与结果展示是否一致。",
            },
            {
                "label": "监管预警与审计分析",
                "keywords": ["warning", "freeze", "unfreeze", "retry", "dashboard", "logs", "recall"],
                "focus": "验证预警处置、冻结解冻、交易重试与日志审计能力。",
            },
        ]
    if domain_key == "health_record":
        return [
            {
                "label": "用户与身份管理",
                "keywords": ["login", "register", "doctor", "patient", "auth", "user"],
                "focus": "验证注册登录、身份区分与权限拦截。",
            },
            {
                "label": "健康档案管理",
                "keywords": ["record", "health", "patient", "upload", "diagnosis"],
                "focus": "验证档案创建、更新、查询与状态同步。",
            },
            {
                "label": "访问授权管理",
                "keywords": ["grant", "revoke", "authorization", "acl", "permission"],
                "focus": "验证授权、撤销与访问控制是否按预期生效。",
            },
            {
                "label": "查询与审计追溯",
                "keywords": ["query", "audit", "trace", "history", "log"],
                "focus": "验证带权限查询、审计留痕与追溯结果。",
            },
        ]
    return [
        {"label": "核心业务流程", "keywords": ["create", "query", "flow", "流程"], "focus": "验证核心业务流程是否跑通。"},
        {"label": "权限与安全控制", "keywords": ["auth", "permission", "role", "access"], "focus": "验证角色权限和访问控制。"},
        {"label": "查询与审计能力", "keywords": ["query", "trace", "audit", "log"], "focus": "验证查询返回与审计链路。"},
    ]


def _build_test_assets(
    project_root: Path,
    doc_texts: list[tuple[Path, str]],
    demo_evidence: list[dict[str, Any]],
    *,
    manifest_title: str = "",
    flow_items: list[str] | None = None,
    domain_key: str | None = None,
    blockchain_enabled: bool = False,
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    flow_items = flow_items or []
    rows: list[list[str]] = []
    overall_doc = _find_doc_text(doc_texts, "总体项目文档")
    start_doc = _find_doc_text(doc_texts, "启动脚本说明")
    deploy_doc = _find_doc_text(doc_texts, "test-network部署说明", "部署说明")
    backend_report = _find_doc_text(doc_texts, "test_report")
    manual_test_doc = _find_doc_text(doc_texts, "全流程手动测试文档")
    frontend_test_doc = _find_doc_text(doc_texts, "前端全流程手动测试")

    backend_report_path = make_relative(backend_report[0], project_root) if backend_report else ""
    manual_test_path = make_relative(manual_test_doc[0], project_root) if manual_test_doc else ""
    frontend_test_path = make_relative(frontend_test_doc[0], project_root) if frontend_test_doc else ""
    start_doc_path = make_relative(start_doc[0], project_root) if start_doc else ""
    deploy_doc_path = make_relative(deploy_doc[0], project_root) if deploy_doc else ""
    overall_doc_path = make_relative(overall_doc[0], project_root) if overall_doc else ""
    prioritized_test_paths = {path for path in [backend_report_path, manual_test_path, frontend_test_path] if path}

    def add_test_document(path: Path, title: str, selection_score: int) -> None:
        _add_asset(
            assets,
            _make_asset(
                project_root,
                "test_artifacts",
                "test-document",
                title,
                path=path,
                chapter_candidates=["06-系统测试.md"],
                section_candidates=["6.2 功能测试"],
                evidence_level="explicit",
                note="测试文档资产，可用于测试章节的证据引用。",
                selection_score=selection_score,
                selection_group=f"test-doc:{path.stem.lower()}",
            ),
        )

    if backend_report:
        add_test_document(backend_report[0], "后端回归测试报告", 100)
    if manual_test_doc:
        add_test_document(manual_test_doc[0], "全流程手动测试文档", 92)
    if frontend_test_doc:
        add_test_document(frontend_test_doc[0], "前端全流程手动测试文档", 84)

    for item in demo_evidence[:20]:
        rows.append([item["symbol"], item["path"], item["claim"][:80]])
        if not item["path"].endswith((".md", ".txt")):
            continue
        if item["path"] == overall_doc_path or item["path"] in prioritized_test_paths:
            continue
        doc_path = project_root / item["path"]
        if not doc_path.exists():
            continue
        if _optional_test_doc_priority(doc_path, read_text_safe(doc_path)) is None:
            continue
        _add_asset(
            assets,
            _make_asset(
                project_root,
                "test_artifacts",
                "test-document",
                item["symbol"],
                path=project_root / item["path"],
                chapter_candidates=["06-系统测试.md"],
                section_candidates=["6.2 功能测试"],
                evidence_level="explicit",
                note="测试文档资产，可用于测试章节的证据引用。",
                selection_score=40,
                selection_group=f"test-doc:{Path(item['path']).stem.lower()}",
            ),
        )
    for path, text in doc_texts:
        rel_path = make_relative(path, project_root)
        if rel_path == overall_doc_path or rel_path in prioritized_test_paths:
            continue
        if _optional_test_doc_priority(path, text) is None:
            continue
        _add_asset(
            assets,
            _make_asset(
                project_root,
                "test_artifacts",
                "test-document",
                path.stem,
                path=path,
                chapter_candidates=["06-系统测试.md"],
                section_candidates=["6.2 功能测试"],
                evidence_level="explicit",
                note="测试文档资产，可用于测试章节的证据引用。",
                selection_score=40,
                selection_group=f"test-doc:{path.stem.lower()}",
            ),
        )

    def fallback_value(value: str, placeholder: str = "待根据当前测试环境补充") -> str:
        return value.strip() if value and value.strip() else placeholder

    def find_line(text: str, pattern: str) -> str:
        match = re.search(pattern, text, flags=re.I | re.M)
        if not match:
            return ""
        value = match.group(1).strip()
        value = re.sub(r"`", "", value)
        return value

    backend_text = backend_report[1] if backend_report else ""
    frontend_text = frontend_test_doc[1] if frontend_test_doc else ""
    overall_text = overall_doc[1] if overall_doc else ""
    deploy_text = deploy_doc[1] if deploy_doc else ""
    tech_route_rows = _extract_markdown_table_rows(overall_text, ["层次", "技术选型", "说明"])
    tech_route_map = {row["层次"]: row for row in tech_route_rows}

    backend_stack = find_line(backend_text, r"1\.\s*Backend:\s*(.+)")
    fabric_network = find_line(backend_text, r"2\.\s*Fabric network:\s*(.+)")
    chaincode_name = find_line(backend_text, r"3\.\s*Chaincode:\s*(.+)")
    database_desc = find_line(backend_text, r"4\.\s*Database:\s*(.+)")
    server_os = find_line(overall_text, r"3\.\s*操作系统[：:]\s*(.+)") or find_line(overall_text, r"\|\s*操作系统\s*\|\s*([^|]+)\|")
    frontend_url = find_line(frontend_text, r"-\s*前端[：:]\s*(.+)")
    backend_url = find_line(frontend_text, r"-\s*后端 API[：:]\s*(.+)")
    backend_port = find_line(overall_text, r"1\.\s*后端端口[：:]\s*(.+)")
    frontend_port = find_line(overall_text, r"2\.\s*前端端口[：:]\s*(.+)")
    browser_desc = "待根据实际页面验证浏览器补充"
    test_tool_desc = "浏览器开发者工具 / Postman" if ("Postman" in (manual_test_doc[1] if manual_test_doc else "")) else "待根据实际测试工具补充"

    if domain_key is None:
        domain_key = _detect_domain_key(manifest_title, [], [], flow_items, blockchain_enabled=blockchain_enabled)
    all_docs_text = "\n".join(text for _, text in doc_texts)
    docs_lower = all_docs_text.lower()

    backend_framework = tech_route_map.get("后端框架", {}).get("技术选型", "")
    database_label = tech_route_map.get("数据库", {}).get("技术选型", "")
    chain_platform = tech_route_map.get("区块链平台", {}).get("技术选型", "")
    chain_sdk = tech_route_map.get("链交互方式", {}).get("技术选型", "")
    frontend_framework = tech_route_map.get("前端框架", {}).get("技术选型", "")
    frontend_ui = tech_route_map.get("UI 组件库", {}).get("技术选型", "")
    frontend_stack_real = find_line(frontend_text, r"\|\s*前端技术栈\s*\|\s*`?([^|`]+)`?\s*\|")
    chain_access_desc = find_line(frontend_text, r"\|\s*区块链接入\s*\|\s*`?([^|`]+)`?\s*\|")
    screenshot_dir = find_line(frontend_text, r"\|\s*截图目录\s*\|\s*`?([^|`]+)`?\s*\|")

    if domain_key == "health_record":
        if not backend_framework:
            backend_framework = "Spring Boot + MyBatis" if "spring boot" in docs_lower else "Spring Boot + MyBatis"
        if not database_label:
            database_label = "MySQL"
        if not chain_platform:
            chain_platform = "FISCO BCOS"
        if not chain_sdk:
            chain_sdk = "WeBASE Front / WeBASE Sign + FISCO BCOS Java SDK"
        if not frontend_framework:
            frontend_framework = "Vue2"
        if not frontend_ui and "element ui" in f"{frontend_text} {all_docs_text}".lower():
            frontend_ui = "Element UI"
        browser_desc = "Chrome / Edge（按实际测试浏览器补充版本号）" if frontend_url else browser_desc
        if "playwright" in frontend_text.lower() or "自动化补图脚本" in frontend_text:
            test_tool_desc = "前端全流程手动测试文档 + Playwright 补图脚本 + 浏览器开发者工具"
    else:
        if not backend_framework:
            backend_framework = fallback_value(re.sub(r"`", "", backend_stack), "待根据后端实现补充")
        if not database_label:
            database_label = "MySQL" if "mysql" in database_desc.lower() else "待根据数据库环境补充"
        if blockchain_enabled and not chain_platform:
            chain_platform = "Hyperledger Fabric 2.4.9" if "fabric" in f"{fabric_network} {deploy_text}".lower() else "待根据链网环境补充"
        if blockchain_enabled and not chain_sdk:
            chain_sdk = "Fabric Gateway" if "gateway" in backend_stack.lower() or "gateway" in backend_text.lower() else "待补充"
        if not frontend_framework:
            frontend_framework = "Vue 3"
    frontend_stack = frontend_stack_real or frontend_framework
    if frontend_ui and frontend_ui not in frontend_stack:
        frontend_stack = f"{frontend_framework} + {frontend_ui}"
    elif domain_key != "health_record" and "Vue 3 + TypeScript + Pinia + Vue Router + Axios + Ant Design Vue" in frontend_text:
        frontend_stack = "Vue 3 + Ant Design Vue"

    server_hardware_rows = [
        ["CPU", "待根据当前测试主机补充"],
        ["内存", "待根据当前测试主机补充"],
        ["磁盘", "待根据当前测试主机补充"],
    ]
    server_software_rows = [
        ["操作系统", fallback_value(server_os)],
        ["后端", backend_framework + (f"；默认端口 {backend_port}" if backend_port else "")],
        ["数据库", database_label],
    ]
    if blockchain_enabled:
        server_software_rows.extend(
            [
                ["区块链平台", chain_platform + (f"；网络 {fabric_network}" if fabric_network else "")],
                ["链交互组件", chain_sdk + (f"；链码 {chaincode_name}" if chaincode_name else "")],
            ]
        )
    client_hardware_rows = [
        ["CPU", "待根据当前测试主机补充"],
        ["内存", "待根据当前测试主机补充"],
        ["磁盘", "待根据当前测试主机补充"],
    ]
    client_software_rows = [
        ["操作系统", fallback_value(server_os)],
        ["浏览器", browser_desc],
        ["前端", frontend_stack + (f"；默认端口 {frontend_port}" if frontend_port else "")],
        ["测试工具", test_tool_desc],
    ]

    if domain_key == "health_record":
        env_rows = [
            [
                "服务端与数据支撑",
                f"{backend_framework} + {database_label}；后端接口基址 {backend_url or '待根据当前测试环境补充'}。",
                _join_source_paths(frontend_test_path, overall_doc_path),
            ],
            [
                "客户端与交互入口",
                f"{frontend_stack}；前端入口 {frontend_url or '待根据当前测试环境补充'}。",
                _join_source_paths(frontend_test_path, overall_doc_path),
            ],
            [
                "区块链与签名接入",
                f"{chain_access_desc or chain_platform}；链交互组件 {chain_sdk}。",
                _join_source_paths(frontend_test_path, deploy_doc_path, overall_doc_path),
            ],
            [
                "测试执行方式",
                f"2026-04-09 真实参数前端全流程手动测试文档 + 页面截图取证{f'（{screenshot_dir}）' if screenshot_dir else ''}。",
                _join_source_paths(frontend_test_path, manual_test_path),
            ],
        ]
    else:
        backend_env_bits = [backend_framework or "待根据后端实现补充"]
        if backend_port:
            backend_env_bits.append(f"后端默认端口 {backend_port}")
        if database_label:
            backend_env_bits.append(f"数据库 {database_label}")
        else:
            backend_env_bits.append("数据库待根据环境补充")

        frontend_env_bits = [frontend_stack or "待根据前端实现补充"]
        if frontend_url:
            frontend_env_bits.append(f"前端入口 {frontend_url}")
        elif frontend_port:
            frontend_env_bits.append(f"前端默认端口 {frontend_port}")
        else:
            frontend_env_bits.append("前端入口待根据当前测试环境补充")
        route_hints = []
        for route in ["/admin", "/trace"]:
            if route in f"{frontend_text} {overall_text}":
                route_hints.append(route)
        if route_hints:
            frontend_env_bits.append(f"常见入口 {'、'.join(route_hints)}")

        chain_env_bits = [chain_platform or "待根据链网环境补充", f"链交互组件 {chain_sdk or '待补充'}"]
        if chaincode_name:
            chain_env_bits.append(f"链码 {chaincode_name}")
        if fabric_network:
            chain_env_bits.append(f"网络 {fabric_network}")

        test_env_bits = []
        if manual_test_path:
            test_env_bits.append("手动全流程文档")
        if frontend_test_path:
            test_env_bits.append("前端测试文档")
        if backend_report_path:
            test_env_bits.append("后端测试报告")
        if screenshot_dir or frontend_test_path:
            test_env_bits.append("页面截图取证")
        if not test_env_bits:
            test_env_bits.append("待根据测试证据补充")

        env_rows = [
            [
                "服务端与数据支撑",
                "；".join(backend_env_bits) + "。",
                _join_source_paths(backend_report_path, start_doc_path, overall_doc_path),
            ],
            [
                "客户端与交互入口",
                "；".join(frontend_env_bits) + "。",
                _join_source_paths(frontend_test_path, start_doc_path, overall_doc_path),
            ],
        ]
        if blockchain_enabled:
            env_rows.append(
                [
                    "区块链与链码环境",
                    "；".join(chain_env_bits) + "。",
                    _join_source_paths(deploy_doc_path, overall_doc_path),
                ]
            )
        else:
            env_rows.append(
                [
                    "权限与运行保障",
                    "基于后端接口、数据库和运行日志验证角色权限控制、异常处理和运行状态反馈。",
                    _join_source_paths(backend_report_path, manual_test_path, overall_doc_path),
                ]
            )
        env_rows.append(
            [
                "测试执行方式",
                " + ".join(test_env_bits) + "。",
                _join_source_paths(manual_test_path, frontend_test_path, backend_report_path),
            ]
        )

    source_candidates: list[dict[str, str]] = []
    for path, text in doc_texts:
        rel_path = make_relative(path, project_root)
        lowered_name = f"{rel_path} {path.name}".lower()
        if any(keyword in lowered_name for keyword in ["测试", "test_report"]):
            source_candidates.append(
                {
                    "label": path.name,
                    "path": rel_path,
                    "match_text": f"{lowered_name} {text[:4000]}".lower(),
                    "priority": "3",
                }
            )
    for path in sorted((project_root / ".runtime" / "test-artifacts").glob("*.png")):
        title = _prettify_image_title(path)
        source_candidates.append(
            {
                "label": title,
                "path": make_relative(path, project_root),
                "match_text": title.lower(),
                "priority": "2",
            }
        )

    case_rows: list[list[str]] = []
    for spec in _test_module_case_specs(domain_key):
        match = _pick_test_candidate(source_candidates, spec["keywords"])
        case_rows.append(
            [
                spec["label"],
                match["label"] if match else "待补测试证据",
                spec["focus"],
                match["path"] if match else "",
            ]
        )

    verified_lines = _extract_markdown_section_lines(backend_report[1], "## Verified Scenarios", limit=12) if backend_report else []
    result_lines = _extract_markdown_section_lines(backend_report[1], "## Key Results", limit=12) if backend_report else []

    def pick_result_line(keywords: list[str]) -> str:
        combined = verified_lines + result_lines
        for line in combined:
            lowered = line.lower()
            if any(keyword.lower() in lowered for keyword in keywords):
                return line
        return ""

    if domain_key == "traceability":
        result_rows = [
            [
                "核心业务链路",
                "通过" if pick_result_line(["full batch lifecycle", "batch", "sale", "inspection"]) else "待补",
                pick_result_line(["full batch lifecycle", "batch", "sale", "inspection"]) or "待根据测试报告补充。",
            ],
            [
                "溯源防伪验证",
                "通过" if pick_result_line(["anti_fake_flag", "public queries", "trace code"]) else "待补",
                pick_result_line(["anti_fake_flag", "public queries", "trace code"]) or "待根据测试报告补充。",
            ],
            [
                "监管与交易重试",
                "通过" if pick_result_line(["retry", "warning", "recall"]) else "待补",
                pick_result_line(["retry", "warning", "recall"]) or "待根据测试报告补充。",
            ],
            [
                "权限与界面边界",
                "通过" if pick_result_line(["dealer login", "admin login", "unauthorized", "jwt"]) else "待补",
                pick_result_line(["dealer login", "admin login", "unauthorized", "jwt"]) or "待根据测试报告补充。",
            ],
        ]
        module_test_assets = [
            {
                "kind": "identity-test-table",
                "title": "用户与权限管理功能测试表",
                "section": "6.2.1 用户与权限管理功能测试",
                "note": "用户与权限管理测试表，优先依据后端测试报告和前端联调结果生成。",
                "rows": [
                    ["1", "管理员正确登录并访问受保护接口", "登录成功；受保护接口返回正常结果", "登录成功；相关接口返回 200" if pick_result_line(["admin login"]) else "待补"],
                    ["2", "输入错误密码或未携带 Token 访问接口", "登录失败或返回 401", "错误登录被拦截；未授权访问返回 401" if pick_result_line(["failed login", "unauthorized", "jwt"]) else "待补"],
                    ["3", "审核业务机构并提交重复组织标识", "审核成功；重复组织标识返回业务冲突", "审核流程正常完成；重复组织标识返回 409" if pick_result_line(["duplicate", "org", "409"]) or "409" in backend_text else "待补"],
                    ["4", "非管理员角色登录后访问管理员页面", "无法进入管理员工作台", "业务角色未触发管理员工作台请求，越权访问被拦截" if pick_result_line(["dealer login", "dashboard request"]) else "待补"],
                ],
            },
            {
                "kind": "batch-test-table",
                "title": "批次与主档管理功能测试表",
                "section": "6.2.2 批次与主档管理功能测试",
                "note": "批次与主档管理测试表，围绕品类、产地/原料、批次和链上历史生成。",
                "rows": [
                    ["1", "创建品类和产地/原料主档", "主档保存成功并可在页面查询", "创建成功；页面可正常回显"],
                    ["2", "创建产品批次", "批次保存成功；自动生成唯一溯源码并完成链上登记", "批次创建成功；生成有效溯源码；链上交易写入成功" if pick_result_line(["batch", "trace code"]) else "待补"],
                    ["3", "查询批次详情与链上历史", "返回批次主档和链上历史记录", "页面可查看批次详情；链上历史可正常查询"],
                ],
            },
            {
                "kind": "record-test-table",
                "title": "生产流转记录管理功能测试表",
                "section": "6.2.3 生产流转记录管理功能测试",
                "note": "生产流转记录测试表，围绕生产、加工、质检、仓储、物流和销售等环节生成。",
                "rows": [
                    ["1", "生产方提交生产记录", "生产记录保存成功并关联目标批次", "提交成功；页面和数据库均可查看记录"],
                    ["2", "加工厂与质检机构依次提交加工记录和质检记录", "阶段记录按顺序写入；质检结果正常回显", "加工与质检记录提交成功；批次状态按流程推进" if pick_result_line(["inspection", "process"]) else "待补"],
                    ["3", "物流商和经销商提交仓储、物流和销售记录", "后续阶段记录连续写入；批次全流程闭环形成", "仓储、物流和销售记录均成功保存并完成展示" if pick_result_line(["storage", "logistics", "sale"]) else "待补"],
                ],
            },
            {
                "kind": "trace-test-table",
                "title": "溯源码与追溯查询功能测试表",
                "section": "6.2.4 溯源码与追溯查询功能测试",
                "note": "溯源码与追溯查询测试表，围绕绑定、查询与防伪异常标记生成。",
                "rows": [
                    ["1", "生成并绑定溯源码", "批次获得有效溯源码，支持二维码展示", "溯源码生成成功；二维码可正常查看"],
                    ["2", "公开查询溯源码", "返回批次、阶段记录、质检结果和链上状态", "公开查询成功；页面可稳定展示完整溯源信息" if pick_result_line(["public query", "trace code"]) else "待补"],
                    ["3", "连续多次查询同一溯源码", "查询次数达到阈值后触发防伪异常标记", "阈值调整后立即生效；连续 3 次查询后异常标记被正确置位" if pick_result_line(["anomaly_threshold", "anti_fake_flag", "query_count"]) else "待补"],
                ],
            },
            {
                "kind": "regulator-test-table",
                "title": "监管预警与审计分析功能测试表",
                "section": "6.2.5 监管预警与审计分析功能测试",
                "note": "监管预警与审计分析测试表，围绕预警、冻结解冻和交易重试生成。",
                "rows": [
                    ["1", "查询预警列表并执行召回分析", "返回目标批次预警信息与影响范围", "预警查询成功；召回分析返回结果正常" if pick_result_line(["warning", "recall"]) else "待补"],
                    ["2", "冻结并解冻异常批次", "批次状态按监管操作变化，并同步写入链上记录", "冻结、解冻均执行成功；状态回写正常" if pick_result_line(["freeze", "unfreeze"]) else "待补"],
                    ["3", "查询交易记录并对失败交易执行人工重试", "返回交易列表；重试后生成新的成功交易记录", "交易列表查询正常；人工重试成功" if pick_result_line(["retry", "tx total", "latest_tx_id"]) else "待补"],
                ],
            },
        ]
        core_flow_rows = [
            ["TC-01", "管理员", "登录并验证权限边界", "系统已初始化", "登录管理员账号并访问工作台", "进入工作台；摘要、预警和交易接口返回正常", "通过" if pick_result_line(["admin login"]) else "待补"],
            ["TC-02", "管理员", "审核业务机构", "存在待审业务机构", "审核生产方与供应链机构", "审核通过；重复组织标识冲突被正确拦截", "通过" if pick_result_line(["duplicate", "org", "409"]) or "409" in backend_text else "待补"],
            ["TC-03", "生产方", "创建品类、产地/原料与批次", "生产方账号已审核通过", "创建主档并新建批次", "批次建档成功；生成有效溯源码；链上登记成功", "通过" if pick_result_line(["full batch lifecycle", "batch"]) else "待补"],
            ["TC-04", "生产方", "提交生产记录", "已存在有效批次", "选择批次并提交生产记录", "生产记录保存成功并进入批次主线", "通过" if pick_result_line(["full batch lifecycle", "production"]) else "待补"],
            ["TC-05", "加工厂", "提交加工记录", "已存在生产阶段记录", "录入加工记录", "加工记录保存成功；批次阶段推进", "通过" if pick_result_line(["full batch lifecycle", "process"]) else "待补"],
            ["TC-06", "质检机构", "提交质检报告", "已存在加工阶段记录", "上传质检附件并提交质检结果", "质检记录保存成功；质量状态更新", "通过" if pick_result_line(["full batch lifecycle", "inspection"]) else "待补"],
            ["TC-07", "物流商", "提交仓储与物流记录", "已完成质检", "录入仓储和物流信息", "仓储、物流记录保存成功", "通过" if pick_result_line(["full batch lifecycle", "storage", "logistics"]) else "待补"],
            ["TC-08", "经销商", "提交销售记录", "已完成物流阶段", "录入销售信息", "销售记录保存成功；全流程闭环形成", "通过" if pick_result_line(["full batch lifecycle", "sale"]) else "待补"],
            ["TC-09", "消费者", "公开查询溯源码", "已存在有效溯源码", "输入或扫码查询溯源码", "返回完整溯源信息；查询次数正常累加", "通过" if pick_result_line(["public query", "trace code"]) else "待补"],
            ["TC-10", "管理员", "预警处置与交易重试", "已存在预警批次或待重试交易", "查询预警、冻结解冻、执行人工重试", "监管动作生效；失败交易重试成功", "通过" if pick_result_line(["retry", "warning", "recall"]) else "待补"],
        ]
        nonfunctional_rows = [
            ["安全性", "未登录访问受保护接口", "返回 401", "返回 401" if pick_result_line(["unauthorized", "jwt"]) else "待补"],
            ["安全性", "业务角色访问管理员页面", "被拦截，不触发管理员工作台请求", "拦截成功" if pick_result_line(["dealer login", "dashboard request"]) else "待补"],
            ["稳定性", "重复部署、初始化与流程回归", "系统可稳定复现，使用新业务编号后可继续演示", "验证通过" if "fresh `batchCode`" in backend_text or "全新值" in (manual_test_doc[1] if manual_test_doc else "") else "待补"],
            ["可追溯性", "链上交易与链下业务状态映射", "可查询交易记录，关键批次具备链上凭证", "验证通过" if pick_result_line(["tx total", "latest_tx_id", "blockchain status"]) else "待补"],
            ["可用性", "多角色页面、公开查询页和工作台访问", "页面可正常打开并完成关键操作", "验证通过" if pick_result_line(["browser regression", "admin login", "dealer login"]) else "待补"],
        ]
    elif domain_key == "health_record":
        health_text = f"{frontend_text}\n{manual_test_doc[1] if manual_test_doc else ''}\n{all_docs_text}".lower()

        def has_health_evidence(*snippets: str) -> bool:
            return all(snippet.lower() in health_text for snippet in snippets if snippet)

        def has_health_evidence_groups(*groups: tuple[str, ...]) -> bool:
            return all(any(option.lower() in health_text for option in group if option) for group in groups)

        register_ok = has_health_evidence("02-register-page.png", "自动在浏览器端生成 rsa 密钥对")
        doctor_login_ok = has_health_evidence_groups(
            ("01-login-page.png", "登录页面截图"),
            ("03-doctor-profile.png", "医生个人资料页面截图", "医生个人信息页"),
        )
        patient_login_ok = has_health_evidence_groups(
            ("01-login-page.png", "登录页面截图"),
            ("07-patient-profile.png", "患者个人资料页面截图", "患者个人信息页"),
        )
        password_page_ok = has_health_evidence("04-change-password-page.png")
        record_create_ok = has_health_evidence_groups(
            ("06-doctor-record-create-success.png", "医生新建档案成功页面截图", "医生新建档案"),
        )
        record_confirm_ok = has_health_evidence_groups(
            ("09-patient-confirm-dialog.png", "患者确认档案弹窗截图", "患者确认档案"),
            ("后端计算档案摘要并写入区块链",),
        )
        record_list_ok = has_health_evidence_groups(
            ("10-patient-record-list.png", "患者档案列表与同步状态页面截图", "患者档案列表"),
            ("已确认",),
        )
        grant_request_ok = has_health_evidence_groups(
            ("12-doctor-authorization-list-pending.png", "医生授权记录待处理页面截图", "医生授权记录待处理"),
        )
        grant_ok = has_health_evidence_groups(
            ("15-patient-authorization-list-granted.png", "患者授权处理已授权页面截图", "患者授权处理已授权"),
            ("授权状态：`已授权`", "已授权"),
        )
        revoke_ok = has_health_evidence_groups(
            ("18-patient-authorization-list-revoked.png", "患者授权处理已撤销页面截图", "患者授权处理已撤销"),
            ("授权状态：`已撤销`", "已撤销"),
        )
        doctor_view_ok = has_health_evidence_groups(
            ("17-doctor-record-view-granted.png", "医生查看已授权档案页面截图", "医生查看已授权档案"),
        )
        denied_ok = has_health_evidence_groups(
            ("20-doctor-record-view-denied.png", "撤销后医生查看受限页面截图", "医生查看受限"),
            ("当前医生未获得查看授权",),
        )
        status_sync_ok = has_health_evidence_groups(
            ("11-doctor-record-search.png", "医生档案检索与授权状态反馈页面截图", "医生档案检索"),
            ("19-doctor-authorization-list-revoked.png", "医生授权记录已撤销页面截图", "医生授权记录已撤销"),
        )
        full_flow_ok = has_health_evidence("创建档案 -> 患者确认 -> 医生申请 -> 患者授权 -> 医生查看 -> 患者撤销 -> 医生受限")

        result_rows = [
            ["身份登录与密钥管理", "通过" if register_ok and doctor_login_ok and patient_login_ok else "待补", "注册页已记录自动生成 RSA 密钥对，医生/患者登录后分别进入对应工作台。"],
            ["档案建档与确认上链", "通过" if record_create_ok and record_confirm_ok else "待补", "样例档案已完成新建、患者确认和链同步，手动测试文档记录了关键状态变化。"],
            ["授权申请与撤销闭环", "通过" if grant_request_ok and grant_ok and revoke_ok else "待补", "样例授权已覆盖待处理、已授权、已撤销三个状态，医生端与患者端列表均有截图留痕。"],
            ["撤销后的访问控制", "通过" if doctor_view_ok and denied_ok else "待补", "授权有效时医生可本地解密查看档案；撤销后直接访问查看页返回 403。"],
        ]
        module_test_assets = [
            {
                "kind": "identity-test-table",
                "title": "用户与身份管理功能测试表",
                "section": "6.2.1 用户与身份管理功能测试",
                "note": "健康档案系统的身份相关测试，依据真实前端手动测试文档与截图生成。",
                "rows": [
                    ["1", "访问注册页并自动生成密钥对", "公钥自动回填，私钥仅在本地展示并支持下载", "已记录注册页真实截图与“自动生成 RSA 密钥对”说明" if register_ok else "待补"],
                    ["2", "医生账号登录并进入个人信息页", "成功跳转医生工作台，个人资料与公钥只读展示", "已记录登录页与医生个人信息页截图" if doctor_login_ok else "待补"],
                    ["3", "患者账号登录并进入个人信息页", "成功跳转患者工作台，个人资料与公钥只读展示", "已记录登录页与患者个人信息页截图" if patient_login_ok else "待补"],
                    ["4", "加载修改密码页面", "页面字段完整，可执行口令更新流程", "已记录修改密码页面截图" if password_page_ok else "待补"],
                ],
            },
            {
                "kind": "record-test-table",
                "title": "健康档案管理功能测试表",
                "section": "6.2.2 健康档案管理功能测试",
                "note": "健康档案建档、确认与列表回显测试，依据真实截图和手动测试文档生成。",
                "rows": [
                    ["1", "医生新建档案并提交患者侧密文", "生成待确认档案，后端仅接收密文", "样例档案已成功创建，页面记录为待确认" if record_create_ok else "待补"],
                    ["2", "患者输入私钥核验并确认上链", "前端本地解密核验后确认上链，数据库状态更新为已确认", "文档记录样例档案已完成确认并显示“已同步”" if record_confirm_ok else "待补"],
                    ["3", "患者查看全部档案列表", "列表显示已确认档案与链同步状态", "已记录患者全部档案页截图，样例档案状态为已确认" if record_list_ok else "待补"],
                ],
            },
            {
                "kind": "access-test-table",
                "title": "访问授权管理功能测试表",
                "section": "6.2.3 访问授权管理功能测试",
                "note": "授权申请、通过授权与撤销授权测试，依据真实页面状态流转与截图生成。",
                "rows": [
                    ["1", "医生对已确认档案申请授权", "生成待处理授权记录，并在医生授权列表中可见", "样例授权已生成并在医生端显示为待处理" if grant_request_ok else "待补"],
                    ["2", "患者执行重加密并通过授权", "授权状态更新为已授权，医生端出现查看入口", "文档记录样例授权已变为已授权" if grant_ok else "待补"],
                    ["3", "患者撤销已授权记录", "授权状态更新为已撤销，医生端不可继续正常查看", "文档记录样例授权已变为已撤销" if revoke_ok else "待补"],
                ],
            },
            {
                "kind": "audit-test-table",
                "title": "查询与审计追溯功能测试表",
                "section": "6.2.4 查询与审计追溯功能测试",
                "note": "查询回显、授权后查看与撤销后限制校验测试，依据真实页面截图与接口结果生成。",
                "rows": [
                    ["1", "医生检索患者档案并查看授权状态", "可检索到目标档案，确认状态、链同步与授权状态展示一致", "已记录医生档案检索截图和授权记录状态变化" if status_sync_ok else "待补"],
                    ["2", "医生在授权有效时查看档案明文", "输入医生私钥后可在浏览器本地解密查看病历内容", "已记录已授权查看截图与真实病历明文" if doctor_view_ok else "待补"],
                    ["3", "撤销授权后直接访问查看页", "接口返回权限受限结果，前端不再展示档案内容", "文档明确记录访问受限提示与“当前医生未获得查看授权”" if denied_ok else "待补"],
                ],
            },
        ]
        core_flow_rows = [
            ["TC-01", "医生/患者", "登录并进入对应工作台", "真实账号可用", "使用测试账号登录系统", "医生与患者分别进入对应工作台并完成页面初始化", "通过" if doctor_login_ok and patient_login_ok else "待补"],
            ["TC-02", "医生", "新建健康档案", "患者账号与公钥已存在", "输入患者标识、病历描述和备注后提交", "生成待确认档案，提交内容为患者侧密文", "通过" if record_create_ok else "待补"],
            ["TC-03", "患者", "核验档案并确认上链", "存在待确认档案", "输入私钥、本地解密核验后点击确认上链", "档案状态更新为已确认，链同步状态为已同步", "通过" if record_confirm_ok else "待补"],
            ["TC-04", "医生/患者", "完成授权申请与通过授权", "档案已确认", "医生申请授权，患者本地解密后重加密并通过授权", "授权状态变为已授权，医生端出现查看入口", "通过" if grant_request_ok and grant_ok else "待补"],
            ["TC-05", "医生", "在授权有效时查看明文档案", "授权处于已授权状态", "输入医生私钥进入查看页", "浏览器本地解密成功并展示病历描述与备注", "通过" if doctor_view_ok else "待补"],
            ["TC-06", "患者/医生", "撤销授权并校验访问限制", "医生已可查看档案", "患者撤销授权后医生再次访问查看页", "授权状态变为已撤销，直接访问查看页返回权限受限结果", "通过" if revoke_ok and denied_ok else "待补"],
        ]
        nonfunctional_rows = [
            ["安全性", "注册后仅保存公钥、私钥仅本地展示与下载", "私钥不上传服务器，敏感解密操作在浏览器本地完成", "手动测试文档明确记录“系统仍保持只保存公钥”" if register_ok else "待补"],
            ["安全性", "撤销授权后的访问限制", "撤销后医生无法继续获取医生侧密文或查看明文档案", "已记录访问受限结果与前端“未获取到档案内容”" if denied_ok else "待补"],
            ["一致性", "医生端与患者端状态同步", "档案确认、授权通过、授权撤销状态在双方页面保持一致", "医生检索页、医生授权页、患者授权页均已留存截图" if status_sync_ok else "待补"],
            ["可用性", "完整业务链路页面回放", "关键页面能够按流程依次打开并形成闭环留痕", "文档已提供多张真实截图覆盖完整业务闭环" if full_flow_ok else "待补"],
        ]
    else:
        result_rows = [
            ["核心业务链路", "待补", "待根据测试报告补充。"],
            ["信息发布与状态维护", "待补", "待根据测试报告补充。"],
            ["查询统计与结果反馈", "待补", "待根据测试报告补充。"],
            ["权限与界面边界", "待补", "待根据测试报告补充。"],
        ]
        generic_rows = {
            "identity": [["1", "账号注册、登录与角色鉴权", "登录成功；角色权限边界生效", "待补"]],
            "service": [["1", "提交核心业务单据并推进状态", "业务受理成功；状态按预期流转", "待补"]],
            "content": [["1", "维护主数据并发布通知/内容", "主数据保存成功；发布结果可见", "待补"]],
            "query": [["1", "按条件检索并查看统计结果", "检索成功；结果与统计信息正常展示", "待补"]],
            "security": [["1", "执行权限校验、日志审计与异常拦截", "越权访问被拦截；审计记录可追踪", "待补"]],
        }
        module_test_assets = [
            {
                "kind": spec["kind"],
                "title": f"{spec['label']}功能测试表",
                "section": spec["section"],
                "note": "待根据测试文档补充。",
                "rows": generic_rows.get(spec["key"], [["1", "待补", "待补", "待补"]]),
            }
            for spec in _generic_module_test_specs()
        ]
        core_flow_rows = [["TC-01", "待补", "待补", "待补", "待补", "待补", "待补"]]
        nonfunctional_rows = [["待补", "待补", "待补", "待补"]]

    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "server-hardware-config",
            "服务器端硬件配置表",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.1.1 服务器端"],
            evidence_level="derived",
            source_path_override=_join_source_paths(backend_report_path, manual_test_path, overall_doc_path),
            note="服务器端硬件配置表；若项目材料未提供硬件指标，则保留待补项。",
            table_headers=["硬件", "参数"],
            table_rows=server_hardware_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "server-software-config",
            "服务器端软件配置表",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.1.1 服务器端"],
            evidence_level="derived",
            source_path_override=_join_source_paths(backend_report_path, deploy_doc_path, overall_doc_path),
            note="服务器端软件配置表，由后端测试报告和部署文档综合生成。",
            table_headers=["软件", "参数"],
            table_rows=server_software_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "client-hardware-config",
            "客户端硬件配置表",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.1.2 客户端"],
            evidence_level="derived",
            source_path_override=_join_source_paths(frontend_test_path, manual_test_path, overall_doc_path),
            note="客户端硬件配置表；若项目材料未提供硬件指标，则保留待补项。",
            table_headers=["硬件", "参数"],
            table_rows=client_hardware_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "client-software-config",
            "客户端软件配置表",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.1.2 客户端"],
            evidence_level="derived",
            source_path_override=_join_source_paths(frontend_test_path, manual_test_path, overall_doc_path),
            note="客户端软件配置表，由前端测试文档和项目总体文档综合生成。",
            table_headers=["软件", "参数"],
            table_rows=client_software_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "test-environment",
            "系统测试环境",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.1 系统测试环境"],
            evidence_level="derived",
            source_path_override=_join_source_paths(backend_report_path, start_doc_path, deploy_doc_path, overall_doc_path),
            note="测试环境摘要表，由项目栈与测试证据综合生成。",
            table_headers=["环境项", "组成", "依据"],
            table_rows=env_rows,
        ),
    )
    for module_test_asset in module_test_assets:
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                module_test_asset["kind"],
                module_test_asset["title"],
                chapter_candidates=["06-系统测试.md"],
                section_candidates=[module_test_asset["section"]],
                evidence_level="derived",
                source_path_override=_join_source_paths(backend_report_path, manual_test_path, frontend_test_path),
                note=module_test_asset["note"],
                table_headers=["序号", "操作", "预期结果", "测试结果"],
                table_rows=module_test_asset["rows"],
            ),
        )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "test-case-matrix",
            "功能测试用例设计",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.2 功能测试"],
            evidence_level="derived",
            source_path_override=_join_source_paths(manual_test_path, frontend_test_path, backend_report_path),
            note="测试用例设计摘要表，优先依据手动测试文档、后端测试报告和截图取证生成。",
            table_headers=["测试模块", "代表性证据", "验证关注点", "来源"],
            table_rows=case_rows or [["待补", "待补", "根据测试文档补齐", ""]],
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "core-flow-test-table",
            "功能测试用例（核心流程汇总）",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=[
                "6.2.6 核心流程用例汇总"
                if domain_key in {"traceability", "health_record"}
                else "6.2.6 核心流程用例汇总"
            ],
            evidence_level="derived",
            source_path_override=_join_source_paths(manual_test_path, frontend_test_path, backend_report_path),
            note="核心流程用例汇总表，按完整业务主线生成。",
            table_headers=["用例编号", "角色", "测试目标", "前置条件", "测试步骤（简要）", "预期结果", "测试结果"],
            table_rows=core_flow_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "test-result-summary",
            "功能测试结果汇总",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.2 功能测试"],
            evidence_level="derived",
            source_path_override=_join_source_paths(backend_report_path, manual_test_path, frontend_test_path),
            note="测试结果汇总表，优先依据后端测试报告的已验证场景与关键结果生成。",
            table_headers=["验证维度", "结果", "说明"],
            table_rows=result_rows,
        ),
    )
    _add_asset(
        assets,
        _make_table_asset(
            project_root,
            "nonfunctional-test-table",
            "非功能测试项",
            chapter_candidates=["06-系统测试.md"],
            section_candidates=["6.3 非功能测试"],
            evidence_level="derived",
            source_path_override=_join_source_paths(backend_report_path, manual_test_path, frontend_test_path),
            note="非功能测试表，围绕安全性、稳定性、可追溯性和可用性生成。",
            table_headers=["类别", "测试项", "预期结果", "测试结果"],
            table_rows=nonfunctional_rows,
        ),
    )
    if rows:
        _add_asset(
            assets,
            _make_table_asset(
                project_root,
                "test-evidence-table",
                "测试证据清单",
                chapter_candidates=["06-系统测试.md"],
                section_candidates=["6.2 功能测试"],
                evidence_level="derived",
                note="测试文档与截图索引表，用于第 6 章。",
                table_headers=["证据符号", "路径", "说明"],
                table_rows=rows,
            ),
        )
    return assets


def _build_code_assets(
    project_root: Path,
    frontend_dir: Path | None,
    backend_dir: Path | None,
    chaincode_dir: Path | None,
) -> dict[str, list[dict[str, Any]]]:
    assets = _empty_assets()
    candidate_files: list[tuple[Path, str]] = []
    if backend_dir and (backend_dir / "internal" / "handler" / "router.go").exists():
        candidate_files.append((backend_dir / "internal" / "handler" / "router.go", "backend-router"))
    if chaincode_dir:
        smartcontract = next(iter(sorted(chaincode_dir.rglob("smartcontract.go"))), None)
        if smartcontract:
            candidate_files.append((smartcontract, "chaincode-core"))
    if frontend_dir:
        for rel in [
            frontend_dir / "src" / "pages" / "LoginPage.vue",
            frontend_dir / "src" / "pages" / "trace" / "TraceResultPage.vue",
            frontend_dir / "src" / "router" / "index.ts",
        ]:
            if rel.exists():
                candidate_files.append((rel, "frontend-page"))
    for path, kind in candidate_files:
        _add_asset(
            assets,
            _make_asset(
                project_root,
                "code_artifacts",
                kind,
                path.stem,
                path=path,
                chapter_candidates=["05-系统实现.md"],
                section_candidates=["5 系统实现"],
                evidence_level="explicit",
                note="关键代码入口，可在系统实现章节摘录 1-2 段关键代码或作为实现依据引用。",
            ),
        )
    return assets


def _build_code_assets_from_pack(
    project_root: Path,
    workspace_root: Path,
    code_pack: dict[str, Any],
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    section_assets = {
        "api_interfaces": _empty_assets(),
        "demo_test_evidence": _empty_assets(),
    }
    for entry in code_pack.get("entries", []):
        side_label = "后端" if entry.get("side") == "backend" else "前端"
        source_file = project_root / entry.get("source_path", "")
        source_path = source_file if source_file.exists() else None
        code_asset = _make_asset(
            project_root,
            "code_artifacts",
            f"{entry.get('side', 'unknown')}-snippet",
            f"{entry.get('module_label', '模块')}{side_label}代码片段：{entry.get('symbol', 'snippet')}",
            path=source_path,
            chapter_candidates=entry.get("chapter_candidates", ["05-系统实现.md"]),
            section_candidates=entry.get("section_candidates", []),
            evidence_level="explicit",
            note=entry.get("selected_reason", ""),
            module_key=entry.get("module_key", ""),
            side=entry.get("side", ""),
            language=entry.get("language", ""),
            symbol=entry.get("symbol", ""),
            line_start=int(entry.get("line_start", 0) or 0),
            line_end=int(entry.get("line_end", 0) or 0),
            snippet_path=entry.get("snippet_path", ""),
            screenshot_path=entry.get("screenshot_path", ""),
        )
        figure_asset = _make_asset(
            project_root,
            "figures",
            "code-screenshot",
            entry.get("caption", f"{entry.get('module_label', '模块')}{side_label}代码截图"),
            source_path_override=entry.get("screenshot_path", ""),
            chapter_candidates=entry.get("chapter_candidates", ["05-系统实现.md"]),
            section_candidates=entry.get("section_candidates", []),
            evidence_level="generated",
            note=f"白底黑字代码截图，来源 {entry.get('source_path', '')}:{entry.get('line_start', 0)}-{entry.get('line_end', 0)}。",
            module_key=entry.get("module_key", ""),
            side=entry.get("side", ""),
            language=entry.get("language", ""),
            symbol=entry.get("symbol", ""),
            line_start=int(entry.get("line_start", 0) or 0),
            line_end=int(entry.get("line_end", 0) or 0),
            snippet_path=entry.get("snippet_path", ""),
            screenshot_path=entry.get("screenshot_path", ""),
        )
        target_bucket = "api_interfaces" if entry.get("side") == "backend" else "demo_test_evidence"
        _add_asset(section_assets[target_bucket], code_asset)
        _add_asset(section_assets["demo_test_evidence"], figure_asset)
    return section_assets
