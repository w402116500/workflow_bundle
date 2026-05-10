from __future__ import annotations

from pathlib import Path
from typing import Any


def build_section_inputs(
    project_root: Path,
    manifest: dict[str, Any],
    source_paths: dict[str, str],
    document_paths: dict[str, list[str]],
    chain_platform: str,
    code_pack: dict[str, Any],
    *,
    abs_project_path_fn,
    load_doc_texts_fn,
    find_doc_text_fn,
    extract_frontend_pages_fn,
    extract_backend_apis_fn,
    prepend_unique_fn,
    extract_interface_doc_routes_fn,
    extract_interface_outline_fn,
    extract_sql_tables_fn,
    extract_solidity_contracts_fn,
    extract_fabric_chaincode_fn,
    extract_chaincode_doc_functions_fn,
    extract_roles_fn,
    role_patterns_fn,
    page_role_candidates_fn,
    extract_business_flows_fn,
    extract_module_outline_fn,
    extract_markdown_section_lines_fn,
    extract_deployment_fn,
    extract_demo_evidence_fn,
    chain_labels: dict[str, str],
    detect_domain_key_fn,
    normalize_role_labels_fn,
    role_alias_groups_fn,
    extract_role_outline_fn,
    clean_doc_line_fn,
    semantic_profile: dict[str, Any] | None = None,
    semantic_profile_configured: bool = False,
    builtin_domain_packs_enabled: bool = False,
    semantic_domain_fn=None,
) -> dict[str, Any]:
    project_capabilities = manifest.get("project_capabilities", {})
    blockchain_enabled = bool(project_capabilities.get("blockchain"))
    frontend_dir = abs_project_path_fn(project_root, source_paths.get("frontend"))
    backend_dir = abs_project_path_fn(project_root, source_paths.get("backend"))
    database_file = abs_project_path_fn(project_root, source_paths.get("database"))
    contracts_dir = abs_project_path_fn(project_root, source_paths.get("contracts"))
    chaincode_dir = abs_project_path_fn(project_root, source_paths.get("chaincode"))
    doc_texts = load_doc_texts_fn(project_root, document_paths)
    function_doc = find_doc_text_fn(doc_texts, "功能模块规划文档")
    backend_plan_doc = find_doc_text_fn(doc_texts, "后端功能规划文档")
    frontend_plan_doc = find_doc_text_fn(doc_texts, "前端实现规划文档")
    database_doc = find_doc_text_fn(doc_texts, "数据库设计文档")
    chaincode_doc = find_doc_text_fn(doc_texts, "链码设计文档")
    backend_api_doc = find_doc_text_fn(doc_texts, "后端接口设计文档")
    overall_doc = find_doc_text_fn(doc_texts, "总体项目文档")
    task_doc = find_doc_text_fn(doc_texts, "任务书")

    page_names, frontend_evidence = extract_frontend_pages_fn(project_root, frontend_dir)
    api_items, backend_evidence = extract_backend_apis_fn(project_root, backend_dir)
    if backend_api_doc:
        api_items = prepend_unique_fn(api_items, extract_interface_doc_routes_fn(backend_api_doc[1]), limit=20)
    api_summary = extract_interface_outline_fn(backend_api_doc[1]) if backend_api_doc else []
    tables, db_evidence = extract_sql_tables_fn(project_root, database_file)
    if blockchain_enabled:
        if chain_platform == "fisco":
            blockchain_items, blockchain_evidence = extract_solidity_contracts_fn(project_root, contracts_dir)
        else:
            blockchain_items, blockchain_evidence = extract_fabric_chaincode_fn(project_root, chaincode_dir)
        if chaincode_doc:
            blockchain_items = prepend_unique_fn(blockchain_items, extract_chaincode_doc_functions_fn(chaincode_doc[1]), limit=20)
        elif backend_plan_doc:
            blockchain_items = prepend_unique_fn(
                blockchain_items,
                extract_chaincode_doc_functions_fn(backend_plan_doc[1]),
                limit=20,
            )
    else:
        blockchain_items = []
        blockchain_evidence = []
    flows, flow_evidence = extract_business_flows_fn(doc_texts, blockchain_items, api_items, project_root)
    if function_doc:
        flows = prepend_unique_fn(
            flows,
            extract_module_outline_fn(function_doc[1])
            + extract_markdown_section_lines_fn(function_doc[1], "## 7. 模块关系与业务流程规划", limit=4),
            limit=12,
        )
    if overall_doc:
        flows = prepend_unique_fn(
            flows,
            extract_markdown_section_lines_fn(overall_doc[1], "### 3.4 业务主流程", limit=3),
            limit=12,
        )
    deployment_summary, deployment_evidence = extract_deployment_fn(
        project_root,
        source_paths,
        doc_texts,
        blockchain_enabled=blockchain_enabled,
    )
    demo_summary, demo_evidence = extract_demo_evidence_fn(project_root, doc_texts)
    if code_pack.get("entries"):
        demo_summary.append(f"已生成 {len(code_pack['entries'])} 组关键代码截图证据，可支撑系统实现章节的代码取证与截图插入。")

    objective_summary = [
        f"project title: {manifest['title']}",
        f"discipline: {manifest.get('discipline', 'unknown')}",
    ]
    if blockchain_enabled:
        objective_summary.append(f"chain platform: {chain_labels.get(chain_platform, chain_platform)}")
    if function_doc:
        objective_summary = prepend_unique_fn(
            objective_summary,
            extract_markdown_section_lines_fn(function_doc[1], "## 2. 项目建设目标", limit=5),
            limit=8,
        )
    if overall_doc:
        objective_summary = prepend_unique_fn(
            objective_summary,
            extract_markdown_section_lines_fn(overall_doc[1], "### 1.2 项目目标", limit=3),
            limit=8,
        )
    if task_doc:
        objective_summary = prepend_unique_fn(
            objective_summary,
            extract_markdown_section_lines_fn(task_doc[1], "## 一、毕业设计（论文）课题来源及预期目标", limit=3),
            limit=8,
        )
    if len(objective_summary) <= 3 and doc_texts:
        first_doc = doc_texts[0]
        first_para = next(
            (
                clean_doc_line_fn(line)
                for line in first_doc[1].splitlines()
                if clean_doc_line_fn(line) and not line.strip().startswith("#")
            ),
            "",
        )
        if first_para:
            objective_summary.append(first_para[:180])

    architecture_summary = prepend_unique_fn(
        [
            f"frontend: {source_paths.get('frontend') or 'missing'} ({manifest.get('detected_stack', {}).get('frontend_framework', 'unknown')})",
            f"backend: {source_paths.get('backend') or 'missing'} ({manifest.get('detected_stack', {}).get('backend_framework', 'unknown')})",
            f"database: {source_paths.get('database') or 'missing'} ({manifest.get('detected_stack', {}).get('database_kind', 'unknown')})",
        ],
        (
            (extract_markdown_section_lines_fn(function_doc[1], "### 3.1 技术路线规划", limit=6) if function_doc else [])
            + (extract_markdown_section_lines_fn(overall_doc[1], "### 2.1 总体架构", limit=4) if overall_doc else [])
            + (extract_markdown_section_lines_fn(backend_plan_doc[1], "## 3. 后端总体架构规划", limit=3) if backend_plan_doc else [])
            + (extract_markdown_section_lines_fn(frontend_plan_doc[1], "### 3.2 前端分层", limit=3) if frontend_plan_doc else [])
        ),
        limit=10,
    )
    if blockchain_enabled:
        architecture_summary = prepend_unique_fn(
            architecture_summary,
            [f"chain module: {(source_paths.get('contracts') or source_paths.get('chaincode') or 'missing')} ({manifest.get('detected_stack', {}).get('chain_sdk', 'unknown')})"],
            limit=10,
        )
    architecture_evidence = frontend_evidence[:3] + backend_evidence[:3] + db_evidence[:2] + blockchain_evidence[:4]
    configured_domain = semantic_domain_fn(semantic_profile) if semantic_domain_fn and semantic_profile_configured else {}
    domain_key = str(configured_domain.get("key") or "").strip()
    explicit_legacy_domain = domain_key in {"health_record", "traceability"}
    legacy_role_specs_enabled = bool(builtin_domain_packs_enabled or explicit_legacy_domain)
    role_patterns = role_patterns_fn(include_legacy=legacy_role_specs_enabled)
    role_alias_groups = role_alias_groups_fn(include_legacy=legacy_role_specs_enabled)
    page_role_candidates = page_role_candidates_fn(include_legacy=legacy_role_specs_enabled)
    roles, role_evidence = extract_roles_fn(
        doc_texts,
        page_names,
        project_root,
        role_patterns=role_patterns,
        page_role_candidates=page_role_candidates,
    )
    if not domain_key:
        domain_key = detect_domain_key_fn(
            manifest["title"],
            api_items,
            page_names,
            flows,
            blockchain_enabled=blockchain_enabled,
            allow_legacy_domain_packs=builtin_domain_packs_enabled,
        )
    normalized_roles = normalize_role_labels_fn(roles, role_evidence, domain_key, role_alias_groups=role_alias_groups)
    roles_summary = extract_role_outline_fn(function_doc[1]) if function_doc else []
    if normalized_roles:
        roles_summary = prepend_unique_fn(roles_summary, [f"角色体系：{'、'.join(normalized_roles)}"], limit=6)
    elif not roles_summary:
        roles_summary = ["角色体系待根据页面权限与业务流程补充。"]

    database_summary = list(tables or ["no database table detected"])
    if database_doc:
        database_summary = prepend_unique_fn(
            database_summary,
            extract_markdown_section_lines_fn(database_doc[1], "## 2. 设计目标", limit=4)
            + extract_markdown_section_lines_fn(database_doc[1], "### 4.1 分层说明", limit=5),
            limit=16,
        )

    if blockchain_enabled:
        blockchain_summary = list(blockchain_items or [f"no {chain_platform} chain module detected"])
        if chaincode_doc:
            blockchain_summary = prepend_unique_fn(
                blockchain_summary,
                extract_markdown_section_lines_fn(chaincode_doc[1], "## 2. 链码设计目标", limit=5)
                + extract_markdown_section_lines_fn(chaincode_doc[1], "### 4.1 关键状态定义", limit=4),
                limit=14,
            )
        elif backend_plan_doc:
            blockchain_summary = prepend_unique_fn(
                blockchain_summary,
                extract_markdown_section_lines_fn(backend_plan_doc[1], "### 4.3 链上存证与链码调用模块", limit=5),
                limit=14,
            )
    else:
        blockchain_summary = []

    return {
        "frontend_dir": frontend_dir,
        "backend_dir": backend_dir,
        "database_file": database_file,
        "contracts_dir": contracts_dir,
        "chaincode_dir": chaincode_dir,
        "doc_texts": doc_texts,
        "blockchain_enabled": blockchain_enabled,
        "builtin_domain_packs_enabled": bool(builtin_domain_packs_enabled),
        "function_doc": function_doc,
        "backend_plan_doc": backend_plan_doc,
        "frontend_plan_doc": frontend_plan_doc,
        "database_doc": database_doc,
        "chaincode_doc": chaincode_doc,
        "backend_api_doc": backend_api_doc,
        "overall_doc": overall_doc,
        "task_doc": task_doc,
        "page_names": page_names,
        "frontend_evidence": frontend_evidence,
        "api_items": api_items,
        "backend_evidence": backend_evidence,
        "api_summary": api_summary,
        "tables": tables,
        "db_evidence": db_evidence,
        "blockchain_items": blockchain_items,
        "blockchain_evidence": blockchain_evidence,
        "roles": roles,
        "role_evidence": role_evidence,
        "flows": flows,
        "flow_evidence": flow_evidence,
        "deployment_summary": deployment_summary,
        "deployment_evidence": deployment_evidence,
        "demo_summary": demo_summary,
        "demo_evidence": demo_evidence,
        "objective_summary": objective_summary,
        "architecture_summary": architecture_summary,
        "architecture_evidence": architecture_evidence,
        "domain_key": domain_key,
        "normalized_roles": normalized_roles,
        "roles_summary": roles_summary,
        "database_summary": database_summary,
        "blockchain_summary": blockchain_summary,
    }
