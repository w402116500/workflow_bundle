from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFont


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/arphic/ukai.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def _wrap_text(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    parts = [text[i : i + width] for i in range(0, len(text), width)]
    return "\n".join(parts)


def _center_text(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, font: ImageFont.ImageFont, fill: tuple[int, int, int]) -> None:
    x1, y1, x2, y2 = box
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=6, align="center")
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x1 + (x2 - x1 - tw) / 2
    ty = y1 + (y2 - y1 - th) / 2
    draw.multiline_text((tx, ty), text, font=font, fill=fill, spacing=6, align="center")


def _draw_titled_panel(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    items: list[str],
    *,
    title_font: ImageFont.ImageFont,
    item_font: ImageFont.ImageFont,
    outline: tuple[int, int, int] = (0, 0, 0),
) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=14, outline=outline, fill=(255, 255, 255), width=2)
    title_height = 42
    draw.line((x1, y1 + title_height, x2, y1 + title_height), fill=outline, width=2)
    _center_text(draw, (x1 + 8, y1 + 4, x2 - 8, y1 + title_height - 4), title, title_font, outline)

    body_top = y1 + title_height + 18
    body_bottom = y2 - 18
    if not items:
        return

    count = len(items)
    gap = 22
    left_padding = 22
    usable_width = (x2 - x1) - left_padding * 2 - gap * max(count - 1, 0)
    item_width = max(120, int(usable_width / max(count, 1)))
    item_height = min(74, max(58, body_bottom - body_top))
    item_top = body_top + max(0, (body_bottom - body_top - item_height) // 2)
    wrap_width = 9 if item_width <= 180 else 11 if item_width <= 230 else 13

    for idx, item in enumerate(items):
        bx1 = x1 + left_padding + idx * (item_width + gap)
        bx2 = min(bx1 + item_width, x2 - left_padding)
        item_box = (bx1, item_top, bx2, item_top + item_height)
        draw.rounded_rectangle(item_box, radius=9, outline=outline, fill=(255, 255, 255), width=2)
        _center_text(draw, item_box, _wrap_text(item, wrap_width), item_font, outline)


def _panel_center_top(box: tuple[int, int, int, int]) -> tuple[int, int]:
    return ((box[0] + box[2]) // 2, box[1])


def _panel_center_bottom(box: tuple[int, int, int, int]) -> tuple[int, int]:
    return ((box[0] + box[2]) // 2, box[3])


def _draw_centered_label(draw: ImageDraw.ImageDraw, center: tuple[int, int], text: str, font: ImageFont.ImageFont) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = int(center[0] - w / 2)
    y = int(center[1] - h / 2)
    draw.rectangle((x - 4, y - 2, x + w + 4, y + h + 2), fill=(255, 255, 255))
    draw.text((x, y), text, font=font, fill=(0, 0, 0))


def _crop_white_margin(image: Image.Image, *, padding: int = 48) -> Image.Image:
    background = Image.new(image.mode, image.size, (255, 255, 255))
    diff = ImageChops.difference(image, background)
    bbox = diff.getbbox()
    if not bbox:
        return image
    x1, y1, x2, y2 = bbox
    return image.crop(
        (
            max(0, x1 - padding),
            max(0, y1 - padding),
            min(image.size[0], x2 + padding),
            min(image.size[1], y2 + padding),
        )
    )


def _box_from_center(center: tuple[int, int], size: tuple[int, int]) -> tuple[int, int, int, int]:
    cx, cy = center
    width, height = size
    return (cx - width // 2, cy - height // 2, cx + width // 2, cy + height // 2)


def _ellipse_anchor_towards(box: tuple[int, int, int, int], target: tuple[int, int]) -> tuple[int, int]:
    x1, y1, x2, y2 = box
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    dx = target[0] - cx
    dy = target[1] - cy
    rx = max((x2 - x1) / 2, 1.0)
    ry = max((y2 - y1) / 2, 1.0)
    if dx == 0 and dy == 0:
        return (int(cx), int(cy))
    scale = 1.0 / math.sqrt((dx * dx) / (rx * rx) + (dy * dy) / (ry * ry))
    return (int(cx + dx * scale), int(cy + dy * scale))


def _draw_attribute_ellipse(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font: ImageFont.ImageFont,
    *,
    fill: tuple[int, int, int] = (255, 255, 255),
    outline: tuple[int, int, int] = (0, 0, 0),
    underline: bool = False,
) -> None:
    draw.ellipse(box, fill=fill, outline=outline, width=3)
    x1, y1, x2, y2 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x1 + (x2 - x1 - tw) / 2
    ty = y1 + (y2 - y1 - th) / 2
    draw.text((tx, ty), text, font=font, fill=outline)
    if underline:
        underline_y = ty + th + 2
        draw.line((tx, underline_y, tx + tw, underline_y), fill=outline, width=2)


def _evenly_spaced_values(start: int, end: int, count: int) -> list[int]:
    if count <= 0:
        return []
    if count == 1:
        return [int((start + end) / 2)]
    gap = (end - start) / (count - 1)
    return [int(start + gap * index) for index in range(count)]


def _draw_actor(draw: ImageDraw.ImageDraw, center: tuple[int, int], name: str, font: ImageFont.ImageFont) -> None:
    cx, cy = center
    head_r = 24
    head_box = (cx - head_r, cy - 78, cx + head_r, cy - 30)
    draw.ellipse(head_box, fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    draw.line((cx, cy - 30, cx, cy + 38), fill=(0, 0, 0), width=3)
    draw.line((cx - 34, cy - 2, cx + 34, cy - 2), fill=(0, 0, 0), width=3)
    draw.line((cx, cy + 38, cx - 30, cy + 92), fill=(0, 0, 0), width=3)
    draw.line((cx, cy + 38, cx + 30, cy + 92), fill=(0, 0, 0), width=3)
    label_box = draw.textbbox((0, 0), name, font=font)
    label_width = label_box[2] - label_box[0]
    draw.text((cx - label_width / 2, cy + 106), name, font=font, fill=(0, 0, 0))


def _actor_anchor(center: tuple[int, int], side: str) -> tuple[int, int]:
    cx, cy = center
    if side == "right":
        return (cx - 28, cy - 2)
    return (cx + 28, cy - 2)


def _draw_dashed_arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    *,
    color: tuple[int, int, int] = (0, 0, 0),
    width: int = 3,
    dash: int = 20,
    gap: int = 12,
    head: int = 14,
) -> None:
    x1, y1 = start
    x2, y2 = end
    total = math.hypot(x2 - x1, y2 - y1)
    if total < 1:
        return
    dx = (x2 - x1) / total
    dy = (y2 - y1) / total
    drawn = 0.0
    while drawn < total:
        segment = min(dash, total - drawn)
        sx = x1 + dx * drawn
        sy = y1 + dy * drawn
        ex = x1 + dx * (drawn + segment)
        ey = y1 + dy * (drawn + segment)
        draw.line((sx, sy, ex, ey), fill=color, width=width)
        drawn += dash + gap
    angle = math.atan2(y2 - y1, x2 - x1)
    a1 = angle + math.pi * 0.85
    a2 = angle - math.pi * 0.85
    p3 = (x2 + head * math.cos(a1), y2 + head * math.sin(a1))
    p4 = (x2 + head * math.cos(a2), y2 + head * math.sin(a2))
    draw.polygon([end, p3, p4], fill=color)


def _use_case_node_centers(cluster_center_y: int, count: int, *, box_height: int, gap: int) -> list[int]:
    if count <= 0:
        return []
    total = count * box_height + (count - 1) * gap
    start = cluster_center_y - total / 2 + box_height / 2
    return [int(start + idx * (box_height + gap)) for idx in range(count)]


def _floating_center(anchor: tuple[int, int], placement: str, distance: int, dy: int) -> tuple[int, int]:
    x, y = anchor
    if placement == "left":
        return (x - distance, y + dy)
    if placement == "right":
        return (x + distance, y + dy)
    if placement == "above":
        return (x, y - distance + dy)
    return (x, y + distance + dy)


def _use_case_relation_label_center(start: tuple[int, int], end: tuple[int, int]) -> tuple[int, int]:
    mid_x = int((start[0] + end[0]) / 2)
    mid_y = int((start[1] + end[1]) / 2)
    dx = abs(end[0] - start[0])
    dy = abs(end[1] - start[1])
    if dx >= dy:
        return (mid_x, mid_y - 28)
    return (mid_x + 24, mid_y)


def _render_use_case_diagram_png(spec_payload: dict[str, Any], output_path: Path) -> None:
    canvas_width = 3200
    canvas_height = 2200
    image = Image.new("RGB", (canvas_width, canvas_height), (255, 255, 255))
    draw = ImageDraw.Draw(image)

    boundary_box = (560, 180, 2640, 2060)
    left_use_case_x = 1120
    right_use_case_x = 2080
    actor_left_x = 150
    actor_right_x = 3050
    use_case_size = (420, 96)
    title_font = _load_font(56)
    actor_font = _load_font(28)
    use_case_font = _load_font(28)
    system_font = _load_font(40)
    relation_font = _load_font(26)

    left_clusters = list(spec_payload.get("left_clusters", []) or [])
    right_clusters = list(spec_payload.get("right_clusters", []) or [])
    floating_use_cases = list(spec_payload.get("floating_use_cases", []) or [])
    relations = list(spec_payload.get("relations", []) or [])
    chart_title = str(spec_payload.get("chart_title", "系统用例图")).strip() or "系统用例图"
    system_name = str(spec_payload.get("system_name", "系统")).strip() or "系统"

    if not left_clusters and not right_clusters:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)
        return

    node_boxes: dict[str, tuple[int, int, int, int]] = {}
    actor_entries: list[tuple[str, tuple[int, int], str, list[str]]] = []

    left_centers = _evenly_spaced_values(boundary_box[1] + 320, boundary_box[3] - 220, len(left_clusters))
    right_centers = _evenly_spaced_values(boundary_box[1] + 320, boundary_box[3] - 220, len(right_clusters))

    for cluster, center_y in zip(left_clusters, left_centers):
        actor_name = str(cluster.get("actor", "")).strip()
        use_cases = list(cluster.get("use_cases", []) or [])
        y_positions = _use_case_node_centers(center_y, len(use_cases), box_height=use_case_size[1], gap=28)
        node_ids: list[str] = []
        for node, node_y in zip(use_cases, y_positions):
            node_id = str(node.get("id", "")).strip()
            if not node_id:
                continue
            node_ids.append(node_id)
            node_boxes[node_id] = _box_from_center((left_use_case_x, node_y), use_case_size)
        actor_entries.append((actor_name, (actor_left_x, center_y), "left", node_ids))

    for cluster, center_y in zip(right_clusters, right_centers):
        actor_name = str(cluster.get("actor", "")).strip()
        use_cases = list(cluster.get("use_cases", []) or [])
        y_positions = _use_case_node_centers(center_y, len(use_cases), box_height=use_case_size[1], gap=28)
        node_ids: list[str] = []
        for node, node_y in zip(use_cases, y_positions):
            node_id = str(node.get("id", "")).strip()
            if not node_id:
                continue
            node_ids.append(node_id)
            node_boxes[node_id] = _box_from_center((right_use_case_x, node_y), use_case_size)
        actor_entries.append((actor_name, (actor_right_x, center_y), "right", node_ids))

    for node in floating_use_cases:
        node_id = str(node.get("id", "")).strip()
        anchor_id = str(node.get("anchor", "")).strip()
        if not node_id or anchor_id not in node_boxes:
            continue
        anchor_box = node_boxes[anchor_id]
        anchor_center = ((anchor_box[0] + anchor_box[2]) // 2, (anchor_box[1] + anchor_box[3]) // 2)
        placement = str(node.get("placement", "right"))
        distance = int(node.get("distance", 420))
        dy = int(node.get("dy", 0))
        center = _floating_center(anchor_center, placement, distance, dy)
        node_boxes[node_id] = _box_from_center(center, use_case_size)

    _center_text(draw, (0, 20, canvas_width, 100), chart_title, title_font, (0, 0, 0))
    draw.rounded_rectangle(boundary_box, radius=36, outline=(0, 0, 0), width=4, fill=(255, 255, 255))
    _center_text(draw, (boundary_box[0] + 260, boundary_box[1] + 10, boundary_box[2] - 260, boundary_box[1] + 78), system_name, system_font, (0, 0, 0))

    label_lookup: dict[str, str] = {}
    for cluster in left_clusters + right_clusters:
        for node in cluster.get("use_cases", []) or []:
            node_id = str(node.get("id", "")).strip()
            if node_id:
                label_lookup[node_id] = str(node.get("label", "")).strip()
    for node in floating_use_cases:
        node_id = str(node.get("id", "")).strip()
        if node_id:
            label_lookup[node_id] = str(node.get("label", "")).strip()

    for node_id, box in node_boxes.items():
        _draw_attribute_ellipse(draw, box, _wrap_text(label_lookup.get(node_id, ""), 10), use_case_font)

    for actor_name, center, side, node_ids in actor_entries:
        _draw_actor(draw, center, actor_name, actor_font)
        actor_anchor = _actor_anchor(center, side)
        for node_id in node_ids:
            node_box = node_boxes.get(node_id)
            if not node_box:
                continue
            node_anchor = _ellipse_anchor_towards(node_box, actor_anchor)
            draw.line((actor_anchor, node_anchor), fill=(0, 0, 0), width=3)

    for relation in relations:
        source_id = str(relation.get("from", "")).strip()
        target_id = str(relation.get("to", "")).strip()
        if source_id not in node_boxes or target_id not in node_boxes:
            continue
        source_box = node_boxes[source_id]
        target_box = node_boxes[target_id]
        source_center = ((source_box[0] + source_box[2]) // 2, (source_box[1] + source_box[3]) // 2)
        target_center = ((target_box[0] + target_box[2]) // 2, (target_box[1] + target_box[3]) // 2)
        start = _ellipse_anchor_towards(source_box, target_center)
        end = _ellipse_anchor_towards(target_box, source_center)
        _draw_dashed_arrow(draw, start, end)
        label_center = _use_case_relation_label_center(start, end)
        _draw_centered_label(draw, label_center, f"<<{relation.get('type', '')}>>", relation_font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    _crop_white_margin(image, padding=32).save(output_path)


def _render_architecture_png(payload: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    width = 1700
    height = 930
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)

    title_font = _load_font(30)
    label_font = _load_font(20)
    panel_title_font = _load_font(24)
    item_font = _load_font(20)
    note_font = _load_font(18)
    color = (0, 0, 0)

    root_box = (460, 34, 1240, 104)
    draw.rounded_rectangle(root_box, radius=12, outline=color, fill=(255, 255, 255), width=2)
    _center_text(draw, root_box, _wrap_text(str(payload.get("system_name") or "系统总体架构"), 18), title_font, color)

    top_label_box = (490, 128, 1210, 176)
    draw.rounded_rectangle(top_label_box, radius=10, outline=color, fill=(255, 255, 255), width=2)
    _center_text(draw, top_label_box, str(payload.get("top_label") or "统一业务入口"), label_font, color)

    top_note = str(payload.get("top_note") or "").strip()
    if top_note:
        note_box = (330, 182, 1370, 218)
        _center_text(draw, note_box, _wrap_text(top_note, 34), note_font, color)

    presentation_box = (150, 250, 1550, 410)
    business_box = (150, 452, 1550, 632)
    data_box = (150, 694, 780, 878)
    chain_box = (920, 694, 1550, 878)

    _draw_titled_panel(
        draw,
        presentation_box,
        str((payload.get("presentation") or {}).get("title") or "表现层"),
        list((payload.get("presentation") or {}).get("items") or []),
        title_font=panel_title_font,
        item_font=item_font,
    )
    _draw_titled_panel(
        draw,
        business_box,
        str((payload.get("business") or {}).get("title") or "业务层"),
        list((payload.get("business") or {}).get("items") or []),
        title_font=panel_title_font,
        item_font=item_font,
    )
    _draw_titled_panel(
        draw,
        data_box,
        str((payload.get("data") or {}).get("title") or "数据层"),
        list((payload.get("data") or {}).get("items") or []),
        title_font=panel_title_font,
        item_font=item_font,
    )
    _draw_titled_panel(
        draw,
        chain_box,
        str((payload.get("chain") or {}).get("title") or "可信存证层"),
        list((payload.get("chain") or {}).get("items") or []),
        title_font=panel_title_font,
        item_font=item_font,
    )

    _arrow(draw, _panel_center_bottom(root_box), _panel_center_top(top_label_box), color=color, width=2, head=8)
    _arrow(draw, _panel_center_bottom(top_label_box), _panel_center_top(presentation_box), color=color, width=2, head=8)
    _arrow(draw, _panel_center_bottom(presentation_box), _panel_center_top(business_box), color=color, width=2, head=8)

    business_bottom = _panel_center_bottom(business_box)
    branch_y = business_bottom[1] + 18
    data_top = _panel_center_top(data_box)
    chain_top = _panel_center_top(chain_box)
    draw.line((business_bottom[0], business_bottom[1], business_bottom[0], branch_y), fill=color, width=2)
    draw.line((data_top[0], branch_y, chain_top[0], branch_y), fill=color, width=2)
    _arrow(draw, (data_top[0], branch_y), data_top, color=color, width=2, head=8)
    _arrow(draw, (chain_top[0], branch_y), chain_top, color=color, width=2, head=8)

    link_map = {str(item.get("to") or "").strip(): str(item.get("label") or "").strip() for item in list(payload.get("links") or [])}
    for label, box, y in [
        (link_map.get("presentation", ""), presentation_box, 226),
        (link_map.get("business", ""), business_box, 426),
        (link_map.get("data", ""), data_box, 666),
        (link_map.get("chain", ""), chain_box, 666),
    ]:
        if not label:
            continue
        cx = (box[0] + box[2]) // 2
        _draw_centered_label(draw, (cx, y), label, note_font)

    image.save(output_path)


def _rounded_rect(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 18) -> None:
    draw.rounded_rectangle(box, radius=radius, outline=(203, 213, 225), fill=(248, 250, 252), width=2)


def _arrow(
    draw: ImageDraw.ImageDraw,
    p1: tuple[int, int],
    p2: tuple[int, int],
    *,
    color: tuple[int, int, int] = (0, 0, 0),
    width: int = 2,
    head: int = 9,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    a1 = angle + math.pi * 0.85
    a2 = angle - math.pi * 0.85
    p3 = (x2 + head * math.cos(a1), y2 + head * math.sin(a1))
    p4 = (x2 + head * math.cos(a2), y2 + head * math.sin(a2))
    draw.polygon([p2, p3, p4], fill=color)
