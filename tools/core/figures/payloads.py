from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any


def _slug(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "_", text).strip("_").lower() or "node"


def _shorten_label(text: str) -> str:
    label = re.sub(r"^第?\d+(\.\d+)*\s*", "", text).strip()
    label = re.sub(r"模块实现$", "", label).strip()
    label = re.sub(r"实现$", "", label).strip()
    return label


def _root_system_label(project_title: str) -> str:
    label = re.sub(r"(的)?设计与实现$", "", project_title).strip()
    return label or "系统功能结构"


def _use_case_system_name(system_name: str) -> str:
    match = re.match(r"^基于.+?的(.+系统)$", system_name)
    if match:
        return match.group(1).strip()
    return system_name


def _use_case_node(node_id: str, label: str) -> dict[str, str]:
    return {"id": node_id, "label": label}


def _use_case_cluster(actor: str, *nodes: tuple[str, str]) -> dict[str, Any]:
    return {
        "actor": actor,
        "use_cases": [_use_case_node(node_id, label) for node_id, label in nodes],
    }


def _traceability_use_case_payload(system_name: str) -> dict[str, Any]:
    return {
        "chart_title": "系统用例图",
        "system_name": _use_case_system_name(system_name),
        "left_clusters": [
            _use_case_cluster(
                "生产方",
                ("producer_login", "注册登录"),
                ("origin_manage", "产地/原料管理"),
                ("batch_create", "批次建档"),
                ("production_record", "生产记录提交"),
                ("trace_bind", "溯源码绑定"),
            ),
            _use_case_cluster(
                "加工厂",
                ("processor_login", "注册登录"),
                ("batch_receive", "批次接收"),
                ("process_record", "加工记录提交"),
            ),
            _use_case_cluster(
                "质检机构",
                ("inspector_login", "注册登录"),
                ("inspection_submit", "质检报告提交"),
                ("warning_report", "异常上报"),
            ),
            _use_case_cluster(
                "物流商",
                ("logistics_login", "注册登录"),
                ("storage_submit", "仓储物流提交"),
            ),
        ],
        "right_clusters": [
            _use_case_cluster(
                "经销商",
                ("dealer_login", "注册登录"),
                ("sale_submit", "销售记录提交"),
            ),
            _use_case_cluster(
                "消费者",
                ("public_trace_query", "公开追溯查询"),
            ),
            _use_case_cluster(
                "管理员",
                ("org_audit", "机构审核"),
                ("user_manage", "用户管理"),
                ("full_supervision", "全流程监管"),
                ("warning_handle", "预警处置"),
            ),
            _use_case_cluster(
                "监管方",
                ("supervision_query", "监管查询"),
                ("abnormal_review", "异常复核"),
            ),
        ],
        "floating_use_cases": [
            {"id": "identity_bind", "label": "链上身份绑定", "anchor": "org_audit", "placement": "left", "distance": 420, "dy": 0},
            {"id": "trace_result", "label": "结果展示/真伪校验", "anchor": "public_trace_query", "placement": "left", "distance": 420, "dy": 0},
            {"id": "freeze_dispose", "label": "冻结/解冻处置", "anchor": "warning_handle", "placement": "left", "distance": 420, "dy": 0},
        ],
        "relations": [
            {"type": "include", "from": "org_audit", "to": "identity_bind"},
            {"type": "include", "from": "public_trace_query", "to": "trace_result"},
            {"type": "extend", "from": "freeze_dispose", "to": "warning_handle"},
        ],
    }


def _health_record_use_case_payload(system_name: str) -> dict[str, Any]:
    return {
        "chart_title": "系统用例图",
        "system_name": _use_case_system_name(system_name),
        "left_clusters": [
            _use_case_cluster(
                "患者",
                ("patient_login", "注册登录"),
                ("patient_profile", "修改个人信息"),
                ("patient_view_record", "查看档案"),
                ("auth_manage", "授权管理"),
                ("patient_notice", "查看消息/公告"),
                ("patient_feedback", "提交问题反馈"),
            ),
            _use_case_cluster(
                "医生",
                ("doctor_login", "注册登录"),
                ("qualification_upload", "资质上传"),
                ("patient_query", "查询患者"),
                ("diagnosis_upload", "上传诊断记录"),
                ("doctor_notice", "查看消息/公告"),
                ("doctor_feedback", "提交问题反馈"),
            ),
        ],
        "right_clusters": [
            _use_case_cluster(
                "管理员",
                ("user_manage", "用户管理"),
                ("doctor_review", "医生审核"),
                ("publish_notice", "发布公告"),
                ("audit_log", "查看审计日志"),
                ("feedback_handle", "反馈处理"),
            ),
        ],
        "floating_use_cases": [
            {"id": "report_medication", "label": "检查报告/用药记录", "anchor": "patient_view_record", "placement": "right", "distance": 470, "dy": 0},
            {"id": "revoke_auth", "label": "撤销授权", "anchor": "auth_manage", "placement": "right", "distance": 420, "dy": 0},
            {"id": "apply_auth", "label": "申请授权", "anchor": "patient_query", "placement": "right", "distance": 420, "dy": 0},
            {"id": "confirm_patient", "label": "确认患者信息", "anchor": "diagnosis_upload", "placement": "right", "distance": 420, "dy": 0},
            {"id": "feedback_reply", "label": "回复/标记处理", "anchor": "feedback_handle", "placement": "below", "distance": 170, "dy": 0},
        ],
        "relations": [
            {"type": "include", "from": "patient_view_record", "to": "report_medication"},
            {"type": "extend", "from": "revoke_auth", "to": "auth_manage"},
            {"type": "extend", "from": "patient_query", "to": "apply_auth"},
            {"type": "include", "from": "diagnosis_upload", "to": "confirm_patient"},
            {"type": "include", "from": "feedback_handle", "to": "feedback_reply"},
        ],
    }


def _generic_use_case_payload(system_name: str, modules: list[dict[str, Any]], roles: list[str]) -> dict[str, Any]:
    module_labels: list[str] = []
    for module in modules:
        raw = str(module.get("label", "")).strip()
        if not raw:
            continue
        label = re.sub(r"模块$", "", raw).strip()
        if label and label not in module_labels:
            module_labels.append(label)

    default_by_role: dict[str, list[str]] = {
        "管理员": ["登录注销", "账单管理", "人员管理", "供应商管理", "分类管理"],
        "经理": ["经营统计", "销售分析", "库存巡检", "账单复核", "报表查询"],
        "职员": ["注册登录", "账单录入", "账单查询", "信息维护", "个人中心"],
        "普通用户": ["注册登录", "业务处理", "结果查询", "个人中心", "信息反馈"],
        "用户": ["注册登录", "业务处理", "结果查询", "个人中心", "信息反馈"],
    }

    role_labels: dict[str, list[str]] = {}
    for role in roles:
        if role in default_by_role:
            role_labels[role] = list(default_by_role[role])
            continue
        inferred: list[str] = []
        for label in module_labels:
            if any(token in label for token in ["身份", "用户", "登录"]):
                inferred.append("注册登录")
            elif any(token in label for token in ["主数据", "内容", "信息"]):
                inferred.append("信息维护")
            elif any(token in label for token in ["查询", "统计"]):
                inferred.append("查询统计")
            elif any(token in label for token in ["业务", "服务", "处理", "受理"]):
                inferred.append("业务处理")
            elif any(token in label for token in ["安全", "权限", "审计"]):
                inferred.append("权限管理")
        role_labels[role] = []
        for item in inferred:
            if item not in role_labels[role]:
                role_labels[role].append(item)
        if not role_labels[role]:
            role_labels[role] = ["注册登录", "业务处理", "结果查询"]

    left_roles = roles[: math.ceil(len(roles) / 2)] or ["用户"]
    right_roles = roles[math.ceil(len(roles) / 2) :]
    left_clusters = []
    right_clusters = []
    for role in left_roles:
        labels = role_labels.get(role) or ["注册登录", "业务处理", "结果查询"]
        left_clusters.append(
            _use_case_cluster(role, *[(f"{_slug(role)}_{idx}", label) for idx, label in enumerate(labels[:5], start=1)])
        )
    for role in right_roles:
        labels = role_labels.get(role) or ["注册登录", "业务处理", "结果查询"]
        right_clusters.append(
            _use_case_cluster(role, *[(f"{_slug(role)}_{idx}", label) for idx, label in enumerate(labels[:5], start=1)])
        )

    return {
        "chart_title": "系统用例图",
        "system_name": _use_case_system_name(system_name),
        "left_clusters": left_clusters,
        "right_clusters": right_clusters,
        "floating_use_cases": [],
        "relations": [],
    }


def _infer_domain_key(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    project_profile: dict[str, Any],
    roles: list[str] | None = None,
    blockchain_enabled: bool | None = None,
) -> str:
    if blockchain_enabled is None:
        blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    metadata = project_profile.get("metadata", {}) or {}
    raw_domain = str(metadata.get("domain_key") or config.get("metadata", {}).get("domain_key") or "").strip().lower()
    if raw_domain:
        if raw_domain in {"health_record", "traceability", "generic_blockchain"} and not blockchain_enabled:
            return "general_system"
        return raw_domain

    title = f"{config.get('metadata', {}).get('title', '')} {manifest.get('title', '')}".lower()
    role_text = " ".join(str(item).strip().lower() for item in (roles or project_profile.get("roles", []) or []))
    text = f"{title} {role_text}"

    health_tokens = ("health", "ehr", "medical", "doctor", "patient", "健康", "病历", "医疗", "患者", "医生")
    trace_strong_tokens = ("traceability", "溯源", "追溯", "供应链", "qrcode", "二维码", "物流", "经销")
    trace_weak_tokens = ("trace", "batch", "logistics", "supply", "批次")
    if blockchain_enabled and any(token in text for token in health_tokens):
        return "health_record"
    if blockchain_enabled and any(token in text for token in trace_strong_tokens):
        return "traceability"
    if blockchain_enabled and sum(1 for token in trace_weak_tokens if token in text) >= 2:
        return "traceability"
    return "general_system"


def _build_use_case_payload(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    project_profile: dict[str, Any],
) -> dict[str, Any] | None:
    roles = [str(item).strip() for item in project_profile.get("roles", []) if str(item).strip()]
    if not roles:
        return None

    core_modules = list(project_profile.get("core_modules", []) or [])
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    domain_key = _infer_domain_key(
        config,
        manifest,
        workspace_root,
        project_profile,
        roles,
        blockchain_enabled=blockchain_enabled,
    )

    system_name = _root_system_label(config.get("metadata", {}).get("title") or manifest.get("title", "系统"))
    if domain_key == "traceability" and blockchain_enabled:
        return _traceability_use_case_payload(system_name)
    if domain_key == "health_record" and blockchain_enabled:
        return _health_record_use_case_payload(system_name)
    return _generic_use_case_payload(system_name, core_modules, roles)


def _sequence_payload_to_plantuml(payload: dict[str, Any]) -> str:
    lines = ["@startuml"]
    title = str(payload.get("diagram_title") or "").strip()
    if title:
        lines.append(f"title {title}")
    participants = payload.get("participants") or []
    messages = payload.get("messages") or []
    alias_map: dict[str, str] = {}
    for idx, participant in enumerate(participants, start=1):
        label = str((participant or {}).get("label") or "").strip()
        if not label:
            continue
        alias = f"P{idx}"
        alias_map[label] = alias
        lines.append(f'participant "{label}" as {alias}')
    for message in messages:
        label = str((message or {}).get("label") or "").strip()
        from_label = str((message or {}).get("from") or "").strip()
        to_label = str((message or {}).get("to") or "").strip()
        index = str((message or {}).get("index") or "").strip()
        if from_label not in alias_map or to_label not in alias_map:
            continue
        prefix = f"{index}. " if index else ""
        lines.append(f"{alias_map[from_label]} -> {alias_map[to_label]} : {prefix}{label}")
    lines.append("@enduml")
    return "\n".join(lines)


def _health_record_sequence_payload(chain_platform: str) -> dict[str, Any]:
    chain_label = "可信存证层" if chain_platform == "fisco" else "联盟链服务"
    return {
        "diagram_title": "档案上传确认时序图",
        "participants": [
            {"label": "患者"},
            {"label": "前端页面"},
            {"label": "档案控制器"},
            {"label": "档案服务"},
            {"label": "数据库"},
            {"label": chain_label},
        ],
        "messages": [
            {"index": 1, "from": "患者", "to": "前端页面", "label": "提交档案信息"},
            {"index": 2, "from": "前端页面", "to": "档案控制器", "label": "发送档案提交请求"},
            {"index": 3, "from": "档案控制器", "to": "档案服务", "label": "校验身份与请求参数"},
            {"index": 4, "from": "档案服务", "to": "数据库", "label": "写入档案记录"},
            {"index": 5, "from": "档案服务", "to": chain_label, "label": "提交关键摘要存证"},
            {"index": 6, "from": "档案服务", "to": "档案控制器", "label": "返回存证结果"},
            {"index": 7, "from": "档案控制器", "to": "前端页面", "label": "返回提交结果"},
        ],
    }


def _traceability_sequence_payload(chain_platform: str) -> dict[str, Any]:
    chain_label = "联盟链网络" if chain_platform == "fabric" else "链上存证服务"
    return {
        "diagram_title": "批次创建登记时序图",
        "participants": [
            {"label": "操作员"},
            {"label": "前端页面"},
            {"label": "批次控制器"},
            {"label": "批次服务"},
            {"label": "数据库"},
            {"label": chain_label},
        ],
        "messages": [
            {"index": 1, "from": "操作员", "to": "前端页面", "label": "提交批次建档信息"},
            {"index": 2, "from": "前端页面", "to": "批次控制器", "label": "发送建档请求"},
            {"index": 3, "from": "批次控制器", "to": "批次服务", "label": "校验批次与主体信息"},
            {"index": 4, "from": "批次服务", "to": "数据库", "label": "写入批次主档"},
            {"index": 5, "from": "批次服务", "to": chain_label, "label": "登记链上状态"},
            {"index": 6, "from": "批次服务", "to": "批次控制器", "label": "返回建档结果"},
            {"index": 7, "from": "批次控制器", "to": "前端页面", "label": "返回处理结果"},
        ],
    }


def _prefer_sequence_actor(roles: list[str]) -> str:
    preferred = ["学生", "教师", "用户", "患者", "消费者", "操作员", "管理员"]
    for label in preferred:
        if label in roles:
            return label
    return roles[0] if roles else "用户"


def _prefer_sequence_module(modules: list[dict[str, Any]]) -> dict[str, Any]:
    preferred_keys = ["core", "record", "batch", "trace", "access", "audit", "message", "security", "identity"]
    keyed = {str(item.get("key") or "").strip().lower(): item for item in modules}
    for key in preferred_keys:
        if key in keyed:
            return keyed[key]
    return modules[0] if modules else {}


def _generic_sequence_payload(
    roles: list[str],
    modules: list[dict[str, Any]],
    *,
    blockchain_enabled: bool,
    chain_platform: str,
) -> dict[str, Any]:
    actor = _prefer_sequence_actor(roles)
    module = _prefer_sequence_module(modules)
    module_label = str(module.get("label") or "核心业务").strip()
    module_label = re.sub(r"模块$", "", module_label).strip() or "核心业务"
    subfunctions = [
        str(item.get("label") or "").strip()
        for item in (module.get("subfunctions") or [])
        if str(item.get("label") or "").strip()
    ]
    action_label = subfunctions[0] if subfunctions else f"{module_label}处理"
    controller_label = f"{module_label}控制器"
    service_label = f"{module_label}服务"

    participants = [
        {"label": actor},
        {"label": "前端页面"},
        {"label": controller_label},
        {"label": service_label},
        {"label": "数据库"},
    ]
    messages = [
        {"index": 1, "from": actor, "to": "前端页面", "label": action_label},
        {"index": 2, "from": "前端页面", "to": controller_label, "label": "发送业务请求"},
        {"index": 3, "from": controller_label, "to": service_label, "label": "校验请求并编排处理"},
        {"index": 4, "from": service_label, "to": "数据库", "label": "查询关联业务数据"},
        {"index": 5, "from": service_label, "to": "数据库", "label": "写入处理结果"},
    ]
    if blockchain_enabled:
        chain_label = "区块链平台" if chain_platform == "auto" else chain_platform.upper()
        participants.append({"label": chain_label})
        messages.append(
            {
                "index": 6,
                "from": service_label,
                "to": chain_label,
                "label": "提交关键状态存证",
            }
        )
        messages.extend(
            [
                {"index": 7, "from": service_label, "to": controller_label, "label": "返回处理结果"},
                {"index": 8, "from": controller_label, "to": "前端页面", "label": "返回响应数据"},
            ]
        )
    else:
        messages.extend(
            [
                {"index": 6, "from": service_label, "to": controller_label, "label": "返回处理结果"},
                {"index": 7, "from": controller_label, "to": "前端页面", "label": "返回响应数据"},
            ]
        )

    return {
        "diagram_title": f"{module_label}时序图",
        "participants": participants,
        "messages": messages,
    }


def _build_sequence_payload(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    project_profile: dict[str, Any],
) -> dict[str, Any]:
    roles = [str(item).strip() for item in project_profile.get("roles", []) if str(item).strip()]
    core_modules = list(project_profile.get("core_modules", []) or [])
    chain_platform = str(config.get("metadata", {}).get("chain_platform") or manifest.get("chain_platform") or "auto").strip().lower()
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    domain_key = _infer_domain_key(
        config,
        manifest,
        workspace_root,
        project_profile,
        roles,
        blockchain_enabled=blockchain_enabled,
    )
    if domain_key == "health_record" and blockchain_enabled:
        return _health_record_sequence_payload(chain_platform)
    if domain_key == "traceability" and blockchain_enabled:
        return _traceability_sequence_payload(chain_platform)
    return _generic_sequence_payload(
        roles,
        core_modules,
        blockchain_enabled=blockchain_enabled,
        chain_platform=chain_platform,
    )


def _health_record_architecture_payload(system_name: str, chain_platform: str) -> dict[str, Any]:
    chain_label = "FISCO BCOS 联盟链" if chain_platform == "fisco" else "联盟链可信存证层"
    return {
        "system_name": system_name,
        "top_label": "统一业务入口",
        "top_note": "患者、医生与管理员通过前端页面进入同一业务体系",
        "presentation": {
            "title": "表现层",
            "items": ["患者端页面", "医生端页面", "管理员后台"],
        },
        "business": {
            "title": "业务层",
            "items": ["身份鉴权与会话管理", "健康档案管理服务", "授权与撤销服务", "合约调用与审计回写"],
        },
        "data": {
            "title": "数据层",
            "items": ["账户与资料数据", "健康档案密文", "授权 / 日志 / 交易记录"],
        },
        "chain": {
            "title": "可信存证层",
            "items": [chain_label, "访问授权合约", "档案摘要 / 授权状态 / 时间戳"],
        },
        "links": [
            {"label": "页面访问与结果回显", "from": "top", "to": "presentation"},
            {"label": "业务请求 / 权限判断", "from": "presentation", "to": "business"},
            {"label": "链下数据持久化", "from": "business", "to": "data"},
            {"label": "链上存证 / 状态校验", "from": "business", "to": "chain"},
        ],
    }


def _traceability_architecture_payload(system_name: str, chain_platform: str) -> dict[str, Any]:
    chain_label = "联盟链网络" if chain_platform == "fabric" else "联盟链平台"
    return {
        "system_name": system_name,
        "top_label": "多角色协同入口",
        "top_note": "业务工作台、公开查询端与监管分析端共享同一后端服务",
        "presentation": {
            "title": "表现层",
            "items": ["业务工作台", "公开追溯页面", "监管分析页面"],
        },
        "business": {
            "title": "业务层",
            "items": ["身份鉴权与流程编排", "批次 / 流转记录服务", "追溯查询与预警服务", "链码 / 合约调用适配"],
        },
        "data": {
            "title": "数据层",
            "items": ["机构与用户数据", "批次与阶段记录", "日志与交易映射"],
        },
        "chain": {
            "title": "可信存证层",
            "items": [chain_label, "链码 / 合约能力", "批次状态 / 追溯凭证"],
        },
        "links": [
            {"label": "业务操作与结果展示", "from": "top", "to": "presentation"},
            {"label": "请求编排 / 状态控制", "from": "presentation", "to": "business"},
            {"label": "链下数据持久化", "from": "business", "to": "data"},
            {"label": "链上登记 / 状态校验", "from": "business", "to": "chain"},
        ],
    }


def _generic_architecture_payload(
    system_name: str,
    manifest: dict[str, Any],
    chain_platform: str,
) -> dict[str, Any]:
    stack = manifest.get("detected_stack", {}) or {}
    capabilities = manifest.get("project_capabilities", {}) or {}
    blockchain_enabled = bool(capabilities.get("blockchain"))
    frontend = str(stack.get("frontend_framework") or "前端页面").strip()
    backend = str(stack.get("backend_framework") or "后端服务").strip()
    database = str(stack.get("database_kind") or "关系数据库").strip()
    chain_sdk = str(stack.get("chain_sdk") or "").strip()
    chain_label = ""
    if blockchain_enabled:
        chain_label = "区块链平台" if chain_platform == "auto" else chain_platform.upper()

    business_items = [backend, "权限判断与业务编排", "日志与状态回写"]
    if blockchain_enabled:
        business_items.insert(2, "链交互适配")

    data_items = [database, "主业务数据", "审计与交易日志"]
    chain_items: list[str] = []
    if blockchain_enabled:
        chain_items = [item for item in [chain_label, chain_sdk, "关键状态 / 摘要存证"] if str(item).strip() and str(item).strip().lower() != "none"]
    return {
        "system_name": system_name,
        "top_label": "统一业务入口",
        "top_note": "前端请求经后端编排后落入核心业务数据与系统支撑能力",
        "presentation": {
            "title": "表现层",
            "items": [frontend, "业务页面交互", "结果展示与反馈"],
        },
        "business": {
            "title": "业务层",
            "items": business_items,
        },
        "data": {
            "title": "数据层",
            "items": data_items,
        },
        "links": [
            {"label": "访问请求", "from": "top", "to": "presentation"},
            {"label": "接口调用", "from": "presentation", "to": "business"},
            {"label": "业务数据落库", "from": "business", "to": "data"},
        ],
    }


def _build_architecture_payload(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    project_profile: dict[str, Any],
) -> dict[str, Any]:
    system_name = _root_system_label(config.get("metadata", {}).get("title") or manifest.get("title", "系统"))
    chain_platform = str(config.get("metadata", {}).get("chain_platform") or manifest.get("chain_platform") or "auto").strip().lower()
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    domain_key = _infer_domain_key(
        config,
        manifest,
        workspace_root,
        project_profile,
        blockchain_enabled=blockchain_enabled,
    )
    if domain_key == "health_record" and blockchain_enabled:
        return _health_record_architecture_payload(system_name, chain_platform)
    if domain_key == "traceability" and blockchain_enabled:
        return _traceability_architecture_payload(system_name, chain_platform)
    return _generic_architecture_payload(system_name, manifest, chain_platform)
