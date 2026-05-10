from __future__ import annotations

from typing import Any


# Historical writing/chapter module contracts. These packs are only for
# explicit health-record/traceability compatibility profiles, not generic
# workspace defaults.
LEGACY_DOMAIN_TOKEN_GROUPS = {
    "traceability": ["traceability", "trace", "supply chain", "logistics", "溯源", "物流", "供应链", "二维码"],
    "health_record": ["health", "ehr", "medical", "健康档案", "病历", "医疗", "诊疗", "患者", "医生"],
}

LEGACY_ROLE_ALIAS_PAIRS = [
    ("患者", "患者"),
    ("patient", "患者"),
    ("医生", "医生"),
    ("doctor", "医生"),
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
]

CHAPTER5_LEGACY_MODULE_SCORE_RULES = [
    (["tracecode", "qrcode", "二维码", "trace", "溯源", "追溯"], 140),
    (["record", "flow", "stage", "流程", "记录", "流转", "档案"], 60),
    (["batch", "origin", "material", "main", "主档", "批次", "产地", "原料"], 40),
    (["warning", "regulator", "freeze", "监管", "预警"], 20),
]

HEALTH_RECORD_MODULE_SPECS: list[dict[str, Any]] = [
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

TRACEABILITY_MODULE_SPECS: list[dict[str, Any]] = [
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


def default_core_flows(domain_key: str) -> list[str] | None:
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
    return None


def chapter5_screenshot_requirements(module_keys: set[str]) -> list[dict[str, Any]] | None:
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
    return None


def health_record_required_assets() -> dict[str, list[dict[str, Any]]]:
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
    return _required_assets_from_parts(design_figures, design_tables, chapter6_tables)


def traceability_required_assets() -> dict[str, list[dict[str, Any]]]:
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
    return _required_assets_from_parts(design_figures, design_tables, chapter6_tables)


def _required_assets_from_parts(
    design_figures: list[dict[str, Any]],
    design_tables: list[dict[str, Any]],
    chapter6_tables: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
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
