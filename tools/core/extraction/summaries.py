from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.extraction.discovery import (
    abs_project_path,
    contains_any_token,
    extract_group_outline,
    extract_markdown_numbered_items,
    extract_markdown_section_lines,
    find_doc_text,
    join_summary_sentence,
    make_relative,
    optional_test_doc_priority,
    prepend_unique,
    summarize_backend_regression,
)


def extract_roles(
    doc_texts: list[tuple[Path, str]],
    page_names: list[str],
    project_root: Path,
    *,
    role_patterns: list[str],
    add_evidence,
) -> tuple[list[str], list[dict[str, Any]]]:
    roles: list[str] = []
    evidence: list[dict[str, Any]] = []
    for path, text in doc_texts:
        lower = text.lower()
        for pattern in role_patterns:
            if pattern.lower() in lower and pattern not in roles:
                roles.append(pattern)
                add_evidence(evidence, f"role keyword detected: {pattern}", path, project_root, pattern)
    page_role_candidates = [
        "admin",
        "doctor",
        "patient",
        "producer",
        "processor",
        "inspector",
        "logistics",
        "dealer",
        "consumer",
        "operator",
        "reviewer",
        "auditor",
        "operations",
        "support",
        "citizen",
        "applicant",
    ]
    for page_name in page_names:
        lower = page_name.lower()
        for candidate in page_role_candidates:
            if candidate in lower and candidate not in roles:
                roles.append(candidate)
    return roles, evidence


def normalize_role_token(value: str) -> str:
    return re.sub(r"\s+", "", str(value or "").strip()).lower()


def generic_role_row(role: str) -> list[str]:
    if role in {"管理员", "监管方"}:
        return [role, "负责平台配置、角色审核、运行监管或审计支撑。", "拥有管理与审计权限，但不直接替代业务角色处理核心业务数据。"]
    if role in {"用户", "患者", "消费者"}:
        return [role, "发起基础业务操作并查看与本人相关的处理结果。", "仅能访问与本人身份或授权关系直接相关的数据与功能入口。"]
    if role in {"医生", "生产方", "加工厂", "质检机构", "物流商", "经销商", "医院"}:
        return [role, "负责所属业务环节的数据录入、状态维护与结果反馈。", "仅能维护本角色负责环节的数据，不可越权修改其他主体的核心记录。"]
    return [role, "参与系统业务流程中的录入、审核或查询等操作。", "只能访问角色授权范围内的功能模块与业务对象。"]


def normalize_role_labels(
    roles: list[str],
    role_evidence: list[dict[str, Any]],
    domain_key: str,
    *,
    role_alias_groups: list[tuple[str, list[str]]],
    role_domain_orders: dict[str, list[str]],
) -> list[str]:
    tokens: list[str] = []
    for role in roles:
        if role:
            tokens.append(str(role))
    for item in role_evidence:
        symbol = str(item.get("symbol") or "").strip()
        if symbol:
            tokens.append(symbol)

    cleaned_tokens = [normalize_role_token(token) for token in tokens if normalize_role_token(token)]
    detected_labels: list[str] = []
    matched_tokens: set[str] = set()
    for label, aliases in role_alias_groups:
        if any(normalize_role_token(alias) in cleaned_tokens for alias in aliases):
            detected_labels.append(label)
            matched_tokens.update(normalize_role_token(alias) for alias in aliases)

    if domain_key == "health_record":
        health_roles = [label for label in role_domain_orders["health_record"] if label in detected_labels]
        if health_roles:
            return health_roles

    ordered: list[str] = []
    preferred_order = role_domain_orders.get(domain_key, [])
    for label in preferred_order:
        if label in detected_labels and label not in ordered:
            ordered.append(label)
    for label, _ in role_alias_groups:
        if label in detected_labels and label not in ordered:
            ordered.append(label)

    extras: list[str] = []
    for raw in tokens:
        clean = str(raw or "").strip()
        normalized = normalize_role_token(clean)
        if not clean or normalized in matched_tokens:
            continue
        clean = re.sub(r"[_-]+", " ", clean)
        if clean and clean not in ordered and clean not in extras:
            extras.append(clean)
    return (ordered + extras)[:12]


def role_matrix_rows(domain_key: str, roles: list[str], *, role_domain_orders: dict[str, list[str]]) -> list[list[str]]:
    if domain_key == "health_record":
        row_map = {
            "患者": ["患者", "核验本人健康档案、确认上链并处理医生访问授权。", "仅可查看本人档案，并决定授权通过、维持或撤销。"],
            "医生": ["医生", "创建健康档案、发起访问申请，并在获权后查看诊疗信息。", "仅能维护本人录入档案，查看明文必须经过患者授权。"],
            "管理员": ["管理员", "负责账户审核、平台配置、运行维护和审计支撑。", "不直接参与患者诊疗内容编辑，只承担平台级治理职责。"],
        }
        ordered_roles = [role for role in role_domain_orders["health_record"] if role in roles]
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
        ordered_roles = [role for role in role_domain_orders["traceability"] if role in roles]
    else:
        row_map = {}
        ordered_roles = list(roles)

    rows: list[list[str]] = []
    for role in ordered_roles:
        rows.append(list(row_map.get(role, generic_role_row(role))))
    for role in roles:
        if role not in ordered_roles:
            rows.append(generic_role_row(role))
    return rows[:12]


def extract_business_flows(
    doc_texts: list[tuple[Path, str]],
    blockchain_items: list[str],
    api_items: list[str],
    project_root: Path,
    *,
    add_evidence,
) -> tuple[list[str], list[dict[str, Any]]]:
    flows: list[str] = []
    evidence: list[dict[str, Any]] = []
    flow_keywords = [
        "流程",
        "flow",
        "upload",
        "confirm",
        "query",
        "grant",
        "revoke",
        "create",
        "transfer",
        "录入",
        "上链",
        "追溯",
        "质检",
        "物流",
        "销售",
        "批次",
    ]
    for path, text in doc_texts:
        for line in text.splitlines():
            for segment in re.split(r"<br\s*/?>|[；;。]", line):
                clean = re.sub(r"\s+", " ", segment.strip().lstrip("#").strip())
                if not clean:
                    continue
                if len(clean) < 6 or len(clean) > 80:
                    continue
                if any(keyword in clean.lower() for keyword in flow_keywords) and clean not in flows:
                    flows.append(clean)
                    add_evidence(evidence, f"business flow hint detected: {clean}", path, project_root, clean[:60])
    for label in blockchain_items[:5] + api_items[:5]:
        if label not in flows:
            flows.append(label)
    return flows[:12], evidence


def extract_deployment(
    project_root: Path,
    source_paths: dict[str, str],
    doc_texts: list[tuple[Path, str]],
    *,
    add_evidence,
    find_doc_text_fn=find_doc_text,
    blockchain_enabled: bool = False,
) -> tuple[list[str], list[dict[str, Any]]]:
    summary: list[str] = []
    evidence: list[dict[str, Any]] = []
    overall_doc = find_doc_text_fn(doc_texts, "总体项目文档")
    manual_test_doc = find_doc_text_fn(doc_texts, "全流程手动测试文档")
    frontend_test_doc = find_doc_text_fn(doc_texts, "前端全流程手动测试文档")
    backend_report_doc = find_doc_text_fn(doc_texts, "TEST_REPORT", "test_report")

    if overall_doc:
        summary.append("系统测试采用前端页面、后端服务、数据库与必要的支撑服务组成的本地原型环境。")
        runtime_lines = extract_markdown_section_lines(overall_doc[1], "### 2.4 运行环境与端口", limit=7)
        backend_port = ""
        frontend_port = ""
        channel_name = ""
        chaincode_name = ""
        for line in runtime_lines:
            if "后端端口" in line:
                backend_port = line.split("：", 1)[-1].strip("` ")
            elif "前端端口" in line:
                frontend_port = line.split("：", 1)[-1].strip("` ")
            elif "Fabric 通道" in line:
                channel_name = line.split("：", 1)[-1].strip("` ")
            elif "链码名称" in line:
                chaincode_name = line.split("：", 1)[-1].strip("` ")
        if frontend_port or backend_port:
            summary.append(f"前端默认端口为 {frontend_port or '-'}，后端默认端口为 {backend_port or '-'}。")
        if blockchain_enabled and (channel_name or chaincode_name):
            summary.append(f"链上测试环境使用通道 {channel_name or '-'} 与链码 {chaincode_name or '-'}。")
        add_evidence(evidence, "runtime summary extracted from overall document", overall_doc[0], project_root, overall_doc[0].stem)

    if manual_test_doc or frontend_test_doc:
        if blockchain_enabled:
            summary.append("测试前需完成基础数据初始化、前后端服务启动以及合约或链码部署。")
        else:
            summary.append("测试前需完成基础数据初始化以及前后端服务启动。")
        if manual_test_doc:
            add_evidence(evidence, "manual full-flow preconditions captured", manual_test_doc[0], project_root, manual_test_doc[0].stem)
        if frontend_test_doc:
            add_evidence(evidence, "frontend manual test startup captured", frontend_test_doc[0], project_root, frontend_test_doc[0].stem)

    if backend_report_doc:
        env_lines = extract_markdown_section_lines(backend_report_doc[1], "## Environment", limit=5)
        backend_stack = ""
        for line in env_lines:
            clean = re.sub(r"`", "", line)
            lowered = clean.lower()
            if lowered.startswith("1. backend:") or lowered.startswith("backend:"):
                backend_stack = clean.split(":", 1)[-1].strip()
                break
        if backend_stack:
            backend_stack = backend_stack.replace(" + ", "、")
            summary.append(f"后端联调服务采用 {backend_stack} 组合。")
        add_evidence(evidence, "backend test environment captured", backend_report_doc[0], project_root, backend_report_doc[0].stem)

    for key in ["ops_docs", "overview_docs"]:
        path = abs_project_path(project_root, source_paths.get(key))
        if path and path.exists():
            add_evidence(evidence, f"deployment entry detected: {path.name}", path, project_root, path.name)
    if not summary:
        for path, text in doc_texts:
            if any(keyword in text.lower() for keyword in ["部署", "运行", "start", "docker", "network.sh", "port", "启动"]):
                summary.append("系统部署环境已覆盖前端、后端、数据库与必要支撑服务的联合运行条件。")
                add_evidence(evidence, "deployment detail found in document", path, project_root, path.stem)
                break
    return prepend_unique(summary, [], limit=8), evidence


def extract_demo_evidence(
    project_root: Path,
    doc_texts: list[tuple[Path, str]],
    *,
    image_extensions: set[str],
    priority_doc_filename_rules: list[str],
    add_evidence,
    find_doc_text_fn=find_doc_text,
) -> tuple[list[str], list[dict[str, Any]]]:
    summary: list[str] = []
    evidence: list[dict[str, Any]] = []
    overall_doc = find_doc_text_fn(doc_texts, "总体项目文档")
    backend_report_doc = find_doc_text_fn(doc_texts, "TEST_REPORT", "test_report")
    frontend_manual_doc = find_doc_text_fn(doc_texts, "前端全流程手动测试文档")
    full_manual_doc = find_doc_text_fn(doc_texts, "全流程手动测试文档")

    if overall_doc:
        flow_items = extract_markdown_numbered_items(overall_doc[1], "### 10.2 主链路测试项", limit=6)
        abnormal_items = extract_markdown_numbered_items(overall_doc[1], "### 10.3 异常与权限验证项", limit=5)
        observation_items = extract_markdown_numbered_items(overall_doc[1], "### 10.4 可作为论文实验依据的观察点", limit=5)
        for sentence in [
            join_summary_sentence("主链路测试覆盖", flow_items, limit=6),
            join_summary_sentence("异常与权限验证覆盖", abnormal_items, limit=5),
            join_summary_sentence("实验观察重点包括", observation_items, limit=5),
        ]:
            if sentence:
                summary.append(sentence)
        add_evidence(evidence, "test and validation summary extracted", overall_doc[0], project_root, overall_doc[0].stem)

    if backend_report_doc:
        verified_items = extract_markdown_section_lines(backend_report_doc[1], "## Verified Scenarios", limit=12)
        result_items = extract_markdown_section_lines(backend_report_doc[1], "## Key Results", limit=10)
        for sentence in summarize_backend_regression(verified_items, result_items):
            if sentence:
                summary.append(sentence)
        add_evidence(evidence, "backend regression report detected", backend_report_doc[0], project_root, backend_report_doc[0].stem)

    if frontend_manual_doc:
        frontend_flow_items = extract_group_outline(
            frontend_manual_doc[1],
            r"###\s+3\.\d+\s+(.+)",
            r"^$^",
            limit=5,
        )
        role_check_items = extract_group_outline(
            frontend_manual_doc[1],
            r"###\s+4\.\d+\s+(.+)",
            r"^$^",
            limit=4,
        )
        for sentence in [
            join_summary_sentence("前端主链路验证覆盖", frontend_flow_items, limit=5),
            join_summary_sentence("页面与角色验证覆盖", role_check_items, limit=4),
        ]:
            if sentence:
                summary.append(sentence)
        add_evidence(evidence, "frontend manual testing flow detected", frontend_manual_doc[0], project_root, frontend_manual_doc[0].stem)

    if full_manual_doc:
        full_flow_items = extract_group_outline(
            full_manual_doc[1],
            r"##\s+5\.\d+\s+(.+)",
            r"^$^",
            limit=6,
        )
        if full_flow_items:
            summary.append(join_summary_sentence("手动联调覆盖", full_flow_items, limit=6))
        add_evidence(evidence, "full manual testing flow detected", full_manual_doc[0], project_root, full_manual_doc[0].stem)

    ranked_docs: list[tuple[int, Path, str]] = []
    for path, text in doc_texts:
        priority = optional_test_doc_priority(path, text)
        if priority is None:
            continue
        ranked_docs.append((priority, path, text))
    seen_doc_paths: set[str] = {
        make_relative(doc[0], project_root)
        for doc in [overall_doc, backend_report_doc, frontend_manual_doc, full_manual_doc]
        if doc
    }
    for _, path, _ in sorted(ranked_docs, key=lambda item: (item[0], doc_priority(item[1], priority_doc_filename_rules))):
        rel = make_relative(path, project_root)
        if rel in seen_doc_paths:
            continue
        seen_doc_paths.add(rel)
        add_evidence(evidence, "test/demo document detected", path, project_root, path.stem)
    for img_root in [project_root / "images", project_root / "docs" / "images", project_root / ".runtime" / "test-artifacts"]:
        if img_root.exists():
            images = [path for path in img_root.rglob("*") if path.suffix.lower() in image_extensions]
            if images:
                summary.append(f"测试相关截图与图像证据共计 {len(images)} 项，可用于测试与实现章节取证。")
    return prepend_unique(summary, [], limit=10), evidence
