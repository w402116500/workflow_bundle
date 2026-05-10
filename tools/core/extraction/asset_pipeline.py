from __future__ import annotations

from pathlib import Path
from typing import Any


def build_asset_pipeline(
    project_root: Path,
    workspace_root: Path,
    manifest: dict[str, Any],
    code_pack: dict[str, Any],
    section_inputs: dict[str, Any],
    *,
    build_visual_assets_fn,
    build_derived_diagram_assets_fn,
    build_technology_assets_fn,
    build_role_assets_fn,
    build_api_assets_fn,
    build_database_assets_fn,
    build_traceability_design_table_assets_fn,
    build_blockchain_assets_fn,
    build_test_assets_fn,
    build_code_assets_fn,
    build_code_assets_from_pack_fn,
    empty_assets_fn,
) -> dict[str, Any]:
    blockchain_enabled = bool(section_inputs.get("blockchain_enabled"))
    visual_assets = build_visual_assets_fn(project_root, section_inputs)
    derived_diagram_assets = build_derived_diagram_assets_fn(
        project_root,
        manifest,
        manifest.get("source_paths", {}),
        section_inputs["page_names"],
        section_inputs["api_items"],
        section_inputs["tables"],
        section_inputs["flows"],
        domain_key=section_inputs["domain_key"],
        blockchain_enabled=blockchain_enabled,
    )
    technology_assets = build_technology_assets_fn(project_root, manifest, manifest.get("source_paths", {}))
    role_assets = build_role_assets_fn(project_root, section_inputs["normalized_roles"], section_inputs["domain_key"])
    api_assets = build_api_assets_fn(
        project_root,
        section_inputs["api_items"],
        section_inputs["backend_evidence"],
        section_inputs["backend_api_doc"],
    )
    database_assets = build_database_assets_fn(
        project_root,
        section_inputs["database_file"],
        section_inputs["tables"],
        section_inputs["database_doc"],
    )
    blockchain_assets = (
        build_blockchain_assets_fn(
            project_root,
            section_inputs["blockchain_items"],
            section_inputs["blockchain_evidence"],
            section_inputs["chaincode_doc"],
            str(manifest.get("chain_platform") or "auto"),
        )
        if blockchain_enabled
        else empty_assets_fn()
    )
    chapter4_design_assets = (
        build_traceability_design_table_assets_fn(
            project_root,
            section_inputs["page_names"],
            section_inputs["tables"],
            section_inputs["blockchain_items"],
            function_doc=section_inputs["function_doc"],
            frontend_plan_doc=section_inputs["frontend_plan_doc"],
            backend_plan_doc=section_inputs["backend_plan_doc"],
            database_doc=section_inputs["database_doc"],
            chaincode_doc=section_inputs["chaincode_doc"],
        )
        if section_inputs["domain_key"] == "traceability"
        else {
            "architecture": empty_assets_fn(),
            "blockchain_design": empty_assets_fn(),
        }
    )
    test_assets = build_test_assets_fn(
        project_root,
        section_inputs["doc_texts"],
        section_inputs["demo_evidence"],
        manifest_title=manifest["title"],
        flow_items=section_inputs["flows"],
        domain_key=section_inputs["domain_key"],
        blockchain_enabled=blockchain_enabled,
    )
    code_assets = build_code_assets_fn(
        project_root,
        section_inputs["frontend_dir"],
        section_inputs["backend_dir"],
        section_inputs["chaincode_dir"],
    )
    extracted_code_assets = build_code_assets_from_pack_fn(project_root, workspace_root, code_pack)
    return {
        "visual_assets": visual_assets,
        "derived_diagram_assets": derived_diagram_assets,
        "technology_assets": technology_assets,
        "role_assets": role_assets,
        "api_assets": api_assets,
        "database_assets": database_assets,
        "blockchain_assets": blockchain_assets,
        "chapter4_design_assets": chapter4_design_assets,
        "test_assets": test_assets,
        "code_assets": code_assets,
        "extracted_code_assets": extracted_code_assets,
    }
