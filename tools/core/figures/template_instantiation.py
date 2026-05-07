from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

from core.figures.payloads import _sequence_payload_to_plantuml
from core.shared.project_common import write_text


def reference_instantiated_source_path(spec, workspace_root: Path) -> Path | None:
    record = getattr(spec, "reference_record", None)
    if record is None:
        return None
    extension = {
        "drawio": ".drawio",
        "dbdia": ".dbdia",
        "plantuml": ".puml",
    }.get(str(record.source_format or "").strip().lower())
    if extension is None:
        return None
    stem = Path(spec.output_name).stem
    return workspace_root / "docs" / "images" / "generated_src" / f"{stem}.reference-instantiated{extension}"


def instantiate_reference_source(spec, reference_template_payload: dict[str, Any], workspace_root: Path) -> Path | None:
    record = getattr(spec, "reference_record", None)
    if record is None:
        return None
    output_path = reference_instantiated_source_path(spec, workspace_root)
    if output_path is None:
        return None

    diagram_type = str(record.diagram_type or "").strip()
    source_format = str(record.source_format or "").strip().lower()
    template_input = reference_template_payload.get("template_input") or {}
    if not isinstance(template_input, dict):
        return None

    content: str | None = None
    if source_format == "drawio":
        if diagram_type == "function_structure":
            content = _instantiate_function_structure_drawio(template_input)
        elif diagram_type == "system_architecture":
            content = _instantiate_system_architecture_drawio(template_input)
        elif diagram_type == "flowchart":
            content = _instantiate_flowchart_drawio(template_input)
    elif source_format == "dbdia" and diagram_type == "er_diagram":
        content = _instantiate_er_dbdia(template_input)
    elif source_format == "plantuml" and diagram_type == "sequence_diagram":
        content = _instantiate_sequence_plantuml(template_input)

    if not content:
        return None
    _write_text_if_changed(output_path, content.rstrip() + "\n")
    return output_path


def _instantiate_function_structure_drawio(template_input: dict[str, Any]) -> str:
    system_title = str(template_input.get("system_title") or "系统设计与实现").strip()
    left_title = str(template_input.get("left_group_title") or "管理端").strip()
    right_title = str(template_input.get("right_group_title") or "业务端").strip()
    left_modules = [str((item or {}).get("label") or "").strip() for item in template_input.get("left_group_modules") or []]
    right_modules = [str((item or {}).get("label") or "").strip() for item in template_input.get("right_group_modules") or []]
    left_modules = [item for item in left_modules if item][:8] or ["登录与权限管理"]
    right_modules = [item for item in right_modules if item][:8] or ["核心业务处理"]

    left_centers = _distributed_centers(104, 734, len(left_modules))
    right_centers = _distributed_centers(984, 1524, len(right_modules))
    left_group_center = round((left_centers[0] + left_centers[-1]) / 2)
    right_group_center = round((right_centers[0] + right_centers[-1]) / 2)

    lines = _drawio_header("workflow-function-structure", "Page-1", page_width=1600, page_height=900)
    lines.extend(
        _vertex(
            "root_title",
            system_title,
            "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=20;fontStyle=1;align=center;verticalAlign=middle;",
            660,
            40,
            350,
            68,
        )
    )
    lines.extend(
        _vertex(
            "left_group",
            left_title,
            "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=18;fontStyle=1;align=center;verticalAlign=middle;",
            left_group_center - 70,
            250,
            140,
            52,
        )
    )
    lines.extend(
        _vertex(
            "right_group",
            right_title,
            "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=18;fontStyle=1;align=center;verticalAlign=middle;",
            right_group_center - 65,
            250,
            130,
            52,
        )
    )

    for idx, (center_x, label) in enumerate(zip(left_centers, left_modules), start=1):
        lines.extend(
            _vertex(
                f"left_module_{idx}",
                _narrow_stack_label(label),
                "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=16;fontStyle=1;align=center;verticalAlign=middle;spacingTop=6;spacingBottom=6;",
                center_x - 24,
                500,
                48,
                190,
            )
        )
    for idx, (center_x, label) in enumerate(zip(right_centers, right_modules), start=1):
        lines.extend(
            _vertex(
                f"right_module_{idx}",
                _narrow_stack_label(label),
                "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=16;fontStyle=1;align=center;verticalAlign=middle;spacingTop=6;spacingBottom=6;",
                center_x - 24,
                500,
                48,
                190,
            )
        )

    line_style = "endArrow=none;html=1;rounded=0;strokeWidth=2;strokeColor=#333333;"
    lines.extend(_edge_points("e_title_to_bus", line_style, 835, 108, 835, 180))
    lines.extend(_edge_points("e_title_bus", line_style, left_group_center, 180, right_group_center, 180))
    lines.extend(_edge_points("e_left_group_up", line_style, left_group_center, 180, left_group_center, 250))
    lines.extend(_edge_points("e_right_group_up", line_style, right_group_center, 180, right_group_center, 250))
    lines.extend(_edge_points("e_left_group_down", line_style, left_group_center, 302, left_group_center, 420))
    lines.extend(_edge_points("e_left_group_bus", line_style, left_centers[0], 420, left_centers[-1], 420))
    lines.extend(_edge_points("e_right_group_down", line_style, right_group_center, 302, right_group_center, 420))
    lines.extend(_edge_points("e_right_group_bus", line_style, right_centers[0], 420, right_centers[-1], 420))

    for idx, center_x in enumerate(left_centers, start=1):
        lines.extend(_edge_points(f"e_left_module_{idx}", line_style, center_x, 420, center_x, 500))
    for idx, center_x in enumerate(right_centers, start=1):
        lines.extend(_edge_points(f"e_right_module_{idx}", line_style, center_x, 420, center_x, 500))

    lines.extend(_drawio_footer())
    return "\n".join(lines)


def _instantiate_system_architecture_drawio(template_input: dict[str, Any]) -> str:
    diagram_title = str(template_input.get("diagram_title") or "系统总体架构图").strip()
    layer_specs = [
        ("用户角色层", "role", template_input.get("user_layer_items") or [], 150, 110, 36),
        ("前端表现层", "front", template_input.get("frontend_layer_items") or [], 300, 130, 36),
        ("后端应用服务层", "service", template_input.get("backend_layer_items") or [], 470, 190, 36),
        ("数据与支撑层", "data", template_input.get("data_support_layer_items") or [], 700, 140, 36),
    ]

    lines = _drawio_header("workflow-system-architecture", "Page-1", page_width=1600, page_height=980)
    lines.extend(
        _vertex(
            "title",
            diagram_title,
            "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=20;fontStyle=1;align=center;verticalAlign=middle;",
            610,
            40,
            380,
            68,
        )
    )

    for title, prefix, raw_items, box_y, box_h, label_h in layer_specs:
        items = [str((item or {}).get("label") or "").strip() for item in raw_items]
        items = [item for item in items if item] or [title]
        outer_id = f"layer_{prefix}_box"
        label_id = f"layer_{prefix}_label"
        lines.extend(
            _vertex(
                outer_id,
                "",
                "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;",
                140,
                box_y,
                1320,
                box_h,
            )
        )
        label_width = 170 if prefix == "service" else 160 if prefix == "data" else 150
        lines.extend(
            _vertex(
                label_id,
                title,
                "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=18;fontStyle=1;align=center;verticalAlign=middle;",
                180,
                box_y + 20,
                label_width,
                label_h,
            )
        )
        item_y = box_y + box_h // 2 - 23
        item_width, gap = _distributed_box_width_and_gap(360, 1240, len(items), min_width=220, max_width=300)
        for idx, item_label in enumerate(items, start=1):
            item_x = 360 + (idx - 1) * (item_width + gap)
            lines.extend(
                _vertex(
                    f"{prefix}_item_{idx}",
                    item_label,
                    "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;strokeWidth=2;fillColor=#FFFFFF;fontSize=16;fontStyle=1;align=center;verticalAlign=middle;",
                    item_x,
                    item_y,
                    item_width,
                    46 if prefix != "service" else 50,
                )
            )

    edge_style = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#000000;strokeWidth=2;"
    lines.extend(_edge_points("e_title_to_role", edge_style, 800, 108, 800, 150))
    lines.extend(_edge_points("e_role_to_front", edge_style, 800, 260, 800, 300))
    lines.extend(_edge_points("e_front_to_service", edge_style, 800, 430, 800, 470))
    lines.extend(_edge_points("e_service_to_data", edge_style, 800, 660, 800, 700))
    lines.extend(_drawio_footer())
    return "\n".join(lines)


def _instantiate_flowchart_drawio(template_input: dict[str, Any]) -> str:
    start_label = str(template_input.get("start_label") or "开始").strip()
    end_label = str(template_input.get("end_label") or "结束").strip()
    main_steps = [str((item or {}).get("label") or "").strip() for item in template_input.get("main_steps") or []]
    main_steps = [item for item in main_steps if item] or ["核心业务处理"]
    decision_nodes = template_input.get("decision_nodes") or []
    exception_steps = [str((item or {}).get("label") or "").strip() for item in template_input.get("exception_steps") or []]
    exception_steps = [item for item in exception_steps if item]

    lines = _drawio_header("workflow-flowchart", "Page-1", page_width=1120, page_height=700)
    node_style = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;strokeWidth=2;fontSize=18;fontStyle=1;align=center;verticalAlign=middle;"
    decision_style = "shape=rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;strokeWidth=2;fontSize=18;fontStyle=1;align=center;verticalAlign=middle;"
    edge_style = "edgeStyle=orthogonalEdgeStyle;endArrow=block;endFill=1;html=1;rounded=0;strokeWidth=2;strokeColor=#000000;"
    label_edge_style = edge_style + "fontSize=18;fontStyle=1;align=center;verticalAlign=middle;"

    if not decision_nodes:
        x = 120
        current_id = "start"
        lines.extend(_vertex(current_id, start_label, node_style, x, 120, 150, 60))
        for idx, label in enumerate(main_steps, start=1):
            next_id = f"step_{idx}"
            x += 200
            lines.extend(_vertex(next_id, label, node_style, x, 120, 170, 60))
            lines.extend(_edge_refs(f"edge_{current_id}_{next_id}", edge_style, source=current_id, target=next_id))
            current_id = next_id
        end_id = "end"
        x += 220
        lines.extend(_vertex(end_id, end_label, node_style, x, 120, 170, 62))
        lines.extend(_edge_refs(f"edge_{current_id}_{end_id}", edge_style, source=current_id, target=end_id))
        lines.extend(_drawio_footer())
        return "\n".join(lines)

    decision = decision_nodes[0] or {}
    pre_label = main_steps[0]
    success_steps = main_steps[1:] or ["完成处理"]
    no_step_label = exception_steps[0] if exception_steps else "提示处理失败"

    lines.extend(_vertex("start", start_label, node_style, 120, 120, 150, 60))
    lines.extend(_vertex("pre", pre_label, node_style, 350, 120, 170, 60))
    lines.extend(_vertex("decision_1", str(decision.get("label") or "条件是否满足").strip(), decision_style, 600, 110, 190, 78))

    success_x = 860
    success_ids: list[str] = []
    for idx, label in enumerate(success_steps, start=1):
        node_id = f"success_{idx}"
        lines.extend(_vertex(node_id, label, node_style, success_x, 120 if idx == 1 else 300, 200 if idx == 1 else 170, 60))
        success_ids.append(node_id)
        success_x += 220

    lines.extend(_vertex("exception_1", no_step_label, node_style, 840, 430, 150, 60))
    lines.extend(_vertex("end", end_label, node_style, 430, 520, 170, 62))

    lines.extend(_edge_refs("edge_start_pre", edge_style, source="start", target="pre"))
    lines.extend(_edge_refs("edge_pre_decision", edge_style, source="pre", target="decision_1"))
    lines.extend(
        _edge_refs(
            "edge_decision_yes",
            label_edge_style,
            source="decision_1",
            target=success_ids[0],
            value=str(decision.get("yes_label") or "是").strip(),
        )
    )
    lines.extend(
        _edge_refs(
            "edge_decision_no",
            label_edge_style,
            source="decision_1",
            target="exception_1",
            value=str(decision.get("no_label") or "否").strip(),
        )
    )
    for left_id, right_id in zip(success_ids, success_ids[1:]):
        lines.extend(_edge_refs(f"edge_{left_id}_{right_id}", edge_style, source=left_id, target=right_id))
    lines.extend(
        _edge_refs(
            "edge_success_end",
            edge_style,
            source=success_ids[-1],
            target="end",
            points=[(515, 360)] if success_ids[-1] != "success_1" else None,
        )
    )
    lines.extend(_edge_refs("edge_exception_end", edge_style, source="exception_1", target="end", points=[(915, 551)]))
    lines.extend(_drawio_footer())
    return "\n".join(lines)


def _instantiate_er_dbdia(template_input: dict[str, Any]) -> str:
    lines: list[str] = []
    entities = template_input.get("entities") or []
    relationships = template_input.get("relationships") or []
    for entity in entities:
        name = str((entity or {}).get("name") or "").strip()
        if not name:
            continue
        attrs = []
        for attr in (entity.get("attributes") or []):
            attr_name = str((attr or {}).get("name") or "").strip()
            if not attr_name:
                continue
            if attr.get("is_primary_key"):
                attrs.append(f"_{attr_name}_")
            else:
                attrs.append(attr_name)
        if not attrs:
            attrs = ["_id_"]
        lines.append(f"{name}({', '.join(attrs)})")
    if relationships:
        lines.append("")
    for relation in relationships:
        rel_name = str((relation or {}).get("name") or "关联").strip() or "关联"
        from_entity = str((relation or {}).get("from_entity") or "").strip()
        to_entity = str((relation or {}).get("to_entity") or "").strip()
        if not from_entity or not to_entity:
            continue
        from_card = str((relation or {}).get("from_cardinality") or "1").strip() or "1"
        to_card = str((relation or {}).get("to_cardinality") or "N").strip() or "N"
        lines.append(f"{from_entity} --- {from_card} --- < {rel_name} > --- {to_card} --- {to_entity}")
    return "\n".join(lines)


def _instantiate_sequence_plantuml(template_input: dict[str, Any]) -> str:
    return _sequence_payload_to_plantuml(template_input)


def _drawio_header(diagram_id: str, name: str, *, page_width: int, page_height: int) -> list[str]:
    return [
        '<mxfile host="workflow_bundle" modified="2026-05-07T00:00:00Z" agent="workflow_bundle" version="28.3.3" type="device" pages="1">',
        f'  <diagram id="{_xml_attr(diagram_id)}" name="{_xml_attr(name)}">',
        f'    <mxGraphModel dx="1600" dy="900" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{page_width}" pageHeight="{page_height}" background="none" math="0" shadow="0">',
        "      <root>",
        '        <mxCell id="0" />',
        '        <mxCell id="1" parent="0" />',
        "",
    ]


def _drawio_footer() -> list[str]:
    return [
        "      </root>",
        "    </mxGraphModel>",
        "  </diagram>",
        "</mxfile>",
    ]


def _vertex(cell_id: str, value: str, style: str, x: int, y: int, width: int, height: int) -> list[str]:
    return [
        f'        <mxCell id="{_xml_attr(cell_id)}" value="{_xml_value(value)}" style="{_xml_attr(style)}" vertex="1" parent="1">',
        f'          <mxGeometry x="{x}" y="{y}" width="{width}" height="{height}" as="geometry" />',
        "        </mxCell>",
    ]


def _edge_points(cell_id: str, style: str, source_x: int, source_y: int, target_x: int, target_y: int, value: str = "") -> list[str]:
    return [
        f'        <mxCell id="{_xml_attr(cell_id)}" value="{_xml_value(value)}" style="{_xml_attr(style)}" edge="1" parent="1">',
        '          <mxGeometry relative="1" as="geometry">',
        f'            <mxPoint x="{source_x}" y="{source_y}" as="sourcePoint" />',
        f'            <mxPoint x="{target_x}" y="{target_y}" as="targetPoint" />',
        "          </mxGeometry>",
        "        </mxCell>",
    ]


def _edge_refs(
    cell_id: str,
    style: str,
    *,
    source: str,
    target: str,
    value: str = "",
    points: list[tuple[int, int]] | None = None,
) -> list[str]:
    lines = [
        f'        <mxCell id="{_xml_attr(cell_id)}" value="{_xml_value(value)}" edge="1" parent="1" source="{_xml_attr(source)}" target="{_xml_attr(target)}" style="{_xml_attr(style)}">',
        '          <mxGeometry relative="1" as="geometry">',
    ]
    if points:
        lines.append('            <Array as="points">')
        for x, y in points:
            lines.append(f'              <mxPoint x="{x}" y="{y}" />')
        lines.append("            </Array>")
    lines.extend(
        [
            "          </mxGeometry>",
            "        </mxCell>",
        ]
    )
    return lines


def _xml_value(value: str) -> str:
    return escape(str(value or ""), quote=True).replace("\n", "&#xa;")


def _xml_attr(value: str) -> str:
    return escape(str(value or ""), quote=True)


def _write_text_if_changed(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            if path.read_text(encoding="utf-8") == text:
                return
        except Exception:
            pass
    write_text(path, text)


def _distributed_centers(start: int, end: int, count: int) -> list[int]:
    if count <= 1:
        return [round((start + end) / 2)]
    span = end - start
    return [round(start + idx * span / (count - 1)) for idx in range(count)]


def _distributed_box_width_and_gap(start: int, end: int, count: int, *, min_width: int, max_width: int) -> tuple[int, int]:
    if count <= 1:
        return max_width, 0
    available = end - start
    gap = 40
    width = min(max_width, max(min_width, int((available - gap * (count - 1)) / count)))
    if count > 1:
        gap = max(24, int((available - width * count) / (count - 1)))
    return width, gap


def _narrow_stack_label(label: str) -> str:
    text = str(label or "").strip()
    if not text:
        return ""
    if any("a" <= char.lower() <= "z" or char.isdigit() for char in text):
        return text
    compact = text.replace(" ", "")
    chunk = 1 if len(compact) <= 6 else 2
    return "\n".join(compact[idx : idx + chunk] for idx in range(0, len(compact), chunk))
