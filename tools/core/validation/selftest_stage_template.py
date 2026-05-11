from __future__ import annotations

import zipfile
from pathlib import Path


def run_template_backed_build_checks(
    *,
    stage: dict,
    logs_dir: Path,
    cli_path: Path,
    python_executable: str,
    fixture_workspace: Path,
    config_path: Path,
    primary_workflow_root: Path,
    run_command_fn,
    require_fn,
    write_json,
    read_json,
    load_document_format_profiles_fn,
    create_template_fixture_docx_fn,
    sha1_path_fn,
    inspect_docx_xml_fn,
    docx_paragraph_xml_for_text_fn,
    inspect_docx_part_fn,
    duplicate_bookmark_start_ids_fn,
) -> None:
    fixture_template_path = fixture_workspace / "docs" / "templates" / "selftest-template.docx"
    create_template_fixture_docx_fn(fixture_template_path)
    template_input_dir = fixture_workspace / "polished_template_test"
    template_input_dir.mkdir(parents=True, exist_ok=True)
    (template_input_dir / "00-摘要.md").write_text(
        "# 摘要\n自测试模板摘要正文。\n\n关键词：自测试；模板；工作流\n",
        encoding="utf-8",
    )
    (template_input_dir / "00-Abstract.md").write_text(
        "# Abstract\nTemplate selftest abstract body.\n\nKey words: selftest; template; workflow\n",
        encoding="utf-8",
    )
    (template_input_dir / "04-系统设计.md").write_text(
        "\n".join(
            [
                "# 4 系统设计",
                "## 4.3 数据库设计",
                "### 4.3.2 概念模型 E-R",
                "图4.2 自测试数据库ER图",
                "<!-- figure:4.2 -->",
                "## 4.7 本章小结",
                "本章给出自测试模板构建所需的最小正文。",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (template_input_dir / "08-致谢.md").write_text("# 致谢\n感谢自测试模板。\n", encoding="utf-8")
    (template_input_dir / "REFERENCES.md").write_text("[1]自测试作者.模板文档构建[J].测试期刊,2026,1(01):1-2.\n", encoding="utf-8")

    template_build_config_path = fixture_workspace / "workflow" / "configs" / "template_build_workspace.json"
    template_build_config = read_json(config_path)
    template_build_config["build"] = dict(template_build_config.get("build") or {})
    template_build_config["build"]["input_dir"] = "polished_template_test"
    template_build_config["build"]["chapter_order"] = [
        "04-系统设计.md",
        "08-致谢.md",
        "REFERENCES.md",
    ]
    template_build_config["figure_map"] = {
        key: value
        for key, value in dict(template_build_config.get("figure_map") or {}).items()
        if str(key).strip() == "4.2"
    }
    template_build_config["document_format"] = dict(template_build_config.get("document_format") or {})
    template_build_config["document_format"]["template_docx"] = "docs/templates/selftest-template.docx"
    template_build_config["document_format"]["template_body_style_source"] = "workflow"
    write_json(template_build_config_path, template_build_config)

    profiles_config_path = primary_workflow_root / "workflow" / "configs" / "document-format-profiles.json"
    profile_packs_dir = primary_workflow_root / "workflow" / "configs" / "document-format-profiles"
    stage["assertions"].append(
        {
            "label": "fixture_document_format_profiles_exists",
            "ok": profiles_config_path.exists(),
            "path": str(profiles_config_path),
        }
    )
    require_fn(profiles_config_path.exists(), "shared document-format profiles config is missing")
    stage["assertions"].append(
        {
            "label": "fixture_document_format_profile_packs_dir_exists",
            "ok": profile_packs_dir.exists(),
            "path": str(profile_packs_dir),
        }
    )
    require_fn(profile_packs_dir.exists(), "shared document-format profile packs dir is missing")
    profiles_payload = load_document_format_profiles_fn()
    for label, ok, actual in (
        ("fixture_document_format_profile_legacy", "legacy" in profiles_payload, sorted(profiles_payload.keys())),
        ("fixture_document_format_profile_cuit", "cuit-undergrad-zh" in profiles_payload, sorted(profiles_payload.keys())),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "shared document-format profiles config is missing an expected profile")

    template_sha_before = sha1_path_fn(fixture_template_path)
    template_build_name = "selftest_template.docx"
    template_build_cmd = [
        python_executable,
        str(cli_path),
        "build",
        "--config",
        str(template_build_config_path),
        "--output-name",
        template_build_name,
    ]
    template_build_result, _, _ = run_command_fn(template_build_cmd, "05b-build-template-docx", logs_dir)
    stage["commands"].append(template_build_result)
    require_fn(template_build_result["returncode"] == 0, "fixture template-backed build failed")

    template_docx_path = fixture_workspace / "word_output" / template_build_name
    for label, ok, actual in (
        ("fixture_template_output_exists", template_docx_path.exists(), str(template_docx_path)),
        ("fixture_template_source_unchanged", sha1_path_fn(fixture_template_path) == template_sha_before, fixture_template_path),
    ):
        assertion = {"label": label, "ok": ok, "actual": str(actual)}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture template docx regression detected")

    template_docx_xml = inspect_docx_xml_fn(template_docx_path)
    template_body_para_xml = docx_paragraph_xml_for_text_fn(template_docx_xml, "本章给出自测试模板构建所需的最小正文")
    with zipfile.ZipFile(template_docx_path) as archive:
        header_members = [name for name in archive.namelist() if name.startswith("word/header") and name.endswith(".xml")]
    header_text = "\n".join(inspect_docx_part_fn(template_docx_path, name) for name in header_members)
    for label, ok, actual in (
        ("fixture_template_prefix_preserved", "自测试模板声明页" in template_docx_xml, template_docx_xml),
        ("fixture_template_header_preserved", "自测试模板页眉" in header_text, header_text),
        (
            "fixture_template_ref_bookmark_id_unique",
            'w:name="ref_1"' in template_docx_xml and not duplicate_bookmark_start_ids_fn(template_docx_xml),
            template_docx_xml,
        ),
        (
            "fixture_template_workflow_body_spacing",
            'w:line="460"' in template_body_para_xml
            and 'w:lineRule="exact"' in template_body_para_xml
            and 'w:firstLine="480"' in template_body_para_xml
            and 'w:before="0"' in template_body_para_xml
            and 'w:after="0"' in template_body_para_xml,
            template_body_para_xml,
        ),
    ):
        assertion = {"label": label, "ok": ok, "actual": actual}
        stage["assertions"].append(assertion)
        require_fn(assertion["ok"], "fixture template-backed output validation failed")
