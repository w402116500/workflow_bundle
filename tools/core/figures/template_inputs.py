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
    user_items = [{"label": role} for role in roles[:6]] if roles else [{"label": str(payload.get("top_label") or "系统用户").strip() or "系统用户"}]
    frontend_items = [{"label": str(item).strip()} for item in ((payload.get("presentation") or {}).get("items") or []) if str(item).strip()]
    backend_items = [{"label": str(item).strip()} for item in ((payload.get("business") or {}).get("items") or []) if str(item).strip()]
    data_items = [{"label": str(item).strip()} for item in ((payload.get("data") or {}).get("items") or []) if str(item).strip()]
    chain_items = [{"label": str(item).strip()} for item in ((payload.get("chain") or {}).get("items") or []) if str(item).strip()]
    return {
        "diagram_title": f"{str(payload.get('system_name') or config.get('metadata', {}).get('title') or manifest.get('title') or '系统').strip()}总体架构",
        "user_layer_items": user_items,
        "frontend_layer_items": frontend_items,
        "backend_layer_items": backend_items,
        "data_support_layer_items": [*data_items, *chain_items],
    }


def _build_function_structure_input(
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    roles: list[str],
) -> dict[str, Any]:
    system_title = str(config.get("metadata", {}).get("title") or manifest.get("title") or "系统设计与实现").strip()
    modules = project_profile.get("core_modules") or []

    left_labels: list[str] = []
    right_labels: list[str] = []
    for module in modules:
        key = str(module.get("key") or "").strip().lower()
        subfunctions = [str(item.get("label") or "").strip() for item in (module.get("subfunctions") or []) if str(item.get("label") or "").strip()]
        labels = subfunctions or [str(module.get("label") or "").strip()]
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
    right_title = "/".join(roles[1:3]) if len(roles) > 1 else "业务端"
    right_title = right_title or "业务端"

    return {
        "system_title": system_title,
        "left_group_title": left_title,
        "right_group_title": right_title,
        "left_group_modules": [{"label": label} for label in _dedupe_preserve_order(left_labels)[:8]],
        "right_group_modules": [{"label": label} for label in _dedupe_preserve_order(right_labels)[:8]],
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
                "label": nodes[decision_id]["label"],
                "yes_label": yes_label,
                "no_label": no_label,
            }
        )

    return {
        "start_label": nodes[start_id]["label"],
        "main_steps": [{"label": nodes[node_id]["label"]} for node_id in main_step_ids],
        "decision_nodes": decision_nodes,
        "exception_steps": [{"label": nodes[node_id]["label"]} for node_id in exception_step_ids],
        "end_label": nodes[success_sink]["label"],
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
