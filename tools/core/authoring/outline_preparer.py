from __future__ import annotations

from pathlib import Path
from typing import Any


def default_chapter_title_map(chapter_blueprint: list[tuple[str, str, str]]) -> dict[str, str]:
    return {filename: title for filename, title, _ in chapter_blueprint}


def project_profile_needs_refresh(
    profile: dict[str, Any],
    *,
    project_profile_schema_version: int,
    chapter_required_subsections_fn,
    chapter_definition_fn,
    chapter_module_implementation_policy_fn,
    chapter_required_assets_fn,
    chapter5_screenshot_requirements_fn,
) -> bool:
    metadata = profile.get("metadata", {})
    if metadata.get("schema_version") != project_profile_schema_version:
        return True
    if "5.1 实现总体说明" in chapter_required_subsections_fn(profile, "05-系统实现.md"):
        return True
    for chapter in {"04-系统设计.md", "05-系统实现.md", "06-系统测试.md"}:
        info = chapter_definition_fn(profile, chapter)
        if "required_assets" not in info or "placeholder_policy" not in info:
            return True
    if "module_implementation_policy" not in chapter_definition_fn(profile, "05-系统实现.md"):
        return True
    chapter5_policy = chapter_module_implementation_policy_fn(profile, "05-系统实现.md")
    if chapter5_policy.get("structure_mode") != "module-subfunctions-with-inline-code":
        return True
    chapter5_required_assets = chapter_required_assets_fn(profile, "05-系统实现.md")
    expected_chapter5_test_screenshots = len(chapter5_screenshot_requirements_fn(profile.get("core_modules", [])))
    current_chapter5_test_screenshots = sum(
        1
        for asset in chapter5_required_assets
        if asset.get("asset_type") == "figures" and asset.get("kind") == "test-screenshot"
    )
    if current_chapter5_test_screenshots != expected_chapter5_test_screenshots:
        return True
    if any(not module.get("subfunctions") for module in profile.get("core_modules", [])):
        return True
    return False


def load_or_build_project_profile(
    manifest: dict[str, Any],
    material_pack: dict[str, Any],
    writing_paths: dict[str, Path],
    *,
    read_json,
    write_json,
    write_text,
    build_project_profile_fn,
    render_project_profile_md_fn,
    project_profile_needs_refresh_fn,
) -> dict[str, Any]:
    profile_json = writing_paths["project_profile_json"]
    if profile_json.exists():
        profile = read_json(profile_json)
        if not project_profile_needs_refresh_fn(profile):
            return profile

    profile = build_project_profile_fn(manifest, material_pack)
    write_json(profile_json, profile)
    write_text(writing_paths["project_profile_md"], render_project_profile_md_fn(profile))
    return profile


def chapter_title_map(
    project_profile: dict[str, Any] | None = None,
    *,
    chapter_blueprint: list[tuple[str, str, str]],
    chapter_title_fn,
) -> dict[str, str]:
    title_map = default_chapter_title_map(chapter_blueprint)
    if not project_profile:
        return title_map
    for filename in title_map:
        profile_title = chapter_title_fn(project_profile, filename, title_map[filename])
        title_map[filename] = profile_title
    return title_map


def final_chapter_order(config: dict[str, Any], *, chapter_blueprint: list[tuple[str, str, str]]) -> list[str]:
    build = config.get("build", {})
    return list(build.get("chapter_order") or [filename for filename, _, _ in chapter_blueprint])


def _render_outline_tree(sections: list[dict[str, Any]], depth: int = 0) -> list[str]:
    lines: list[str] = []
    for section in sections:
        indent = "  " * depth
        lines.append(f"{indent}- {section['title']}")
        lines.extend(_render_outline_tree(section.get("children", []), depth + 1))
    return lines


def _build_outline_tree(flat_outline: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tree: list[dict[str, Any]] = []
    stack: list[dict[str, Any]] = []
    for item in flat_outline:
        depth = max(int(item.get("depth", 1)), 1)
        node = {"title": item["title"], "children": []}
        while len(stack) >= depth:
            stack.pop()
        if stack:
            stack[-1]["children"].append(node)
        else:
            tree.append(node)
        stack.append(node)
    return tree


def build_thesis_outline(
    workspace_root: Path,
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    writing_paths: dict[str, Path],
    *,
    chapter_title_map_fn,
    final_chapter_order_fn,
    initial_queue_entry_fn,
    chapter_structure_source_fn,
    chapter_definition_fn,
    chapter_required_assets_fn,
    chapter_required_subsections_fn,
    flatten_section_outline_fn,
    now_iso_fn,
    writing_order: list[str],
) -> dict[str, Any]:
    titles = chapter_title_map_fn(project_profile)
    chapters: list[dict[str, Any]] = []
    for filename in final_chapter_order_fn(config):
        structure_source = chapter_structure_source_fn(project_profile, filename)
        queue_stub = initial_queue_entry_fn(filename, titles[filename], structure_source, workspace_root, writing_paths, config)
        chapter_info = chapter_definition_fn(project_profile, filename)
        required_assets = chapter_required_assets_fn(project_profile, filename)
        chapters.append(
            {
                "chapter": filename,
                "title": titles[filename],
                "mode": queue_stub["mode"],
                "structure_source": structure_source,
                "required_subsections": chapter_required_subsections_fn(project_profile, filename),
                "required_assets": [asset.get("title", "") for asset in required_assets],
                "section_outline": flatten_section_outline_fn(chapter_info.get("sections", [])),
            }
        )
    return {
        "generated_at": now_iso_fn(),
        "title": manifest.get("title", ""),
        "chain_platform": manifest.get("chain_platform", ""),
        "project_capabilities": manifest.get("project_capabilities", {}),
        "domain_label": project_profile.get("metadata", {}).get("domain_label", ""),
        "source_of_truth": config.get("build", {}).get("input_dir", "polished_v3"),
        "lock_policy": "Review and lock the thesis outline before chapter drafting. If the outline changes, rerun prepare-writing afterwards.",
        "citation_policy": {
            "numbering_rule": "Citations are renumbered by first appearance across the thesis.",
            "reuse_rule": "Prefer one primary use per reference; repeated use is allowed only when necessary and will be reported in citation_audit.md.",
        },
        "chapter_order": final_chapter_order_fn(config),
        "writing_order": list(writing_order),
        "chapters": chapters,
    }


def render_thesis_outline_md(outline: dict[str, Any]) -> str:
    lines = [
        "# Thesis Outline",
        "",
        f"- generated_at: {outline['generated_at']}",
        f"- title: {outline['title']}",
        f"- chain_platform: {outline['chain_platform']}",
        f"- blockchain_enabled: {bool((outline.get('project_capabilities') or {}).get('blockchain'))}",
        f"- domain_label: {outline['domain_label']}",
        f"- source_of_truth: `{outline['source_of_truth']}`",
        "",
        "## Lock Rules",
        "",
        f"- {outline['lock_policy']}",
        f"- {outline['citation_policy']['numbering_rule']}",
        f"- {outline['citation_policy']['reuse_rule']}",
        "",
        "## Directory",
        "",
    ]
    for index, chapter in enumerate(outline["chapters"], start=1):
        lines.append(f"{index}. `{chapter['chapter']}` {chapter['title']}")
        for line in _render_outline_tree(_build_outline_tree(chapter.get("section_outline", []))):
            lines.append(f"   {line}")
    lines.extend(["", "## Chapter Constraints", ""])
    for chapter in outline["chapters"]:
        lines.extend(
            [
                f"### {chapter['chapter']}",
                "",
                f"- mode: {chapter['mode']}",
                f"- structure_source: {chapter['structure_source']}",
                f"- required_subsections: {', '.join(chapter['required_subsections']) or 'none'}",
                f"- required_assets: {', '.join(chapter['required_assets']) or 'none'}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def write_thesis_outline(
    workspace_root: Path,
    config: dict[str, Any],
    manifest: dict[str, Any],
    project_profile: dict[str, Any],
    writing_paths: dict[str, Path],
    *,
    build_thesis_outline_fn,
    render_thesis_outline_md_fn,
    write_json,
    write_text,
) -> dict[str, Path]:
    outline = build_thesis_outline_fn(workspace_root, config, manifest, project_profile, writing_paths)
    write_json(writing_paths["thesis_outline_json"], outline)
    write_text(writing_paths["thesis_outline_md"], render_thesis_outline_md_fn(outline))
    return {
        "thesis_outline_json": writing_paths["thesis_outline_json"],
        "thesis_outline_md": writing_paths["thesis_outline_md"],
    }


def prepare_outline(
    config_path: Path,
    *,
    load_workspace_context,
    writing_output_paths,
    material_output_paths,
    read_json,
    load_or_build_project_profile_fn,
    write_thesis_outline_fn,
) -> dict[str, Path]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    config = ctx["config"]
    manifest = ctx["manifest"]
    writing_paths = writing_output_paths(config, workspace_root)
    material_pack = read_json(material_output_paths(config, workspace_root)["material_pack_json"])
    project_profile = load_or_build_project_profile_fn(manifest, material_pack, writing_paths)
    return write_thesis_outline_fn(workspace_root, config, manifest, project_profile, writing_paths)
