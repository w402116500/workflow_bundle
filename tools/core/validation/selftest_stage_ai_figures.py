from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw
from core.figures.ai_image_generation import (
    AI_FIGURE_PROMPT_CONTRACT_VERSION,
    resolved_ai_figure_entries,
    _redact_url_secret as redact_ai_url_secret,
)
from core.figures.reference_guides import _redact_url_secret as redact_reference_url_secret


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


def run_ai_figure_guide_override_checks(
    *,
    stage: dict,
    logs_dir: Path,
    cli_path: Path,
    python_executable: str,
    fixture_workspace: Path,
    config_path: Path,
    mapped_figure5_path: Path,
    run_command_fn,
    require_fn,
    write_json,
    read_json,
    ai_figure_output_paths_fn,
) -> None:
    for label, actual in (
        (
            "fixture_ai_error_url_redaction",
            redact_ai_url_secret("https://api.example/v1beta/models/demo:generateContent?key=demo-secret-key&alt=json"),
        ),
        (
            "fixture_reference_error_url_redaction",
            redact_reference_url_secret("https://api.example/v1beta/models/demo:generateContent?key=demo-secret-key"),
        ),
    ):
        assertion = {
            "label": label,
            "ok": "demo-secret-key" not in actual and "key=<redacted>" in actual,
            "actual": actual,
        }
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "Gemini endpoint error messages must redact API keys")

    fixture_ai_config = read_json(config_path)
    fixture_ai_image_generation = dict(fixture_ai_config.get("image_generation") or {})
    fixture_ai_image_generation["enabled"] = True
    fixture_ai_image_generation["provider"] = "zetatechs-gemini"
    fixture_ai_config["image_generation"] = fixture_ai_image_generation
    fixture_ai_config["reference_extraction"] = {
        "enabled": True,
        "provider": "zetatechs-gemini",
        "base_url": "https://api.zetatechs.com",
        "api_key_env": "NEWAPI_API_KEY",
        "default_model": "gemini-3.1-flash-image-preview",
        "timeout_sec": 180,
        "output_dir": "docs/images/reference_guides",
    }
    fixture_guide_markdown = fixture_workspace / "docs" / "reference_inputs" / "fixture-use-case-guide.md"
    fixture_guide_markdown.parent.mkdir(parents=True, exist_ok=True)
    fixture_guide_markdown.write_text(
        "\n".join(
            [
                "# 传统 UML 用例图要点",
                "",
                "- 参与者使用小人。",
                "- 用例使用椭圆。",
                "- 系统边界使用矩形框，参与者在外、用例在内。",
                "- 普通关联线用于角色和用例之间的关系。",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    fixture_guide_image = fixture_workspace / "docs" / "reference_inputs" / "fixture-use-case-example.png"
    Image.new("RGB", (240, 160), (255, 255, 255)).save(fixture_guide_image)
    fixture_structure_markdown = fixture_workspace / "docs" / "reference_inputs" / "fixture-structure-guide.md"
    fixture_structure_markdown.write_text(
        "\n".join(
            [
                "# 传统系统功能结构图要点",
                "",
                "- 顶层系统名称居中置顶。",
                "- 一级模块横向展开。",
                "- 二级子功能在对应模块下纵向展开。",
                "- 使用矩形框和清晰的正交连接线。",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    fixture_ai_config["reference_guide_specs"] = {
        "fixture-use-case-guide": {
            "enabled": True,
            "guide_type": "use_case",
            "description": "自测试用：传统 UML 用例图规范抽取。",
            "sources": [
                {
                    "kind": "markdown",
                    "path": fixture_guide_markdown.relative_to(fixture_workspace).as_posix(),
                    "role": "text-spec",
                },
                {
                    "kind": "image",
                    "path": fixture_guide_image.relative_to(fixture_workspace).as_posix(),
                    "role": "symbol-style",
                    "note": "仅用于测试图像来源被正确登记。",
                },
            ],
            "extract_focus": ["符号规范", "布局规范", "关系规范", "禁止项"],
        },
        "fixture-structure-guide": {
            "enabled": True,
            "guide_type": "function_structure",
            "description": "自测试用：传统系统功能结构图规范抽取。",
            "sources": [
                {
                    "kind": "markdown",
                    "path": fixture_structure_markdown.relative_to(fixture_workspace).as_posix(),
                    "role": "text-spec",
                },
                {
                    "kind": "image",
                    "path": mapped_figure5_path.relative_to(fixture_workspace).as_posix(),
                    "role": "layout-style",
                    "note": "仅用于测试 function_structure guide 能读取已冻结样图。",
                },
            ],
            "extract_focus": ["树状层级", "模块框样式", "正交连线", "禁止项"],
        },
    }
    fixture_ai_config["ai_figure_specs"] = {
        "5.1": {
            "caption": "图5.1 系统功能结构图",
            "chapter": "05-系统实现.md",
            "intent": "展示系统名称、一级功能模块及代表性子功能之间的树状结构关系，整体保持论文技术图风格。",
            "diagram_type": "function_structure",
            "style_notes": "参考图仅用于继承树状布局、模块分组与白底黑线风格；重新清理图内文字，不保留任何旧标题、边缘装饰或英文字样。",
            "enabled": True,
            "override_builtin": True,
            "reference_guides": ["missing-structure-guide"],
            "reference_images": [
                {
                    "path": mapped_figure5_path.relative_to(fixture_workspace).as_posix(),
                    "role": "layout-reference",
                    "note": "仅参考当前 5.1 的树状层级、模块分组和线框布局，不要求复刻原图像素。",
                }
            ],
        }
    }
    write_json(config_path, fixture_ai_config)

    guide_prepare_cmd = [
        python_executable,
        str(cli_path),
        "prepare-reference-guides",
        "--config",
        str(config_path),
        "--guide",
        "fixture-use-case-guide",
        "--dry-run",
    ]
    guide_prepare_result, _, _ = run_command_fn(
        guide_prepare_cmd,
        "10-prepare-reference-guides-dry-run",
        logs_dir,
    )
    stage["commands"].append(guide_prepare_result)
    require_fn(guide_prepare_result["returncode"] == 0, "fixture prepare-reference-guides --dry-run failed")

    guide_summary_path = fixture_workspace / "word_output" / "reference_guide_prepare_summary.json"
    guide_manifest_path = fixture_workspace / "docs" / "images" / "reference_guides" / "manifest.json"
    for path in (guide_summary_path, guide_manifest_path):
        assertion = {"label": f"fixture_reference_guide_artifact:{path.name}", "ok": path.exists(), "path": str(path)}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], f"fixture reference guide artifact missing: {path}")

    guide_summary = read_json(guide_summary_path)
    guide_prepared = list(guide_summary.get("prepared_guides") or [])
    guide_manifest = read_json(guide_manifest_path)
    guide_manifest_entry = ((guide_manifest.get("guides") or {}).get("fixture-use-case-guide") or {})
    for label, ok, actual in (
        ("fixture_reference_guide_dry_run_status", len(guide_prepared) == 1, len(guide_prepared)),
        (
            "fixture_reference_guide_manifest_markdown_source",
            ((guide_manifest_entry.get("sources") or [{}])[0].get("kind") == "markdown"),
            ((guide_manifest_entry.get("sources") or [{}])[0].get("kind")),
        ),
        (
            "fixture_reference_guide_manifest_image_source",
            any(str(item.get("kind") or "") == "image" for item in (guide_manifest_entry.get("sources") or [])),
            guide_manifest_entry.get("sources") or [],
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture reference guide dry-run regression failed")

    structure_guide_prepare_cmd = [
        python_executable,
        str(cli_path),
        "prepare-reference-guides",
        "--config",
        str(config_path),
        "--guide",
        "fixture-structure-guide",
        "--dry-run",
    ]
    structure_guide_prepare_result, _, _ = run_command_fn(
        structure_guide_prepare_cmd,
        "10b-prepare-reference-guides-dry-run-function-structure",
        logs_dir,
    )
    stage["commands"].append(structure_guide_prepare_result)
    require_fn(
        structure_guide_prepare_result["returncode"] == 0,
        "fixture prepare-reference-guides --dry-run failed for function_structure guide",
    )

    guide_summary = read_json(guide_summary_path)
    guide_prepared = list(guide_summary.get("prepared_guides") or [])
    guide_manifest = read_json(guide_manifest_path)
    structure_manifest_entry = ((guide_manifest.get("guides") or {}).get("fixture-structure-guide") or {})
    for label, ok, actual in (
        ("fixture_structure_guide_dry_run_status", len(guide_prepared) == 1, len(guide_prepared)),
        (
            "fixture_structure_guide_manifest_type",
            str(structure_manifest_entry.get("guide_type") or "") == "function_structure",
            structure_manifest_entry.get("guide_type"),
        ),
        (
            "fixture_structure_guide_manifest_image_source",
            any(str(item.get("kind") or "") == "image" for item in (structure_manifest_entry.get("sources") or [])),
            structure_manifest_entry.get("sources") or [],
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture function_structure guide regression failed")

    ai_missing_guide_cmd = [
        python_executable,
        str(cli_path),
        "prepare-ai-figures",
        "--config",
        str(config_path),
        "--fig",
        "5.1",
        "--dry-run",
    ]
    ai_missing_guide_result, _, ai_missing_guide_stderr = run_command_fn(
        ai_missing_guide_cmd,
        "11-prepare-ai-figures-dry-run-missing-guide",
        logs_dir,
    )
    stage["commands"].append(ai_missing_guide_result)
    for label, ok, actual in (
        ("fixture_ai_missing_guide_status", ai_missing_guide_result["returncode"] != 0, ai_missing_guide_result["returncode"]),
        (
            "fixture_ai_missing_guide_reason",
            "missing-structure-guide" in ai_missing_guide_stderr,
            ai_missing_guide_stderr,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture AI missing-guide regression did not trigger as expected")

    reference_guides_dir = fixture_workspace / "docs" / "images" / "reference_guides"
    reference_guides_dir.mkdir(parents=True, exist_ok=True)
    manual_guide_name = "fixture-manual-structure"
    manual_guide_json = reference_guides_dir / f"{manual_guide_name}.json"
    write_json(
        manual_guide_json,
        {
            "schema_version": 1,
            "guide_name": manual_guide_name,
            "guide_type": "function_structure",
            "description": "自测试手工 guide",
            "summary": "树状功能结构图应采用白底黑线、顶层居中、子模块分层展开的传统论文版式。",
            "symbol_rules": ["所有模块使用矩形框。"],
            "layout_rules": ["顶层系统名称置顶，一级模块横向展开，二级模块在对应一级模块下纵向展开。"],
            "relationship_rules": ["使用清晰的正交或垂直连接线表达层级。"],
            "text_rules": ["图内文字应简洁统一。"],
            "forbidden_rules": ["不要渐变、不要海报式装饰、不要图内重复图题。"],
            "common_failure_modes": ["不要把树状图画成流程图。"],
            "prompt_fragments": {
                "must": ["白底黑线", "树状层级清晰"],
                "avoid": ["不要装饰性图标"],
                "layout": ["顶层居中，一级横向，二级纵向"],
                "style": ["传统论文技术图风格"],
                "text": ["中文标签精炼统一"],
            },
            "spec_hash": "fixture-manual-guide",
        },
    )

    fixture_ai_config = read_json(config_path)
    fixture_ai_config["ai_figure_specs"]["5.1"]["reference_guides"] = [manual_guide_name]
    figure_map_before_ai_prepare = fixture_ai_config.get("figure_map") or {}
    figure5_before_ai_prepare = dict(figure_map_before_ai_prepare.get("5.1") or {})
    write_json(config_path, fixture_ai_config)

    ai_prepare_cmd = [
        python_executable,
        str(cli_path),
        "prepare-ai-figures",
        "--config",
        str(config_path),
        "--fig",
        "5.1",
        "--dry-run",
    ]
    ai_prepare_result, _, _ = run_command_fn(
        ai_prepare_cmd,
        "12-prepare-ai-figures-dry-run-reference-guide",
        logs_dir,
    )
    stage["commands"].append(ai_prepare_result)
    require_fn(ai_prepare_result["returncode"] == 0, "fixture prepare-ai-figures --dry-run failed for reference-guide workflow")

    ai_summary_path = fixture_workspace / "word_output" / "ai_figure_prepare_summary.json"
    ai_prompt_manifest_path = fixture_workspace / "docs" / "images" / "generated_ai" / "prompt_manifest.json"
    for path in (ai_summary_path, ai_prompt_manifest_path):
        assertion = {"label": f"fixture_ai_artifact:{path.name}", "ok": path.exists(), "path": str(path)}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], f"fixture AI figure artifact missing: {path}")

    ai_summary = read_json(ai_summary_path)
    ai_prepared = list(ai_summary.get("prepared_figures") or [])
    ai_manifest = read_json(ai_prompt_manifest_path)
    ai_manifest_entry = ((ai_manifest.get("figures") or {}).get("5.1") or {})
    expected_reference_rel = mapped_figure5_path.relative_to(fixture_workspace).as_posix()
    for label, ok, actual in (
        ("fixture_ai_prepare_dry_run_status", len(ai_prepared) == 1, len(ai_prepared)),
        (
            "fixture_ai_prepare_reference_path",
            ((ai_manifest_entry.get("reference_images") or [{}])[0].get("path") == expected_reference_rel),
            ((ai_manifest_entry.get("reference_images") or [{}])[0].get("path")),
        ),
        (
            "fixture_ai_prepare_reference_guide_name",
            ((ai_manifest_entry.get("reference_guides") or [{}])[0].get("guide_name") == manual_guide_name),
            ((ai_manifest_entry.get("reference_guides") or [{}])[0].get("guide_name")),
        ),
        (
            "fixture_ai_prompt_white_bg_black_text_policy",
            "白色背景、黑色字体、黑色线条" in str(ai_manifest_entry.get("prompt") or ""),
            ai_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_prompt_reference_role_policy",
            "参考图只作为布局、图法、节点密度、线框风格和连接线风格参考" in str(ai_manifest_entry.get("prompt") or ""),
            ai_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_prompt_semantic_allowlist_policy",
            "项目语义白名单（强约束）" in str(ai_manifest_entry.get("prompt") or ""),
            ai_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_prompt_no_implicit_cross_domain_forbidden_policy",
            "购物车" not in str(ai_manifest_entry.get("prompt") or "") and "商品购买" not in str(ai_manifest_entry.get("prompt") or ""),
            ai_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_prepare_dry_run_attempts_zero",
            int(ai_manifest_entry.get("generation_attempts") or 0) == 0,
            ai_manifest_entry.get("generation_attempts"),
        ),
        (
            "fixture_ai_prepare_summary_contract_version",
            str(ai_summary.get("prompt_contract_version") or "") == AI_FIGURE_PROMPT_CONTRACT_VERSION,
            ai_summary.get("prompt_contract_version"),
        ),
        (
            "fixture_ai_prompt_manifest_contract_version",
            str(ai_manifest.get("prompt_contract_version") or "") == AI_FIGURE_PROMPT_CONTRACT_VERSION,
            ai_manifest.get("prompt_contract_version"),
        ),
        (
            "fixture_ai_prompt_contract_version",
            str(ai_manifest_entry.get("prompt_contract_version") or "") == AI_FIGURE_PROMPT_CONTRACT_VERSION,
            ai_manifest_entry.get("prompt_contract_version"),
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture AI reference-guide prompt manifest regression failed")

    _, adopt_output_path = ai_figure_output_paths_fn(fixture_ai_config, fixture_workspace, "5.1")
    adopt_output_path.parent.mkdir(parents=True, exist_ok=True)
    api_key_env = str((fixture_ai_config.get("image_generation") or {}).get("api_key_env") or "NEWAPI_API_KEY")
    missing_api_key_env = "WORKFLOW_BUNDLE_SELFTEST_MISSING_API_KEY"
    adopt_config = read_json(config_path)
    adopt_image_generation = dict(adopt_config.get("image_generation") or {})
    adopt_image_generation["api_key_env"] = missing_api_key_env
    adopt_config["image_generation"] = adopt_image_generation
    write_json(config_path, adopt_config)
    previous_api_key = os.environ.get(api_key_env)
    previous_missing_api_key = os.environ.get(missing_api_key_env)
    os.environ[api_key_env] = ""
    os.environ.pop(missing_api_key_env, None)
    try:
        ai_adopt_cmd = [
            python_executable,
            str(cli_path),
            "prepare-ai-figures",
            "--config",
            str(config_path),
            "--fig",
            "5.1",
        ]
        ai_adopt_result, _, _ = run_command_fn(
            ai_adopt_cmd,
            "12a-prepare-ai-figures-adopt-existing-dry-run-asset",
            logs_dir,
        )
    finally:
        write_json(config_path, fixture_ai_config)
        if previous_api_key is not None:
            os.environ[api_key_env] = previous_api_key
        else:
            os.environ.pop(api_key_env, None)
        if previous_missing_api_key is not None:
            os.environ[missing_api_key_env] = previous_missing_api_key
        else:
            os.environ.pop(missing_api_key_env, None)
    stage["commands"].append(ai_adopt_result)
    require_fn(
        ai_adopt_result["returncode"] != 0,
        "fixture prepare-ai-figures must not adopt an existing dry-run asset without a real API key",
    )
    adopt_entries = resolved_ai_figure_entries(read_json(config_path), fixture_workspace)
    adopt_ready_entry = adopt_entries.get("5.1") or {}
    adopt_ready_actual = {
        "ready": bool(adopt_ready_entry.get("ready")),
        "prompt_manifest_current": bool(adopt_ready_entry.get("prompt_manifest_current")),
        "path": str(adopt_ready_entry.get("path") or ""),
        "output_path": str(adopt_ready_entry.get("output_path") or ""),
        "blocking_reason": str(adopt_ready_entry.get("blocking_reason") or ""),
        "asset_quality_detail": str(adopt_ready_entry.get("asset_quality_detail") or ""),
    }
    for label, ok, actual in (
        ("fixture_ai_reject_dry_run_adoption_status", ai_adopt_result["returncode"] != 0, ai_adopt_result["returncode"]),
        (
            "fixture_ai_reject_dry_run_ready_entry",
            not bool(adopt_ready_entry.get("ready")) and not bool(adopt_ready_entry.get("prompt_manifest_current")),
            adopt_ready_actual,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "dry-run AI asset rejection regression failed")

    minimal_ai_config = read_json(config_path)
    minimal_ai_config["ai_figure_specs"] = {"3.1": {"enabled": True, "override_builtin": True}}
    write_json(config_path, minimal_ai_config)
    minimal_ai_prepare_cmd = [
        python_executable,
        str(cli_path),
        "prepare-ai-figures",
        "--config",
        str(config_path),
        "--fig",
        "3.1",
        "--dry-run",
    ]
    minimal_ai_prepare_result, _, _ = run_command_fn(
        minimal_ai_prepare_cmd,
        "12b-prepare-ai-figures-dry-run-minimal-default-spec",
        logs_dir,
    )
    stage["commands"].append(minimal_ai_prepare_result)
    require_fn(minimal_ai_prepare_result["returncode"] == 0, "fixture prepare-ai-figures failed for minimal default AI spec")
    minimal_manifest = read_json(ai_prompt_manifest_path)
    minimal_manifest_entry = ((minimal_manifest.get("figures") or {}).get("3.1") or {})
    for label, ok, actual in (
        (
            "fixture_ai_minimal_default_caption",
            str(minimal_manifest_entry.get("caption") or "") == "图3.1 系统用例图",
            minimal_manifest_entry.get("caption"),
        ),
        (
            "fixture_ai_minimal_default_reference_image",
            bool(minimal_manifest_entry.get("reference_images") or []),
            minimal_manifest_entry.get("reference_images") or [],
        ),
        (
            "fixture_ai_minimal_default_contract_version",
            str(minimal_manifest_entry.get("prompt_contract_version") or "") == AI_FIGURE_PROMPT_CONTRACT_VERSION,
            minimal_manifest_entry.get("prompt_contract_version"),
        ),
        (
            "fixture_ai_minimal_default_white_bg_black_text_policy",
            "所有文字必须为纯黑色" in str(minimal_manifest_entry.get("prompt") or ""),
            minimal_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_minimal_default_forbidden_caption_policy",
            "不得在图内生成图题、图号、章节标题、页眉页脚" in str(minimal_manifest_entry.get("prompt") or ""),
            minimal_manifest_entry.get("prompt"),
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "minimal AI default spec regression failed")

    override_ai_config = read_json(config_path)
    override_ai_config["ai_figure_specs"] = {
        "4.3": {
            "enabled": True,
            "override_builtin": True,
            "caption": "图4.3 核心业务流程图一",
            "prompt_override": "绘制一张论文流程图，展示业务受理主流程。",
        }
    }
    write_json(config_path, override_ai_config)
    override_ai_prepare_cmd = [
        python_executable,
        str(cli_path),
        "prepare-ai-figures",
        "--config",
        str(config_path),
        "--fig",
        "4.3",
        "--dry-run",
    ]
    override_ai_prepare_result, _, _ = run_command_fn(
        override_ai_prepare_cmd,
        "12c-prepare-ai-figures-dry-run-prompt-override-contract",
        logs_dir,
    )
    stage["commands"].append(override_ai_prepare_result)
    require_fn(
        override_ai_prepare_result["returncode"] == 0,
        "fixture prepare-ai-figures failed for prompt_override contract policy",
    )
    override_manifest = read_json(ai_prompt_manifest_path)
    override_manifest_entry = ((override_manifest.get("figures") or {}).get("4.3") or {})
    for label, ok, actual in (
        (
            "fixture_ai_prompt_override_white_bg_black_text_policy",
            "输出为白底黑字黑线" in str(override_manifest_entry.get("prompt") or ""),
            override_manifest_entry.get("prompt"),
        ),
        (
            "fixture_ai_prompt_override_no_old_reference_text_policy",
            "不得复制参考图中的旧系统名称、旧模块名、旧图题" in str(override_manifest_entry.get("prompt") or ""),
            override_manifest_entry.get("prompt"),
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "prompt_override should still receive the global AI figure contract")

    fixture_ai_config = read_json(config_path)
    fixture_ai_config["ai_figure_specs"] = {
        "5.1": {
            "caption": "图5.1 系统功能结构图",
            "chapter": "05-系统实现.md",
            "intent": "展示系统名称、一级功能模块及代表性子功能之间的树状结构关系，整体保持论文技术图风格。",
            "diagram_type": "function_structure",
            "style_notes": "参考图仅用于继承树状布局、模块分组与白底黑线风格；重新清理图内文字，不保留任何旧标题、边缘装饰或英文字样。",
            "enabled": True,
            "override_builtin": True,
            "reference_guides": [manual_guide_name],
            "reference_images": [
                {
                    "path": mapped_figure5_path.relative_to(fixture_workspace).as_posix(),
                    "role": "layout-reference",
                    "note": "仅参考当前 5.1 的树状层级、模块分组和线框布局，不要求复刻原图像素。",
                }
            ],
        }
    }
    write_json(config_path, fixture_ai_config)

    post_ai_prepare_config = read_json(config_path)
    post_ai_prepare_figure_cfg = (post_ai_prepare_config.get("figure_map") or {}).get("5.1", {})
    assertion = {
        "label": "fixture_ai_prepare_does_not_write_figure_map",
        "ok": post_ai_prepare_figure_cfg == figure5_before_ai_prepare,
        "actual": post_ai_prepare_figure_cfg,
    }
    stage["assertions"].append(assertion)
    require_fn(assertion["ok"], "prepare-ai-figures should not be the final figure_map writer")

    current_ai_config = read_json(config_path)
    disabled_ai_config = dict(current_ai_config)
    disabled_ai_generation = dict(disabled_ai_config.get("image_generation") or {})
    disabled_ai_generation["enabled"] = False
    disabled_ai_config["image_generation"] = disabled_ai_generation
    write_json(config_path, disabled_ai_config)
    disabled_ai_preflight_cmd = [python_executable, str(cli_path), "release-preflight", "--config", str(config_path)]
    disabled_ai_preflight_result, disabled_ai_preflight_stdout, _ = run_command_fn(
        disabled_ai_preflight_cmd,
        "12d-release-preflight-ai-mainline-disabled",
        logs_dir,
    )
    stage["commands"].append(disabled_ai_preflight_result)
    for label, ok, actual in (
        (
            "fixture_ai_preflight_disabled_status",
            disabled_ai_preflight_result["returncode"] != 0,
            disabled_ai_preflight_result["returncode"],
        ),
        (
            "fixture_ai_preflight_disabled_required_numbers",
            all(figure_no in disabled_ai_preflight_stdout for figure_no in ("3.1", "4.3", "4.4", "4.5", "5.1")),
            disabled_ai_preflight_stdout,
        ),
        (
            "fixture_ai_preflight_static_override_exempt",
            "图4.1:" not in disabled_ai_preflight_stdout,
            disabled_ai_preflight_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "release-preflight must block missing required AI mainline assets even when image_generation is disabled")
    write_json(config_path, current_ai_config)

    ai_output_rel, ai_output_path = ai_figure_output_paths_fn(current_ai_config, fixture_workspace, "5.1")
    if ai_output_path.exists():
        ai_output_path.unlink()

    ai_preflight_cmd = [python_executable, str(cli_path), "release-preflight", "--config", str(config_path)]
    ai_preflight_result, ai_preflight_stdout, _ = run_command_fn(
        ai_preflight_cmd,
        "13-release-preflight-ai-mainline-missing-image",
        logs_dir,
    )
    stage["commands"].append(ai_preflight_result)
    for label, ok, actual in (
        ("fixture_ai_preflight_missing_status", ai_preflight_result["returncode"] != 0, ai_preflight_result["returncode"]),
        (
            "fixture_ai_preflight_missing_section",
            "Blocking AI mainline figure issues:" in ai_preflight_stdout,
            "Blocking AI mainline figure issues:" in ai_preflight_stdout,
        ),
        (
            "fixture_ai_preflight_missing_figure_no",
            "5.1" in ai_preflight_stdout,
            "5.1" in ai_preflight_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture AI mainline blocking regression did not trigger as expected")

    ai_output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (640, 360), (255, 255, 255)).save(ai_output_path)
    low_quality_ai_config = read_json(config_path)
    low_quality_ai_entries = resolved_ai_figure_entries(low_quality_ai_config, fixture_workspace)
    low_quality_entry = low_quality_ai_entries.get("5.1") or {}
    low_quality_actual = {
        "ready": bool(low_quality_entry.get("ready")),
        "blocking_reason": str(low_quality_entry.get("blocking_reason") or ""),
        "asset_quality_detail": str(low_quality_entry.get("asset_quality_detail") or ""),
    }
    for label, ok, actual in (
        (
            "fixture_ai_low_quality_asset_blocked",
            not bool(low_quality_entry.get("ready"))
            and str(low_quality_entry.get("blocking_reason") or "") == "low-quality-ai-image",
            low_quality_actual,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "low-quality AI asset should not be accepted")

    _write_offline_ai_fixture_image(ai_output_path, "5.1")
    refreshed_ai_config = read_json(config_path)
    refreshed_ai_entries = resolved_ai_figure_entries(refreshed_ai_config, fixture_workspace)
    refreshed_manifest = read_json(ai_prompt_manifest_path)
    refreshed_manifest_figures = dict(refreshed_manifest.get("figures") or {})
    for figure_no, refreshed_entry in refreshed_ai_entries.items():
        if not refreshed_entry.get("builtin_override"):
            continue
        output_path = refreshed_entry.get("output_path")
        if isinstance(output_path, Path):
            if not output_path.exists():
                _write_offline_ai_fixture_image(output_path, figure_no)
        refreshed_manifest_figures[figure_no] = {
            "figure_no": figure_no,
            "caption": str(refreshed_entry.get("caption") or f"图{figure_no} AI 图"),
            "chapter": str(refreshed_entry.get("chapter") or ""),
            "intent": str(refreshed_entry.get("intent") or ""),
            "prompt_contract_version": AI_FIGURE_PROMPT_CONTRACT_VERSION,
            "override_builtin": True,
            "prompt": str(refreshed_entry.get("prompt") or ""),
            "path": str(refreshed_entry.get("path") or ""),
            "spec_hash": str(refreshed_entry.get("spec_hash") or ""),
            "status": "generated",
        }
    refreshed_manifest["prompt_contract_version"] = AI_FIGURE_PROMPT_CONTRACT_VERSION
    refreshed_manifest["figures"] = refreshed_manifest_figures
    write_json(ai_prompt_manifest_path, refreshed_manifest)

    ai_register_cmd = [python_executable, str(cli_path), "prepare-figures", "--config", str(config_path)]
    ai_register_result, _, _ = run_command_fn(
        ai_register_cmd,
        "14-prepare-figures-register-ai-mainline",
        logs_dir,
    )
    stage["commands"].append(ai_register_result)
    require_fn(ai_register_result["returncode"] == 0, "fixture prepare-figures failed while registering prepared AI mainline asset")

    ai_registered_config = read_json(config_path)
    ai_registered_figure_cfg = (ai_registered_config.get("figure_map") or {}).get("5.1", {})
    for label, ok, actual in (
        ("fixture_ai_registered_renderer", str(ai_registered_figure_cfg.get("renderer") or "") == "ai-image", ai_registered_figure_cfg),
        ("fixture_ai_registered_path", str(ai_registered_figure_cfg.get("path") or "") == ai_output_rel, ai_registered_figure_cfg),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "prepare-figures did not register the prepared AI mainline asset into figure_map")

    ai_restored_preflight_cmd = [python_executable, str(cli_path), "release-preflight", "--config", str(config_path)]
    ai_restored_preflight_result, ai_restored_preflight_stdout, _ = run_command_fn(
        ai_restored_preflight_cmd,
        "15-release-preflight-ai-mainline-ready",
        logs_dir,
    )
    stage["commands"].append(ai_restored_preflight_result)
    for label, ok, actual in (
        ("fixture_ai_preflight_ready_status", ai_restored_preflight_result["returncode"] == 0, ai_restored_preflight_result["returncode"]),
        (
            "fixture_ai_preflight_ready_none",
            "Blocking AI mainline figure issues:\n  - none" in ai_restored_preflight_stdout,
            "Blocking AI mainline figure issues:\n  - none" in ai_restored_preflight_stdout,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "prepared AI mainline asset did not clear release-preflight blocking state")
