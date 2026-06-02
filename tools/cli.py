from __future__ import annotations

import argparse
import json
import locale
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

from core.shared.dotenv import dotenv_path_from_file, load_dotenv


load_dotenv(dotenv_path_from_file(Path(__file__)))


from core.shared.bundle_version import bundle_version_info, bundle_version_line
from core.shared.project_common import load_workspace_context, read_json, writing_output_paths, write_json
from core.runtime_state import (
    ACTIVE_WORKSPACE_POINTER_PATH,
    WorkspaceMutationBlockedError,
    acquire_workspace_lock,
    append_workspace_execution_log,
    build_workspace_snapshot,
    build_resume_lines,
    clear_matching_review_state,
    clear_review_state,
    ensure_workspace_mutation_allowed,
    get_workspace_lock_status,
    maybe_request_review_state,
    read_active_workspace_pointer,
    read_review_state,
    release_workspace_lock,
    refresh_workspace_handoff,
    request_review_state,
    resolve_default_config_path,
    set_active_workspace,
    sync_workspace_workflow_assets,
)


def _resolve_config_arg(config: Path | None) -> Path:
    return resolve_default_config_path(config)


def _resolve_verify_target(target: str | None) -> Path:
    return _resolve_verify_inputs(target)[0]


def _resolve_verify_inputs(target: str | None) -> tuple[Path, Path | None]:
    from core.docx.build import resolve_output_docx_path

    if not target:
        config_path = _resolve_config_arg(None)
        return resolve_output_docx_path(config_path), config_path

    path = Path(target)
    if path.suffix.lower() == ".json":
        config_path = _resolve_config_arg(path)
        return resolve_output_docx_path(config_path), config_path
    return path, None


def _resolve_postprocess_targets(args: argparse.Namespace) -> tuple[Path | None, Path, Path, str, str]:
    from core.runtime.postprocess_paths import resolve_postprocess_paths

    config_path: Path | None = None
    if args.config or (not args.input_docx and not args.output_docx):
        config_path = _resolve_config_arg(args.config)
        paths = resolve_postprocess_paths(config_path)
        input_docx = Path(args.input_docx) if args.input_docx else paths["input_docx"]
        output_docx = Path(args.output_docx) if args.output_docx else paths["output_docx"]
        figlog = args.figlog or str(paths["input_figure_log"])
        figlog_out = args.figlog_out or str(paths["output_figure_log"])
        return config_path, input_docx, output_docx, figlog, figlog_out

    if not args.input_docx or not args.output_docx:
        raise ValueError("postprocess requires either --config or both input_docx and output_docx")
    return None, Path(args.input_docx), Path(args.output_docx), args.figlog, args.figlog_out


def _example_base_dir() -> Path:
    local_examples = Path(__file__).resolve().parent / "examples" / "health_record"
    if local_examples.exists():
        return local_examples

    repo_root = Path(__file__).resolve().parents[1]
    if repo_root.name == "workflow_bundle":
        fallback = repo_root.parent / "tools" / "examples" / "health_record"
        if fallback.exists():
            return fallback
    raise FileNotFoundError("bundled example assets are unavailable in this checkout")


def _example_unavailable_message(example: str) -> str:
    return (
        f"example assets for `{example}` are unavailable in this checkout. "
        "The public workflow_bundle repository excludes `tools/examples/health_record/`, "
        "so `example generate-diagrams` and `example generate-skeleton` are not runnable here."
    )


def _run_example(example: str, command: str) -> int:
    if example != "health_record":
        print(f"unsupported example: {example}", file=sys.stderr)
        return 2

    try:
        base_dir = _example_base_dir()
    except FileNotFoundError:
        print(_example_unavailable_message(example), file=sys.stderr)
        return 1

    if command == "generate-diagrams":
        sys.path.insert(0, str(base_dir.parent.parent))
        from examples.health_record.generate_thesis_diagrams import main as generate_diagrams_main

        generate_diagrams_main()
        return 0

    if command == "generate-skeleton":
        script_path = base_dir / "generate_thesis_skeleton.js"
        completed = subprocess.run(["node", str(script_path)], cwd=script_path.parent, check=False)
        return completed.returncode

    print(f"unsupported example command: {command}", file=sys.stderr)
    return 2


def _coerce_detail_value(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, list):
        return [str(item) if isinstance(item, Path) else item for item in value[:8]]
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for key, item in value.items():
            if isinstance(item, (str, int, float, bool)) or item is None:
                result[key] = item
            elif isinstance(item, Path):
                result[key] = str(item)
        return result
    return value


def _record_workspace_state(config_path: Path | None, command: str, details: dict[str, Any] | None = None, log: bool = True) -> dict[str, str]:
    handoff = refresh_workspace_handoff(config_path, trigger="cli", command=command)
    if log:
        merged: dict[str, Any] = dict(details or {})
        merged.update(handoff)
        append_workspace_execution_log(config_path, command, {key: _coerce_detail_value(value) for key, value in merged.items()})
    return handoff


def _accept_generated_semantic_profile_if_matching_gate(config_path: Path, review_state: dict[str, Any], review_notes: str) -> dict[str, Any]:
    if str(review_state.get("review_type") or "").strip() != "project_profile_pending_review":
        return {}
    context = review_state.get("context") if isinstance(review_state.get("context"), dict) else {}
    if str(context.get("stage") or "").strip() != "extract":
        return {}
    ctx = load_workspace_context(config_path)
    writing_paths = writing_output_paths(ctx["config"], ctx["workspace_root"])
    profile_path = writing_paths["semantic_profile_json"]
    if not profile_path.exists():
        return {}
    profile = read_json(profile_path)
    if not isinstance(profile, dict):
        return {}
    metadata = profile.get("metadata") if isinstance(profile.get("metadata"), dict) else {}
    if metadata.get("review_status") != "pending_review":
        return {"semantic_profile_json": str(profile_path), "semantic_profile_status": metadata.get("review_status", "")}
    metadata = dict(metadata)
    metadata["review_status"] = "reviewed"
    metadata["review_required"] = False
    metadata["review_notes"] = str(review_notes or "").strip()
    profile["metadata"] = metadata
    write_json(profile_path, profile)
    return {"semantic_profile_json": str(profile_path), "semantic_profile_status": "reviewed"}


def _log_readonly_command(config_path: Path | None, command: str, details: dict[str, Any] | None = None) -> None:
    append_workspace_execution_log(config_path, command, {key: _coerce_detail_value(value) for key, value in (details or {}).items()})


def _run_with_workspace_lock(
    config_path: Path | None,
    command: str,
    action: Callable[[], Any],
) -> Any:
    acquire_workspace_lock(config_path, command)
    try:
        return action()
    finally:
        release_workspace_lock(config_path, command)


def _workflow_scripts_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "workflow" / "scripts"


def _run_bundle_sync_check() -> int:
    from core.runtime.bundle_sync import run_bundle_sync_check

    result = run_bundle_sync_check(Path(__file__).resolve().parents[1])
    for line in result["lines"]:
        print(line)
    return int(result["status"])


def _resolve_release_config_input(config_option: Path | None, config_arg: str | None) -> Path:
    if config_option and config_arg:
        option_path = _resolve_config_arg(config_option)
        arg_path = _resolve_config_arg(Path(config_arg))
        if option_path != arg_path:
            raise ValueError(f"release command received conflicting config paths: {option_path} != {arg_path}")
        return option_path
    if config_option:
        return _resolve_config_arg(config_option)
    if config_arg:
        return _resolve_config_arg(Path(config_arg))
    return _resolve_config_arg(None)


def _run_workspace_check_command(config_path: Path, command_name: str) -> int:
    from core.workspace_checks import run_workspace_check

    result = run_workspace_check(config_path)
    snapshot = build_workspace_snapshot(config_path, trigger=command_name, command=command_name, persist_signature=False)
    _log_readonly_command(
        config_path,
        command_name,
        {
            "status": result["status"],
            "workflow_signature_status": snapshot["bundle"]["signature_status"],
            "lock_status": snapshot["lock"]["state"],
        },
    )
    for line in result["lines"]:
        print(line)
    return int(result["status"])


def _run_release_preflight_command(config_path: Path, command_name: str) -> int:
    sync_status = _run_bundle_sync_check()
    if sync_status != 0:
        return sync_status
    return _run_workspace_check_command(config_path, command_name)


def _build_release_build_args(config_path: Path, output_name: str | None = None) -> list[str]:
    build_args: list[str] = ["--config", str(config_path)]
    if output_name:
        build_args.extend(["--output-name", output_name])
    return build_args


def _print_prepare_figures_result(result: dict[str, Any]) -> None:
    print(f"config_path: {result['config_path']}")
    print(f"diagram_dir: {result['diagram_dir']}")
    print(f"generated_figures: {len(result['generated_figures'])}")
    for item in result["generated_figures"]:
        print(f"{item['figure_no']} [{item.get('status', 'rendered')}]: {item['path']}")


def _print_prepare_ai_figures_result(result: dict[str, Any]) -> None:
    print(f"config_path: {result['config_path']}")
    print(f"output_dir: {result['output_dir']}")
    print(f"prompt_manifest_json: {result['prompt_manifest_json']}")
    print(f"summary_json: {result['summary_json']}")
    print(f"dry_run: {result['dry_run']}")
    print(f"prepared_figures: {len(result['prepared_figures'])}")
    for item in result["prepared_figures"]:
        print(f"{item['figure_no']} [{item.get('status', 'prepared')}]: {item['path']}")


def _print_prepare_reference_guides_result(result: dict[str, Any]) -> None:
    print(f"config_path: {result['config_path']}")
    print(f"output_dir: {result['output_dir']}")
    print(f"manifest_json: {result['manifest_json']}")
    print(f"summary_json: {result['summary_json']}")
    print(f"dry_run: {result['dry_run']}")
    print(f"prepared_guides: {len(result['prepared_guides'])}")
    for item in result["prepared_guides"]:
        print(f"{item['guide_name']} [{item.get('status', 'prepared')}]: {item['output_json']}")


def _run_release_build_flow(config_path: Path, output_name: str | None, command_name: str) -> dict[str, Any]:
    from core.docx.build import main as build_main, resolve_output_docx_path
    from core.figures.orchestrator import run_prepare_figures

    def _action() -> dict[str, Any]:
        figure_result = run_prepare_figures(config_path)
        build_main(_build_release_build_args(config_path, output_name))
        return {
            "config_path": str(config_path),
            "diagram_dir": str(figure_result["diagram_dir"]),
            "generated_figures": figure_result["generated_figures"],
            "docx_path": resolve_output_docx_path(config_path, output_name),
            "output_name": output_name or "",
        }

    return _run_with_workspace_lock(config_path, command_name, _action)


def _is_wsl_runtime() -> bool:
    if os.environ.get("WSL_DISTRO_NAME"):
        return True
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8").lower()
    except Exception:
        return False


def _convert_path_to_windows(path: Path | None) -> str:
    if path is None:
        return ""
    resolved = str(path.resolve())
    completed = subprocess.run(["wslpath", "-w", resolved], capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"failed to convert path for Windows bridge: {resolved}: {completed.stderr.strip()}")
    return completed.stdout.strip()


def _decode_windows_bridge_stream(data: bytes) -> str:
    if not data:
        return ""
    encodings: list[str] = []
    preferred = locale.getpreferredencoding(False)
    if preferred:
        encodings.append(preferred)
    encodings.extend(["utf-8", "utf-8-sig", "gbk", "cp936"])
    seen: set[str] = set()
    for encoding in encodings:
        if encoding in seen:
            continue
        seen.add(encoding)
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _run_postprocess_via_windows_bridge(
    config_path: Path | None,
    input_docx: Path,
    output_docx: Path,
    figlog: str,
    figlog_out: str,
) -> int:
    bridge_cfg: dict[str, Any] = {}
    if config_path and config_path.exists():
        raw_config = json.loads(config_path.read_text(encoding="utf-8"))
        bridge_cfg = dict(raw_config.get("postprocess", {}).get("windows_bridge", {}) or {})

    if bridge_cfg.get("enabled", True) is False:
        print("windows bridge disabled by workspace config: postprocess.windows_bridge.enabled=false", file=sys.stderr)
        return 1

    powershell_exe = str(bridge_cfg.get("powershell_exe", "powershell.exe") or "powershell.exe")
    script_path = Path(__file__).resolve().parent / "windows" / "postprocess_word_format.ps1"
    script_win = _convert_path_to_windows(script_path)
    input_win = _convert_path_to_windows(input_docx)
    output_win = _convert_path_to_windows(output_docx)
    config_win = _convert_path_to_windows(config_path) if config_path else ""
    figlog_win = _convert_path_to_windows(Path(figlog)) if figlog else ""
    figlog_out_win = _convert_path_to_windows(Path(figlog_out)) if figlog_out else ""

    command = [
        powershell_exe,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        script_win,
        "-InputDocx",
        input_win,
        "-OutputDocx",
        output_win,
    ]
    if config_win:
        command.extend(["-Config", config_win])
    if figlog_win:
        command.extend(["-Figlog", figlog_win])
    if figlog_out_win:
        command.extend(["-FiglogOut", figlog_out_win])

    completed = subprocess.run(command, capture_output=True, text=False, check=False)
    stdout_text = _decode_windows_bridge_stream(completed.stdout)
    stderr_text = _decode_windows_bridge_stream(completed.stderr)
    if stdout_text:
        sys.stdout.write(stdout_text)
    if stderr_text:
        sys.stderr.write(stderr_text)
    if completed.returncode != 0:
        print("WSL -> Windows PowerShell postprocess failed.", file=sys.stderr)
    return int(completed.returncode)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Unified thesis tools CLI.")
    parser.add_argument("--version", action="version", version=bundle_version_line())
    subparsers = parser.add_subparsers(dest="command", required=True)

    version_parser = subparsers.add_parser("version", help="Print bundle version metadata.")
    version_parser.add_argument("--json", action="store_true")

    build_parser = subparsers.add_parser("build", help="Build thesis DOCX from a workspace config.")
    build_parser.add_argument("--config", type=Path)
    build_parser.add_argument("--output-name")
    build_parser.add_argument("--print-output-path", action="store_true")

    intake_parser = subparsers.add_parser("intake", help="Generate a thesis workspace from a local project path.")
    intake_parser.add_argument("--project-root", type=Path, required=True)
    intake_parser.add_argument("--title", required=True)
    intake_parser.add_argument("--out", type=Path, required=True)
    intake_parser.add_argument("--discipline", default="计算机类")
    intake_parser.add_argument("--chain", choices=["auto", "fisco", "fabric"], default="auto")

    set_active_parser = subparsers.add_parser("set-active-workspace", help="Set the active workspace pointer used by no-argument workflow commands.")
    set_active_parser.add_argument("--config", type=Path, required=True)

    resolve_active_parser = subparsers.add_parser("resolve-active-workspace", help="Resolve the active workspace config path.")
    resolve_active_parser.add_argument("--print-path", action="store_true")

    refresh_handoff_parser = subparsers.add_parser("refresh-handoff", help="Refresh the workspace handoff artifacts.")
    refresh_handoff_parser.add_argument("--config", type=Path)

    review_state_parser = subparsers.add_parser("review-state", help="Set or clear explicit manual review state for the active workflow.")
    review_state_subparsers = review_state_parser.add_subparsers(dest="review_state_command", required=True)
    review_state_set = review_state_subparsers.add_parser("set", help="Request a manual review checkpoint.")
    review_state_set.add_argument("--config", type=Path)
    review_state_set.add_argument(
        "--type",
        required=True,
        choices=[
            "intake_pending_review",
            "project_profile_pending_review",
            "outline_pending_review",
            "chapter_review_required",
            "figure_review_required",
            "final_delivery_pending_review",
        ],
    )
    review_state_set.add_argument("--reason", required=True)
    review_state_set.add_argument("--context-json", default="")
    review_state_clear = review_state_subparsers.add_parser("clear", help="Clear the current manual review checkpoint.")
    review_state_clear.add_argument("--config", type=Path)
    review_state_clear.add_argument("--notes", default="")

    resume_parser = subparsers.add_parser("resume", help="Summarize the current workspace state and recommended next step.")
    resume_parser.add_argument("--config", type=Path)
    resume_parser.add_argument("--json", action="store_true")

    lock_status_parser = subparsers.add_parser("lock-status", help="Inspect the workspace lock state.")
    lock_status_parser.add_argument("--config", type=Path)
    lock_status_parser.add_argument("--json", action="store_true")

    clear_lock_parser = subparsers.add_parser("clear-lock", help="Clear a workspace lock after confirming it is stale.")
    clear_lock_parser.add_argument("--config", type=Path)
    clear_lock_parser.add_argument("--force", action="store_true")

    sync_assets_parser = subparsers.add_parser("sync-workflow-assets", help="Sync workspace-local workflow docs and skills from the current bundle.")
    sync_assets_parser.add_argument("--config", type=Path)

    extract_parser = subparsers.add_parser("extract", help="Extract a structured material pack from a workspace config.")
    extract_parser.add_argument("--config", type=Path)

    extract_code_parser = subparsers.add_parser("extract-code", help="Extract code evidence snippets and white-background screenshots from a workspace config.")
    extract_code_parser.add_argument("--config", type=Path)

    prepare_figures_parser = subparsers.add_parser("prepare-figures", help="Generate project-specific figure assets and update figure_map for a workspace.")
    prepare_figures_parser.add_argument("--config", type=Path)

    prepare_ai_figures_parser = subparsers.add_parser("prepare-ai-figures", help="Generate AI illustration assets into local files for later prepare-figures registration.")
    prepare_ai_figures_parser.add_argument("--config", type=Path)
    prepare_ai_figures_parser.add_argument("--fig", action="append", dest="figures")
    prepare_ai_figures_parser.add_argument("--force", action="store_true")
    prepare_ai_figures_parser.add_argument("--dry-run", action="store_true")

    prepare_reference_guides_parser = subparsers.add_parser("prepare-reference-guides", help="Extract reusable reference-diagram guides into local JSON/Markdown files.")
    prepare_reference_guides_parser.add_argument("--config", type=Path)
    prepare_reference_guides_parser.add_argument("--guide", action="append", dest="guides")
    prepare_reference_guides_parser.add_argument("--force", action="store_true")
    prepare_reference_guides_parser.add_argument("--dry-run", action="store_true")

    reference_library_parser = subparsers.add_parser(
        "reference-library",
        help="Read diagram reference manifests from drawio/dbdia-er/plantuml libraries into one normalized structure.",
    )
    reference_library_parser.add_argument("--library", choices=["drawio", "dbdia-er", "plantuml"])
    reference_library_parser.add_argument("--diagram-type")
    reference_library_parser.add_argument("--workflow-ready-only", action="store_true")
    reference_library_parser.add_argument("--summary", action="store_true")
    reference_library_parser.add_argument("--json", action="store_true")

    scaffold_parser = subparsers.add_parser("scaffold", help="Generate chapter skeletons and literature tasks from a workspace config.")
    scaffold_parser.add_argument("--config", type=Path)

    literature_parser = subparsers.add_parser("literature", help="Generate literature pack and reference registry for a workspace.")
    literature_parser.add_argument("--config", type=Path)
    literature_parser.add_argument("--min-refs", type=int, default=15)
    literature_parser.add_argument("--max-refs", type=int, default=18)
    literature_parser.add_argument("--skip-research-sidecar", action="store_true")

    prepare_outline_parser = subparsers.add_parser("prepare-outline", help="Generate and lock the thesis outline before drafting.")
    prepare_outline_parser.add_argument("--config", type=Path)

    prepare_writing_parser = subparsers.add_parser("prepare-writing", help="Create chapter queue and writing asset skeletons.")
    prepare_writing_parser.add_argument("--config", type=Path)

    prepare_chapter_parser = subparsers.add_parser("prepare-chapter", help="Prepare a full writing packet for one chapter.")
    prepare_chapter_parser.add_argument("--config", type=Path)
    prepare_chapter_parser.add_argument("--chapter", required=True)

    start_chapter_parser = subparsers.add_parser("start-chapter", help="Prepare a chapter packet and generate a start brief for immediate drafting.")
    start_chapter_parser.add_argument("--config", type=Path)
    start_chapter_parser.add_argument("--chapter", required=True)

    finalize_chapter_parser = subparsers.add_parser("finalize-chapter", help="Finalize a drafted/polished chapter and update registry state.")
    finalize_chapter_parser.add_argument("--config", type=Path)
    finalize_chapter_parser.add_argument("--chapter", required=True)
    finalize_chapter_parser.add_argument("--status", choices=["drafted", "polished", "reviewed"], default="polished")

    normalize_citations_parser = subparsers.add_parser("normalize-citations", help="Renumber citations by first appearance and emit a citation audit report.")
    normalize_citations_parser.add_argument("--config", type=Path)

    workspace_check_parser = subparsers.add_parser("check-workspace", help="Check workspace readiness, packet sync state, and review warnings.")
    workspace_check_parser.add_argument("--config", type=Path)

    release_preflight_parser = subparsers.add_parser("release-preflight", help="Run release preflight including compat sync and workspace checks.")
    release_preflight_parser.add_argument("config_path", nargs="?")
    release_preflight_parser.add_argument("--config", dest="config_option", type=Path)

    release_build_parser = subparsers.add_parser("release-build", help="Run release preflight, refresh figures, build DOCX, and write build summary.")
    release_build_parser.add_argument("config_path", nargs="?")
    release_build_parser.add_argument("--config", dest="config_option", type=Path)
    release_build_parser.add_argument("--output-name")

    release_verify_parser = subparsers.add_parser("release-verify", help="Verify a built DOCX or run the full release verify chain from a workspace config.")
    release_verify_parser.add_argument("target", nargs="?")
    release_verify_parser.add_argument("--config", dest="config_option", type=Path)
    release_verify_parser.add_argument("--output-name")

    release_summary_parser = subparsers.add_parser("write-release-summary", help="Write a machine-readable release summary artifact for a workspace.")
    release_summary_parser.add_argument("--config", type=Path)
    release_summary_parser.add_argument("--docx", type=Path)

    build_summary_parser = subparsers.add_parser("write-build-summary", help="Write a machine-readable build summary artifact for a workspace.")
    build_summary_parser.add_argument("--config", type=Path)
    build_summary_parser.add_argument("--docx", type=Path)

    finalization_summary_parser = subparsers.add_parser("write-finalization-summary", help="Write a machine-readable Windows finalization summary artifact for a workspace.")
    finalization_summary_parser.add_argument("--config", type=Path)
    finalization_summary_parser.add_argument("--base-docx", type=Path)
    finalization_summary_parser.add_argument("--final-docx", type=Path)
    finalization_summary_parser.add_argument("--figure-log", type=Path)

    verify_parser = subparsers.add_parser("verify", help="Verify citation anchors in a DOCX or workspace config.")
    verify_parser.add_argument("target", nargs="?", help="DOCX path or workspace config JSON path.")

    postprocess_parser = subparsers.add_parser("postprocess", help="Run Windows Word post-processing.")
    postprocess_parser.add_argument("input_docx", nargs="?")
    postprocess_parser.add_argument("output_docx", nargs="?")
    postprocess_parser.add_argument("--config", type=Path)
    postprocess_parser.add_argument("--figlog", default="")
    postprocess_parser.add_argument("--figlog_out", default="")
    postprocess_parser.add_argument("--print-output-path", action="store_true")

    example_parser = subparsers.add_parser("example", help="Run bundled example-specific tooling.")
    example_subparsers = example_parser.add_subparsers(dest="example_command", required=True)

    example_diagrams = example_subparsers.add_parser("generate-diagrams", help="Generate bundled example diagrams.")
    example_diagrams.add_argument("--example", default="health_record")

    example_skeleton = example_subparsers.add_parser("generate-skeleton", help="Generate bundled example skeleton DOCX.")
    example_skeleton.add_argument("--example", default="health_record")

    smoke_intake_parser = subparsers.add_parser("smoke-intake", help="Run the bundled intake-to-writing-prep smoke sequence for a new workspace.")
    smoke_intake_parser.add_argument("--project-root", type=Path, required=True)
    smoke_intake_parser.add_argument("--title", required=True)
    smoke_intake_parser.add_argument("--out", type=Path, required=True)
    smoke_intake_parser.add_argument("--discipline", default="计算机类")
    smoke_intake_parser.add_argument("--chain", choices=["auto", "fisco", "fabric"], default="auto")
    smoke_intake_parser.add_argument("--min-refs", type=int, default=15)
    smoke_intake_parser.add_argument("--max-refs", type=int, default=18)
    smoke_intake_parser.add_argument("--skip-research-sidecar", action="store_true")

    selftest_parser = subparsers.add_parser("selftest", help="Run bundled workflow regression checks against the fixture and optionally a real workspace.")
    selftest_parser.add_argument("--workspace-config", type=Path)
    selftest_parser.add_argument("--out-root", type=Path)
    selftest_parser.add_argument("--summary", action="store_true", help="Print the ordinary-system coverage contract summary without running the full regression suite.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        info = bundle_version_info()
        if args.json:
            print(json.dumps(info, ensure_ascii=False, indent=2))
            return 0
        print(f"version: {info['version']}")
        print(f"suggested_tag: {info['suggested_tag']}")
        print(f"tag_exists: {str(info['tag_exists']).lower()}")
        print(f"tag_commit: {info['tag_commit'] or 'none'}")
        print(f"version_file: {info['version_file']}")
        print(f"is_prerelease: {str(info['is_prerelease']).lower()}")
        print(f"git_commit: {info['git_commit'] or 'unknown'}")
        print(f"git_dirty: {str(info['git_dirty']).lower()}")
        print(f"latest_semver_tag: {info['latest_semver_tag'] or 'none'}")
        return 0

    if args.command == "build":
        from core.docx.build import main as build_main, resolve_output_docx_path

        config_path = _resolve_config_arg(args.config)
        build_args: list[str] = ["--config", str(config_path)]
        if args.output_name:
            build_args.extend(["--output-name", args.output_name])
        if args.print_output_path:
            build_args.append("--print-output-path")
        if args.print_output_path:
            build_main(build_args)
            return 0

        def _action() -> None:
            build_main(build_args)
            _record_workspace_state(
                config_path,
                "build",
                {
                    "output_docx": str(resolve_output_docx_path(config_path, args.output_name)),
                    "output_name": args.output_name or "",
                },
            )

        _run_with_workspace_lock(config_path, "build", _action)
        return 0

    if args.command == "intake":
        from core.intake import run_intake

        result = run_intake(args.project_root, args.title, args.out, args.discipline, args.chain)
        print(f"workspace_root: {result['workspace_root']}")
        print(f"config_path: {result['config_path']}")
        print(f"manifest_path: {result['manifest_path']}")
        print(f"chain_platform: {result['chain_platform']}")
        return 0

    if args.command == "set-active-workspace":
        result = set_active_workspace(args.config)
        handoff = refresh_workspace_handoff(args.config, trigger="set-active-workspace", command="set-active-workspace")
        append_workspace_execution_log(args.config, "set-active-workspace", {**result, **handoff})
        print(f"active_workspace_json: {result['active_workspace_json']}")
        print(f"config_path: {result['config_path']}")
        print(f"workspace_root: {result['workspace_root']}")
        print(f"handoff_json: {handoff['handoff_json']}")
        print(f"handoff_md: {handoff['handoff_md']}")
        return 0

    if args.command == "resolve-active-workspace":
        pointer = read_active_workspace_pointer()
        config_path = _resolve_config_arg(None)
        if args.print_path:
            print(config_path)
            return 0
        print(f"active_workspace_json: {ACTIVE_WORKSPACE_POINTER_PATH}")
        print(f"config_path: {config_path}")
        print(f"title: {pointer.get('title', '')}")
        print(f"workspace_root: {pointer.get('workspace_root', '')}")
        return 0

    if args.command == "refresh-handoff":
        config_path = _resolve_config_arg(args.config)
        ensure_workspace_mutation_allowed(config_path, "refresh-handoff")
        result = refresh_workspace_handoff(config_path, trigger="refresh-handoff", command="refresh-handoff")
        append_workspace_execution_log(config_path, "refresh-handoff", result)
        print(f"config_path: {result['config_path']}")
        print(f"handoff_json: {result['handoff_json']}")
        print(f"handoff_md: {result['handoff_md']}")
        print(f"phase: {result['phase']}")
        print(f"workflow_signature_status: {result['workflow_signature_status']}")
        print(f"lock_status: {result['lock_status']}")
        return 0

    if args.command == "review-state":
        if args.review_state_command == "set":
            config_path = _resolve_config_arg(args.config)
            ensure_workspace_mutation_allowed(config_path, "review-state set")
            context = json.loads(args.context_json) if args.context_json else {}
            result = request_review_state(
                config_path,
                review_type=args.type,
                reason=args.reason,
                requested_by_command="review-state set",
                context=context,
            )
            _record_workspace_state(
                config_path,
                "review-state set",
                {"review_type": args.type, "reason": args.reason, "context": context},
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.review_state_command == "clear":
            config_path = _resolve_config_arg(args.config)
            ensure_workspace_mutation_allowed(config_path, "review-state clear")
            current_review = read_review_state(config_path)
            semantic_profile_acceptance = _accept_generated_semantic_profile_if_matching_gate(
                config_path,
                current_review,
                args.notes,
            )
            result = clear_review_state(config_path, review_notes=args.notes)
            _record_workspace_state(
                config_path,
                "review-state clear",
                {"review_notes": args.notes, **semantic_profile_acceptance},
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            if semantic_profile_acceptance:
                print(json.dumps({"semantic_profile": semantic_profile_acceptance}, ensure_ascii=False, indent=2))
            return 0

    if args.command == "resume":
        config_path = _resolve_config_arg(args.config)
        lines, handoff = build_resume_lines(config_path)
        _log_readonly_command(
            config_path,
            "resume",
            {
                "phase": handoff["phase"]["name"],
                "next_commands": handoff["next_commands"],
                "workflow_signature_status": handoff["bundle"]["signature_status"],
                "lock_status": handoff["lock"]["state"],
            },
        )
        if args.json:
            print(json.dumps(handoff, ensure_ascii=False, indent=2))
        else:
            for line in lines:
                print(line)
        return 0

    if args.command == "lock-status":
        config_path = _resolve_config_arg(args.config)
        snapshot = build_workspace_snapshot(config_path, trigger="lock-status", command="lock-status", persist_signature=False)
        _log_readonly_command(
            config_path,
            "lock-status",
            {
                "lock_status": snapshot["lock"]["state"],
                "lock_holder": snapshot["lock"]["holder"],
                "workflow_signature_status": snapshot["bundle"]["signature_status"],
            },
        )
        if args.json:
            print(json.dumps(snapshot["lock"], ensure_ascii=False, indent=2))
            return 0
        print(f"config_path: {snapshot['workspace']['config_path']}")
        print(f"lock_status: {snapshot['lock']['state']}")
        print(f"lock_path: {snapshot['lock']['path']}")
        print(f"lock_holder: {snapshot['lock']['holder'] or 'none'}")
        print(f"lock_command: {snapshot['lock']['command'] or 'none'}")
        print(f"lock_created_at: {snapshot['lock']['created_at'] or 'none'}")
        print(f"lock_expires_at: {snapshot['lock']['expires_at'] or 'none'}")
        return 0

    if args.command == "clear-lock":
        config_path = _resolve_config_arg(args.config)
        ensure_workspace_mutation_allowed(config_path, "clear-lock")
        result = release_workspace_lock(config_path, "clear-lock", force=args.force)
        _record_workspace_state(config_path, "clear-lock", {"force": args.force, **result})
        print(f"lock_path: {result['lock_path']}")
        print(f"lock_status: {result['state']}")
        return 0

    if args.command == "sync-workflow-assets":
        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "sync-workflow-assets",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "sync-workflow-assets", inner), inner)[1]
            )(sync_workspace_workflow_assets(config_path)),
        )
        print(f"workflow_readme: {result['workflow_readme']}")
        print(f"workflow_assets_state_json: {result['workflow_assets_state_json']}")
        print(f"bundle_signature: {result['bundle_signature']}")
        print(f"synced_at: {result['synced_at']}")
        print(f"synced_doc_count: {result['synced_doc_count']}")
        print(f"synced_skill_count: {result['synced_skill_count']}")
        return 0

    if args.command == "extract":
        from core.extract import run_extract

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "extract",
            lambda: (lambda inner: (_record_workspace_state(config_path, "extract", inner), inner)[1])(run_extract(config_path)),
        )
        if result.get("semantic_profile_review_required"):
            auto_review = maybe_request_review_state(
                config_path,
                review_type="project_profile_pending_review",
                reason="workspace semantic profile was generated from extracted evidence and should be reviewed before formal writing and figure decisions",
                requested_by_command="extract",
                context={
                    "stage": "extract",
                    "semantic_profile_json": result.get("semantic_profile_json", ""),
                    "semantic_profile_status": (result.get("semantic_profile_review_status") or {}).get("status", ""),
                },
            )
            _record_workspace_state(config_path, "extract", {**result, "auto_review_state": auto_review})
        print(f"material_pack_json: {result['material_pack_json']}")
        print(f"material_pack_md: {result['material_pack_md']}")
        if result.get("semantic_profile_json"):
            print(f"semantic_profile_json: {result['semantic_profile_json']}")
        if result.get("semantic_profile_compatibility_warning"):
            print(f"semantic_profile_warning: {result['semantic_profile_compatibility_warning']['message']}")
        return 0

    if args.command == "extract-code":
        from core.extraction.code_evidence import run_extract_code

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "extract-code",
            lambda: (lambda inner: (_record_workspace_state(config_path, "extract-code", inner), inner)[1])(run_extract_code(config_path)),
        )
        print(f"code_evidence_pack_json: {result['code_evidence_pack_json']}")
        print(f"code_evidence_pack_md: {result['code_evidence_pack_md']}")
        print(f"code_snippets_dir: {result['code_snippets_dir']}")
        print(f"code_screenshots_dir: {result['code_screenshots_dir']}")
        return 0

    if args.command == "prepare-figures":
        from core.figures.orchestrator import run_prepare_figures

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-figures",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "prepare-figures", {"generated_figures": len(inner["generated_figures"])}), inner)[1]
            )(run_prepare_figures(config_path)),
        )
        auto_review = maybe_request_review_state(
            config_path,
            review_type="figure_review_required",
            reason="figure assets have been regenerated and should be manually reviewed before final delivery decisions",
            requested_by_command="prepare-figures",
            context={"stage": "prepare-figures", "generated_figures": len(result["generated_figures"])},
        )
        _record_workspace_state(config_path, "prepare-figures", {"generated_figures": len(result["generated_figures"]), "auto_review_state": auto_review})
        print(f"config_path: {result['config_path']}")
        print(f"diagram_dir: {result['diagram_dir']}")
        print(f"generated_figures: {len(result['generated_figures'])}")
        for item in result["generated_figures"]:
            print(f"{item['figure_no']} [{item.get('status', 'rendered')}]: {item['path']}")
        return 0

    if args.command == "prepare-ai-figures":
        from core.figures.ai_image_generation import run_prepare_ai_figures

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-ai-figures",
            lambda: (
                lambda inner: (
                    _record_workspace_state(
                        config_path,
                        "prepare-ai-figures",
                        {
                            "figure_count": len(inner["prepared_figures"]),
                            "dry_run": args.dry_run,
                            "force": args.force,
                            "figures": args.figures or [],
                        },
                    ),
                    inner,
                )[1]
            )(run_prepare_ai_figures(config_path, args.figures, force=args.force, dry_run=args.dry_run)),
        )
        _print_prepare_ai_figures_result(result)
        return 0

    if args.command == "prepare-reference-guides":
        from core.figures.reference_guides import run_prepare_reference_guides

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-reference-guides",
            lambda: (
                lambda inner: (
                    _record_workspace_state(
                        config_path,
                        "prepare-reference-guides",
                        {
                            "guide_count": len(inner["prepared_guides"]),
                            "dry_run": args.dry_run,
                            "force": args.force,
                            "guides": args.guides or [],
                        },
                    ),
                    inner,
                )[1]
            )(run_prepare_reference_guides(config_path, args.guides, force=args.force, dry_run=args.dry_run)),
        )
        _print_prepare_reference_guides_result(result)
        return 0

    if args.command == "scaffold":
        from core.scaffold import run_scaffold

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "scaffold",
            lambda: (lambda inner: (_record_workspace_state(config_path, "scaffold", inner), inner)[1])(run_scaffold(config_path)),
        )
        auto_review = maybe_request_review_state(
            config_path,
            review_type="project_profile_pending_review",
            reason="project profile and chapter scaffold have been refreshed and should be reviewed before broader workflow continuation",
            requested_by_command="scaffold",
            context={"stage": "scaffold"},
        )
        _record_workspace_state(config_path, "scaffold", {**result, "auto_review_state": auto_review})
        print(f"polished_dir: {result['polished_dir']}")
        print(f"literature_plan: {result['literature_plan']}")
        print(f"initialized_chapters: {len(result.get('initialized_chapters', []))}")
        print(f"refreshed_chapters: {len(result.get('refreshed_chapters', []))}")
        print(f"skipped_existing_chapters: {len(result.get('skipped_existing_chapters', []))}")
        return 0

    if args.command == "literature":
        from core.writing import run_literature

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "literature",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "literature", inner), inner)[1]
            )(run_literature(config_path, args.min_refs, args.max_refs, enable_research_sidecar=not args.skip_research_sidecar)),
        )
        print(f"literature_pack_json: {result['literature_pack_json']}")
        print(f"literature_pack_md: {result['literature_pack_md']}")
        print(f"reference_registry_json: {result['reference_registry_json']}")
        print(f"research_index_json: {result['research_index_json']}")
        print(f"research_index_md: {result['research_index_md']}")
        return 0

    if args.command == "prepare-outline":
        from core.writing import run_prepare_outline

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-outline",
            lambda: (lambda inner: (_record_workspace_state(config_path, "prepare-outline", inner), inner)[1])(run_prepare_outline(config_path)),
        )
        auto_review = maybe_request_review_state(
            config_path,
            review_type="outline_pending_review",
            reason="thesis outline has been regenerated and should be locked by manual review before chapter progression",
            requested_by_command="prepare-outline",
            context={"stage": "prepare-outline"},
        )
        _record_workspace_state(config_path, "prepare-outline", {**result, "auto_review_state": auto_review})
        print(f"thesis_outline_json: {result['thesis_outline_json']}")
        print(f"thesis_outline_md: {result['thesis_outline_md']}")
        return 0

    if args.command == "prepare-writing":
        from core.writing import run_prepare_writing

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-writing",
            lambda: (lambda inner: (_record_workspace_state(config_path, "prepare-writing", inner), inner)[1])(run_prepare_writing(config_path)),
        )
        auto_review = maybe_request_review_state(
            config_path,
            review_type="outline_pending_review",
            reason="chapter queue has been regenerated from the current outline and should be confirmed before drafting continues",
            requested_by_command="prepare-writing",
            context={"stage": "prepare-writing"},
        )
        _record_workspace_state(config_path, "prepare-writing", {**result, "auto_review_state": auto_review})
        print(f"chapter_queue_json: {result['chapter_queue_json']}")
        return 0

    if args.command == "prepare-chapter":
        from core.writing import run_prepare_chapter

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "prepare-chapter",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "prepare-chapter", {"chapter": args.chapter, **inner}), inner)[1]
            )(run_prepare_chapter(config_path, args.chapter)),
        )
        print(f"packet_json: {result['packet_json']}")
        print(f"packet_md: {result['packet_md']}")
        print(f"brief_md: {result['brief_md']}")
        return 0

    if args.command == "start-chapter":
        from core.writing import run_start_chapter

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "start-chapter",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "start-chapter", {"chapter": args.chapter, **inner}), inner)[1]
            )(run_start_chapter(config_path, args.chapter)),
        )
        print(f"packet_json: {result['packet_json']}")
        print(f"packet_md: {result['packet_md']}")
        print(f"brief_md: {result['brief_md']}")
        print(f"start_md: {result['start_md']}")
        print(f"target_chapter: {result['target_chapter']}")
        return 0

    if args.command == "finalize-chapter":
        from core.writing import run_finalize_chapter

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "finalize-chapter",
            lambda: (
                lambda inner: (
                    _record_workspace_state(config_path, "finalize-chapter", {"chapter": args.chapter, "status": args.status, **inner}),
                    inner,
                )[1]
            )(run_finalize_chapter(config_path, args.chapter, args.status)),
        )
        auto_review: dict[str, Any] | None = None
        if args.status == "polished":
            auto_review = maybe_request_review_state(
                config_path,
                review_type="chapter_review_required",
                reason=f"{args.chapter} has been polished and now requires manual review before reviewed status",
                requested_by_command="finalize-chapter",
                context={"stage": "finalize-chapter", "chapter": args.chapter, "status": args.status},
            )
            _record_workspace_state(
                config_path,
                "finalize-chapter",
                {"chapter": args.chapter, "status": args.status, **result, "auto_review_state": auto_review},
            )
        elif args.status == "reviewed":
            auto_review = clear_matching_review_state(
                config_path,
                review_type="chapter_review_required",
                context_filters={"chapter": args.chapter},
                review_notes=f"{args.chapter} marked reviewed; clearing matching chapter review gate",
            )
            _record_workspace_state(
                config_path,
                "finalize-chapter",
                {"chapter": args.chapter, "status": args.status, **result, "auto_review_state": auto_review},
            )
        print(f"review_md: {result['review_md']}")
        print(f"references_md: {result['references_md']}")
        print(f"citation_audit_md: {result['citation_audit_md']}")
        print(f"chapter_queue_json: {result['chapter_queue_json']}")
        return 0

    if args.command == "normalize-citations":
        from core.writing import run_normalize_citations

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "normalize-citations",
            lambda: (lambda inner: (_record_workspace_state(config_path, "normalize-citations", inner), inner)[1])(run_normalize_citations(config_path)),
        )
        print(f"reference_registry_json: {result['reference_registry_json']}")
        print(f"references_md: {result['references_md']}")
        print(f"citation_audit_md: {result['citation_audit_md']}")
        return 0

    if args.command == "check-workspace":
        config_path = _resolve_config_arg(args.config)
        return _run_workspace_check_command(config_path, "check-workspace")

    if args.command == "release-preflight":
        config_path = _resolve_release_config_input(args.config_option, args.config_path)
        return _run_release_preflight_command(config_path, "release-preflight")

    if args.command == "release-build":
        from core.runtime.release_summary import run_write_build_summary

        config_path = _resolve_release_config_input(args.config_option, args.config_path)
        current_review = read_review_state(config_path)
        if current_review.get("status") == "pending" and str(current_review.get("review_type") or "").strip() == "figure_review_required":
            print("release-build is blocked until the pending figure review gate is cleared.", file=sys.stderr)
            print(f"review_reason: {current_review.get('reason') or 'figure_review_required is pending'}", file=sys.stderr)
            print(f"next_command: python3 workflow_bundle/tools/cli.py review-state clear --config {config_path}", file=sys.stderr)
            return 2
        preflight_status = _run_release_preflight_command(config_path, "release-build-preflight")
        if preflight_status != 0:
            return preflight_status
        result = _run_release_build_flow(config_path, args.output_name, "release-build")
        _print_prepare_figures_result(result)
        print(f"docx_path: {result['docx_path']}")
        summary = run_write_build_summary(config_path, result["docx_path"])
        _record_workspace_state(
            config_path,
            "release-build",
            {
                "docx_path": str(result["docx_path"]),
                "output_name": result["output_name"],
                "generated_figures": len(result["generated_figures"]),
                **summary,
            },
        )
        print(f"build_summary_json: {summary['build_summary_json']}")
        print(f"build_run_json: {summary['build_run_json']}")
        return 0

    if args.command == "release-verify":
        from core.runtime.release_summary import run_write_release_summary
        from core.validation.citation_links import verify_citation_links

        config_mode = bool(args.config_option) or not args.target or str(args.target).lower().endswith(".json")
        if config_mode:
            config_arg = None if args.config_option or not args.target or not str(args.target).lower().endswith(".json") else args.target
            config_path = _resolve_release_config_input(args.config_option, config_arg)
            current_review = read_review_state(config_path)
            if current_review.get("status") == "pending":
                pending_type = str(current_review.get("review_type") or "").strip()
                if pending_type in {"figure_review_required", "chapter_review_required"}:
                    print("release-verify is blocked until the pending review gate is cleared.", file=sys.stderr)
                    print(f"review_type: {pending_type}", file=sys.stderr)
                    print(f"review_reason: {current_review.get('reason') or f'{pending_type} is pending'}", file=sys.stderr)
                    print(f"next_command: python3 workflow_bundle/tools/cli.py review-state clear --config {config_path}", file=sys.stderr)
                    return 2
            preflight_status = _run_release_preflight_command(config_path, "release-verify-preflight")
            if preflight_status != 0:
                return preflight_status
            result = _run_release_build_flow(config_path, args.output_name, "release-verify")
            _print_prepare_figures_result(result)
            print(f"docx_path: {result['docx_path']}")
            verify_status = verify_citation_links(result["docx_path"], config_path)
            if verify_status != 0:
                _record_workspace_state(
                    config_path,
                    "release-verify",
                    {
                        "docx_path": str(result["docx_path"]),
                        "output_name": result["output_name"],
                        "generated_figures": len(result["generated_figures"]),
                        "verify_status": verify_status,
                    },
                )
                return verify_status
            summary = run_write_release_summary(config_path, result["docx_path"])
            auto_review = maybe_request_review_state(
                config_path,
                review_type="final_delivery_pending_review",
                reason="release verification completed and the final delivery artifact should be manually reviewed before handoff",
                requested_by_command="release-verify",
                context={"stage": "release-verify", "docx_path": str(result["docx_path"])},
            )
            _record_workspace_state(
                config_path,
                "release-verify",
                {
                    "docx_path": str(result["docx_path"]),
                    "output_name": result["output_name"],
                    "generated_figures": len(result["generated_figures"]),
                    "auto_review_state": auto_review,
                    **summary,
                },
            )
            print(f"release_summary_json: {summary['release_summary_json']}")
            print(f"release_run_json: {summary['release_run_json']}")
            return 0

        if args.output_name:
            print("--output-name is only supported when release-verify builds from a workspace config.", file=sys.stderr)
            return 2

        docx_path, verify_config = _resolve_verify_inputs(args.target)
        return verify_citation_links(docx_path, verify_config)

    if args.command == "write-release-summary":
        from core.runtime.release_summary import run_write_release_summary

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "write-release-summary",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "write-release-summary", inner), inner)[1]
            )(run_write_release_summary(config_path, args.docx)),
        )
        print(f"release_summary_json: {result['release_summary_json']}")
        print(f"release_run_json: {result['release_run_json']}")
        return 0

    if args.command == "write-build-summary":
        from core.runtime.release_summary import run_write_build_summary

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "write-build-summary",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "write-build-summary", inner), inner)[1]
            )(run_write_build_summary(config_path, args.docx)),
        )
        print(f"build_summary_json: {result['build_summary_json']}")
        print(f"build_run_json: {result['build_run_json']}")
        return 0

    if args.command == "write-finalization-summary":
        from core.runtime.release_summary import run_write_finalization_summary

        config_path = _resolve_config_arg(args.config)
        result = _run_with_workspace_lock(
            config_path,
            "write-finalization-summary",
            lambda: (
                lambda inner: (_record_workspace_state(config_path, "write-finalization-summary", inner), inner)[1]
            )(run_write_finalization_summary(config_path, args.base_docx, args.final_docx, args.figure_log)),
        )
        print(f"final_summary_json: {result['final_summary_json']}")
        print(f"final_run_json: {result['final_run_json']}")
        return 0

    if args.command == "verify":
        from core.validation.citation_links import verify_citation_links

        docx_path, verify_config = _resolve_verify_inputs(args.target)
        return verify_citation_links(docx_path, verify_config)

    if args.command == "postprocess":
        from core.runtime.release_summary import run_write_finalization_summary

        try:
            config_path, input_docx, output_docx, figlog, figlog_out = _resolve_postprocess_targets(args)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2

        if args.print_output_path:
            print(output_docx)
            return 0

        postprocess_main = None
        local_import_error: ModuleNotFoundError | None = None
        try:
            from windows.postprocess_word_format import main as postprocess_main
        except ModuleNotFoundError as exc:
            local_import_error = exc
            if not _is_wsl_runtime():
                print(f"windows-only dependency unavailable: {exc}", file=sys.stderr)
                return 1
        def _postprocess_action() -> tuple[int, dict[str, Any] | None]:
            if postprocess_main is not None:
                local_args = [
                    str(input_docx),
                    str(output_docx),
                ]
                if config_path:
                    local_args.extend(["--config", str(config_path)])
                local_args.extend(
                    [
                        "--figlog",
                        figlog,
                        "--figlog_out",
                        figlog_out,
                    ]
                )
                exit_code = int(
                    postprocess_main(local_args)
                    or 0
                )
            else:
                if local_import_error is not None:
                    print(f"windows-only dependency unavailable locally, falling back to Windows bridge: {local_import_error}", file=sys.stderr)
                exit_code = _run_postprocess_via_windows_bridge(config_path, input_docx, output_docx, figlog, figlog_out)
            summary: dict[str, Any] | None = None
            if exit_code == 0 and config_path:
                summary = run_write_finalization_summary(config_path, input_docx, output_docx, Path(figlog_out) if figlog_out else None)
                _record_workspace_state(config_path, "postprocess", summary)
                if str(summary.get("citation_superscript_compare_ok", "")).lower() != "true":
                    print("Windows finalization citation superscript audit failed.", file=sys.stderr)
                    exit_code = 1
            return exit_code, summary

        if config_path:
            result, summary = _run_with_workspace_lock(config_path, "postprocess", _postprocess_action)
        else:
            result, summary = _postprocess_action()
        if result == 0 and config_path and summary:
            print(f"final_summary_json: {summary['final_summary_json']}")
            print(f"final_run_json: {summary['final_run_json']}")
        return result

    if args.command == "example":
        return _run_example(args.example, args.example_command)

    if args.command == "smoke-intake":
        from core.intake import run_intake

        intake_result = run_intake(args.project_root, args.title, args.out, args.discipline, args.chain)
        config_path = Path(intake_result["config_path"])
        cli_path = Path(__file__).resolve()
        smoke_steps = [
            ["extract-code", "--config", str(config_path)],
            ["extract", "--config", str(config_path)],
            ["scaffold", "--config", str(config_path)],
            [
                "literature",
                "--config",
                str(config_path),
                "--min-refs",
                str(args.min_refs),
                "--max-refs",
                str(args.max_refs),
            ],
            ["prepare-outline", "--config", str(config_path)],
            ["prepare-writing", "--config", str(config_path)],
            ["set-active-workspace", "--config", str(config_path)],
            ["resume", "--config", str(config_path)],
        ]
        if args.skip_research_sidecar:
            smoke_steps[3].append("--skip-research-sidecar")
        for subcmd in smoke_steps:
            completed = subprocess.run(
                [sys.executable, str(cli_path), *subcmd],
                text=True,
                capture_output=True,
                check=False,
            )
            if completed.stdout:
                print(completed.stdout.rstrip())
            if completed.returncode != 0:
                if completed.stderr:
                    print(completed.stderr.rstrip(), file=sys.stderr)
                return completed.returncode
        return 0

    if args.command == "selftest":
        if args.summary:
            from core.validation.ordinary_system_coverage import ordinary_system_coverage_contract_summary

            summary = ordinary_system_coverage_contract_summary()
            print(f"ordinary_system_validated_fixture_count: {summary['validated_fixture_count']}")
            print(
                "ordinary_system_project_families: "
                + ", ".join(str(item) for item in summary["covered_project_families"])
            )
            print(
                "ordinary_system_module_families: "
                + ", ".join(str(item) for item in summary["stable_module_families"])
            )
            print(
                "ordinary_system_pending_edge_families: "
                + json.dumps(summary["pending_edge_families"], ensure_ascii=False)
            )
            return 0
        from core.selftest import run_selftest

        result = run_selftest(args.workspace_config, args.out_root)
        print(f"out_root: {result['out_root']}")
        print(f"summary_json: {result['summary_json']}")
        fixture = result.get("fixture") or {}
        print(f"fixture_status: {fixture.get('status', 1)}")
        ordinary_coverage = result.get("ordinary_system_coverage_summary") or {}
        if ordinary_coverage:
            print(f"ordinary_system_coverage_status: {ordinary_coverage.get('status', 1)}")
            print(
                "ordinary_system_validated_fixture_count: "
                f"{ordinary_coverage.get('validated_fixture_count', 0)}"
            )
            covered_project_families = ordinary_coverage.get("covered_project_families") or []
            if covered_project_families:
                print(
                    "ordinary_system_project_families: "
                    + ", ".join(str(item) for item in covered_project_families)
                )
            stable_module_families = ordinary_coverage.get("stable_module_families") or []
            if stable_module_families:
                print(
                    "ordinary_system_module_families: "
                    + ", ".join(str(item) for item in stable_module_families)
                )
            pending_edge_families = ordinary_coverage.get("pending_edge_families") or []
            if pending_edge_families:
                print(
                    "ordinary_system_pending_edge_families: "
                    + json.dumps(pending_edge_families, ensure_ascii=False)
                )
        if fixture.get("workspace_root"):
            print(f"fixture_workspace_root: {fixture['workspace_root']}")
        workspace = result.get("workspace") or {}
        if workspace:
            print(f"workspace_status: {workspace.get('status', 1)}")
            if workspace.get("config_path"):
                print(f"workspace_config: {workspace['config_path']}")
            if workspace.get("docx_path"):
                print(f"workspace_docx: {workspace['docx_path']}")
        if result.get("error"):
            print(result["error"], file=sys.stderr)
        return int(result.get("status", 1))

    if args.command == "reference-library":
        from core.figures.reference_library import load_reference_library_index, summarize_reference_library

        if args.summary:
            result = summarize_reference_library(library_id=args.library)
        else:
            result = load_reference_library_index(
                library_id=args.library,
                diagram_type=args.diagram_type,
                workflow_ready_only=args.workflow_ready_only,
            )
        if args.json or args.summary:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        for item in result:
            print(
                f"{item['library_id']}::{item['diagram_type']}::{item['diagram_id']} "
                f"[{item['template_level'] or 'unknown'}] "
                f"primary={item['primary_export'] or 'none'} "
                f"workflow_ready={str(item['workflow_ready']).lower()}"
            )
        return 0

    parser.error(f"unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except WorkspaceMutationBlockedError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
