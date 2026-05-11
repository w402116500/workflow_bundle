from __future__ import annotations

from datetime import datetime
from pathlib import Path


def latest_modified_at(paths: list[Path]) -> str:
    timestamps = [datetime.fromtimestamp(path.stat().st_mtime).astimezone() for path in paths if path.exists()]
    if not timestamps:
        return ""
    return max(timestamps).isoformat(timespec="seconds")


def source_of_truth_paths(config: dict, workspace_root: Path, writing_paths: dict[str, Path], *, resolve_input_path) -> list[Path]:
    build = config.get("build", {})
    input_dir = resolve_input_path(build.get("input_dir"), workspace_root, "polished_v3")
    chapter_order = list(build.get("chapter_order") or [])
    candidates = [writing_paths["chapter_queue_json"], writing_paths["citation_audit_md"]]
    for chapter in chapter_order:
        candidates.append(input_dir / chapter)
    return [path for path in candidates if path.exists()]


def summary_paths(config: dict, workspace_root: Path, *, resolve_input_path) -> dict[str, Path]:
    build = config.get("build", {})
    postprocess = config.get("postprocess", {})
    output_dir = resolve_input_path(build.get("output_dir"), workspace_root, "word_output")
    final_dir = resolve_input_path(postprocess.get("final_dir"), workspace_root, "final")
    return {
        "build_summary_json": output_dir / "build_summary.json",
        "release_summary_json": output_dir / "release_summary.json",
        "figure_prepare_summary_json": output_dir / "figure_prepare_summary.json",
        "final_summary_json": final_dir / "final_summary.json",
    }
