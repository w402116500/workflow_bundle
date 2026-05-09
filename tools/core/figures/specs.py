from __future__ import annotations

from pathlib import Path
from typing import Any

from core.shared.project_common import material_output_paths, read_json, read_text_safe


def _figure_no_slug(figure_no: str) -> str:
    import re

    return re.sub(r"[^0-9A-Za-z]+", "-", str(figure_no)).strip("-").lower() or "figure"


def _resolve_workspace_path(workspace_root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    return candidate.resolve() if candidate.is_absolute() else (workspace_root / candidate).resolve()


def _default_er_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-er-diagram.png"


def _default_plantuml_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-plantuml.png"


def _default_static_output_name(figure_no: str) -> str:
    return f"generated/fig{_figure_no_slug(figure_no)}-static.png"


ER_EXACT_LABELS = {
    "accommodation_order": "住宿申请",
    "apply_change": "调宿申请",
    "assing_bed": "宿舍分配",
    "assign_bed": "宿舍分配",
    "book": "图书",
    "book_catalog": "图书目录",
    "borrow": "借阅",
    "borrow_audit_log": "借阅审计",
    "borrow_order": "借阅记录",
    "workflow_template": "流程模板",
    "approval_order": "审批订单",
    "approval_node_record": "审批节点记录",
    "approval_feedback_log": "审批反馈日志",
    "work_order": "工单",
    "part_replacement": "配件更换",
    "monitor_record": "监测记录",
    "build": "楼栋",
    "class": "班级",
    "college": "学院",
    "dorm_room": "宿舍",
    "dormitory_feedback_log": "宿舍反馈",
    "dormitory_room": "宿舍",
    "feedback": "反馈",
    "inventory": "库存",
    "into": "入住",
    "leave": "离校",
    "major": "专业",
    "major_list": "专业列表",
    "menu": "菜单",
    "notice": "公告",
    "order_item": "订单项",
    "payment": "支付",
    "product": "商品",
    "reader": "读者",
    "repair": "报修",
    "repair_work_order": "报修工单",
    "reservation": "预约",
    "role": "角色",
    "school_major": "专业",
    "storey": "楼层",
    "student": "学生",
    "stu_bed": "床位",
    "teacher": "教师",
    "user": "用户",
}
ER_TOKEN_LABELS = {
    "access": "访问",
    "account": "账号",
    "address": "地址",
    "admin": "管理员",
    "alert": "告警",
    "amount": "金额",
    "applicant": "申请人",
    "approval": "审批",
    "assign": "分配",
    "assing": "分配",
    "audit": "审计",
    "avatar": "头像",
    "batch": "批次",
    "bed": "床位",
    "book": "图书",
    "borrow": "借阅",
    "borrower": "借阅人",
    "build": "楼栋",
    "catalog": "目录",
    "category": "分类",
    "change": "变更",
    "class": "班级",
    "classes": "班级",
    "code": "编码",
    "college": "学院",
    "comment": "评论",
    "config": "配置",
    "content": "内容",
    "count": "数量",
    "create": "创建",
    "created": "创建",
    "creator": "创建人",
    "data": "数据",
    "date": "日期",
    "department": "部门",
    "dept": "部门",
    "description": "描述",
    "detail": "明细",
    "device": "设备",
    "dorm": "宿舍",
    "email": "邮箱",
    "feedback": "反馈",
    "file": "文件",
    "flow": "流程",
    "goods": "商品",
    "group": "分组",
    "id": "ID",
    "image": "图片",
    "info": "信息",
    "inventory": "库存",
    "into": "入住",
    "item": "条目",
    "leave": "离校",
    "level": "级别",
    "log": "日志",
    "major": "专业",
    "message": "消息",
    "menu": "菜单",
    "mobile": "手机号",
    "monitor": "监测",
    "name": "名称",
    "node": "节点",
    "no": "编号",
    "notice": "公告",
    "number": "数量",
    "operator": "操作人",
    "order": "订单",
    "parent": "父级",
    "password": "密码",
    "payment": "支付",
    "permission": "权限",
    "phone": "手机号",
    "price": "价格",
    "product": "商品",
    "publish": "发布",
    "publisher": "发布者",
    "path": "路径",
    "quantity": "数量",
    "reader": "读者",
    "record": "记录",
    "remark": "备注",
    "reason": "原因",
    "replacement": "更换",
    "repair": "报修",
    "role": "角色",
    "room": "宿舍",
    "score": "评分",
    "school": "学校",
    "setting": "设置",
    "sex": "性别",
    "sort": "排序",
    "source": "来源",
    "status": "状态",
    "storey": "楼层",
    "story": "楼层",
    "student": "学生",
    "teacher": "教师",
    "system": "系统",
    "target": "目标",
    "template": "模板",
    "time": "时间",
    "title": "标题",
    "total": "总数",
    "type": "类型",
    "update": "更新",
    "updated": "更新",
    "user": "用户",
    "workflow": "流程",
}


def _contains_cjk(text: str) -> bool:
    import re

    return bool(re.search(r"[\u4e00-\u9fff]", str(text or "")))


def _extract_sql_comment(text: str) -> str:
    import re

    match = re.search(r"COMMENT\s*=\s*'([^']+)'", text, flags=re.IGNORECASE)
    if not match:
        match = re.search(r'COMMENT\s*=\s*"([^"]+)"', text, flags=re.IGNORECASE)
    if not match:
        match = re.search(r"COMMENT\s+'([^']+)'", text, flags=re.IGNORECASE)
    if not match:
        match = re.search(r'COMMENT\s+"([^"]+)"', text, flags=re.IGNORECASE)
    return str(match.group(1)).strip() if match else ""


def _compact_chinese_label(text: str) -> str:
    import re

    label = str(text or "").strip()
    label = re.sub(r"[`\"'（）()【】\[\]{}]", "", label)
    label = re.sub(r"\s+", "", label)
    label = re.sub(r"(数据表|信息表|记录表|关系表|明细表|表)$", "", label)
    return label


def _identifier_parts(text: str) -> list[str]:
    import re

    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(text or "").strip())
    return [part.lower() for part in re.findall(r"[A-Za-z0-9]+", raw) if part]


def _translate_identifier_label(text: str, fallback: str) -> str:
    raw = str(text or "").strip()
    if not raw:
        return fallback
    if _contains_cjk(raw):
        return _compact_chinese_label(raw) or fallback
    exact = ER_EXACT_LABELS.get(raw.lower())
    if exact:
        return exact
    parts = _identifier_parts(raw)
    labels: list[str] = []
    unknown = False
    for part in parts:
        label = ER_TOKEN_LABELS.get(part)
        if label:
            labels.append(label)
        elif part.isdigit():
            labels.append(part)
        else:
            unknown = True
    if labels and not unknown:
        return "".join(labels)
    return fallback


def _unique_chinese_label(text: str, fallback: str, used: set[str], preferred: str = "") -> str:
    base = _compact_chinese_label(preferred) if preferred and _contains_cjk(preferred) else ""
    if not base:
        base = _translate_identifier_label(text, fallback)
    candidate = base
    index = 2
    while candidate in used:
        candidate = f"{base}{index}"
        index += 1
    used.add(candidate)
    return candidate


def _er_relationship_label(target_label: str, current_label: str) -> str:
    pair = (target_label, current_label)
    domain_relationships = {
        ("角色", "用户"): "授权",
        ("图书", "借阅记录"): "借出",
        ("图书目录", "借阅记录"): "关联图书",
        ("图书", "借阅"): "借出",
        ("读者", "借阅记录"): "发起借阅",
        ("用户", "借阅记录"): "发起借阅",
        ("借阅记录", "借阅审计"): "记录操作",
        ("商品", "订单项"): "包含商品",
        ("订单", "订单项"): "包含明细",
        ("订单", "支付"): "支付",
        ("用户", "订单"): "下单",
        ("座位", "预约"): "被预约",
        ("用户", "预约"): "提交预约",
        ("楼栋", "楼层"): "包含楼层",
        ("楼栋", "宿舍"): "包含宿舍",
        ("楼层", "宿舍"): "设置宿舍",
        ("宿舍", "床位"): "设置床位",
        ("学生", "床位"): "分配床位",
        ("学生", "调宿申请"): "提交调宿",
        ("宿舍", "住宿申请"): "关联住宿",
        ("宿舍", "调宿申请"): "关联调宿",
        ("学生", "报修"): "提交报修",
        ("宿舍", "报修"): "关联报修",
        ("宿舍", "报修工单"): "关联报修",
        ("宿舍", "宿舍反馈"): "关联反馈",
        ("学生", "入住"): "登记入住",
        ("宿舍", "入住"): "关联入住",
        ("学生", "离校"): "登记离校",
        ("用户", "公告"): "发布",
    }
    if pair in domain_relationships:
        return domain_relationships[pair]
    text = f"{target_label}{current_label}"
    if "用户" in text:
        if any(token in text for token in ("商品", "内容", "模板", "公告")):
            return "发布"
        if any(token in text for token in ("订单", "申请", "工单")):
            return "创建"
    if "订单" in text and any(token in text for token in ("明细", "条目", "项", "节点", "反馈")):
        return "包含"
    if any(token in text for token in ("分类", "类型")):
        return "属于"
    if "模板" in text:
        return "创建"
    if any(token in text for token in ("流程", "审批")):
        return "流转"
    if any(token in text for token in ("日志", "记录", "反馈")):
        return "记录"
    return "关联"


def _unique_relationship_label(base_label: str, target_label: str, current_label: str, used: set[str]) -> str:
    label = _sanitize_dbdia_identifier(base_label, fallback="关联")
    if label not in used:
        used.add(label)
        return label
    expanded = _sanitize_dbdia_identifier(f"{target_label}{base_label}{current_label}", fallback="关联")
    if expanded not in used:
        used.add(expanded)
        return expanded
    index = 2
    while f"{expanded}{index}" in used:
        index += 1
    unique = f"{expanded}{index}"
    used.add(unique)
    return unique


def _normalize_dbdia_render_options(raw_options: Any, figure_no: str) -> dict[str, Any]:
    import math

    if raw_options in (None, ""):
        return {}
    if not isinstance(raw_options, dict):
        raise RuntimeError(f"er_figure_specs.{figure_no}.render_options must be an object")

    allowed_keys = {
        "rankdir",
        "splines",
        "fontsize",
        "nodesep",
        "ranksep",
        "pad",
        "margin",
        "svg_width",
        "normalize_to_reference_canvas",
    }
    unknown_keys = sorted(set(raw_options) - allowed_keys)
    if unknown_keys:
        raise RuntimeError(
            f"er_figure_specs.{figure_no}.render_options contains unsupported keys: {', '.join(unknown_keys)}"
        )

    normalized: dict[str, Any] = {}

    if "rankdir" in raw_options:
        rankdir = str(raw_options.get("rankdir") or "").strip().upper()
        if rankdir not in {"LR", "RL", "TB", "BT"}:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.rankdir must be one of LR/RL/TB/BT")
        normalized["rankdir"] = rankdir

    if "splines" in raw_options:
        splines = str(raw_options.get("splines") or "").strip().lower()
        if not splines:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.splines must not be empty")
        normalized["splines"] = splines

    if "normalize_to_reference_canvas" in raw_options:
        normalized["normalize_to_reference_canvas"] = bool(raw_options.get("normalize_to_reference_canvas"))

    for key in ("fontsize", "svg_width"):
        if key not in raw_options:
            continue
        try:
            value = int(raw_options.get(key))
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be an integer") from exc
        if value <= 0:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be > 0")
        normalized[key] = value

    for key in ("nodesep", "ranksep", "pad", "margin"):
        if key not in raw_options:
            continue
        try:
            value = float(raw_options.get(key))
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be a number") from exc
        if not math.isfinite(value) or value < 0:
            raise RuntimeError(f"er_figure_specs.{figure_no}.render_options.{key} must be a finite number >= 0")
        normalized[key] = f"{value:g}"

    return normalized


def _build_configured_static_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    raw_specs = config.get("static_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("static_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("static_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"static_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"static_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"static_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"static_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_static_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"static_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=str(source_path),
            renderer="static-image",
            source_paths=(source_path,),
            override_builtin=raw_spec.get("override_builtin", True) is not False,
        )
    return explicit_specs


def _build_configured_er_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import load_reference_library_records

    raw_specs = config.get("er_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("er_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    reference_record = next(
        (
            record
            for record in load_reference_library_records(diagram_type="er_diagram", workflow_ready_only=True)
            if record.recommended_for_workflow and record.template_level == "stable"
        ),
        None,
    )
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("er_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"er_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"er_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"er_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"er_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_er_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"er_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        render_options = _normalize_dbdia_render_options(raw_spec.get("render_options"), figure_no)

        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=source_path.read_text(encoding="utf-8", errors="replace"),
            renderer="reference-source",
            source_paths=(source_path,),
            render_options=render_options,
            diagram_type="er_diagram",
            reference_record=reference_record,
        )
    return explicit_specs


def _build_configured_plantuml_specs(config: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import FigureReferenceRecord

    raw_specs = config.get("plantuml_figure_specs") or {}
    if not isinstance(raw_specs, dict):
        raise RuntimeError("plantuml_figure_specs must be an object keyed by figure number")

    existing_figure_map = config.get("figure_map") or {}
    explicit_specs: dict[str, Any] = {}
    for raw_figure_no, raw_spec in raw_specs.items():
        figure_no = str(raw_figure_no).strip()
        if not figure_no:
            raise RuntimeError("plantuml_figure_specs contains an empty figure number key")
        if not isinstance(raw_spec, dict):
            raise RuntimeError(f"plantuml_figure_specs.{figure_no} must be an object")
        if raw_spec.get("enabled", True) is False:
            continue

        source_rel = str(raw_spec.get("source_path") or "").strip()
        if not source_rel:
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.source_path is required")
        source_path = _resolve_workspace_path(workspace_root, source_rel)
        if not source_path.exists():
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.source_path not found: {source_path}")

        caption = str(raw_spec.get("caption") or "").strip()
        if not caption:
            existing_cfg = existing_figure_map.get(figure_no, {}) if isinstance(existing_figure_map.get(figure_no), dict) else {}
            caption = str(existing_cfg.get("caption") or "").strip()
        if not caption:
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.caption is required")

        output_name = str(raw_spec.get("output_name") or "").strip() or _default_plantuml_output_name(figure_no)
        if Path(output_name).is_absolute():
            raise RuntimeError(f"plantuml_figure_specs.{figure_no}.output_name must be relative to build.diagram_dir")

        source_text = source_path.read_text(encoding="utf-8", errors="replace")
        reference_record = FigureReferenceRecord(
            library_id="plantuml",
            source_format="plantuml",
            formal_export_format="png",
            root_dir="docs/plantuml_workflow_reference",
            diagram_dir="docs/plantuml_workflow_reference/01-sequence-diagram",
            diagram_slug=f"workspace-plantuml-{_figure_no_slug(figure_no)}",
            diagram_id=f"workspace::plantuml::{figure_no}",
            diagram_type="sequence_diagram",
            title=caption,
            source_file=None,
            xml_file=None,
            runtime_file=None,
            primary_export=None,
            native_png=None,
            native_svg=None,
            preview_png=None,
            trimmed_png=None,
            formal_exports=[],
            helper_assets=[],
            workflow_ready=True,
            template_level="workspace-explicit",
            recommended_for_workflow=True,
            layout_family="workspace-plantuml-source",
            fixed_layout_rules=[],
            parameter_fields=[],
            repeatable_blocks=[],
            non_parameterized_elements=[],
            manual_adjustment_risk="low",
            default_generation_order=[],
            notes=["workspace explicit plantuml source passthrough"],
            sample_input={},
            export_manifest={},
            template_manifest={},
        )
        explicit_specs[figure_no] = figure_spec_cls(
            figure_no=figure_no,
            caption=caption,
            output_name=output_name,
            code=source_text,
            renderer="reference-source",
            source_paths=(source_path,),
            override_builtin=raw_spec.get("override_builtin", True) is not False,
            diagram_type="sequence_diagram",
            reference_record=reference_record,
        )
    return explicit_specs


def _merge_explicit_specs(default_specs, explicit_specs):
    merged: list[Any] = []
    replaced: set[str] = set()
    default_numbers = {spec.figure_no for spec in default_specs}
    for spec in default_specs:
        override = explicit_specs.get(spec.figure_no)
        if override is not None and override.override_builtin:
            merged.append(override)
            replaced.add(spec.figure_no)
        else:
            merged.append(spec)

    for figure_no, spec in explicit_specs.items():
        if figure_no in replaced:
            continue
        if figure_no in default_numbers and not spec.override_builtin:
            continue
        if figure_no not in default_numbers:
            merged.append(spec)
    return merged


def _resolve_project_member(project_root: Path, raw_path: str | None) -> Path | None:
    candidate = str(raw_path or "").strip()
    if not candidate:
        return None
    path = Path(candidate)
    return path.resolve() if path.is_absolute() else (project_root / path).resolve()


def _parse_sql_table_details(database_file: Path | None) -> list[dict[str, Any]]:
    import re

    if database_file is None or not database_file.exists():
        return []
    text = read_text_safe(database_file)
    pattern = re.compile(
        r"CREATE TABLE(?: IF NOT EXISTS)?\s+`?([A-Za-z0-9_]+)`?\s*\((.*?)\)\s*(?:ENGINE|COMMENT|;)",
        flags=re.IGNORECASE | re.DOTALL,
    )
    details: list[dict[str, Any]] = []
    for table_name, body in pattern.findall(text):
        primary_keys: set[str] = set()
        for key_match in re.findall(r"PRIMARY KEY\s*\(([^)]*)\)", body, flags=re.IGNORECASE):
            for name in re.findall(r"`([A-Za-z0-9_]+)`", key_match):
                primary_keys.add(name)
        columns: list[dict[str, Any]] = []
        for raw_line in body.splitlines():
            clean = raw_line.strip().rstrip(",")
            upper = clean.upper()
            if not clean or upper.startswith(("PRIMARY KEY", "KEY ", "UNIQUE KEY", "CONSTRAINT", "INDEX ", "UNIQUE INDEX", "FOREIGN KEY")):
                continue
            match = re.match(r"`?([A-Za-z0-9_]+)`?\s+([A-Za-z]+(?:\([^)]+\))?)\s*(.*)", clean)
            if not match:
                continue
            column_name = str(match.group(1) or "").strip()
            columns.append(
                {
                    "name": column_name,
                    "is_primary": column_name in primary_keys,
                    "label": _extract_sql_comment(str(match.group(3) or "")),
                }
            )
        if columns:
            table_comment = _extract_sql_comment(body)
            details.append({"table": table_name, "label": table_comment, "columns": columns})
    return details


def _material_pack_database_table_names(config: dict[str, Any], workspace_root: Path) -> list[str]:
    import re

    material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
    if not material_pack_path.exists():
        return []
    material_pack = read_json(material_pack_path)
    tables = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("tables", [])
    )
    names: list[str] = []
    for item in tables:
        for row in item.get("table_rows", []):
            if not row:
                continue
            table_name = str(row[0] or "").strip()
            if table_name and table_name not in names:
                names.append(table_name)
    if names:
        return names

    figure_assets = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("figures", [])
    )
    for item in figure_assets:
        placeholder = str(item.get("placeholder_text") or "")
        for table_name in re.findall(r"核心实体:\s*([A-Za-z0-9_]+)", placeholder):
            if table_name not in names:
                names.append(table_name)
    return names


def _material_pack_er_placeholder_entities(config: dict[str, Any], workspace_root: Path) -> list[str]:
    import re

    material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
    if not material_pack_path.exists():
        return []
    material_pack = read_json(material_pack_path)
    figures = (
        material_pack.get("sections", {})
        .get("database_design", {})
        .get("assets", {})
        .get("figures", [])
    )
    names: list[str] = []
    for item in figures:
        if str(item.get("kind") or "").strip() != "er-diagram":
            continue
        placeholder = str(item.get("placeholder_text") or "")
        for table_name in re.findall(r"核心实体:\s*([A-Za-z0-9_]+)", placeholder):
            if table_name and table_name not in names:
                names.append(table_name)
    return names


def _backend_entity_class_details(project_root: Path, backend_path: str | None) -> list[dict[str, Any]]:
    import re

    backend_dir = _resolve_project_member(project_root, backend_path)
    if backend_dir is None or not backend_dir.exists():
        return []

    entity_files: list[Path] = []
    for java_file in backend_dir.rglob("*.java"):
        normalized = str(java_file).replace("\\", "/").lower()
        if any(part in normalized for part in ("/entity/", "/domain/", "/model/")):
            entity_files.append(java_file)

    details: list[dict[str, Any]] = []
    table_name_re = re.compile(r'@TableName\("([^"]+)"\)')
    class_name_re = re.compile(r"\bclass\s+([A-Za-z0-9_]+)\b")
    field_re = re.compile(r"private\s+[A-Za-z0-9_<>?, ]+\s+([A-Za-z0-9_]+)\s*;")
    table_field_false_re = re.compile(r"@TableField\s*\(\s*exist\s*=\s*false\s*\)")
    table_id_re = re.compile(r"@TableId\b")

    for java_file in entity_files:
        text = read_text_safe(java_file)
        table_name_match = table_name_re.search(text)
        class_name_match = class_name_re.search(text)
        table_name = str(table_name_match.group(1)).strip() if table_name_match else ""
        class_name = str(class_name_match.group(1)).strip() if class_name_match else ""
        if not table_name and not class_name:
            continue

        columns: list[dict[str, Any]] = []
        pending_primary = False
        skip_next_field = False
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            has_table_field_false = bool(table_field_false_re.search(line))
            has_table_id = bool(table_id_re.search(line))
            field_match = field_re.search(line)
            if has_table_field_false and not field_match:
                skip_next_field = True
                pending_primary = False
                continue
            if has_table_id:
                pending_primary = True
            if not field_match:
                continue
            if skip_next_field or has_table_field_false:
                skip_next_field = False
                pending_primary = False
                continue
            field_name = str(field_match.group(1)).strip()
            if not field_name:
                continue
            columns.append(
                {
                    "name": field_name,
                    "is_primary": pending_primary or field_name == "id" or field_name.endswith("Id"),
                }
            )
            pending_primary = False

        if not columns:
            columns = [{"name": "id", "is_primary": True}]

        resolved_table_name = table_name or class_name
        if resolved_table_name:
            details.append({"table": resolved_table_name, "columns": columns})

    return details


FRONTEND_API_RESOURCE_ALIASES = {
    "auth": "user",
    "bookcatalog": "book_catalog",
    "book_catalog": "book_catalog",
    "books": "book",
    "borrowauditlog": "borrow_audit_log",
    "borrow_audit_log": "borrow_audit_log",
    "borroworder": "borrow_order",
    "borrow_order": "borrow_order",
    "accommodationorder": "accommodation_order",
    "accommodation_order": "accommodation_order",
    "applychange": "apply_change",
    "apply_change": "apply_change",
    "assingbed": "assing_bed",
    "assing_bed": "assing_bed",
    "assignbed": "assign_bed",
    "assign_bed": "assign_bed",
    "class": "class",
    "classes": "class",
    "dormroom": "dorm_room",
    "dorm_room": "dorm_room",
    "dormitoryfeedbacklog": "dormitory_feedback_log",
    "dormitory_feedback_log": "dormitory_feedback_log",
    "dormitoryroom": "dormitory_room",
    "dormitory_room": "dormitory_room",
    "login": "user",
    "logout": "user",
    "orders": "order",
    "orderitem": "order_item",
    "order_item": "order_item",
    "products": "product",
    "repairworkorder": "repair_work_order",
    "repair_work_order": "repair_work_order",
    "schoolmajor": "school_major",
    "school_major": "school_major",
    "signin": "user",
    "signup": "user",
    "stubed": "stu_bed",
    "stu_bed": "stu_bed",
    "workorder": "work_order",
    "work_order": "work_order",
}
FRONTEND_API_RESOURCE_PRIORITY = {
    "user": 10,
    "role": 20,
    "student": 30,
    "teacher": 35,
    "class": 40,
    "college": 50,
    "school_major": 60,
    "reader": 65,
    "book_catalog": 70,
    "book": 75,
    "borrow_order": 80,
    "borrow": 85,
    "borrow_audit_log": 90,
    "product": 95,
    "goods": 100,
    "order": 105,
    "order_item": 110,
    "cart": 115,
    "payment": 120,
    "reservation": 125,
    "seat": 130,
    "slot": 135,
    "build": 140,
    "storey": 150,
    "dorm_room": 160,
    "dormitory_room": 160,
    "stu_bed": 170,
    "assign_bed": 180,
    "assing_bed": 180,
    "apply_change": 190,
    "accommodation_order": 195,
    "repair": 200,
    "repair_work_order": 205,
    "work_order": 210,
    "notice": 220,
    "feedback": 230,
    "dormitory_feedback_log": 235,
    "into": 240,
    "leave": 250,
    "menu": 260,
}
FRONTEND_API_ER_PREFERRED_RESOURCES = (
    "user",
    "role",
    "reader",
    "book_catalog",
    "book",
    "borrow_order",
    "borrow",
    "borrow_audit_log",
    "product",
    "goods",
    "order",
    "order_item",
    "payment",
    "reservation",
    "seat",
    "slot",
    "student",
    "build",
    "storey",
    "dorm_room",
    "dormitory_room",
    "stu_bed",
    "apply_change",
    "accommodation_order",
    "repair",
    "repair_work_order",
    "work_order",
    "notice",
    "feedback",
)
FRONTEND_API_ER_MAX_ENTITIES = 7
FRONTEND_API_ER_MIN_CLOSED_CORE_ENTITIES = 5
FRONTEND_API_ER_MAX_COLUMNS = 3
FRONTEND_API_ER_MAX_RELATIONSHIPS = 8
FRONTEND_API_RESOURCE_COLUMNS = {
    "user": ["user_id", "user_name", "role_id", "phone", "status"],
    "role": ["role_id", "role_name", "remark", "status"],
    "reader": ["reader_id", "reader_name", "phone", "status"],
    "teacher": ["teacher_id", "teacher_name", "phone", "status"],
    "book": ["book_id", "book_name", "category_id", "inventory_count", "status"],
    "book_catalog": ["book_id", "book_name", "category_name", "inventory_count", "status"],
    "borrow": ["borrow_id", "book_id", "reader_id", "borrow_status", "return_time"],
    "borrow_order": ["order_id", "book_id", "reader_id", "order_status", "return_time"],
    "borrow_audit_log": ["log_id", "order_id", "operation_type", "operator_role"],
    "product": ["product_id", "product_name", "category_id", "price", "status"],
    "goods": ["goods_id", "goods_name", "category_id", "price", "status"],
    "cart": ["cart_id", "user_id", "product_id", "quantity"],
    "order": ["order_id", "user_id", "order_status", "total_amount"],
    "order_item": ["item_id", "order_id", "product_id", "quantity"],
    "payment": ["payment_id", "order_id", "amount", "status"],
    "reservation": ["reservation_id", "user_id", "seat_id", "reserve_time", "status"],
    "seat": ["seat_id", "seat_no", "area_name", "status"],
    "slot": ["slot_id", "start_time", "end_time", "status"],
    "student": ["student_id", "student_name", "class_id", "phone", "status"],
    "class": ["class_id", "class_name", "major_id", "college_id"],
    "college": ["college_id", "college_name"],
    "major": ["major_id", "major_name", "college_id", "status"],
    "school_major": ["major_id", "college_id", "major_name"],
    "build": ["build_id", "build_name", "sex", "total", "status"],
    "storey": ["storey_id", "build_id", "storey_name", "room_count"],
    "dorm_room": ["room_id", "build_id", "storey_id", "room_no", "bed_count"],
    "dormitory_room": ["room_id", "building_name", "room_no", "room_status"],
    "stu_bed": ["bed_id", "student_id", "room_id", "status"],
    "assign_bed": ["assign_id", "student_id", "room_id", "bed_id", "status"],
    "assing_bed": ["assign_id", "student_id", "room_id", "bed_id", "status"],
    "apply_change": ["change_id", "student_id", "room_id", "reason", "status"],
    "accommodation_order": ["order_id", "room_id", "requester_role", "order_status"],
    "repair": ["repair_id", "student_id", "room_id", "content", "status"],
    "repair_work_order": ["work_order_id", "room_id", "repair_category", "work_status"],
    "work_order": ["work_order_id", "user_id", "content", "work_status"],
    "feedback": ["feedback_id", "user_id", "content", "status"],
    "dormitory_feedback_log": ["log_id", "related_order_id", "feedback_type", "operator_role"],
    "notice": ["notice_id", "title", "content", "user_id", "publish_time"],
    "into": ["into_id", "student_id", "room_id", "into_time", "status"],
    "leave": ["leave_id", "student_id", "leave_time", "reason", "status"],
    "menu": ["menu_id", "menu_name", "parent_id", "path"],
}
FRONTEND_API_RESOURCE_SKIP = {
    "captcha",
    "common",
    "download",
    "export",
    "file",
    "import",
    "upload",
}


def _normalize_frontend_api_resource(raw_resource: str) -> str:
    import re

    raw = str(raw_resource or "").strip().strip("/")
    if not raw:
        return ""
    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    key = re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()
    if not key:
        return ""
    compact = key.replace("_", "")
    normalized = FRONTEND_API_RESOURCE_ALIASES.get(key) or FRONTEND_API_RESOURCE_ALIASES.get(compact) or key
    if normalized.endswith("ies") and len(normalized) > 3:
        normalized = normalized[:-3] + "y"
    elif normalized.endswith("s") and normalized not in {"classes"} and len(normalized) > 1:
        normalized = normalized[:-1]
    return FRONTEND_API_RESOURCE_ALIASES.get(normalized, normalized)


def _frontend_api_resource_names(project_root: Path, frontend_path: str | None) -> list[str]:
    import re

    resources: list[str] = []
    seen: set[str] = set()

    def collect(raw_resource: str) -> None:
        resource = _normalize_frontend_api_resource(raw_resource)
        if not resource or resource in FRONTEND_API_RESOURCE_SKIP or resource in seen:
            return
        seen.add(resource)
        resources.append(resource)

    for database_file in sorted(project_root.rglob("*.sql")):
        text = read_text_safe(database_file)
        for table_name in re.findall(r"CREATE TABLE(?: IF NOT EXISTS)?\s+`?([A-Za-z0-9_]+)`?", text, flags=re.IGNORECASE):
            collect(table_name)

    for source_file in sorted(project_root.rglob("*Controller.java")):
        stem = re.sub(r"Controller$", "", source_file.stem)
        collect(re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", stem).lower())

    frontend_dir = _resolve_project_member(project_root, frontend_path)
    if frontend_dir is None or not frontend_dir.exists():
        resources.sort(key=lambda item: (FRONTEND_API_RESOURCE_PRIORITY.get(item, 10_000), item))
        return resources[:14]

    scan_root = frontend_dir / "src" / "api"
    if not scan_root.exists():
        scan_root = frontend_dir
    api_path_re = re.compile(r"""["'](/api/[A-Za-z0-9_/\-]+)["']""")
    for source_file in sorted(scan_root.rglob("*")):
        if source_file.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx", ".vue"}:
            continue
        text = read_text_safe(source_file)
        for match in api_path_re.finditer(text):
            path = str(match.group(1) or "").strip("/")
            parts = [part for part in path.split("/") if part]
            if len(parts) < 2 or parts[0] != "api":
                continue
            collect(parts[1])

    resources.sort(key=lambda item: (FRONTEND_API_RESOURCE_PRIORITY.get(item, 10_000), item))
    return resources[:14]


def _select_frontend_er_resources(resources: list[str]) -> list[str]:
    selected: list[str] = []
    for resource in FRONTEND_API_ER_PREFERRED_RESOURCES:
        if resource in resources and resource not in selected:
            selected.append(resource)
    if len(selected) >= FRONTEND_API_ER_MIN_CLOSED_CORE_ENTITIES:
        return selected[:FRONTEND_API_ER_MAX_ENTITIES]
    for resource in resources:
        if resource in selected:
            continue
        selected.append(resource)
        if len(selected) >= FRONTEND_API_ER_MAX_ENTITIES:
            break
    return selected[:FRONTEND_API_ER_MAX_ENTITIES]


def _frontend_api_entity_details(project_root: Path, frontend_path: str | None) -> list[dict[str, Any]]:
    details: list[dict[str, Any]] = []
    for resource in _select_frontend_er_resources(_frontend_api_resource_names(project_root, frontend_path)):
        columns = FRONTEND_API_RESOURCE_COLUMNS.get(resource)
        if not columns:
            columns = [f"{resource}_id", f"{resource}_name", "status", "create_time"]
        detail_columns: list[dict[str, Any]] = []
        for index, column_name in enumerate(columns[:FRONTEND_API_ER_MAX_COLUMNS]):
            detail_columns.append({"name": column_name, "is_primary": index == 0 or column_name.endswith("_id") and index == 0})
        label = _translate_identifier_label(resource, "")
        if not label:
            continue
        details.append({"table": resource, "label": label, "columns": detail_columns})
    return details


def _is_placeholder_er_name(raw_name: str) -> bool:
    import re

    name = str(raw_name or "").strip()
    if not name:
        return True
    return bool(re.fullmatch(r"(实体|实体\d+|字段|字段\d+|entity\d*|field\d*|table\d*)", name, flags=re.IGNORECASE))


def _table_aliases(table_name: str) -> list[str]:
    normalized = str(table_name or "").strip().lower()
    if not normalized:
        return []
    aliases: list[str] = [normalized]
    parts = [part for part in normalized.split("_") if part]
    if parts:
        aliases.append(parts[-1])
    if len(parts) >= 2:
        aliases.append("_".join(parts[-2:]))
    singularized: list[str] = []
    for alias in aliases:
        if alias.endswith("ies") and len(alias) > 3:
            singularized.append(alias[:-3] + "y")
        elif alias.endswith("s") and len(alias) > 1:
            singularized.append(alias[:-1])
    for alias in singularized:
        if alias not in aliases:
            aliases.append(alias)
    deduped: list[str] = []
    for alias in aliases:
        if alias and alias not in deduped:
            deduped.append(alias)
    return deduped


def _infer_relationship_target(current_table: str, column_name: str, table_names: list[str]) -> str | None:
    column = str(column_name or "").strip().lower()
    if not column.endswith("_id") or column == "id":
        return None
    stem = column[:-3]
    candidates: list[tuple[int, str]] = []
    for table_name in table_names:
        if table_name == current_table:
            continue
        aliases = _table_aliases(table_name)
        score = 0
        if stem in aliases:
            score = 5
        elif any(alias.endswith(f"_{stem}") for alias in aliases):
            score = 4
        elif any(alias.startswith(f"{stem}_") for alias in aliases):
            score = 3
        elif any(stem in alias for alias in aliases):
            score = 2
        if score > 0:
            candidates.append((score, table_name))
    if not candidates:
        return None
    candidates.sort(key=lambda item: (-item[0], item[1]))
    return candidates[0][1]


def _sanitize_dbdia_identifier(text: str, fallback: str = "关联") -> str:
    import re

    raw = str(text or "").strip()
    normalized = re.sub(r"\s+", "_", raw)
    normalized = re.sub(r"[^\w]+", "_", normalized, flags=re.UNICODE)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    if not normalized:
        normalized = fallback
    first = normalized[0]
    if not (first.isalpha() or first == "_"):
        normalized = f"R_{normalized}"
    return normalized


def _generic_er_relationship_name(target_label: str, current_label: str) -> str:
    return _sanitize_dbdia_identifier(_er_relationship_label(target_label, current_label), fallback="关联")


def _build_generic_er_dsl(
    table_details: list[dict[str, Any]],
    fallback_table_names: list[str],
    *,
    max_relationships: int | None = None,
) -> str:
    entity_lines: list[str] = []
    table_names: list[str] = []
    entity_labels: dict[str, str] = {}
    seen_tables: set[str] = set()
    used_entity_labels: set[str] = set()
    for detail in table_details:
        table_name = str(detail.get("table") or "").strip()
        if not table_name or table_name in seen_tables:
            continue
        seen_tables.add(table_name)
        table_names.append(table_name)
        entity_label = _unique_chinese_label(table_name, "实体", used_entity_labels, str(detail.get("label") or ""))
        entity_labels[table_name] = entity_label
        attributes: list[str] = []
        used_attribute_labels: set[str] = set()
        for column in detail.get("columns", [])[:6]:
            name = str(column.get("name") or "").strip()
            if not name:
                continue
            attribute_label = _unique_chinese_label(name, "字段", used_attribute_labels, str(column.get("label") or ""))
            attributes.append(f"_{attribute_label}_" if column.get("is_primary") else attribute_label)
        if not attributes:
            attributes = ["_ID_"]
        entity_lines.append(f"{entity_label}({', '.join(attributes)})")

    for table_name in fallback_table_names:
        table_name = str(table_name or "").strip()
        if not table_name or table_name in seen_tables:
            continue
        seen_tables.add(table_name)
        table_names.append(table_name)
        entity_label = _unique_chinese_label(table_name, "实体", used_entity_labels)
        entity_labels[table_name] = entity_label
        entity_lines.append(f"{entity_label}(_ID_)")

    relation_lines: list[str] = []
    relation_seen: set[tuple[str, str]] = set()
    used_relation_labels: set[str] = set()
    for detail in table_details:
        current_table = str(detail.get("table") or "").strip()
        if not current_table:
            continue
        for column in detail.get("columns", []):
            target = _infer_relationship_target(current_table, str(column.get("name") or ""), table_names)
            if not target:
                continue
            pair = (target, current_table)
            if pair in relation_seen:
                continue
            relation_seen.add(pair)
            target_label = entity_labels.get(target, _translate_identifier_label(target, "实体"))
            current_label = entity_labels.get(current_table, _translate_identifier_label(current_table, "实体"))
            relation_base = _generic_er_relationship_name(target_label, current_label)
            relation_name = _unique_relationship_label(relation_base, target_label, current_label, used_relation_labels)
            relation_lines.append(f"{target_label} --- 1 --- < {relation_name} > --- N --- {current_label}")
            if max_relationships is not None and len(relation_lines) >= max_relationships:
                break
        if max_relationships is not None and len(relation_lines) >= max_relationships:
            break

    return "\n".join([*entity_lines, *([""] if relation_lines else []), *relation_lines]).strip()


def _build_generic_er_spec(config: dict[str, Any], manifest: dict[str, Any], workspace_root: Path, figure_spec_cls):
    from core.figures.reference_library import load_reference_library_records

    project_root = Path(manifest.get("project_root") or workspace_root).resolve()
    source_paths = manifest.get("source_paths", {}) or {}
    database_file = _resolve_project_member(project_root, source_paths.get("database"))
    table_details = _parse_sql_table_details(database_file)
    fallback_table_names = _material_pack_database_table_names(config, workspace_root)
    fallback_table_names = [name for name in fallback_table_names if not _is_placeholder_er_name(name)]
    frontend_details = _frontend_api_entity_details(project_root, source_paths.get("frontend"))
    used_frontend_fallback = False
    if not table_details:
        table_details = _backend_entity_class_details(project_root, source_paths.get("backend"))
    if not table_details:
        table_details = frontend_details
        used_frontend_fallback = bool(frontend_details)
    elif not (database_file and database_file.exists()) and len(frontend_details) >= max(4, len(table_details) * 2):
        table_details = frontend_details
        used_frontend_fallback = True
    if not fallback_table_names:
        fallback_table_names = _material_pack_er_placeholder_entities(config, workspace_root)
        fallback_table_names = [name for name in fallback_table_names if not _is_placeholder_er_name(name)]
    if frontend_details and len(table_details) >= 4:
        fallback_table_names = []
    dsl = _build_generic_er_dsl(
        table_details,
        fallback_table_names,
        max_relationships=FRONTEND_API_ER_MAX_RELATIONSHIPS if used_frontend_fallback else None,
    )
    if not dsl:
        return None

    source_paths_for_hash: tuple[Path, ...] = ()
    if database_file and database_file.exists():
        source_paths_for_hash = (database_file,)
    else:
        material_pack_path = material_output_paths(config, workspace_root)["material_pack_json"]
        if material_pack_path.exists():
            source_paths_for_hash = (material_pack_path,)

    reference_record = None
    for record in load_reference_library_records(diagram_type="er_diagram", workflow_ready_only=True):
        if record.recommended_for_workflow and record.template_level == "stable":
            reference_record = record
            break

    return figure_spec_cls(
        "4.2",
        "图4.2 数据库E-R图",
        "generated/fig4-2-er-diagram.png",
        dsl,
        renderer="reference-source",
        source_paths=source_paths_for_hash,
        diagram_type="er_diagram",
        reference_record=reference_record,
        render_options={"normalize_to_reference_canvas": False},
    )
