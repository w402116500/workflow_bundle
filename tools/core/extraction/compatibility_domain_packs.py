from __future__ import annotations

from typing import Callable


# Compatibility packs are not ordinary defaults. Callers must keep these behind
# explicit semantic-profile or builtin-domain-pack gates.
LEGACY_ROLE_PATTERNS = [
    "患者",
    "医生",
    "生产方",
    "加工厂",
    "质检机构",
    "物流商",
    "经销商",
    "消费者",
    "监管",
    "manufacturer",
    "processor",
    "inspector",
    "dealer",
    "consumer",
    "logistics",
    "regulator",
    "hospital",
]

LEGACY_PAGE_ROLE_CANDIDATES = [
    "doctor",
    "patient",
    "producer",
    "processor",
    "inspector",
    "logistics",
    "dealer",
    "consumer",
]

LEGACY_ROLE_ALIAS_GROUPS = [
    ("患者", ["患者", "patient"]),
    ("医生", ["医生", "doctor"]),
    ("医院", ["医院", "hospital"]),
    ("生产方", ["生产方", "producer", "manufacturer", "farmer"]),
    ("加工厂", ["加工厂", "processor"]),
    ("质检机构", ["质检机构", "inspector"]),
    ("物流商", ["物流商", "logistics"]),
    ("经销商", ["经销商", "dealer"]),
    ("消费者", ["消费者", "consumer"]),
    ("监管方", ["监管", "regulator"]),
]

ROLE_DOMAIN_ORDERS = {
    "health_record": ["患者", "医生", "管理员"],
    "general_system": [
        "管理员",
        "教师",
        "学生",
        "用户",
        "操作员",
        "审核员",
        "审计员",
        "运营员",
        "客服",
        "市民",
        "申请人",
        "部门负责人",
        "会签人",
    ],
    "traceability": ["管理员", "生产方", "加工厂", "质检机构", "物流商", "经销商", "消费者", "监管方"],
}

ROLE_RESPONSIBILITY_ROWS = {
    "health_record": {
        "患者": ["患者", "核验本人健康档案、确认上链并处理医生访问授权。", "仅可查看本人档案，并决定授权通过、维持或撤销。"],
        "医生": ["医生", "创建健康档案、发起访问申请，并在获权后查看诊疗信息。", "仅能维护本人录入档案，查看明文必须经过患者授权。"],
        "管理员": ["管理员", "负责账户审核、平台配置、运行维护和审计支撑。", "不直接参与患者诊疗内容编辑，只承担平台级治理职责。"],
    },
    "traceability": {
        "管理员": ["管理员", "维护平台用户、组织审核、预警处置与审计分析。", "可执行平台级治理与监管操作，但不替代业务主体填报生产流转数据。"],
        "生产方": ["生产方", "登记生产批次、产地/原料和原始生产信息。", "仅维护本人负责批次的基础生产数据。"],
        "加工厂": ["加工厂", "维护加工、包装、入库等生产流转记录。", "仅能更新授权加工环节的信息，不能改写其他主体的历史记录。"],
        "质检机构": ["质检机构", "录入检测结果并输出批次质量结论。", "仅能维护检测相关数据，不参与生产与销售数据改写。"],
        "物流商": ["物流商", "更新运输节点、交接状态和物流追踪信息。", "仅能维护物流环节状态，不能修改批次源头信息。"],
        "经销商": ["经销商", "维护上架、销售和去向记录，支撑终端查询。", "仅能处理销售环节相关数据，不可修改前序生产记录。"],
        "消费者": ["消费者", "查询产品溯源结果并核验关键信息。", "仅具备查询权限，不参与业务数据写入。"],
        "监管方": ["监管方", "查看全流程记录、审计异常并执行监管决策。", "以监管与核查为主，不直接填报普通业务数据。"],
    },
}


def compatibility_role_matrix_rows(
    domain_key: str,
    roles: list[str],
    *,
    generic_role_row_fn: Callable[[str], list[str]],
    role_domain_orders: dict[str, list[str]] | None = None,
) -> list[list[str]]:
    orders = role_domain_orders or ROLE_DOMAIN_ORDERS
    row_map = ROLE_RESPONSIBILITY_ROWS.get(domain_key, {})
    ordered_roles = [role for role in orders.get(domain_key, []) if role in roles]
    if not row_map:
        ordered_roles = list(roles)

    rows: list[list[str]] = []
    for role in ordered_roles:
        rows.append(list(row_map.get(role, generic_role_row_fn(role))))
    for role in roles:
        if role not in ordered_roles:
            rows.append(generic_role_row_fn(role))
    return rows[:12]

TRACEABILITY_MODULE_MAPPING_SPECS = [
    {
        "label": "用户与权限管理",
        "responsibility": "登录、机构审核、身份绑定与角色治理",
        "frontend_keywords": ["登录", "机构审核", "用户管理", "链上身份"],
        "frontend_fallback": ["登录页", "机构审核页", "用户管理页"],
        "frontend_output": "登录页、个人中心、机构审核页、用户管理页",
        "backend_keywords": ["用户管理与身份认证模块", "后台管理与运维监控模块", "后端权限与校验规划"],
        "backend_fallback": ["认证鉴权", "机构审核", "角色权限治理"],
        "backend_output": "认证中间件、用户服务、管理员服务",
        "table_keywords": ["sys_user", "sys_org", "sys_user_chain_identity"],
        "chain_keywords": ["RegisterOrgRole", "InitLedger"],
        "data_output": "sys_user、sys_org、sys_user_chain_identity",
    },
    {
        "label": "批次与主档管理",
        "responsibility": "品类、产地/原料、批次建档及状态维护",
        "frontend_keywords": ["品类", "产地", "原料", "批次管理", "批次详情"],
        "frontend_fallback": ["品类管理页", "产地原料页", "批次管理页"],
        "frontend_output": "品类管理页、产地原料页、批次管理页",
        "backend_keywords": ["产品档案与业务录入模块", "主档", "批次"],
        "backend_fallback": ["主档管理", "批次服务", "状态维护"],
        "backend_output": "主档服务、批次服务",
        "table_keywords": ["category", "origin", "material", "batch"],
        "chain_keywords": ["CreateBatch", "QueryBatch", "QueryBatchHistory"],
        "data_output": "品类表、产地/原料表、批次表、CreateBatch",
    },
    {
        "label": "生产流转记录管理",
        "responsibility": "生产、加工、质检、仓储、物流和销售记录录入与阶段推进",
        "frontend_keywords": ["生产", "加工", "质检", "仓储", "物流", "销售"],
        "frontend_fallback": ["生产记录页", "加工记录页", "质检报告页", "仓储记录页", "物流记录页", "销售记录页"],
        "frontend_output": "生产页、加工页、质检页、仓储页、物流页、销售页",
        "backend_keywords": ["产品档案与业务录入模块", "链上存证与链码调用模块"],
        "backend_fallback": ["记录服务", "阶段校验", "状态推进"],
        "backend_output": "记录服务、阶段校验服务",
        "table_keywords": [
            "production_record",
            "process_record",
            "inspection_report",
            "storage_record",
            "logistics_record",
            "sale_record",
        ],
        "chain_keywords": [
            "SubmitFarmRecord",
            "SubmitProcessRecord",
            "SubmitInspectionRecord",
            "SubmitStorageRecord",
            "SubmitLogisticsRecord",
            "SubmitSaleRecord",
        ],
        "data_output": "各阶段业务表、SubmitFarmRecord 至 SubmitSaleRecord",
    },
    {
        "label": "溯源码与追溯查询",
        "responsibility": "溯源码绑定、防伪查询与聚合展示",
        "frontend_keywords": ["溯源码", "消费者溯源", "查询结果", "查询入口", "全流程信息展示"],
        "frontend_fallback": ["溯源码管理页", "消费者溯源页", "查询结果展示页"],
        "frontend_output": "溯源码管理页、公开查询页",
        "backend_keywords": ["溯源码生成与防伪模块", "溯源查询与展示聚合模块"],
        "backend_fallback": ["溯源码服务", "聚合查询", "防伪校验"],
        "backend_output": "溯源码服务、聚合查询服务",
        "table_keywords": ["trace_code", "trace_query", "batch"],
        "chain_keywords": ["BindTraceCode", "QueryByTraceCode", "QueryBatchHistory"],
        "data_output": "溯源码表、QueryByTraceCode、QueryBatchHistory",
    },
    {
        "label": "监管预警与审计分析",
        "responsibility": "预警发现、冻结解冻与交易审计",
        "frontend_keywords": ["预警", "冻结", "召回", "区块链状态", "日志"],
        "frontend_fallback": ["预警处理页", "召回分析页", "区块链状态页", "日志统计页"],
        "frontend_output": "管理员工作台、预警页、交易记录页",
        "backend_keywords": ["质检与安全管控模块", "后台管理与运维监控模块"],
        "backend_fallback": ["预警处置", "冻结解冻", "交易审计"],
        "backend_output": "监管服务、交易服务",
        "table_keywords": ["quality_warning", "bc_tx_record", "log_operation", "trace_query"],
        "chain_keywords": ["FreezeBatch", "UnfreezeBatch", "QueryBatchHistory"],
        "data_output": "预警表、交易映射表、FreezeBatch、UnfreezeBatch",
    },
]

TRACEABILITY_SECURITY_SPECS = [
    {
        "risk": "非授权主体录入或查询",
        "manifestation": "非授权生产方创建批次、非质检机构提交质检记录、越权访问页面",
        "mechanism": "JWT 鉴权、角色校验、组织身份校验",
        "table_keywords": ["sys_user", "sys_org", "sys_user_chain_identity"],
        "chain_keywords": ["RegisterOrgRole"],
        "location_output": "前端路由、中间件、业务服务、链码组织校验",
    },
    {
        "risk": "业务顺序被绕过",
        "manifestation": "未完成前置阶段直接提交后续记录",
        "mechanism": "阶段状态校验、链码顺序约束",
        "table_keywords": ["batch"],
        "chain_keywords": [
            "SubmitFarmRecord",
            "SubmitProcessRecord",
            "SubmitInspectionRecord",
            "SubmitStorageRecord",
            "SubmitLogisticsRecord",
            "SubmitSaleRecord",
            "FreezeBatch",
        ],
        "location_output": "批次状态字段、各阶段提交事务",
    },
    {
        "risk": "链下记录被篡改",
        "manifestation": "数据库明细被修改后难以证明原始状态",
        "mechanism": "摘要上链、交易 ID 回写、状态比对",
        "table_keywords": ["bc_tx_record", "batch"],
        "chain_keywords": ["CreateBatch", "QueryBatchHistory"],
        "location_output": "业务表、交易映射表、账本记录",
    },
    {
        "risk": "溯源码伪造或异常复用",
        "manifestation": "假码、重复使用、高频异常查询",
        "mechanism": "一批一码、绑定校验、查询日志记录",
        "table_keywords": ["trace_code", "trace_query"],
        "chain_keywords": ["BindTraceCode", "QueryByTraceCode"],
        "location_output": "溯源码表、查询日志、BindTraceCode",
    },
    {
        "risk": "异常批次持续流转",
        "manifestation": "质检不合格或预警批次继续出库销售",
        "mechanism": "预警识别、冻结解冻、后续提交拦截",
        "table_keywords": ["quality_warning", "batch"],
        "chain_keywords": ["FreezeBatch", "UnfreezeBatch", "SubmitSaleRecord"],
        "location_output": "预警表、批次状态、FreezeBatch、UnfreezeBatch",
    },
]
