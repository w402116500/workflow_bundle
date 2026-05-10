from __future__ import annotations

from typing import Any

from core.shared.project_common import CHAIN_LABELS, PROJECT_PROFILE_SCHEMA_VERSION
from core.shared.semantic_profile import (
    semantic_builtin_domain_packs_enabled,
    semantic_core_flows,
    semantic_domain,
    semantic_modules,
    semantic_profile_is_configured,
    semantic_roles,
)


def _node(
    title: str,
    material_sections: list[str] | None = None,
    children: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "title": title,
        "material_sections": material_sections or [],
        "children": children or [],
    }


def _asset_requirement(
    asset_type: str,
    kind: str,
    title: str,
    *,
    min_count: int = 1,
    section: str = "",
    marker: str = "",
    note: str = "",
) -> dict[str, Any]:
    return {
        "asset_type": asset_type,
        "kind": kind,
        "title": title,
        "min_count": min_count,
        "section": section,
        "marker": marker or title,
        "note": note,
    }


def _subfunction_label(subfunction: Any, fallback: str) -> str:
    if isinstance(subfunction, dict):
        return str(subfunction.get("label", fallback)).strip() or fallback
    return str(subfunction or fallback).strip() or fallback


def _generic_module_test_kind(module_key: str) -> str:
    mapping = {
        "identity": "identity-test-table",
        "service": "service-test-table",
        "content": "content-test-table",
        "query": "query-test-table",
        "security": "security-test-table",
        "core": "core-test-table",
    }
    return mapping.get(module_key, f"{module_key}-test-table")


def _generic_module_test_title(label: str) -> str:
    return f"{label}功能测试表"


def _generic_function_test_section_title(index: int, label: str) -> str:
    return f"6.2.{index} {label}功能测试"


def _generic_core_flow_summary_section(index: int) -> str:
    return f"6.2.{index} 核心流程用例汇总"


def _chapter5_module_terminal_section(module: dict[str, Any], module_pos: int) -> str:
    chapter_index = module_pos + 2
    module_label = module.get("label", f"模块{module_pos + 1}")
    subfunctions = module.get("subfunctions", [])
    if not subfunctions:
        return f"5.{chapter_index} {module_label}模块实现"
    label = _subfunction_label(subfunctions[-1], f"子功能{len(subfunctions)}")
    return f"5.{chapter_index}.{len(subfunctions)} {label}"


def _chapter5_screenshot_module_order(modules: list[dict[str, Any]]) -> list[int]:
    if not modules:
        return []

    ordered: list[int] = [0]
    candidates: list[tuple[int, int]] = []
    for index, module in enumerate(modules[1:], start=1):
        text_chunks = [module.get("key", ""), module.get("label", "")]
        text_chunks.extend(_subfunction_label(item, "") for item in module.get("subfunctions", []))
        lowered = " ".join(text_chunks).lower()
        score = 0
        # Prefer externally visible query/trace modules over internal stage/result pages.
        if any(token in lowered for token in ["tracecode", "qrcode", "二维码", "trace", "溯源", "追溯"]):
            score += 140
        if any(token in lowered for token in ["query", "audit", "查询", "审计"]):
            score += 60
        if any(token in lowered for token in ["result", "display", "结果", "展示"]):
            score += 20
        if any(token in lowered for token in ["record", "flow", "stage", "流程", "记录", "流转", "档案"]):
            score += 60
        if any(token in lowered for token in ["batch", "origin", "material", "main", "主档", "批次", "产地", "原料"]):
            score += 40
        if any(token in lowered for token in ["warning", "regulator", "freeze", "监管", "预警"]):
            score += 20
        candidates.append((score, index))

    for _, index in sorted(candidates, key=lambda item: (-item[0], item[1])):
        if index not in ordered:
            ordered.append(index)
        if len(ordered) >= min(2, len(modules)):
            break

    if len(ordered) == 1 and len(modules) > 1:
        ordered.append(1)
    return ordered


def _chapter5_screenshot_requirements(modules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not modules:
        return [
            _asset_requirement("figures", "test-screenshot", "实现章节至少插入 2 张页面截图", min_count=2, section="5 系统实现")
        ]

    module_keys = {str(module.get("key", "")).strip() for module in modules}
    if {"identity", "record", "access", "audit"}.issubset(module_keys):
        return [
            _asset_requirement("figures", "test-screenshot", "实现章节登录页面截图", section="5.2.1 注册与登录实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节注册页面截图", section="5.2.1 注册与登录实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节个人资料页面截图", section="5.2.2 个人资料与权限控制实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节账号管理页面截图", section="5.2.3 医生审核与账号管理实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节档案登记页面截图", section="5.3.1 档案登记与初诊录入实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节档案确认页面截图", section="5.3.2 患者确认与链上存证实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节档案展示页面截图", section="5.3.3 档案展示与健康数据可视化实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节授权处理页面截图", section="5.4.1 授权与撤销实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节授权状态反馈页面截图", section="5.4.2 授权状态校验与反馈实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节授权查询页面截图", section="5.5.1 带权限查询实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节查询结果与同步状态页面截图", section="5.5.2 查询审计与链下同步实现"),
        ]
    if {"identity", "batch", "record", "trace"}.issubset(module_keys):
        return [
            _asset_requirement("figures", "test-screenshot", "实现章节注册登录页面截图", section="5.2.1 注册登录与会话建立实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节权限治理页面截图", min_count=2, section="5.2.3 用户管理与权限治理实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节批次管理页面截图", section="5.3.3 批次状态维护与全流程入口实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节生产记录页面截图", section="5.4.1 生产环节记录录入实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节质检物流页面截图", min_count=2, section="5.4.2 仓储物流等流转记录实现"),
            _asset_requirement("figures", "test-screenshot", "实现章节公开追溯结果页面截图", section="5.5.3 公开追溯查询与结果展示实现"),
        ]

    ordered_modules = _chapter5_screenshot_module_order(modules)
    if len(ordered_modules) == 1:
        section = _chapter5_module_terminal_section(modules[ordered_modules[0]], ordered_modules[0])
        return [
            _asset_requirement("figures", "test-screenshot", "实现章节至少插入 2 张页面截图", min_count=2, section=section)
        ]

    requirements: list[dict[str, Any]] = []
    for requirement_index, module_index in enumerate(ordered_modules[:2], start=1):
        section = _chapter5_module_terminal_section(modules[module_index], module_index)
        requirements.append(
            _asset_requirement(
                "figures",
                "test-screenshot",
                f"实现章节代表性页面截图（{requirement_index}）",
                section=section,
            )
        )
    return requirements


def _collect_text(material_pack: dict[str, Any], manifest: dict[str, Any]) -> str:
    chunks = [manifest.get("title", "")]
    for section in material_pack.get("sections", {}).values():
        chunks.extend(section.get("summary", []))
        chunks.extend(item.get("claim", "") for item in section.get("evidence", []))
    return " ".join(chunks).lower()


def derive_domain_profile(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    *,
    allow_legacy_domain_packs: bool = False,
) -> dict[str, str]:
    if not allow_legacy_domain_packs:
        blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
        if blockchain_enabled:
            return {"key": "generic_blockchain", "label": "通用区块链应用"}
        return {"key": "general_system", "label": "通用信息系统"}
    text = _collect_text(material_pack, manifest)
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    trace_tokens = ["traceability", "trace", "supply chain", "logistics", "溯源", "物流", "供应链", "二维码"]
    health_tokens = ["health", "ehr", "medical", "健康档案", "病历", "医疗", "诊疗", "患者", "医生"]
    trace_score = sum(1 for token in trace_tokens if token in text)
    health_score = sum(1 for token in health_tokens if token in text)
    if blockchain_enabled and trace_score >= 2 and trace_score >= health_score:
        return {"key": "traceability", "label": "产品溯源"}
    if blockchain_enabled and health_score > 0:
        return {"key": "health_record", "label": "健康档案"}
    if blockchain_enabled:
        return {"key": "generic_blockchain", "label": "通用区块链应用"}
    return {"key": "general_system", "label": "通用信息系统"}


def derive_roles(material_pack: dict[str, Any]) -> list[str]:
    text = " ".join(material_pack.get("sections", {}).get("roles_permissions", {}).get("summary", []))
    roles: list[str] = []
    mapping = [
        ("administrator", "管理员"),
        ("患者", "患者"),
        ("医生", "医生"),
        ("管理员", "管理员"),
        ("教师", "教师"),
        ("学生", "学生"),
        ("操作员", "操作员"),
        ("审核员", "审核员"),
        ("审计员", "审计员"),
        ("运营员", "运营员"),
        ("运营端", "运营员"),
        ("运营人员", "运营员"),
        ("客服", "客服"),
        ("客服端", "客服"),
        ("市民", "市民"),
        ("市民端", "市民"),
        ("申请人", "申请人"),
        ("申请端", "申请人"),
        ("部门负责人", "部门负责人"),
        ("部门主管", "部门负责人"),
        ("会签人", "会签人"),
        ("会签", "会签人"),
        ("加工厂", "加工厂"),
        ("质检机构", "质检机构"),
        ("物流商", "物流商"),
        ("经销商", "经销商"),
        ("消费者", "消费者"),
        ("监管", "监管方"),
        ("生产方", "生产方"),
        ("producer", "生产方"),
        ("manufacturer", "生产方"),
        ("farmer", "生产方"),
        ("processor", "加工厂"),
        ("inspector", "质检机构"),
        ("logistics", "物流商"),
        ("dealer", "经销商"),
        ("consumer", "消费者"),
        ("regulator", "监管方"),
        ("admin", "管理员"),
        ("teacher", "教师"),
        ("student", "学生"),
        ("operator", "操作员"),
        ("reviewer", "审核员"),
        ("auditor", "审计员"),
        ("operations", "运营员"),
        ("customer service", "客服"),
        ("support", "客服"),
        ("citizen", "市民"),
        ("public user", "市民"),
        ("applicant", "申请人"),
        ("department manager", "部门负责人"),
        ("department head", "部门负责人"),
        ("countersigner", "会签人"),
        ("co-signer", "会签人"),
    ]
    lowered = text.lower()
    for raw, label in mapping:
        if raw.lower() in lowered and label not in roles:
            roles.append(label)
    return roles or ["用户"]


def _detect_modules(domain_key: str, manifest: dict[str, Any], material_pack: dict[str, Any]) -> list[dict[str, Any]]:
    text = _collect_text(material_pack, manifest)
    specs: list[dict[str, Any]]
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))

    if domain_key == "health_record":
        specs = [
            {
                "key": "identity",
                "label": "用户与身份管理",
                "patterns": ["auth", "login", "register", "user", "profile", "doctor audit"],
                "sections": ["roles_permissions", "api_interfaces"],
                "subfunctions": [
                    {"label": "注册与登录实现", "keywords": ["register", "login", "auth", "user"]},
                    {"label": "个人资料与权限控制实现", "keywords": ["profile", "permission", "acl", "token"]},
                    {"label": "医生审核与账号管理实现", "keywords": ["doctor audit", "doctor", "admin", "user"]},
                ],
            },
            {
                "key": "record",
                "label": "健康档案管理",
                "patterns": ["record", "health", "patient", "upload", "confirm", "diagnosis"],
                "sections": ["business_flows", "api_interfaces", "database_design", "blockchain_design"],
                "subfunctions": [
                    {"label": "档案登记与初诊录入实现", "keywords": ["upload", "create", "patient", "diagnosis"]},
                    {"label": "患者确认与链上存证实现", "keywords": ["confirm", "recordhash", "txhash", "contract"]},
                    {"label": "档案展示与健康数据可视化实现", "keywords": ["query", "detail", "metrics", "history"]},
                ],
            },
            {
                "key": "access",
                "label": "访问授权管理",
                "patterns": ["acl", "access", "permission", "grant", "revoke", "授权"],
                "sections": ["business_flows", "api_interfaces", "blockchain_design"],
                "subfunctions": [
                    {"label": "授权与撤销实现", "keywords": ["grant", "revoke", "authorize", "access"]},
                    {"label": "授权状态校验与反馈实现", "keywords": ["check", "permission", "acl", "status"]},
                ],
            },
            {
                "key": "audit",
                "label": "查询与审计追溯",
                "patterns": ["audit", "query", "trace", "stats", "log", "审计"],
                "sections": ["api_interfaces", "blockchain_design", "demo_test_evidence"],
                "subfunctions": [
                    {"label": "带权限查询实现", "keywords": ["query", "access", "doctor", "patient"]},
                    {"label": "查询审计与链下同步实现", "keywords": ["audit", "log", "trace", "tx"]},
                ],
            },
            {
                "key": "message",
                "label": "消息反馈与统计分析",
                "patterns": ["message", "feedback", "announce", "notice", "统计"],
                "sections": ["api_interfaces", "roles_permissions"],
                "subfunctions": [
                    {"label": "消息通知与反馈处理实现", "keywords": ["message", "feedback", "notice", "announce"]},
                    {"label": "统计分析实现", "keywords": ["stats", "count", "dashboard", "report"]},
                ],
            },
        ]
    elif domain_key == "traceability":
        specs = [
            {
                "key": "identity",
                "label": "用户与权限管理",
                "patterns": ["user", "auth", "login", "register", "permission", "权限", "审核", "机构"],
                "sections": ["roles_permissions", "api_interfaces"],
                "subfunctions": [
                    {"label": "注册登录与会话建立实现", "keywords": ["register", "login", "auth", "session", "loginpage", "registerpage", "handlesubmit"]},
                    {"label": "机构审核与链上身份绑定实现", "keywords": ["auditorg", "pendingorg", "org", "msp", "identity", "bindchain", "bindchainidentity", "organization", "openaudit", "submit"]},
                    {"label": "用户管理与权限治理实现", "keywords": ["users", "userspage", "role", "permission", "user", "loaddata", "updateuserrole", "openidentity"]},
                ],
            },
            {
                "key": "batch",
                "label": "批次与主档管理",
                "patterns": ["batch", "origin", "material", "category", "create", "product", "register", "批次", "产地", "原料", "品类"],
                "sections": ["business_flows", "api_interfaces", "database_design", "blockchain_design"],
                "subfunctions": [
                    {"label": "品类与产地/原料主档维护实现", "keywords": ["origin", "material", "category", "producer"]},
                    {"label": "批次建档与链上登记实现", "keywords": ["batch", "createbatch", "create", "batchespage"]},
                    {"label": "批次状态维护与全流程入口实现", "keywords": ["status", "history", "trace", "freeze", "batch"]},
                ],
            },
            {
                "key": "record",
                "label": "生产流转记录管理",
                "patterns": ["production", "process", "inspection", "storage", "logistics", "sale", "record", "生产", "加工", "质检", "仓储", "物流", "销售"],
                "sections": ["business_flows", "api_interfaces", "database_design", "blockchain_design"],
                "subfunctions": [
                    {"label": "生产环节记录录入实现", "keywords": ["production", "process", "record", "records"]},
                    {"label": "仓储物流等流转记录实现", "keywords": ["storage", "logistics", "sale", "inspection", "createstoragerecord"]},
                    {"label": "批次阶段推进与结果展示实现", "keywords": ["status", "batch", "timeline", "record", "loaddata"]},
                ],
            },
            {
                "key": "trace",
                "label": "溯源码与追溯查询",
                "patterns": ["trace", "trace code", "qrcode", "二维码", "查询", "追溯", "bindtracecode"],
                "sections": ["business_flows", "api_interfaces", "blockchain_design", "demo_test_evidence"],
                "subfunctions": [
                    {"label": "溯源码绑定与二维码生成实现", "keywords": ["bind", "tracecode", "qrcode", "showqrcode"]},
                    {"label": "溯源码管理与状态控制实现", "keywords": ["listtracecodes", "tracecodes", "reissue", "invalid", "manage"]},
                    {"label": "公开追溯查询与结果展示实现", "keywords": ["query", "tracequery", "traceresult", "resultpage"]},
                ],
            },
            {
                "key": "regulator",
                "label": "监管预警与审计分析",
                "patterns": ["regulator", "query", "audit", "history", "warning", "freeze", "监管", "审计", "预警", "冻结"],
                "sections": ["api_interfaces", "blockchain_design", "demo_test_evidence"],
                "subfunctions": [
                    {"label": "质量预警发现与处置实现", "keywords": ["warningspage", "warning", "dispose", "warninglist"]},
                    {"label": "批次冻结解冻与状态恢复实现", "keywords": ["freeze", "unfreeze", "batch", "adminextra"]},
                    {"label": "交易审计与运行态分析实现", "keywords": ["dashboardpage", "dashboard", "blockchainservice", "listtxrecords", "chainstatus"]},
                ],
            },
        ]
    else:
        specs = [
            {
                "key": "identity",
                "label": "用户与身份管理",
                "patterns": [
                    "auth",
                    "login",
                    "register",
                    "user",
                    "account",
                    "role",
                    "permission",
                    "admin",
                    "teacher",
                    "student",
                    "用户",
                    "账号",
                    "角色",
                    "权限",
                    "管理员",
                    "教师",
                    "学生",
                ],
                "sections": ["roles_permissions", "api_interfaces"],
                "subfunctions": [
                    {"label": "账号接入与登录实现", "keywords": ["login", "register", "auth", "account", "user", "username", "password"]},
                    {"label": "角色权限与状态管理实现", "keywords": ["role", "permission", "status", "admin", "teacher", "student", "audit"]},
                ],
            },
            {
                "key": "service",
                "label": "核心业务处理",
                "patterns": [
                    "business",
                    "service",
                    "process",
                    "create",
                    "status",
                    "submit",
                    "approve",
                    "订单",
                    "借阅",
                    "报修",
                    "审批流",
                    "处理",
                    "业务",
                    "审批",
                ],
                "sections": ["business_flows", "api_interfaces", "database_design"],
                "subfunctions": [
                    {"label": "业务受理与信息录入实现", "keywords": ["create", "submit", "record", "order", "borrow", "repair", "apply"]},
                    {"label": "处理调度与状态流转实现", "keywords": ["status", "flow", "process", "approve", "dispatch", "update"]},
                ],
            },
            {
                "key": "content",
                "label": "信息发布与主数据管理",
                "patterns": [
                    "data",
                    "master",
                    "asset",
                    "book",
                    "product",
                    "inventory",
                    "notice",
                    "message",
                    "announce",
                    "content",
                    "catalog",
                    "category",
                    "资产",
                    "图书",
                    "商品",
                    "库存",
                    "公告",
                    "发布",
                    "分类",
                ],
                "sections": ["business_flows", "api_interfaces", "database_design"],
                "subfunctions": [
                    {"label": "主数据建档与维护实现", "keywords": ["asset", "book", "product", "inventory", "category", "catalog"]},
                    {"label": "内容发布与状态维护实现", "keywords": ["notice", "announce", "message", "content", "publish", "status"]},
                ],
            },
            {
                "key": "query",
                "label": "查询统计与结果反馈",
                "patterns": [
                    "query",
                    "search",
                    "detail",
                    "view",
                    "result",
                    "dashboard",
                    "report",
                    "stats",
                    "feedback",
                    "查询",
                    "检索",
                    "详情",
                    "统计",
                    "报表",
                    "结果",
                    "反馈",
                ],
                "sections": ["business_flows", "api_interfaces", "demo_test_evidence"],
                "subfunctions": [
                    {"label": "条件检索与详情展示实现", "keywords": ["query", "search", "detail", "view", "list", "result"]},
                    {"label": "统计分析与结果反馈实现", "keywords": ["dashboard", "report", "stats", "feedback", "notice"]},
                ],
            },
            {
                "key": "security",
                "label": "权限控制与审计保障",
                "patterns": [
                    "access",
                    "permission",
                    "audit",
                    "acl",
                    "trace",
                    "monitor",
                    "log",
                    "alert",
                    "异常",
                    "审计",
                    "日志",
                    "监控",
                    "风控",
                    "告警",
                ],
                "sections": ["api_interfaces", "demo_test_evidence", "risks_conflicts_missing"],
                "subfunctions": [
                    {"label": "访问控制与授权校验实现", "keywords": ["access", "permission", "acl", "guard", "authorize"]},
                    {"label": "审计留痕与运行保障实现", "keywords": ["audit", "trace", "log", "monitor", "alert", "risk"]},
                ],
            },
        ]
        if blockchain_enabled:
            specs.append(
                {
                    "key": "blockchain",
                    "label": "链上协同与存证管理",
                    "patterns": ["contract", "chaincode", "ledger", "tx", "block", "chain", "fabric", "fisco", "区块链", "链码", "合约", "存证"],
                    "sections": ["blockchain_design", "business_flows", "api_interfaces"],
                    "subfunctions": [
                        {"label": "链上数据上链与事务提交实现", "keywords": ["submit", "invoke", "tx", "contract", "chaincode", "ledger"]},
                        {"label": "链上查询校验与链下协同实现", "keywords": ["query", "receipt", "proof", "block", "sync", "status"]},
                    ],
                }
            )

    modules: list[dict[str, Any]] = []
    for spec in specs:
        if any(pattern in text for pattern in spec["patterns"]):
            modules.append(spec)
    if domain_key == "general_system":
        if not modules:
            modules = list(specs)
        else:
            seen = {module["key"] for module in modules}
            for spec in specs:
                if spec["key"] not in seen:
                    modules.append(spec)
    if not modules:
        modules = specs[:2]
    return modules


def _default_core_flows(domain_key: str) -> list[str]:
    if domain_key == "health_record":
        return [
            "档案上传确认与链上存证流程",
            "授权撤销与权限校验流程",
            "带权限查询与审计追溯流程",
        ]
    if domain_key == "traceability":
        return [
            "批次创建与链上登记流程",
            "多环节记录提交与状态流转流程",
            "溯源码绑定与追溯查询流程",
        ]
    if domain_key == "general_system":
        return [
            "核心业务处理流程",
            "信息发布与状态维护流程",
            "查询统计与结果反馈流程",
        ]
    return [
        "核心业务流程",
        "权限控制与校验流程",
        "查询与审计流程",
    ]


def _core_flows(domain_key: str, semantic_profile: dict[str, Any] | None = None) -> list[str]:
    defaults = _default_core_flows(domain_key)
    configured_flows = [
        str(item or "").strip()
        for item in semantic_core_flows(semantic_profile)
        if str(item or "").strip() and len(str(item or "").strip()) <= 32
    ]
    merged: list[str] = []
    for label in [*configured_flows, *defaults]:
        if label and label not in merged:
            merged.append(label)
        if len(merged) >= 3:
            break
    return merged or defaults


def _align_flow_figure_asset_sections(required_assets: dict[str, list[dict[str, Any]]], flow_labels: list[str]) -> None:
    design_assets = required_assets.get("04-系统设计.md", [])
    flow_index = 0
    for asset in design_assets:
        if asset.get("asset_type") != "figures" or asset.get("kind") != "flow-diagram":
            continue
        if flow_index >= len(flow_labels):
            break
        asset["section"] = f"4.5.{flow_index + 1} {flow_labels[flow_index]}"
        flow_index += 1


def _numbered_children(prefix: str, labels: list[str], material_sections: list[str]) -> list[dict[str, Any]]:
    return [_node(f"{prefix}.{idx} {label}", material_sections) for idx, label in enumerate(labels, start=1)]


def _implementation_children(prefix: str, material_sections: list[str]) -> list[dict[str, Any]]:
    return [
        _node(f"{prefix}.1 后端实现", material_sections),
        _node(f"{prefix}.2 前端实现", material_sections),
    ]


def _module_implementation_children(
    prefix: str,
    module: dict[str, Any],
    include_code_screenshot_section: bool = False,
) -> list[dict[str, Any]]:
    subfunctions = module.get("subfunctions", [])
    if not subfunctions:
        return _implementation_children(prefix, module["sections"])

    children: list[dict[str, Any]] = []
    for idx, subfunction in enumerate(subfunctions, start=1):
        label = subfunction["label"] if isinstance(subfunction, dict) else str(subfunction)
        material_sections = subfunction.get("sections", module["sections"]) if isinstance(subfunction, dict) else module["sections"]
        children.append(_node(f"{prefix}.{idx} {label}", material_sections))
    return children


def flatten_section_titles(sections: list[dict[str, Any]]) -> list[str]:
    titles: list[str] = []
    for section in sections:
        titles.append(section["title"])
        titles.extend(flatten_section_titles(section.get("children", [])))
    return titles


def flatten_section_outline(sections: list[dict[str, Any]], depth: int = 1) -> list[dict[str, Any]]:
    outline: list[dict[str, Any]] = []
    for section in sections:
        outline.append(
            {
                "title": section["title"],
                "depth": depth,
                "material_sections": section.get("material_sections", []),
            }
        )
        outline.extend(flatten_section_outline(section.get("children", []), depth + 1))
    return outline


def _base_required_assets(domain_key: str) -> dict[str, list[dict[str, Any]]]:
    if domain_key == "health_record":
        design_figures = [
            _asset_requirement("figures", "architecture-diagram", "图4.1 系统总体架构图", section="4.1 系统架构设计"),
            _asset_requirement("figures", "er-diagram", "图4.2 数据库E-R图", section="4.3.2 概念模型 E-R"),
            _asset_requirement("figures", "flow-diagram", "图4.3 上传确认链上存证流程图", section="4.5.1 上传确认链上存证流程"),
            _asset_requirement("figures", "flow-diagram", "图4.4 授权撤销权限校验流程图", section="4.5.2 授权撤销权限校验流程"),
            _asset_requirement("figures", "flow-diagram", "图4.5 带权限查询与审计追溯流程图", section="4.5.3 带权限查询与审计追溯流程"),
            _asset_requirement("figures", "sequence-diagram", "图4.6 关键交互时序图", section="4.5.4 关键交互时序设计"),
        ]
        design_tables = [
            _asset_requirement("tables", "database-table-summary", "表4.1 核心数据表摘要", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "blockchain-transaction-table", "表4.2 合约事务与关键链上能力清单", section="4.4 区块链与合约设计"),
        ]
        chapter6_tables = [
            _asset_requirement("tables", "server-hardware-config", "表6.1 服务器端硬件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "server-software-config", "表6.2 服务器端软件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "client-hardware-config", "表6.3 客户端硬件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "client-software-config", "表6.4 客户端软件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "identity-test-table", "表6.5 用户与身份管理功能测试表", section="6.2.1 用户与身份管理功能测试"),
            _asset_requirement("tables", "record-test-table", "表6.6 健康档案管理功能测试表", section="6.2.2 健康档案管理功能测试"),
            _asset_requirement("tables", "access-test-table", "表6.7 访问授权管理功能测试表", section="6.2.3 访问授权管理功能测试"),
            _asset_requirement("tables", "audit-test-table", "表6.8 查询与审计追溯功能测试表", section="6.2.4 查询与审计追溯功能测试"),
            _asset_requirement("tables", "core-flow-test-table", "表6.9 功能测试用例（核心流程汇总）", section="6.2.6 核心流程用例汇总"),
            _asset_requirement("tables", "nonfunctional-test-table", "表6.10 非功能测试项", section="6.3 非功能测试"),
            _asset_requirement("test_artifacts", "test-document", "测试章节至少引用 2 项测试证据", min_count=2, section="6.2 功能测试"),
        ]
    elif domain_key == "traceability":
        design_figures = [
            _asset_requirement("figures", "architecture-diagram", "图4.1 系统总体架构图", section="4.1 系统架构设计"),
            _asset_requirement("figures", "er-diagram", "图4.2 数据库E-R图", section="4.3.2 概念模型 E-R"),
            _asset_requirement("figures", "flow-diagram", "图4.3 核心业务流程图一", section="4.5.1 批次创建与链上登记流程"),
            _asset_requirement("figures", "flow-diagram", "图4.4 核心业务流程图二", section="4.5.2 多环节记录提交与状态流转流程"),
            _asset_requirement("figures", "flow-diagram", "图4.5 核心业务流程图三", section="4.5.3 溯源码绑定与追溯查询流程"),
            _asset_requirement("figures", "sequence-diagram", "图4.6 关键交互时序图", section="4.5.4 关键交互时序设计"),
        ]
        design_tables = [
            _asset_requirement("tables", "module-design-mapping-table", "表4.1 功能模块—设计落点映射", section="4.2.1 模块划分与分层落点"),
            _asset_requirement("tables", "database-table-structure-sys-org", "表4.2-1 机构表 sys_org", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-sys-user", "表4.2-2 用户表 sys_user", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-batch", "表4.2-3 批次表", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-production-record", "表4.2-4 生产记录表", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-inspection-report", "表4.2-5 质检报告表", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-trace-code", "表4.2-6 溯源码表", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-bc-tx-record", "表4.2-7 链上交易映射表 bc_tx_record", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "database-table-structure-log-trace-query", "表4.2-8 溯源查询日志表 log_trace_query", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "blockchain-transaction-table", "表4.3 链码事务与关键链上能力清单", section="4.4 区块链与链码设计"),
            _asset_requirement("tables", "security-risk-summary-table", "表4.4 安全机制—风险—落点汇总", section="4.6.2 安全机制汇总"),
        ]
        chapter6_tables = [
            _asset_requirement("tables", "server-hardware-config", "表6.1 服务器端硬件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "server-software-config", "表6.2 服务器端软件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "client-hardware-config", "表6.3 客户端硬件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "client-software-config", "表6.4 客户端软件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "identity-test-table", "表6.5 用户与权限管理功能测试表", section="6.2.1 用户与权限管理功能测试"),
            _asset_requirement("tables", "batch-test-table", "表6.6 批次与主档管理功能测试表", section="6.2.2 批次与主档管理功能测试"),
            _asset_requirement("tables", "record-test-table", "表6.7 生产流转记录管理功能测试表", section="6.2.3 生产流转记录管理功能测试"),
            _asset_requirement("tables", "trace-test-table", "表6.8 溯源码与追溯查询功能测试表", section="6.2.4 溯源码与追溯查询功能测试"),
            _asset_requirement("tables", "regulator-test-table", "表6.9 监管预警与审计分析功能测试表", section="6.2.5 监管预警与审计分析功能测试"),
            _asset_requirement("tables", "core-flow-test-table", "表6.10 功能测试用例（核心流程汇总）", section="6.2.6 核心流程用例汇总"),
            _asset_requirement("tables", "nonfunctional-test-table", "表6.11 非功能测试项", section="6.3 非功能测试"),
            _asset_requirement("test_artifacts", "test-document", "测试章节至少引用 2 项测试证据", min_count=2, section="6.2 功能测试"),
        ]
    elif domain_key == "general_system":
        generic_module_specs = [
            ("identity", "用户与身份管理"),
            ("service", "核心业务处理"),
            ("content", "信息发布与主数据管理"),
            ("query", "查询统计与结果反馈"),
            ("security", "权限控制与审计保障"),
        ]
        design_figures = [
            _asset_requirement("figures", "architecture-diagram", "图4.1 系统总体架构图", section="4.1 系统架构设计"),
            _asset_requirement("figures", "er-diagram", "图4.2 数据库E-R图", section="4.3.2 概念模型 E-R"),
            _asset_requirement("figures", "flow-diagram", "图4.3 核心业务流程图一", section="4.5.1 核心业务处理流程"),
            _asset_requirement("figures", "flow-diagram", "图4.4 核心业务流程图二", section="4.5.2 信息发布与状态维护流程"),
            _asset_requirement("figures", "flow-diagram", "图4.5 核心业务流程图三", section="4.5.3 查询统计与结果反馈流程"),
            _asset_requirement("figures", "sequence-diagram", "图4.6 关键交互时序图", section="4.5.4 关键交互时序设计"),
        ]
        design_tables = [
            _asset_requirement("tables", "database-table-summary", "表4.1 核心数据表摘要", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "module-design-mapping-table", "表4.2 功能模块—设计落点映射", section="4.2.1 模块划分与分层落点"),
        ]
        chapter6_tables = [
            _asset_requirement("tables", "server-hardware-config", "表6.1 服务器端硬件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "server-software-config", "表6.2 服务器端软件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "client-hardware-config", "表6.3 客户端硬件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "client-software-config", "表6.4 客户端软件配置表", section="6.1.2 客户端"),
            *[
                _asset_requirement(
                    "tables",
                    _generic_module_test_kind(module_key),
                    f"表6.{index + 4} {_generic_module_test_title(module_label)}",
                    section=_generic_function_test_section_title(index, module_label),
                )
                for index, (module_key, module_label) in enumerate(generic_module_specs, start=1)
            ],
            _asset_requirement(
                "tables",
                "core-flow-test-table",
                "表6.10 功能测试用例（核心流程汇总）",
                section=_generic_core_flow_summary_section(len(generic_module_specs) + 1),
            ),
            _asset_requirement("tables", "nonfunctional-test-table", "表6.11 非功能测试项", section="6.3 非功能测试"),
            _asset_requirement("test_artifacts", "test-document", "测试章节至少引用 2 项测试证据", min_count=2, section="6.2 功能测试"),
        ]
    else:
        design_figures = [
            _asset_requirement("figures", "architecture-diagram", "图4.1 系统总体架构图", section="4.1 系统架构设计"),
            _asset_requirement("figures", "er-diagram", "图4.2 数据库E-R图", section="4.3.2 概念模型 E-R"),
            _asset_requirement("figures", "flow-diagram", "图4.3 核心业务流程图一", section="4.5.1 核心业务流程"),
            _asset_requirement("figures", "flow-diagram", "图4.4 核心业务流程图二", section="4.5.2 权限控制与校验流程"),
            _asset_requirement("figures", "flow-diagram", "图4.5 核心业务流程图三", section="4.5.3 查询与审计流程"),
            _asset_requirement("figures", "sequence-diagram", "图4.6 关键交互时序图", section="4.5.4 关键交互时序设计"),
        ]
        design_tables = [
            _asset_requirement("tables", "database-table-summary", "表4.1 核心数据表摘要", section="4.3.3 主要数据表结构描述"),
            _asset_requirement("tables", "module-design-mapping-table", "表4.2 功能模块—设计落点映射", section="4.2.1 模块划分与分层落点"),
        ]
        chapter6_tables = [
            _asset_requirement("tables", "server-hardware-config", "表6.1 服务器端硬件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "server-software-config", "表6.2 服务器端软件配置表", section="6.1.1 服务器端"),
            _asset_requirement("tables", "client-hardware-config", "表6.3 客户端硬件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "client-software-config", "表6.4 客户端软件配置表", section="6.1.2 客户端"),
            _asset_requirement("tables", "identity-test-table", "表6.5 用户与权限管理功能测试表", section="6.2.1 用户与权限管理功能测试"),
            _asset_requirement("tables", "batch-test-table", "表6.6 批次与主档管理功能测试表", section="6.2.2 批次与主档管理功能测试"),
            _asset_requirement("tables", "record-test-table", "表6.7 生产流转记录管理功能测试表", section="6.2.3 生产流转记录管理功能测试"),
            _asset_requirement("tables", "trace-test-table", "表6.8 溯源码与追溯查询功能测试表", section="6.2.4 溯源码与追溯查询功能测试"),
            _asset_requirement("tables", "regulator-test-table", "表6.9 监管预警与审计分析功能测试表", section="6.2.5 监管预警与审计分析功能测试"),
            _asset_requirement("tables", "core-flow-test-table", "表6.10 功能测试用例（核心流程汇总）", section="6.2.6 核心流程用例汇总"),
            _asset_requirement("tables", "nonfunctional-test-table", "表6.11 非功能测试项", section="6.3 非功能测试"),
            _asset_requirement("test_artifacts", "test-document", "测试章节至少引用 2 项测试证据", min_count=2, section="6.2 功能测试"),
        ]

    return {
        "02-系统开发工具及技术介绍.md": [
            _asset_requirement("tables", "tech-stack-summary", "表2.1 技术栈与关键组件清单", section="2.1 技术栈与选型概览"),
        ],
        "03-需求分析.md": [
            _asset_requirement("figures", "use-case-diagram", "图3.1 系统用例图", section="3.2 功能需求分析"),
            _asset_requirement("tables", "role-matrix", "表3.1 系统角色与职责摘要", section="3.3 角色与用例分析"),
        ],
        "04-系统设计.md": [
            *design_figures,
            *design_tables,
        ],
        "05-系统实现.md": [
            _asset_requirement("figures", "system-function-structure", "图5.1 系统功能结构图", section="5 系统实现"),
        ],
        "06-系统测试.md": [
            *chapter6_tables,
        ],
    }


def _preferred_assets() -> dict[str, list[dict[str, Any]]]:
    return {
        "04-系统设计.md": [
            _asset_requirement("tables", "tech-stack-summary", "可补充技术栈映射表", section="4.2 功能模块设计"),
        ],
        "06-系统测试.md": [
            _asset_requirement("figures", "test-screenshot", "可补充功能测试截图", min_count=2, section="6.2 功能测试"),
        ],
    }


def _chapter_profile_for(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    domain: dict[str, str],
    roles: list[str],
    modules: list[dict[str, Any]],
    semantic_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    chain_platform = manifest["chain_platform"]
    chain_label = CHAIN_LABELS.get(chain_platform, chain_platform)
    blockchain_enabled = bool((manifest.get("project_capabilities") or {}).get("blockchain"))
    module_labels = [module["label"] for module in modules]
    role_labels = [f"{role}用例分析" for role in roles]
    flow_labels = _core_flows(domain["key"], semantic_profile)
    required_assets = _base_required_assets(domain["key"])
    _align_flow_figure_asset_sections(required_assets, flow_labels)
    preferred_assets = _preferred_assets()
    required_assets["05-系统实现.md"] = [
        _asset_requirement("figures", "system-function-structure", "图5.1 系统功能结构图", section="5 系统实现"),
        *_chapter5_screenshot_requirements(modules),
    ]

    if blockchain_enabled and chain_platform == "fisco":
        chapter_44_children = _numbered_children("4.4", ["链上数据结构与职责划分", "合约—业务功能映射", "链上/链下协同数据流"], ["blockchain_design"])
        tech_23_title = "2.3 智能合约技术"
        tech_23_children = _numbered_children("2.3", ["合约职责与接口摘要", "合约接口可用性说明"], ["blockchain_design"])
        tech_22_title = "2.2 FISCO BCOS 联盟链平台"
        tech_22_children = _numbered_children("2.2", ["本系统的链上职责"], ["blockchain_design"])
    elif blockchain_enabled:
        chapter_44_children = _numbered_children("4.4", ["组织、通道与链码职责划分", "链码事务与账本数据设计", "链上/链下协同数据流"], ["blockchain_design"])
        tech_23_title = "2.3 链码技术"
        tech_23_children = _numbered_children("2.3", ["链码职责与接口摘要", "链码事务说明"], ["blockchain_design"])
        tech_22_title = f"2.2 {chain_label} 区块链平台"
        tech_22_children = _numbered_children("2.2", ["本系统的链上职责"], ["blockchain_design"])
    else:
        chapter_44_children = _numbered_children("4.4", ["权限与访问控制设计", "安全机制与运行保障设计", "异常处理与日志追踪设计"], ["api_interfaces", "risks_conflicts_missing", "deployment_runtime"])
        tech_23_title = "2.3 后端核心支撑技术"
        tech_23_children = _numbered_children("2.3", ["接口组织与业务编排", "鉴权、日志与异常处理机制"], ["architecture", "api_interfaces", "deployment_runtime"])
        tech_22_title = "2.2 系统运行平台与开发环境"
        tech_22_children = _numbered_children("2.2", ["前后端协同方式", "运行环境与部署载体"], ["architecture", "deployment_runtime"])

    def _chapter_entry(
        title: str,
        sections: list[dict[str, Any]],
        material_sections: list[str],
        filename: str,
        module_implementation_policy: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        req_assets = required_assets.get(filename, [])
        preferred = preferred_assets.get(filename, [])
        entry = {
            "title": title,
            "sections": sections,
            "material_sections": material_sections,
            "structure_source": "dynamic-profile",
            "required_assets": req_assets,
            "preferred_assets": preferred,
            "required_table_types": [item["kind"] for item in req_assets if item["asset_type"] == "tables"],
            "required_appendix_items": [item["title"] for item in req_assets if item["asset_type"] == "appendix_items"],
            "placeholder_policy": {
                "mode": "explicit-placeholder-required" if req_assets else "optional",
                "rule": "若未抽取到真实资产，章节必须保留图题/表题/附录标题并显式写出待补占位。",
            },
        }
        if module_implementation_policy:
            entry["module_implementation_policy"] = module_implementation_policy
        return entry

    chapter5_module_policy = {
        "structure_mode": "module-subfunctions-with-inline-code",
        "require_subfunction_sections": True,
        "require_code_screenshot_section": False,
        "integrate_backend_and_frontend_in_subfunctions": True,
        "require_backend_frontend_paragraphs_in_subfunctions": True,
        "subfunction_implementation_paragraph_order": ["backend", "frontend"],
        "subfunction_implementation_leadins": ["后端实现。", "前端实现。"],
        "require_inline_code_blocks_in_subfunctions": True,
        "prefer_page_screenshots_in_frontend_subfunctions": True,
        "min_subfunctions_per_module": 2,
        "min_backend_entries_per_module": 1,
        "min_frontend_entries_per_module": 1,
        "preferred_backend_entries_per_module": 4,
        "preferred_frontend_entries_per_module": 4,
        "min_code_screenshots_per_module": 0,
    }

    chapter5_sections = [
        *[
            _node(
                f"5.{idx + 2} {label}模块实现",
                module["sections"],
                _module_implementation_children(
                    f"5.{idx + 2}",
                    module,
                ),
            )
            for idx, (label, module) in enumerate(zip(module_labels, modules))
        ],
        _node(f"5.{len(module_labels) + 2} 本章小结", ["api_interfaces", "business_flows"]),
    ]

    chapter_profile = {
        "00-摘要.md": _chapter_entry("摘要", [], ["project_objective"], "00-摘要.md"),
        "00-Abstract.md": _chapter_entry("Abstract", [], ["project_objective"], "00-Abstract.md"),
        "01-绪论.md": _chapter_entry(
            "1 绪论",
            [
                _node("1.1 研究背景与意义", ["project_objective", "architecture"]),
                _node("1.2 国内外研究现状", ["project_objective"]),
                _node("1.3 研究内容", ["project_objective", "business_flows"]),
                _node("1.4 论文组织结构", ["project_objective"]),
                _node("1.5 本章小结", ["project_objective"]),
            ],
            ["project_objective", "architecture", "risks_conflicts_missing"],
            "01-绪论.md",
        ),
        "02-系统开发工具及技术介绍.md": _chapter_entry(
            "2 系统开发工具及技术介绍",
            [
                _node("2.1 技术栈与选型概览", ["architecture"]),
                _node(tech_22_title, ["blockchain_design"] if blockchain_enabled else ["architecture", "deployment_runtime"], tech_22_children),
                _node(tech_23_title, ["blockchain_design"] if blockchain_enabled else ["architecture", "api_interfaces", "deployment_runtime"], tech_23_children),
                _node("2.4 后端开发框架与关键技术", ["architecture", "api_interfaces"], _numbered_children("2.4", ["分层架构", "鉴权与接口交互方式"], ["architecture", "api_interfaces"])),
                _node("2.5 前端开发框架与页面组织", ["architecture", "api_interfaces"]),
                _node("2.6 数据库与存储技术", ["database_design"]),
                _node("2.7 本章小结", ["architecture", "blockchain_design"] if blockchain_enabled else ["architecture", "deployment_runtime"]),
            ],
            ["architecture", "blockchain_design", "deployment_runtime"] if blockchain_enabled else ["architecture", "deployment_runtime", "api_interfaces"],
            "02-系统开发工具及技术介绍.md",
        ),
        "03-需求分析.md": _chapter_entry(
            "3 需求分析",
            [
                _node("3.1 业务需求分析", ["roles_permissions", "business_flows"]),
                _node("3.2 功能需求分析", ["business_flows", "api_interfaces"], _numbered_children("3.2", [f"{label}模块需求" for label in module_labels], ["business_flows", "api_interfaces"])),
                _node("3.3 角色与用例分析", ["roles_permissions"], _numbered_children("3.3", role_labels, ["roles_permissions"])),
                _node("3.4 本章小结", ["roles_permissions", "business_flows"]),
            ],
            ["roles_permissions", "business_flows", "api_interfaces"],
            "03-需求分析.md",
        ),
        "04-系统设计.md": _chapter_entry(
            "4 系统设计",
            [
                _node("4.1 系统架构设计", ["architecture"]),
                _node("4.2 功能模块设计", ["architecture", "business_flows"], _numbered_children("4.2", ["模块划分与分层落点", "关键模块协同关系"], ["architecture", "business_flows"])),
                _node("4.3 数据库设计", ["database_design"], _numbered_children("4.3", ["数据库设计概述", "概念模型 E-R", "主要数据表结构描述"], ["database_design"])),
                _node("4.4 区块链与合约设计" if blockchain_enabled and chain_platform == "fisco" else ("4.4 区块链与链码设计" if blockchain_enabled else "4.4 权限、安全与运行保障设计"), ["blockchain_design"] if blockchain_enabled else ["api_interfaces", "risks_conflicts_missing", "deployment_runtime"], chapter_44_children),
                _node(
                    "4.5 核心业务流程",
                    ["business_flows"],
                    [
                        *_numbered_children("4.5", flow_labels, ["business_flows", "blockchain_design"] if blockchain_enabled else ["business_flows", "api_interfaces"]),
                        _node("4.5.4 关键交互时序设计", ["business_flows", "blockchain_design"] if blockchain_enabled else ["business_flows", "api_interfaces"]),
                    ],
                ),
                _node("4.6 安全与隐私设计", ["risks_conflicts_missing", "blockchain_design"] if blockchain_enabled else ["risks_conflicts_missing", "api_interfaces", "deployment_runtime"], _numbered_children("4.6", ["威胁与风险分析", "安全机制汇总"], ["risks_conflicts_missing", "blockchain_design"] if blockchain_enabled else ["risks_conflicts_missing", "api_interfaces", "deployment_runtime"])),
                _node("4.7 本章小结", ["architecture", "database_design", "blockchain_design"] if blockchain_enabled else ["architecture", "database_design", "api_interfaces", "deployment_runtime"]),
            ],
            ["architecture", "database_design", "blockchain_design", "business_flows"] if blockchain_enabled else ["architecture", "database_design", "business_flows", "api_interfaces", "deployment_runtime"],
            "04-系统设计.md",
        ),
        "05-系统实现.md": _chapter_entry(
            "5 系统实现",
            chapter5_sections,
            ["api_interfaces", "database_design", "blockchain_design", "business_flows", "demo_test_evidence"] if blockchain_enabled else ["api_interfaces", "database_design", "business_flows", "demo_test_evidence", "deployment_runtime"],
            "05-系统实现.md",
            module_implementation_policy=chapter5_module_policy,
        ),
        "06-系统测试.md": _chapter_entry(
            "6 系统测试",
            [
                _node("6.1 系统测试环境", ["deployment_runtime"], _numbered_children("6.1", ["服务器端", "客户端"], ["deployment_runtime"])),
                _node(
                    "6.2 功能测试",
                    ["demo_test_evidence"],
                    [
                        *_numbered_children("6.2", [f"{label}功能测试" for label in module_labels], ["demo_test_evidence", "business_flows"]),
                        _node(_generic_core_flow_summary_section(len(module_labels) + 1), ["demo_test_evidence", "business_flows"]),
                    ],
                ),
                _node("6.3 非功能测试", ["demo_test_evidence", "risks_conflicts_missing"]),
                _node("6.4 本章小结", ["demo_test_evidence"]),
            ],
            ["demo_test_evidence", "deployment_runtime", "risks_conflicts_missing", "api_interfaces"],
            "06-系统测试.md",
        ),
        "07-结论与展望.md": _chapter_entry(
            "7 结论与展望",
            [
                _node("7.1 研究总结", ["project_objective"]),
                _node("7.2 不足与展望", ["risks_conflicts_missing"]),
            ],
            ["project_objective", "risks_conflicts_missing"],
            "07-结论与展望.md",
        ),
        "08-致谢.md": _chapter_entry("8 致谢", [], [], "08-致谢.md"),
        "REFERENCES.md": _chapter_entry("参考文献", [], [], "REFERENCES.md"),
    }
    return chapter_profile


def build_project_profile(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    semantic_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    configured = semantic_profile_is_configured(semantic_profile)
    configured_domain = semantic_domain(semantic_profile)
    builtin_packs_enabled = semantic_builtin_domain_packs_enabled(profile=semantic_profile)
    domain = (
        configured_domain
        if configured and configured_domain.get("key")
        else derive_domain_profile(manifest, material_pack, allow_legacy_domain_packs=builtin_packs_enabled)
    )
    if configured:
        base_profile = configured_domain.get("base_profile") or "general_system"
        if domain.get("key") not in {"health_record", "traceability", "general_system", "generic_blockchain"}:
            domain = {**domain, "asset_key": base_profile}
    roles = semantic_roles(semantic_profile) if configured else []
    if not roles:
        roles = derive_roles(material_pack)
    modules = semantic_modules(semantic_profile) if configured else []
    if not modules:
        modules = _detect_modules(domain["key"], manifest, material_pack)
    for module in modules:
        module.setdefault("sections", ["business_flows", "api_interfaces"])
        module.setdefault("subfunctions", [])
    chapter_domain = {**domain, "key": domain.get("asset_key") or domain.get("key") or "general_system"}
    chapter_profile = _chapter_profile_for(manifest, material_pack, chapter_domain, roles, modules, semantic_profile)
    return {
        "metadata": {
            "schema_version": PROJECT_PROFILE_SCHEMA_VERSION,
            "title": manifest["title"],
            "chain_platform": manifest["chain_platform"],
            "chain_label": CHAIN_LABELS.get(manifest["chain_platform"], manifest["chain_platform"]),
            "domain_key": domain["key"],
            "domain_label": domain["label"],
            "semantic_profile_configured": configured,
        },
        "project_capabilities": manifest.get("project_capabilities") or {},
        "roles": roles,
        "core_modules": modules,
        "chapter_profile": chapter_profile,
    }


def chapter_profile_map(profile: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return profile.get("chapter_profile", {})


def chapter_definition(profile: dict[str, Any], chapter: str) -> dict[str, Any]:
    return chapter_profile_map(profile).get(chapter, {})


def chapter_title(profile: dict[str, Any], chapter: str, fallback: str = "") -> str:
    return chapter_definition(profile, chapter).get("title", fallback)


def chapter_sections(profile: dict[str, Any], chapter: str) -> list[dict[str, Any]]:
    return chapter_definition(profile, chapter).get("sections", [])


def chapter_material_sections(profile: dict[str, Any], chapter: str) -> list[str]:
    return chapter_definition(profile, chapter).get("material_sections", [])


def chapter_required_subsections(profile: dict[str, Any], chapter: str) -> list[str]:
    return flatten_section_titles(chapter_sections(profile, chapter))


def chapter_structure_source(profile: dict[str, Any], chapter: str, fallback: str = "static") -> str:
    return chapter_definition(profile, chapter).get("structure_source", fallback)


def chapter_required_assets(profile: dict[str, Any], chapter: str) -> list[dict[str, Any]]:
    return chapter_definition(profile, chapter).get("required_assets", [])


def chapter_preferred_assets(profile: dict[str, Any], chapter: str) -> list[dict[str, Any]]:
    return chapter_definition(profile, chapter).get("preferred_assets", [])


def chapter_required_table_types(profile: dict[str, Any], chapter: str) -> list[str]:
    return chapter_definition(profile, chapter).get("required_table_types", [])


def chapter_required_appendix_items(profile: dict[str, Any], chapter: str) -> list[str]:
    return chapter_definition(profile, chapter).get("required_appendix_items", [])


def chapter_placeholder_policy(profile: dict[str, Any], chapter: str) -> dict[str, Any]:
    return chapter_definition(profile, chapter).get("placeholder_policy", {"mode": "optional"})


def chapter_module_implementation_policy(profile: dict[str, Any], chapter: str) -> dict[str, Any]:
    return chapter_definition(profile, chapter).get("module_implementation_policy", {})


def render_project_profile_md(profile: dict[str, Any]) -> str:
    lines = [
        "# Project Profile",
        "",
        f"- schema_version: {profile['metadata'].get('schema_version', 'unknown')}",
        f"- title: {profile['metadata']['title']}",
        f"- chain_platform: {profile['metadata']['chain_platform']}",
        f"- blockchain_enabled: {bool((profile.get('project_capabilities') or {}).get('blockchain'))}",
        f"- domain_label: {profile['metadata']['domain_label']}",
        "",
        "## Roles",
        "",
    ]
    lines.extend([f"- {role}" for role in profile.get("roles", [])] or ["- none"])
    lines.extend(["", "## Core Modules", ""])
    for module in profile.get("core_modules", []):
        lines.append(f"- {module['label']} ({', '.join(module['sections'])})")
        for subfunction in module.get("subfunctions", []):
            label = subfunction["label"] if isinstance(subfunction, dict) else str(subfunction)
            lines.append(f"  - subfunction: {label}")
    lines.extend(["", "## Chapter Structure", ""])
    for chapter, chapter_info in profile.get("chapter_profile", {}).items():
        lines.append(f"### {chapter}")
        lines.append(f"- title: {chapter_info['title']}")
        lines.append(f"- structure_source: {chapter_info['structure_source']}")
        lines.append(f"- required_assets: {len(chapter_info.get('required_assets', []))}")
        lines.append(f"- placeholder_policy: {chapter_info.get('placeholder_policy', {}).get('mode', 'optional')}")
        if chapter_info.get("module_implementation_policy"):
            lines.append(f"- module_implementation_policy: {chapter_info['module_implementation_policy']}")
        for title in flatten_section_titles(chapter_info.get("sections", [])):
            lines.append(f"  - {title}")
        for asset in chapter_info.get("required_assets", []):
            lines.append(f"  - asset: [{asset['asset_type']}] {asset['title']} -> {asset.get('section', '')}")
        lines.append("")
    return "\n".join(lines) + "\n"
