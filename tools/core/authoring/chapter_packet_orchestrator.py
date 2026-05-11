from __future__ import annotations

from typing import Any


def build_chapter_packet(
    chapter: str,
    title: str,
    queue_entry: dict[str, Any],
    thesis_outline: dict[str, Any],
    material_pack: dict[str, Any],
    code_pack: dict[str, Any],
    registry: dict[str, Any],
    project_profile: dict[str, Any],
    skill_rel_path: str,
    target_path: str,
    project_profile_rel_path: str,
    code_evidence_pack_rel_path: str,
    code_snippets_dir_rel_path: str,
    code_screenshots_dir_rel_path: str,
    thesis_outline_json_rel_path: str,
    thesis_outline_md_rel_path: str,
    research_index_json_rel_path: str,
    research_index_md_rel_path: str,
    research_dir_rel_path: str,
    research_skill_rel_path: str,
    paper_reader_skill_rel_path: str,
    *,
    now_iso_fn,
    chapter_definition_fn,
    chapter_material_sections_fn,
    flatten_section_outline_fn,
    resolve_chapter_assets_fn,
    resolve_chapter5_code_contract_fn,
    select_references_for_chapter_fn,
    research_contract_fn,
    chapter_required_subsections_fn,
    chapter_required_assets_fn,
    chapter_outline_snapshot_fn,
    chapter1_section11_prompt_fn,
    chapter_structure_source_fn,
    chapter_execution_steps_fn,
    output_contract_fn,
    finalize_contract_fn,
    packet_builder_mod,
    chapter_packet_schema_version: int,
    chapter_word_guidance: dict[str, str],
) -> dict[str, Any]:
    packet_generated_at = now_iso_fn()
    chapter_info = chapter_definition_fn(project_profile, chapter)
    section_names = chapter_material_sections_fn(project_profile, chapter)
    material_sections = {name: material_pack["sections"].get(name, {}) for name in section_names}
    section_outline = flatten_section_outline_fn(chapter_info.get("sections", []))
    asset_contract = resolve_chapter_assets_fn(material_pack, project_profile, chapter)
    code_contract = resolve_chapter5_code_contract_fn(project_profile, code_pack) if chapter == "05-系统实现.md" else {
        "required_code_evidence": [],
        "code_evidence_to_section_map": [],
        "required_code_screenshot_count": 0,
        "module_implementation_contract": [],
        "validation": {"status": "ok", "issues": []},
    }
    references = select_references_for_chapter_fn(registry, chapter)
    research_contract = research_contract_fn(chapter)
    outline_text = packet_builder_mod.render_outline_text(section_outline)
    asset_text = packet_builder_mod.render_asset_text(asset_contract["asset_to_section_map"])
    code_contract_text = packet_builder_mod.render_code_contract_text(code_contract["module_implementation_contract"])
    table_specs_text = packet_builder_mod.render_table_specs_text(asset_contract["table_specs"])
    validation_issues = list(asset_contract["validation"].get("issues", [])) + list(code_contract["validation"].get("issues", []))
    validation = {
        "status": "ok" if not validation_issues else "warn",
        "issues": validation_issues,
        "asset_counts": asset_contract["validation"].get("asset_counts", {}),
        "required_code_evidence_count": len(code_contract["required_code_evidence"]),
        "required_code_screenshot_count": code_contract["required_code_screenshot_count"],
    }
    outline_snapshot = chapter_outline_snapshot_fn(
        thesis_outline,
        chapter,
        title,
        chapter_required_subsections_fn(project_profile, chapter),
        [asset.get("title", "") for asset in chapter_required_assets_fn(project_profile, chapter)],
        section_outline,
    )
    chapter_specific_prompt_lines = packet_builder_mod.chapter_specific_prompt_lines(
        chapter,
        chapter1_section11_prompt=chapter1_section11_prompt_fn(project_profile),
        blockchain_enabled=bool((project_profile.get("project_capabilities") or {}).get("blockchain")),
    )
    blockchain_enabled = bool((project_profile.get("project_capabilities") or {}).get("blockchain"))
    raw_prompt, polish_prompt = packet_builder_mod.build_prompts(
        chapter=chapter,
        target_path=target_path,
        thesis_outline_md_rel_path=thesis_outline_md_rel_path,
        structure_source=chapter_structure_source_fn(project_profile, chapter),
        section_names=section_names,
        outline_text=outline_text,
        asset_text=asset_text,
        required_output_markers=asset_contract["required_output_markers"],
        table_specs_text=table_specs_text,
        research_dir_rel_path=research_dir_rel_path,
        research_index_json_rel_path=research_index_json_rel_path,
        research_contract=research_contract,
        references=references,
        code_evidence_pack_rel_path=code_evidence_pack_rel_path,
        code_snippets_dir_rel_path=code_snippets_dir_rel_path,
        code_screenshots_dir_rel_path=code_screenshots_dir_rel_path,
        code_contract_text=code_contract_text,
        skill_rel_path=skill_rel_path,
        chapter_prompt_lines=chapter_specific_prompt_lines,
        blockchain_enabled=blockchain_enabled,
    )
    return packet_builder_mod.build_chapter_packet(
        schema_version=chapter_packet_schema_version,
        packet_generated_at=packet_generated_at,
        chapter=chapter,
        title=title,
        status=queue_entry["status"],
        mode=queue_entry["mode"],
        structure_source=chapter_structure_source_fn(project_profile, chapter),
        project_capabilities=project_profile.get("project_capabilities") or {},
        target_path=target_path,
        word_guidance=chapter_word_guidance.get(chapter, "按章节需要控制篇幅"),
        outline_snapshot=outline_snapshot,
        thesis_outline_generated_at=thesis_outline.get("generated_at", ""),
        execution_steps=chapter_execution_steps_fn(chapter, queue_entry, skill_rel_path, target_path),
        input_files={
            "local_skill": skill_rel_path,
            "research_skill": research_skill_rel_path,
            "paper_reader_skill": paper_reader_skill_rel_path,
            "project_profile_json": project_profile_rel_path,
            "thesis_outline_json": thesis_outline_json_rel_path,
            "thesis_outline_md": thesis_outline_md_rel_path,
            "material_pack_json": "docs/materials/material_pack.json",
            "code_evidence_pack_json": code_evidence_pack_rel_path,
            "code_snippets_dir": code_snippets_dir_rel_path,
            "code_screenshots_dir": code_screenshots_dir_rel_path,
            "literature_pack_json": "docs/writing/literature_pack.json",
            "reference_registry_json": "docs/writing/reference_registry.json",
            "research_index_json": research_index_json_rel_path,
            "research_index_md": research_index_md_rel_path,
            "research_dir": research_dir_rel_path,
            "target_chapter": target_path,
        },
        output_contract=output_contract_fn(chapter, title, target_path, queue_entry, project_profile),
        finalize_after_write=finalize_contract_fn(queue_entry),
        research_contract=research_contract,
        chapter_material_scope=section_names,
        section_outline=section_outline,
        material_sections=material_sections,
        chapter_assets=asset_contract["chapter_assets"],
        asset_to_section_map=asset_contract["asset_to_section_map"],
        required_code_evidence=code_contract["required_code_evidence"],
        code_evidence_to_section_map=code_contract["code_evidence_to_section_map"],
        required_code_screenshot_count=code_contract["required_code_screenshot_count"],
        module_implementation_contract=code_contract["module_implementation_contract"],
        required_output_markers=asset_contract["required_output_markers"],
        table_specs=asset_contract["table_specs"],
        appendix_contract=asset_contract["appendix_contract"],
        validation=validation,
        recommended_references=references,
        raw_prompt=raw_prompt,
        polish_prompt=polish_prompt,
        local_skill_path=skill_rel_path,
        polish_required=queue_entry["polish_required"],
    )
