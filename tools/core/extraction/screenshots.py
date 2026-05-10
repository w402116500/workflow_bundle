from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable

from core.extraction.specs import IMAGE_EXTENSIONS
from core.figures.page_screenshots import (
    resolve_chapter5_workspace_target,
)
from core.extraction.screenshot_profiles import (
    canonical_health_record_screenshot_profile,
    legacy_screenshot_profile,
)


def scan_image_candidates(project_root: Path, *, make_relative) -> list[Path]:
    roots = [
        project_root / ".runtime" / "test-artifacts",
        project_root / "assets",
        project_root / "docs" / "images",
        project_root / "images",
        project_root / "backend" / "storage" / "uploads",
    ]
    images: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        images.extend(path for path in root.rglob("*") if path.suffix.lower() in IMAGE_EXTENSIONS)
    images.extend(path for path in project_root.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS)
    unique: list[Path] = []
    seen: set[str] = set()
    for path in images:
        rel = make_relative(path, project_root)
        if rel in seen:
            continue
        seen.add(rel)
        unique.append(path)
    return sorted(unique)


def prettify_image_title(path: Path) -> str:
    title = path.stem.replace("-", " ").replace("_", " ").strip()
    title = re.sub(r"\s+", " ", title)
    return title or path.name


def test_screenshot_profile(path: Path, *, enable_builtin_domain_packs: bool = False) -> dict[str, Any]:
    stem = path.stem.lower()
    profile = {
        "title": prettify_image_title(path),
        "chapters": ["05-系统实现.md", "06-系统测试.md"],
        "sections": ["5 系统实现", "6.2 功能测试"],
        "selection_score": 50,
        "selection_group": "runtime-flow",
        "auto_select": True,
    }

    if enable_builtin_domain_packs:
        health_record_update = canonical_health_record_screenshot_profile(stem)
        if health_record_update:
            profile.update(health_record_update)
        else:
            legacy_update = legacy_screenshot_profile(stem)
            if legacy_update:
                profile.update(legacy_update)

    workspace_filename = str(profile.get("workspace_filename", "") or "").strip()
    if not workspace_filename:
        target = resolve_chapter5_workspace_target(
            {
                "source_path": str(path),
                "workspace_filename": workspace_filename,
                "selection_group": str(profile.get("selection_group", "") or ""),
                "section_candidates": profile.get("sections", []),
            }
        )
        workspace_filename = str(target.get("filename", "") or "")
    if workspace_filename:
        profile["workspace_filename"] = workspace_filename

    return profile


def classify_image_asset(path: Path, *, enable_builtin_domain_packs: bool = False) -> tuple[str, str, list[str], list[str], str]:
    rel = "/".join(path.parts).lower()
    title = prettify_image_title(path)
    if ".runtime/test-artifacts" in rel or "assets/frontend_manual_test" in rel:
        profile = test_screenshot_profile(path, enable_builtin_domain_packs=enable_builtin_domain_packs)
        return (
            "test-screenshot",
            profile["title"],
            profile["chapters"],
            profile["sections"],
            "explicit",
        )
    if enable_builtin_domain_packs and ("qrcode" in rel or "trace" in rel):
        return (
            "trace-sample-image",
            title,
            ["05-系统实现.md"],
            ["5.5 溯源码与追溯查询模块实现"],
            "explicit",
        )
    if any(token in rel for token in ["arch", "architecture", "架构", "module"]):
        return (
            "architecture-diagram",
            title,
            ["04-系统设计.md"],
            ["4.1 系统架构设计"],
            "explicit",
        )
    if any(token in rel for token in ["er", "schema", "database"]):
        return (
            "er-diagram",
            title,
            ["04-系统设计.md"],
            ["4.3.2 概念模型 E-R"],
            "explicit",
        )
    return (
        "supporting-image",
        title,
        ["05-系统实现.md"],
        ["5 系统实现"],
        "explicit",
    )


def build_visual_assets(
    project_root: Path,
    *,
    empty_assets,
    make_asset: Callable[..., dict[str, Any]],
    add_asset: Callable[[dict[str, list[dict[str, Any]]], dict[str, Any]], None],
    make_relative,
    enable_builtin_domain_packs: bool = False,
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    section_assets = {
        "architecture": empty_assets(),
        "demo_test_evidence": empty_assets(),
        "blockchain_design": empty_assets(),
    }
    for path in scan_image_candidates(project_root, make_relative=make_relative):
        kind, title, chapters, sections, evidence_level = classify_image_asset(
            path,
            enable_builtin_domain_packs=enable_builtin_domain_packs,
        )
        selection_score = 0
        selection_group = ""
        auto_select = True
        if kind == "test-screenshot":
            profile = test_screenshot_profile(path, enable_builtin_domain_packs=enable_builtin_domain_packs)
            selection_score = int(profile.get("selection_score", 0) or 0)
            selection_group = str(profile.get("selection_group", "") or "")
            auto_select = bool(profile.get("auto_select", True))
        workspace_filename = str(profile.get("workspace_filename", "") or "") if kind == "test-screenshot" else ""
        figure_asset = make_asset(
            project_root,
            "figures",
            kind,
            title,
            path=path,
            chapter_candidates=chapters,
            section_candidates=sections,
            evidence_level=evidence_level,
            note="图像资产可用于论文配图或截图引用。",
            workspace_filename=workspace_filename,
            selection_score=selection_score,
            selection_group=selection_group,
            auto_select=auto_select,
        )
        if kind in {"architecture-diagram", "er-diagram"}:
            add_asset(section_assets["architecture"], figure_asset)
        else:
            add_asset(section_assets["demo_test_evidence"], figure_asset)
        if kind == "test-screenshot":
            test_asset = make_asset(
                project_root,
                "test_artifacts",
                kind,
                title,
                path=path,
                chapter_candidates=["06-系统测试.md"],
                section_candidates=["6.2 功能测试"],
                evidence_level=evidence_level,
                note="测试截图资产，可用于测试章节取证。",
                workspace_filename=workspace_filename,
                selection_score=selection_score,
                selection_group=selection_group,
                auto_select=auto_select,
            )
            add_asset(section_assets["demo_test_evidence"], test_asset)
    return section_assets
