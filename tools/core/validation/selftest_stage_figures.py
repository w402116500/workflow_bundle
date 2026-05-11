from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from PIL import Image


def run_figure_runtime_prepare_checks(
    *,
    stage: dict,
    logs_dir: Path,
    cli_path: Path,
    python_executable: str,
    fixture_workspace: Path,
    config_path: Path,
    selftest_er_dsl: str,
    selftest_generic_er_table_details: list[dict[str, Any]],
    run_command_fn,
    require_fn,
    record_assertion_fn,
    record_path_exists_assertion_fn,
    write_json,
    read_json,
    load_workspace_context,
    figure_runtime_blocking_entries_fn,
    build_generic_er_dsl_fn,
    default_er_output_name_fn,
    default_plantuml_output_name_fn,
) -> None:
    fixture_er_source = fixture_workspace / "docs" / "figure_specs" / "selftest-er.dbdia"
    fixture_er_source.parent.mkdir(parents=True, exist_ok=True)
    fixture_er_source.write_text(selftest_er_dsl, encoding="utf-8")
    fixture_config = read_json(config_path)
    fixture_plantuml_source = fixture_workspace / "docs" / "figure_specs" / "selftest-usecase.puml"
    fixture_plantuml_source.write_text(
        "\n".join(
            [
                "@startuml",
                "!pragma layout smetana",
                "left to right direction",
                "skinparam monochrome true",
                "skinparam shadowing false",
                "skinparam backgroundColor white",
                "skinparam defaultFontName \"Noto Sans CJK SC\"",
                "skinparam packageStyle rectangle",
                "actor 平台管理员 as Admin",
                "actor 审计员 as Auditor",
                "rectangle 自测试系统 {",
                "  usecase \"账号治理\" as UC1",
                "  usecase \"审计核验\" as UC2",
                "}",
                "Admin --> UC1",
                "Auditor --> UC2",
                "@enduml",
                "",
            ]
        ),
        encoding="utf-8",
    )
    fixture_static_source = fixture_workspace / "docs" / "figure_specs" / "selftest-static-figure.png"
    fixture_static_source.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (320, 200), (255, 255, 255)).save(fixture_static_source)
    fixture_config["static_figure_specs"] = {
        "4.1": {
            "caption": "图4.1 自测试静态架构图",
            "source_path": "docs/figure_specs/selftest-static-figure.png",
            "enabled": True,
            "override_builtin": True,
        }
    }
    fixture_config["er_figure_specs"] = {
        "4.2": {
            "caption": "图4.2 自测试通用E-R图",
            "source_path": "docs/figure_specs/selftest-er.dbdia",
            "enabled": True,
            "render_options": {
                "rankdir": "TB",
                "nodesep": 0.24,
                "ranksep": 0.42,
            },
        }
    }
    fixture_config["plantuml_figure_specs"] = {
        "3.2": {
            "caption": "图3.2 自测试 PlantUML 用例图",
            "source_path": "docs/figure_specs/selftest-usecase.puml",
            "output_name": "generated/fig3-2-selftest-usecase.png",
            "enabled": True,
            "override_builtin": True,
        }
    }
    write_json(config_path, fixture_config)

    fixture_ctx = load_workspace_context(config_path)
    runtime_entries = figure_runtime_blocking_entries_fn(
        fixture_ctx["config"],
        fixture_ctx["manifest"],
        fixture_ctx["workspace_root"],
    )
    blocked_renderers = {str(entry.get("renderer") or "").strip() for entry in runtime_entries if entry.get("renderer")}
    if runtime_entries:
        runtime_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
        runtime_check_result, runtime_check_stdout, _ = run_command_fn(
            runtime_check_cmd,
            "04a-check-workspace-figure-runtime",
            logs_dir,
        )
        stage["commands"].append(runtime_check_result)
        record_assertion_fn(
            stage,
            "fixture_figure_runtime_blocking_status",
            runtime_check_result["returncode"] != 0,
            runtime_check_result["returncode"],
            "fixture figure runtime blockers were not surfaced by check-workspace",
        )
        record_assertion_fn(
            stage,
            "fixture_figure_runtime_blocking_section",
            "Blocking figure runtime issues:" in runtime_check_stdout,
            "Blocking figure runtime issues:" in runtime_check_stdout,
            "fixture figure runtime blockers were not surfaced by check-workspace",
        )

        for entry in runtime_entries:
            expected_token = f"图{entry['figure_no']} [{entry['renderer']}]"
            record_assertion_fn(
                stage,
                f"fixture_figure_runtime_blocking_entry:{entry['figure_no']}",
                expected_token in runtime_check_stdout and str(entry["message"]) in runtime_check_stdout,
                runtime_check_stdout,
                f"fixture figure runtime blocker was not reported for {entry['figure_no']}",
            )

        runnable_fixture_config = read_json(config_path)
        if "reference-source" in blocked_renderers:
            runnable_fixture_config["er_figure_specs"]["4.2"]["enabled"] = False
        if "reference-source" in blocked_renderers:
            runnable_fixture_config["plantuml_figure_specs"]["3.2"]["enabled"] = False
        write_json(config_path, runnable_fixture_config)

    prepare_figures_cmd = [python_executable, str(cli_path), "prepare-figures", "--config", str(config_path)]
    prepare_figures_result, _, _ = run_command_fn(prepare_figures_cmd, "05-prepare-figures", logs_dir)
    stage["commands"].append(prepare_figures_result)
    require_fn(prepare_figures_result["returncode"] == 0, "fixture prepare-figures failed after filtering runtime-blocked figure specs")

    generic_er_dsl = build_generic_er_dsl_fn(selftest_generic_er_table_details, [])
    generic_relation_names = re.findall(r"<\s*([^>]+)\s*>", generic_er_dsl)
    record_assertion_fn(
        stage,
        "fixture_generic_er_multi_relation_present",
        len(generic_relation_names) >= 4,
        generic_relation_names,
        "fixture generic er fallback emitted duplicate relationship identifiers",
    )
    record_assertion_fn(
        stage,
        "fixture_generic_er_multi_relation_unique",
        len(generic_relation_names) == len(set(generic_relation_names)),
        generic_relation_names,
        "fixture generic er fallback emitted duplicate relationship identifiers",
    )
    record_assertion_fn(
        stage,
        "fixture_generic_er_chinese_labels",
        bool(re.search(r"[\u4e00-\u9fff]", generic_er_dsl)),
        generic_er_dsl,
        "fixture generic er fallback should emit Chinese ER display labels",
    )

    refreshed_fixture_config = read_json(config_path)
    generated_src_dir = fixture_workspace / "docs" / "images" / "generated_src"
    generated_dir = fixture_workspace / "docs" / "images"
    static_cfg = (refreshed_fixture_config.get("figure_map") or {}).get("4.1", {})
    static_spec = ((refreshed_fixture_config.get("static_figure_specs") or {}).get("4.1") or {})
    expected_static_renderer = "ai-image" if bool(static_spec.get("override_builtin")) else "static-image"
    static_output_path = fixture_workspace / str(static_cfg.get("path") or "")
    record_assertion_fn(
        stage,
        "fixture_static_renderer",
        str(static_cfg.get("renderer") or "") == expected_static_renderer,
        str(static_cfg.get("renderer") or ""),
        f"fixture static figure spec did not resolve with {expected_static_renderer} renderer",
    )
    record_assertion_fn(
        stage,
        "fixture_static_output_exists",
        static_output_path.exists(),
        str(static_output_path),
        f"fixture static figure spec did not resolve with {expected_static_renderer} renderer",
    )

    if "reference-source" not in blocked_renderers:
        figure_cfg = (refreshed_fixture_config.get("figure_map") or {}).get("4.2", {})
        record_assertion_fn(
            stage,
            "fixture_generic_er_renderer",
            str(figure_cfg.get("renderer") or "") == "reference-source",
            str(figure_cfg.get("renderer") or ""),
            "fixture generic er renderer did not match the unified reference-source path",
        )

        generated_er_path = fixture_workspace / str(figure_cfg.get("path") or "")
        record_path_exists_assertion_fn(
            stage,
            "fixture_generic_er_output_exists",
            generated_er_path,
            f"fixture generic er output missing: {generated_er_path}",
        )

        stale_placeholder_size = (64, 64)
        Image.new("RGB", stale_placeholder_size, (255, 255, 255)).save(generated_er_path)
        stale_renderer_cfg = read_json(config_path)
        stale_renderer_map = dict(stale_renderer_cfg.get("figure_map") or {})
        stale_renderer_entry = dict(stale_renderer_map.get("4.2") or {})
        stale_renderer_entry["spec_hash"] = "legacy-stale-er-output"
        stale_renderer_map["4.2"] = stale_renderer_entry
        stale_renderer_cfg["figure_map"] = stale_renderer_map
        write_json(config_path, stale_renderer_cfg)

        rerender_er_cmd = [python_executable, str(cli_path), "prepare-figures", "--config", str(config_path)]
        rerender_er_result, rerender_er_stdout, _ = run_command_fn(
            rerender_er_cmd,
            "05a-prepare-figures-er-rerender-negative-adopt",
            logs_dir,
        )
        stage["commands"].append(rerender_er_result)
        require_fn(rerender_er_result["returncode"] == 0, "fixture prepare-figures failed during dbdia-er rerender regression")

        with Image.open(generated_er_path) as rerendered_image:
            rerendered_size = rerendered_image.size
        record_assertion_fn(
            stage,
            "fixture_generic_er_rerender_status",
            "4.2 [rendered]" in rerender_er_stdout,
            rerender_er_stdout,
            "fixture er stale output regression did not force rerender as expected",
        )
        record_assertion_fn(
            stage,
            "fixture_generic_er_rerender_not_placeholder",
            rerendered_size != stale_placeholder_size,
            rerendered_size,
            "fixture er stale output regression did not force rerender as expected",
        )

        stem = Path(default_er_output_name_fn("4.2")).stem
        for filename in (f"{stem}.reference-instantiated.dbdia", f"{stem}.dot", f"{stem}.svg"):
            path = generated_src_dir / filename
            record_path_exists_assertion_fn(
                stage,
                f"fixture_generic_er_sidecar:{filename}",
                path,
                f"fixture generic er sidecar missing: {path}",
            )
        dot_text = (generated_src_dir / f"{stem}.dot").read_text(encoding="utf-8")
        record_assertion_fn(
            stage,
            "fixture_generic_er_render_options_rankdir",
            'rankdir="TB"' in dot_text,
            dot_text,
            "fixture er render_options did not reach patched dot output",
        )
        record_assertion_fn(
            stage,
            "fixture_generic_er_render_options_nodesep",
            'nodesep="0.24"' in dot_text,
            dot_text,
            "fixture er render_options did not reach patched dot output",
        )
    else:
        stage["assertions"].append(
            {
                "label": "fixture_generic_er_runtime_blocked",
                "ok": True,
                "actual": sorted(blocked_renderers),
            }
        )

    refreshed_fixture_config = read_json(config_path)
    if "reference-source" not in blocked_renderers:
        plantuml_cfg = (refreshed_fixture_config.get("figure_map") or {}).get("3.2", {})
        record_assertion_fn(
            stage,
            "fixture_plantuml_renderer",
            str(plantuml_cfg.get("renderer") or "") == "reference-source",
            str(plantuml_cfg.get("renderer") or ""),
            "fixture plantuml figure did not render with reference-source renderer",
        )

        generated_plantuml_path = fixture_workspace / str(plantuml_cfg.get("path") or "")
        record_path_exists_assertion_fn(
            stage,
            "fixture_plantuml_output_exists",
            generated_plantuml_path,
            f"fixture plantuml output missing: {generated_plantuml_path}",
        )

        plantuml_stem = Path(
            str((fixture_config.get("plantuml_figure_specs") or {}).get("3.2", {}).get("output_name") or default_plantuml_output_name_fn("3.2"))
        ).stem
        for filename in (f"{plantuml_stem}.reference-instantiated.puml", f"{plantuml_stem}.reference-instantiated.svg"):
            path = generated_src_dir / filename
            record_path_exists_assertion_fn(
                stage,
                f"fixture_plantuml_sidecar:{filename}",
                path,
                f"fixture plantuml sidecar missing: {path}",
            )
    else:
        stage["assertions"].append(
            {
                "label": "fixture_plantuml_runtime_blocked",
                "ok": True,
                "actual": sorted(blocked_renderers),
            }
        )
