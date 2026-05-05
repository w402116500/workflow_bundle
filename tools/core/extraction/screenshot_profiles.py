from __future__ import annotations

from typing import Any


CANONICAL_HEALTH_RECORD_TEST_SCREENSHOT_PROFILES = {
    "01-login-page": {
        "title": "登录页面截图",
        "sections": ["5.2.1 注册与登录实现", "6.2.1 用户与身份管理功能测试", "6.2 功能测试"],
        "selection_score": 98,
        "selection_group": "health-identity-login",
    },
    "02-register-page": {
        "title": "注册页面截图",
        "sections": ["5.2.1 注册与登录实现", "6.2.1 用户与身份管理功能测试", "6.2 功能测试"],
        "selection_score": 96,
        "selection_group": "health-identity-register",
    },
    "03-doctor-profile": {
        "title": "医生个人资料页面截图",
        "sections": ["5.2.2 个人资料与权限控制实现", "6.2.1 用户与身份管理功能测试", "6.2 功能测试"],
        "selection_score": 94,
        "selection_group": "health-identity-profile-doctor",
    },
    "04-change-password-page": {
        "title": "密码修改页面截图",
        "sections": ["5.2.3 医生审核与账号管理实现", "6.2.1 用户与身份管理功能测试", "6.2 功能测试"],
        "selection_score": 92,
        "selection_group": "health-identity-password",
    },
    "05-doctor-record-create-form": {
        "title": "医生新建档案页面截图",
        "sections": ["5.3.1 档案登记与初诊录入实现", "6.2.2 健康档案管理功能测试", "6.2 功能测试"],
        "selection_score": 96,
        "selection_group": "health-record-create-form",
    },
    "06-doctor-record-create-success": {
        "title": "医生新建档案成功页面截图",
        "sections": ["5.3.1 档案登记与初诊录入实现", "6.2.2 健康档案管理功能测试", "6.2 功能测试"],
        "selection_score": 82,
        "selection_group": "health-record-create-form",
    },
    "07-patient-profile": {
        "title": "患者个人资料页面截图",
        "sections": ["5.2.2 个人资料与权限控制实现", "6.2.1 用户与身份管理功能测试", "6.2 功能测试"],
        "selection_score": 88,
        "selection_group": "health-identity-profile-patient",
    },
    "08-patient-pending-list": {
        "title": "患者待确认档案页面截图",
        "sections": ["5.3.2 患者确认与链上存证实现", "6.2.2 健康档案管理功能测试", "6.2 功能测试"],
        "selection_score": 86,
        "selection_group": "health-record-confirm-pending",
    },
    "09-patient-confirm-dialog": {
        "title": "患者确认档案弹窗截图",
        "sections": ["5.3.2 患者确认与链上存证实现", "6.2.2 健康档案管理功能测试", "6.2 功能测试"],
        "selection_score": 94,
        "selection_group": "health-record-confirm-dialog",
    },
    "10-patient-record-list": {
        "title": "患者档案列表与同步状态页面截图",
        "sections": ["5.5.2 查询审计与链下同步实现", "6.2.4 查询与审计追溯功能测试", "6.2 功能测试"],
        "selection_score": 94,
        "selection_group": "health-audit-patient-record-list",
    },
    "11-doctor-record-search": {
        "title": "医生档案检索与授权状态反馈页面截图",
        "sections": ["5.4.2 授权状态校验与反馈实现", "6.2.3 访问授权管理功能测试", "6.2.4 查询与审计追溯功能测试", "6.2 功能测试"],
        "selection_score": 94,
        "selection_group": "health-access-status-search",
    },
    "12-doctor-authorization-list-pending": {
        "title": "医生授权记录待处理页面截图",
        "sections": ["5.4.1 授权与撤销实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 84,
        "selection_group": "health-access-grant-pending-doctor",
    },
    "13-patient-authorization-list-pending": {
        "title": "患者授权处理待处理页面截图",
        "sections": ["5.4.1 授权与撤销实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 86,
        "selection_group": "health-access-grant-pending-patient",
    },
    "14-patient-grant-dialog": {
        "title": "患者通过授权弹窗截图",
        "sections": ["5.4.1 授权与撤销实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 96,
        "selection_group": "health-access-grant-dialog",
    },
    "15-patient-authorization-list-granted": {
        "title": "患者授权处理已授权页面截图",
        "sections": ["5.4.1 授权与撤销实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 82,
        "selection_group": "health-access-grant-patient-granted",
    },
    "16-doctor-authorization-list-granted": {
        "title": "医生授权记录页面截图",
        "sections": ["5.5.1 带权限查询实现", "6.2.4 查询与审计追溯功能测试", "6.2 功能测试"],
        "selection_score": 94,
        "selection_group": "health-audit-doctor-authorization-granted",
    },
    "17-doctor-record-view-granted": {
        "title": "医生查看已授权档案页面截图",
        "sections": ["5.3.3 档案展示与健康数据可视化实现", "5.5.1 带权限查询实现", "6.2.2 健康档案管理功能测试", "6.2.4 查询与审计追溯功能测试", "6.2 功能测试"],
        "selection_score": 92,
        "selection_group": "health-record-view-granted",
    },
    "18-patient-authorization-list-revoked": {
        "title": "患者授权处理已撤销页面截图",
        "sections": ["5.4.1 授权与撤销实现", "5.4.2 授权状态校验与反馈实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 80,
        "selection_group": "health-access-revoked-patient",
    },
    "19-doctor-authorization-list-revoked": {
        "title": "医生授权记录已撤销页面截图",
        "sections": ["5.4.2 授权状态校验与反馈实现", "6.2.3 访问授权管理功能测试", "6.2 功能测试"],
        "selection_score": 86,
        "selection_group": "health-access-status-revoked",
    },
    "20-doctor-record-view-denied": {
        "title": "撤销后医生查看受限页面截图",
        "sections": ["5.4.2 授权状态校验与反馈实现", "5.5.2 查询审计与链下同步实现", "6.2.3 访问授权管理功能测试", "6.2.4 查询与审计追溯功能测试", "6.2 功能测试"],
        "selection_score": 88,
        "selection_group": "health-audit-access-denied",
    },
}


LEGACY_HEALTH_RECORD_TEST_SCREENSHOT_RULES = [
    {
        "contains_any": ["admin-dashboard-and-forbidden-business-route"],
        "profile": {
            "sections": ["5.2.3 用户管理与权限治理实现", "6.2.1 用户与权限管理功能测试", "6.2 功能测试"],
            "selection_score": 24,
            "selection_group": "identity-permission",
            "auto_select": False,
        },
    },
    {
        "startswith": "role-",
        "endswith": "-default",
        "profile": {
            "sections": ["5.2.3 用户管理与权限治理实现", "6.2.1 用户与权限管理功能测试", "6.2 功能测试"],
            "selection_score": 18,
            "selection_group": "identity-permission",
            "auto_select": False,
        },
    },
    {
        "contains_any": ["tea-farmer-default-route-and-menu"],
        "profile": {
            "sections": ["5.2.3 用户管理与权限治理实现", "6.2.1 用户与权限管理功能测试", "6.2 功能测试"],
            "selection_score": 16,
            "selection_group": "identity-permission",
            "auto_select": False,
        },
    },
]


LEGACY_TRACEABILITY_TEST_SCREENSHOT_RULES = [
    {
        "contains_any": ["dealer-default-route-and-batch-trace"],
        "profile": {
            "sections": ["5.5.3 公开追溯查询与结果展示实现", "6.2.4 溯源码与追溯查询功能测试", "6.2 功能测试"],
            "selection_score": 86,
            "selection_group": "trace-success",
        },
    },
    {
        "contains_any": ["public-trace-invalid"],
        "profile": {
            "sections": ["5.5.2 溯源码管理与状态控制实现", "6.2.4 溯源码与追溯查询功能测试", "6.2 功能测试"],
            "selection_score": 90,
            "selection_group": "trace-invalid",
        },
    },
    {
        "contains_any": ["default-route-and-batch-trace"],
        "profile": {
            "sections": ["5.4.3 批次阶段推进与结果展示实现", "6.2.3 生产流转记录管理功能测试", "6.2 功能测试"],
            "selection_score": 20,
            "selection_group": "record-route-trace",
            "auto_select": False,
        },
    },
    {
        "contains_any": ["webapp-fixed-accounts-error"],
        "profile": {
            "selection_score": 10,
            "selection_group": "debug-error",
            "auto_select": False,
        },
    },
]


def legacy_screenshot_rule_matches(stem: str, rule: dict[str, Any]) -> bool:
    contains_any = tuple(rule.get("contains_any", ()) or ())
    if contains_any and not any(token in stem for token in contains_any):
        return False
    startswith = str(rule.get("startswith", "") or "")
    if startswith and not stem.startswith(startswith):
        return False
    endswith = str(rule.get("endswith", "") or "")
    if endswith and not stem.endswith(endswith):
        return False
    return True


def legacy_screenshot_profile_from_rules(stem: str, rules: list[dict[str, Any]]) -> dict[str, Any] | None:
    for rule in rules:
        if legacy_screenshot_rule_matches(stem, rule):
            return dict(rule.get("profile", {}) or {})
    return None


def canonical_health_record_screenshot_profile(stem: str) -> dict[str, Any] | None:
    profile = CANONICAL_HEALTH_RECORD_TEST_SCREENSHOT_PROFILES.get(stem)
    return dict(profile) if profile else None


def legacy_health_record_screenshot_profile(stem: str) -> dict[str, Any] | None:
    return legacy_screenshot_profile_from_rules(stem, LEGACY_HEALTH_RECORD_TEST_SCREENSHOT_RULES)


def legacy_traceability_screenshot_profile(stem: str) -> dict[str, Any] | None:
    return legacy_screenshot_profile_from_rules(stem, LEGACY_TRACEABILITY_TEST_SCREENSHOT_RULES)


def legacy_screenshot_profile(stem: str) -> dict[str, Any] | None:
    health_record_profile = legacy_health_record_screenshot_profile(stem)
    if health_record_profile:
        return health_record_profile
    return legacy_traceability_screenshot_profile(stem)
