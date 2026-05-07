from __future__ import annotations

import hashlib
import json
import os
import shutil
import socket
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from core.shared.bundle_version import BUNDLE_VERSION_FILE, read_bundle_version
from core.shared.project_common import (
    WRITING_ORDER,
    load_workspace_context,
    material_output_paths,
    read_json,
    read_text_safe,
    workflow_state_paths,
    write_json,
    write_text,
    writing_output_paths,
)
from core.runtime.workspace_pointer import (
    active_workspace_pointer_path as _active_workspace_pointer_path_impl,
    read_active_workspace_pointer as _read_active_workspace_pointer_impl,
    resolve_default_config_path as _resolve_default_config_path_impl,
    set_active_workspace as _set_active_workspace_impl,
)
from core.runtime.workflow_assets import (
    compute_bundle_signature as _compute_bundle_signature_impl,
    iter_managed_signature_entries as _iter_managed_signature_entries_impl,
    managed_workflow_doc_targets as _managed_workflow_doc_targets_impl,
    managed_workflow_skill_targets as _managed_workflow_skill_targets_impl,
    render_workspace_workflow_readme as _render_workspace_workflow_readme_impl,
    signature_status as _signature_status_impl,
    sync_workspace_workflow_assets as _sync_workspace_workflow_assets_impl,
    workflow_signature_status as _workflow_signature_status_impl,
)
from core.runtime.workspace_lock import (
    acquire_workspace_lock as _acquire_workspace_lock_impl,
    get_workspace_lock_status as _get_workspace_lock_status_impl,
    read_lock_record as _read_lock_record_impl,
    release_workspace_lock as _release_workspace_lock_impl,
)
from core.runtime.state_paths import (
    latest_modified_at as _latest_modified_at_impl,
    source_of_truth_paths as _source_of_truth_paths_impl,
    summary_paths as _summary_paths_impl,
)
from core.runtime.phase_actions import (
    chapter_status_summary as _chapter_status_summary_impl,
    next_chapter_action as _next_chapter_action_impl,
    release_action as _release_action_impl,
)
from core.runtime.phase_classification import classify_phase as _classify_phase_impl
from core.runtime.handoff_render import render_handoff_md as _render_handoff_md_impl
from core.runtime.execution_log import append_workspace_execution_log as _append_workspace_execution_log_impl
from core.runtime.resume_lines import build_resume_lines as _build_resume_lines_impl
from core.runtime.handoff_refresh import refresh_workspace_handoff as _refresh_workspace_handoff_impl
from core.runtime.workspace_snapshot import build_workspace_snapshot as _build_workspace_snapshot_impl
from core.runtime.review_state import (
    clear_review_state as _clear_review_state_impl,
    load_review_state as _load_review_state_impl,
    request_review_state as _request_review_state_impl,
    review_state_matches as _review_state_matches_impl,
)


THIS_ROOT = Path(__file__).resolve().parents[2]
if THIS_ROOT.name == "workflow_bundle":
    REPO_ROOT = THIS_ROOT.parent
    PRIMARY_WORKFLOW_ROOT = THIS_ROOT
else:
    REPO_ROOT = THIS_ROOT
    PRIMARY_WORKFLOW_ROOT = REPO_ROOT / "workflow_bundle" if (REPO_ROOT / "workflow_bundle").exists() else REPO_ROOT

def _active_workspace_pointer_path() -> Path:
    return _active_workspace_pointer_path_impl(PRIMARY_WORKFLOW_ROOT)


ACTIVE_WORKSPACE_POINTER_PATH = _active_workspace_pointer_path()
CURRENT_WORKSPACE_EXAMPLE_PATH = PRIMARY_WORKFLOW_ROOT / "workflow" / "configs" / "current_workspace.json"
CURRENT_PROJECT_MANIFEST_EXAMPLE_PATH = PRIMARY_WORKFLOW_ROOT / "workflow" / "configs" / "current_project_manifest.json"
LOCK_TTL_HOURS = 2
MANAGED_WORKFLOW_DOCS = [
    "05-draft-polished-alignment.md",
    "06-ai-prompt-guide.md",
    "07-current-project-execution-checklist.md",
    "08-dual-platform-release.md",
    "09-testing-and-regression.md",
    "11-versioning-and-release.md",
    "CHAPTER_EXECUTION.md",
    "MIGRATION.md",
    "THESIS_WORKFLOW.md",
    "WORKSPACE_SPEC.md",
    "references/command-map.md",
]
MANAGED_WORKFLOW_SKILLS = [
    "academic-paper-crafter",
    "thesis-workflow-resume",
    "thesis-workflow-orchestrator",
    "paper-research-agent",
    "paper-reader",
]


class WorkspaceMutationBlockedError(RuntimeError):
    pass


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _resolve_input_path(raw_path: str | None, root: Path, fallback: str) -> Path:
    path = Path(raw_path or fallback)
    if path.is_absolute():
        return path
    return root / path


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _path_stat(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {
            "path": str(path),
            "exists": False,
            "modified_at": "",
            "size_bytes": 0,
        }
    stat = path.stat()
    return {
        "path": str(path),
        "exists": True,
        "modified_at": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(timespec="seconds"),
        "size_bytes": stat.st_size,
    }


def _bundle_cli_path() -> Path:
    return PRIMARY_WORKFLOW_ROOT / "tools" / "cli.py"


def _path_is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except Exception:
        return False


def _workspace_mutation_block_message(safety: dict[str, Any], command: str) -> str:
    reasons = "; ".join(str(item) for item in safety.get("reasons", []) if str(item).strip()) or "unknown reason"
    return (
        f"`{command}` is blocked for the current config because it points at a bundle example or an in-repo workspace.\n"
        f"config_path: {safety['config_path']}\n"
        f"workspace_root: {safety['workspace_root']}\n"
        f"reasons: {reasons}\n"
        "Use `python3 workflow_bundle/tools/cli.py intake --project-root <project-root> --title <title> --out <workspace-dir>` "
        "to create a dedicated project workspace, then run "
        "`python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace-dir>/workflow/configs/workspace.json>`."
    )


def workspace_mutation_safety(config_path: Path | None = None) -> dict[str, Any]:
    resolved_config = resolve_default_config_path(config_path)
    ctx = load_workspace_context(resolved_config)
    manifest_path = ctx["manifest_path"].resolve()
    workspace_root = ctx["workspace_root"].resolve()
    reasons: list[str] = []
    reason_codes: list[str] = []

    if resolved_config.resolve() == CURRENT_WORKSPACE_EXAMPLE_PATH.resolve():
        reason_codes.append("bundle-example-config")
        reasons.append("config_path is the bundled example workspace config `workflow/configs/current_workspace.json`")
    if manifest_path == CURRENT_PROJECT_MANIFEST_EXAMPLE_PATH.resolve():
        reason_codes.append("bundle-example-manifest")
        reasons.append("project_manifest is the bundled example manifest `workflow/configs/current_project_manifest.json`")
    if _path_is_within(workspace_root, PRIMARY_WORKFLOW_ROOT):
        reason_codes.append("workspace-root-inside-bundle")
        reasons.append("workspace_root is inside the workflow_bundle repository and would write back into the public bundle")

    status = "blocked" if reasons else "safe"
    safety = {
        "status": status,
        "config_path": str(resolved_config),
        "workspace_root": str(workspace_root),
        "manifest_path": str(manifest_path),
        "reason_codes": reason_codes,
        "reasons": reasons,
        "example_config_path": str(CURRENT_WORKSPACE_EXAMPLE_PATH),
        "example_manifest_path": str(CURRENT_PROJECT_MANIFEST_EXAMPLE_PATH),
    }
    safety["message"] = _workspace_mutation_block_message(safety, "workspace mutation") if reasons else "workspace is safe for mutation"
    return safety


def ensure_workspace_mutation_allowed(config_path: Path | None, command: str) -> dict[str, Any]:
    safety = workspace_mutation_safety(config_path)
    if safety["status"] != "safe":
        raise WorkspaceMutationBlockedError(_workspace_mutation_block_message(safety, command))
    return safety


def _render_workspace_workflow_readme(ctx: dict[str, Any]) -> str:
    return _render_workspace_workflow_readme_impl(
        ctx,
        bundle_cli_path=_bundle_cli_path(),
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        read_bundle_version=read_bundle_version,
    )


def _managed_workflow_doc_targets(workspace_root: Path) -> list[Path]:
    return _managed_workflow_doc_targets_impl(workspace_root, MANAGED_WORKFLOW_DOCS)


def _managed_workflow_skill_targets(workspace_root: Path) -> list[Path]:
    return _managed_workflow_skill_targets_impl(workspace_root, MANAGED_WORKFLOW_SKILLS)


def _iter_managed_signature_entries(ctx: dict[str, Any]) -> list[tuple[str, bytes]]:
    return _iter_managed_signature_entries_impl(
        ctx,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        managed_workflow_docs=MANAGED_WORKFLOW_DOCS,
        managed_workflow_skills=MANAGED_WORKFLOW_SKILLS,
        render_workspace_workflow_readme_fn=_render_workspace_workflow_readme,
    )


def sync_workspace_workflow_assets(config_path: Path | None = None) -> dict[str, Any]:
    return _sync_workspace_workflow_assets_impl(
        config_path,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        managed_workflow_docs=MANAGED_WORKFLOW_DOCS,
        managed_workflow_skills=MANAGED_WORKFLOW_SKILLS,
        render_workspace_workflow_readme_fn=_render_workspace_workflow_readme,
        compute_bundle_signature_fn=compute_bundle_signature,
        now_iso=_now_iso,
        read_text_safe=read_text_safe,
        write_json=write_json,
        write_text=write_text,
    )


def compute_bundle_signature(ctx: dict[str, Any]) -> str:
    return _compute_bundle_signature_impl(
        ctx,
        iter_managed_signature_entries_fn=_iter_managed_signature_entries,
    )


def resolve_default_config_path(config_path: Path | None = None) -> Path:
    return _resolve_default_config_path_impl(
        config_path,
        active_workspace_pointer_path=ACTIVE_WORKSPACE_POINTER_PATH,
        repo_root=REPO_ROOT,
        read_json=read_json,
    )


def read_active_workspace_pointer() -> dict[str, Any]:
    return _read_active_workspace_pointer_impl(
        ACTIVE_WORKSPACE_POINTER_PATH,
        read_json=read_json,
    )


def set_active_workspace(config_path: Path) -> dict[str, str]:
    return _set_active_workspace_impl(
        config_path,
        ensure_workspace_mutation_allowed=ensure_workspace_mutation_allowed,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        write_json=write_json,
        active_workspace_pointer_path=ACTIVE_WORKSPACE_POINTER_PATH,
        now_iso=_now_iso,
    )


def _read_optional_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return read_json(path)


def _signature_status(recorded_signature: str, current_signature: str) -> str:
    return _signature_status_impl(recorded_signature, current_signature)


def workflow_signature_status(config_path: Path | None = None) -> dict[str, Any]:
    return _workflow_signature_status_impl(
        config_path,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        read_optional_json=_read_optional_json,
        compute_bundle_signature_fn=compute_bundle_signature,
    )


def _read_lock_record(lock_path: Path) -> dict[str, Any]:
    return _read_lock_record_impl(lock_path, read_json=read_json)


def get_workspace_lock_status(config_path: Path | None = None) -> dict[str, Any]:
    return _get_workspace_lock_status_impl(
        config_path,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        parse_iso=_parse_iso,
        read_lock_record_fn=_read_lock_record,
    )


def acquire_workspace_lock(config_path: Path | None, command: str, owner: str | None = None, ttl_hours: int = LOCK_TTL_HOURS) -> dict[str, Any]:
    return _acquire_workspace_lock_impl(
        config_path,
        command,
        ensure_workspace_mutation_allowed=ensure_workspace_mutation_allowed,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        get_workspace_lock_status_fn=get_workspace_lock_status,
        append_workspace_execution_log=append_workspace_execution_log,
        write_json=write_json,
        now_iso=_now_iso,
        ttl_hours=ttl_hours,
        owner=owner,
    )


def release_workspace_lock(config_path: Path | None, command: str, force: bool = False) -> dict[str, Any]:
    return _release_workspace_lock_impl(
        config_path,
        command,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        get_workspace_lock_status_fn=get_workspace_lock_status,
        append_workspace_execution_log=append_workspace_execution_log,
        force=force,
    )


def _latest_modified_at(paths: list[Path]) -> str:
    return _latest_modified_at_impl(paths)


def _source_of_truth_paths(config: dict[str, Any], workspace_root: Path, writing_paths: dict[str, Path]) -> list[Path]:
    return _source_of_truth_paths_impl(
        config,
        workspace_root,
        writing_paths,
        resolve_input_path=_resolve_input_path,
    )


def _summary_paths(config: dict[str, Any], workspace_root: Path) -> dict[str, Path]:
    return _summary_paths_impl(
        config,
        workspace_root,
        resolve_input_path=_resolve_input_path,
    )


def _chapter_status_summary(queue: dict[str, Any]) -> dict[str, Any]:
    return _chapter_status_summary_impl(queue)


def _next_chapter_action(queue: dict[str, Any], preflight: dict[str, Any]) -> dict[str, Any]:
    return _next_chapter_action_impl(
        queue,
        preflight,
        writing_order=WRITING_ORDER,
    )


def _release_action(config_path: Path, config: dict[str, Any], workspace_root: Path, writing_paths: dict[str, Path]) -> dict[str, Any]:
    return _release_action_impl(
        config_path,
        config,
        workspace_root,
        writing_paths,
        summary_paths_fn=_summary_paths,
        read_optional_json=_read_optional_json,
        source_of_truth_paths_fn=_source_of_truth_paths,
        latest_modified_at_fn=_latest_modified_at,
        parse_iso=_parse_iso,
    )


def _load_review_state(review_state_path: Path) -> dict[str, Any]:
    return _load_review_state_impl(review_state_path, read_optional_json=_read_optional_json)


def request_review_state(
    config_path: Path | None,
    *,
    review_type: str,
    reason: str,
    requested_by_command: str,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    resolved_config = resolve_default_config_path(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    return _request_review_state_impl(
        state_paths["review_state_json"],
        review_type=review_type,
        reason=reason,
        requested_by_command=requested_by_command,
        now_iso_fn=_now_iso,
        write_json=write_json,
        context=context,
    )


def clear_review_state(config_path: Path | None, *, review_notes: str = "") -> dict[str, Any]:
    resolved_config = resolve_default_config_path(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    return _clear_review_state_impl(
        state_paths["review_state_json"],
        now_iso_fn=_now_iso,
        write_json=write_json,
        review_notes=review_notes,
    )


def read_review_state(config_path: Path | None = None) -> dict[str, Any]:
    resolved_config = resolve_default_config_path(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    return _load_review_state(state_paths["review_state_json"])


def maybe_request_review_state(
    config_path: Path | None,
    *,
    review_type: str,
    reason: str,
    requested_by_command: str,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    current = read_review_state(config_path)
    if current.get("status") == "pending":
        return {
            "changed": False,
            "review_state": current,
        }
    requested = request_review_state(
        config_path,
        review_type=review_type,
        reason=reason,
        requested_by_command=requested_by_command,
        context=context,
    )
    return {
        "changed": True,
        "review_state": requested,
    }


def clear_matching_review_state(
    config_path: Path | None,
    *,
    review_type: str,
    context_filters: dict[str, Any] | None = None,
    review_notes: str = "",
) -> dict[str, Any]:
    current = read_review_state(config_path)
    if not _review_state_matches_impl(current, review_type=review_type, context_filters=context_filters):
        return {
            "changed": False,
            "review_state": current,
        }
    cleared = clear_review_state(config_path, review_notes=review_notes)
    return {
        "changed": True,
        "review_state": cleared,
    }


def _classify_phase(ctx: dict[str, Any], preflight: dict[str, Any], queue: dict[str, Any], writing_paths: dict[str, Path], material_paths: dict[str, Path]) -> dict[str, Any]:
    review_state = _load_review_state(workflow_state_paths(ctx["config"], ctx["workspace_root"])["review_state_json"])
    return _classify_phase_impl(
        ctx,
        preflight,
        queue,
        writing_paths,
        material_paths,
        next_chapter_action_fn=_next_chapter_action,
        release_action_fn=_release_action,
        read_optional_json=_read_optional_json,
        summary_paths_fn=_summary_paths,
        review_state=review_state,
    )


def _render_handoff_md(handoff: dict[str, Any]) -> str:
    return _render_handoff_md_impl(handoff)


def build_workspace_snapshot(
    config_path: Path | None = None,
    trigger: str = "manual",
    command: str = "",
    persist_signature: bool = False,
) -> dict[str, Any]:
    snapshot = _build_workspace_snapshot_impl(
        config_path,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        writing_output_paths=writing_output_paths,
        material_output_paths=material_output_paths,
        summary_paths_fn=_summary_paths,
        read_active_workspace_pointer_fn=read_active_workspace_pointer,
        workflow_signature_status_fn=workflow_signature_status,
        workspace_mutation_safety_fn=workspace_mutation_safety,
        get_workspace_lock_status_fn=get_workspace_lock_status,
        load_review_state_fn=_load_review_state,
        read_optional_json=_read_optional_json,
        classify_phase_fn=_classify_phase,
        chapter_status_summary_fn=_chapter_status_summary,
        path_stat_fn=_path_stat,
        resolve_input_path_fn=_resolve_input_path,
        now_iso=_now_iso,
        primary_workflow_root=PRIMARY_WORKFLOW_ROOT,
        active_workspace_pointer_path=ACTIVE_WORKSPACE_POINTER_PATH,
        read_bundle_version=read_bundle_version,
        bundle_version_file=BUNDLE_VERSION_FILE,
    )
    snapshot["trigger"] = trigger
    snapshot["command"] = command
    return snapshot


def refresh_workspace_handoff(config_path: Path | None = None, trigger: str = "manual", command: str = "") -> dict[str, str]:
    return _refresh_workspace_handoff_impl(
        config_path,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        build_workspace_snapshot_fn=build_workspace_snapshot,
        write_json=write_json,
        write_text=write_text,
        render_handoff_md_fn=_render_handoff_md,
        trigger=trigger,
        command=command,
    )


def append_workspace_execution_log(config_path: Path | None, command: str, details: dict[str, Any] | None = None) -> dict[str, str]:
    return _append_workspace_execution_log_impl(
        config_path,
        command,
        resolve_default_config_path_fn=resolve_default_config_path,
        load_workspace_context=load_workspace_context,
        workflow_state_paths=workflow_state_paths,
        read_text_safe=read_text_safe,
        write_text=write_text,
        now_iso=_now_iso,
        details=details,
    )


def build_resume_lines(config_path: Path | None = None) -> tuple[list[str], dict[str, Any]]:
    return _build_resume_lines_impl(
        config_path,
        build_workspace_snapshot_fn=build_workspace_snapshot,
    )
