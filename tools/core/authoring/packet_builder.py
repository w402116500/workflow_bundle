from __future__ import annotations

from typing import Any


def render_outline_text(section_outline: list[dict[str, Any]]) -> str:
    return "\n".join(
        f"- L{item['depth']}: {item['title']} | materials: {', '.join(item['material_sections']) or 'inherit'}"
        for item in section_outline
    ) or "- no required subsections"


def render_asset_text(asset_to_section_map: list[dict[str, Any]]) -> str:
    return "\n".join(
        f"- [{item['asset_type']}] {item['title']} | section: {item.get('target_section', '')} | evidence: {item.get('evidence_level', '')}"
        for item in asset_to_section_map
    ) or "- no asset contract"


def render_code_contract_text(module_implementation_contract: list[dict[str, Any]]) -> str:
    return "\n".join(
        [
            f"- {module['module_label']} | subfunctions: "
            + (
                "; ".join(
                    f"{sub['section']} -> backend[{', '.join(entry['source_path'] for entry in sub.get('backend_entries', [])) or 'none'}], "
                    f"frontend[{', '.join(entry['source_path'] for entry in sub.get('frontend_entries', [])) or 'none'}]"
                    for sub in module.get("subfunctions", [])
                )
                or "none"
            )
            + (
                " | screenshots: " + (", ".join(entry["screenshot_path"] for entry in module["code_screenshots"]) or "missing")
                if module.get("code_screenshot_section")
                else " | inline-code-only"
            )
            for module in module_implementation_contract
        ]
    ) or "- no chapter-specific code evidence"


def render_table_specs_text(table_specs: list[dict[str, Any]]) -> str:
    return "\n".join(
        [
            "\n".join(
                [
                    f"- {table_spec['title']} | kind={table_spec['kind']} | source={table_spec['source_path'] or '-'}",
                    f"  - headers: {', '.join(table_spec['headers']) or 'none'}",
                    *(
                        [f"  - row {idx}: {' | '.join(str(cell) for cell in row)}" for idx, row in enumerate(table_spec.get('rows', []), start=1)]
                        or [f"  - placeholder: {table_spec.get('placeholder_text', '') or 'none'}"]
                    ),
                ]
            )
            for table_spec in table_specs
        ]
    ) or "- no table specs"


def chapter_specific_prompt_lines(
    chapter: str,
    *,
    chapter1_section11_prompt: str,
    blockchain_enabled: bool = False,
) -> list[str]:
    lines: list[str] = []
    if chapter == "01-绪论.md":
        opening_route = (
            "For chapter 1, structure the introduction around domain background -> structural pain points -> blockchain suitability -> research significance.\n"
            if blockchain_enabled
            else "For chapter 1, structure the introduction around domain background -> structural pain points -> information-system solution rationale -> research significance.\n"
        )
        lines.extend(
            [
                opening_route,
                chapter1_section11_prompt,
                "Section 1.2 must read as an academic literature review, grouped by research theme and development trend, rather than a project-summary or material-summary paragraph list.\n",
                "Section 1.3 should summarize the research tasks, technical route, and expected contribution boundaries in a direct thesis voice, without drifting into detailed implementation chronology or test result narration.\n",
                "Section 1.4 should stay concise and only explain the chapter-by-chapter organization of the thesis.\n",
                "Section 1.5 should be a short research-basis summary that closes the introduction and leads naturally into the technical foundation chapter, not a repeated outline recap.\n",
                "Do not let chapter 1 drift into system implementation, deployment, interface walkthrough, or testing-expression voice.\n",
            ]
        )
    if chapter == "05-系统实现.md":
        lines.extend(
            [
                "For chapter 5, open the chapter by explaining the implementation organization rationale in terms of business modules and role collaboration, not by listing backend/frontend layers separately.\n",
                "For chapter 5, each core module must use business-oriented subfunction subsections derived from the project documentation.\n",
                "Each module should begin from its business responsibility and functional role in the full system flow before introducing concrete implementation details.\n",
                "In each subfunction subsection, write two explicit thesis-style implementation paragraphs in this order: `后端实现。` first, then `前端实现。`.\n",
                "Both backend and frontend paragraphs are mandatory in every chapter 5 subfunction subsection, even when one side is shorter.\n",
                "Backend paragraphs should focus on interface orchestration, role checks, database persistence, and chain interaction when applicable; frontend paragraphs should focus on page entry, form/list interaction, state feedback, and route flow.\n",
                "Do not let chapter 5 drift into a pure development chronology such as 'first backend, then frontend, then interface联调'; present the implementation as completed business capabilities.\n",
                "Prefer direct fenced code blocks inside the matching backend/frontend paragraphs instead of a separate code screenshot subsection.\n",
                "If the workspace sets `document_format.code_blocks.render_mode=text`, the final DOCX will export fenced code blocks as selectable text instead of screenshot images.\n",
                "If code screenshots are used, treat them as optional evidence only, insert them immediately after the matching backend or frontend code block inside that same subfunction, and do not create a standalone `关键代码截图` subsection.\n",
                "Code screenshots in chapter 5 are optional inline implementation evidence only; do not assign figure numbers, `图5.x` captions, or separate caption paragraphs to them.\n",
                "When real page screenshots are available, place them in the frontend implementation part of the matching subfunction instead of using code screenshots.\n",
                "Do not invent code blocks. Only use the extracted snippet and staged page-image assets already available in the workspace.\n",
                "The chapter closing paragraph should summarize the implemented business capabilities and their support for subsequent system testing, rather than repeating the section list.\n",
            ]
        )
    if chapter == "02-系统开发工具及技术介绍.md":
        lines.extend(
            [
                "For chapter 2, write it as a technical-foundation chapter rather than an implementation recap.\n",
                "Section 2.1 must keep the required technology-stack table as a real markdown table before the explanatory paragraph.\n",
                "Sections 2.2 to 2.6 should explain technical roles, selection logic, and responsibility boundaries in a direct academic style, not as project walkthrough steps.\n",
                "Do not turn chapter 2 into deployment notes, route descriptions, or code/process narration; keep the focus on why each technology is used and what role it承担 in the system.\n",
                "When table specs are provided for chapter 2, render the table title, headers, and rows directly from the packet data instead of rewriting it as prose.\n",
                "The chapter closing paragraph should read like a technical-foundation summary that leads naturally into requirements/design/implementation chapters.\n",
            ]
        )
    if chapter == "06-系统测试.md":
        lines.extend(
            [
                "For chapter 6, keep a full thesis testing chapter structure rather than a compressed summary style.\n",
                "Section 6.1 must describe the environment in the order: server hardware table, server software table, client hardware table, client software table.\n",
                "Section 6.2 must keep one dedicated function-test subsection per core module, and each subsection must contain its required table as an actual markdown table before the explanatory paragraph.\n",
                "Section 6.2.6 must keep the core-flow summary table as a real table, not as prose or a generic matrix summary.\n",
                "Section 6.3 must keep the nonfunctional-test table as a real table before the analytical paragraph.\n",
                "Do not collapse required Chapter 6 tables into overview prose, and do not replace them with only high-level summaries such as 'test design' or 'result summary'.\n",
                "When table specs are provided, render the table titles, headers, and rows directly from the packet data instead of inventing new rows.\n",
                "If a Chapter 6 table row contains explicit placeholder wording such as '待根据当前测试主机补充', keep that placeholder instead of guessing missing hardware or browser facts.\n",
                "After each Chapter 6 table, add only a short thesis-style analysis paragraph that summarizes the result significance for the system.\n",
            ]
        )
    if chapter == "04-系统设计.md":
        design_sequence = (
            "For chapter 4, write it as a system-design chapter with a clear sequence: architecture -> modules -> database -> blockchain/chaincode -> business flows -> security/privacy.\n"
            if blockchain_enabled
            else "For chapter 4, write it as a system-design chapter with a clear sequence: architecture -> modules -> database -> business flows -> permissions/security -> runtime safeguards.\n"
        )
        flow_explanation = (
            "For each flow subsection in 4.5, keep the flow diagram caption in place and explain the business trigger, backend coordination, and chain-side effect in that order.\n"
            if blockchain_enabled
            else "For each flow subsection in 4.5, keep the flow diagram caption in place and explain the business trigger, backend coordination, data state changes, and user-facing result in that order.\n"
        )
        lines.extend(
            [
                design_sequence,
                "Keep every required figure and table marker literally in the manuscript, using the required output markers as the visible captions even when the staged asset title is a draft label such as '草案'.\n",
                "In section 4.3.3, keep the packet-provided database summary table as a real markdown table before the explanatory paragraph.\n",
                "Do not invent extra design tables such as module-mapping tables, field-level data dictionaries, or risk-summary tables when the packet does not actually provide them.\n",
                "When table specs are provided for chapter 4, render their title, headers, and rows directly from the packet data instead of paraphrasing them into prose.\n",
                "In the design chapter, emphasize structural decisions, data boundaries, and inter-module coordination, rather than repeating implementation details or test conclusions.\n",
                flow_explanation,
                "For section 4.5.4, keep the sequence diagram caption in place and explain the participant roles, request ordering, and key state changes in thesis-style prose instead of turning it into raw interface chronology.\n",
                "For section 4.6, summarize risks and matching protection mechanisms in a design-oriented tone instead of writing it as a testing or operational checklist.\n",
                "If section 4.6 has no staged security table asset, keep the section prose-only or use an explicit placeholder rather than inventing a new table.\n",
                "The chapter closing paragraph should summarize the overall design basis for the implementation chapter, not repeat the full chapter outline.\n",
            ]
        )
    return lines


def build_prompts(
    *,
    chapter: str,
    target_path: str,
    thesis_outline_md_rel_path: str,
    structure_source: str,
    section_names: list[str],
    outline_text: str,
    asset_text: str,
    required_output_markers: list[str],
    table_specs_text: str,
    research_dir_rel_path: str,
    research_index_json_rel_path: str,
    research_contract: dict[str, bool],
    references: list[dict[str, Any]],
    code_evidence_pack_rel_path: str,
    code_snippets_dir_rel_path: str,
    code_screenshots_dir_rel_path: str,
    code_contract_text: str,
    skill_rel_path: str,
    chapter_prompt_lines: list[str],
    blockchain_enabled: bool = False,
) -> tuple[str, str]:
    prohibited_sourcing_examples = (
        "“根据数据库设计文档”“根据测试报告”“根据合约或链路设计文档”"
        if blockchain_enabled
        else "“根据数据库设计文档”“根据测试报告”"
    )
    raw_prompt = (
        f"Write the chapter `{chapter}` for a computer thesis.\n"
        f"Target file: `{target_path}`.\n"
        f"Respect the locked thesis outline at `{thesis_outline_md_rel_path}`.\n"
        f"Preserve the structure source `{structure_source}`.\n"
        f"Use only the evidence sections: {', '.join(section_names) or 'none'}.\n"
        f"Required section outline:\n{outline_text}\n"
        f"Required asset contract:\n{asset_text}\n"
        f"Required output markers: {', '.join(required_output_markers) or 'none'}.\n"
        f"Structured table specs to render literally when applicable:\n{table_specs_text}\n"
        f"Research sidecar available at `{research_dir_rel_path}`; research index: `{research_index_json_rel_path}`.\n"
        f"Research sidecar required: {research_contract['must_use_research_sidecar']}; recommended: {research_contract['research_recommended']}.\n"
        f"Use citation ids from the reference registry only: {', '.join('[' + str(ref['id']) + ']' for ref in references) or 'none'}.\n"
        "Prefer one primary use per reference unless the same source is truly needed again; citation numbering will be normalized by first appearance across the thesis.\n"
        "Prefer one citation per sentence or claim. Avoid stacked citation clusters such as [1][2][3]; if multiple sources are relevant, split the claims into adjacent sentences and assign citations separately.\n"
        "Write in thesis-manuscript voice rather than project-commentary voice. Prefer “本研究”, “本系统” or “全文” instead of “本文”, except in fixed chapter labels such as “本章”.\n"
        "Avoid repository-facing wording in the manuscript, including phrases such as “证据路径”, raw file or script paths used as evidence, and meta statements about helping the paper itself.\n"
        "Do not mention repository filenames, page component filenames, backend service filenames, or literal route paths in the manuscript; describe their business role directly in thesis language.\n"
        "Avoid lead-in patterns such as “从运行环境看”“从接口分组看”“从目录结构看”. State the design or implementation point directly.\n"
        f"Avoid document-sourcing narration such as {prohibited_sourcing_examples} or “测试依据主要来自……文档/报告”. Rewrite them as direct design, implementation, or test conclusions.\n"
        "For derived assets without a real source file, use the asset note/placeholder_text to keep a structured figure or table placeholder instead of deleting the asset.\n"
        f"Code evidence pack available at `{code_evidence_pack_rel_path}`; snippets dir: `{code_snippets_dir_rel_path}`; screenshots dir: `{code_screenshots_dir_rel_path}`.\n"
        f"Chapter-specific code evidence contract:\n{code_contract_text}\n"
    ) + "".join(chapter_prompt_lines) + (
        "Do not collapse figures/tables/appendix items into prose-only paragraphs; if an asset is missing, keep an explicit placeholder.\n"
        f"Follow the local skill at `{skill_rel_path}` after drafting."
    )
    polish_prompt = (
        f"Polish the drafted chapter `{chapter}` using the local skill `{skill_rel_path}`.\n"
        "Keep facts intact, tighten academic style, check terminology consistency, ensure all citations correspond to the registry, "
        "preserve figure/table/appendix markers required by the packet, replace “本文” with “本研究/本系统/全文” and “本项目” with “本研究/本系统” where appropriate, "
        "remove repository-facing wording such as “证据路径” or raw script-path narration, avoid repository filenames/component filenames/service filenames/literal route paths in正文, "
        "remove document-sourcing narration such as “根据某文档/报告” or “测试依据主要来自……文档/报告”, "
        "and break stacked citations like [1][2][3] into separate claim-citation pairs."
    )
    return raw_prompt, polish_prompt


def build_chapter_packet(
    *,
    schema_version: str,
    packet_generated_at: str,
    chapter: str,
    title: str,
    status: str,
    mode: str,
    structure_source: str,
    project_capabilities: dict[str, Any],
    target_path: str,
    word_guidance: str,
    outline_snapshot: dict[str, Any],
    thesis_outline_generated_at: str,
    execution_steps: list[str],
    input_files: dict[str, str],
    output_contract: dict[str, Any],
    finalize_after_write: dict[str, str],
    research_contract: dict[str, bool],
    chapter_material_scope: list[str],
    section_outline: list[dict[str, Any]],
    material_sections: dict[str, Any],
    chapter_assets: list[dict[str, Any]],
    asset_to_section_map: list[dict[str, Any]],
    required_code_evidence: list[dict[str, Any]],
    code_evidence_to_section_map: list[dict[str, Any]],
    required_code_screenshot_count: int,
    module_implementation_contract: list[dict[str, Any]],
    required_output_markers: list[str],
    table_specs: list[dict[str, Any]],
    appendix_contract: dict[str, Any],
    validation: dict[str, Any],
    recommended_references: list[dict[str, Any]],
    raw_prompt: str,
    polish_prompt: str,
    local_skill_path: str,
    polish_required: bool,
) -> dict[str, Any]:
    return {
        "schema_version": schema_version,
        "generated_at": packet_generated_at,
        "packet_kind": "full",
        "chapter": chapter,
        "title": title,
        "status": status,
        "mode": mode,
        "structure_source": structure_source,
        "project_capabilities": project_capabilities,
        "target_path": target_path,
        "word_guidance": word_guidance,
        "outline_snapshot": outline_snapshot,
        "outline_sync": {
            "packet_generated_at": packet_generated_at,
            "outline_generated_at": thesis_outline_generated_at,
            "outline_signature": outline_snapshot["signature"],
            "current_outline_generated_at": thesis_outline_generated_at,
            "current_outline_signature": outline_snapshot["signature"],
            "status": "current",
            "warning": "",
        },
        "execution_steps": execution_steps,
        "input_files": input_files,
        "output_contract": output_contract,
        "finalize_after_write": finalize_after_write,
        "research_contract": research_contract,
        "chapter_material_scope": chapter_material_scope,
        "section_outline": section_outline,
        "material_sections": material_sections,
        "chapter_assets": chapter_assets,
        "asset_to_section_map": asset_to_section_map,
        "required_code_evidence": required_code_evidence,
        "code_evidence_to_section_map": code_evidence_to_section_map,
        "required_code_screenshot_count": required_code_screenshot_count,
        "module_implementation_contract": module_implementation_contract,
        "required_output_markers": required_output_markers,
        "table_specs": table_specs,
        "appendix_contract": appendix_contract,
        "validation": validation,
        "recommended_references": recommended_references,
        "raw_prompt": raw_prompt,
        "polish_prompt": polish_prompt,
        "local_skill_path": local_skill_path,
        "polish_required": polish_required,
    }
