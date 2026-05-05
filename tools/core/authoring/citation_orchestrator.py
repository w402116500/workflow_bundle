from __future__ import annotations

from pathlib import Path


def normalize_citations(
    config_path: Path,
    *,
    load_workspace_context,
    writing_output_paths,
    read_json,
    normalize_workspace_citations_fn,
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    writing_paths = writing_output_paths(ctx["config"], workspace_root)
    registry = read_json(writing_paths["reference_registry_json"])
    result = normalize_workspace_citations_fn(workspace_root, ctx["config"], writing_paths, registry)
    return {
        "reference_registry_json": writing_paths["reference_registry_json"],
        "references_md": result["references_md"],
        "citation_audit_md": result["citation_audit_md"],
    }
