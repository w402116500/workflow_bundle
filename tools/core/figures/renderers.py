from __future__ import annotations

import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

import cairosvg
from PIL import Image, ImageChops


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _write_text_if_changed(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            if path.read_text(encoding="utf-8") == text:
                return
        except Exception:
            pass
    path.write_text(text, encoding="utf-8")


def _run_checked(command: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None, label: str) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(
        command,
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        stdout = (completed.stdout or "").strip()
        stderr = (completed.stderr or "").strip()
        details = "\n".join(part for part in [stdout, stderr] if part)
        raise RuntimeError(f"{label} failed with exit code {completed.returncode}: {details or command}")
    return completed


def _resolve_java_tool(name: str) -> str:
    candidate = shutil.which(name)
    if candidate:
        return candidate
    fallback = Path("/usr/local/jdk1.8.0_201/bin") / name
    if fallback.exists():
        return str(fallback)
    raise RuntimeError(f"required Java tool not found: {name}")


def _java_major_version(java_bin: str) -> int | None:
    try:
        completed = subprocess.run(
            [java_bin, "-version"],
            check=False,
            capture_output=True,
            text=True,
        )
    except Exception:
        return None
    version_text = "\n".join(part for part in [completed.stdout, completed.stderr] if part).strip()
    match = re.search(r'version "(?P<version>[^"]+)"', version_text)
    if not match:
        return None
    raw_version = match.group("version").strip()
    if raw_version.startswith("1."):
        legacy_match = re.match(r"1\.(\d+)", raw_version)
        return int(legacy_match.group(1)) if legacy_match else None
    modern_match = re.match(r"(\d+)", raw_version)
    return int(modern_match.group(1)) if modern_match else None


def _resolve_java_runtime(min_major: int) -> str:
    candidates: list[str] = []
    default_java = shutil.which("java")
    if default_java:
        candidates.append(default_java)

    for pattern in (
        "/usr/lib/jvm/*/bin/java",
        "/usr/local/jdk*/bin/java",
        "/usr/local/openjdk*/bin/java",
    ):
        for path in sorted(Path("/").glob(pattern.lstrip("/"))):
            candidate = str(path)
            if candidate not in candidates:
                candidates.append(candidate)

    viable: list[tuple[int, str]] = []
    for candidate in candidates:
        major = _java_major_version(candidate)
        if major is None or major < min_major:
            continue
        viable.append((major, candidate))

    if viable:
        viable.sort(key=lambda item: (-item[0], item[1]))
        return viable[0][1]

    available = ", ".join(f"{candidate}:{_java_major_version(candidate) or 'unknown'}" for candidate in candidates) or "none"
    raise RuntimeError(f"required Java runtime >= {min_major} not found; available candidates: {available}")


def _preferred_dbdia_font_name() -> str:
    candidates = [
        ("WenQuanYi Zen Hei", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        ("Noto Sans CJK SC", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        ("Microsoft YaHei", "/usr/share/fonts/truetype/msyh/msyh.ttc"),
        ("SimHei", "/usr/share/fonts/truetype/arphic/ukai.ttc"),
        ("DejaVu Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for font_name, font_path in candidates:
        if Path(font_path).exists():
            return font_name
    return "DejaVu Sans"


def _preferred_plantuml_font_name() -> str:
    candidates = [
        ("WenQuanYi Zen Hei", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        ("Noto Sans CJK SC", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        ("Microsoft YaHei", "/usr/share/fonts/truetype/msyh/msyh.ttc"),
        ("SimHei", "/usr/share/fonts/truetype/arphic/ukai.ttc"),
        ("DejaVu Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for font_name, font_path in candidates:
        if Path(font_path).exists():
            return font_name
    return "DejaVu Sans"


def _patch_plantuml_svg_fonts(svg_text: str) -> str:
    preferred = _preferred_plantuml_font_name()
    font_stack = f"{preferred}, DejaVu Sans, sans-serif"
    patched = svg_text.replace('font-family="sans-serif"', f'font-family="{font_stack}"')
    patched = patched.replace("font-family='sans-serif'", f"font-family='{font_stack}'")
    return patched


def _extract_chapter5_modules(chapter_path: Path, heading_l2_re, heading_l3_re, shorten_label) -> list[tuple[str, list[str]]]:
    modules: list[tuple[str, list[str]]] = []
    current_title: str | None = None
    current_children: list[str] = []
    for line in chapter_path.read_text(encoding="utf-8", errors="replace").splitlines():
        match_l2 = heading_l2_re.match(line.strip())
        if match_l2:
            number = int(match_l2.group("num"))
            if current_title and current_children:
                modules.append((current_title, current_children))
            current_title = None
            current_children = []
            if 2 <= number <= 6:
                current_title = shorten_label(match_l2.group("title"))
            continue
        match_l3 = heading_l3_re.match(line.strip())
        if match_l3 and current_title:
            title = shorten_label(match_l3.group("title"))
            if title and "关键代码截图" not in title:
                current_children.append(title)
    if current_title and current_children:
        modules.append((current_title, current_children))
    return modules


def _dot_node_id(value: str) -> str:
    slug = re.sub(r"[^0-9A-Za-z]+", "_", str(value or "").strip())
    slug = re.sub(r"_+", "_", slug).strip("_")
    if not slug:
        slug = "node"
    if slug[0].isdigit():
        slug = f"n_{slug}"
    return slug


def _dot_escape(value: str) -> str:
    return str(value or "").replace("\\", "\\\\").replace('"', '\\"')


def _build_flowchart_dot(title: str, nodes: list[tuple[str, str, str]], edges: list[tuple[str, str, str]]) -> str:
    font_name = _preferred_dbdia_font_name()
    lines = [
        "digraph G {",
        '  graph [layout="dot", rankdir="TB", nodesep="0.36", ranksep="0.58", pad="0.10", margin="0.04", bgcolor="white"];',
        f'  node [shape=box, style="rounded,filled", color="black", fillcolor="white", fontcolor="black", fontname="{_dot_escape(font_name)}", fontsize=16, margin="0.12,0.08"];',
        f'  edge [color="black", fontcolor="black", fontname="{_dot_escape(font_name)}", fontsize=14, arrowsize=0.8, penwidth=1.2];',
        f'  label="{_dot_escape(title)}"; labelloc="t"; fontsize=18; fontname="{_dot_escape(font_name)}";',
    ]
    for node_id, label, shape in nodes:
        lines.append(f'  {_dot_node_id(node_id)} [label="{_dot_escape(label)}", shape={shape}];')
    for src, dst, label in edges:
        label_part = f' [label="{_dot_escape(label)}"]' if label else ""
        lines.append(f"  {_dot_node_id(src)} -> {_dot_node_id(dst)}{label_part};")
    lines.append("}")
    return "\n".join(lines)


def build_batch_init_flow_dot() -> str:
    nodes = [
        ("A", "开始", "oval"),
        ("B", "录入批次基础信息", "box"),
        ("C", "信息是否完整", "diamond"),
        ("D", "提示补全后重新提交", "box"),
        ("E", "生成批次主档摘要", "box"),
        ("F", "调用 CreateBatch 提交链上存证", "box"),
        ("G", "上链是否成功", "diamond"),
        ("H", "返回错误并记录失败原因", "box"),
        ("I", "写入批次主档与初始状态", "box"),
        ("J", "返回批次建档结果", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", "否"),
        ("C", "E", "是"),
        ("E", "F", ""),
        ("F", "G", ""),
        ("G", "H", "否"),
        ("G", "I", "是"),
        ("I", "J", ""),
    ]
    return _build_flowchart_dot("核心业务流程图一", nodes, edges)


def build_record_flow_dot() -> str:
    nodes = [
        ("A", "茶农创建批次并录入农事记录", "box"),
        ("B", "加工厂提交加工记录", "box"),
        ("C", "质检机构提交质检报告", "box"),
        ("D", "质检结果是否合格", "diamond"),
        ("E", "生成质量预警并冻结批次", "box"),
        ("F", "物流商提交仓储与物流记录", "box"),
        ("G", "经销商提交销售记录", "box"),
        ("H", "系统推进批次阶段并更新链上状态", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", ""),
        ("D", "E", "否"),
        ("D", "F", "是"),
        ("F", "G", ""),
        ("G", "H", ""),
    ]
    return _build_flowchart_dot("核心业务流程图二", nodes, edges)


def build_trace_query_dot() -> str:
    nodes = [
        ("A", "批次建档完成", "box"),
        ("B", "生成唯一溯源码", "box"),
        ("C", "写入 tea_trace_code 表", "box"),
        ("D", "调用 BindTraceCode 完成链上绑定", "box"),
        ("E", "生成二维码并提供查询入口", "box"),
        ("F", "消费者扫码或输入溯源码", "box"),
        ("G", "后端聚合批次与阶段记录", "box"),
        ("H", "查询链上绑定信息与历史状态", "box"),
        ("I", "返回追溯结果与防伪状态", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", ""),
        ("D", "E", ""),
        ("E", "F", ""),
        ("F", "G", ""),
        ("G", "H", ""),
        ("H", "I", ""),
    ]
    return _build_flowchart_dot("核心业务流程图三", nodes, edges)


def build_general_system_core_flow_dot() -> str:
    nodes = [
        ("A", "用户登录并进入业务页面", "box"),
        ("B", "录入或创建核心业务数据", "box"),
        ("C", "校验字段与业务约束", "diamond"),
        ("D", "提示修正后重新提交", "box"),
        ("E", "保存主业务数据", "box"),
        ("F", "返回处理结果", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", "否"),
        ("C", "E", "是"),
        ("E", "F", ""),
    ]
    return _build_flowchart_dot("核心业务流程图一", nodes, edges)


def build_general_system_access_flow_dot() -> str:
    nodes = [
        ("A", "用户发起业务操作", "box"),
        ("B", "校验登录状态与角色权限", "box"),
        ("C", "是否具备访问权限", "diamond"),
        ("D", "返回越权提示并记录日志", "box"),
        ("E", "执行业务处理或状态更新", "box"),
        ("F", "回写操作结果", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", "否"),
        ("C", "E", "是"),
        ("E", "F", ""),
    ]
    return _build_flowchart_dot("核心业务流程图二", nodes, edges)


def build_general_system_feedback_flow_dot() -> str:
    nodes = [
        ("A", "用户发起查询或结果查看", "box"),
        ("B", "聚合主数据与处理状态", "box"),
        ("C", "生成结果反馈信息", "box"),
        ("D", "写入审计日志", "box"),
        ("E", "返回页面展示结果", "box"),
    ]
    edges = [
        ("A", "B", ""),
        ("B", "C", ""),
        ("C", "D", ""),
        ("D", "E", ""),
    ]
    return _build_flowchart_dot("核心业务流程图三", nodes, edges)



def ensure_dbdia_runtime(dbdia_source_root: Path, dbdia_antlr_runtime_jar: Path, dbdia_compile_stamp: Path, dbdia_classes_dir: Path, dbdia_build_root: Path) -> tuple[Path, Path]:
    if not dbdia_source_root.exists():
        raise RuntimeError(f"dbdia vendor source is missing: {dbdia_source_root}")
    if not dbdia_antlr_runtime_jar.exists():
        raise RuntimeError(f"antlr runtime jar is missing: {dbdia_antlr_runtime_jar}")

    sources = sorted(path for path in dbdia_source_root.rglob("*.java") if not path.name.endswith("Test.java"))
    if not sources:
        raise RuntimeError(f"no dbdia Java sources found under {dbdia_source_root}")

    needs_compile = not dbdia_compile_stamp.exists() or not dbdia_classes_dir.exists()
    if not needs_compile:
        stamp_mtime = dbdia_compile_stamp.stat().st_mtime
        latest_input = max([path.stat().st_mtime for path in sources] + [dbdia_antlr_runtime_jar.stat().st_mtime])
        needs_compile = latest_input > stamp_mtime

    if needs_compile:
        if dbdia_classes_dir.exists():
            shutil.rmtree(dbdia_classes_dir)
        dbdia_classes_dir.mkdir(parents=True, exist_ok=True)
        javac = _resolve_java_tool("javac")
        source_list_path = dbdia_build_root / "sources.txt"
        source_list_path.parent.mkdir(parents=True, exist_ok=True)
        source_list_path.write_text("\n".join(str(path) for path in sources) + "\n", encoding="utf-8")
        _run_checked(
            [
                javac,
                "-encoding",
                "UTF-8",
                "-cp",
                str(dbdia_antlr_runtime_jar),
                "-d",
                str(dbdia_classes_dir),
                f"@{source_list_path}",
            ],
            label="dbdia javac compile",
        )
        dbdia_compile_stamp.write_text(_now_iso() + "\n", encoding="utf-8")

    return dbdia_classes_dir, dbdia_antlr_runtime_jar


def ensure_graphviz_wasm_runtime(graphviz_render_script: Path, graphviz_vendor_root: Path) -> None:
    if not graphviz_render_script.exists():
        raise RuntimeError(f"graphviz render script is missing: {graphviz_render_script}")
    lockfile = graphviz_vendor_root / "package-lock.json"
    if not lockfile.exists():
        raise RuntimeError(f"graphviz wasm lockfile is missing: {lockfile}")
    viz_module = graphviz_vendor_root / "node_modules" / "@viz-js" / "viz"
    if viz_module.exists():
        return
    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("npm is required to install the local Graphviz WASM renderer")
    _run_checked(
        [npm, "ci", "--silent", "--no-fund", "--no-audit"],
        cwd=graphviz_vendor_root,
        label="graphviz wasm npm ci",
    )


def patch_dbdia_dot(dot_text: str, render_options: dict[str, Any] | None = None) -> str:
    options = render_options or {}
    nodesep = str(options.get("nodesep") or "0.32")
    ranksep = str(options.get("ranksep") or "0.56")
    pad = str(options.get("pad") or "0.06")
    margin = str(options.get("margin") or "0.03")
    rankdir = str(options.get("rankdir") or "LR")
    splines = str(options.get("splines") or "line")
    patched = dot_text
    if '  layout="dot"\n' in patched:
        patched = patched.replace(
            '  layout="dot"\n',
            f'  layout="dot"\n  nodesep="{nodesep}"\n  ranksep="{ranksep}"\n  pad="{pad}"\n  margin="{margin}"\n',
            1,
        )
    patched = re.sub(r'(?m)^  rankdir="[^"]+"\n', f'  rankdir="{rankdir}"\n', patched, count=1)
    patched = re.sub(r'(?m)^  splines="[^"]+"\n', f'  splines="{splines}"\n', patched, count=1)
    if '  node [\n' in patched:
        patched = patched.replace('  node [\n', '  node [\n    margin="0.10,0.06"\n', 1)
    return patched



def resolve_plantuml_jar(plantuml_lib_dir: Path) -> Path:
    preferred = [
        plantuml_lib_dir / "plantuml-lgpl-1.2026.2.jar",
        plantuml_lib_dir / "plantuml-lgpl-1.2025.8.jar",
    ]
    for path in preferred:
        if path.exists():
            return path

    jars = sorted(plantuml_lib_dir.glob("plantuml-lgpl-*.jar"))
    if jars:
        return jars[-1]
    raise RuntimeError(f"plantuml runtime jar not found under {plantuml_lib_dir}")


def render_reference_source_png(
    source_path: Path,
    output_path: Path,
    workspace_root: Path,
    *,
    dbdia_source_root: Path,
    dbdia_antlr_runtime_jar: Path,
    dbdia_compile_stamp: Path,
    dbdia_classes_dir: Path,
    dbdia_build_root: Path,
    graphviz_render_script: Path,
    graphviz_vendor_root: Path,
    plantuml_lib_dir: Path,
    svg_render_width_px: int,
    render_options: dict[str, Any] | None = None,
    reference_record: Any | None = None,
) -> None:
    suffix = source_path.suffix.lower()
    reference_size = _reference_png_size(reference_record)
    effective_width = (reference_size[0] if reference_size else None) or svg_render_width_px
    if suffix == ".drawio":
        raise RuntimeError(
            "drawio reference-source rendering has been retired from the formal figure pipeline; "
            "prepare drawio-family thesis figures through ai_figure_specs + prepare-ai-figures, "
            "or register an explicit PNG through static_figure_specs."
        )
    if suffix == ".dbdia":
        render_dbdia_source_png(
            source_path,
            output_path,
            workspace_root,
            dbdia_source_root=dbdia_source_root,
            dbdia_antlr_runtime_jar=dbdia_antlr_runtime_jar,
            dbdia_compile_stamp=dbdia_compile_stamp,
            dbdia_classes_dir=dbdia_classes_dir,
            dbdia_build_root=dbdia_build_root,
            graphviz_render_script=graphviz_render_script,
            graphviz_vendor_root=graphviz_vendor_root,
            svg_render_width_px=effective_width,
            render_options=render_options,
        )
        _normalize_to_reference_canvas(output_path, reference_size)
        return
    if suffix == ".puml":
        render_plantuml_source_png(
            source_path,
            output_path,
            workspace_root,
            plantuml_lib_dir=plantuml_lib_dir,
            svg_render_width_px=effective_width,
        )
        _normalize_to_reference_canvas(output_path, reference_size)
        return
    raise RuntimeError(f"unsupported reference source format: {source_path}")


def render_dbdia_source_png(
    source_path: Path,
    output_path: Path,
    workspace_root: Path,
    *,
    dbdia_source_root: Path,
    dbdia_antlr_runtime_jar: Path,
    dbdia_compile_stamp: Path,
    dbdia_classes_dir: Path,
    dbdia_build_root: Path,
    graphviz_render_script: Path,
    graphviz_vendor_root: Path,
    svg_render_width_px: int,
    render_options: dict[str, Any] | None = None,
) -> None:
    classes_dir, antlr_jar = ensure_dbdia_runtime(
        dbdia_source_root,
        dbdia_antlr_runtime_jar,
        dbdia_compile_stamp,
        dbdia_classes_dir,
        dbdia_build_root,
    )
    ensure_graphviz_wasm_runtime(graphviz_render_script, graphviz_vendor_root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    stem = output_path.stem
    sidecar_dir = workspace_root / "docs" / "images" / "generated_src"
    dot_path = sidecar_dir / f"{stem}.dot"
    svg_path = sidecar_dir / f"{stem}.svg"
    java = _resolve_java_tool("java")
    classpath = f"{classes_dir}:{antlr_jar}"
    normalized_options = render_options or {}
    _run_checked(
        [
            java,
            "-cp",
            classpath,
            "dbdia.Main",
            "-info=_",
            "-format=none",
            f"-fontname={_preferred_dbdia_font_name()}",
            f"-fontsize={int(normalized_options.get('fontsize') or 16)}",
            f"-rankdir={str(normalized_options.get('rankdir') or 'LR')}",
            f"-splines={str(normalized_options.get('splines') or 'line')}",
            "-layout=dot",
            "-color=black",
            "-fillcolor=white",
            "-fontcolor=black",
            "-style=filled",
            "er",
            str(source_path),
            str(dot_path),
        ],
        label="dbdia reference-source dot generation",
    )
    patched_dot = patch_dbdia_dot(dot_path.read_text(encoding="utf-8"), normalized_options)
    _write_text_if_changed(dot_path, patched_dot)
    _run_checked(
        ["node", str(graphviz_render_script), str(dot_path), str(svg_path), "dot"],
        cwd=graphviz_vendor_root,
        label="graphviz wasm svg render",
    )
    svg_width = int(normalized_options.get("svg_width") or svg_render_width_px)
    cairosvg.svg2png(url=str(svg_path), write_to=str(output_path), output_width=svg_width)
    with Image.open(output_path) as image:
        if image.mode == "RGBA":
            canvas = Image.new("RGB", image.size, (255, 255, 255))
            canvas.paste(image, mask=image.getchannel("A"))
            canvas.save(output_path)
        else:
            image.convert("RGB").save(output_path)
    _crop_white_margins(output_path)


def render_plantuml_source_png(source_path: Path, output_path: Path, workspace_root: Path, *, plantuml_lib_dir: Path, svg_render_width_px: int) -> None:
    plantuml_jar = resolve_plantuml_jar(plantuml_lib_dir)
    java = _resolve_java_runtime(min_major=11)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sidecar_dir = workspace_root / "docs" / "images" / "generated_src"
    svg_path = source_path.with_suffix(".svg")
    _run_checked(
        [
            java,
            "-Djava.awt.headless=true",
            "-jar",
            str(plantuml_jar),
            "-charset",
            "UTF-8",
            "-tsvg",
            str(source_path),
        ],
        cwd=sidecar_dir,
        label="plantuml reference-source svg render",
    )
    if not svg_path.exists():
        raise RuntimeError(f"plantuml did not emit expected svg: {svg_path}")
    patched_svg = _patch_plantuml_svg_fonts(svg_path.read_text(encoding="utf-8", errors="replace"))
    _write_text_if_changed(svg_path, patched_svg)
    cairosvg.svg2png(url=str(svg_path), write_to=str(output_path), output_width=svg_render_width_px)
    with Image.open(output_path) as image:
        if image.mode == "RGBA":
            canvas = Image.new("RGB", image.size, (255, 255, 255))
            canvas.paste(image, mask=image.getchannel("A"))
            canvas.save(output_path)
        else:
            image.convert("RGB").save(output_path)
    _crop_white_margins(output_path)


def _crop_white_margins(path: Path, *, margin: int = 12) -> None:
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        background = Image.new("RGB", rgb.size, (255, 255, 255))
        diff = ImageChops.difference(rgb, background)
        bbox = diff.getbbox()
        if bbox is None:
            rgb.save(path)
            return
        left = max(0, bbox[0] - margin)
        top = max(0, bbox[1] - margin)
        right = min(rgb.width, bbox[2] + margin)
        bottom = min(rgb.height, bbox[3] + margin)
        rgb.crop((left, top, right, bottom)).save(path)


def _reference_png_size(reference_record: Any | None) -> tuple[int, int] | None:
    if reference_record is None:
        return None
    root_dir = str(getattr(reference_record, "root_dir", "") or "").strip()
    diagram_slug = str(getattr(reference_record, "diagram_slug", "") or "").strip()
    native_png = str(getattr(reference_record, "native_png", "") or "").strip()
    if not (root_dir and diagram_slug and native_png):
        return None
    path = Path(__file__).resolve().parents[3] / root_dir / diagram_slug / native_png
    if not path.exists():
        return None
    with Image.open(path) as image:
        return (int(image.width), int(image.height))


def _normalize_to_reference_canvas(path: Path, reference_size: tuple[int, int] | None) -> None:
    if reference_size is None:
        return
    ref_w, ref_h = reference_size
    if ref_w <= 0 or ref_h <= 0:
        return
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        if rgb.size == (ref_w, ref_h):
            rgb.save(path)
            return
        width_diff = rgb.width - ref_w
        height_diff = rgb.height - ref_h
        if abs(width_diff) <= 4 and abs(height_diff) <= 4:
            adjusted = rgb
            if width_diff > 0 or height_diff > 0:
                crop_left = max(0, width_diff // 2)
                crop_top = max(0, height_diff // 2)
                crop_right = adjusted.width - max(0, (width_diff + 1) // 2)
                crop_bottom = adjusted.height - max(0, (height_diff + 1) // 2)
                adjusted = adjusted.crop((crop_left, crop_top, crop_right, crop_bottom))
            if adjusted.size != (ref_w, ref_h):
                canvas = Image.new("RGB", (ref_w, ref_h), (255, 255, 255))
                offset_x = max(0, (ref_w - adjusted.width) // 2)
                offset_y = max(0, (ref_h - adjusted.height) // 2)
                canvas.paste(adjusted, (offset_x, offset_y))
                adjusted = canvas
            adjusted.save(path)
            return
        scale = min(ref_w / rgb.width, ref_h / rgb.height)
        if scale <= 0:
            rgb.save(path)
            return
        resized_w = max(1, round(rgb.width * scale))
        resized_h = max(1, round(rgb.height * scale))
        resized = rgb.resize((resized_w, resized_h), Image.LANCZOS)
        canvas = Image.new("RGB", (ref_w, ref_h), (255, 255, 255))
        offset_x = max(0, (ref_w - resized_w) // 2)
        offset_y = max(0, (ref_h - resized_h) // 2)
        canvas.paste(resized, (offset_x, offset_y))
        canvas.save(path)


def expected_sidecar_paths(spec, workspace_root: Path) -> list[Path]:
    stem = Path(spec.output_name).stem
    sidecar_dir = workspace_root / "docs" / "images" / "generated_src"
    if spec.renderer == "reference-source":
        record = getattr(spec, "reference_record", None)
        source_format = str(getattr(record, "source_format", "") or "").strip().lower()
        if source_format == "dbdia":
            return [
                sidecar_dir / f"{stem}.reference-instantiated.dbdia",
                sidecar_dir / f"{stem}.dot",
                sidecar_dir / f"{stem}.svg",
            ]
        if source_format == "plantuml":
            return [
                sidecar_dir / f"{stem}.reference-instantiated.puml",
                sidecar_dir / f"{stem}.reference-instantiated.svg",
            ]
        return []
    return []


def has_required_sidecars(spec, workspace_root: Path) -> bool:
    paths = expected_sidecar_paths(spec, workspace_root)
    return all(path.exists() for path in paths)


def dbdia_runtime_issue_messages(
    *,
    dbdia_source_root: Path,
    dbdia_antlr_runtime_jar: Path,
    graphviz_render_script: Path,
    graphviz_vendor_root: Path,
) -> list[str]:
    issues: list[str] = []
    if not dbdia_source_root.exists():
        issues.append(f"dbdia vendor source is missing: {dbdia_source_root}")
    if not dbdia_antlr_runtime_jar.exists():
        issues.append(f"antlr runtime jar is missing: {dbdia_antlr_runtime_jar}")
    if not graphviz_render_script.exists():
        issues.append(f"graphviz render script is missing: {graphviz_render_script}")
    lockfile = graphviz_vendor_root / "package-lock.json"
    if not lockfile.exists():
        issues.append(f"graphviz wasm lockfile is missing: {lockfile}")
    try:
        _resolve_java_tool("java")
    except RuntimeError as exc:
        issues.append(str(exc))
    try:
        _resolve_java_tool("javac")
    except RuntimeError as exc:
        issues.append(str(exc))
    if not shutil.which("node"):
        issues.append("node is required to run the local Graphviz WASM renderer")
    if not shutil.which("npm"):
        issues.append("npm is required to install the local Graphviz WASM renderer")
    return issues


def plantuml_runtime_issue_messages(*, plantuml_lib_dir: Path) -> list[str]:
    issues: list[str] = []
    try:
        resolve_plantuml_jar(plantuml_lib_dir)
    except RuntimeError as exc:
        issues.append(str(exc))
    try:
        _resolve_java_runtime(min_major=11)
    except RuntimeError as exc:
        issues.append(str(exc))
    return issues
