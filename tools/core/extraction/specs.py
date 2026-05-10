from __future__ import annotations

from core.extraction.compatibility_domain_packs import (
    LEGACY_PAGE_ROLE_CANDIDATES,
    LEGACY_ROLE_ALIAS_GROUPS,
    LEGACY_ROLE_PATTERNS,
)

GENERAL_ROLE_PATTERNS = [
    "管理员",
    "用户",
    "教师",
    "学生",
    "操作员",
    "审核员",
    "审计员",
    "运营员",
    "客服",
    "市民",
    "申请人",
    "部门负责人",
    "会签人",
    "admin",
    "teacher",
    "student",
    "operator",
    "reviewer",
    "auditor",
    "operations",
    "customer service",
    "support",
    "citizen",
    "applicant",
    "department manager",
    "department head",
    "countersigner",
    "co-signer",
]

ROLE_PATTERNS = GENERAL_ROLE_PATTERNS + LEGACY_ROLE_PATTERNS

GENERAL_PAGE_ROLE_CANDIDATES = [
    "admin",
    "operator",
    "reviewer",
    "auditor",
    "operations",
    "support",
    "citizen",
    "applicant",
]

GENERAL_ROLE_ALIAS_GROUPS = [
    ("管理员", ["管理员", "admin"]),
    ("用户", ["用户", "user"]),
    ("教师", ["教师", "teacher"]),
    ("学生", ["学生", "student"]),
    ("操作员", ["操作员", "operator"]),
    ("审核员", ["审核员", "reviewer"]),
    ("审计员", ["审计员", "auditor"]),
    ("运营员", ["运营员", "运营端", "运营人员", "operations", "operator"]),
    ("客服", ["客服", "客服端", "customer service", "support"]),
    ("市民", ["市民", "市民端", "citizen", "public user"]),
    ("申请人", ["申请人", "申请端", "applicant"]),
    ("部门负责人", ["部门负责人", "部门主管", "department manager", "department head"]),
    ("会签人", ["会签人", "会签", "countersigner", "co-signer"]),
]

ROLE_ALIAS_GROUPS = GENERAL_ROLE_ALIAS_GROUPS + LEGACY_ROLE_ALIAS_GROUPS


def role_patterns(*, include_legacy: bool = False) -> list[str]:
    return GENERAL_ROLE_PATTERNS + (LEGACY_ROLE_PATTERNS if include_legacy else [])


def role_alias_groups(*, include_legacy: bool = False) -> list[tuple[str, list[str]]]:
    return GENERAL_ROLE_ALIAS_GROUPS + (LEGACY_ROLE_ALIAS_GROUPS if include_legacy else [])


def page_role_candidates(*, include_legacy: bool = False) -> list[str]:
    return GENERAL_PAGE_ROLE_CANDIDATES + (LEGACY_PAGE_ROLE_CANDIDATES if include_legacy else [])

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".svg"}

PRIORITY_DOC_FILENAME_RULES = [
    "总体项目文档",
    "功能模块规划文档",
    "后端功能规划文档",
    "前端实现规划文档",
    "数据库设计文档",
    "链码设计文档",
    "后端接口设计文档",
    "前端接口类型定义文档",
    "任务书",
]

SUPPORTING_DOC_KEYWORDS = [
    "测试文档",
    "test_report",
    "test-report",
    "启动脚本说明",
    "部署说明",
]

NON_TEST_ARTIFACT_DOC_KEYWORDS = [
    "总体项目文档",
    "任务书",
    "规划文档",
    "设计文档",
    "接口设计文档",
    "接口类型定义文档",
    "数据库设计文档",
    "链码设计文档",
    "README",
    "readme",
    "部署说明",
    "启动脚本说明",
]

STRONG_TEST_DOC_CONTENT_MARKERS = [
    "## verified scenarios",
    "## key results",
    "## environment",
    "## 功能测试",
    "## 非功能测试",
    "## 验收",
    "## 测试环境",
    "验收记录表",
    "测试用例",
    "测试结果",
    "测试步骤",
    "测试模块",
    "回归测试",
]

WEAK_TEST_DOC_CONTENT_MARKERS = [
    "assert",
    "通过",
    "失败",
    "截图",
    "用例编号",
]

DATABASE_FIELD_TABLE_PRIORITY = [
    "sys_org",
    "sys_user",
    "batch",
    "production_record",
    "inspection_report",
    "trace_code",
    "bc_tx_record",
    "log_trace_query",
    "sys_user_chain_identity",
    "process_record",
    "storage_record",
    "logistics_record",
    "sale_record",
    "sys_dict_type",
    "sys_dict_item",
    "sys_system_param",
]
