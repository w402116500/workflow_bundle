from __future__ import annotations

from pathlib import Path
from typing import Any, Callable


def mermaid_deprecation_warning_entries(
    manifest: dict[str, Any],
    *,
    read_text_safe: Callable[[Path], str],
) -> list[dict[str, str]]:
    project_root = Path(manifest["project_root"]).resolve()
    entries: list[dict[str, str]] = []
    seen: set[Path] = set()
    for bucket in ("design", "requirements", "writing_rules", "references"):
        for rel in manifest.get("document_paths", {}).get(bucket, []) or []:
            path = (project_root / rel).resolve()
            if path in seen or not path.exists() or not path.is_file():
                continue
            seen.add(path)
            try:
                text = read_text_safe(path)
            except Exception:
                continue
            if "```mermaid" in text.lower():
                entries.append(
                    {
                        "path": str(path),
                        "message": (
                            f"Mermaid input is deprecated and no longer consumed by figure generation: {path}. "
                            "Use prepare-ai-figures for drawio-family mainline figures, or explicit static-image / "
                            "plantuml / er_figure_specs where appropriate."
                        ),
                    }
                )
    return entries


def build_workspace_check_context(
    *,
    ctx: dict[str, Any],
    build: dict[str, Any],
    writing_paths: dict[str, Path],
    cfg_path: Path,
    workflow_signature_status_fn: Callable[[Path], dict[str, Any]],
    workspace_mutation_safety_fn: Callable[[Path], dict[str, Any]],
    get_workspace_lock_status_fn: Callable[[Path], dict[str, Any]],
) -> dict[str, Any]:
    workspace_root = ctx["workspace_root"]
    checks = {
        "config": cfg_path,
        "workspace_root": workspace_root,
        "input_dir": workspace_root / build.get("input_dir", "polished_v3"),
        "diagram_dir": workspace_root / build.get("diagram_dir", "docs/images"),
        "output_dir": workspace_root / build.get("output_dir", "word_output"),
        "project_manifest": ctx["manifest_path"],
        "chapter_queue_json": writing_paths["chapter_queue_json"],
        "orchestrator_skill": writing_paths["orchestrator_skill_path"],
        "resume_skill": writing_paths["resume_skill_path"],
    }
    return {
        "checks": checks,
        "signature": workflow_signature_status_fn(cfg_path),
        "mutation_safety": workspace_mutation_safety_fn(cfg_path),
        "lock_status": get_workspace_lock_status_fn(cfg_path),
    }
