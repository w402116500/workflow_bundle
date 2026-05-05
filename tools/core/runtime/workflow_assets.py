from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Any


def render_workspace_workflow_readme(
    ctx: dict[str, Any],
    *,
    bundle_cli_path: Path,
    primary_workflow_root: Path,
    read_bundle_version,
) -> str:
    config_path = ctx["config_path"]
    lines = [
        "# Thesis Workspace Workflow",
        "",
        f"- title: {ctx['config'].get('metadata', {}).get('title') or ctx['manifest'].get('title', '')}",
        f"- workspace_root: `{ctx['workspace_root']}`",
        f"- workspace_config: `{config_path}`",
        f"- bundle_root: `{primary_workflow_root}`",
        f"- bundle_version: `{read_bundle_version()}`",
        "",
        "Cold-start commands:",
        f"- `python3 {bundle_cli_path} version`",
        f"- `python3 {bundle_cli_path} resume --config {config_path}`",
        f"- `python3 {bundle_cli_path} sync-workflow-assets --config {config_path}`",
        f"- `python3 {bundle_cli_path} lock-status --config {config_path}`",
        "",
        "Recommended release commands:",
        f"- `python3 {bundle_cli_path} release-preflight --config {config_path}`",
        f"- `python3 {bundle_cli_path} release-build --config {config_path}`",
        f"- `python3 {bundle_cli_path} release-verify --config {config_path}`",
        "",
        "Recommended workflow regression command:",
        f"- `python3 {bundle_cli_path} selftest --workspace-config {config_path}`",
        "",
        "Source of truth:",
        "- thesis: `polished_v3/`",
        "- workflow state: `docs/workflow/` and `docs/writing/`",
        "- generated artifacts: `word_output/` and `final/`",
        "",
        "Managed local workflow assets:",
        "- `workflow/README.md`",
        "- `workflow/06-ai-prompt-guide.md`",
        "- `workflow/*.md` execution docs",
        "- `workflow/references/command-map.md`",
        "- `workflow/skills/*`",
        "",
        "When `workflow_signature_status` is `drifted`, sync the local workflow assets before trusting old workspace docs or skills.",
        "",
    ]
    return "\n".join(lines)


def managed_workflow_doc_targets(workspace_root: Path, managed_workflow_docs: list[str]) -> list[Path]:
    return [workspace_root / "workflow" / relative for relative in managed_workflow_docs]


def managed_workflow_skill_targets(workspace_root: Path, managed_workflow_skills: list[str]) -> list[Path]:
    return [workspace_root / "workflow" / "skills" / name for name in managed_workflow_skills]


def iter_managed_signature_entries(
    ctx: dict[str, Any],
    *,
    primary_workflow_root: Path,
    managed_workflow_docs: list[str],
    managed_workflow_skills: list[str],
    render_workspace_workflow_readme_fn,
) -> list[tuple[str, bytes]]:
    entries: list[tuple[str, bytes]] = []
    source_workflow_root = primary_workflow_root / "workflow"

    entries.append(("workflow/README.md", render_workspace_workflow_readme_fn(ctx).encode("utf-8")))

    for relative in managed_workflow_docs:
        source_path = source_workflow_root / relative
        entries.append((f"workflow/{relative}", source_path.read_bytes()))

    for skill_name in managed_workflow_skills:
        source_dir = source_workflow_root / "skills" / skill_name
        for path in sorted(source_dir.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(primary_workflow_root).as_posix()
            entries.append((relative, path.read_bytes()))

    return entries


def compute_bundle_signature(ctx: dict[str, Any], *, iter_managed_signature_entries_fn) -> str:
    hasher = hashlib.sha1()
    for relative, payload in iter_managed_signature_entries_fn(ctx):
        hasher.update(relative.encode("utf-8"))
        hasher.update(hashlib.sha1(payload).hexdigest().encode("ascii"))
    return hasher.hexdigest()[:12]


def sync_workspace_workflow_assets(
    config_path: Path | None,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    primary_workflow_root: Path,
    managed_workflow_docs: list[str],
    managed_workflow_skills: list[str],
    render_workspace_workflow_readme_fn,
    compute_bundle_signature_fn,
    now_iso,
    read_text_safe,
    write_json,
    write_text,
) -> dict[str, Any]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    workspace_root = ctx["workspace_root"]
    state_paths = workflow_state_paths(ctx["config"], workspace_root)
    workflow_root = workspace_root / "workflow"
    workflow_root.mkdir(parents=True, exist_ok=True)

    synced_items: list[str] = []

    readme_path = workflow_root / "README.md"
    write_text(readme_path, render_workspace_workflow_readme_fn(ctx))
    synced_items.append(str(readme_path.relative_to(workspace_root)))

    source_workflow_root = primary_workflow_root / "workflow"
    for relative in managed_workflow_docs:
        source_path = source_workflow_root / relative
        target_path = workflow_root / relative
        target_path.parent.mkdir(parents=True, exist_ok=True)
        write_text(target_path, read_text_safe(source_path))
        synced_items.append(str(target_path.relative_to(workspace_root)))

    for skill_name in managed_workflow_skills:
        source_dir = source_workflow_root / "skills" / skill_name
        target_dir = workflow_root / "skills" / skill_name
        target_dir.parent.mkdir(parents=True, exist_ok=True)
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.copytree(source_dir, target_dir)
        synced_items.append(str(target_dir.relative_to(workspace_root)))

    bundle_signature = compute_bundle_signature_fn(ctx)
    state_payload = {
        "synced_at": now_iso(),
        "bundle_signature": bundle_signature,
        "source_bundle_root": str(primary_workflow_root),
        "synced_items": synced_items,
    }
    write_json(state_paths["workflow_assets_state_json"], state_payload)

    return {
        "config_path": str(resolved_config),
        "workspace_root": str(workspace_root),
        "workflow_readme": str(readme_path),
        "workflow_assets_state_json": str(state_paths["workflow_assets_state_json"]),
        "bundle_signature": bundle_signature,
        "synced_at": state_payload["synced_at"],
        "synced_items": synced_items,
        "synced_doc_count": len(managed_workflow_docs) + 1,
        "synced_skill_count": len(managed_workflow_skills),
    }


def signature_status(recorded_signature: str, current_signature: str) -> str:
    return "current" if recorded_signature and recorded_signature == current_signature else "drifted"


def workflow_signature_status(
    config_path: Path | None = None,
    *,
    resolve_default_config_path_fn,
    load_workspace_context,
    workflow_state_paths,
    read_optional_json,
    compute_bundle_signature_fn,
) -> dict[str, Any]:
    resolved_config = resolve_default_config_path_fn(config_path)
    ctx = load_workspace_context(resolved_config)
    state_paths = workflow_state_paths(ctx["config"], ctx["workspace_root"])
    workflow_assets_state = read_optional_json(state_paths["workflow_assets_state_json"])
    recorded_signature = str(workflow_assets_state.get("bundle_signature", "") or "")
    current_signature = compute_bundle_signature_fn(ctx)
    synced_items = [str(item) for item in workflow_assets_state.get("synced_items", []) if str(item).strip()]
    missing_items = [item for item in synced_items if not (ctx["workspace_root"] / item).exists()]
    status = signature_status(recorded_signature, current_signature)
    if missing_items:
        status = "drifted"
    return {
        "status": status,
        "current_signature": current_signature,
        "recorded_signature": recorded_signature,
        "assets_state_path": str(state_paths["workflow_assets_state_json"]),
        "synced_at": str(workflow_assets_state.get("synced_at", "") or ""),
        "missing_items": missing_items,
    }
