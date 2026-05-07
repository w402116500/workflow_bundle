from __future__ import annotations

from pathlib import Path
from typing import Any


def build_sections(
    manifest: dict[str, Any],
    chain_platform: str,
    section_inputs: dict[str, Any],
    asset_pipeline: dict[str, Any],
    *,
    build_section_fn,
    merge_section_assets_fn,
) -> dict[str, dict[str, Any]]:
    blockchain_enabled = bool(section_inputs.get("blockchain_enabled"))
    sections = {
        "project_objective": build_section_fn(
            section_inputs["objective_summary"],
            section_inputs["architecture_evidence"][:4],
            fallback_summary="project objective evidence pending",
        ),
        "architecture": build_section_fn(
            section_inputs["architecture_summary"],
            section_inputs["architecture_evidence"],
            merge_section_assets_fn(
                asset_pipeline["technology_assets"],
                asset_pipeline["visual_assets"]["architecture"],
                asset_pipeline["derived_diagram_assets"]["architecture"],
                asset_pipeline["chapter4_design_assets"]["architecture"],
            ),
            fallback_summary="system architecture evidence pending",
        ),
        "roles_permissions": build_section_fn(
            section_inputs["roles_summary"],
            section_inputs["role_evidence"],
            asset_pipeline["role_assets"],
            fallback_summary="roles and permissions evidence pending",
        ),
        "business_flows": build_section_fn(
            section_inputs["flows"],
            section_inputs["flow_evidence"],
            asset_pipeline["derived_diagram_assets"]["business_flows"],
            fallback_summary="business flow evidence pending",
        ),
        "api_interfaces": build_section_fn(
            section_inputs["api_summary"] or section_inputs["api_items"] or ["no backend api detected"],
            section_inputs["backend_evidence"],
            merge_section_assets_fn(
                asset_pipeline["api_assets"],
                asset_pipeline["extracted_code_assets"]["api_interfaces"],
            ),
            fallback_summary="no backend api detected",
        ),
        "database_design": build_section_fn(
            section_inputs["database_summary"],
            section_inputs["db_evidence"],
            merge_section_assets_fn(
                asset_pipeline["database_assets"],
                asset_pipeline["derived_diagram_assets"]["database_design"],
            ),
            fallback_summary="no database table detected",
        ),
        "deployment_runtime": build_section_fn(
            section_inputs["deployment_summary"] or ["no deployment/runtime evidence detected"],
            section_inputs["deployment_evidence"],
            fallback_summary="no deployment/runtime evidence detected",
        ),
        "demo_test_evidence": build_section_fn(
            section_inputs["demo_summary"] or ["no demo/test evidence detected"],
            section_inputs["demo_evidence"],
            merge_section_assets_fn(
                asset_pipeline["test_assets"],
                asset_pipeline["visual_assets"]["demo_test_evidence"],
                asset_pipeline["extracted_code_assets"]["demo_test_evidence"],
            ),
            fallback_summary="no demo/test evidence detected",
        ),
        "risks_conflicts_missing": build_section_fn(
            manifest.get("missing_inputs", []) or ["no missing input recorded"],
            [],
            fallback_summary="no missing input recorded",
        ),
    }
    if blockchain_enabled:
        sections["blockchain_design"] = build_section_fn(
            section_inputs["blockchain_summary"],
            section_inputs["blockchain_evidence"],
            merge_section_assets_fn(
                asset_pipeline["blockchain_assets"],
                asset_pipeline["code_assets"],
                asset_pipeline["visual_assets"]["blockchain_design"],
                asset_pipeline["chapter4_design_assets"]["blockchain_design"],
            ),
            fallback_summary=f"no {chain_platform} chain module detected",
        )
    return sections


def emit_material_pack(
    output_paths: dict[str, Path],
    project_root: Path,
    manifest: dict[str, Any],
    chain_platform: str,
    doc_texts: list[tuple[Path, str]],
    sections: dict[str, dict[str, Any]],
    *,
    material_pack_schema_version: int,
    make_relative_fn,
    build_material_pack_fn,
    render_material_pack_md_fn,
    render_source_inventory_fn,
    render_missing_items_fn,
    write_json,
    write_text,
) -> dict[str, Any]:
    pack = build_material_pack_fn(
        {
            "schema_version": material_pack_schema_version,
            "title": manifest["title"],
            "project_root": str(project_root),
            "chain_platform": chain_platform,
            "project_capabilities": manifest.get("project_capabilities", {}),
            "detection_confidence": manifest.get("detection_confidence", "unknown"),
            "priority_documents": [make_relative_fn(path, project_root) for path, _ in doc_texts[:8]],
        },
        sections,
    )

    write_json(output_paths["material_pack_json"], pack)
    write_text(output_paths["material_pack_md"], render_material_pack_md_fn(pack))
    write_text(output_paths["source_inventory_md"], render_source_inventory_fn(manifest))
    write_text(output_paths["missing_items_md"], render_missing_items_fn(manifest.get("missing_inputs", [])))
    return {
        "material_pack_json": output_paths["material_pack_json"],
        "material_pack_md": output_paths["material_pack_md"],
    }
