from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.extraction.specs import (
    NON_TEST_ARTIFACT_DOC_KEYWORDS,
    STRONG_TEST_DOC_CONTENT_MARKERS,
    WEAK_TEST_DOC_CONTENT_MARKERS,
)
from core.shared.project_common import ASSET_BUCKET_ORDER, make_relative, read_text_safe


def abs_project_path(project_root: Path, raw_path: str | None) -> Path | None:
    if not raw_path:
        return None
    path = Path(raw_path)
    return path if path.is_absolute() else (project_root / path).resolve()


def slug(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower() or "asset"


def add_evidence(
    items: list[dict[str, Any]],
    claim: str,
    path: Path,
    project_root: Path,
    symbol: str,
    evidence_type: str = "explicit",
) -> None:
    items.append(
        {
            "claim": claim,
            "path": make_relative(path, project_root),
            "symbol": symbol,
            "evidence_type": evidence_type,
        }
    )


def empty_assets() -> dict[str, list[dict[str, Any]]]:
    return {bucket: [] for bucket in ASSET_BUCKET_ORDER}


def prepend_unique(existing: list[str], prioritized: list[str], limit: int | None = None) -> list[str]:
    merged: list[str] = []
    for item in prioritized + existing:
        clean = re.sub(r"\s+", " ", str(item).strip())
        if clean and clean not in merged:
            merged.append(clean)
        if limit is not None and len(merged) >= limit:
            break
    return merged if limit is None else merged[:limit]


def doc_priority(path: Path, priority_rules: list[str]) -> tuple[int, str]:
    name = path.name
    for index, keyword in enumerate(priority_rules):
        if keyword in name:
            return index, name
    return len(priority_rules), name


def find_doc_text(doc_texts: list[tuple[Path, str]], *keywords: str) -> tuple[Path, str] | None:
    lowered_keywords = [keyword.lower() for keyword in keywords]
    for path, text in doc_texts:
        name = path.name.lower()
        if any(keyword in name for keyword in lowered_keywords):
            return path, text
    return None


def optional_test_doc_priority(path: Path, text: str) -> int | None:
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


def join_source_paths(*values: str) -> str:
    merged: list[str] = []
    for value in values:
        clean = re.sub(r"\s+", " ", str(value or "").strip())
        if clean and clean not in merged:
            merged.append(clean)
    return " | ".join(merged)


def discover_supporting_docs(project_root: Path, known_paths: set[Path], supporting_doc_keywords: list[str]) -> list[Path]:
    discovered: list[Path] = []
    for path in sorted(project_root.glob("*.md")):
        if path.resolve() in known_paths:
            continue
        lowered = path.name.lower()
        if any(keyword in lowered for keyword in supporting_doc_keywords):
            discovered.append(path.resolve())
    for rel in ["backend/TEST_REPORT.md", "backend/README.md", "frontend/README.md"]:
        path = (project_root / rel).resolve()
        if path.exists() and path.is_file() and path not in known_paths:
            discovered.append(path)
    return discovered


def clean_doc_line(line: str) -> str:
    line = re.sub(r"<br\s*/?>", " ", line, flags=re.IGNORECASE)
    line = re.sub(r"\s+", " ", line.strip())
    line = re.sub(r"^[\-\*\u2022]+\s*", "", line)
    line = re.sub(r"^\d+(?:\.\d+)*[\.、]?\s*", "", line)
    return line.strip(" ：:-")


def clean_heading_label(label: str) -> str:
    label = re.sub(r"\s*`[^`]*`", "", label)
    label = re.sub(r"\s+", " ", label.strip())
    label = label.strip(" ：:-、，,;；")
    return label


def extract_heading_labels(text: str, min_level: int = 3, max_level: int = 4) -> list[str]:
    labels: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        match = re.match(r"^(#{%d,%d})\s+(?:\d+(?:\.\d+)*\s+)?(.+)$" % (min_level, max_level), stripped)
        if not match:
            continue
        label = clean_heading_label(match.group(2))
        if label and label not in labels:
            labels.append(label)
    return labels


def extract_markdown_section_lines(text: str, heading: str, limit: int = 6) -> list[str]:
    lines = text.splitlines()
    start: int | None = None
    heading_level = 0
    for index, raw in enumerate(lines):
        stripped = raw.strip()
        if stripped == heading:
            start = index + 1
            heading_level = len(stripped) - len(stripped.lstrip("#"))
            break
    if start is None:
        return []

    collected: list[str] = []
    in_code_block = False
    for raw in lines[start:]:
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if stripped.startswith("#"):
            current_level = len(stripped) - len(stripped.lstrip("#"))
            if current_level <= heading_level:
                break
            continue
        clean = clean_doc_line(stripped)
        if not clean or len(clean) < 6 or len(clean) > 140:
            continue
        if clean not in collected:
            collected.append(clean)
        if len(collected) >= limit:
            break
    return collected


def extract_markdown_numbered_items(text: str, heading: str, limit: int = 6) -> list[str]:
    lines = text.splitlines()
    start: int | None = None
    heading_level = 0
    for index, raw in enumerate(lines):
        stripped = raw.strip()
        if stripped == heading:
            start = index + 1
            heading_level = len(stripped) - len(stripped.lstrip("#"))
            break
    if start is None:
        return []

    collected: list[str] = []
    in_code_block = False
    for raw in lines[start:]:
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if stripped.startswith("#"):
            current_level = len(stripped) - len(stripped.lstrip("#"))
            if current_level <= heading_level:
                break
            continue
        match = re.match(r"^(?:\d+\.)\s+(.+)$", stripped)
        if not match:
            continue
        clean = clean_doc_line(match.group(1))
        if not clean or len(clean) < 2 or len(clean) > 140:
            continue
        if clean not in collected:
            collected.append(clean)
        if len(collected) >= limit:
            break
    return collected


def extract_markdown_table_rows(text: str, expected_headers: list[str]) -> list[dict[str, str]]:
    lines = text.splitlines()
    normalized_headers = [header.strip() for header in expected_headers]
    for index, raw in enumerate(lines):
        stripped = raw.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells != normalized_headers:
            continue
        if index + 1 >= len(lines):
            return []
        separator = lines[index + 1].strip()
        if not separator.startswith("|"):
            return []
        rows: list[dict[str, str]] = []
        for row_raw in lines[index + 2:]:
            row = row_raw.strip()
            if not row.startswith("|"):
                break
            values = [cell.strip() for cell in row.strip("|").split("|")]
            if len(values) != len(normalized_headers):
                continue
            rows.append({header: value for header, value in zip(normalized_headers, values)})
        return rows
    return []


def extract_module_outline(function_doc_text: str) -> list[str]:
    modules: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for raw in function_doc_text.splitlines():
        stripped = raw.strip()
        module_match = re.match(r"###\s+5\.\d+\s+(.+)", stripped)
        if module_match:
            current = {"label": module_match.group(1).strip(), "subfunctions": []}
            modules.append(current)
            continue
        subfunction_match = re.match(r"####\s+5\.\d+\.\d+\s+(.+)", stripped)
        if subfunction_match and current is not None:
            current["subfunctions"].append(subfunction_match.group(1).strip())

    outline: list[str] = []
    for module in modules:
        subfunctions = module.get("subfunctions", [])
        if subfunctions:
            outline.append(f"{module['label']}：{'；'.join(subfunctions[:5])}")
        else:
            outline.append(module["label"])
    return outline


def extract_role_outline(function_doc_text: str) -> list[str]:
    roles: list[str] = []
    for raw in function_doc_text.splitlines():
        stripped = raw.strip()
        match = re.match(r"###\s+4\.\d+\s+(.+)", stripped)
        if match:
            label = match.group(1).strip()
            if label not in roles:
                roles.append(label)
    if not roles:
        return []
    return [f"角色体系：{'、'.join(roles)}"]


def extract_group_outline(
    text: str,
    parent_pattern: str,
    child_pattern: str,
    limit: int = 8,
) -> list[str]:
    groups: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for raw in text.splitlines():
        stripped = raw.strip()
        parent_match = re.match(parent_pattern, stripped)
        if parent_match:
            current = {"label": clean_heading_label(parent_match.group(1)), "children": []}
            groups.append(current)
            continue
        child_match = re.match(child_pattern, stripped)
        if child_match and current is not None:
            label = clean_heading_label(child_match.group(1)) if child_match.lastindex else ""
            if label and label not in current["children"]:
                current["children"].append(label)

    outline: list[str] = []
    for group in groups:
        label = group.get("label", "")
        if not label:
            continue
        children = [item for item in group.get("children", []) if item][:4]
        if children:
            outline.append(f"{label}：{'、'.join(children)}")
        else:
            outline.append(label)
        if len(outline) >= limit:
            break
    return outline


def extract_interface_doc_routes(text: str) -> list[str]:
    routes: list[str] = []
    for method, route in re.findall(r"(GET|POST|PUT|DELETE|PATCH)\s+(/api/[A-Za-z0-9_:/{}-]+)", text, flags=re.IGNORECASE):
        label = f"{method.upper()} {route}"
        if label not in routes:
            routes.append(label)
    return routes


def extract_chaincode_doc_functions(text: str) -> list[str]:
    functions: list[str] = []
    for name in re.findall(r"`([A-Z][A-Za-z0-9_]+)`", text):
        if re.match(r"^(Create|Submit|Bind|Query|Freeze|Unfreeze|Init|Update|Set|Get)", name) and name not in functions:
            functions.append(name)
    return functions


def extract_interface_outline(interface_doc_text: str) -> list[str]:
    return extract_group_outline(
        interface_doc_text,
        r"###\s+4\.\d+\s+(.+)",
        r"####\s+4\.\d+(?:\.\d+)+\s+(.+)",
        limit=10,
    )


def normalize_api_label(label: str) -> str:
    clean = re.sub(r"`", "", str(label or "").strip())
    if not clean:
        return ""
    parts = re.split(r"\s+", clean, maxsplit=1)
    method = parts[0].upper()
    route = parts[1].strip() if len(parts) > 1 else ""
    route = re.sub(r":([A-Za-z0-9_]+)", r"{\1}", route)
    route = re.sub(r"\s+", "", route)
    return f"{method} {route}".strip()


def split_api_label(label: str) -> tuple[str, str]:
    normalized = normalize_api_label(label)
    if not normalized:
        return "", ""
    parts = normalized.split(" ", 1)
    return parts[0], parts[1] if len(parts) > 1 else ""


def join_summary_sentence(prefix: str, items: list[str], limit: int = 5) -> str:
    cleaned: list[str] = []
    for item in items:
        value = re.sub(r"\s+", " ", str(item or "").strip())
        value = value.strip("。；;：:-")
        if value and value not in cleaned:
            cleaned.append(value)
        if len(cleaned) >= limit:
            break
    if not cleaned:
        return ""
    return f"{prefix}：{'、'.join(cleaned)}。"


def contains_any_token(items: list[str], keywords: list[str]) -> bool:
    lowered = " ".join(str(item or "").lower() for item in items)
    return any(keyword.lower() in lowered for keyword in keywords)


def summarize_backend_regression(
    verified_items: list[str],
    result_items: list[str],
) -> list[str]:
    summary: list[str] = []
    coverage: list[str] = []
    result_points: list[str] = []
    combined_items = verified_items + result_items

    if contains_any_token(combined_items, ["admin login", "failed login", "unauthorized", "jwt", "/api/auth/me"]):
        coverage.append("登录鉴权")
    if contains_any_token(combined_items, ["organization registration", "pending review", "approval", "duplicate", "org"]):
        coverage.append("机构审核")
    if contains_any_token(combined_items, ["role switching", "chain identity", "dictionary", "system parameter"]):
        coverage.append("角色切换与链上身份绑定")
    if contains_any_token(combined_items, ["full batch lifecycle", "batch", "production", "process", "inspection", "storage", "logistics", "sale"]):
        coverage.append("批次建档与阶段流转")
    if contains_any_token(combined_items, ["trace-code", "public query", "anti-fake", "trace code", "reissue", "csv export"]):
        coverage.append("溯源码管理与公开查询")
    if contains_any_token(combined_items, ["warning", "recall", "retry", "blockchain status", "tx-records", "dashboard summary", "login log", "exception log"]):
        coverage.append("监管预警、交易重试与运行审计")
    coverage_sentence = join_summary_sentence("接口回归验证覆盖", coverage, limit=6)
    if coverage_sentence:
        summary.append(coverage_sentence)

    if contains_any_token(result_items, ["anomaly_threshold", "anti_fake_flag", "query_count"]):
        result_points.append("查询阈值调整后可即时生效，连续查询可触发防伪异常标记")
    if contains_any_token(result_items, ["recall analysis", "warning record", "freeze operation"]):
        result_points.append("召回分析结果与人工冻结处置保持一致")
    if contains_any_token(result_items, ["retry", "latest_tx_id"]):
        result_points.append("失败交易重试后可生成新的成功交易记录")
    if contains_any_token(result_items, ["dashboard", "returned `200`", "returned 200", "login log total", "exception log total"]):
        result_points.append("工作台统计、日志与监管接口返回结果正常")
    result_sentence = join_summary_sentence("关键回归结果表明", result_points, limit=4)
    if result_sentence:
        summary.append(result_sentence)
    return summary


def extract_interface_doc_route_entries(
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
                    route_labels.append(normalize_api_label(method_label))
            else:
                for method_label in re.findall(r"`((?:GET|POST|PUT|DELETE|PATCH)\s+/api/[A-Za-z0-9_:/{}-]+)`", stripped, flags=re.IGNORECASE):
                    route_labels.append(normalize_api_label(method_label))
        seen: set[str] = set()
        for route_label in route_labels:
            if not route_label or route_label in seen:
                continue
            seen.add(route_label)
            method, route = split_api_label(route_label)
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


def extract_database_doc_table_entries(
    project_root: Path,
    doc_path: Path,
    text: str,
) -> dict[str, dict[str, str]]:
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
            entries[current_table]["purpose"] = clean_doc_line(stripped.split("：", 1)[1])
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


def extract_chaincode_doc_function_entries(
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
            entries[current_name]["purpose"] = clean_doc_line(stripped.split("：", 1)[1])
    return entries
