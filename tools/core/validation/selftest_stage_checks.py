from __future__ import annotations

from pathlib import Path


def run_bundle_example_readonly_checks(
    *,
    stage: dict,
    logs_dir: Path,
    cli_path: Path,
    python_executable: str,
    current_workspace_example_config: Path,
    fixture_config_path: Path,
    run_command_fn,
    record_assertion_fn,
) -> None:
    resume_example_cmd = [
        python_executable,
        str(cli_path),
        "resume",
        "--config",
        str(current_workspace_example_config),
    ]
    resume_example_result, resume_example_stdout, _ = run_command_fn(
        resume_example_cmd,
        "01b-resume-bundle-example-readonly",
        logs_dir,
    )
    stage["commands"].append(resume_example_result)
    record_assertion_fn(
        stage,
        "bundle_example_resume_status",
        resume_example_result["returncode"] == 0,
        resume_example_result["returncode"],
        "bundle example resume did not expose readonly mutation safety",
    )
    record_assertion_fn(
        stage,
        "bundle_example_resume_mutation_safety",
        "workspace_mutation_safety: blocked" in resume_example_stdout,
        resume_example_stdout,
        "bundle example resume did not expose readonly mutation safety",
    )

    set_active_example_cmd = [
        python_executable,
        str(cli_path),
        "set-active-workspace",
        "--config",
        str(current_workspace_example_config),
    ]
    set_active_example_result, _, set_active_example_stderr = run_command_fn(
        set_active_example_cmd,
        "01c-set-active-bundle-example-blocked",
        logs_dir,
    )
    stage["commands"].append(set_active_example_result)
    record_assertion_fn(
        stage,
        "bundle_example_set_active_blocked",
        set_active_example_result["returncode"] != 0,
        set_active_example_result["returncode"],
        "bundle example set-active-workspace was not blocked",
    )
    record_assertion_fn(
        stage,
        "bundle_example_set_active_reason",
        "`set-active-workspace` is blocked" in set_active_example_stderr,
        set_active_example_stderr,
        "bundle example set-active-workspace was not blocked",
    )

    resolve_active_cmd = [
        python_executable,
        str(cli_path),
        "resolve-active-workspace",
        "--print-path",
    ]
    resolve_active_result, resolve_active_stdout, _ = run_command_fn(
        resolve_active_cmd,
        "01d-resolve-active-after-blocked-example",
        logs_dir,
    )
    stage["commands"].append(resolve_active_result)
    active_after_blocked = resolve_active_stdout.strip()
    record_assertion_fn(
        stage,
        "active_workspace_preserved_after_blocked_set_active",
        resolve_active_result["returncode"] == 0,
        resolve_active_result["returncode"],
        "blocked bundle example set-active-workspace altered active workspace pointer",
    )
    record_assertion_fn(
        stage,
        "active_workspace_still_fixture_after_blocked_set_active",
        active_after_blocked == str(fixture_config_path),
        active_after_blocked,
        "blocked bundle example set-active-workspace altered active workspace pointer",
    )

    extract_example_cmd = [
        python_executable,
        str(cli_path),
        "extract",
        "--config",
        str(current_workspace_example_config),
    ]
    extract_example_result, _, extract_example_stderr = run_command_fn(
        extract_example_cmd,
        "01e-extract-bundle-example-blocked",
        logs_dir,
    )
    stage["commands"].append(extract_example_result)
    record_assertion_fn(
        stage,
        "bundle_example_extract_blocked",
        extract_example_result["returncode"] != 0,
        extract_example_result["returncode"],
        "bundle example extract was not blocked",
    )
    record_assertion_fn(
        stage,
        "bundle_example_extract_reason",
        "`extract` is blocked" in extract_example_stderr,
        extract_example_stderr,
        "bundle example extract was not blocked",
    )

    check_example_cmd = [
        python_executable,
        str(cli_path),
        "check-workspace",
        "--config",
        str(current_workspace_example_config),
    ]
    check_example_result, check_example_stdout, _ = run_command_fn(
        check_example_cmd,
        "01f-check-workspace-bundle-example",
        logs_dir,
    )
    stage["commands"].append(check_example_result)
    record_assertion_fn(
        stage,
        "bundle_example_check_workspace_nonzero",
        check_example_result["returncode"] != 0,
        check_example_result["returncode"],
        "bundle example check-workspace did not report mutation blocking",
    )
    record_assertion_fn(
        stage,
        "bundle_example_check_workspace_blocking_section",
        "Blocking workspace mutation issues:" in check_example_stdout,
        check_example_stdout,
        "bundle example check-workspace did not report mutation blocking",
    )
