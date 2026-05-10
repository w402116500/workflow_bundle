from __future__ import annotations

import re
from typing import Any


# Historical health-record/traceability figure payloads. These are compatibility
# data for explicit old-domain workspaces, not generic figure defaults.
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


def traceability_use_case_payload(system_name: str) -> dict[str, Any]:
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


def health_record_use_case_payload(system_name: str) -> dict[str, Any]:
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


def health_record_sequence_payload(chain_platform: str) -> dict[str, Any]:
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


def traceability_sequence_payload(chain_platform: str) -> dict[str, Any]:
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


def health_record_architecture_payload(system_name: str, chain_platform: str) -> dict[str, Any]:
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


def traceability_architecture_payload(system_name: str, chain_platform: str) -> dict[str, Any]:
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
