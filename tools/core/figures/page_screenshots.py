from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any


_CHAPTER5_SCREENSHOT_REGISTRY = {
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


def _build_registry_indexes() -> tuple[dict[str, str], dict[str, str]]:
    group_to_filename: dict[str, str] = {}
    section_to_group: dict[str, str] = {}
    filename_seen: dict[str, str] = {}
    for domain_registry in _CHAPTER5_SCREENSHOT_REGISTRY.values():
        for selection_group, spec in domain_registry.items():
            normalized_group = selection_group.strip().lower()
            filename = str(spec.get("filename", "") or "").strip()
            if not filename:
                raise ValueError(f"chapter5 screenshot registry missing filename for selection_group={selection_group}")
            if normalized_group in group_to_filename and group_to_filename[normalized_group] != filename:
                raise ValueError(f"duplicate chapter5 selection_group mapping: {selection_group}")
            existing_group = filename_seen.get(filename)
            if existing_group and existing_group != normalized_group:
                raise ValueError(
                    f"duplicate chapter5 filename mapping: {filename} used by {existing_group} and {normalized_group}"
                )
            group_to_filename[normalized_group] = filename
            filename_seen[filename] = normalized_group
            for raw_section in spec.get("sections", []):
                section = str(raw_section or "").strip()
                if not section:
                    continue
                existing_section_group = section_to_group.get(section)
                if existing_section_group and existing_section_group != normalized_group:
                    raise ValueError(
                        f"duplicate chapter5 section mapping: {section} used by {existing_section_group} and {normalized_group}"
                    )
                section_to_group[section] = normalized_group
    return group_to_filename, section_to_group


_CHAPTER5_SELECTION_GROUP_FILENAME_MAP, _CHAPTER5_SECTION_SELECTION_GROUP_MAP = _build_registry_indexes()


def _normalized_source_path(source_path: str) -> str:
    return source_path.replace("\\", "/").strip()


def _chapter5_source_file_info(asset: dict[str, Any]) -> tuple[str, str, str]:
    source_path = _normalized_source_path(str(asset.get("source_path", "") or ""))
    if not source_path:
        return "", "", ""
    source = Path(source_path)
    stem = source.stem.lower()
    suffix = source.suffix.lower() or ".png"
    return source_path, stem, suffix


def _chapter5_section_candidates(asset: dict[str, Any]) -> list[str]:
    return [
        str(section).strip()
        for section in (asset.get("section_candidates") or [])
        if str(section).strip().startswith("5.")
    ]


def chapter5_workspace_filename_from_selection_group(selection_group: str) -> str:
    normalized = selection_group.strip().lower()
    return _CHAPTER5_SELECTION_GROUP_FILENAME_MAP.get(normalized, "")


def chapter5_workspace_filename_from_section(section: str) -> str:
    selection_group = _CHAPTER5_SECTION_SELECTION_GROUP_MAP.get(str(section or "").strip(), "")
    if selection_group:
        return chapter5_workspace_filename_from_selection_group(selection_group)
    return ""


def resolve_chapter5_workspace_target(asset: dict[str, Any]) -> dict[str, Any]:
    explicit_filename = str(asset.get("workspace_filename", "") or "").strip()
    if explicit_filename:
        workspace_relpath = f"docs/images/chapter5/{explicit_filename}"
        return {
            "filename": explicit_filename,
            "workspace_relpath": workspace_relpath,
            "name_source": "asset-workspace-filename",
            "is_fallback": False,
            "warning": "",
        }

    source_path, stem, suffix = _chapter5_source_file_info(asset)
    if not source_path:
        return {
            "filename": "",
            "workspace_relpath": "",
            "name_source": "",
            "is_fallback": False,
            "warning": "",
        }

    selection_group = str(asset.get("selection_group", "") or "").strip().lower()
    filename = chapter5_workspace_filename_from_selection_group(selection_group)
    if filename:
        return {
            "filename": filename,
            "workspace_relpath": f"docs/images/chapter5/{filename}",
            "name_source": "selection-group",
            "is_fallback": False,
            "warning": "",
        }

    for section in _chapter5_section_candidates(asset):
        filename = chapter5_workspace_filename_from_section(section)
        if filename:
            return {
                "filename": filename,
                "workspace_relpath": f"docs/images/chapter5/{filename}",
                "name_source": "section-candidate",
                "is_fallback": True,
                "warning": "chapter5 screenshot used section fallback; add canonical selection_group or workspace_filename",
            }

    slug = re.sub(r"[^0-9a-z]+", "-", stem).strip("-") or "runtime-page"
    filename = f"{slug}{suffix}"
    return {
        "filename": filename,
        "workspace_relpath": f"docs/images/chapter5/{filename}",
        "name_source": "slug",
        "is_fallback": True,
        "warning": "chapter5 screenshot used slug fallback; add canonical selection_group or workspace_filename",
    }


def chapter5_test_screenshot_workspace_relpath(asset: dict[str, Any]) -> str:
    if asset.get("asset_type") != "figures" or asset.get("kind") != "test-screenshot":
        return ""
    return str(resolve_chapter5_workspace_target(asset).get("workspace_relpath", "") or "")


def _resolve_source_path(project_root: Path, asset: dict[str, Any]) -> Path | None:
    source_path = _normalized_source_path(str(asset.get("source_path", "") or ""))
    if not source_path:
        return None
    resolved = (project_root / source_path).resolve()
    return resolved if resolved.exists() else None


def stage_chapter5_test_screenshots(
    workspace_root: Path,
    project_root: Path,
    assets: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    staged: list[dict[str, Any]] = []
    seen_targets: set[str] = set()

    for asset in assets:
        resolved_target = resolve_chapter5_workspace_target(asset)
        workspace_relpath = str(resolved_target.get("workspace_relpath", "") or "")
        if not workspace_relpath or workspace_relpath in seen_targets:
            continue
        seen_targets.add(workspace_relpath)

        source_path = _resolve_source_path(project_root, asset)
        target_path = (workspace_root / workspace_relpath).resolve()
        status = "missing-source"
        if source_path is not None:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            if target_path.exists() and target_path.read_bytes() == source_path.read_bytes():
                status = "cached"
            else:
                status = "copied" if not target_path.exists() else "updated"
                shutil.copy2(source_path, target_path)

        staged.append(
            {
                "title": asset.get("title", ""),
                "source_path": str(source_path) if source_path else "",
                "workspace_path": workspace_relpath,
                "selection_group": str(asset.get("selection_group", "") or ""),
                "section_candidates": _chapter5_section_candidates(asset),
                "name_source": str(resolved_target.get("name_source", "") or ""),
                "is_fallback": bool(resolved_target.get("is_fallback", False)),
                "warning": str(resolved_target.get("warning", "") or ""),
                "status": status,
            }
        )

    return staged
