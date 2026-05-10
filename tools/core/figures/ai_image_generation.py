from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import statistics
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from PIL import Image, UnidentifiedImageError

from core.shared.project_common import CHAIN_LABELS, load_workspace_context, make_relative, read_json, write_json
from core.shared.semantic_profile import (
    load_semantic_profile,
    semantic_builtin_domain_packs_enabled,
    semantic_entity_keys,
    semantic_entity_functions,
    semantic_entity_label,
    semantic_forbidden_terms,
    semantic_lookup_keys,
    semantic_preferred_resources,
    semantic_profile_is_configured,
    semantic_resource_alias,
    semantic_resource_priority,
)
from core.figures.specs import parse_sql_table_names
from core.figures.reference_guides import load_reference_guides_for_names, reference_guide_dependency_entries


AI_IMAGE_SCHEMA_VERSION = 1
AI_FIGURE_PROMPT_CONTRACT_VERSION = "technical-diagram-v2-white-bg-black-text"
AI_IMAGE_MIN_BYTES = 50_000
AI_IMAGE_MIN_WIDTH = 900
AI_IMAGE_MIN_HEIGHT = 600
AI_IMAGE_MIN_DARK_PIXEL_RATIO = 0.002
AI_IMAGE_MIN_LUMA_STDEV = 4.0
AI_GENERATION_MAX_ATTEMPTS = 3
AI_GENERATION_RETRY_DELAY_SEC = 2.0
AI_IMAGE_BLOCKING_REASONS = {
    "missing-ai-image",
    "stale-ai-image",
    "invalid-ai-image",
    "low-quality-ai-image",
}
AI_GENERIC_FORBIDDEN_TEXT_MARKERS = (
    "卫生康分",
    "请单费",
    "介护",
    "电器记录",
    "续续",
    "...",
    "…",
    "其他",
    "其它",
    "省略",
)
AI_DOMAIN_FORBIDDEN_TEXT_MARKERS = {
    "library": ("图书", "借阅", "续借", "归还", "书箱", "书籍", "图书管理员", "读者"),
    "commerce": ("商品购买", "购物车", "商品", "商家"),
    "dormitory": ("宿舍", "床位", "调宿", "宿舍管理员"),
}
AI_DOMAIN_DETECTION_TOKENS = {
    "library": ("library", "book", "borrow", "return", "reader", "catalog", "图书", "借阅", "归还", "读者"),
    "commerce": ("commerce", "mall", "shop", "goods", "product", "cart", "payment", "商品", "购物", "商城", "商家"),
    "dormitory": ("dorm", "dormitory", "accommodation", "bed", "宿舍", "床位", "调宿", "住宿"),
}
AI_API_RESOURCE_LABELS = {
    "accommodation_order": "住宿申请",
    "action": "操作权限",
    "apply_change": "调宿申请",
    "assing_bed": "宿舍分配",
    "assign_bed": "宿舍分配",
    "audit_log": "审计日志",
    "book": "图书",
    "book_catalog": "图书目录",
    "borrow": "借阅",
    "borrow_audit_log": "借阅审计",
    "borrow_order": "借阅记录",
    "build": "楼栋",
    "cart": "购物车",
    "catalog": "目录",
    "category": "分类",
    "class": "班级",
    "college": "学院",
    "comment": "评论",
    "customer": "客户",
    "department": "部门",
    "dorm_room": "宿舍",
    "dormitory_feedback_log": "宿舍反馈",
    "dormitory_room": "宿舍",
    "exam": "考试",
    "exam_record": "考试记录",
    "exam_record_level": "成绩等级",
    "feedback": "反馈",
    "goods": "商品",
    "inventory": "库存",
    "into": "入住",
    "leave": "离校",
    "major": "专业",
    "menu": "菜单",
    "notice": "公告",
    "order": "订单",
    "order_item": "订单项",
    "page": "页面",
    "payment": "支付",
    "product": "商品",
    "question": "题目",
    "question_category": "题目分类",
    "question_level": "题目难度",
    "question_option": "题目选项",
    "question_type": "题目类型",
    "reader": "读者",
    "repair": "报修",
    "repair_work_order": "报修工单",
    "reservation": "预约",
    "role": "角色",
    "seat": "座位",
    "slot": "时段",
    "school_major": "专业",
    "staff": "工作人员",
    "storey": "楼层",
    "student": "学生",
    "stu_bed": "床位",
    "teacher": "教师",
    "user": "用户",
    "upload_download": "文件上传下载",
    "work_order": "工单",
}
AI_API_RESOURCE_SKIP = frozenset(
    {
        "captcha",
        "common",
        "download",
        "export",
        "file",
        "hibernate_sequence",
        "import",
        "upload",
    }
)
AI_API_RESOURCE_ALIASES = {
    "auth": "user",
    "bookcatalog": "book_catalog",
    "book_catalog": "book_catalog",
    "books": "book",
    "borrowauditlog": "borrow_audit_log",
    "borrow_audit_log": "borrow_audit_log",
    "borroworder": "borrow_order",
    "borrow_order": "borrow_order",
    "applychange": "apply_change",
    "apply_change": "apply_change",
    "assingbed": "assing_bed",
    "assing_bed": "assing_bed",
    "assignbed": "assign_bed",
    "assign_bed": "assign_bed",
    "accommodationorder": "accommodation_order",
    "accommodation_order": "accommodation_order",
    "class": "class",
    "classes": "class",
    "dormroom": "dorm_room",
    "dorm_room": "dorm_room",
    "dormitoryfeedbacklog": "dormitory_feedback_log",
    "dormitory_feedback_log": "dormitory_feedback_log",
    "dormitoryroom": "dormitory_room",
    "dormitory_room": "dormitory_room",
    "examrecord": "exam_record",
    "exam_record": "exam_record",
    "examrecordlevel": "exam_record_level",
    "exam_record_level": "exam_record_level",
    "login": "user",
    "logout": "user",
    "orders": "order",
    "orderitem": "order_item",
    "order_item": "order_item",
    "products": "product",
    "questioncategory": "question_category",
    "question_category": "question_category",
    "questionlevel": "question_level",
    "question_level": "question_level",
    "questionoption": "question_option",
    "question_option": "question_option",
    "questiontype": "question_type",
    "question_type": "question_type",
    "repairworkorder": "repair_work_order",
    "repair_work_order": "repair_work_order",
    "schoolmajor": "school_major",
    "school_major": "school_major",
    "signin": "user",
    "signup": "user",
    "stubed": "stu_bed",
    "stu_bed": "stu_bed",
    "uploaddownload": "upload_download",
    "upload_download": "upload_download",
    "workorder": "work_order",
    "work_order": "work_order",
}
AI_API_RESOURCE_PRIORITY = {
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
    "exam": 92,
    "question": 94,
    "product": 95,
    "goods": 100,
    "exam_record": 102,
    "order": 105,
    "order_item": 110,
    "question_option": 112,
    "question_type": 114,
    "cart": 115,
    "question_category": 116,
    "question_level": 118,
    "payment": 120,
    "exam_record_level": 122,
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
    "action": 270,
    "page": 280,
    "upload_download": 290,
}
AI_FUNCTION_LABELS_BY_RESOURCE = {
    "accommodation_order": ("住宿申请", "住宿审核", "住宿记录"),
    "action": ("操作权限", "权限配置"),
    "apply_change": ("调宿申请", "调宿审核", "调宿记录"),
    "assing_bed": ("宿舍分配", "床位分配", "分配记录"),
    "assign_bed": ("宿舍分配", "床位分配", "分配记录"),
    "audit_log": ("审计日志", "操作记录"),
    "book": ("图书管理", "图书查询", "图书维护"),
    "book_catalog": ("图书目录", "图书管理", "库存维护"),
    "borrow": ("借阅登记", "归还处理", "借阅查询"),
    "borrow_audit_log": ("借阅审计", "操作记录"),
    "borrow_order": ("借阅登记", "归还处理", "借阅记录"),
    "build": ("楼栋管理", "楼栋信息"),
    "cart": ("购物车管理", "商品选择"),
    "catalog": ("目录管理", "目录查询"),
    "category": ("分类管理", "分类维护"),
    "class": ("班级管理", "班级信息"),
    "college": ("学院管理", "学院信息"),
    "comment": ("评论管理", "评价反馈"),
    "customer": ("客户管理", "客户信息"),
    "department": ("部门管理", "部门信息"),
    "dorm_room": ("宿舍管理", "宿舍信息", "宿舍查询"),
    "dormitory_feedback_log": ("宿舍反馈", "反馈记录"),
    "dormitory_room": ("宿舍管理", "宿舍信息", "宿舍查询"),
    "exam": ("考试管理", "考试创建", "考试查询"),
    "exam_record": ("考试记录", "答题记录", "成绩查询"),
    "exam_record_level": ("成绩等级", "等级管理"),
    "feedback": ("反馈管理", "结果反馈"),
    "goods": ("商品管理", "商品查询", "商品维护"),
    "inventory": ("库存管理", "库存维护"),
    "into": ("入住管理", "入住登记"),
    "leave": ("离校管理", "离校登记"),
    "major": ("专业管理", "专业信息"),
    "menu": ("菜单管理", "权限菜单"),
    "notice": ("公告管理", "公告发布", "公告查看"),
    "order": ("订单管理", "订单处理", "订单查询"),
    "order_item": ("订单明细", "明细管理"),
    "page": ("页面管理", "页面权限"),
    "payment": ("支付管理", "支付记录"),
    "product": ("商品管理", "商品查询", "商品维护"),
    "question": ("题目管理", "题目录入", "题目查询"),
    "question_category": ("题目分类", "分类管理"),
    "question_level": ("题目难度", "难度管理"),
    "question_option": ("题目选项", "选项管理"),
    "question_type": ("题目类型", "题型管理"),
    "reader": ("读者管理", "读者信息"),
    "repair": ("报修管理", "报修申请", "维修处理"),
    "repair_work_order": ("报修工单", "维修派单", "维修处理"),
    "reservation": ("预约管理", "预约申请", "预约审核"),
    "role": ("角色管理", "权限管理"),
    "school_major": ("专业管理", "专业信息"),
    "seat": ("座位管理", "座位预约"),
    "slot": ("时段管理", "时段配置"),
    "staff": ("人员管理", "工作人员信息"),
    "storey": ("楼层管理", "楼层信息"),
    "student": ("学生管理", "学生信息", "学生查询"),
    "stu_bed": ("床位管理", "床位信息"),
    "teacher": ("教师管理", "教师信息"),
    "user": ("账号管理", "用户管理", "登录认证"),
    "upload_download": ("文件管理", "上传下载"),
    "work_order": ("工单管理", "工单处理", "工单记录"),
}
DEFAULT_IMAGE_GENERATION_CONFIG = {
    "enabled": False,
    "provider": "zetatechs-gemini",
    "base_url": "https://api.zetatechs.com",
    "api_key_env": "NEWAPI_API_KEY",
    "default_model": "gemini-3.1-flash-image-preview",
    "default_quality": "high",
    "default_size": "1536x1024",
    "response_format": "b64_json",
    "gemini_image_size": "1K",
    "gemini_response_modalities": ["IMAGE", "TEXT"],
    "timeout_sec": 300,
    "output_dir": "docs/images/generated_ai",
    "auto_generate_on_prepare_figures": False,
}
BUILTIN_GENERATED_FIGURE_NUMBERS = frozenset({"3.1", "4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "5.1"})
SUPPORTED_PROVIDERS = frozenset({"zetatechs", "zetatechs-openai-image", "zetatechs-gemini"})
AI_MAINLINE_FIGURE_NUMBERS = frozenset({"3.1", "4.1", "4.3", "4.4", "4.5", "5.1"})


def _global_ai_figure_contract_block() -> str:
    return (
        "通用生图合同（最高优先级，覆盖 prompt_override 与参考图）："
        "硬性摘要：白色背景、黑色字体、黑色线条。"
        "输出对象只能是计算机类毕业论文正文中的技术图主体，不是插画、海报、网页截图或宣传信息图。"
        "不得在图内生成图题、图号、章节标题、页眉页脚、Fig.、Figure、水印、边缘说明栏或无关装饰标签。"
        "画布背景必须为纯白色；所有文字必须为纯黑色；所有线条、箭头、边框、UML 符号和连接符必须为纯黑色。"
        "禁止红、蓝、绿、黄、紫、橙等任何彩色、高饱和色、渐变色、发光色或装饰色；即使参考图含有颜色，也只能继承布局，输出为白底黑字黑线。"
        "如确需区分模块，只能使用极浅灰作为非文字区域填充，不能影响白底黑字黑线的正式论文风格。"
        "参考图只作为布局、图法、节点密度、线框风格和连接线风格参考，不是内容真源；不得复制参考图中的旧系统名称、旧模块名、旧图题、页码、噪点、错字或边缘装饰。"
        "图内文本必须优先使用当前项目语义和简体中文短标签，除不可替代的技术专名外不得出现英文或中英混排。"
        "节点、分组、连线和箭头必须对齐清楚，尽量使用直线或正交线，避免文字压线、文字出框、节点重叠、连线交叉、断线、悬空线和回折装饰线。"
        "生成前按以下清单自检：图类型正确、白底黑字黑线、中文短标签、无图内题注、无页眉页脚、无水印、无彩色、无旧参考图文字残留。"
    )


def _bundle_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _thesis_reference_root() -> Path:
    return _bundle_root() / "毕设参考图"


def _default_ai_reference_image_map() -> dict[str, dict[str, str]]:
    base = _thesis_reference_root() / "images"
    return {
        "3.1": {
            "path": str(base / "image_3.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文用例图的系统边界、参与者位置、椭圆密度与黑白 UML 风格，不要改成简化树状图。",
        },
        "4.1": {
            "path": str(base / "image_9.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文架构图的分层结构、框线风格、画布占比与层级节奏，不要改成海报式信息图。",
        },
        "4.3": {
            "path": str(base / "image_4.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文流程图的黑白流程框、判断菱形、线段密度与单页论文排版，不要改成彩色插画。",
        },
        "4.4": {
            "path": str(base / "image_4.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文流程图的黑白流程框、判断菱形、线段密度与单页论文排版，不要改成彩色插画。",
        },
        "4.5": {
            "path": str(base / "image_4.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文流程图的黑白流程框、判断菱形、线段密度与单页论文排版，不要改成彩色插画。",
        },
        "5.1": {
            "path": str(base / "image_8.png"),
            "role": "layout-reference",
            "note": "严格参考这张论文功能结构图的横向主总线、左右分组框、竖排窄矩形子模块与高密度技术图排版。",
        },
    }


def _normalize_text_list(raw_items: Any, *, limit: int = 80) -> list[str]:
    normalized: list[str] = []
    if isinstance(raw_items, str):
        raw_iterable: Any = [raw_items]
    else:
        raw_iterable = raw_items or []
    for raw in raw_iterable:
        text = str(raw or "").strip()
        if not text or text in normalized:
            continue
        normalized.append(text)
        if len(normalized) >= limit:
            break
    return normalized


def _load_project_manifest_for_ai(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    manifest_path = (workspace_root / config.get("project_manifest", "workflow/configs/project_manifest.json")).resolve()
    if not manifest_path.exists():
        return {}
    try:
        return read_json(manifest_path)
    except Exception:
        return {}


def _resolve_project_member_for_ai(project_root: Path, raw_path: str | None) -> Path | None:
    candidate = str(raw_path or "").strip()
    if not candidate:
        return None
    path = Path(candidate)
    return path.resolve() if path.is_absolute() else (project_root / path).resolve()


def _normalize_ai_api_resource(
    raw_resource: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> str:
    raw = str(raw_resource or "").strip().strip("/")
    if not raw:
        return ""
    raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", raw)
    key = re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()
    if not key:
        return ""
    compact = key.replace("_", "")
    semantic_alias = semantic_resource_alias(semantic_profile, key) or semantic_resource_alias(semantic_profile, compact)
    builtin_alias = AI_API_RESOURCE_ALIASES.get(key) or AI_API_RESOURCE_ALIASES.get(compact) if enable_builtin_domain_packs else ""
    normalized = semantic_alias or builtin_alias or key
    if normalized.endswith("ies") and len(normalized) > 3:
        normalized = normalized[:-3] + "y"
    elif normalized.endswith("s") and normalized not in {"classes"} and len(normalized) > 1:
        normalized = normalized[:-1]
    profile_alias = semantic_resource_alias(semantic_profile, normalized)
    if profile_alias:
        return profile_alias
    return AI_API_RESOURCE_ALIASES.get(normalized, normalized) if enable_builtin_domain_packs else normalized


def _collect_resource(
    resources: list[str],
    seen: set[str],
    raw_resource: str,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> None:
    resource = _normalize_ai_api_resource(
        raw_resource,
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    )
    if not resource or resource in AI_API_RESOURCE_SKIP:
        return
    if semantic_profile_is_configured(semantic_profile):
        allowed = set(semantic_entity_keys(semantic_profile))
        if allowed and resource not in allowed:
            return
    if resource in seen:
        return
    seen.add(resource)
    resources.append(resource)


def _sql_table_resources_for_ai(
    project_root: Path,
    raw_database_path: str | None,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> list[str]:
    database_path = _resolve_project_member_for_ai(project_root, raw_database_path)
    if database_path is None or not database_path.exists() or database_path.is_dir():
        return []
    resources: list[str] = []
    seen: set[str] = set()
    for table_name in parse_sql_table_names(database_path):
        _collect_resource(resources, seen, table_name, semantic_profile, enable_builtin_domain_packs=enable_builtin_domain_packs)
    return resources


def _backend_controller_resources_for_ai(
    project_root: Path,
    raw_backend_path: str | None,
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> list[str]:
    backend_dir = _resolve_project_member_for_ai(project_root, raw_backend_path)
    if backend_dir is None or not backend_dir.exists() or not backend_dir.is_dir():
        return []
    resources: list[str] = []
    seen: set[str] = set()
    for source_file in sorted(backend_dir.rglob("*Controller.java")):
        stem = re.sub(r"Controller$", "", source_file.stem)
        raw = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", stem).lower()
        _collect_resource(resources, seen, raw, semantic_profile, enable_builtin_domain_packs=enable_builtin_domain_packs)
    return resources


def _project_resources_for_ai(
    manifest: dict[str, Any],
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> list[str]:
    project_root = Path(manifest.get("project_root") or "").expanduser()
    if not str(project_root):
        return []
    project_root = project_root.resolve()
    source_paths = manifest.get("source_paths", {}) or {}
    resources: list[str] = []
    seen: set[str] = set()
    if semantic_profile_is_configured(semantic_profile):
        for resource in semantic_preferred_resources(semantic_profile) or semantic_entity_keys(semantic_profile):
            _collect_resource(
                resources,
                seen,
                resource,
                semantic_profile,
                enable_builtin_domain_packs=enable_builtin_domain_packs,
            )
    for resource in _sql_table_resources_for_ai(
        project_root,
        source_paths.get("database"),
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    ):
        _collect_resource(resources, seen, resource, semantic_profile, enable_builtin_domain_packs=enable_builtin_domain_packs)
    for resource in _backend_controller_resources_for_ai(
        project_root,
        source_paths.get("backend"),
        semantic_profile,
        enable_builtin_domain_packs=enable_builtin_domain_packs,
    ):
        _collect_resource(resources, seen, resource, semantic_profile, enable_builtin_domain_packs=enable_builtin_domain_packs)

    frontend_dir = _resolve_project_member_for_ai(project_root, source_paths.get("frontend"))
    if frontend_dir is not None and frontend_dir.exists():
        scan_root = frontend_dir / "src" / "api"
        if not scan_root.exists():
            scan_root = frontend_dir

        api_path_re = re.compile(r"""["'](/api/[A-Za-z0-9_/\-]+)["']""")
        for source_file in sorted(scan_root.rglob("*")):
            if source_file.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx", ".vue"}:
                continue
            try:
                text = source_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for match in api_path_re.finditer(text):
                path = str(match.group(1) or "").strip("/")
                parts = [part for part in path.split("/") if part]
                if len(parts) < 2 or parts[0] != "api":
                    continue
                _collect_resource(resources, seen, parts[1], semantic_profile, enable_builtin_domain_packs=enable_builtin_domain_packs)

    resources.sort(
        key=lambda item: (
            semantic_resource_priority(
                semantic_profile,
                item,
                AI_API_RESOURCE_PRIORITY.get(item, 10_000) if enable_builtin_domain_packs else 10_000,
            ),
            item,
        )
    )
    return resources[:14]


def _detected_ai_domains(title: str, resources: list[str]) -> set[str]:
    haystack = " ".join([title, *resources]).lower()
    english_words = set(re.findall(r"[a-z0-9]+", haystack))
    detected: set[str] = set()
    for domain, tokens in AI_DOMAIN_DETECTION_TOKENS.items():
        for raw_token in tokens:
            token = str(raw_token).lower()
            if re.search(r"[\u4e00-\u9fff]", token):
                matched = token in haystack
            else:
                matched = token in english_words
            if matched:
                detected.add(domain)
                break
    return detected


def _default_forbidden_text_markers(
    title: str,
    resources: list[str],
    semantic_profile: dict[str, Any] | None = None,
    *,
    enable_builtin_domain_packs: bool = False,
) -> list[str]:
    profile_terms = semantic_forbidden_terms(semantic_profile)
    detected_domains = _detected_ai_domains(title, resources)
    markers: list[str] = list(AI_GENERIC_FORBIDDEN_TEXT_MARKERS)
    if profile_terms:
        markers.extend(profile_terms)
        return _normalize_text_list(markers, limit=80)
    if not enable_builtin_domain_packs:
        return _normalize_text_list(markers, limit=80)
    for domain, domain_markers in AI_DOMAIN_FORBIDDEN_TEXT_MARKERS.items():
        if domain in detected_domains:
            continue
        markers.extend(domain_markers)
    return _normalize_text_list(markers, limit=80)


def _default_ai_semantic_label_map(config: dict[str, Any], workspace_root: Path) -> dict[str, list[str]]:
    metadata = config.get("metadata", {}) or {}
    title = str(metadata.get("title", "") or "").strip() or "系统"
    manifest = _load_project_manifest_for_ai(config, workspace_root)
    semantic_profile = load_semantic_profile(config, workspace_root)
    use_builtin_packs = semantic_builtin_domain_packs_enabled(config, semantic_profile)
    resources = _project_resources_for_ai(
        manifest,
        semantic_profile,
        enable_builtin_domain_packs=use_builtin_packs,
    )
    entity_labels = [
        semantic_entity_label(semantic_profile, resource, AI_API_RESOURCE_LABELS.get(resource, resource) if use_builtin_packs else resource)
        for resource in resources
    ]
    function_labels: list[str] = []
    for resource in resources:
        profile_functions = semantic_entity_functions(semantic_profile, resource)
        if profile_functions:
            function_labels.extend(profile_functions)
        elif use_builtin_packs:
            function_labels.extend(AI_FUNCTION_LABELS_BY_RESOURCE.get(resource, (AI_API_RESOURCE_LABELS.get(resource, resource),)))
        else:
            label = semantic_entity_label(semantic_profile, resource, resource)
            function_labels.append(label)
    entity_labels = _normalize_text_list(entity_labels, limit=40)
    function_labels = _normalize_text_list(function_labels, limit=60)

    architecture_labels = _normalize_text_list(
        [
            "普通用户",
            "业务用户",
            "业务管理员",
            "系统管理员",
            "浏览器",
            "前端页面",
            "Vue前端",
            "Spring Boot服务",
            "接口控制器",
            "业务服务",
            "数据访问",
            "MySQL数据库",
            "登录认证",
            "账号管理服务",
            "角色权限服务",
            *[f"{label}服务" for label in function_labels[:12]],
            "用户表",
            "角色表",
            *[f"{label}表" for label in entity_labels[:12]],
        ],
        limit=60,
    )
    function_structure_labels = _normalize_text_list(
        [
            title,
            "系统管理",
            "基础信息管理",
            "业务处理",
            "内容管理",
            "查询统计",
            *function_labels,
        ],
        limit=80,
    )
    use_case_labels = _normalize_text_list(
        [
            "普通用户",
            "业务用户",
            "业务管理员",
            "系统管理员",
            "登录系统",
            "浏览信息",
            "查询记录",
            "提交申请",
            "管理用户",
            "管理基础信息",
            "处理业务记录",
            "发布通知",
            *function_labels[:20],
        ],
        limit=60,
    )
    flow_labels = _normalize_text_list(
        [
            "开始",
            "登录认证",
            "提交申请",
            "信息校验",
            "保存记录",
            "状态更新",
            "结果反馈",
            "结束",
            *function_labels[:20],
        ],
        limit=60,
    )
    result = {
        "3.1": use_case_labels,
        "4.1": architecture_labels,
        "4.3": flow_labels,
        "4.4": flow_labels,
        "4.5": flow_labels,
        "5.1": function_structure_labels,
    }
    figure_labels = (semantic_profile.get("figures") or {}).get("semantic_labels") if isinstance(semantic_profile.get("figures"), dict) else {}
    if isinstance(figure_labels, dict):
        for figure_no, labels in figure_labels.items():
            result[str(figure_no)] = _normalize_text_list([*result.get(str(figure_no), []), *labels], limit=80)
    return result


def default_ai_mainline_specs(config: dict[str, Any], workspace_root: Path) -> dict[str, dict[str, Any]]:
    metadata = config.get("metadata", {}) or {}
    title = str(metadata.get("title", "") or "").strip() or "系统"
    chain_platform = str(metadata.get("chain_platform", "") or "").strip().lower()
    chain_label = CHAIN_LABELS.get(chain_platform, chain_platform.upper()) if chain_platform else "普通信息系统"
    ref_map = _default_ai_reference_image_map()
    semantic_profile = load_semantic_profile(config, workspace_root)
    semantic_map = _default_ai_semantic_label_map(config, workspace_root)
    use_builtin_packs = semantic_builtin_domain_packs_enabled(config, semantic_profile)
    project_resources = _project_resources_for_ai(
        _load_project_manifest_for_ai(config, workspace_root),
        semantic_profile,
        enable_builtin_domain_packs=use_builtin_packs,
    )
    forbidden_text_markers = _default_forbidden_text_markers(
        title,
        project_resources,
        semantic_profile,
        enable_builtin_domain_packs=use_builtin_packs,
    )
    defaults: dict[str, dict[str, Any]] = {
        "3.1": {
            "figure_no": "3.1",
            "caption": "图3.1 系统用例图",
            "chapter": "第三章 需求分析",
            "intent": "绘制传统论文黑白 UML 用例图，围绕系统主参与者展开主要业务用例，并保留系统边界、参与者、椭圆用例和 include/extend 关系。",
            "diagram_type": "use_case",
            "style_notes": "必须保持论文用例图版式，不允许简化成概念树图；系统边界框、参与者小人、椭圆用例、虚线 include/extend 均应存在。",
        },
        "4.1": {
            "figure_no": "4.1",
            "caption": "图4.1 系统总体架构图",
            "chapter": "第四章 系统设计",
            "intent": f"绘制 {title} 的论文黑白总体架构图，自上而下展示用户层、前端层、服务层和数据支撑层，体现 {chain_label} 项目的真实分层。",
            "diagram_type": "architecture",
            "style_notes": "必须保持本科论文技术架构图风格：白底黑线、分层框、适中的层间距、无海报化装饰、无渐变。",
        },
        "4.3": {
            "figure_no": "4.3",
            "caption": "图4.3 核心业务流程图一",
            "chapter": "第四章 系统设计",
            "intent": "绘制论文黑白流程图，表达核心业务受理主流程，包含开始、处理步骤、判断节点、异常分支与结束。",
            "diagram_type": "flowchart",
            "style_notes": "必须保持论文流程图排版：开始/结束椭圆、处理矩形、判断菱形、黑白箭头线，不要做成泳道图、海报或 UI 示意图。",
        },
        "4.4": {
            "figure_no": "4.4",
            "caption": "图4.4 核心业务流程图二",
            "chapter": "第四章 系统设计",
            "intent": "绘制论文黑白流程图，表达权限校验与状态处理主流程，突出角色校验、处理结果和异常反馈。",
            "diagram_type": "flowchart",
            "style_notes": "必须保持论文流程图排版：开始/结束椭圆、处理矩形、判断菱形、黑白箭头线，不要做成泳道图、海报或 UI 示意图。",
        },
        "4.5": {
            "figure_no": "4.5",
            "caption": "图4.5 核心业务流程图三",
            "chapter": "第四章 系统设计",
            "intent": "绘制论文黑白流程图，表达查询、反馈与结果展示主流程，突出查询入口、结果生成和异常提示。",
            "diagram_type": "flowchart",
            "style_notes": "必须保持论文流程图排版：开始/结束椭圆、处理矩形、判断菱形、黑白箭头线，不要做成泳道图、海报或 UI 示意图。",
        },
        "5.1": {
            "figure_no": "5.1",
            "caption": "图5.1 系统功能结构图",
            "chapter": "第五章 系统实现",
            "intent": f"绘制 {title} 的论文黑白功能结构图，只允许三层结构：第一层为系统名称，第二层为一级功能模块，第三层为子功能点。",
            "diagram_type": "function_structure",
            "style_notes": "必须是标准三层功能结构图：顶层系统名称、中层一级功能模块、底层子功能模块；禁止增加角色层、技术层、数据层、权限层或额外分组层，禁止画成四层或多层结构。",
        },
    }
    for figure_no, spec in defaults.items():
        ref = ref_map.get(figure_no)
        spec["enabled"] = True
        spec["override_builtin"] = True
        spec["reference_guides"] = []
        spec["reference_images"] = [ref] if ref else []
        spec["semantic_labels"] = semantic_map.get(figure_no, [])
        spec["forbidden_text_markers"] = forbidden_text_markers
    return defaults


def _resolve_output_dir(workspace_root: Path, raw_output_dir: str) -> Path:
    path = Path(raw_output_dir)
    if path.is_absolute():
        return path
    return (workspace_root / path).resolve()


def _image_generation_config(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    resolved = dict(DEFAULT_IMAGE_GENERATION_CONFIG)
    resolved.update(config.get("image_generation") or {})
    resolved["output_dir_path"] = _resolve_output_dir(workspace_root, str(resolved["output_dir"]))
    resolved["timeout_sec"] = int(resolved.get("timeout_sec", 300) or 300)
    modalities = resolved.get("gemini_response_modalities") or ["IMAGE", "TEXT"]
    resolved["gemini_response_modalities"] = [str(item).strip().upper() for item in modalities if str(item).strip()]
    return resolved


def _guess_mime_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".png":
        return "image/png"
    if suffix in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    raise RuntimeError(f"unsupported reference image format: {path}")


def _normalize_reference_images(raw_items: Any, workspace_root: Path) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for raw in raw_items or []:
        if not isinstance(raw, dict):
            continue
        raw_path = str(raw.get("path", "") or "").strip()
        if not raw_path:
            continue
        path = Path(raw_path)
        resolved = path if path.is_absolute() else (workspace_root / path).resolve()
        normalized.append(
            {
                "path": make_relative(resolved, workspace_root),
                "abs_path": resolved,
                "role": str(raw.get("role", "") or "").strip(),
                "note": str(raw.get("note", "") or "").strip(),
                "mime_type": _guess_mime_type(resolved),
            }
        )
    return normalized


def _normalize_reference_guide_names(raw_items: Any) -> list[str]:
    normalized: list[str] = []
    for raw in raw_items or []:
        if isinstance(raw, str):
            name = raw.strip()
        elif isinstance(raw, dict):
            name = str(raw.get("name", "") or raw.get("guide", "") or "").strip()
        else:
            name = ""
        if name and name not in normalized:
            normalized.append(name)
    return normalized


def _normalize_ai_spec(figure_no: str, raw_spec: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    spec = dict(raw_spec)
    workspace_root = defaults["workspace_root"]
    return {
        "figure_no": figure_no,
        "caption": str(spec.get("caption", "") or "").strip(),
        "chapter": str(spec.get("chapter", "") or "").strip(),
        "intent": str(spec.get("intent", "") or "").strip(),
        "diagram_type": str(spec.get("diagram_type", "") or "").strip().lower(),
        "style_notes": str(spec.get("style_notes", "") or "").strip(),
        "enabled": bool(spec.get("enabled", True)),
        "override_builtin": bool(spec.get("override_builtin", False)),
        "model": str(spec.get("model", "") or defaults["default_model"]).strip(),
        "quality": str(spec.get("quality", "") or defaults["default_quality"]).strip(),
        "size": str(spec.get("size", "") or defaults["default_size"]).strip(),
        "prompt_override": str(spec.get("prompt_override", "") or "").strip(),
        "reference_guides": _normalize_reference_guide_names(spec.get("reference_guides") or []),
        "reference_images": _normalize_reference_images(spec.get("reference_images") or [], workspace_root),
        "semantic_labels": _normalize_text_list(spec.get("semantic_labels") or [], limit=100),
        "forbidden_text_markers": _normalize_text_list(spec.get("forbidden_text_markers") or [], limit=80),
    }


def _enabled_ai_specs(config: dict[str, Any], workspace_root: Path) -> dict[str, dict[str, Any]]:
    defaults = _image_generation_config(config, workspace_root)
    defaults["workspace_root"] = workspace_root
    if not defaults["enabled"]:
        return {}
    normalized: dict[str, dict[str, Any]] = {}
    auto_defaults = default_ai_mainline_specs(config, workspace_root)
    for figure_no, raw_spec in (config.get("ai_figure_specs") or {}).items():
        if not isinstance(raw_spec, dict):
            continue
        merged_spec = dict(auto_defaults.get(str(figure_no), {}))
        merged_spec.update(raw_spec)
        spec = _normalize_ai_spec(str(figure_no), merged_spec, defaults)
        if spec["enabled"]:
            normalized[spec["figure_no"]] = spec
    for figure_no, raw_spec in auto_defaults.items():
        if figure_no in normalized:
            continue
        spec = _normalize_ai_spec(str(figure_no), raw_spec, defaults)
        if spec["enabled"]:
            normalized[spec["figure_no"]] = spec
    return normalized


def _output_filename(figure_no: str) -> str:
    return f"fig{figure_no.replace('.', '-')}-ai.png"


def ai_figure_output_paths(config: dict[str, Any], workspace_root: Path, figure_no: str) -> tuple[str, Path]:
    settings = _image_generation_config(config, workspace_root)
    output_path = settings["output_dir_path"] / _output_filename(figure_no)
    output_rel = make_relative(output_path, workspace_root)
    return output_rel, output_path


def _prompt_manifest_path(config: dict[str, Any], workspace_root: Path) -> Path:
    settings = _image_generation_config(config, workspace_root)
    return settings["output_dir_path"] / "prompt_manifest.json"


def _prepare_summary_path(config: dict[str, Any], workspace_root: Path) -> Path:
    output_dir = workspace_root / config.get("build", {}).get("output_dir", "word_output")
    return output_dir / "ai_figure_prepare_summary.json"


def _load_prompt_manifest(config: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    manifest_path = _prompt_manifest_path(config, workspace_root)
    if not manifest_path.exists():
        return {
            "schema_version": AI_IMAGE_SCHEMA_VERSION,
            "figures": {},
        }
    return read_json(manifest_path)


def _prompt_entry_is_current_asset(prompt_entry: dict[str, Any], spec_hash: str) -> bool:
    if str(prompt_entry.get("spec_hash", "") or "").strip() != spec_hash:
        return False
    if str(prompt_entry.get("prompt_contract_version", "") or "").strip() != AI_FIGURE_PROMPT_CONTRACT_VERSION:
        return False
    status = str(prompt_entry.get("status", "") or "").strip()
    return status in {"generated", "updated", "cached"}


def _inspect_ai_png_asset(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(path),
        "exists": path.exists(),
        "ok": False,
        "reason": "missing-ai-image",
    }
    if not path.exists():
        return result

    size_bytes = path.stat().st_size
    result["size_bytes"] = size_bytes
    if size_bytes < AI_IMAGE_MIN_BYTES:
        result["reason"] = "low-quality-ai-image"
        result["detail"] = f"file is too small: {size_bytes} bytes < {AI_IMAGE_MIN_BYTES}"
        return result

    try:
        with Image.open(path) as image:
            image.load()
            result["format"] = str(image.format or "")
            width, height = image.size
            result["width"] = width
            result["height"] = height
            if width < AI_IMAGE_MIN_WIDTH or height < AI_IMAGE_MIN_HEIGHT:
                result["reason"] = "low-quality-ai-image"
                result["detail"] = (
                    f"image dimensions are too small: {width}x{height} < "
                    f"{AI_IMAGE_MIN_WIDTH}x{AI_IMAGE_MIN_HEIGHT}"
                )
                return result

            sample = image.convert("L")
            sample.thumbnail((256, 256))
            pixels = list(sample.getdata())
            if not pixels:
                result["reason"] = "invalid-ai-image"
                result["detail"] = "image has no readable pixels"
                return result
            dark_ratio = sum(1 for value in pixels if value < 245) / len(pixels)
            luma_stdev = statistics.pstdev(pixels)
            result["dark_pixel_ratio"] = round(dark_ratio, 6)
            result["luma_stdev"] = round(luma_stdev, 3)
            if dark_ratio < AI_IMAGE_MIN_DARK_PIXEL_RATIO:
                result["reason"] = "low-quality-ai-image"
                result["detail"] = (
                    f"image is nearly blank: dark_pixel_ratio={dark_ratio:.6f} "
                    f"< {AI_IMAGE_MIN_DARK_PIXEL_RATIO}"
                )
                return result
            if luma_stdev < AI_IMAGE_MIN_LUMA_STDEV:
                result["reason"] = "low-quality-ai-image"
                result["detail"] = (
                    f"image has too little visual variance: luma_stdev={luma_stdev:.3f} "
                    f"< {AI_IMAGE_MIN_LUMA_STDEV}"
                )
                return result
    except (OSError, UnidentifiedImageError) as exc:
        result["reason"] = "invalid-ai-image"
        result["detail"] = f"cannot read PNG: {exc}"
        return result

    result["ok"] = True
    result["reason"] = ""
    result["detail"] = ""
    return result


def _normalize_ai_image_to_png(path: Path) -> None:
    if not path.exists():
        return
    try:
        with Image.open(path) as image:
            image.load()
            image_format = str(image.format or "").upper()
            if image_format == "PNG":
                return
            normalized = image.convert("RGB")
            normalized.save(path, format="PNG")
    except (OSError, UnidentifiedImageError) as exc:
        raise RuntimeError(f"cannot normalize AI image to PNG at {path}: {exc}") from None


def _require_valid_ai_png_asset(path: Path, figure_no: str) -> dict[str, Any]:
    _normalize_ai_image_to_png(path)
    inspection = _inspect_ai_png_asset(path)
    if inspection["ok"]:
        return inspection
    detail = str(inspection.get("detail") or inspection.get("reason") or "invalid AI image")
    raise RuntimeError(f"AI figure {figure_no} failed quality gate at {path}: {detail}")


def _save_prompt_manifest(config: dict[str, Any], workspace_root: Path, manifest: dict[str, Any]) -> Path:
    manifest_path = _prompt_manifest_path(config, workspace_root)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(manifest_path, manifest)
    return manifest_path


def _reference_guide_prompt_block(guides: list[dict[str, Any]]) -> str:
    if not guides:
        return ""
    blocks: list[str] = []
    for index, guide in enumerate(guides, start=1):
        lines = [
            f"参考规范 {index}：{guide.get('guide_name', '') or 'unnamed-guide'}",
        ]
        guide_type = str(guide.get("guide_type", "") or "").strip()
        if guide_type:
            lines.append(f"类型：{guide_type}")
        summary = str(guide.get("summary", "") or "").strip()
        if summary:
            lines.append(f"摘要：{summary}")
        sections = [
            ("符号规范", guide.get("symbol_rules") or []),
            ("布局规范", guide.get("layout_rules") or []),
            ("关系规范", guide.get("relationship_rules") or []),
            ("文字规范", guide.get("text_rules") or []),
            ("禁止项", guide.get("forbidden_rules") or []),
            ("常见误判点", guide.get("common_failure_modes") or []),
        ]
        for label, items in sections:
            cleaned = [str(item).strip() for item in items if str(item).strip()]
            if cleaned:
                lines.append(f"{label}：" + "；".join(cleaned[:8]))
        prompt_fragments = guide.get("prompt_fragments") or {}
        for label, key in (
            ("Prompt 必须项", "must"),
            ("Prompt 禁止项", "avoid"),
            ("Prompt 布局项", "layout"),
            ("Prompt 风格项", "style"),
            ("Prompt 文字项", "text"),
        ):
            cleaned = [str(item).strip() for item in (prompt_fragments.get(key) or []) if str(item).strip()]
            if cleaned:
                lines.append(f"{label}：" + "；".join(cleaned[:8]))
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def _reference_image_prompt_block(spec: dict[str, Any]) -> str:
    reference_lines = []
    for index, ref in enumerate(spec.get("reference_images") or [], start=1):
        note = str(ref.get("note", "") or "").strip()
        role = str(ref.get("role", "") or "").strip()
        segments = [f"参考图{index}"]
        if role:
            segments.append(f"角色：{role}")
        if note:
            segments.append(f"要求：{note}")
        reference_lines.append("；".join(segments))
    if not reference_lines:
        return ""
    return "参考图使用说明：" + " | ".join(reference_lines)


def _semantic_label_prompt_block(spec: dict[str, Any]) -> str:
    labels = _normalize_text_list(spec.get("semantic_labels") or [], limit=100)
    forbidden = _normalize_text_list(spec.get("forbidden_text_markers") or [], limit=80)
    if not labels and not forbidden:
        return ""
    parts: list[str] = []
    if labels:
        parts.append(
            "项目语义白名单（强约束）：图内业务文本只能使用下列标签或由下列标签组成的极短短语；"
            "不得自行创造未列出的业务名、实体名、模块名或角色名。"
        )
        parts.append("允许标签：" + "、".join(labels))
        parts.append("使用方式：白名单是可选范围，不是要求全部放进图内；应按图型选择代表性标签，宁可少而清楚，不要过密拥挤。")
    if forbidden:
        parts.append("禁用文字：" + "、".join(forbidden))
        parts.append("如果参考图或模型联想中出现以上禁用文字，必须完全忽略，不能在结果图中出现。")
    parts.append("文本质量要求：不得生成错别字、乱码词、半截词、重复词、无意义词；所有框内标签必须完整居中且不压线。")
    return "\n".join(parts)


def _build_prompt(metadata: dict[str, Any], spec: dict[str, Any], reference_guides: list[dict[str, Any]] | None = None) -> str:
    reference_guides = reference_guides or []
    if spec["prompt_override"]:
        parts = [spec["prompt_override"]]
        semantic_block = _semantic_label_prompt_block(spec)
        if semantic_block:
            parts.append(semantic_block)
        guide_block = _reference_guide_prompt_block(reference_guides)
        if guide_block:
            parts.append(guide_block)
        image_block = _reference_image_prompt_block(spec)
        if image_block:
            parts.append(image_block)
        parts.append(_global_ai_figure_contract_block())
        return "\n\n".join(part for part in parts if part.strip())

    chain_platform = str(metadata.get("chain_platform", "") or "").strip().lower()
    chain_label = CHAIN_LABELS.get(chain_platform, chain_platform.upper()) if chain_platform else "普通信息系统"
    blockchain_enabled = bool(chain_platform)

    def _infer_diagram_type() -> str:
        explicit = spec.get("diagram_type", "")
        if explicit:
            return explicit
        text = f"{spec['caption']} {spec['intent']}".lower()
        if "用例图" in text or "use case" in text:
            return "use_case"
        if "功能结构图" in text or "功能模块图" in text or "模块结构图" in text:
            return "function_structure"
        if "时序图" in text or "sequence" in text:
            return "sequence"
        if "e-r" in text or "er图" in text or "实体关系图" in text:
            return "er"
        if "架构图" in text or "分层" in text or "architecture" in text:
            return "architecture"
        if "流程图" in text or "flow" in text:
            return "flowchart"
        return "generic_technical"

    diagram_type = _infer_diagram_type()

    parts = [
        "请绘制一张适用于计算机类毕业论文正文的规范技术图。",
        "这不是概念插画，也不是宣传海报，而是论文中的正式配图。",
        f"图题：{spec['caption']}",
        f"图类型：{diagram_type}",
        f"核心意图：{spec['intent']}",
        f"项目主题：{metadata.get('title', '')}",
        f"技术背景：{chain_label} 应用场景。",
    ]
    if spec["chapter"]:
        parts.append(f"所属章节：{spec['chapter']}")
    if reference_guides:
        parts.append("已附参考图规范摘要，请优先继承这些已抽取的符号、布局、关系和禁止项，不要退化成只看示例图像素。")
    if spec.get("reference_images"):
        parts.append("已附参考图，请只继承其布局组织、线框风格与模块分组方式，不要照搬旧图中的标题、噪点、装饰或错误文字。")
    semantic_block = _semantic_label_prompt_block(spec)
    if semantic_block:
        parts.append(semantic_block)
    parts.extend(
        [
            "总体版式：横向排版，主体居中，层次清楚，留白充足，适合直接插入 A4 论文页面。",
            _global_ai_figure_contract_block(),
            "统一风格：白色背景，黑色线条，线宽统一，二维平面技术图风格，像 UML 图、流程图、E-R 图或论文架构图。",
            "文字要求：使用简体中文标签，术语准确，文字数量精简，字号统一，保证图内文字清晰可读。",
            "禁止项：不要写实场景，不要人物插画，不要渐变背景，不要发光效果，不要 3D，不要卡通化，不要网页界面截图，不要代码块，不要大段说明文字，不要水印。",
            "版面禁项：不要在图内重复写图题，不要出现“第X章”“系统设计章”等章节字样，不要添加左侧或右侧辅助栏、竖排分区标签、边缘装饰标签或无关说明框。",
            "画布边缘要求：图像四周保持空白，不要生成页眉、页脚、论文题目、章节标题、横向分隔线、图号标题、Fig.、Figure 或任何边缘说明文字。",
            "语言约束：除确实不可替代的技术专名外，全图仅使用简体中文，不要英文，不要中英混排，不要出现 Yes、No、End、Display、trace code 等英文流程词。",
        ]
    )

    if diagram_type == "use_case":
        parts.extend(
            [
                "图形规范：按照 UML 用例图绘制。",
                "参与者使用小人图标，系统边界使用大矩形框，用例使用椭圆。",
                "关系规范：普通关联用实线，<<include>> 和 <<extend>> 用虚线箭头，并清楚标注关系字样。",
                "布局要求：参与者分布在系统边界左右两侧，用例在系统边界内按角色分组排布，避免交叉线。",
            ]
        )
    elif diagram_type == "function_structure":
        parts.extend(
            [
                "图形规范：绘制标准三层树状功能结构图。",
                "层级硬约束：全图只能有三层，从上到下依次是：第一层系统名称；第二层一级功能模块；第三层子功能点。",
                "禁止层级：不得增加角色层、用户层、技术层、数据层、权限层、说明层或额外分组层；不得画成四层或多层功能结构图。",
                "顶层要求：只放一个系统名称矩形框，居中显示。",
                "中层要求：只放一级功能模块，横向展开并连接到顶层；一级模块标签应来自项目语义白名单中的模块类标签。",
                "底层要求：只放子功能点，排列在对应一级模块下方；子功能点不得再向下拆分。",
                "连线要求：只使用系统名称到一级模块、一级模块到子功能点两级正交连线；不得再从子功能点向下连线。",
                "布局要求：整体左右均衡，模块间距一致，类似毕业论文中的标准三层功能架构图。",
                "模块约束：同一个子功能标签最多出现一次；一级模块与子模块必须来自项目语义白名单，不得混入其他业务域。",
                "可读性约束：子模块数量较多时优先分组和换行，不得把文字挤出框外或生成被裁切的右侧模块。",
            ]
        )
    elif diagram_type == "flowchart":
        parts.extend(
            [
                "图形规范：按照标准流程图绘制。",
                "开始/结束使用椭圆，处理步骤使用矩形，条件判断使用菱形，流程方向使用箭头。",
                "布局要求：以自上而下主流程为主，分支判断清晰，必要时标注“是/否”等判断结果。",
                "视觉要求：形状边框统一，节点对齐，不使用装饰性颜色。",
                (
                    "抽象要求：如果流程涉及多个业务阶段或链上链下协同，不要把每个微观操作都展开成独立节点，应合并重复步骤，只保留论文需要表达的主线流程。"
                    if blockchain_enabled
                    else "抽象要求：如果流程涉及多个业务阶段、审批状态或数据状态变化，不要把每个微观操作都展开成独立节点，应合并重复步骤，只保留论文需要表达的主线流程。"
                ),
                "密度要求：节点总数应控制在适合单页论文插图阅读的范围内，避免过密排布；当信息较多时，宁可适度抽象，也不要把文本挤满整张图。",
                "文案要求：单个节点文字尽量精炼，优先使用短语级标签，不要在节点内堆叠过长的字段说明、参数列表或重复性的“生成ID/写入链上/返回结果”等细节。",
                "边界要求：流程图主体之外不要再加论文页眉、页脚、顶端标题行、底部图题行或侧边泳道装饰标签；如果需要分区，只能在图内部使用简短中文分组标题。",
            ]
        )
    elif diagram_type == "sequence":
        parts.extend(
            [
                "图形规范：按照 UML 时序图绘制。",
                "顶部排列参与者或系统组件，下面是垂直生命线和激活条。",
                "消息调用使用水平实线箭头，返回使用虚线箭头，时间顺序从上到下。",
                "布局要求：生命线间距均匀，消息文本贴近对应箭头，整体像规范的软件工程时序图。",
            ]
        )
    elif diagram_type == "er":
        parts.extend(
            [
                "图形规范：按照 Chen 风格 E-R 图绘制。",
                "实体使用矩形，关系使用菱形，属性使用椭圆，主键属性可通过位置或强调方式突出。",
                "关系线上标注 1、n 等基数，结构层次清楚，避免属性重叠。",
                "视觉要求：白底黑线，学术数据库设计图风格，不要拟物数据库插画。",
            ]
        )
    elif diagram_type == "architecture":
        parts.extend(
            [
                "图形规范：绘制系统架构图或技术分层图。",
                "采用分层结构，自上而下展示用户层、前端层、服务层、数据层或其他合理层次。",
                "每层中的组件使用矩形框分组，连线清晰表达依赖和数据流向。",
                "允许少量不可替代的框内英文技术名，但整体仍应以白底黑框、论文技术图风格为主，不要做成宣传海报。",
                "语义约束：组件、表名和模块名只能来自项目语义白名单；不得出现禁用文字或与当前项目无关的其他系统业务。",
                "完整性约束：禁止使用省略号、三个点、其他模块、其它模块、更多服务、占位框或空框；如果空间不足，减少框数量而不是用省略号代替。",
                "服务层建议：优先明确展示登录认证、账号管理服务、角色权限服务以及项目语义白名单中的代表性业务服务。",
            ]
        )
    else:
        parts.extend(
            [
                "图形规范：请按照论文技术图的表达方式组织框、线、箭头和标签，不要输出概念插画。",
                "布局要求：优先使用规则网格、树形、分层或顺序布局，使结构一眼可读。",
            ]
        )

    if spec.get("style_notes"):
        parts.append(f"补充风格要求：{spec['style_notes']}")
    guide_block = _reference_guide_prompt_block(reference_guides)
    if guide_block:
        parts.append("参考图规范摘要：\n" + guide_block)
    if spec.get("reference_images"):
        image_block = _reference_image_prompt_block(spec)
        if image_block:
            parts.append(image_block)
    return "\n".join(part for part in parts if part.strip())


def _spec_hash(
    settings: dict[str, Any],
    metadata: dict[str, Any],
    spec: dict[str, Any],
    prompt: str,
    reference_guides: list[dict[str, Any]] | None = None,
) -> str:
    reference_guides = reference_guides or []
    reference_payload: list[dict[str, Any]] = []
    for ref in spec.get("reference_images") or []:
        abs_path = Path(ref["abs_path"])
        content_hash = hashlib.sha1(abs_path.read_bytes()).hexdigest()[:16] if abs_path.exists() else "missing"
        reference_payload.append(
            {
                "path": str(ref.get("path", "") or ""),
                "role": str(ref.get("role", "") or ""),
                "note": str(ref.get("note", "") or ""),
                "content_hash": content_hash,
            }
        )
    guide_payload = [
        {
            "guide_name": str(guide.get("guide_name", "") or ""),
            "guide_type": str(guide.get("guide_type", "") or ""),
            "summary": str(guide.get("summary", "") or ""),
            "spec_hash": str(guide.get("spec_hash", "") or ""),
        }
        for guide in reference_guides
    ]
    payload = {
        "schema_version": AI_IMAGE_SCHEMA_VERSION,
        "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
        "provider": settings["provider"],
        "base_url": settings["base_url"],
        "response_format": settings["response_format"],
        "gemini_image_size": settings.get("gemini_image_size", ""),
        "gemini_response_modalities": settings.get("gemini_response_modalities", []),
        "figure_no": spec["figure_no"],
        "caption": spec["caption"],
        "chapter": spec["chapter"],
        "intent": spec["intent"],
        "model": spec["model"],
        "quality": spec["quality"],
        "size": spec["size"],
        "override_builtin": spec["override_builtin"],
        "reference_guides": guide_payload,
        "reference_images": reference_payload,
        "semantic_labels": spec.get("semantic_labels") or [],
        "forbidden_text_markers": spec.get("forbidden_text_markers") or [],
        "project_title": metadata.get("title", ""),
        "chain_platform": metadata.get("chain_platform", ""),
        "prompt": prompt,
    }
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(serialized.encode("utf-8")).hexdigest()[:16]


def _validate_prepare_request(
    config: dict[str, Any],
    workspace_root: Path,
    selected_figures: list[str] | None,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    settings = _image_generation_config(config, workspace_root)
    if not settings["enabled"]:
        raise RuntimeError("image_generation.enabled is false; enable it in workspace config before running prepare-ai-figures")
    if settings["provider"] not in SUPPORTED_PROVIDERS:
        raise RuntimeError(f"unsupported image_generation.provider: {settings['provider']}")

    enabled_specs = _enabled_ai_specs(config, workspace_root)
    if not enabled_specs:
        raise RuntimeError("no enabled ai_figure_specs found in workspace config")

    requested = set(selected_figures or [])
    unknown = sorted(requested - set(enabled_specs))
    if unknown:
        raise RuntimeError(f"unknown or disabled ai figure specs: {', '.join(unknown)}")

    filtered = {
        figure_no: spec
        for figure_no, spec in enabled_specs.items()
        if not requested or figure_no in requested
    }
    for figure_no, spec in filtered.items():
        if not spec["caption"]:
            raise RuntimeError(f"ai_figure_specs.{figure_no}.caption is required")
        if not spec["prompt_override"] and not spec["intent"]:
            raise RuntimeError(f"ai_figure_specs.{figure_no}.intent is required when prompt_override is empty")
        if figure_no in BUILTIN_GENERATED_FIGURE_NUMBERS and not spec["override_builtin"]:
            raise RuntimeError(
                f"ai_figure_specs.{figure_no} conflicts with a built-in generated figure; set override_builtin=true to replace it"
            )
        for ref in spec.get("reference_images") or []:
            if not Path(ref["abs_path"]).exists():
                raise RuntimeError(
                    f"ai_figure_specs.{figure_no}.reference_images path does not exist: {ref['path']}"
                )
        spec["reference_guide_payloads"] = load_reference_guides_for_names(
            config,
            workspace_root,
            spec.get("reference_guides") or [],
        )

    return settings, filtered


def _api_key(settings: dict[str, Any]) -> str:
    env_name = str(settings.get("api_key_env", "") or "").strip()
    if not env_name:
        raise RuntimeError("image_generation.api_key_env is empty")
    api_key = os.environ.get(env_name, "").strip()
    if not api_key:
        raise RuntimeError(f"missing API key environment variable: {env_name}")
    return api_key


def _provider_kind(settings: dict[str, Any]) -> str:
    provider = str(settings.get("provider", "") or "").strip().lower()
    if provider == "zetatechs":
        return "openai-image"
    if provider == "zetatechs-openai-image":
        return "openai-image"
    if provider == "zetatechs-gemini":
        return "gemini"
    raise RuntimeError(f"unsupported image_generation.provider: {settings['provider']}")


def _zetatechs_root_base_url(settings: dict[str, Any]) -> str:
    base_url = str(settings.get("base_url", "") or "").rstrip("/")
    for suffix in ("/v1", "/v1beta"):
        if base_url.endswith(suffix):
            return base_url[: -len(suffix)]
    return base_url


def _openai_image_endpoint(settings: dict[str, Any]) -> str:
    base_url = str(settings.get("base_url", "") or "").rstrip("/")
    if base_url.endswith("/images/generations"):
        return base_url
    if base_url.endswith("/v1"):
        return base_url + "/images/generations"
    return _zetatechs_root_base_url(settings) + "/v1/images/generations"


def _openai_image_edits_endpoint(settings: dict[str, Any]) -> str:
    base_url = str(settings.get("base_url", "") or "").rstrip("/")
    if base_url.endswith("/images/edits"):
        return base_url
    if base_url.endswith("/v1"):
        return base_url + "/images/edits"
    return _zetatechs_root_base_url(settings) + "/v1/images/edits"


def _gemini_generate_content_endpoint(settings: dict[str, Any], api_key: str, model: str) -> str:
    root = _zetatechs_root_base_url(settings)
    return f"{root}/v1beta/models/{quote(model, safe='')}:generateContent?key={quote(api_key, safe='')}"


def _redact_url_secret(url: str) -> str:
    text = str(url or "")
    return re.sub(r"([?&]key=)[^&]*", r"\1<redacted>", text)


def _request_openai_image(settings: dict[str, Any], api_key: str, spec: dict[str, Any], prompt: str) -> tuple[bytes, str]:
    endpoint = _openai_image_endpoint(settings)
    payload = {
        "model": spec["model"],
        "prompt": prompt,
        "quality": spec["quality"],
        "size": spec["size"],
        "n": 1,
    }
    response_format = str(settings.get("response_format", "") or "").strip()
    if response_format:
        payload["response_format"] = response_format

    def _send_request(request_payload: dict[str, Any]) -> bytes:
        request = Request(
            endpoint,
            data=json.dumps(request_payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "thesis-materials-workflow/ai-image/1.0",
            },
            method="POST",
        )
        with urlopen(request, timeout=settings["timeout_sec"]) as response:
            return response.read()

    try:
        raw = _send_request(payload)
    except HTTPError as exc:
        body_bytes = exc.read()
        try:
            body = json.loads(body_bytes.decode("utf-8"))
        except json.JSONDecodeError:
            raise
        error = body.get("error") or {}
        message = str(error.get("message", "") or "")
        param = str(error.get("param", "") or "")
        if "not supported model for image generation" in message:
            raise RuntimeError(
                f"provider does not support image model '{spec['model']}' on {endpoint}; "
                "the current Zetatechs OpenAI image endpoint accepts dedicated image models such as gpt-image-1, "
                "while Gemini image-preview models need a different Gemini Generate Content flow"
            ) from None
        if exc.code != 400 or "response_format" not in payload:
            raise
        if param != "response_format" and "response_format" not in message:
            raise
        retry_payload = dict(payload)
        retry_payload.pop("response_format", None)
        raw = _send_request(retry_payload)

    body = json.loads(raw.decode("utf-8"))
    data = list(body.get("data") or [])
    if not data:
        raise RuntimeError("ai image API returned no data items")
    item = data[0]
    revised_prompt = str(item.get("revised_prompt", "") or "").strip()
    b64_json = str(item.get("b64_json", "") or "").strip()
    if b64_json:
        return base64.b64decode(b64_json), revised_prompt
    url = str(item.get("url", "") or "").strip()
    if not url:
        raise RuntimeError("ai image API returned neither b64_json nor url")
    download_req = Request(url, headers={"User-Agent": "thesis-materials-workflow/ai-image/1.0"})
    with urlopen(download_req, timeout=settings["timeout_sec"]) as response:
        return response.read(), revised_prompt


def _request_openai_image_edit(settings: dict[str, Any], api_key: str, spec: dict[str, Any], prompt: str) -> tuple[bytes, str]:
    refs = list(spec.get("reference_images") or [])
    if not refs:
        raise RuntimeError("reference_images is required for OpenAI image edit requests")
    boundary = "----workflowbundleformboundary7e9c5f1d"
    endpoint = _openai_image_edits_endpoint(settings)
    fields: list[tuple[str, str | bytes, str | None]] = [
        ("model", spec["model"], None),
        ("prompt", prompt, None),
        ("quality", spec["quality"], None),
    ]
    size = str(spec.get("size", "") or "").strip()
    if size:
        fields.append(("size", size, None))
    for ref in refs:
        ref_path = Path(ref["abs_path"])
        fields.append(("image[]", ref_path.read_bytes(), ref_path.name))
    body = io.BytesIO()
    for name, value, filename in fields:
        body.write(f"--{boundary}\r\n".encode("utf-8"))
        if filename:
            mime = _guess_mime_type(Path(filename))
            body.write(
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode("utf-8")
            )
            body.write(f"Content-Type: {mime}\r\n\r\n".encode("utf-8"))
            assert isinstance(value, bytes)
            body.write(value)
            body.write(b"\r\n")
        else:
            body.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
            body.write(str(value).encode("utf-8"))
            body.write(b"\r\n")
    body.write(f"--{boundary}--\r\n".encode("utf-8"))
    request = Request(
        endpoint,
        data=body.getvalue(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "thesis-materials-workflow/ai-image/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=settings["timeout_sec"]) as response:
            raw = response.read()
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"openai image edit failed ({exc.code}) on {endpoint}: {body}") from None

    payload = json.loads(raw.decode("utf-8"))
    data = list(payload.get("data") or [])
    if not data:
        raise RuntimeError("ai image edit API returned no data items")
    item = data[0]
    revised_prompt = str(item.get("revised_prompt", "") or "").strip()
    b64_json = str(item.get("b64_json", "") or "").strip()
    if b64_json:
        return base64.b64decode(b64_json), revised_prompt
    url = str(item.get("url", "") or "").strip()
    if not url:
        raise RuntimeError("ai image edit API returned neither b64_json nor url")
    download_req = Request(url, headers={"User-Agent": "thesis-materials-workflow/ai-image/1.0"})
    with urlopen(download_req, timeout=settings["timeout_sec"]) as response:
        return response.read(), revised_prompt


def _gemini_aspect_ratio(size: str) -> str:
    match = re.fullmatch(r"\s*(\d+)\s*x\s*(\d+)\s*", str(size or ""))
    if not match:
        return "4:3"
    width = int(match.group(1))
    height = int(match.group(2))
    if width <= 0 or height <= 0:
        return "4:3"

    def _gcd(a: int, b: int) -> int:
        while b:
            a, b = b, a % b
        return a

    divisor = _gcd(width, height)
    return f"{width // divisor}:{height // divisor}"


def _request_gemini_generate_content(settings: dict[str, Any], api_key: str, spec: dict[str, Any], prompt: str) -> tuple[bytes, str]:
    endpoint = _gemini_generate_content_endpoint(settings, api_key, spec["model"])
    parts: list[dict[str, Any]] = [{"text": prompt}]
    for index, ref in enumerate(spec.get("reference_images") or [], start=1):
        note = str(ref.get("note", "") or "").strip()
        role = str(ref.get("role", "") or "").strip()
        intro_segments = [f"参考图 {index}"]
        if role:
            intro_segments.append(f"角色：{role}")
        if note:
            intro_segments.append(f"说明：{note}")
        parts.append({"text": "；".join(intro_segments)})
        parts.append(
            {
                "inlineData": {
                    "mimeType": str(ref.get("mime_type", "") or "image/png"),
                    "data": base64.b64encode(Path(ref["abs_path"]).read_bytes()).decode("utf-8"),
                }
            }
        )
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": parts,
            }
        ],
        "generationConfig": {
            "responseModalities": settings.get("gemini_response_modalities") or ["IMAGE", "TEXT"],
            "imageConfig": {
                "aspectRatio": _gemini_aspect_ratio(spec["size"]),
                "image_size": str(settings.get("gemini_image_size", "1K") or "1K"),
            },
        },
    }
    request = Request(
        endpoint,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "thesis-materials-workflow/ai-image/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=settings["timeout_sec"]) as response:
            raw = response.read()
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        safe_endpoint = _redact_url_secret(endpoint)
        raise RuntimeError(f"gemini image generation failed ({exc.code}) on {safe_endpoint}: {body}") from None

    body = json.loads(raw.decode("utf-8"))
    candidates = list(body.get("candidates") or [])
    if not candidates:
        raise RuntimeError("gemini API returned no candidates")

    revised_lines: list[str] = []
    for candidate in candidates:
        content = candidate.get("content") or {}
        parts = list(content.get("parts") or [])
        for part in parts:
            inline = part.get("inlineData") or part.get("inline_data") or {}
            data = str(inline.get("data", "") or "").strip()
            if data:
                text = "\n".join(line for line in revised_lines if line.strip()).strip()
                return base64.b64decode(data), text
            text = str(part.get("text", "") or "").strip()
            if text:
                revised_lines.append(text)

    raise RuntimeError("gemini API returned no inline image data")


def _request_generation(settings: dict[str, Any], api_key: str, spec: dict[str, Any], prompt: str) -> tuple[bytes, str]:
    provider = _provider_kind(settings)
    if provider == "gemini":
        return _request_gemini_generate_content(settings, api_key, spec, prompt)
    if spec.get("reference_images"):
        return _request_openai_image_edit(settings, api_key, spec, prompt)
    return _request_openai_image(settings, api_key, spec, prompt)


def _is_retryable_generation_error(exc: Exception) -> bool:
    if isinstance(exc, HTTPError):
        return exc.code == 429 or 500 <= exc.code < 600
    message = str(exc)
    retryable_markers = (
        "returned no inline image data",
        "returned no candidates",
        "timed out",
        "temporarily unavailable",
        "connection reset",
        "remote end closed connection",
    )
    return any(marker in message.lower() for marker in retryable_markers)


def _request_generation_with_retry(
    settings: dict[str, Any],
    api_key: str,
    spec: dict[str, Any],
    prompt: str,
) -> tuple[bytes, str, int]:
    last_exc: Exception | None = None
    for attempt in range(1, AI_GENERATION_MAX_ATTEMPTS + 1):
        try:
            image_bytes, revised_prompt = _request_generation(settings, api_key, spec, prompt)
            return image_bytes, revised_prompt, attempt
        except Exception as exc:
            last_exc = exc
            if attempt >= AI_GENERATION_MAX_ATTEMPTS or not _is_retryable_generation_error(exc):
                raise
            time.sleep(AI_GENERATION_RETRY_DELAY_SEC * attempt)
    raise RuntimeError(f"AI generation failed after retries: {last_exc}")


def ai_override_blocking_entries(config_path: Path) -> list[dict[str, Any]]:
    ctx = load_workspace_context(config_path)
    config = ctx["config"]
    workspace_root = ctx["workspace_root"]
    entries: list[dict[str, Any]] = []
    for entry in resolved_ai_figure_entries(config, workspace_root).values():
        if not entry["builtin_override"]:
            continue
        has_non_asset_blocker = False
        for guide_entry in entry["blocking_entries"]:
            if guide_entry["reason"] == "missing-ai-image":
                continue
            has_non_asset_blocker = True
            entries.append(
                {
                    "figure_no": entry["figure_no"],
                    "caption": entry["caption"],
                    "expected_path": guide_entry["expected_path"],
                    "guide_name": guide_entry.get("guide_name", ""),
                    "reason": guide_entry["reason"],
                }
            )
        if has_non_asset_blocker or entry["output_path"].exists():
            if (
                (not has_non_asset_blocker)
                and entry["output_path"].exists()
                and not entry.get("prompt_manifest_current", False)
            ):
                entries.append(
                    {
                        "figure_no": entry["figure_no"],
                        "caption": entry["caption"],
                        "expected_path": entry["path"],
                        "reason": "stale-ai-image",
                    }
                )
            elif (
                (not has_non_asset_blocker)
                and entry["output_path"].exists()
                and not entry.get("asset_quality_ok", False)
            ):
                entries.append(
                    {
                        "figure_no": entry["figure_no"],
                        "caption": entry["caption"],
                        "expected_path": entry["path"],
                        "reason": entry.get("asset_quality_reason") or "low-quality-ai-image",
                        "detail": entry.get("asset_quality_detail") or "",
                    }
                )
            continue
        entries.append(
            {
                "figure_no": entry["figure_no"],
                "caption": entry["caption"],
                "expected_path": entry["path"],
                "reason": "missing-ai-image",
            }
        )
    return entries


def resolved_ai_figure_entries(config: dict[str, Any], workspace_root: Path) -> dict[str, dict[str, Any]]:
    settings = _image_generation_config(config, workspace_root)
    metadata = config.get("metadata", {}) or {}
    prompt_manifest = _load_prompt_manifest(config, workspace_root)
    prompt_entries = prompt_manifest.get("figures") or {}
    entries: dict[str, dict[str, Any]] = {}
    for spec in _enabled_ai_specs(config, workspace_root).values():
        figure_no = spec["figure_no"]
        guide_blocking_entries = reference_guide_dependency_entries(config, workspace_root, spec.get("reference_guides") or [])
        output_rel, output_path = ai_figure_output_paths(config, workspace_root, figure_no)
        builtin_override = bool(spec["override_builtin"] and figure_no in BUILTIN_GENERATED_FIGURE_NUMBERS)
        blocking_entries: list[dict[str, Any]] = list(guide_blocking_entries)
        blocking_reason = ""
        prompt = ""
        spec_hash = ""
        prompt_manifest_current = False
        asset_quality = _inspect_ai_png_asset(output_path)

        if figure_no in BUILTIN_GENERATED_FIGURE_NUMBERS and not spec["override_builtin"]:
            blocking_reason = "builtin-conflict-without-override"
            blocking_entries.append(
                {
                    "figure_no": figure_no,
                    "expected_path": output_rel,
                    "reason": blocking_reason,
                }
            )
        elif guide_blocking_entries:
            blocking_reason = str(guide_blocking_entries[0].get("reason", "") or "missing-reference-guide")
        else:
            reference_guides = load_reference_guides_for_names(config, workspace_root, spec.get("reference_guides") or [])
            prompt = _build_prompt(metadata, spec, reference_guides)
            spec_hash = _spec_hash(settings, metadata, spec, prompt, reference_guides)
            prompt_entry = prompt_entries.get(figure_no) if isinstance(prompt_entries, dict) else {}
            prompt_manifest_current = _prompt_entry_is_current_asset(
                prompt_entry if isinstance(prompt_entry, dict) else {},
                spec_hash,
            )
            if not output_path.exists():
                blocking_reason = "missing-ai-image"
                blocking_entries.append(
                    {
                        "figure_no": figure_no,
                        "expected_path": output_rel,
                        "reason": blocking_reason,
                    }
                )
            elif not asset_quality.get("ok"):
                blocking_reason = str(asset_quality.get("reason") or "low-quality-ai-image")
                blocking_entries.append(
                    {
                        "figure_no": figure_no,
                        "expected_path": output_rel,
                        "reason": blocking_reason,
                        "detail": str(asset_quality.get("detail") or ""),
                    }
                )

        entries[figure_no] = {
            "figure_no": figure_no,
            "caption": spec["caption"],
            "chapter": spec["chapter"],
            "intent": spec["intent"],
            "diagram_type": spec["diagram_type"],
            "path": output_rel,
            "output_path": output_path,
            "renderer": "ai-image",
            "override_builtin": bool(spec["override_builtin"]),
            "builtin_override": builtin_override,
            "spec_hash": spec_hash,
            "prompt": prompt,
            "semantic_labels": spec.get("semantic_labels") or [],
            "forbidden_text_markers": spec.get("forbidden_text_markers") or [],
            "prompt_manifest_current": prompt_manifest_current,
            "asset_quality": asset_quality,
            "asset_quality_ok": bool(asset_quality.get("ok")),
            "asset_quality_reason": str(asset_quality.get("reason") or ""),
            "asset_quality_detail": str(asset_quality.get("detail") or ""),
            "ready": not blocking_entries and output_path.exists() and prompt_manifest_current and bool(asset_quality.get("ok")),
            "blocking_reason": blocking_reason,
            "blocking_entries": blocking_entries,
        }
    return entries


def ai_override_map(config: dict[str, Any], workspace_root: Path) -> dict[str, dict[str, Any]]:
    overrides: dict[str, dict[str, Any]] = {}
    for entry in resolved_ai_figure_entries(config, workspace_root).values():
        if not entry["builtin_override"] or not entry["ready"]:
            continue
        overrides[entry["figure_no"]] = {
            "figure_no": entry["figure_no"],
            "caption": entry["caption"],
            "path": entry["path"],
            "output_path": entry["output_path"],
            "renderer": entry["renderer"],
            "spec_hash": entry["spec_hash"],
        }
    return overrides


def run_prepare_ai_figures(
    config_path: Path,
    selected_figures: list[str] | None = None,
    *,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    ctx = load_workspace_context(config_path)
    config = ctx["config"]
    workspace_root = ctx["workspace_root"]
    metadata = config.get("metadata", {}) or {}

    settings, specs = _validate_prepare_request(config, workspace_root, selected_figures)
    settings["output_dir_path"].mkdir(parents=True, exist_ok=True)
    prompt_manifest = _load_prompt_manifest(config, workspace_root)
    prompt_entries = dict(prompt_manifest.get("figures") or {})
    prompt_manifest_path = _prompt_manifest_path(config, workspace_root)
    summary_path = _prepare_summary_path(config, workspace_root)

    api_key = ""
    processed: list[dict[str, Any]] = []

    def write_checkpoint() -> None:
        prompt_manifest_payload = {
            "schema_version": AI_IMAGE_SCHEMA_VERSION,
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "provider": settings["provider"],
            "base_url": settings["base_url"],
            "output_dir": make_relative(settings["output_dir_path"], workspace_root),
            "figures": prompt_entries,
        }
        _save_prompt_manifest(config, workspace_root, prompt_manifest_payload)
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary = {
            "schema_version": AI_IMAGE_SCHEMA_VERSION,
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "config_path": str(ctx["config_path"]),
            "provider": settings["provider"],
            "base_url": settings["base_url"],
            "dry_run": dry_run,
            "force": force,
            "prepared_figures": processed,
            "prompt_manifest_json": str(prompt_manifest_path),
        }
        write_json(summary_path, summary)

    for figure_no in sorted(specs):
        spec = specs[figure_no]
        reference_guides = list(spec.get("reference_guide_payloads") or [])
        prompt = _build_prompt(metadata, spec, reference_guides)
        spec_hash = _spec_hash(settings, metadata, spec, prompt, reference_guides)
        output_rel, output_path = ai_figure_output_paths(config, workspace_root, figure_no)
        existing_manifest = prompt_entries.get(figure_no, {})
        status = "generated"
        revised_prompt = str(existing_manifest.get("revised_prompt", "") or "").strip()
        generation_attempts = 0

        if dry_run:
            status = "dry-run"
        elif (not force) and output_path.exists() and _prompt_entry_is_current_asset(existing_manifest, spec_hash):
            _require_valid_ai_png_asset(output_path, figure_no)
            status = "cached"
        else:
            if not api_key:
                api_key = _api_key(settings)
            image_bytes, revised_prompt, generation_attempts = _request_generation_with_retry(settings, api_key, spec, prompt)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(image_bytes)
            _require_valid_ai_png_asset(output_path, figure_no)
            status = "updated" if output_path.exists() and existing_manifest else "generated"

        prompt_entry = {
            "figure_no": figure_no,
            "caption": spec["caption"],
            "chapter": spec["chapter"],
            "intent": spec["intent"],
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "override_builtin": spec["override_builtin"],
            "model": spec["model"],
            "quality": spec["quality"],
            "size": spec["size"],
            "reference_guides": [
                {
                    "guide_name": str(guide.get("guide_name", "") or ""),
                    "guide_type": str(guide.get("guide_type", "") or ""),
                    "spec_hash": str(guide.get("spec_hash", "") or ""),
                }
                for guide in reference_guides
            ],
            "reference_images": [
                {
                    "path": str(ref.get("path", "") or ""),
                    "role": str(ref.get("role", "") or ""),
                    "note": str(ref.get("note", "") or ""),
                }
                for ref in spec.get("reference_images") or []
            ],
            "semantic_labels": spec.get("semantic_labels") or [],
            "forbidden_text_markers": spec.get("forbidden_text_markers") or [],
            "prompt": prompt,
            "revised_prompt": revised_prompt,
            "path": output_rel,
            "spec_hash": spec_hash,
            "status": status,
            "generation_attempts": generation_attempts,
        }
        prompt_entries[figure_no] = prompt_entry
        processed.append(prompt_entry)
        write_checkpoint()

    return {
        "config_path": str(ctx["config_path"]),
        "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
        "output_dir": str(settings["output_dir_path"]),
        "prepared_figures": processed,
        "prompt_manifest_json": str(prompt_manifest_path),
        "summary_json": str(summary_path),
        "dry_run": dry_run,
    }
