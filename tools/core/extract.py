from __future__ import annotations

from pathlib import Path
from typing import Any

from core.extraction.code_evidence import build_code_evidence_pack
from core.extraction import assets as _extract_assets_mod
from core.extraction import asset_pipeline as _asset_pipeline_mod
from core.extraction import discovery as _extract_discovery_mod
from core.extraction import pack_tail as _pack_tail_mod
from core.extraction import pack_emission as _pack_emission_mod
from core.extraction import semantic_profile_builder as _semantic_profile_builder_mod
from core.extraction import section_inputs as _section_inputs_mod
from core.extraction.specs import (
    GENERAL_ROLE_ALIAS_GROUPS,
    GENERAL_ROLE_PATTERNS,
    IMAGE_EXTENSIONS,
    PRIORITY_DOC_FILENAME_RULES,
    SUPPORTING_DOC_KEYWORDS,
    page_role_candidates,
    role_alias_groups,
    role_patterns,
)
from core.extraction.compatibility_domain_packs import ROLE_DOMAIN_ORDERS
from core.extraction import sources as _extract_sources_mod
from core.extraction import summaries as _extract_summaries_mod
from core.extraction.screenshots import build_visual_assets as _build_visual_assets
from core.shared.project_common import (
    CHAIN_LABELS,
    MATERIAL_PACK_SCHEMA_VERSION,
    load_workspace_context,
    make_relative,
    material_output_paths,
    write_json,
    write_text,
)
from core.shared.semantic_profile import (
    semantic_builtin_domain_pack_warning,
    load_semantic_profile,
    semantic_builtin_domain_packs_enabled,
    semantic_domain,
    semantic_profile_is_configured,
    semantic_profile_review_status,
)

_abs_project_path = _extract_discovery_mod.abs_project_path
_add_evidence = _extract_discovery_mod.add_evidence
_empty_assets = _extract_discovery_mod.empty_assets
_prepend_unique = _extract_discovery_mod.prepend_unique
_find_doc_text = _extract_discovery_mod.find_doc_text
_discover_supporting_docs = lambda project_root, known_paths: _extract_discovery_mod.discover_supporting_docs(
    project_root,
    known_paths,
    SUPPORTING_DOC_KEYWORDS,
)
_clean_doc_line = _extract_discovery_mod.clean_doc_line
_extract_markdown_section_lines = _extract_discovery_mod.extract_markdown_section_lines
_extract_module_outline = _extract_discovery_mod.extract_module_outline
_extract_role_outline = _extract_discovery_mod.extract_role_outline
_extract_interface_doc_routes = _extract_discovery_mod.extract_interface_doc_routes
_extract_chaincode_doc_functions = _extract_discovery_mod.extract_chaincode_doc_functions
_extract_interface_outline = _extract_discovery_mod.extract_interface_outline
_load_doc_texts = lambda project_root, document_paths: _extract_sources_mod.load_doc_texts(
    project_root,
    document_paths,
    priority_doc_filename_rules=PRIORITY_DOC_FILENAME_RULES,
    supporting_doc_keywords=SUPPORTING_DOC_KEYWORDS,
)
_extract_frontend_pages = _extract_sources_mod.extract_frontend_pages
_extract_backend_apis = _extract_sources_mod.extract_backend_apis
_extract_sql_tables = _extract_sources_mod.extract_sql_tables
_extract_solidity_contracts = _extract_sources_mod.extract_solidity_contracts
_extract_fabric_chaincode = _extract_sources_mod.extract_fabric_chaincode
_extract_roles = lambda doc_texts, page_names, project_root, role_patterns=None, page_role_candidates=None: _extract_summaries_mod.extract_roles(
    doc_texts,
    page_names,
    project_root,
    role_patterns=role_patterns or GENERAL_ROLE_PATTERNS,
    page_role_candidates=page_role_candidates or [],
    add_evidence=_add_evidence,
)
_normalize_role_labels = lambda roles, role_evidence, domain_key, role_alias_groups=None: _extract_summaries_mod.normalize_role_labels(
    roles,
    role_evidence,
    domain_key,
    role_alias_groups=role_alias_groups or GENERAL_ROLE_ALIAS_GROUPS,
    role_domain_orders=ROLE_DOMAIN_ORDERS,
)
_extract_business_flows = lambda doc_texts, blockchain_items, api_items, project_root: _extract_summaries_mod.extract_business_flows(
    doc_texts,
    blockchain_items,
    api_items,
    project_root,
    add_evidence=_add_evidence,
)
_extract_deployment = lambda project_root, source_paths, doc_texts, blockchain_enabled=False: _extract_summaries_mod.extract_deployment(
    project_root,
    source_paths,
    doc_texts,
    add_evidence=_add_evidence,
    find_doc_text_fn=_find_doc_text,
    blockchain_enabled=blockchain_enabled,
)
_extract_demo_evidence = lambda project_root, doc_texts: _extract_summaries_mod.extract_demo_evidence(
    project_root,
    doc_texts,
    image_extensions=IMAGE_EXTENSIONS,
    add_evidence=_add_evidence,
    find_doc_text_fn=_find_doc_text,
    priority_doc_filename_rules=PRIORITY_DOC_FILENAME_RULES,
)
_empty_assets = _extract_assets_mod._empty_assets
_prepend_unique = _extract_assets_mod._prepend_unique
_find_doc_text = _extract_assets_mod._find_doc_text
_make_asset = _extract_assets_mod._make_asset
_add_asset = _extract_assets_mod._add_asset
_detect_domain_key = _extract_assets_mod._detect_domain_key
_build_technology_assets = _extract_assets_mod._build_technology_assets
_build_role_assets = _extract_assets_mod._build_role_assets
_build_derived_diagram_assets = _extract_assets_mod._build_derived_diagram_assets
_build_api_assets = _extract_assets_mod._build_api_assets
_build_database_assets = _extract_assets_mod._build_database_assets
_build_traceability_design_table_assets = _extract_assets_mod._build_traceability_design_table_assets
_build_blockchain_assets = _extract_assets_mod._build_blockchain_assets
_build_test_assets = _extract_assets_mod._build_test_assets
_build_code_assets = _extract_assets_mod._build_code_assets
_build_code_assets_from_pack = _extract_assets_mod._build_code_assets_from_pack


def run_extract(config_path: Path) -> dict[str, Any]:
    ctx = load_workspace_context(config_path)
    workspace_root = ctx["workspace_root"]
    config = ctx["config"]
    manifest = ctx["manifest"]
    project_root = Path(manifest["project_root"]).resolve()
    chain_platform = manifest["chain_platform"]
    output_paths = material_output_paths(config, workspace_root)

    source_paths = manifest.get("source_paths", {})
    document_paths = manifest.get("document_paths", {})

    def build_section_inputs_for(code_pack: dict[str, Any], semantic_profile: dict[str, Any]) -> dict[str, Any]:
        return _section_inputs_mod.build_section_inputs(
            project_root,
            manifest,
            source_paths,
            document_paths,
            chain_platform,
            code_pack,
            abs_project_path_fn=_abs_project_path,
            load_doc_texts_fn=_load_doc_texts,
            find_doc_text_fn=_find_doc_text,
            extract_frontend_pages_fn=_extract_frontend_pages,
            extract_backend_apis_fn=_extract_backend_apis,
            prepend_unique_fn=_prepend_unique,
            extract_interface_doc_routes_fn=_extract_interface_doc_routes,
            extract_interface_outline_fn=_extract_interface_outline,
            extract_sql_tables_fn=_extract_sql_tables,
            extract_solidity_contracts_fn=_extract_solidity_contracts,
            extract_fabric_chaincode_fn=_extract_fabric_chaincode,
            extract_chaincode_doc_functions_fn=_extract_chaincode_doc_functions,
            extract_roles_fn=_extract_roles,
            role_patterns_fn=role_patterns,
            page_role_candidates_fn=page_role_candidates,
            extract_business_flows_fn=_extract_business_flows,
            extract_module_outline_fn=_extract_module_outline,
            extract_markdown_section_lines_fn=_extract_markdown_section_lines,
            extract_deployment_fn=_extract_deployment,
            extract_demo_evidence_fn=_extract_demo_evidence,
            chain_labels=CHAIN_LABELS,
            detect_domain_key_fn=_detect_domain_key,
            normalize_role_labels_fn=_normalize_role_labels,
            role_alias_groups_fn=role_alias_groups,
            extract_role_outline_fn=_extract_role_outline,
            clean_doc_line_fn=_clean_doc_line,
            semantic_profile=semantic_profile,
            semantic_profile_configured=semantic_profile_is_configured(semantic_profile),
            builtin_domain_packs_enabled=semantic_builtin_domain_packs_enabled(config, semantic_profile),
            semantic_domain_fn=semantic_domain,
        )

    semantic_profile = load_semantic_profile(config, workspace_root)
    section_inputs = build_section_inputs_for({"entries": []}, semantic_profile)
    semantic_profile_update = _semantic_profile_builder_mod.update_semantic_profile_if_needed(
        config,
        workspace_root,
        manifest,
        section_inputs,
        write_json=write_json,
        write_text=write_text,
    )
    semantic_profile = load_semantic_profile(config, workspace_root)
    semantic_review = semantic_profile_review_status(semantic_profile)
    code_pack = build_code_evidence_pack(ctx, output_paths)
    section_inputs = build_section_inputs_for(code_pack, semantic_profile)

    asset_pipeline = _asset_pipeline_mod.build_asset_pipeline(
        project_root,
        workspace_root,
        manifest,
        code_pack,
        section_inputs,
        build_visual_assets_fn=lambda project_root, section_inputs: _build_visual_assets(
            project_root,
            empty_assets=_empty_assets,
            make_asset=_make_asset,
            add_asset=_add_asset,
            make_relative=make_relative,
            enable_builtin_domain_packs=bool(section_inputs.get("builtin_domain_packs_enabled")),
        ),
        build_derived_diagram_assets_fn=_build_derived_diagram_assets,
        build_technology_assets_fn=_build_technology_assets,
        build_role_assets_fn=_build_role_assets,
        build_api_assets_fn=_build_api_assets,
        build_database_assets_fn=_build_database_assets,
        build_traceability_design_table_assets_fn=_build_traceability_design_table_assets,
        build_blockchain_assets_fn=_build_blockchain_assets,
        build_test_assets_fn=_build_test_assets,
        build_code_assets_fn=_build_code_assets,
        build_code_assets_from_pack_fn=_build_code_assets_from_pack,
        empty_assets_fn=_empty_assets,
    )

    sections = _pack_emission_mod.build_sections(
        manifest,
        chain_platform,
        section_inputs,
        asset_pipeline,
        build_section_fn=_pack_tail_mod.build_section,
        merge_section_assets_fn=_pack_tail_mod.merge_section_assets,
    )
    result = _pack_emission_mod.emit_material_pack(
        output_paths,
        project_root,
        manifest,
        chain_platform,
        section_inputs["doc_texts"],
        sections,
        material_pack_schema_version=MATERIAL_PACK_SCHEMA_VERSION,
        make_relative_fn=make_relative,
        build_material_pack_fn=_pack_tail_mod.build_material_pack,
        render_material_pack_md_fn=_pack_tail_mod.render_material_pack_md,
        render_source_inventory_fn=_pack_tail_mod.render_source_inventory,
        render_missing_items_fn=_pack_tail_mod.render_missing_items,
        write_json=write_json,
        write_text=write_text,
    )
    result["semantic_profile_json"] = str(semantic_profile_update.get("semantic_profile_json") or "")
    result["semantic_profile_md"] = str(semantic_profile_update.get("semantic_profile_md") or "")
    result["semantic_profile_changed"] = bool(semantic_profile_update.get("changed"))
    result["semantic_profile_review_required"] = bool(semantic_review.get("review_required"))
    result["semantic_profile_review_status"] = semantic_review
    builtin_warning = semantic_builtin_domain_pack_warning(config, semantic_profile)
    if builtin_warning:
        result["semantic_profile_compatibility_warning"] = builtin_warning
    return result
