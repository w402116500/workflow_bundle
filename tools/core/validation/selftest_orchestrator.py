from __future__ import annotations

import re
import tempfile
from pathlib import Path
from typing import Any, Callable

from PIL import Image, ImageDraw
from core.figures.ai_image_generation import (
    AI_FIGURE_PROMPT_CONTRACT_VERSION,
    default_ai_mainline_specs,
    resolved_ai_figure_entries,
)


def _write_offline_ai_fixture_image(path: Path, figure_no: str, size: tuple[int, int] = (1200, 800)) -> None:
    width, height = size
    image = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(image)
    margin = 80
    draw.rectangle((margin, margin, width - margin, height - margin), outline=(0, 0, 0), width=4)
    draw.line((margin, 180, width - margin, 180), fill=(0, 0, 0), width=3)
    for index in range(4):
        x0 = margin + 90 + index * 250
        y0 = 270
        x1 = x0 + 170
        y1 = y0 + 90
        draw.rectangle((x0, y0, x1, y1), outline=(0, 0, 0), width=3)
        draw.line((x0 + 85, 180, x0 + 85, y0), fill=(0, 0, 0), width=3)
        for child_index in range(3):
            cy0 = 450 + child_index * 75
            cy1 = cy0 + 42
            draw.rectangle((x0 + 15, cy0, x1 - 15, cy1), outline=(0, 0, 0), width=2)
            draw.line((x0 + 85, y1, x0 + 85, cy0), fill=(0, 0, 0), width=2)
    draw.text((margin + 20, margin + 25), f"AI fixture {figure_no}", fill=(0, 0, 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", compress_level=0)


def _legacy_traceability_semantic_profile(title: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "domain": {
            "key": "traceability",
            "label": "溯源管理系统",
            "base_profile": "traceability",
            "source": "selftest-legacy-fixture",
        },
        "roles": ["管理员", "生产方", "加工厂", "质检机构", "物流商", "经销商", "消费者", "监管方"],
        "modules": [],
        "entities": {},
        "fields": {},
        "relationships": [],
        "preferred_resources": [],
        "figures": {
            "forbidden_terms": [],
            "semantic_labels": {},
        },
        "writing": {
            "core_flows": ["批次创建", "溯源查询", "监管审核"],
        },
        "metadata": {
            "title": title,
            "owner": "workspace",
            "source": "selftest",
            "review_status": "reviewed",
            "review_required": False,
        },
    }


def run_fixture_stage(
    out_root: Path,
    *,
    cli_path: Path,
    python_executable: str,
    fixture_project_root: Path,
    current_workspace_example_config: Path,
    material_section_order: list[str],
    selftest_er_dsl: str,
    selftest_generic_er_table_details: list[dict[str, Any]],
    chapter5_brief_expected: list[str],
    chapter5_packet_expected: list[str],
    chapter6_brief_expected: list[str],
    chapter6_packet_expected: list[str],
    primary_workflow_root: Path,
    with_isolated_active_workspace_pointer,
    require_fn,
    run_command_fn,
    record_path_exists_assertion_fn,
    record_assertion_fn,
    read_json,
    write_json,
    load_workspace_context,
    run_bundle_example_readonly_checks_fn,
    run_figure_runtime_prepare_checks_fn,
    run_template_backed_build_checks_fn,
    load_document_format_profiles_fn,
    create_template_fixture_docx_fn,
    sha1_path_fn,
    inspect_docx_xml_fn,
    docx_paragraph_xml_for_text_fn,
    inspect_docx_part_fn,
    duplicate_bookmark_start_ids_fn,
    run_ai_figure_guide_override_checks_fn,
    ai_figure_output_paths_fn,
    run_chapter_packet_checks_fn,
    default_er_output_name_fn,
    default_plantuml_output_name_fn,
    build_generic_er_dsl_fn,
    figure_runtime_blocking_entries_fn,
    slugify_name_fn,
    assert_contains_fn,
    failure_cls,
) -> dict[str, Any]:
    logs_dir = out_root / "logs" / "fixture"
    fixture_workspace = out_root / "fixture_workspace"
    isolated_pointer = out_root / "active_workspace.fixture.json"
    stage: dict[str, Any] = {
        "name": "fixture",
        "project_root": str(fixture_project_root),
        "workspace_root": str(fixture_workspace),
        "config_path": str(fixture_workspace / "workflow" / "configs" / "workspace.json"),
        "commands": [],
        "assertions": [],
        "status": 0,
        "error": "",
    }

    try:
        with with_isolated_active_workspace_pointer(isolated_pointer):
            require_fn(fixture_project_root.exists(), f"fixture project not found: {fixture_project_root}")

            smoke_cmd = [
                python_executable,
                str(cli_path),
                "smoke-intake",
                "--project-root",
                str(fixture_project_root),
                "--title",
                "Workflow Bundle Selftest Fixture",
                "--out",
                str(fixture_workspace),
                "--chain",
                "fabric",
                "--min-refs",
                "1",
                "--max-refs",
                "1",
                "--skip-research-sidecar",
            ]
            smoke_result, _, _ = run_command_fn(smoke_cmd, "01-smoke-intake", logs_dir)
            stage["commands"].append(smoke_result)
            require_fn(smoke_result["returncode"] == 0, "smoke-intake failed for bundled fixture")

            config_path = Path(stage["config_path"])
            require_fn(config_path.exists(), f"fixture workspace config missing: {config_path}")
            config_payload = read_json(config_path)
            semantics = dict(config_payload.get("semantics") or {})
            semantics["enable_builtin_domain_packs"] = False
            semantics.setdefault("profile_json", "docs/writing/semantic_profile.json")
            semantics.setdefault("profile_md", "docs/writing/semantic_profile.md")
            config_payload["semantics"] = semantics
            write_json(config_path, config_payload)
            semantic_profile_path = fixture_workspace / str(semantics["profile_json"])
            semantic_profile_path.parent.mkdir(parents=True, exist_ok=True)
            write_json(semantic_profile_path, _legacy_traceability_semantic_profile("Workflow Bundle Selftest Fixture"))
            for index, refresh_cmd in enumerate(("extract", "scaffold", "prepare-writing"), start=2):
                refresh_result, _, _ = run_command_fn(
                    [python_executable, str(cli_path), refresh_cmd, "--config", str(config_path)],
                    f"01{chr(96 + index)}-refresh-legacy-fixture-{refresh_cmd}",
                    logs_dir,
                )
                stage["commands"].append(refresh_result)
                require_fn(refresh_result["returncode"] == 0, f"{refresh_cmd} failed for legacy traceability fixture refresh")

            material_pack_path = fixture_workspace / "docs" / "materials" / "material_pack.json"
            require_fn(material_pack_path.exists(), f"fixture material pack missing: {material_pack_path}")
            material_pack_md_path = fixture_workspace / "docs" / "materials" / "material_pack.md"
            source_inventory_md_path = fixture_workspace / "docs" / "materials" / "source_inventory.md"
            missing_items_md_path = fixture_workspace / "docs" / "materials" / "missing_items.md"
            record_path_exists_assertion_fn(
                stage,
                "fixture_material_pack_md_exists",
                material_pack_md_path,
                "fixture material_pack.md missing after smoke-intake",
            )
            record_path_exists_assertion_fn(
                stage,
                "fixture_source_inventory_md_exists",
                source_inventory_md_path,
                "fixture source_inventory.md missing after smoke-intake",
            )
            record_path_exists_assertion_fn(
                stage,
                "fixture_missing_items_md_exists",
                missing_items_md_path,
                "fixture missing_items.md missing after smoke-intake",
            )

            run_bundle_example_readonly_checks_fn(
                stage=stage,
                logs_dir=logs_dir,
                cli_path=cli_path,
                python_executable=python_executable,
                current_workspace_example_config=current_workspace_example_config,
                fixture_config_path=config_path,
                run_command_fn=run_command_fn,
                record_assertion_fn=record_assertion_fn,
            )

        material_pack = read_json(material_pack_path)
        record_assertion_fn(
            stage,
            "fixture_material_pack_section_keys",
            list(material_pack.get("sections", {}).keys()) == material_section_order,
            list(material_pack.get("sections", {}).keys()),
            "fixture material pack section keys regressed",
        )
        role_tables = (
            material_pack.get("sections", {})
            .get("roles_permissions", {})
            .get("assets", {})
            .get("tables", [])
        )
        role_table = next((item for item in role_tables if item.get("kind") == "role-matrix"), {})
        require_fn(role_table, "fixture role-matrix asset missing after smoke-intake")
        role_headers = role_table.get("table_headers") or []
        role_rows = role_table.get("table_rows") or []
        file_leak_pattern = re.compile(r"(?i)\b[\w.-]+\.(?:md|txt|docx|sql|json|vue|go|java|ts|js)\b|derived-from-pages-or-docs")
        record_assertion_fn(
            stage,
            "fixture_role_matrix_headers",
            role_headers == ["角色", "主要职责", "权限边界"],
            role_headers,
            "fixture role-matrix workflow regression detected",
        )
        record_assertion_fn(
            stage,
            "fixture_role_matrix_rows_present",
            len(role_rows) > 0,
            len(role_rows),
            "fixture role-matrix workflow regression detected",
        )
        record_assertion_fn(
            stage,
            "fixture_role_matrix_no_file_leaks",
            not any(file_leak_pattern.search(str(cell or "")) for row in role_rows for cell in row),
            role_rows,
            "fixture role-matrix workflow regression detected",
        )

        for idx, chapter in enumerate(("05-系统实现.md", "06-系统测试.md"), start=2):
            command = [
                python_executable,
                str(cli_path),
                "prepare-chapter",
                "--config",
                str(config_path),
                "--chapter",
                chapter,
            ]
            result, _, _ = run_command_fn(command, f"{idx:02d}-prepare-{slugify_name_fn(chapter)}", logs_dir)
            stage["commands"].append(result)
            require_fn(result["returncode"] == 0, f"prepare-chapter failed for {chapter}")

        config_payload = read_json(config_path)
        image_generation = dict(config_payload.get("image_generation") or {})
        image_generation["enabled"] = True
        config_payload["image_generation"] = image_generation
        ai_specs = dict(config_payload.get("ai_figure_specs") or {})
        default_specs = default_ai_mainline_specs(config_payload, fixture_workspace)
        for figure_no, default_spec in default_specs.items():
            ai_spec = dict(default_spec)
            ai_spec.update(ai_specs.get(figure_no) or {})
            ai_spec["enabled"] = True
            ai_spec["override_builtin"] = True
            ai_specs[figure_no] = ai_spec
        config_payload["ai_figure_specs"] = ai_specs
        write_json(config_path, config_payload)
        manifest_figures: dict[str, dict[str, Any]] = {}
        for figure_no in sorted(default_specs):
            rel_path, seeded_ai_output = ai_figure_output_paths_fn(config_payload, fixture_workspace, figure_no)
            if not seeded_ai_output.exists():
                _write_offline_ai_fixture_image(seeded_ai_output, figure_no)
        ai_entries = resolved_ai_figure_entries(config_payload, fixture_workspace)
        for figure_no in sorted(default_specs):
            entry = ai_entries.get(figure_no) or {}
            rel_path, _ = ai_figure_output_paths_fn(config_payload, fixture_workspace, figure_no)
            manifest_figures[figure_no] = {
                "figure_no": figure_no,
                "caption": str(((config_payload.get("ai_figure_specs") or {}).get(figure_no) or {}).get("caption") or f"图{figure_no} AI 图"),
                "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
                "path": rel_path,
                "prompt": str(entry.get("prompt") or ""),
                "spec_hash": str(entry.get("spec_hash") or ""),
                "status": "generated",
                "override_builtin": True,
            }
        prompt_manifest_path = fixture_workspace / "docs" / "images" / "generated_ai" / "prompt_manifest.json"
        prompt_manifest_path.parent.mkdir(parents=True, exist_ok=True)
        write_json(
            prompt_manifest_path,
            {
                "schema_version": 1,
                "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
                "provider": str(image_generation.get("provider", "") or ""),
                "base_url": str(image_generation.get("base_url", "") or ""),
                "output_dir": "docs/images/generated_ai",
                "figures": manifest_figures,
            },
        )

        check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
        check_result, _, _ = run_command_fn(check_cmd, "04-check-workspace", logs_dir)
        stage["commands"].append(check_result)
        require_fn(check_result["returncode"] == 0, "fixture check-workspace did not pass")

        run_figure_runtime_prepare_checks_fn(
            stage=stage,
            logs_dir=logs_dir,
            cli_path=cli_path,
            python_executable=python_executable,
            fixture_workspace=fixture_workspace,
            config_path=config_path,
            selftest_er_dsl=selftest_er_dsl,
            selftest_generic_er_table_details=selftest_generic_er_table_details,
            run_command_fn=run_command_fn,
            require_fn=require_fn,
            record_assertion_fn=record_assertion_fn,
            record_path_exists_assertion_fn=record_path_exists_assertion_fn,
            write_json=write_json,
            read_json=read_json,
            load_workspace_context=load_workspace_context,
            figure_runtime_blocking_entries_fn=figure_runtime_blocking_entries_fn,
            build_generic_er_dsl_fn=build_generic_er_dsl_fn,
            default_er_output_name_fn=default_er_output_name_fn,
            default_plantuml_output_name_fn=default_plantuml_output_name_fn,
        )

        run_template_backed_build_checks_fn(
            stage=stage,
            logs_dir=logs_dir,
            cli_path=cli_path,
            python_executable=python_executable,
            fixture_workspace=fixture_workspace,
            config_path=config_path,
            primary_workflow_root=primary_workflow_root,
            run_command_fn=run_command_fn,
            require_fn=require_fn,
            write_json=write_json,
            read_json=read_json,
            load_document_format_profiles_fn=load_document_format_profiles_fn,
            create_template_fixture_docx_fn=create_template_fixture_docx_fn,
            sha1_path_fn=sha1_path_fn,
            inspect_docx_xml_fn=inspect_docx_xml_fn,
            docx_paragraph_xml_for_text_fn=docx_paragraph_xml_for_text_fn,
            inspect_docx_part_fn=inspect_docx_part_fn,
            duplicate_bookmark_start_ids_fn=duplicate_bookmark_start_ids_fn,
        )

        refreshed_after_positive = read_json(config_path)
        figure5_cfg = (refreshed_after_positive.get("figure_map") or {}).get("5.1", {})
        mapped_figure5_path = fixture_workspace / str(figure5_cfg.get("path") or "")

        run_ai_figure_guide_override_checks_fn(
            stage=stage,
            logs_dir=logs_dir,
            cli_path=cli_path,
            python_executable=python_executable,
            fixture_workspace=fixture_workspace,
            config_path=config_path,
            mapped_figure5_path=mapped_figure5_path,
            run_command_fn=run_command_fn,
            require_fn=require_fn,
            write_json=write_json,
            read_json=read_json,
            ai_figure_output_paths_fn=ai_figure_output_paths_fn,
        )
        run_chapter_packet_checks_fn(
            stage=stage,
            logs_dir=logs_dir,
            cli_path=cli_path,
            python_executable=python_executable,
            fixture_workspace=fixture_workspace,
            config_path=config_path,
            mapped_figure5_path=mapped_figure5_path,
            chapter5_brief_expected=chapter5_brief_expected,
            chapter5_packet_expected=chapter5_packet_expected,
            chapter6_brief_expected=chapter6_brief_expected,
            chapter6_packet_expected=chapter6_packet_expected,
            run_command_fn=run_command_fn,
            require_fn=require_fn,
            record_assertion_fn=record_assertion_fn,
            assert_contains_fn=assert_contains_fn,
            write_json=write_json,
            read_json=read_json,
        )

    except failure_cls as exc:
        stage["status"] = 1
        stage["error"] = str(exc)

    return stage


def run_selftest_suite(
    *,
    workspace_config: Path | None,
    out_root: Path | None,
    primary_workflow_root: Path,
    bundle_version_info_fn,
    now_iso_fn,
    load_active_workspace_pointer_fn,
    restore_active_workspace_pointer_fn,
    write_json,
    scan_generic_scope_markers_fn,
    run_reference_library_stage_fn,
    run_fixture_stage_fn,
    run_workspace_stage_fn,
    finalize_summary_fn=None,
    failure_cls,
) -> dict[str, Any]:
    created_out_root = Path(out_root).resolve() if out_root else Path(tempfile.mkdtemp(prefix="workflow_bundle_selftest_")).resolve()
    created_out_root.mkdir(parents=True, exist_ok=True)
    pointer_existed, pointer_content = load_active_workspace_pointer_fn()

    summary: dict[str, Any] = {
        "generated_at": now_iso_fn(),
        "bundle": bundle_version_info_fn(),
        "bundle_root": str(primary_workflow_root),
        "out_root": str(created_out_root),
        "summary_json": str(created_out_root / "selftest_summary.json"),
        "status": 0,
        "generic_scope": {},
        "reference_library": {},
        "fixture": {},
        "workspace": {},
        "error": "",
    }

    try:
        generic_scope_hits = scan_generic_scope_markers_fn(primary_workflow_root)
        summary["generic_scope"] = {
            "status": 0 if not generic_scope_hits else 1,
            "prohibited_hits": generic_scope_hits[:50],
        }
        if generic_scope_hits:
            rendered_hits = ", ".join(f"{item['marker']} @ {item['path']}" for item in generic_scope_hits[:10])
            raise failure_cls(f"generic scope purity failed: {rendered_hits}")

        reference_library_stage = run_reference_library_stage_fn(created_out_root)
        summary["reference_library"] = reference_library_stage
        if reference_library_stage["status"] != 0:
            raise failure_cls(reference_library_stage["error"] or "reference library selftest failed")

        fixture_stage = run_fixture_stage_fn(created_out_root)
        summary["fixture"] = fixture_stage
        if fixture_stage["status"] != 0:
            raise failure_cls(fixture_stage["error"] or "fixture selftest failed")

        if workspace_config:
            workspace_stage = run_workspace_stage_fn(Path(workspace_config).resolve(), created_out_root)
            summary["workspace"] = workspace_stage
            if workspace_stage["status"] != 0:
                raise failure_cls(workspace_stage["error"] or "workspace selftest failed")

    except failure_cls as exc:
        summary["status"] = 1
        summary["error"] = str(exc)
    finally:
        restore_active_workspace_pointer_fn(pointer_existed, pointer_content)
        if finalize_summary_fn is not None:
            finalize_summary_fn(summary)
        write_json(Path(summary["summary_json"]), summary)

    return summary
