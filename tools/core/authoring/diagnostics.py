from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def format_references_md(registry: dict[str, Any], *, render_reference_text) -> str:
    used_entries = [entry for entry in registry.get("entries", []) if entry.get("used_by")]
    used_entries.sort(key=lambda item: item["id"])
    lines = ["# 参考文献", ""]
    if not used_entries:
        lines.append("[1] 待补正式参考文献。")
        return "\n".join(lines) + "\n"
    lines.extend(render_reference_text(entry) for entry in used_entries)
    return "\n".join(lines) + "\n"


def collect_placeholders(text: str, placeholder_markers: list[str]) -> list[str]:
    found = []
    for marker in placeholder_markers:
        if marker in text:
            found.append(marker)
    return found


def strip_markdown_for_diagnostics(text: str) -> str:
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    stripped = re.sub(r"<!--.*?-->", "", stripped, flags=re.S)
    stripped = re.sub(r"!\[[^\]]*]\([^)]+\)", "", stripped)
    return stripped


def extract_heading_section(text: str, heading_title: str) -> str:
    pattern = re.compile(rf"^##+\s+{re.escape(heading_title)}\s*$([\s\S]*?)(?=^##+\s+|\Z)", flags=re.M)
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def first_body_paragraph(text: str) -> str:
    cleaned_text = strip_markdown_for_diagnostics(text)
    paragraphs = [item.strip() for item in re.split(r"\n\s*\n", cleaned_text) if item.strip()]
    for paragraph in paragraphs:
        if paragraph.startswith("#"):
            continue
        if re.match(r"^图\d+\.\d+", paragraph) or re.match(r"^表\d+\.\d+", paragraph):
            continue
        return paragraph.replace("\n", " ").strip()
    return ""


def extract_citation_sequence(text: str) -> list[int]:
    return [int(num) for num in re.findall(r"\[(\d+)\]", text)]


def citation_diagnostics(sequence: list[int], text: str = "") -> dict[str, Any]:
    counts: dict[int, int] = {}
    first_appearance: list[int] = []
    seen: set[int] = set()
    order_warnings: list[str] = []
    max_first = 0
    for num in sequence:
        counts[num] = counts.get(num, 0) + 1
        if num in seen:
            continue
        if first_appearance and num < max_first:
            order_warnings.append(f"[{num}] 首次出现时编号小于前面已出现的文献编号")
        first_appearance.append(num)
        seen.add(num)
        max_first = max(max_first, num)
    reuse_warnings = [f"[{num}] 在同一章节中重复使用 {count} 次" for num, count in counts.items() if count > 1]
    sentence_warnings: list[str] = []
    if text:
        cleaned_text = strip_markdown_for_diagnostics(text)
        sentences = [item.strip() for item in re.split(r"(?<=[。！？!?；;])\s*", cleaned_text) if item.strip()]
        for sentence in sentences:
            sentence_ids: list[int] = []
            for num in re.findall(r"\[(\d+)\]", sentence):
                citation_id = int(num)
                if citation_id not in sentence_ids:
                    sentence_ids.append(citation_id)
            if len(sentence_ids) > 1:
                excerpt = sentence.replace("\n", " ")
                if len(excerpt) > 80:
                    excerpt = excerpt[:77] + "..."
                sentence_warnings.append(f"同一句出现多个引用 {', '.join(f'[{num}]' for num in sentence_ids)}：{excerpt}")
    return {
        "sequence": sequence,
        "first_appearance": first_appearance,
        "order_ok": not order_warnings,
        "order_warnings": order_warnings,
        "reuse_warnings": reuse_warnings,
        "sentence_warnings": sentence_warnings,
    }


def style_diagnostics(text: str, *, style_avoid_phrases: list[str], material_voice_phrases: list[str]) -> list[str]:
    cleaned_text = strip_markdown_for_diagnostics(text)
    warnings: list[str] = []
    for phrase in style_avoid_phrases:
        if phrase in cleaned_text:
            if phrase == "本文":
                warnings.append("检测到“本文”，正文宜优先改为“本研究”“本系统”或“全文”")
            elif phrase == "本项目":
                warnings.append("检测到“本项目”，正文宜优先改为“本研究”或“本系统”")
            elif phrase == "证据路径":
                warnings.append("检测到“证据路径”，论文正文或表格不宜使用仓库证据路径式表达")
            else:
                warnings.append(f"检测到“{phrase}”，建议改为直接陈述设计或实现结论")
    for phrase in sorted(set(re.findall(r"从[^。；，,\n]{0,20}看", cleaned_text))):
        if phrase not in style_avoid_phrases:
            warnings.append(f"检测到“{phrase}”，建议改为直接陈述设计或实现结论")
    for phrase in sorted(set(re.findall(r"(?:根据|依据|基于)[^。；，,\n]{0,80}(?:文档|报告|说明)", cleaned_text))):
        warnings.append(f"检测到“{phrase}”，建议改为直接陈述设计、实现或测试结论")
    for phrase in sorted(set(re.findall(r"(?:主要来自|来自)[^。；\n]{0,80}(?:文档|报告|说明)", cleaned_text))):
        warnings.append(f"检测到“{phrase}”，建议改为直接陈述设计、实现或测试结论")
    for phrase in material_voice_phrases:
        if phrase in cleaned_text:
            warnings.append(f"检测到材料来源式表述“{phrase}”，建议改为直接陈述系统结论或验证结果")
    for inline_path in sorted(set(re.findall(r"`[^`\n]*(?:/|\.(?:sh|py|md|json|sql|vue|go|java|ts|js|tsx|jsx))[^\n`]*`", cleaned_text))):
        warnings.append(f"检测到代码或路径式表述 {inline_path}，正文宜改为设计或实现结论描述")
    for cluster in sorted(set(re.findall(r"(?:\[\d+\]){2,}", cleaned_text))):
        warnings.append(f"检测到并列引用 {cluster}，建议拆分为独立句子并分别引用")
    for phrase in sorted(set(re.findall(r"表明[^。；\n]{0,60}说明", cleaned_text))):
        warnings.append(f"检测到链式结论表述“{phrase}”，建议改为更直接的学术化结论表达")
    return warnings


def style_diagnostic_summary(
    chapter: str,
    text: str,
    *,
    style_avoid_phrases: list[str],
    material_voice_phrases: list[str],
    opening_recital_patterns: list[str],
    summary_recap_patterns: list[str],
) -> dict[str, Any]:
    cleaned_text = strip_markdown_for_diagnostics(text)
    preferred_subject_count = cleaned_text.count("本文") + cleaned_text.count("本项目")

    source_narration_matches = set(re.findall(r"(?:根据|依据|基于)[^。；，,\n]{0,80}(?:文档|报告|说明)", cleaned_text))
    source_narration_matches.update(re.findall(r"(?:主要来自|来自)[^。；\n]{0,80}(?:文档|报告|说明)", cleaned_text))
    source_narration_count = len(source_narration_matches)

    repository_voice_matches = set()
    if "证据路径" in cleaned_text:
        repository_voice_matches.add("证据路径")
    for phrase in material_voice_phrases:
        if phrase in cleaned_text:
            repository_voice_matches.add(phrase)
    repository_voice_matches.update(re.findall(r"`[^`\n]*(?:/|\.(?:sh|py|md|json|sql|vue|go|java|ts|js|tsx|jsx))[^\n`]*`", cleaned_text))
    repository_voice_count = len(repository_voice_matches)

    weak_leadin_matches = set()
    for phrase in style_avoid_phrases:
        if phrase in {"本文", "本项目", "证据路径"}:
            continue
        if phrase in cleaned_text:
            weak_leadin_matches.add(phrase)
    weak_leadin_matches.update(re.findall(r"从[^。；，,\n]{0,20}看", cleaned_text))
    weak_leadin_count = len(weak_leadin_matches)

    opening_rhythm_warnings: list[str] = []
    opening = first_body_paragraph(text)
    if opening:
        for pattern in opening_recital_patterns:
            if re.search(pattern, opening):
                opening_rhythm_warnings.append(f"章节开头段落存在目录式引入“{opening[:40]}...”，建议改为直接进入研究问题或实现主题")
                break

    summary_recap_warnings: list[str] = []
    summary_text = extract_heading_section(text, "1.5 本章小结")
    if not summary_text:
        summary_text = extract_heading_section(text, "5.7 本章小结")
    if not summary_text:
        summary_text = extract_heading_section(text, "6.4 本章小结")
    if not summary_text:
        summary_text = extract_heading_section(text, "7.3 本章小结")
    if summary_text:
        summary_excerpt = summary_text.replace("\n", " ").strip()
        for pattern in summary_recap_patterns:
            if re.search(pattern, summary_excerpt):
                summary_recap_warnings.append(f"本章小结存在目录复述倾向“{summary_excerpt[:50]}...”，建议改为研究结论式总结")
                break

    warnings = style_diagnostics(text, style_avoid_phrases=style_avoid_phrases, material_voice_phrases=material_voice_phrases)
    return {
        "warnings": warnings,
        "preferred_subject_warning_count": preferred_subject_count,
        "source_narration_warning_count": source_narration_count,
        "repository_voice_warning_count": repository_voice_count,
        "weak_leadin_warning_count": weak_leadin_count,
        "opening_rhythm_warning_count": len(opening_rhythm_warnings),
        "summary_recap_warning_count": len(summary_recap_warnings),
        "opening_rhythm_warnings": opening_rhythm_warnings,
        "summary_recap_warnings": summary_recap_warnings,
    }


def workspace_citation_state(workspace_root: Path, config: dict[str, Any], *, final_chapter_order, read_text_safe) -> list[dict[str, Any]]:
    build = config.get("build", {})
    input_dir = workspace_root / build.get("input_dir", "polished_v3")
    reference_file = build.get("reference_file", "REFERENCES.md")
    states: list[dict[str, Any]] = []
    for chapter in final_chapter_order(config):
        if chapter == reference_file:
            continue
        chapter_path = input_dir / chapter
        text = read_text_safe(chapter_path) if chapter_path.exists() else ""
        sequence = extract_citation_sequence(text)
        states.append(
            {
                "chapter": chapter,
                "path": chapter_path,
                "text": text,
                "diagnostics": citation_diagnostics(sequence, text),
            }
        )
    return states


def normalize_workspace_citations(
    workspace_root: Path,
    config: dict[str, Any],
    writing_paths: dict[str, Path],
    registry: dict[str, Any],
    *,
    final_chapter_order,
    now_iso,
    write_json,
    write_text,
    read_text_safe,
    markdown_bullet_lines,
    render_reference_text,
) -> dict[str, Any]:
    chapter_states = workspace_citation_state(workspace_root, config, final_chapter_order=final_chapter_order, read_text_safe=read_text_safe)
    first_appearance: list[int] = []
    seen_ids: set[int] = set()
    for state in chapter_states:
        for num in state["diagnostics"]["sequence"]:
            if num not in seen_ids:
                seen_ids.add(num)
                first_appearance.append(num)

    entries_by_old_id = {int(entry["id"]): dict(entry) for entry in registry.get("entries", [])}
    used_ids = [old_id for old_id in first_appearance if old_id in entries_by_old_id]
    unused_ids = [old_id for old_id in sorted(entries_by_old_id) if old_id not in used_ids]

    id_map: dict[int, int] = {}
    normalized_entries: list[dict[str, Any]] = []
    for old_id in used_ids + unused_ids:
        entry = dict(entries_by_old_id[old_id])
        new_id = len(normalized_entries) + 1
        id_map[old_id] = new_id
        entry["id"] = new_id
        entry["used_by"] = []
        normalized_entries.append(entry)

    rewritten_chapters: list[str] = []
    citation_pattern = re.compile(r"\[(\d+)\]")
    for state in chapter_states:
        updated_text = citation_pattern.sub(lambda match: f"[{id_map.get(int(match.group(1)), int(match.group(1)))}]", state["text"])
        if updated_text != state["text"]:
            write_text(state["path"], updated_text)
            rewritten_chapters.append(state["chapter"])

    normalized_registry = {
        "style": registry.get("style", "numeric"),
        "generated_at": now_iso(),
        "entries": normalized_entries,
    }
    post_states = workspace_citation_state(workspace_root, config, final_chapter_order=final_chapter_order, read_text_safe=read_text_safe)
    for state in post_states:
        for num in sorted(set(state["diagnostics"]["sequence"])):
            entry = next((item for item in normalized_registry["entries"] if item["id"] == num), None)
            if entry is not None:
                entry.setdefault("used_by", []).append(state["chapter"])

    build = config.get("build", {})
    references_path = workspace_root / build.get("input_dir", "polished_v3") / build.get("reference_file", "REFERENCES.md")
    write_json(writing_paths["reference_registry_json"], normalized_registry)
    write_text(references_path, format_references_md(normalized_registry, render_reference_text=render_reference_text))

    report_lines = [
        "# Citation Audit",
        "",
        f"- generated_at: {normalized_registry['generated_at']}",
        f"- numbering_rule: first appearance across thesis",
        f"- rewritten_chapters: {', '.join(rewritten_chapters) if rewritten_chapters else 'none'}",
        "",
        "## First Appearance Order",
        "",
        "- pending",
        "",
        "## Chapter Diagnostics",
        "",
    ]
    seen_report_ids: set[int] = set()
    first_order_report: list[int] = []
    for state in post_states:
        for num in state["diagnostics"]["sequence"]:
            if num not in seen_report_ids:
                seen_report_ids.add(num)
                first_order_report.append(num)
    report_lines[8] = "- " + (", ".join(f"[{num}]" for num in first_order_report) if first_order_report else "none")
    for state in post_states:
        diagnostics = state["diagnostics"]
        report_lines.extend(
            [
                f"### {state['chapter']}",
                "",
                f"- citation_sequence: {', '.join(f'[{num}]' for num in diagnostics['sequence']) if diagnostics['sequence'] else 'none'}",
                f"- first_appearance: {', '.join(f'[{num}]' for num in diagnostics['first_appearance']) if diagnostics['first_appearance'] else 'none'}",
                f"- citation_order_ok: {'yes' if diagnostics['order_ok'] else 'no'}",
                "",
                "#### Order Warnings",
                "",
                *markdown_bullet_lines(diagnostics["order_warnings"]),
                "",
                "#### Reuse Warnings",
                "",
                *markdown_bullet_lines(diagnostics["reuse_warnings"]),
                "",
                "#### Sentence Warnings",
                "",
                *markdown_bullet_lines(diagnostics["sentence_warnings"]),
                "",
            ]
        )
    write_text(writing_paths["citation_audit_md"], "\n".join(report_lines).rstrip() + "\n")
    return {
        "registry": normalized_registry,
        "references_md": references_path,
        "citation_audit_md": writing_paths["citation_audit_md"],
        "rewritten_chapters": rewritten_chapters,
    }
