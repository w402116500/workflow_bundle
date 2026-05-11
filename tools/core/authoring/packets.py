from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def research_contract(chapter: str) -> dict[str, bool]:
    return {
        "must_use_research_sidecar": chapter == "01-绪论.md",
        "research_recommended": chapter in {"01-绪论.md", "02-系统开发工具及技术介绍.md", "03-需求分析.md"},
    }


def chapter_execution_steps(chapter: str, queue_entry: dict[str, Any], skill_rel_path: str, target_path: str) -> list[str]:
    if queue_entry["mode"] == "manual":
        return [
            f"人工补写 `{target_path}`。",
            f"如需润色，可参考 `{skill_rel_path}` 的规则手工执行。",
            f"人工复核通过后，执行 `finalize-chapter --chapter {chapter} --status reviewed`。",
        ]
    if queue_entry["mode"] == "registry":
        return [
            "不要手工编辑本章。",
            "本章由 reference registry 自动汇总生成。",
            "通过其它章节 finalize 后刷新 REFERENCES.md。",
        ]
    return [
        f"先核对 `docs/writing/thesis_outline.md`，确认当前章节标题、小节层级和目录未偏离既定大纲。",
        f"阅读 `{skill_rel_path}`、chapter packet、material_pack、literature_pack、reference_registry 和 research sidecar。",
        "若当前章节包含代码实现合同，先从工作区中的 code_evidence_pack 与 code_snippets 中取材，不要重新回源仓库摘录。",
        f"按当前章节标题、小节结构和 chapter_assets 合同，将 raw draft 写入 `{target_path}`。",
        "确保图题、表题、附录条目和测试证据不会被改写成纯叙述文本；若缺少真实资产，必须保留显式占位。",
        f"raw draft 完成后，执行 `finalize-chapter --chapter {chapter} --status drafted`。",
        f"按照 `{skill_rel_path}` 再做一次学术化润色，覆盖写回 `{target_path}`。",
        f"润色完成后，执行 `finalize-chapter --chapter {chapter} --status polished`。",
        f"人工确认通过后，执行 `finalize-chapter --chapter {chapter} --status reviewed`。",
    ]


def output_contract(
    chapter: str,
    title: str,
    target_path: str,
    queue_entry: dict[str, Any],
    project_profile: dict[str, Any],
    *,
    chapter_structure_source,
    chapter_required_subsections,
    chapter_required_assets,
    chapter_required_table_types,
    chapter_required_appendix_items,
    chapter_placeholder_policy,
    chapter_module_implementation_policy,
) -> dict[str, Any]:
    contract = research_contract(chapter)
    return {
        "target_path": target_path,
        "title": title,
        "structure_source": chapter_structure_source(project_profile, chapter),
        "required_subsections": chapter_required_subsections(project_profile, chapter),
        "must_preserve_structure": chapter not in {"00-摘要.md", "00-Abstract.md", "08-致谢.md", "REFERENCES.md"},
        "must_use_reference_registry": queue_entry["polish_required"] or chapter == "REFERENCES.md",
        "must_use_research_sidecar": contract["must_use_research_sidecar"],
        "research_recommended": contract["research_recommended"],
        "required_assets": chapter_required_assets(project_profile, chapter),
        "required_table_types": chapter_required_table_types(project_profile, chapter),
        "required_appendix_items": chapter_required_appendix_items(project_profile, chapter),
        "placeholder_policy": chapter_placeholder_policy(project_profile, chapter),
        "module_implementation_policy": chapter_module_implementation_policy(project_profile, chapter),
        "manual_allowed_markers": ["待补"] if queue_entry["mode"] == "auto" else [],
    }


def finalize_contract(queue_entry: dict[str, Any]) -> dict[str, str]:
    if queue_entry["mode"] == "manual":
        return {"after_manual_review": "reviewed"}
    if queue_entry["mode"] == "registry":
        return {"managed_by": "reference_registry.json"}
    return {
        "after_raw_draft": "drafted",
        "after_polish": "polished",
        "after_human_review": "reviewed",
    }


def validate_prepare_mode(queue_entry: dict[str, Any], chapter: str) -> None:
    if queue_entry["mode"] == "registry":
        raise ValueError(f"{chapter} is registry-managed and should not be prepared as a normal chapter")


def validate_transition(
    queue_entry: dict[str, Any],
    new_status: str,
    chapter: str,
    *,
    auto_transitions: dict[str, set[str]],
    manual_transitions: dict[str, set[str]],
) -> None:
    mode = queue_entry["mode"]
    current_status = queue_entry["status"]

    if mode == "registry":
        raise ValueError(f"{chapter} is registry-managed and cannot be finalized manually")

    if new_status == current_status:
        return

    if mode == "manual":
        if new_status not in manual_transitions.get(current_status, set()):
            raise ValueError(f"invalid transition for manual chapter {chapter}: {current_status} -> {new_status}")
        return

    if new_status not in auto_transitions.get(current_status, set()):
        raise ValueError(f"invalid transition for chapter {chapter}: {current_status} -> {new_status}")


def initial_queue_entry(
    filename: str,
    title: str,
    structure_source: str,
    workspace_root: Path,
    writing_paths: dict[str, Path],
    config: dict[str, Any],
    *,
    writing_order: list[str],
    relative_to_workspace,
) -> dict[str, Any]:
    stem = Path(filename).stem
    mode = "auto"
    status = "pending"
    if filename == "08-致谢.md":
        mode = "manual"
        status = "manual_pending"
    elif filename == "REFERENCES.md":
        mode = "registry"
        status = "managed"
    return {
        "chapter": filename,
        "title": title,
        "order": writing_order.index(filename) + 1,
        "mode": mode,
        "status": status,
        "structure_source": structure_source,
        "literature_required": filename == "01-绪论.md",
        "polish_required": filename not in {"08-致谢.md", "REFERENCES.md"},
        "target_path": relative_to_workspace(workspace_root / config.get("build", {}).get("input_dir", "polished_v3") / filename, workspace_root),
        "packet_json": relative_to_workspace(writing_paths["chapter_packets_dir"] / f"{stem}.json", workspace_root),
        "packet_md": relative_to_workspace(writing_paths["chapter_packets_dir"] / f"{stem}.md", workspace_root),
        "brief_md": relative_to_workspace(writing_paths["chapter_briefs_dir"] / f"{stem}.md", workspace_root),
        "review_md": relative_to_workspace(writing_paths["review_dir"] / f"{stem}.md", workspace_root),
    }


def merge_queue_entry(existing: dict[str, Any] | None, fresh: dict[str, Any], *, mode_status_map: dict[str, set[str]]) -> dict[str, Any]:
    if not existing:
        return fresh

    merged = dict(fresh)
    allowed_statuses = mode_status_map.get(fresh["mode"], {fresh["status"]})
    existing_status = existing.get("status")
    if existing_status in allowed_statuses:
        merged["status"] = existing_status

    for field in [
        "prepared_at",
        "finalized_at",
        "citation_count",
        "citation_order_ok",
        "citation_order_warning_count",
        "citation_reuse_warning_count",
        "citation_sentence_warning_count",
        "placeholder_count",
        "style_issue_count",
        "style_preferred_subject_warning_count",
        "style_source_narration_warning_count",
        "style_repository_voice_warning_count",
        "style_weak_leadin_warning_count",
        "style_opening_rhythm_warning_count",
        "style_summary_recap_warning_count",
        "packet_generated_at",
        "packet_kind",
        "brief_generated_at",
        "packet_outline_generated_at",
        "packet_outline_signature",
        "packet_outline_status",
    ]:
        if field in existing:
            merged[field] = existing[field]
    return merged


def _read_json_object(path: Path) -> dict[str, Any] | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def write_packet_stub_if_missing(packet_path: Path, packet_stub: dict[str, Any], *, write_json) -> None:
    if packet_path.exists():
        existing = _read_json_object(packet_path)
        if str((existing or {}).get("packet_kind") or "") != "stub":
            return
        # Generated stubs are safe to refresh when outline or workspace semantics changes.
        write_json(packet_path, packet_stub)
        return
    write_json(packet_path, packet_stub)


def write_review_stub_if_missing(review_path: Path, review_content: str, *, write_text) -> None:
    if review_path.exists():
        return
    write_text(review_path, review_content)


def write_brief_stub_if_missing(brief_path: Path, chapter: str, title: str, target_path: str, *, write_text) -> None:
    if brief_path.exists():
        return
    write_text(
        brief_path,
        "\n".join(
            [
                f"# Writer Brief Stub: {chapter}",
                "",
                f"- title: {title}",
                f"- target_path: `{target_path}`",
                "- note: Run `prepare-chapter` to generate the full writer brief.",
                "",
            ]
        ),
    )


def select_references_for_chapter(registry: dict[str, Any], chapter: str, chapter_theme_map: dict[str, set[str]]) -> list[dict[str, Any]]:
    target_themes = chapter_theme_map.get(chapter, {"domain", "platform"})
    entries = []
    for entry in registry.get("entries", []):
        if target_themes.intersection(set(entry.get("themes", []))):
            entries.append(entry)
    if not entries:
        entries = registry.get("entries", [])[:10]
    entries = sorted(
        entries,
        key=lambda item: (
            len(item.get("used_by", [])) > 0,
            len(item.get("used_by", [])),
            -int(item.get("year", 0) or 0),
            int(item.get("id", 0) or 0),
        ),
    )
    return entries[:12]


def brief_style_rules(chapter: str, research_contract_value: dict[str, Any], *, blockchain_enabled: bool = False) -> list[str]:
    rules = [
        "使用论文行文，不使用项目汇报或仓库说明口吻。",
        "优先使用“本研究”“本系统”“全文”，避免使用“本文”“本项目”。",
        "避免出现仓库路径、脚本名、组件文件名、服务文件名或接口路由字面量。",
        "避免使用“根据某文档/报告”“从目录结构看”“从运行环境看”这类来源导向表述。",
        "引用仅使用 reference registry 中的编号，并按首次出现顺序组织。",
        "单句尽量只使用一个引用；若需要多篇文献支撑，拆成相邻句分别引用。",
        "图表、测试证据和附录条目不得被改写成纯描述性段落；缺失时保留显式占位。",
    ]
    if research_contract_value.get("must_use_research_sidecar"):
        rules.append("本章必须优先消费 research sidecar 结果，不得脱离侧车材料凭空补写研究现状。")
    elif research_contract_value.get("research_recommended"):
        rules.append("本章建议优先参考 research sidecar 与 literature pack，再组织论文表述。")

    if chapter == "02-系统开发工具及技术介绍.md":
        rules.extend(
            [
                "第 2 章应作为技术基础与选型章节来写，不应写成实现过程回顾。",
                "如 packet 提供结构化表格，需先按表格写出真实 Markdown 表，再补解释段落。",
            ]
        )
    elif chapter == "04-系统设计.md":
        design_order = "架构 -> 模块 -> 数据库 -> 区块链/链码 -> 业务流程 -> 安全设计" if blockchain_enabled else "架构 -> 模块 -> 数据库 -> 业务流程 -> 权限安全 -> 运行保障"
        flow_focus = "后端协同与链上效果" if blockchain_enabled else "后端协同、数据状态变化与用户侧结果"
        rules.extend(
            [
                f"第 4 章按“{design_order}”的顺序展开。",
                "4.3.3 应先保留 packet 提供的结构化表格，再补设计解释；若 packet 未提供字段级数据字典资产，不得自行扩写为虚构字段表。",
                f"4.5 业务流程小节应先写触发条件，再写{flow_focus}。",
            ]
        )
    elif chapter == "05-系统实现.md":
        rules.extend(
            [
                "第 5 章按业务模块组织，而不是按前端/后端开发顺序组织。",
                "每个模块先写业务职责，再写子功能实现，代码应直接嵌入对应子功能，不单独拆代码截图小节。",
                "若 workspace 配置 `document_format.code_blocks.render_mode=text`，最终 DOCX 中的 fenced code block 应直接按文字代码块导出，而不是转成图片。",
                "若使用代码截图，只能作为可选实现证据，并且必须紧跟在对应的后端或前端代码块之后插入，不能单独生成“关键代码截图”小节。",
                "代码截图仅作为可选实现证据插图使用，不编号，不写“图5.x”题注，也不单独形成图题段落。",
                "每个子功能小节都必须同时出现“后端实现。”和“前端实现。”两段，顺序固定为后端在前、前端在后。",
                (
                    "后端段落应落到接口、服务编排、角色校验、数据库写入和链上协同；前端段落应落到页面入口、表单/列表交互、状态反馈和路由跳转。"
                    if blockchain_enabled
                    else "后端段落应落到接口、服务编排、角色校验、数据库读写和状态处理；前端段落应落到页面入口、表单/列表交互、状态反馈和路由跳转。"
                ),
                "优先直接嵌入工作区已抽取的真实代码片段；若存在真实页面截图，应放在对应前端实现段落之后。",
                "chapter packet 已选中的 `test-screenshot` 不得省略；若同一前端小节分配到多张真实页面图，应连续嵌入该小节的前端段落之后，再接代码证据。",
                "只能使用已抽取到工作区的真实代码证据与页面截图，不得自造代码块。",
            ]
        )
    elif chapter == "06-系统测试.md":
        rules.extend(
            [
                "第 6 章按样稿式测试章节来写，不写成压缩版测试总结。",
                "6.1 环境配置、6.2 功能测试、6.3 非功能测试均应优先保留真实表格。",
                "每个测试表后只接一小段论文式结果分析，不展开成大段过程叙述。",
            ]
        )
    return rules


def brief_entry_ids(entries: list[dict[str, Any]]) -> str:
    ids = [entry.get("id", "").strip() for entry in entries if entry.get("id", "").strip()]
    return ", ".join(ids) or "none"


def render_table_spec_for_brief(table_spec: dict[str, Any]) -> list[str]:
    lines = [f"- {table_spec['title']} | kind={table_spec['kind']}"]
    lines.append(f"  - headers: {', '.join(table_spec.get('headers', [])) or 'none'}")
    rows = table_spec.get("rows", [])
    if rows:
        lines.extend([f"  - row {idx}: {' | '.join(str(cell) for cell in row)}" for idx, row in enumerate(rows, start=1)])
    else:
        lines.append(f"  - placeholder: {table_spec.get('placeholder_text', '') or 'none'}")
    return lines


def render_chapter_brief_md(packet: dict[str, Any], debug_packet_md_rel_path: str, *, markdown_bullet_lines) -> str:
    lines = [
        f"# Writer Brief: {packet['chapter']}",
        "",
        f"- title: {packet['title']}",
        f"- status: {packet['status']}",
        f"- mode: {packet['mode']}",
        f"- target_path: `{packet['target_path']}`",
        f"- word_guidance: {packet.get('word_guidance', '')}",
        f"- local_skill: `{packet.get('local_skill_path', '')}`",
        f"- debug_packet_md: `{debug_packet_md_rel_path}`",
        f"- polish_required: {packet.get('polish_required', False)}",
        "",
        "## 开写步骤",
        "",
        "1. 先阅读本 brief，确认章节目标、小节结构、资产合同与写作约束。",
        "2. 再核对 thesis outline；若目录已变化，先重新执行 `prepare-outline`、`prepare-writing` 与 `prepare-chapter`。",
        "3. 默认只消费工作区中的材料包、文献包、代码证据包与本 brief，不重新回源项目仓库。",
        "4. 如需排查证据来源、匹配逻辑或字段级诊断信息，再回看 debug packet。",
        f"5. 按本 brief 直接写入或修订 `{packet['target_path']}`，随后按状态机执行 drafted / polished / reviewed。",
        "",
        "## 大纲同步",
        "",
        f"- status: {packet.get('outline_sync', {}).get('status', 'unknown')}",
        f"- outline_generated_at: {packet.get('outline_sync', {}).get('outline_generated_at', '')}",
        f"- brief_generated_at: {packet.get('generated_at', '')}",
        f"- outline_signature: {packet.get('outline_sync', {}).get('outline_signature', '')}",
        f"- warning: {packet.get('outline_sync', {}).get('warning', '') or 'none'}",
        "",
        "## 核心结构",
        "",
    ]
    lines.extend(markdown_bullet_lines(packet.get("output_contract", {}).get("required_subsections", [])))
    lines.extend(["", "## 必需资产", ""])
    lines.extend(
        markdown_bullet_lines(
            [f"[{asset['asset_type']}] {asset['title']} -> {asset.get('section', '')}" for asset in packet.get("output_contract", {}).get("required_assets", [])]
        )
    )
    screenshot_entries = [item for item in packet.get("asset_to_section_map", []) if item.get("workspace_image_path")]
    if screenshot_entries:
        lines.extend(["", "## 页面截图落点", ""])
        lines.extend(
            [
                f"- {item['title']} -> {item['target_section']} | source=`{item.get('source_path', '') or '-'}`"
                f" | workspace=`{item.get('workspace_image_path', '')}`"
                f" | selection_group=`{item.get('selection_group', '') or '-'}`"
                for item in screenshot_entries
            ]
        )
    lines.extend(["", "## 必需输出标记", ""])
    lines.extend(markdown_bullet_lines(packet.get("required_output_markers", [])))
    lines.extend(["", "## 结构化表格规范", ""])
    for table_spec in packet.get("table_specs", []):
        lines.extend(render_table_spec_for_brief(table_spec))
    if not packet.get("table_specs"):
        lines.append("- none")
    lines.extend(["", "## 输入文件", ""])
    for label in [
        "thesis_outline_md",
        "material_pack_json",
        "literature_pack_json",
        "reference_registry_json",
        "research_index_json",
        "research_dir",
        "code_evidence_pack_json",
        "code_snippets_dir",
        "code_screenshots_dir",
        "target_chapter",
    ]:
        value = packet.get("input_files", {}).get(label, "")
        if value:
            lines.append(f"- {label}: `{value}`")
    lines.extend(["", "## 材料摘要", "", f"- chapter_material_scope: {', '.join(packet.get('chapter_material_scope', [])) or 'none'}", ""])
    for section_name, section in packet.get("material_sections", {}).items():
        lines.append(f"### {section_name}")
        lines.extend(markdown_bullet_lines(section.get("summary", [])[:5], fallback="- no summary"))
        asset_counts = section.get("assets", {})
        counts = [f"{bucket}={len(asset_counts.get(bucket, []))}" for bucket in packet.get("asset_bucket_order", []) if asset_counts.get(bucket)]
        if counts:
            lines.append(f"- asset_counts: {', '.join(counts)}")
        lines.append("")
    if packet.get("module_implementation_contract"):
        lines.extend(["## 第5章代码证据", ""])
        for module in packet.get("module_implementation_contract", []):
            lines.append(f"- {module['module_label']}")
            lines.append(f"  - parent_section: {module['parent_section']}")
            if module.get("code_screenshot_section"):
                lines.append(f"  - code_screenshot_section: {module['code_screenshot_section']}")
            for subfunction in module.get("subfunctions", []):
                lines.append(f"  - subfunction: {subfunction['section']}")
                lines.append(f"    - backend_evidence_ids: {brief_entry_ids(subfunction.get('backend_entries', []))}")
                lines.append(f"    - frontend_evidence_ids: {brief_entry_ids(subfunction.get('frontend_entries', []))}")
            if module.get("code_screenshot_section"):
                lines.append(f"  - screenshot_evidence_ids: {brief_entry_ids(module.get('code_screenshots', []))}")
        lines.append("")
    lines.extend(["## 写作约束", ""])
    lines.extend(
        markdown_bullet_lines(
            brief_style_rules(
                packet["chapter"],
                packet.get("research_contract", {}),
                blockchain_enabled=bool((packet.get("project_capabilities") or {}).get("blockchain")),
            )
        )
    )
    lines.extend(["", "## 推荐参考文献", ""])
    lines.extend(markdown_bullet_lines([f"[{ref['id']}] {ref['title']} ({ref['year']})" for ref in packet.get("recommended_references", [])]))
    lines.extend(["", "## 校验提醒", "", f"- validation_status: {packet.get('validation', {}).get('status', 'unknown')}"])
    lines.extend(markdown_bullet_lines([f"issue: {issue}" for issue in packet.get("validation", {}).get("issues", [])], fallback="- issue: none"))
    lines.append("")
    return "\n".join(lines)


def render_chapter_packet_md(packet: dict[str, Any], *, markdown_bullet_lines, asset_bucket_order: list[str]) -> str:
    lines = [
        f"# Chapter Packet: {packet['chapter']}",
        "",
        f"- schema_version: {packet.get('schema_version', 'unknown')}",
        f"- generated_at: {packet.get('generated_at', '')}",
        f"- packet_kind: {packet.get('packet_kind', 'unknown')}",
        f"- title: {packet['title']}",
        f"- mode: {packet['mode']}",
        f"- structure_source: {packet['structure_source']}",
        f"- target_path: `{packet['target_path']}`",
        f"- word_guidance: {packet['word_guidance']}",
        f"- local_skill: `{packet['local_skill_path']}`",
        f"- polish_required: {packet['polish_required']}",
        "",
        "## Execution Steps",
        "",
    ]
    lines.extend([f"{idx}. {step}" for idx, step in enumerate(packet["execution_steps"], start=1)])
    lines.extend(
        [
            "",
            "## Outline Sync",
            "",
            f"- status: {packet.get('outline_sync', {}).get('status', 'unknown')}",
            f"- outline_generated_at: {packet.get('outline_sync', {}).get('outline_generated_at', '')}",
            f"- packet_generated_at: {packet.get('outline_sync', {}).get('packet_generated_at', '')}",
            f"- outline_signature: {packet.get('outline_sync', {}).get('outline_signature', '')}",
            f"- warning: {packet.get('outline_sync', {}).get('warning', '') or 'none'}",
            f"- outline_required_subsections: {len(packet.get('outline_snapshot', {}).get('required_subsections', []))}",
            "",
            "## Input Files",
            "",
        ]
    )
    lines.extend([f"- {key}: `{value}`" for key, value in packet["input_files"].items()])
    lines.extend(
        [
            "",
            "## Output Contract",
            "",
            f"- title: `{packet['output_contract']['title']}`",
            f"- target_path: `{packet['output_contract']['target_path']}`",
            f"- structure_source: `{packet['output_contract']['structure_source']}`",
            f"- must_preserve_structure: `{packet['output_contract']['must_preserve_structure']}`",
            f"- must_use_reference_registry: `{packet['output_contract']['must_use_reference_registry']}`",
            f"- must_use_research_sidecar: `{packet['output_contract']['must_use_research_sidecar']}`",
            f"- research_recommended: `{packet['output_contract']['research_recommended']}`",
            f"- required_subsections: {', '.join(packet['output_contract']['required_subsections']) or 'none'}",
            f"- required_table_types: {', '.join(packet['output_contract']['required_table_types']) or 'none'}",
            f"- required_appendix_items: {', '.join(packet['output_contract']['required_appendix_items']) or 'none'}",
            f"- placeholder_policy: `{packet['output_contract']['placeholder_policy'].get('mode', 'optional')}`",
        ]
    )
    if packet["output_contract"].get("module_implementation_policy"):
        lines.append(f"- module_implementation_policy: {packet['output_contract']['module_implementation_policy']}")
    if packet["output_contract"]["required_assets"]:
        lines.extend(["- required_assets:", *[f"  - [{asset['asset_type']}] {asset['title']} -> {asset.get('section', '')}" for asset in packet["output_contract"]["required_assets"]]])
    if packet["output_contract"]["manual_allowed_markers"]:
        lines.append(f"- manual_allowed_markers: {', '.join(packet['output_contract']['manual_allowed_markers'])}")
    lines.extend(["", "## Finalize Contract", ""])
    lines.extend([f"- {key}: `{value}`" for key, value in packet["finalize_after_write"].items()])
    lines.extend(["", "## Research Contract", "", f"- must_use_research_sidecar: `{packet['research_contract']['must_use_research_sidecar']}`", f"- research_recommended: `{packet['research_contract']['research_recommended']}`"])
    lines.extend(["", "## Section Outline", "", f"- chapter_material_scope: {', '.join(packet['chapter_material_scope']) or 'none'}"])
    lines.extend([*([f"- L{item['depth']}: {item['title']} | materials: {', '.join(item['material_sections']) or 'inherit'}" for item in packet["section_outline"]] or ["- none"]), "", "## Material Sections", ""])
    for section_name, section in packet["material_sections"].items():
        lines.append(f"### {section_name}")
        lines.extend(markdown_bullet_lines(section.get("summary", [])[:5], fallback="- no summary"))
        lines.append("")
        asset_counts = section.get("assets", {})
        for bucket in asset_bucket_order:
            count = len(asset_counts.get(bucket, []))
            if count:
                lines.append(f"- assets[{bucket}]: {count}")
        lines.append("")
    lines.extend(["## Chapter Assets", "", f"- required_output_markers: {', '.join(packet['required_output_markers']) or 'none'}", f"- validation_status: {packet['validation']['status']}"])
    lines.extend(markdown_bullet_lines([f"issue: {issue}" for issue in packet["validation"].get("issues", [])], fallback="- issue: none"))
    lines.append("")
    lines.extend(["### Asset To Section Map", "", *markdown_bullet_lines([f"[{item['asset_type']}] {item['title']} -> {item['target_section']} | required={item['required']} | evidence={item['evidence_level']} | source={item.get('source_path', '') or '-'} | workspace={item.get('workspace_image_path', '') or '-'} | selection_group={item.get('selection_group', '') or '-'}" for item in packet["asset_to_section_map"]]), "", "### Staged Page Screenshots", ""])
    lines.extend(markdown_bullet_lines([f"{item.get('title', '') or '-'} | source={item.get('source_path', '') or '-'} | workspace={item.get('workspace_path', '') or '-'} | selection_group={item.get('selection_group', '') or '-'} | name_source={item.get('name_source', '') or '-'} | status={item.get('status', '') or '-'}" for item in packet.get("staged_page_screenshots", [])]))
    lines.extend(["", "### Table Specs", ""])
    for table_spec in packet["table_specs"]:
        lines.append(f"- {table_spec['title']} | kind={table_spec['kind']} | source={table_spec['source_path'] or '-'}")
        lines.append(f"  - headers: {', '.join(table_spec['headers']) or 'none'}")
        lines.append(f"  - rows: {len(table_spec['rows'])}")
    if not packet["table_specs"]:
        lines.append("- none")
    lines.extend(["", "### Appendix Contract", "", f"- required_titles: {', '.join(packet['appendix_contract']['required_titles']) or 'none'}", f"- selected_titles: {', '.join(packet['appendix_contract']['selected_titles']) or 'none'}", f"- placeholder_policy: {packet['appendix_contract']['placeholder_policy'].get('mode', 'optional')}", ""])
    lines.extend(["### Code Evidence Contract", "", f"- required_code_evidence_count: {len(packet.get('required_code_evidence', []))}", f"- required_code_screenshot_count: {packet.get('required_code_screenshot_count', 0)}"])
    for item in packet.get("required_code_evidence", []):
        lines.append(f"- {item['module_label']} | {item['side']} -> {item['section']} | min_count={item['min_count']}")
    if not packet.get("required_code_evidence"):
        lines.append("- none")
    lines.extend(["", "### Code Evidence To Section Map", ""])
    for item in packet.get("code_evidence_to_section_map", []):
        lines.append(f"- [{item['side']}] {item['entry_id']} -> {item['target_section']} | render_as={item['render_as']} | source={item['source_path']}")
    if not packet.get("code_evidence_to_section_map"):
        lines.append("- none")
    lines.extend(["", "### Module Implementation Contract", ""])
    for module in packet.get("module_implementation_contract", []):
        lines.append(f"- {module['module_label']}")
        lines.append(f"  - parent_section: {module['parent_section']}")
        if module.get("code_screenshot_section"):
            lines.append(f"  - code_screenshot_section: {module['code_screenshot_section']}")
        for subfunction in module.get("subfunctions", []):
            lines.append(f"  - subfunction: {subfunction['section']}")
            lines.append(f"    - backend_entries: {', '.join(entry['source_path'] for entry in subfunction.get('backend_entries', [])) or 'none'}")
            lines.append(f"    - frontend_entries: {', '.join(entry['source_path'] for entry in subfunction.get('frontend_entries', [])) or 'none'}")
        lines.append(f"  - backend_entries: {', '.join(entry['source_path'] for entry in module['backend_entries']) or 'none'}")
        lines.append(f"  - frontend_entries: {', '.join(entry['source_path'] for entry in module['frontend_entries']) or 'none'}")
        if module.get("code_screenshot_section"):
            lines.append(f"  - code_screenshots: {', '.join(entry['screenshot_path'] for entry in module['code_screenshots']) or 'none'}")
    if not packet.get("module_implementation_contract"):
        lines.append("- none")
    lines.append("")
    lines.extend(["## Recommended References", ""])
    for ref in packet["recommended_references"]:
        lines.append(f"- [{ref['id']}] {ref['title']} ({ref['year']})")
    if not packet["recommended_references"]:
        lines.append("- no recommended references")
    lines.extend(["", "## Raw Draft Prompt", "", packet["raw_prompt"], "", "## Polish Prompt", "", packet["polish_prompt"], ""])
    return "\n".join(lines)


def render_chapter_start_md(packet: dict[str, Any], brief_rel_path: str, debug_packet_rel_path: str, *, markdown_bullet_lines) -> str:
    required_subsections = packet.get("output_contract", {}).get("required_subsections", [])
    lines = [
        f"# Start Chapter: {packet['chapter']}",
        "",
        f"- title: {packet['title']}",
        f"- status: {packet['status']}",
        f"- mode: {packet['mode']}",
        f"- target_path: `{packet['target_path']}`",
        f"- word_guidance: {packet.get('word_guidance', '')}",
        f"- local_skill: `{packet.get('local_skill_path', '')}`",
        f"- writer_brief: `{brief_rel_path}`",
        f"- debug_packet_md: `{debug_packet_rel_path}`",
        "",
        "## 开写步骤",
        "",
        "1. 先阅读 writer brief，确认必须保留的小节结构、资产合同、表格规范与写作约束。",
        "2. 先确认论文目录已经锁定；如果大纲、小节层级或章节顺序发生变化，先执行 `prepare-outline` 与 `prepare-writing`，再重新生成 chapter start brief。",
        "3. 开写前先阅读下方输入文件；除非 brief 或 debug packet 明确要求，否则不要重新回源仓库摘材料。",
        "4. 只有在需要排查证据来源、字段映射或规则命中原因时，才回看 debug packet。",
        f"5. 按 writer brief 合同直接写入或修订 `{packet['target_path']}`。",
        f"6. raw draft 完成后执行 `python3 workflow_bundle/tools/cli.py finalize-chapter --config <workspace.json> --chapter {packet['chapter']} --status drafted`。",
        "7. 按本地润色 skill 完成 polish 后进入 `polished`；人工确认后再进入 `reviewed`。",
        "",
        "## 执行约束",
        "",
        "- 目录先于正文：章节写作必须服从已锁定的大纲，不得一边写正文一边私自改目录。",
        "- 引用按首次出现编号：不要手动追求固定编号，统一由工作流归一化。",
        "- 单句尽量单引：避免同一句连续出现多个引用编号。",
        "- 文献尽量单次主用：同一文献如非必要不要在同章反复引用；重复使用会进入 citation audit。",
        "",
        "## 大纲同步",
        "",
        f"- status: {packet.get('outline_sync', {}).get('status', 'unknown')}",
        f"- outline_generated_at: {packet.get('outline_sync', {}).get('outline_generated_at', '')}",
        f"- packet_generated_at: {packet.get('outline_sync', {}).get('packet_generated_at', '')}",
        f"- outline_signature: {packet.get('outline_sync', {}).get('outline_signature', '')}",
        f"- warning: {packet.get('outline_sync', {}).get('warning', '') or 'none'}",
        "",
        "## 必需结构",
        "",
    ]
    lines.extend(markdown_bullet_lines(required_subsections, fallback="- no fixed subsections"))
    lines.extend(["", "## 必需输出标记", ""])
    lines.extend(markdown_bullet_lines(packet.get("required_output_markers", [])))
    lines.extend(["", "## 输入文件", ""])
    for label, path in packet.get("input_files", {}).items():
        lines.append(f"- {label}: `{path}`")
    lines.extend(["", "## 章节材料范围", "", f"- chapter_material_scope: {', '.join(packet.get('chapter_material_scope', [])) or 'none'}", "", "## 代码证据", "", f"- required_code_evidence_count: {len(packet.get('required_code_evidence', []))}", f"- required_code_screenshot_count: {packet.get('required_code_screenshot_count', 0)}"])
    for module in packet.get("module_implementation_contract", []):
        lines.append(f"- {module['module_label']}")
        lines.append(f"  - parent_section: {module['parent_section']}")
        if module.get("code_screenshot_section"):
            lines.append(f"  - code_screenshot_section: {module['code_screenshot_section']}")
        for subfunction in module.get("subfunctions", []):
            lines.append(f"  - subfunction: {subfunction['section']}")
            lines.append(f"    - backend_entries: {', '.join(entry['source_path'] for entry in subfunction.get('backend_entries', [])) or 'none'}")
            lines.append(f"    - frontend_entries: {', '.join(entry['source_path'] for entry in subfunction.get('frontend_entries', [])) or 'none'}")
        lines.append(f"  - backend_entries: {', '.join(entry['source_path'] for entry in module.get('backend_entries', [])) or 'none'}")
        lines.append(f"  - frontend_entries: {', '.join(entry['source_path'] for entry in module.get('frontend_entries', [])) or 'none'}")
        if module.get("code_screenshot_section"):
            lines.append(f"  - code_screenshots: {', '.join(entry['screenshot_path'] for entry in module.get('code_screenshots', [])) or 'none'}")
    if not packet.get("module_implementation_contract"):
        lines.append("- no chapter-specific code evidence")
    lines.extend(["", "## 校验快照", "", f"- status: {packet.get('validation', {}).get('status', 'unknown')}"])
    lines.extend(markdown_bullet_lines([f"issue: {issue}" for issue in packet.get("validation", {}).get("issues", [])], fallback="- issue: none"))
    lines.append("")
    return "\n".join(lines)
