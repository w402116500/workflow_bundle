from __future__ import annotations

from typing import Any


# Historical Chapter 5 screenshot filename contracts. These are compatibility
# data for old health-record/traceability workspaces, not generic defaults.
CHAPTER5_SCREENSHOT_REGISTRY: dict[str, dict[str, dict[str, Any]]] = {
    "health_record": {
        "health-identity-login": {
            "filename": "ch5-2-1-login-page.png",
            "sections": ["5.2.1 注册与登录实现"],
        },
        "health-identity-register": {
            "filename": "ch5-2-1-register-page.png",
            "sections": [],
        },
        "health-identity-profile-doctor": {
            "filename": "ch5-2-2-doctor-profile.png",
            "sections": ["5.2.2 个人资料与权限控制实现"],
        },
        "health-identity-profile-patient": {
            "filename": "ch5-2-2-patient-profile.png",
            "sections": [],
        },
        "health-identity-password": {
            "filename": "ch5-2-3-password-page.png",
            "sections": ["5.2.3 医生审核与账号管理实现"],
        },
        "health-record-create-form": {
            "filename": "ch5-3-1-record-create-form.png",
            "sections": ["5.3.1 档案登记与初诊录入实现"],
        },
        "health-record-confirm-pending": {
            "filename": "ch5-3-2-patient-pending-list.png",
            "sections": [],
        },
        "health-record-confirm-dialog": {
            "filename": "ch5-3-2-patient-confirm-dialog.png",
            "sections": ["5.3.2 患者确认与链上存证实现"],
        },
        "health-record-view-granted": {
            "filename": "ch5-3-3-doctor-record-view-granted.png",
            "sections": ["5.3.3 档案展示与健康数据可视化实现"],
        },
        "health-access-grant-pending-doctor": {
            "filename": "ch5-4-1-doctor-authorization-pending.png",
            "sections": [],
        },
        "health-access-grant-pending-patient": {
            "filename": "ch5-4-1-patient-authorization-pending.png",
            "sections": [],
        },
        "health-access-grant-dialog": {
            "filename": "ch5-4-1-patient-grant-dialog.png",
            "sections": ["5.4.1 授权与撤销实现"],
        },
        "health-access-grant-patient-granted": {
            "filename": "ch5-4-1-patient-authorization-granted.png",
            "sections": [],
        },
        "health-access-revoked-patient": {
            "filename": "ch5-4-1-patient-authorization-revoked.png",
            "sections": [],
        },
        "health-access-status-search": {
            "filename": "ch5-4-2-doctor-record-search.png",
            "sections": ["5.4.2 授权状态校验与反馈实现"],
        },
        "health-access-status-revoked": {
            "filename": "ch5-4-2-doctor-authorization-revoked.png",
            "sections": [],
        },
        "health-audit-doctor-authorization-granted": {
            "filename": "ch5-5-1-doctor-authorization-granted.png",
            "sections": ["5.5.1 带权限查询实现"],
        },
        "health-audit-patient-record-list": {
            "filename": "ch5-5-2-patient-record-list.png",
            "sections": ["5.5.2 查询审计与链下同步实现"],
        },
        "health-audit-access-denied": {
            "filename": "ch5-5-2-doctor-record-view-denied.png",
            "sections": [],
        },
    },
    "traceability": {
        "identity-registration": {
            "filename": "fig5-4-register-login.png",
            "sections": ["5.2.1 注册登录与会话建立实现"],
        },
        "identity-dashboard": {
            "filename": "fig5-2-admin-dashboard.png",
            "sections": [],
        },
        "identity-permission": {
            "filename": "fig5-2-3-user-permission.png",
            "sections": ["5.2.3 用户管理与权限治理实现"],
        },
        "identity-route-guard": {
            "filename": "fig5-3-forbidden-page.png",
            "sections": [],
        },
        "batch-main-flow": {
            "filename": "fig5-5-batch-management.png",
            "sections": ["5.3.3 批次状态维护与全流程入口实现"],
        },
        "record-process-flow": {
            "filename": "fig5-6-process-records.png",
            "sections": ["5.4.1 生产环节记录录入实现"],
        },
        "record-inspection-flow": {
            "filename": "fig5-7-inspection-report.png",
            "sections": [],
        },
        "record-logistics-flow": {
            "filename": "fig5-8-logistics-records.png",
            "sections": [],
        },
        "record-route-trace": {
            "filename": "fig5-4-3-stage-progress.png",
            "sections": ["5.4.2 仓储物流等流转记录实现"],
        },
        "trace-invalid": {
            "filename": "fig5-5-2-trace-code-control.png",
            "sections": ["5.5.2 溯源码管理与状态控制实现"],
        },
        "trace-success": {
            "filename": "fig5-9-public-trace.png",
            "sections": ["5.5.3 公开追溯查询与结果展示实现"],
        },
    },
}
