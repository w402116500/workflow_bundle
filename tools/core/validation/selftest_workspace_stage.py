from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def run_workspace_stage(
    config_path: Path,
    out_root: Path,
    *,
    cli_path: Path,
    python_executable: str,
    selftest_docx_name: str,
    run_command_fn,
    require_fn,
    record_assertion_fn,
    record_path_exists_assertion_fn,
    load_workspace_context,
    read_json,
    resolve_output_docx_path_fn,
    enabled_static_specs_fn,
    enabled_er_specs_fn,
    enabled_plantuml_specs_fn,
    default_static_output_name_fn,
    default_er_output_name_fn,
    default_plantuml_output_name_fn,
    inspect_docx_xml_fn,
    extract_docx_image_extents_cm_fn,
) -> dict[str, Any]:
    logs_dir = out_root / "logs" / "workspace"
    stage: dict[str, Any] = {
        "name": "workspace",
        "config_path": str(config_path),
        "commands": [],
        "assertions": [],
        "status": 0,
        "error": "",
        "docx_path": "",
    }

    try:
        require_fn(config_path.exists(), f"workspace config not found: {config_path}")

        resume_cmd = [python_executable, str(cli_path), "resume", "--config", str(config_path), "--json"]
        resume_result, resume_stdout, _ = run_command_fn(resume_cmd, "01-resume", logs_dir)
        stage["commands"].append(resume_result)
        require_fn(resume_result["returncode"] == 0, "resume failed for workspace selftest")
        resume_payload = json.loads(resume_stdout)

        signature_status = str(resume_payload.get("bundle", {}).get("signature_status") or "")
        lock_status = str(resume_payload.get("lock", {}).get("state") or "")
        record_assertion_fn(
            stage,
            "workspace_signature_status",
            signature_status == "current",
            signature_status,
            f"workspace is drifted; run `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config {config_path}` first",
        )
        record_assertion_fn(
            stage,
            "workspace_lock_status",
            lock_status == "unlocked",
            lock_status,
            f"workspace lock is {lock_status}; inspect with `python3 workflow_bundle/tools/cli.py lock-status --config {config_path}` before selftest",
        )

        preflight_cmd = [python_executable, str(cli_path), "release-preflight", "--config", str(config_path)]
        preflight_result, _, _ = run_command_fn(preflight_cmd, "02-release-preflight", logs_dir)
        stage["commands"].append(preflight_result)
        require_fn(preflight_result["returncode"] == 0, "release-preflight failed for workspace selftest")

        build_cmd = [
            python_executable,
            str(cli_path),
            "release-build",
            "--config",
            str(config_path),
            "--output-name",
            selftest_docx_name,
        ]
        build_result, _, _ = run_command_fn(build_cmd, "03-release-build", logs_dir)
        stage["commands"].append(build_result)
        require_fn(build_result["returncode"] == 0, "release-build failed for workspace selftest")

        verify_cmd = [
            python_executable,
            str(cli_path),
            "release-verify",
            "--config",
            str(config_path),
            "--output-name",
            selftest_docx_name,
        ]
        verify_result, _, _ = run_command_fn(verify_cmd, "04-release-verify", logs_dir)
        stage["commands"].append(verify_result)
        require_fn(verify_result["returncode"] == 0, "release-verify failed for workspace selftest")

        ctx = load_workspace_context(config_path)
        output_dir = ctx["workspace_root"] / ctx["config"].get("build", {}).get("output_dir", "word_output")
        build_summary_path = output_dir / "build_summary.json"
        release_summary_path = output_dir / "release_summary.json"
        figure_prepare_summary_path = output_dir / "figure_prepare_summary.json"
        docx_path = resolve_output_docx_path_fn(config_path, selftest_docx_name)
        stage["docx_path"] = str(docx_path)

        for path in (docx_path, build_summary_path, release_summary_path, figure_prepare_summary_path):
            record_path_exists_assertion_fn(
                stage,
                f"exists:{path.name}",
                path,
                f"expected workspace release artifact missing: {path}",
            )

        release_summary = read_json(release_summary_path)
        citation_verify = release_summary.get("citation_verify", {})
        anchors_missing = int(citation_verify.get("anchors_missing_bookmarks", -1))
        ref_fields = int(citation_verify.get("ref_fields", -1))
        bookmarks = int(citation_verify.get("bookmarks", -1))
        for label, ok, actual in (
            ("anchors_missing_bookmarks", anchors_missing == 0, anchors_missing),
            ("citation_ref_fields_present", ref_fields >= 0, ref_fields),
            ("citation_bookmarks_present", bookmarks >= 0, bookmarks),
            ("citation_ref_bookmark_match", ref_fields == bookmarks, f"{ref_fields} vs {bookmarks}"),
        ):
            assertion = {"label": label, "ok": ok, "actual": actual}
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace release summary failed assertion: {label}={actual}")

        enabled_static_specs = enabled_static_specs_fn(ctx["config"])
        enabled_er_specs = enabled_er_specs_fn(ctx["config"])
        enabled_plantuml_specs = enabled_plantuml_specs_fn(ctx["config"])
        generated_src_dir = ctx["workspace_root"] / "docs" / "images" / "generated_src"
        generated_dir = ctx["workspace_root"] / "docs" / "images"
        for figure_no, static_spec in enabled_static_specs.items():
            figure_cfg = (ctx["config"].get("figure_map") or {}).get(figure_no, {})
            expected_renderer = "ai-image" if bool(static_spec.get("override_builtin")) else "static-image"
            assertion = {
                "label": f"workspace_static_renderer:{figure_no}",
                "ok": str(figure_cfg.get("renderer") or "") == expected_renderer,
                "actual": str(figure_cfg.get("renderer") or ""),
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace static figure {figure_no} renderer mismatch: expected {expected_renderer}")

            output_name = str(static_spec.get("output_name") or "").strip() or default_static_output_name_fn(figure_no)
            path = generated_dir / output_name
            assertion = {
                "label": f"workspace_static_output:{figure_no}",
                "ok": path.exists(),
                "path": str(path),
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace static figure output missing for figure {figure_no}: {path}")

        for figure_no, er_spec in enabled_er_specs.items():
            figure_cfg = (ctx["config"].get("figure_map") or {}).get(figure_no, {})
            assertion = {
                "label": f"workspace_er_renderer:{figure_no}",
                "ok": str(figure_cfg.get("renderer") or "") == "reference-source",
                "actual": str(figure_cfg.get("renderer") or ""),
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace er figure {figure_no} renderer mismatch: expected reference-source")

            output_name = str(er_spec.get("output_name") or "").strip() or default_er_output_name_fn(figure_no)
            stem = Path(output_name).stem
            for filename in (f"{stem}.reference-instantiated.dbdia", f"{stem}.dot", f"{stem}.svg"):
                path = generated_src_dir / filename
                assertion = {
                    "label": f"workspace_er_sidecar:{figure_no}:{filename}",
                    "ok": path.exists(),
                    "path": str(path),
                }
                stage["assertions"].append(assertion)
                require_fn(assertion["ok"], f"workspace er sidecar missing for figure {figure_no}: {path}")

        for figure_no, plantuml_spec in enabled_plantuml_specs.items():
            figure_cfg = (ctx["config"].get("figure_map") or {}).get(figure_no, {})
            assertion = {
                "label": f"workspace_plantuml_renderer:{figure_no}",
                "ok": str(figure_cfg.get("renderer") or "") == "reference-source",
                "actual": str(figure_cfg.get("renderer") or ""),
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace plantuml figure {figure_no} renderer mismatch: expected reference-source")

            output_name = str(plantuml_spec.get("output_name") or "").strip() or default_plantuml_output_name_fn(figure_no)
            stem = Path(output_name).stem
            for filename in (f"{stem}.reference-instantiated.puml", f"{stem}.reference-instantiated.svg"):
                path = generated_src_dir / filename
                assertion = {
                    "label": f"workspace_plantuml_sidecar:{figure_no}:{filename}",
                    "ok": path.exists(),
                    "path": str(path),
                }
                stage["assertions"].append(assertion)
                require_fn(assertion["ok"], f"workspace plantuml sidecar missing for figure {figure_no}: {path}")

        chapter5_path = ctx["workspace_root"] / ctx["config"].get("build", {}).get("input_dir", "polished_v3") / "05-系统实现.md"
        chapter5_text = chapter5_path.read_text(encoding="utf-8") if chapter5_path.exists() else ""
        chapter5_image_entries: list[dict[str, str]] = []
        for match in re.finditer(r"!\[(?P<alt>[^\]]*)\]\((?P<path>[^)]+)\)", chapter5_text):
            rel = str(match.group("path") or "").strip().split()[0] if str(match.group("path") or "").strip() else ""
            if rel:
                chapter5_image_entries.append({"alt": str(match.group("alt") or "").strip(), "path": rel})
        chapter5_image_refs = [entry["path"] for entry in chapter5_image_entries]
        chapter5_missing_images = [
            rel for rel in chapter5_image_refs if not (chapter5_path.parent / rel).resolve().exists()
        ]
        assertion = {
            "label": "chapter5_markdown_image_refs_exist",
            "ok": not chapter5_missing_images,
            "missing": chapter5_missing_images,
        }
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], f"chapter 5 contains broken markdown image refs: {chapter5_missing_images}")
        chapter5_page_screenshot_refs = [rel for rel in chapter5_image_refs if "docs/images/chapter5/" in rel]
        project_profile_path = ctx["workspace_root"] / "docs" / "writing" / "project_profile.json"
        required_page_screenshots = 0
        chapter5_packet_paths: list[str] = []
        chapter5_resolved_image_map = {
            str((chapter5_path.parent / rel).resolve()): rel
            for rel in chapter5_image_refs
        }
        packet_json_path = ctx["workspace_root"] / "docs" / "writing" / "chapter_packets" / "05-系统实现.json"
        if packet_json_path.exists():
            packet_payload = read_json(packet_json_path)
            for item in packet_payload.get("asset_to_section_map", []):
                if item.get("asset_type") != "figures" or not item.get("required"):
                    continue
                workspace_image_path = str(item.get("workspace_image_path", "") or "").strip()
                if not workspace_image_path:
                    continue
                chapter5_packet_paths.append(workspace_image_path)
            staged_page_screenshots = packet_payload.get("staged_page_screenshots", [])
            fallback_required_titles = [
                str(item.get("title", "") or "")
                for item in staged_page_screenshots
                if item.get("is_fallback")
            ]
            assertion = {
                "label": "chapter5_staged_page_screenshots_diag_fields",
                "ok": all("name_source" in item and "is_fallback" in item and "warning" in item for item in staged_page_screenshots),
                "count": len(staged_page_screenshots),
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], "chapter 5 staged page screenshots missing canonical/fallback diagnostic fields")
            assertion = {
                "label": "chapter5_required_page_screenshots_not_slug_fallback",
                "ok": not any(item.get("name_source") == "slug" for item in staged_page_screenshots),
                "fallback_titles": fallback_required_titles,
                "name_sources": [str(item.get("name_source", "") or "") for item in staged_page_screenshots],
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"chapter 5 required page screenshots regressed to slug fallback: {fallback_required_titles}")
        if chapter5_packet_paths:
            required_page_screenshots = len(chapter5_packet_paths)
        elif project_profile_path.exists():
            project_profile = read_json(project_profile_path)
            for asset in project_profile.get("chapter_profile", {}).get("05-系统实现.md", {}).get("required_assets", []):
                if asset.get("asset_type") != "figures" or asset.get("kind") != "test-screenshot":
                    continue
                required_page_screenshots += int(asset.get("min_count", 1) or 1)
        if required_page_screenshots > 0:
            if chapter5_packet_paths:
                required_paths = sorted(set(chapter5_packet_paths))
                chapter5_page_screenshot_refs = []
                matched_required_paths: list[str] = []
                for rel in required_paths:
                    resolved = str((ctx["workspace_root"] / rel).resolve())
                    matched = chapter5_resolved_image_map.get(resolved, "")
                    if matched:
                        chapter5_page_screenshot_refs.append(matched)
                        matched_required_paths.append(rel)
                missing_required_paths = [rel for rel in required_paths if rel not in matched_required_paths]
                screenshots_ok = not missing_required_paths
            else:
                chapter5_page_screenshot_refs = [rel for rel in chapter5_image_refs if "docs/images/chapter5/" in rel]
                missing_required_paths = []
                screenshots_ok = len(chapter5_page_screenshot_refs) >= required_page_screenshots
            assertion = {
                "label": "chapter5_page_screenshot_refs",
                "ok": screenshots_ok,
                "actual": len(chapter5_page_screenshot_refs),
                "expected_min": required_page_screenshots,
                "matched_refs": chapter5_page_screenshot_refs,
                "expected_refs": chapter5_packet_paths,
                "missing_expected_refs": missing_required_paths,
            }
            stage["assertions"].append(assertion)
            require_fn(
                assertion["ok"],
                f"chapter 5 page screenshots missing or mismatched: expected={chapter5_packet_paths} missing={missing_required_paths}",
            )
        docx_xml = inspect_docx_xml_fn(docx_path)
        image_extents_cm = extract_docx_image_extents_cm_fn(docx_xml)
        max_image_height_cm = max((height for _, height in image_extents_cm), default=0.0)
        max_image_width_cm = max((width for width, _ in image_extents_cm), default=0.0)
        for label, ok, actual in (
            ("docx_max_image_height_cm", max_image_height_cm <= 21.0, round(max_image_height_cm, 2)),
            ("docx_max_image_width_cm", max_image_width_cm <= 16.0, round(max_image_width_cm, 2)),
        ):
            assertion = {"label": label, "ok": ok, "actual": actual}
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], f"workspace DOCX image layout overflow detected: {label}={actual}")
        if "docs/materials/code_screenshots/" in chapter5_text:
            assertion = {
                "label": "code_screenshot_caption_removed",
                "ok": "关键代码截图" not in docx_xml,
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], "exported DOCX still contains code screenshot caption paragraphs")
        if "<!-- figure:5.1 -->" in chapter5_text:
            assertion = {
                "label": "normal_figure_caption_preserved",
                "ok": "图5.1" in docx_xml,
            }
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], "exported DOCX lost the normal numbered figure caption for figure 5.1")

        lock_cmd = [python_executable, str(cli_path), "lock-status", "--config", str(config_path), "--json"]
        lock_result, lock_stdout, _ = run_command_fn(lock_cmd, "05-lock-status", logs_dir)
        stage["commands"].append(lock_result)
        require_fn(lock_result["returncode"] == 0, "lock-status failed after workspace selftest")
        lock_payload = json.loads(lock_stdout)
        assertion = {"label": "workspace_lock_released", "ok": str(lock_payload.get("state") or "") == "unlocked"}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "workspace lock was not released after selftest release commands")

    except Exception as exc:
        stage["status"] = 1
        stage["error"] = str(exc)

    return stage
