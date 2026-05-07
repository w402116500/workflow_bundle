from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def run_chapter_packet_checks(
    *,
    stage: dict,
    logs_dir: Path,
    cli_path: Path,
    python_executable: str,
    fixture_workspace: Path,
    config_path: Path,
    mapped_figure5_path: Path,
    chapter5_brief_expected: list[str],
    chapter5_packet_expected: list[str],
    chapter6_brief_expected: list[str],
    chapter6_packet_expected: list[str],
    run_command_fn,
    require_fn,
    record_assertion_fn,
    write_json,
    read_json,
    assert_contains_fn,
) -> None:
    chapter4_path = fixture_workspace / "polished_v3" / "04-系统设计.md"
    chapter5_path = fixture_workspace / "polished_v3" / "05-系统实现.md"
    require_fn(chapter4_path.exists(), f"fixture chapter 4 missing: {chapter4_path}")
    require_fn(chapter5_path.exists(), f"fixture chapter 5 missing: {chapter5_path}")

    chapter4_text = chapter4_path.read_text(encoding="utf-8")
    chapter5_text = chapter5_path.read_text(encoding="utf-8")
    for label, ok, actual in (
        ("fixture_scaffold_marker_4_2", "<!-- figure:4.2 -->" in chapter4_text, "<!-- figure:4.2 -->" in chapter4_text),
        ("fixture_scaffold_marker_5_1", "<!-- figure:5.1 -->" in chapter5_text, "<!-- figure:5.1 -->" in chapter5_text),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture scaffold did not emit required figure markers")

    chapter4_negative_text = chapter4_text.replace("<!-- figure:4.2 -->", "", 1)
    chapter4_path.write_text(chapter4_negative_text, encoding="utf-8")

    negative_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
    negative_check_result, negative_check_stdout, _ = run_command_fn(
        negative_check_cmd,
        "06-check-workspace-figure-blocking-negative",
        logs_dir,
    )
    stage["commands"].append(negative_check_result)
    blocking_text_present = "Blocking figure integration issues:" in negative_check_stdout
    blocking_figure_present = "图4.2" in negative_check_stdout
    for label, ok, actual in (
        ("fixture_figure_blocking_negative_status", negative_check_result["returncode"] != 0, negative_check_result["returncode"]),
        ("fixture_figure_blocking_negative_section", blocking_text_present, blocking_text_present),
        ("fixture_figure_blocking_negative_figure_no", blocking_figure_present, blocking_figure_present),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture figure integration blocking regression did not trigger as expected")

    chapter4_text = chapter4_path.read_text(encoding="utf-8")
    chapter5_text = chapter5_path.read_text(encoding="utf-8")
    chapter4_markers = ["<!-- figure:4.2 -->", "<!-- figure:4.3 -->", "<!-- figure:4.4 -->", "<!-- figure:4.5 -->", "<!-- figure:4.6 -->"]
    chapter5_markers = ["<!-- figure:5.1 -->"]
    if not all(marker in chapter4_text for marker in chapter4_markers):
        chapter4_appendix = "\n\n" + "\n".join(marker for marker in chapter4_markers if marker not in chapter4_text) + "\n"
        chapter4_path.write_text(chapter4_text.rstrip() + chapter4_appendix, encoding="utf-8")
    if not all(marker in chapter5_text for marker in chapter5_markers):
        chapter5_appendix = "\n\n" + "\n".join(marker for marker in chapter5_markers if marker not in chapter5_text) + "\n"
        chapter5_path.write_text(chapter5_text.rstrip() + chapter5_appendix, encoding="utf-8")

    positive_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
    positive_check_result, positive_check_stdout, _ = run_command_fn(
        positive_check_cmd,
        "07-check-workspace-figure-blocking-positive",
        logs_dir,
    )
    stage["commands"].append(positive_check_result)
    for label, ok, actual in (
        ("fixture_figure_blocking_positive_status", positive_check_result["returncode"] == 0, positive_check_result["returncode"]),
        (
            "fixture_figure_blocking_positive_none",
            "Blocking figure integration issues:\n  - none" in positive_check_stdout,
            "Blocking figure integration issues:\n  - none" in positive_check_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture figure integration blocking regression did not clear after marker insertion")

    missing_asset_cfg = read_json(config_path)
    missing_asset_figure_map = dict(missing_asset_cfg.get("figure_map") or {})
    missing_asset_figure_map.pop("4.2", None)
    missing_asset_cfg["figure_map"] = missing_asset_figure_map
    write_json(config_path, missing_asset_cfg)

    missing_asset_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
    missing_asset_check_result, missing_asset_check_stdout, _ = run_command_fn(
        missing_asset_check_cmd,
        "07a-check-workspace-figure-mapped-asset-missing-negative",
        logs_dir,
    )
    stage["commands"].append(missing_asset_check_result)
    for label, ok, actual in (
        ("fixture_figure_asset_mapless_resolved_status", missing_asset_check_result["returncode"] == 0, missing_asset_check_result["returncode"]),
        (
            "fixture_figure_asset_mapless_resolved_none",
            "Blocking figure integration issues:\n  - none" in missing_asset_check_stdout,
            "Blocking figure integration issues:\n  - none" in missing_asset_check_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture deterministic figure resolution regressed when figure_map entry was removed")

    refreshed_after_positive = read_json(config_path)
    figure5_cfg = (refreshed_after_positive.get("figure_map") or {}).get("5.1", {})
    mapped_figure5_path = fixture_workspace / str(figure5_cfg.get("path") or "")
    require_fn(mapped_figure5_path.exists(), f"fixture mapped chapter 5 figure missing: {mapped_figure5_path}")

    stale_chapter5_image = fixture_workspace / "docs" / "images" / "stale-function-structure.png"
    stale_chapter5_image.parent.mkdir(parents=True, exist_ok=True)
    stale_chapter5_image.write_bytes(mapped_figure5_path.read_bytes())

    chapter5_stale_text = chapter5_path.read_text(encoding="utf-8").replace("<!-- figure:5.1 -->", "")
    stale_ref_line = "![图5.1 系统功能结构图](../docs/images/stale-function-structure.png)"
    if "![图5.1 系统功能结构图]" in chapter5_stale_text:
        chapter5_stale_text = re.sub(
            r"!\[图5\.1 系统功能结构图\]\([^)]+\)",
            stale_ref_line,
            chapter5_stale_text,
            count=1,
        )
    else:
        chapter5_stale_text = chapter5_stale_text.replace(
            "图5.1 系统功能结构图",
            f"图5.1 系统功能结构图\n\n{stale_ref_line}",
            1,
        )
    chapter5_path.write_text(chapter5_stale_text.rstrip() + "\n", encoding="utf-8")

    stale_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
    stale_check_result, stale_check_stdout, _ = run_command_fn(
        stale_check_cmd,
        "08-check-workspace-figure-blocking-stale-markdown",
        logs_dir,
    )
    stage["commands"].append(stale_check_result)
    for label, ok, actual in (
        ("fixture_figure_blocking_stale_markdown_status", stale_check_result["returncode"] != 0, stale_check_result["returncode"]),
        ("fixture_figure_blocking_stale_markdown_figure_no", "图5.1" in stale_check_stdout, "图5.1" in stale_check_stdout),
        (
            "fixture_figure_blocking_stale_markdown_reason",
            "instead of the mapped asset" in stale_check_stdout,
            "instead of the mapped asset" in stale_check_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture stale markdown image regression did not trigger as expected")

    chapter5_restored_text = re.sub(
        r"!\[图5\.1 系统功能结构图\]\([^)]+\)",
        "<!-- figure:5.1 -->",
        chapter5_stale_text,
        count=1,
    )
    chapter5_path.write_text(chapter5_restored_text.rstrip() + "\n", encoding="utf-8")

    restored_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
    restored_check_result, restored_check_stdout, _ = run_command_fn(
        restored_check_cmd,
        "09-check-workspace-figure-blocking-stale-markdown-restored",
        logs_dir,
    )
    stage["commands"].append(restored_check_result)
    for label, ok, actual in (
        ("fixture_figure_blocking_stale_markdown_restored_status", restored_check_result["returncode"] == 0, restored_check_result["returncode"]),
        (
            "fixture_figure_blocking_stale_markdown_restored_none",
            "Blocking figure integration issues:\n  - none" in restored_check_stdout,
            "Blocking figure integration issues:\n  - none" in restored_check_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture stale markdown image regression did not clear after restoring marker")

    packet_json_path = fixture_workspace / "docs" / "writing" / "chapter_packets" / "05-系统实现.json"
    packet_payload = read_json(packet_json_path)
    expected_page_screenshot_paths = [
        str(item.get("workspace_image_path") or "").strip()
        for item in packet_payload.get("asset_to_section_map", [])
        if item.get("asset_type") == "figures" and item.get("required") and str(item.get("workspace_image_path") or "").strip()
    ]
    unique_expected_page_screenshot_paths = []
    for rel in expected_page_screenshot_paths:
        if rel and rel not in unique_expected_page_screenshot_paths:
            unique_expected_page_screenshot_paths.append(rel)
    if len(unique_expected_page_screenshot_paths) >= 2:
        expected_rel = unique_expected_page_screenshot_paths[0]
        wrong_rel = unique_expected_page_screenshot_paths[1]
        chapter5_page_text = chapter5_path.read_text(encoding="utf-8")
        current_rel = ""
        expected_resolved = str((fixture_workspace / expected_rel).resolve())
        for match in re.finditer(r"!\[(?P<alt>[^\]]*)\]\((?P<path>[^)]+)\)", chapter5_page_text):
            rel = str(match.group("path") or "").strip().split()[0] if str(match.group("path") or "").strip() else ""
            if not rel:
                continue
            if str((chapter5_path.parent / rel).resolve()) == expected_resolved:
                current_rel = rel
                break
        require_fn(current_rel, f"fixture chapter 5 missing expected page screenshot ref for {expected_rel}")

        wrong_markdown_rel = f"../{wrong_rel}"
        chapter5_stale_page_text = chapter5_page_text.replace(current_rel, wrong_markdown_rel, 1)
        chapter5_path.write_text(chapter5_stale_page_text, encoding="utf-8")

        stale_page_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
        stale_page_check_result, stale_page_check_stdout, _ = run_command_fn(
            stale_page_check_cmd,
            "10-check-workspace-page-screenshot-blocking-negative",
            logs_dir,
        )
        stage["commands"].append(stale_page_check_result)
        for label, ok, actual in (
            ("fixture_page_screenshot_blocking_negative_status", stale_page_check_result["returncode"] != 0, stale_page_check_result["returncode"]),
            (
                "fixture_page_screenshot_blocking_negative_section",
                "Blocking chapter 5 page screenshot issues:" in stale_page_check_stdout,
                "Blocking chapter 5 page screenshot issues:" in stale_page_check_stdout,
            ),
            (
                "fixture_page_screenshot_blocking_negative_reason",
                "assigned to another section" in stale_page_check_stdout or "missing required page screenshot" in stale_page_check_stdout,
                stale_page_check_stdout,
            ),
        ):
            assertion = {"label": label, "ok": ok, "actual": actual}
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], "fixture chapter 5 page screenshot regression did not trigger as expected")

        chapter5_path.write_text(chapter5_page_text, encoding="utf-8")

        restored_page_check_cmd = [python_executable, str(cli_path), "check-workspace", "--config", str(config_path)]
        restored_page_check_result, restored_page_check_stdout, _ = run_command_fn(
            restored_page_check_cmd,
            "11-check-workspace-page-screenshot-blocking-restored",
            logs_dir,
        )
        stage["commands"].append(restored_page_check_result)
        for label, ok, actual in (
            ("fixture_page_screenshot_blocking_restored_status", restored_page_check_result["returncode"] == 0, restored_page_check_result["returncode"]),
            (
                "fixture_page_screenshot_blocking_restored_none",
                "Blocking chapter 5 page screenshot issues:\n  - none" in restored_page_check_stdout,
                "Blocking chapter 5 page screenshot issues:\n  - none" in restored_page_check_stdout,
            ),
        ):
            assertion = {"label": label, "ok": ok, "actual": actual}
            stage["assertions"].append(assertion)
            require_fn(assertion["ok"], "fixture chapter 5 page screenshot regression did not clear after restore")

    brief_dir = fixture_workspace / "docs" / "writing" / "chapter_briefs"
    packet_dir = fixture_workspace / "docs" / "writing" / "chapter_packets"
    chapter_queue_path = fixture_workspace / "docs" / "writing" / "chapter_queue.json"
    brief5 = brief_dir / "05-系统实现.md"
    brief6 = brief_dir / "06-系统测试.md"
    packet5 = packet_dir / "05-系统实现.md"
    packet6 = packet_dir / "06-系统测试.md"

    for path in (brief5, brief6, packet5, packet6, chapter_queue_path):
        stage["assertions"].append({"label": f"exists:{path.name}", "ok": path.exists(), "path": str(path)})
        require_fn(path.exists(), f"expected fixture artifact missing: {path}")

    brief5_text = brief5.read_text(encoding="utf-8")
    brief6_text = brief6.read_text(encoding="utf-8")
    packet5_text = packet5.read_text(encoding="utf-8")
    packet6_text = packet6.read_text(encoding="utf-8")

    for expected in chapter5_brief_expected:
        assertion = assert_contains_fn(brief5_text, expected, f"brief5:{expected}")
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture Chapter 5 brief is missing code screenshot constraints")
    for expected in chapter5_packet_expected:
        assertion = assert_contains_fn(packet5_text, expected, f"packet5:{expected}")
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture Chapter 5 packet is missing inline code screenshot rules")
    for expected in chapter6_brief_expected:
        assertion = assert_contains_fn(brief6_text, expected, f"brief6:{expected}")
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture Chapter 6 brief is missing test-evidence constraints")
    for expected in chapter6_packet_expected:
        assertion = assert_contains_fn(packet6_text, expected, f"packet6:{expected}")
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture Chapter 6 packet is missing testing chapter rules")

    queue = read_json(chapter_queue_path)
    entries = {entry.get("chapter"): entry for entry in queue.get("chapters", [])}
    for chapter in ("05-系统实现.md", "06-系统测试.md"):
        entry = entries.get(chapter) or {}
        packet_status = str(entry.get("packet_outline_status") or "")
        assertion = {
            "label": f"chapter_queue:{chapter}:packet_outline_status",
            "ok": packet_status == "current",
            "actual": packet_status,
        }
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], f"{chapter} packet_outline_status is not current in fixture workspace")
