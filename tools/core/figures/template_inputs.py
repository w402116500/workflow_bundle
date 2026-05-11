from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from core.figures.payloads import _build_sequence_payload
from core.shared.project_common import read_json, writing_output_paths


def reference_template_input_path(spec, workspace_root: Path) -> Path:
    stem = Path(spec.output_name).stem
    sidecar_dir = workspace_root / "docs" / "images" / "generated_src"
    return sidecar_dir / f"{stem}.reference-template-input.json"


def build_reference_template_input(spec, config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path) -> dict[str, Any] | None:
    record = getattr(spec, "reference_record", None)
    if record is None:
        return None

    project_profile_path = writing_output_paths(config, workspace_root)["project_profile_json"]
    project_profile = read_json(project_profile_path) if project_profile_path.exists() else {}
    roles = [str(item).strip() for item in (project_profile.get("roles") or []) if str(item).strip()]
    domain_key = str((project_profile.get("metadata") or {}).get("domain_key") or "general_system").strip() or "general_system"

    template_input: dict[str, Any] | None = None
    if record.diagram_type == "system_architecture":
        template_input = _build_system_architecture_input(spec, config, manifest, roles)
    elif record.diagram_type == "use_case":
        template_input = _build_use_case_input(spec, config, manifest)
    elif record.diagram_type == "function_structure":
        template_input = _build_function_structure_input(config, manifest, project_profile, roles)
    elif record.diagram_type == "flowchart":
        template_input = _build_flowchart_input(spec)
    elif record.diagram_type == "er_diagram":
        template_input = _build_er_diagram_input(spec, config)
    elif record.diagram_type == "sequence_diagram":
        template_input = _build_sequence_diagram_input(config, manifest, workspace_root, project_profile)

    if template_input is None:
        return None

    return {
        "library_id": record.library_id,
        "diagram_id": record.diagram_id,
        "diagram_type": record.diagram_type,
        "template_level": record.template_level,
        "layout_family": record.layout_family,
        "source_format": record.source_format,
        "formal_export_format": record.formal_export_format,
        "workspace_figure_no": spec.figure_no,
        "workspace_caption": spec.caption,
        "project_title": str(config.get("metadata", {}).get("title") or manifest.get("title") or "").strip(),
        "project_domain_key": domain_key,
        "source_contract": {
            "parameter_fields": [str(item.get("name") or "").strip() for item in record.parameter_fields if str(item.get("name") or "").strip()],
            "repeatable_blocks": [str(item.get("name") or "").strip() for item in record.repeatable_blocks if str(item.get("name") or "").strip()],
        },
        "template_input": template_input,
    }


def _build_system_architecture_input(spec, config: dict[str, Any], manifest: dict[str, Any], roles: list[str]) -> dict[str, Any]:
    payload = json.loads(spec.code or "{}")
    user_items = [{"label": role} for role in roles] if roles else [{"label": str(payload.get("top_label") or "系统用户").strip() or "系统用户"}]
    frontend_items = [{"label": _compact_architecture_label(str(item).strip())} for item in ((payload.get("presentation") or {}).get("items") or []) if str(item).strip()]
    backend_items = [{"label": _compact_architecture_label(str(item).strip())} for item in ((payload.get("business") or {}).get("items") or []) if str(item).strip()]
    data_items = [{"label": _compact_architecture_label(str(item).strip())} for item in ((payload.get("data") or {}).get("items") or []) if str(item).strip()]
    chain_items = [{"label": _compact_architecture_label(str(item).strip())} for item in ((payload.get("chain") or {}).get("items") or []) if str(item).strip()]
    system_name = _diagram_system_name(str(payload.get("system_name") or config.get("metadata", {}).get("title") or manifest.get("title") or "系统").strip())
    return {
        "diagram_title": f"{system_name}总体架构图",
        "user_layer_items": user_items,
        "frontend_layer_items": frontend_items,
        "backend_layer_items": backend_items,
        "data_support_layer_items": [*data_items, *chain_items],
    }


def _build_use_case_input(spec, config: dict[str, Any], manifest: dict[str, Any]) -> dict[str, Any]:
    payload = json.loads(spec.code or "{}")
    system_name = _diagram_system_name(str(payload.get("system_name") or config.get("metadata", {}).get("title") or manifest.get("title") or "系统").strip())
    left_clusters = list(payload.get("left_clusters") or [])
    right_clusters = list(payload.get("right_clusters") or [])
    preferred_cluster = left_clusters[0] if left_clusters else (right_clusters[0] if right_clusters else {})
    actor_label = str((preferred_cluster or {}).get("actor") or "用户").strip() or "用户"
    raw_use_cases = [str((node or {}).get("label") or "").strip() for node in ((preferred_cluster or {}).get("use_cases") or [])]
    use_cases = [_compact_use_case_label(label) for label in raw_use_cases if str(label).strip()]
    use_cases = _dedupe_preserve_order([label for label in use_cases if label])[:5]
    if not use_cases:
        use_cases = ["注册登录", "业务处理", "结果查询", "信息维护", "个人中心"]
    floating_nodes = list(payload.get("floating_use_cases") or [])
    auxiliary_use_cases = _build_use_case_auxiliaries(actor_label, use_cases, floating_nodes)
    relation_lookup = {
        "include": "include",
        "extend": "extend",
    }
    main_id_by_label = {label: node_id for label, node_id in zip(use_cases, [f"node_{idx}" for idx in range(1, len(use_cases) + 1)])}
    use_case_nodes = [{"id": f"node_{idx}", "label": label} for idx, label in enumerate(use_cases, start=1)]
    aux_nodes = []
    relations = []
    for idx, item in enumerate(auxiliary_use_cases, start=1):
        aux_id = f"aux_{idx}"
        aux_label = str(item.get("label") or "").strip()
        relation_type = str(item.get("relation_type") or "").strip().lower()
        target_label = str(item.get("target_main_use_case") or "").strip()
        if not aux_label or not target_label or target_label not in main_id_by_label:
            continue
        aux_nodes.append({"id": aux_id, "label": aux_label})
        if relation_type in relation_lookup:
            if relation_type == "include":
                relations.append({"type": "include", "from": main_id_by_label[target_label], "to": aux_id})
            else:
                relations.append({"type": "extend", "from": aux_id, "to": main_id_by_label[target_label]})
    return {
        "chart_title": f"{system_name}用例图",
        "system_name": system_name,
        "left_clusters": [
            {
                "actor": actor_label,
                "use_cases": use_case_nodes,
            }
        ],
        "right_clusters": [],
        "floating_use_cases": [
            {
                "id": node["id"],
                "label": node["label"],
                "anchor": main_id_by_label.get(str(auxiliary_use_cases[idx].get("target_main_use_case") or "").strip(), ""),
                "placement": "right",
                "distance": 420,
                "dy": (idx * 6) if idx % 2 else -(idx * 6),
            }
            for idx, node in enumerate(aux_nodes)
            if idx < len(auxiliary_use_cases)
        ],
        "relations": relations,
    }


def _build_use_case_auxiliaries(actor_label: str, main_use_cases: list[str], floating_nodes: list[dict[str, Any]]) -> list[dict[str, str]]:
    if floating_nodes:
        items: list[dict[str, str]] = []
        for node in floating_nodes[:6]:
            label = _compact_use_case_label(str((node or {}).get("label") or "").strip())
            anchor = str((node or {}).get("anchor") or "").strip()
            target = ""
            if anchor:
                target = next((main for main in main_use_cases if anchor.endswith(_slug(main)) or main in anchor), "")
            if not target:
                target = main_use_cases[min(len(items), len(main_use_cases) - 1)] if main_use_cases else ""
            relation_type = "extend"
            items.append({"label": label, "relation_type": relation_type, "target_main_use_case": target})
        return items

    if "管理员" in actor_label:
        defaults = [
            ("密码找回", "extend", "登录注销"),
            ("状态维护", "include", "人员管理"),
            ("权限分配", "extend", "人员管理"),
            ("账单审核", "include", "账单管理"),
            ("数据统计", "include", "账单管理"),
            ("发布公告", "include", "分类管理"),
        ]
    else:
        defaults = [
            ("密码找回", "extend", main_use_cases[0] if main_use_cases else "注册登录"),
            ("关键词查询", "extend", main_use_cases[1] if len(main_use_cases) > 1 else (main_use_cases[0] if main_use_cases else "业务处理")),
            ("状态查看", "include", main_use_cases[2] if len(main_use_cases) > 2 else (main_use_cases[1] if len(main_use_cases) > 1 else "结果查询")),
        ]
    result: list[dict[str, str]] = []
    for label, relation_type, target in defaults:
        if target in main_use_cases:
            result.append({"label": label, "relation_type": relation_type, "target_main_use_case": target})
    return result[:6]


def _build_function_structure_input(
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    roles: list[str],
) -> dict[str, Any]:
    system_name = _diagram_system_name(str(config.get("metadata", {}).get("title") or manifest.get("title") or "系统").strip())
    system_title = f"{system_name}的设计与实现"
    modules = project_profile.get("core_modules") or []

    left_labels: list[str] = []
    right_labels: list[str] = []
    for module in modules:
        key = str(module.get("key") or "").strip().lower()
        labels = _preferred_function_modules_for_key(key)
        if not labels:
            subfunctions = [str(item.get("label") or "").strip() for item in (module.get("subfunctions") or []) if str(item.get("label") or "").strip()]
            labels = [_compact_function_label(label) for label in (subfunctions or [str(module.get("label") or "").strip()])]
        if key in {"identity", "security"}:
            left_labels.extend(labels)
        else:
            right_labels.extend(labels)

    all_labels = [label for label in [*left_labels, *right_labels] if label]
    if not left_labels or not right_labels:
        midpoint = max(1, len(all_labels) // 2) if all_labels else 1
        left_labels = all_labels[:midpoint]
        right_labels = all_labels[midpoint:]
    if not left_labels:
        left_labels = ["登录与权限管理"]
    if not right_labels:
        right_labels = ["核心业务处理"]

    left_title = "管理员" if "管理员" in roles else (roles[0] if roles else "管理端")
    if len(roles) > 1:
        right_title = "/".join(roles[1:3]) or "用户"
    elif left_title == "管理员":
        right_title = "用户"
    else:
        right_title = "业务功能"

    return {
        "system_title": system_title,
        "left_group_title": left_title,
        "right_group_title": right_title,
        "left_group_modules": [{"label": label} for label in _dedupe_preserve_order(left_labels)],
        "right_group_modules": [{"label": label} for label in _dedupe_preserve_order(right_labels)],
    }


def _build_flowchart_input(spec) -> dict[str, Any]:
    nodes, node_order, outgoing_edges = _parse_dot(spec.code or "")
    if not node_order:
        return {
            "start_label": "开始",
            "main_steps": [{"label": "核心业务处理"}],
            "decision_nodes": [{"label": "条件是否满足", "yes_label": "是", "no_label": "否"}],
            "exception_steps": [{"label": "提示处理失败"}],
            "end_label": "结束",
        }

    variant = _flowchart_variant(spec)
    start_id = next((node_id for node_id in node_order if nodes[node_id]["shape"] == "oval"), node_order[0])
    decision_ids = [node_id for node_id in node_order if nodes[node_id]["shape"] == "diamond"]
    negative_targets: list[str] = []
    for decision_id in decision_ids:
        for _, dst, label in outgoing_edges.get(decision_id, []):
            if _is_negative_branch(label):
                negative_targets.append(dst)
    sinks = [node_id for node_id in node_order if not outgoing_edges.get(node_id)]
    success_sink = next((node_id for node_id in sinks if node_id not in negative_targets), sinks[-1] if sinks else node_order[-1])

    main_step_ids: list[str] = []
    for node_id in node_order:
        if node_id in {start_id, success_sink}:
            continue
        if node_id in decision_ids or node_id in negative_targets:
            continue
        if nodes[node_id]["shape"] != "box":
            continue
        main_step_ids.append(node_id)

    exception_step_ids: list[str] = []
    for node_id in node_order:
        if node_id in negative_targets and node_id not in exception_step_ids and node_id != success_sink:
            exception_step_ids.append(node_id)

    decision_nodes: list[dict[str, str]] = []
    for decision_id in decision_ids:
        labels = [label for _, _, label in outgoing_edges.get(decision_id, []) if label]
        yes_label = next((label for label in labels if _is_positive_branch(label)), "是")
        no_label = next((label for label in labels if _is_negative_branch(label)), "否")
        decision_nodes.append(
            {
                "label": _compact_flowchart_label(nodes[decision_id]["label"]),
                "yes_label": yes_label,
                "no_label": no_label,
            }
        )

    if len(decision_nodes) < 2:
        decision_nodes.append({"label": _flowchart_secondary_decision_label(variant), "yes_label": "是", "no_label": "否"})

    semantic_steps: list[str] = []
    start_label_raw = _compact_flowchart_label(nodes[start_id]["label"])
    if start_label_raw and start_label_raw not in {"开始", "启动"}:
        semantic_steps.append(start_label_raw)
    semantic_steps.extend(_compact_flowchart_label(nodes[node_id]["label"]) for node_id in main_step_ids[:3])
    semantic_steps = [label for label in semantic_steps if label]

    browse_label = semantic_steps[0] if len(semantic_steps) > 0 else _flowchart_default_browse_label(variant)
    form_label = semantic_steps[1] if len(semantic_steps) > 1 else _flowchart_default_form_label(variant)
    pay_label = semantic_steps[2] if len(semantic_steps) > 2 else _flowchart_default_pay_label(variant)
    update_label = semantic_steps[3] if len(semantic_steps) > 3 else _flowchart_default_update_label(variant)
    exception_label = _compact_flowchart_label(nodes[exception_step_ids[0]]["label"]) if exception_step_ids else _flowchart_default_exception_label(variant)

    slot_labels = _build_flowchart_slot_labels(
        variant,
        browse_label=browse_label,
        check_label=decision_nodes[0]["label"] if decision_nodes else "条件是否满足",
        form_label=form_label,
        submit_label=decision_nodes[1]["label"] if len(decision_nodes) > 1 else _flowchart_secondary_decision_label(variant),
        pay_label=pay_label,
        update_label=update_label,
        fail_label=exception_label,
        end_label=_flowchart_end_label(variant, _compact_flowchart_label(nodes[success_sink]["label"])),
    )

    return {
        "variant": variant,
        "start_label": "开始",
        "main_steps": [
            {"label": browse_label},
            {"label": form_label},
            {"label": pay_label},
            {"label": update_label},
        ],
        "decision_nodes": decision_nodes[:2],
        "exception_steps": [{"label": exception_label}],
        "end_label": slot_labels["end"],
        "slot_labels": slot_labels,
    }


def _build_er_diagram_input(spec, config: dict[str, Any]) -> dict[str, Any]:
    dsl = str(spec.code or "").strip()
    entity_lines: list[str] = []
    relationship_lines: list[str] = []
    for line in dsl.splitlines():
        clean = line.strip()
        if not clean:
            continue
        if "---" in clean and "<" in clean and ">" in clean:
            relationship_lines.append(clean)
        elif "(" in clean and clean.endswith(")"):
            entity_lines.append(clean)

    entities: list[dict[str, Any]] = []
    for line in entity_lines:
        match = re.match(r"^(?P<name>[^(\s]+)\((?P<attrs>.*)\)$", line)
        if not match:
            continue
        attrs = []
        for raw_attr in [part.strip() for part in match.group("attrs").split(",")]:
            if not raw_attr:
                continue
            is_primary = raw_attr.startswith("_") and raw_attr.endswith("_") and len(raw_attr) > 2
            attrs.append(
                {
                    "name": raw_attr.strip("_"),
                    "is_primary_key": is_primary,
                }
            )
        entities.append({"name": match.group("name").strip(), "attributes": attrs})

    relationships: list[dict[str, Any]] = []
    rel_pattern = re.compile(
        r"^(?P<from>\S+)\s+---\s+(?P<from_card>[^-<>\s]+)\s+---\s+<\s*(?P<name>[^>]+?)\s*>\s+---\s+(?P<to_card>[^-<>\s]+)\s+---\s+(?P<to>\S+)$"
    )
    for line in relationship_lines:
        match = rel_pattern.match(line)
        if not match:
            continue
        relationships.append(
            {
                "name": match.group("name").strip(),
                "from_entity": match.group("from").strip(),
                "to_entity": match.group("to").strip(),
                "from_cardinality": match.group("from_card").strip(),
                "to_cardinality": match.group("to_card").strip(),
            }
        )

    return {
        "diagram_title": spec.caption.replace("图4.2 ", "").strip() or str(config.get("metadata", {}).get("title") or "系统 E-R 图"),
        "entities": entities,
        "relationships": relationships,
        "render_options": dict(getattr(spec, "render_options", {}) or {}),
    }


def _build_sequence_diagram_input(
    config: dict[str, Any],
    manifest: dict[str, Any],
    workspace_root: Path,
    project_profile: dict[str, Any],
) -> dict[str, Any]:
    return _build_sequence_payload(config, manifest, workspace_root, project_profile)


def _parse_dot(dot_text: str) -> tuple[dict[str, dict[str, str]], list[str], dict[str, list[tuple[str, str, str]]]]:
    nodes: dict[str, dict[str, str]] = {}
    node_order: list[str] = []
    outgoing_edges: dict[str, list[tuple[str, str, str]]] = {}
    node_pattern = re.compile(r'^\s*(?P<id>[A-Za-z0-9_]+)\s+\[label="(?P<label>(?:[^"\\\\]|\\\\.)*)",\s*shape=(?P<shape>[A-Za-z0-9_]+)\];\s*$')
    edge_pattern = re.compile(r'^\s*(?P<src>[A-Za-z0-9_]+)\s*->\s*(?P<dst>[A-Za-z0-9_]+)(?:\s*\[label="(?P<label>(?:[^"\\\\]|\\\\.)*)"\])?;\s*$')

    for line in dot_text.splitlines():
        node_match = node_pattern.match(line)
        if node_match:
            node_id = node_match.group("id")
            nodes[node_id] = {
                "label": _unescape_dot_string(node_match.group("label")),
                "shape": node_match.group("shape").strip().lower(),
            }
            node_order.append(node_id)
            continue
        edge_match = edge_pattern.match(line)
        if edge_match:
            src = edge_match.group("src")
            dst = edge_match.group("dst")
            label = _unescape_dot_string(edge_match.group("label") or "")
            outgoing_edges.setdefault(src, []).append((src, dst, label))

    return nodes, node_order, outgoing_edges


def _is_negative_branch(label: str) -> bool:
    lowered = str(label or "").strip().lower()
    return lowered in {"否", "no", "false", "失败", "无"}


def _is_positive_branch(label: str) -> bool:
    lowered = str(label or "").strip().lower()
    return lowered in {"是", "yes", "true", "成功", "有"}


def _unescape_dot_string(value: str) -> str:
    return str(value or "").replace('\\"', '"').replace("\\\\", "\\")


def _dedupe_preserve_order(values: list[str]) -> list[str]:
    result: list[str] = []
    for value in values:
        normalized = str(value or "").strip()
        if normalized and normalized not in result:
            result.append(normalized)
    return result


def _diagram_system_name(text: str) -> str:
    value = str(text or "").strip()
    value = re.sub(r"^基于.+?的", "", value).strip()
    value = re.sub(r"(的)?设计与实现$", "", value).strip()
    return value or "系统"


def _compact_architecture_label(label: str) -> str:
    text = str(label or "").strip()
    replacements = {
        "vue": "Vue",
        "spring-boot": "Spring Boot",
        "mysql": "MySQL",
        "业务页面交互": "页面交互",
        "权限判断与业务编排": "业务编排",
        "日志与状态回写": "日志回写",
        "主业务数据": "业务数据",
        "审计与交易日志": "审计日志",
    }
    lowered = text.lower()
    if lowered in replacements:
        return replacements[lowered]
    return replacements.get(text, text)


def _compact_use_case_label(label: str) -> str:
    text = str(label or "").strip()
    replacements = {
        "注册登录": "注册登录",
        "登录注销": "登录注销",
        "账单管理": "账单管理",
        "人员管理": "人员管理",
        "供应商管理": "供应商管理",
        "分类管理": "分类管理",
        "业务处理": "业务处理",
        "结果查询": "结果查询",
        "信息维护": "信息维护",
        "个人中心": "个人中心",
        "查询统计": "查询统计",
        "权限管理": "权限管理",
    }
    if text in replacements:
        return replacements[text]
    text = re.sub(r"(实现|功能)$", "", text).strip()
    text = text.replace("与", "").replace("和", "")
    if len(text) > 6 and "管理" in text:
        text = text.replace("管理", "")
    return text[:8] or "业务处理"


def _preferred_function_modules_for_key(key: str) -> list[str]:
    mapping = {
        "identity": ["登录认证", "角色权限"],
        "security": ["访问控制", "审计保障"],
        "service": ["业务受理", "状态流转"],
        "content": ["主数据维护", "内容发布"],
        "query": ["检索展示", "统计反馈"],
    }
    return list(mapping.get(str(key or "").strip().lower(), []))


def _compact_function_label(label: str) -> str:
    text = str(label or "").strip()
    replacements = {
        "账号接入与登录实现": "登录认证",
        "角色权限与状态管理实现": "角色权限",
        "访问控制与授权校验实现": "访问控制",
        "审计留痕与运行保障实现": "审计保障",
        "主数据建档与维护实现": "主数据维护",
        "内容发布与状态维护实现": "内容发布",
        "条件检索与详情展示实现": "检索展示",
        "统计分析与结果反馈实现": "统计反馈",
        "业务受理与信息录入实现": "业务受理",
        "处理调度与状态流转实现": "状态流转",
    }
    if text in replacements:
        return replacements[text]
    text = re.sub(r"实现$", "", text).strip()
    text = text.replace("与", "").replace("和", "")
    return text[:8] or "系统功能"


def _compact_flowchart_label(label: str) -> str:
    text = str(label or "").strip()
    replacements = {
        "用户登录并进入业务页面": "进入业务页面",
        "录入或创建核心业务数据": "录入业务数据",
        "校验字段与业务约束": "校验业务约束",
        "保存主业务数据": "保存业务数据",
        "提示修正后重新提交": "提示重新提交",
        "返回处理结果": "返回处理结果",
        "用户发起业务操作": "发起业务操作",
        "校验登录状态与角色权限": "校验角色权限",
        "是否具备访问权限": "是否具备权限",
        "返回越权提示并记录日志": "提示越权",
        "执行业务处理或状态更新": "处理业务状态",
        "回写操作结果": "回写处理结果",
        "用户发起查询或结果查看": "发起结果查看",
        "聚合主数据与处理状态": "聚合处理状态",
        "生成结果反馈信息": "生成结果反馈",
        "写入审计日志": "写入审计日志",
        "返回页面展示结果": "返回展示结果",
    }
    if text in replacements:
        return replacements[text]
    text = re.sub(r"^(用户|系统)", "", text).strip()
    text = text.replace("与", "").replace("和", "")
    text = re.sub(r"(信息|数据|页面)$", "", text).strip() if len(text) > 8 else text
    return text[:8] or "业务处理"


def _flowchart_variant(spec) -> str:
    stem = Path(str(getattr(spec, "output_name", "") or "")).stem
    if "access-flow" in stem:
        return "access"
    if "feedback-flow" in stem:
        return "feedback"
    return "core"


def _flowchart_default_browse_label(variant: str) -> str:
    return {
        "access": "发起业务操作",
        "feedback": "发起结果查看",
        "core": "进入业务页面",
    }.get(variant, "进入业务页面")


def _flowchart_default_form_label(variant: str) -> str:
    return {
        "access": "校验角色权限",
        "feedback": "聚合处理状态",
        "core": "录入业务数据",
    }.get(variant, "录入业务数据")


def _flowchart_default_pay_label(variant: str) -> str:
    return {
        "access": "处理业务状态",
        "feedback": "生成结果反馈",
        "core": "完成处理",
    }.get(variant, "完成处理")


def _flowchart_default_update_label(variant: str) -> str:
    return {
        "access": "回写处理结果",
        "feedback": "写入审计日志",
        "core": "更新业务状态",
    }.get(variant, "更新业务状态")


def _flowchart_default_exception_label(variant: str) -> str:
    return {
        "access": "提示越权",
        "feedback": "提示重新查看",
        "core": "提示重新提交",
    }.get(variant, "提示重新提交")


def _flowchart_secondary_decision_label(variant: str) -> str:
    return {
        "access": "是否处理成功",
        "feedback": "是否反馈成功",
        "core": "是否处理成功",
    }.get(variant, "是否处理成功")


def _flowchart_end_label(variant: str, sink_label: str) -> str:
    if "结束" in sink_label:
        return sink_label
    if variant == "feedback":
        return "返回结果"
    if variant == "access":
        return "处理结束"
    return "业务结束"


def _build_flowchart_slot_labels(
    variant: str,
    *,
    browse_label: str,
    check_label: str,
    form_label: str,
    submit_label: str,
    pay_label: str,
    update_label: str,
    fail_label: str,
    end_label: str,
) -> dict[str, str]:
    if variant == "access":
        return {
            "browse": browse_label,
            "check": check_label,
            "form": form_label,
            "check_submit": submit_label,
            "pay": pay_label,
            "update": update_label,
            "fail": fail_label,
            "end": end_label,
        }
    if variant == "feedback":
        return {
            "browse": browse_label,
            "check": "",
            "form": form_label,
            "check_submit": submit_label,
            "pay": pay_label,
            "update": update_label,
            "fail": fail_label,
            "end": end_label,
        }
    return {
        "browse": browse_label,
        "check": check_label,
        "form": form_label,
        "check_submit": submit_label,
        "pay": pay_label,
        "update": update_label,
        "fail": fail_label,
        "end": end_label,
    }
