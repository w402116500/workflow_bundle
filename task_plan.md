# Task Plan: workflow_bundle workflow generalization implementation

## Goal
Maintain the completed generalized `workflow_bundle` mainline and complete the next repair goal: isolate workflow core from workspace/project semantics. The final target is that bundle core owns only process orchestration, schemas, loaders, validation, and neutral fallbacks, while each workspace owns its business/domain semantics for figures, writing, evidence, screenshots, literature routing, and chapter contracts.

## Current Phase
Workflow/workspace semantic isolation implementation

## Current Follow-up
- [x] Confirm generalized figure planning/docs are aligned with the live AI-first figure mainline and the retained deterministic ER/PlantUML policy
- [x] Confirm reference-library reader and selftest baseline are available before code implementation
- [x] Remove the strongest blockchain-first defaults from manifest/workspace generation and intake inference
- [x] Revalidate CLI/version/reference-library/selftest after Batch 1
- [x] Validate a normal web-system path can be represented without chain-first assumptions
- [x] Continue Batch 3 domain/module/chapter-contract generalization beyond the third neutral-system slice
- [x] Validate the widened ordinary-system module/chapter contract against a second non-blockchain fixture family
- [x] Validate the widened ordinary-system module/chapter contract against a third non-blockchain fixture family
- [x] Validate the widened ordinary-system module/chapter contract against a fourth non-blockchain fixture family
- [x] Validate the widened ordinary-system module/chapter contract against a fifth non-blockchain fixture family
- [x] Validate the widened ordinary-system module/chapter contract against a sixth non-blockchain fixture family
- [x] Validate the widened ordinary-system module/chapter contract against a seventh non-blockchain fixture family
- [x] Publish an ordinary-system coverage matrix and machine-readable selftest coverage summary for the widened `general_system` contract
- [x] Surface the ordinary-system coverage summary in the workflow-facing `tools/cli.py selftest` output
- [x] Add a lightweight `selftest --summary` diagnostic path for the widened ordinary-system coverage contract
- [x] Publish a workflow-facing applicability/boundary note for the widened `general_system` contract
- [x] Continue Batch 4 reference-library-backed figure mainline integration beyond the stable-template input sidecar slice
- [x] Land Batch 5 explicit review-state runtime slice and validate it end to end
- [x] Start Batch 6 generalized-mainline wrap-up and broader regression protection
- [x] Validate the generalized mainline against a second real GitHub ordinary-system project and close the domain/stub refresh regressions it exposed
- [x] Fully retire the old builtin deterministic figure renderers from the default mainline and switch stable/candidate builtins onto reference-instantiated source rendering
- [x] Tighten `reference-source` visual fidelity on a third real GitHub ordinary-system acceptance by aligning output canvas and post-render normalization with archived reference PNGs
  - [x] Switch builtin use-case, architecture, ER, flowchart, sequence, and function-structure figures to `renderer=reference-source`
  - [x] Replace the default drawio instantiated-source execution path with direct local source-driven PNG rendering
  - [x] Re-run two real GitHub ordinary-system acceptance workspaces through `prepare-figures -> release-verify` on the repaired mainline
  - [x] Differentiate ordinary-system flowchart template semantics for `4.3 / 4.4 / 4.5` so the three generated drawio-native Chapter 4 process figures no longer collapse to one generic order-flow shape
- [x] Promote ordinary-system `3.1` from the thin basic use-case fallback to the role-aware complex candidate template path with auxiliary use cases and `include/extend` relations
- [x] Retire drawio-family deterministic mainline execution and require `prepare-ai-figures` for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
- [x] Formalize the AI figure prompt/reference-image contract so drawio-family AI diagrams stay generic, white-background black-text, and project-semantics driven
- [x] Complete a current-mainline old-project leakage audit and remove live ordinary-system leaks from intake defaults, writing packets, material packs, AI prompts, DOCX fallbacks, and traceability template wording
- [x] Promote the previous ordinary-system pending edge families into fixture-backed regression coverage: analytics-heavy, cross-department approval, and non-campus public-service
- [x] Validate the current workflow against a fresh real GitHub split-layout ordinary-system project and close the intake/source-path plus AI recovery defects it exposed
- [x] Review and repair the latest real-workspace `4.1 / 4.2 / 5.1` figure quality issues with semantic AI prompts and frontend-API E-R fallback
- [x] Fix the follow-up AI prompt overfit audit so dormitory-specific labels and library-domain forbidden terms are domain-aware rather than global defaults
- [x] Clean current-facing AI figure terminology so active docs and runtime blockers consistently describe drawio-family diagrams as AI mainline assets
- [x] Fix the review-found SQL E-R parser regressions and AI domain substring false positive
- [x] Define the workspace-owned semantic profile contract and loading order
- [x] Move AI figure and deterministic E-R business semantics behind workspace semantic lookup with builtin packs disabled by default
- [x] Move formal writing semantics and chapter module selection behind workspace semantic profile input with neutral fallback
- [x] Gate screenshot/code-evidence legacy domain-pack remnants behind explicit workspace/profile switches
- [x] Add isolation regression tests that prove ordinary projects do not inherit unrelated health/traceability domain semantics
- [x] Synchronize current-facing workflow docs for semantic profile ownership
- [x] Validate the generalized mainline against a complete RuoYi-style real GitHub project and identify Quartz SQL pollution in intake/extract outputs
- [x] Implement shared technical SQL filtering and RuoYi-like regression coverage
- [x] Run full selftest and real RuoYi intake recheck after the Quartz SQL repair
- [x] Record final validation evidence for the Quartz SQL repair

## Phases

### Phase 26: Workflow/Workspace Isolation Contract
- [x] Define the target isolation boundary: core workflow, workspace profile, fixture/example profile pack, and migration compatibility.
- [x] Add a workspace semantic profile schema covering `domain`, `entities`, `fields`, `relationships`, `roles`, `modules`, `figures`, `writing`, `literature`, `screenshots`, and `forbidden_terms`.
- [x] Define resolver precedence: explicit workspace semantic profile -> existing `project_profile` fields -> extracted evidence -> neutral fallback.
- [x] Define conflict behavior: generated or ambiguous workspace semantics degrade to `project_profile_pending_review` instead of silently becoming final truth.
- [x] Record the contract in current-facing workflow docs before broad code migration.
- **Status:** complete for the current implemented review-gate slice; physical legacy-pack extraction remains a follow-up.

### Phase 27: Figure Semantic Isolation
- [x] Replace global AI figure domain/resource/function label tables with a semantic resolver fed by workspace profile and extracted evidence.
- [x] Move remaining library, commerce, dormitory, repair, reservation, exam/question, and approval-like figure compatibility semantics out of core figure flow files into explicit compatibility packs.
- [x] Migrate the ordinary-system figure compatibility packs into fixture/example semantic profiles instead of relying on builtin compatibility data.
- [x] Replace global E-R exact labels, token labels, frontend API aliases, preferred resources, fallback columns, and relationship labels with workspace-aware semantic lookup.
- [x] Keep default figure/E-R runtime fallback neutral by requiring semantic profile data or explicit builtin compatibility gates for project-family labels.
- [x] Add tests for profile-owned AI/E-R/code-evidence semantics, missing-profile neutral behavior, and wrong-domain leakage prevention.
- **Status:** complete for the current isolation slice; ordinary-system figure semantics are now covered by fixture/example semantic profiles instead of builtin default data.

### Phase 28: Formal Writing Semantic Isolation
- [x] Move `derive_domain_profile` behavior from hardcoded domain detection to explicit workspace profile plus neutral fallback.
- [x] Move ordinary-system module definitions for new workspaces into generated workspace profile content.
- [x] Move health-record/traceability chapter module definitions, required asset contracts, default core flows, and Chapter 5 screenshot requirements into an explicit compatibility profile pack module.
- [x] Move remaining legacy chapter-profile domain tokens, role aliases, and screenshot ranking hints into explicit compatibility-pack data.
- [x] Move chapter-profile compatibility hint activation to workspace/profile-driven config instead of behavior-preserving static imports.
- [x] Move legacy health-record/traceability role responsibility matrices into explicit compatibility-domain packs.
- [x] Split legacy health-record/traceability role patterns and alias groups out of generic extraction specs into compatibility-domain packs.
- [x] Gate legacy role patterns, page-role candidates, and alias groups behind workspace/profile-driven compatibility activation instead of always-combined generic tables.
- [x] Move custom workspace chapter module selection into semantic profile input with general-system asset-contract fallback.
- [x] Gate health/traceability literature query themes behind explicit builtin-domain-pack selection and profile evidence.
- [x] Add deeper tests proving formal chapter packets and role matrices do not inherit health, traceability, library, dormitory, exam, or repair semantics unless configured or evidenced.
- **Status:** complete for the current isolation slice; formal artifacts, chapter packets, role matrices, and AI prompt manifests are protected by explicit-profile/no-profile regressions plus artifact grep.

### Phase 29: Evidence, Screenshot, And Domain-Pack Isolation
- [x] Gate Chapter 5 legacy health/traceability screenshot profile rules behind explicit builtin-domain-pack selection.
- [x] Gate code-evidence health-record and traceability module specs behind explicit builtin-domain-pack or workspace semantic profile selection.
- [x] Move traceability design-table and security-risk specs out of generic extraction specs into an explicit compatibility-domain pack module.
- [x] Move Chapter 5 legacy screenshot filename registry out of generic figure staging into an explicit screenshot compatibility pack module.
- [x] Move health-record/traceability use-case, sequence, and architecture figure payloads out of generic figure payload builder into an explicit compatibility payload module.
- [x] Move health-record/traceability chapter module, asset, core-flow, and Chapter 5 screenshot requirement packs out of generic chapter-profile logic.
- [x] Move health-record/traceability role responsibility matrices out of generic extraction assets/summaries into an explicit compatibility-domain pack module.
- [x] Move health-record/traceability role patterns and alias groups out of generic extraction specs into explicit compatibility-domain pack data.
- [x] Gate health-record/traceability role patterns, page-role candidates, and alias groups behind explicit semantic profile or builtin compatibility activation.
- [x] Ensure no implicit title-only detection can activate a legacy domain pack without workspace capability/profile confirmation.
- [x] Preserve compatibility only for explicitly configured historical workspaces, with visible warnings when legacy packs are used.
- **Status:** complete for runtime gating plus extraction, screenshot, figure-payload, chapter-profile, role-responsibility, role-alias splits, role-alias activation gating, chapter-profile hint activation gating, and downstream artifact/packet regressions.

### Phase 30: Workspace Generation And Migration
- [x] During `extract`, emit a workspace-local semantic profile draft from extracted SQL/API/code/docs evidence when no effective profile exists.
- [x] Mark generated semantic profiles as `pending_review` until the user or workflow reviewer accepts them.
- [x] Update workspace templates to show semantic profile configuration without making ordinary users hand-write large configs.
- [x] Migrate bundled fixtures to carry explicit semantic profiles, so selftest still covers library, dormitory, repair, reservation, analytics, approval, public-service, exam, health-record, and traceability cases without global defaults.
- [x] Add compatibility notes for existing workspaces generated before semantic-profile isolation.
- **Status:** complete for bundled ordinary fixtures, traceability fixture, and exam/health-record example profiles.

### Phase 31: Isolation Regression Matrix
- [x] Add a no-profile ordinary-system regression proving the workflow stays neutral and does not inject old project domains.
- [x] Add explicit-profile regressions proving configured semantics drive AI prompts, E-R labels, chapter modules, and code-evidence modules.
- [x] Add conflict regressions such as medical title without blockchain capability, `embedded` not matching dormitory bed, and `question` not always meaning exam question.
- [x] Add artifact-grep regressions over generated prompt manifests, material packs, chapter packets, thesis outline, figure map, and release summaries.
- [x] Run full `python3 tools/cli.py selftest` after the final isolation patch set.
- **Status:** complete for the current isolation regression matrix.

### Phase 32: Docs, Versioning, And Release Close-out
- [x] Update `workflow/README.md`, `WORKSPACE_SPEC.md`, `WORKFLOW_CONFIG_EXAMPLE.md`, `WORKSPACE_CONFIG_FIELD_REFERENCE.md`, `AI_FIGURE_CONTRACT.md`, and command map docs.
- [x] Update `docs/workflow_generalization_strategy/` with the new isolation architecture and a migration checklist.
- [x] Update `docs/repo_orientation/` so maintainers know semantic packs are workspace/profile data, not core logic.
- [x] Update `CHANGELOG.md`, `docs/workflow_optimization_log.md`, `findings.md`, and `progress.md`.
- [x] Commit in subsystem-sized batches after green validation, following existing version-management rules.
- **Status:** complete for the current semantic-isolation implementation batch.

### Phase 33: RuoYi/Quartz SQL Regression Hardening
- [x] Reproduce the real-project weakness: Quartz scheduler SQL can be selected ahead of the business schema and leak `QRTZ_*` DDL into extracted business evidence.
- [x] Add a shared technical SQL filter for `QRTZ_*`, `hibernate_sequence`, and `flyway_schema_history`.
- [x] Route intake database selection, SQL table extraction, semantic profile drafting, E-R parsing, AI resource collection, and business-flow extraction through the shared filtering boundary.
- [x] Add a RuoYi-like selftest fixture that protects business SQL selection and Quartz filtering.
- [x] Validate with py_compile, selftest, and a real RuoYi intake recheck.
- **Status:** complete for the current Quartz SQL hardening batch.

### Generalization Batch 0: Baseline & Guards
- [x] Read current implementation docs and confirm the generalized execution order
- [x] Verify `tools/cli.py version` and `tools/cli.py reference-library --summary`
- [x] Verify `tools/cli.py selftest` on the current baseline
- **Status:** complete

### Generalization Batch 1: Default Profile & Config Truth
- [x] Replace blockchain-default manifest/workspace profile values with neutral system-project defaults
- [x] Reduce chain-platform centrality in generated keywords / scaffold defaults / intake reporting
- [x] Keep blockchain capabilities supported, but no longer treated as the default thesis project shape
- **Status:** complete

### Generalization Batch 2: Intake & Extract Schema
- [x] Remove blockchain-specific missing-input assumptions from intake/extract
- [x] Reframe extraction toward neutral frontend/backend/database/test/deployment evidence packs
- [x] Validate a normal web-system path can be represented without chain-first assumptions
- **Status:** complete

### Generalization Batch 3: Project Profile / Module Detection / Chapter Contracts
- [x] Generalize project-profile derivation and module detection
- [x] Rework the first Chapter 2-6 neutral-system contract slice around ordinary system modules/capabilities
- [x] Ensure the first outline/scaffold/profile path no longer defaults to blockchain-oriented structure
- [x] Align scaffold literature-plan generation and ordinary-system Chapter 6 extracted test assets with the neutral-system contracts
- [x] Align ordinary-system role detection and code-evidence domain/module fallback with the neutral-system chapter profile
- [x] Continue refining module detection and chapter contracts for wider ordinary-system coverage
- **Status:** complete

### Generalization Batch 4: Figure Mainline Integration
- [x] Remove traceability-flavored builtin flowchart filenames from ordinary-system `prepare-figures`
- [x] Integrate stable `drawio` figure references for function structure / architecture / flowchart
- [x] Integrate stable `dbdia-er` and `PlantUML` references for ER / sequence
- [x] Emit stable reference-template input sidecars from `prepare-figures`
- [x] Implement the first stable reference-library source instantiation slice for builtin `drawio` / `dbdia-er` figures
- [x] Continue reference-library source instantiation toward full stable mainline coverage, including wiring `PlantUML` sequence into the default builtin path
- [x] Keep use-case candidate templates explicitly out of the default mainline until a later promotion decision
- [x] Retire drawio-family deterministic generation from the default mainline and move `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` to required AI generation
- [x] Keep deterministic generation only for `4.2` (`dbdia-er`) and `4.6` (`PlantUML`)
- **Status:** complete

### Generalization Batch 5: Manual Approval State Formalization
- [x] Add a dedicated `review_state.json` workflow-state source of truth
- [x] Surface pending review state in runtime snapshot / resume / handoff
- [x] Gate phase guidance on explicit pending review state
- [x] Expand the first auto-request hooks into `scaffold` / `prepare-outline` / `prepare-writing` / `release-verify`
- [x] Expand auto-request hooks into `prepare-figures` and `finalize-chapter --status polished`
- [x] Close the review-state lifecycle with:
  - `finalize-chapter --status reviewed` auto-clearing the matching chapter review gate
  - `release-build` / `release-verify` preserving pending figure/chapter review gates instead of silently overriding them
  - `release-verify` only requesting `final_delivery_pending_review` after earlier review gates are cleared
- **Status:** complete

### Generalization Batch 6: Fixture & Selftest Wrap-up
- [x] Add non-blockchain generalized fixture coverage
- [x] Extend selftest to protect the generalized mainline
- [x] Close implementation with updated docs and validation evidence
- **Status:** complete

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints and requirements
- [x] Document findings in findings.md
- **Status:** complete

### Phase 2: Issue Inventory & Reproduction
- [x] Audit official CLI, wrappers, and core workflow modules
- [x] Reproduce current repo-level workflow failures
- [x] Distinguish confirmed defects from suspected risks
- **Status:** complete

### Phase 3: High-Confidence Fixes
- [x] Fix confirmed wrapper/entrypoint defects
- [x] Fix confirmed direct-run/import defects in workflow utilities
- [x] Record repo-level changes in bundle docs/logs
- **Status:** complete

### Phase 4: Validation & Remaining Issue Sweep
- [x] Re-run critical workflow validation commands
- [x] Check for additional repo-level workflow defects beyond the two confirmed issues
- [x] Update findings/progress with validated results
- **Status:** complete

### Phase 5: Delivery & Maintenance Guidance
- [x] Publish repo-level orientation and maintenance guidance
- [x] Summarize fixed issues, remaining risks, and next recommended actions
- [x] Deliver results to user
- **Status:** complete

### Phase 6: Deep Maintenance - `extract.py`
- [x] Identify low-risk internal cleanup targets in `tools/core/extract.py`
- [x] Apply the first small behavior-preserving helper extraction
- [x] Re-run minimal validation after the first batch
- [x] Continue small-batch cleanup or stop based on maintenance value
- **Status:** complete

### Phase 7: Deep Maintenance - `writing.py`
- [x] Identify low-risk internal cleanup targets in `tools/core/writing.py`
- [x] Apply the first small behavior-preserving helper extraction
- [x] Re-run minimal validation after the first batch
- [x] Continue small-batch cleanup or stop based on maintenance value
- **Status:** complete

### Phase 8: Legacy Residue Audit
- [x] Audit core workflow files for reusable template logic vs project-specific residue
- [x] Distinguish keep-in-core, keep-but-extract, and should-remove categories
- [x] Publish a persistent audit note under `docs/repo_orientation/`
- [x] Update planning artifacts with the audit result and recommended cleanup order
- **Status:** complete

### Phase 9: Legacy Residue Cleanup - `extract.py`
- [x] Remove the strongest health-record evidence constants from core test-table generation
- [x] Revalidate `tools/core/extract.py` after the first cleanup batch
- [x] Continue removing screenshot-contract and residual evidence coupling from `extract.py`
- [x] Stop or move to `page_screenshot_assets.py` based on maintenance value
- **Status:** complete

### Phase 20: Screenshot Profile Extraction
- [x] Recut the screenshot residual path out of the old Phase 9 leftovers into an explicit follow-up batch
- [x] Add a dedicated screenshot-profile data layer for canonical health-record stems and legacy compatibility rules
- [x] Keep `page_screenshot_assets.py` as the canonical Chapter 5 filename/section resolver layer
- [x] Thin `extract_screenshots.py` into a profile interpreter + resolver caller while preserving current screenshot output contracts
- [x] Revalidate syntax, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 21: Writing Traceability De-bias
- [x] Recut the remaining writing-side residue out of the old Phase 9 leftovers into an explicit follow-up batch
- [x] Audit `CHAPTER_THEME_MAP`, literature-query routing, and Chapter 1 prompt framing for remaining generic-default traceability bias
- [x] Keep explicit traceability behavior only when the detected project domain is actually `traceability`
- [x] Revalidate syntax, selftest, and diff hygiene after the de-bias batch
- **Status:** complete

### Phase 22: Extract Core Boundary Cleanup
- [x] Recut the scattered “next maintenance targets” into one formal extract-focused follow-up batch
- [x] Add a dedicated helper module for `extract.py` discovery/doc-parsing/synthesis primitives
- [x] Keep `tools/core/extract.py` as the stable orchestrator/export surface while moving only low-risk helper clusters out
- [x] Preserve `material_pack.json`, output paths, and downstream consumer behavior with no contract changes
- [x] Revalidate syntax, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 23: Figure Assets Boundary Cleanup
- [x] Recut the remaining `figure_assets.py` helper follow-up into one formal close-out batch
- [x] Move the remaining resolved-entry/runtime/output-adoption helper cluster into `tools/core/figure_assets_orchestration.py`
- [x] Keep `tools/core/figure_assets.py` as the stable orchestrator/export surface without changing `figure_map`, CLI behavior, or runtime policy
- [x] Revalidate syntax, selftest, bundle sync, and diff hygiene after the close-out
- **Status:** complete

### Phase 24: Repository Structure Reorganization Blueprint
- [x] Recut the current “continue splitting files” momentum into an explicit repo-structure reorganization phase
- [x] Publish a target package layout and migration rules for `tools/core/` and `workflow/`
- [x] Add minimal package scaffolding for the target layered `tools/core/` layout without breaking current imports
- [x] Revalidate planning/log synchronization, syntax safety, and diff hygiene after the first scaffold batch
- [x] Migrate document-format helpers into `core.docformat.*` with flat compat shims
- [x] Migrate extraction-side helper families into `core.extraction.*` with flat compat shims
- [x] Migrate writing-side helper families into `core.authoring.*` with flat compat shims
- [x] Migrate figure AI/reference/page-screenshot helper families into `core.figures.*` with flat compat shims
- [x] Migrate citation verification into `core.validation.citation_links` with flat compat shim + direct-run compatibility preserved
- [x] Revalidate full selftest / bundle sync after the transition-package batch
- [x] Retire the first helper-only flat shim batch from `tools/core/` root after import/doc cleanup
- [x] Revalidate full selftest / bundle sync after the first shim retirement batch
- [x] Retire the second helper-only flat shim batch from `tools/core/` root after fallback-script/doc cleanup
- [x] Revalidate full selftest / bundle sync after the second shim retirement batch
- [x] Retire the third helper-only figures shim batch from `tools/core/` root after import/doc cleanup
- [x] Revalidate full selftest / bundle sync after the third shim retirement batch
- [x] Retire the fourth helper-only docx shim batch from `tools/core/` root after import/doc cleanup
- [x] Revalidate full selftest / bundle sync after the fourth shim retirement batch
- [x] Retire the fifth helper-only shared/runtime shim batch from `tools/core/` root while keeping `project_common.py`
- [x] Revalidate full selftest / bundle sync after the fifth shim retirement batch
- [x] Classify the remaining root-level files into long-term official entrypoints vs transitional facades
- [x] Record the follow-up rule: keep the 11 official entrypoints stable first, decide the remaining transitional facade later, then prioritize historical-doc noise cleanup before any new monolith splits
- [x] Re-evaluate the 2 transitional facades and narrow the true architectural transitional set to `page_screenshot_assets.py`
- [x] Close the phase formally in planning/log artifacts and record the final root-level entrypoint policy
- **Status:** complete

### Phase 25: `workspace_checks.py` Execution-Layer Cleanup
- [x] Recut the post-Phase-24 follow-up into a small blueprint wording cleanup plus one bounded `workspace_checks.py` split
- [x] Add `tools/core/runtime/workspace_checks_execution.py` for report-input gathering and execution-layer orchestration
- [x] Keep `tools/core/workspace_checks.py` as the stable official entrypoint / façade
- [x] Refresh repo-orientation and maintenance-state docs to match the new `workspace_checks` helper boundary
- [x] Revalidate syntax, selftest, bundle sync, and diff hygiene after the split
- **Status:** complete

### Phase 10: Document Format Profile Externalization
- [x] Audit current Python/PowerShell document-format profile duplication
- [x] Extract Python-side built-in profile data into a shared repository config file
- [x] Move PowerShell-side profile defaults onto the same shared data source
- [x] Update docs/logs and revalidate the document-format path
- [x] Split one school-specific profile into an external profile pack
- [x] Decide whether to keep `legacy` inline or move all profiles into packs
- **Status:** complete

### Phase 11: Build Final DOCX Structural Cleanup
- [x] Audit repeated document-format access patterns in `tools/core/build_final_thesis_docx.py`
- [x] Extract low-risk document-format accessor helpers
- [x] Revalidate syntax and selftest after the first cleanup batch
- [x] Continue small-batch cleanup or stop based on maintenance value
- **Status:** complete

### Phase 12: Figure Assets Structural Cleanup
- [x] Audit cohesive renderer/payload/runtime clusters in `tools/core/figure_assets.py`
- [x] Extract the first low-risk cluster with no intended behavior change
- [x] Revalidate syntax and selftest after the first batch
- [x] Extract the generic fallback E-R spec generation cluster into `figure_assets_specs.py`
- [x] Revalidate syntax and selftest after the generic E-R extraction batch
- [x] Remove Mermaid input and remote Kroki rendering from the formal figure pipeline
- [x] Extract local renderer/runtime logic into `figure_assets_renderers.py`
- [x] Revalidate `check_bundle_sync.sh`, `selftest`, and diff hygiene after Mermaid removal
- **Status:** complete

### Phase 13: Writing Structural Cleanup
- [x] Audit `tools/core/writing.py` remaining large responsibility clusters and call sites
- [x] Extract packet/brief/start rendering and queue/transition helpers into dedicated modules
- [x] Extract citation/style/finalize diagnostics into a dedicated module
- [x] Keep `core.writing` as the stable orchestrator/export surface
- [x] Revalidate syntax and selftest after the split
- [x] Continue low-risk traceability de-bias cleanup in query/theme routing
- **Status:** complete

### Phase 14: Document Format Cross-Platform Cleanup
- [x] Audit `document_format` Python façade, PowerShell profile loader, and current selftest/template call paths
- [x] Extract shared profile-loading logic into a dedicated module
- [x] Extract numbering/caption/reference normalization rules into a dedicated module
- [x] Keep `core.document_format` as the stable façade/export surface
- [x] Align PowerShell profile resolution structure with the Python-side shared boundary
- [x] Revalidate syntax, bundle sync, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 15: Extract Screenshot And Image Asset Cleanup
- [x] Audit `extract.py` screenshot/image asset boundaries and existing selftest coverage
- [x] Extract screenshot/image asset profiling and visual asset generation into a dedicated module
- [x] Keep `core.extract` as the stable orchestrator/export surface
- [x] Continue low-risk cleanup of `workspace_filename` / `selection_group` / test-screenshot residual logic along the extracted path
- [x] Revalidate syntax, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 16: Extract Non-Screenshot Asset Builder Cleanup
- [x] Audit `extract.py` remaining non-screenshot asset builder chain and helper boundaries
- [x] Add `tools/core/extract_assets.py` and move non-screenshot asset schema/builders into it
- [x] Keep `core.extract` as the stable orchestrator/export surface while switching live builder paths to the extracted module
- [x] Preserve material-pack tail assembly in `extract.py`
- [x] Revalidate syntax, import surface, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 17: Chapter 5 Screenshot Contract Cleanup
- [x] Audit `page_screenshot_assets.py`, `extract_screenshots.py`, packet staging, and Chapter 5 selftest assertions
- [x] Replace the parallel selection-group/section maps with a canonical registry-driven Chapter 5 screenshot contract
- [x] Add a unified resolver that reports canonical vs fallback naming sources
- [x] Route `extract_screenshots.py` through the canonical resolver instead of local filename derivation
- [x] Extend selftest to assert canonical/fallback diagnostic fields and forbid slug fallback on the required Chapter 5 screenshot path
- [x] Revalidate syntax, selftest, and diff hygiene after the cleanup
- **Status:** complete

### Phase 18: Extract Pack Tail Cleanup
- [x] Audit the remaining pack-tail / render-tail responsibilities in `tools/core/extract.py`
- [x] Add `tools/core/extract_pack_tail.py` for section assembly, asset-bucket merging, validation, and markdown rendering
- [x] Keep `core.extract` as the stable orchestrator/export surface while switching live pack-tail paths to the extracted module
- [x] Preserve the existing `material_pack.json` top-level contract and section key set
- [x] Extend selftest to assert fixture material-pack markdown outputs and ordered section keys
- [x] Revalidate syntax, selftest, and diff hygiene after the split
- **Status:** complete

### Phase 19: Repository-wide Documentation Convergence
- [x] Update planning artifacts and formal change logs to reflect the latest repair and refactor phases
- [x] Refresh current-facing README/workflow/tool docs to match current command behavior and module boundaries
- [x] Refresh repo-orientation docs and add historical snapshot notices without rewriting historical release narratives
- [x] Revalidate command/docs consistency, selftest, bundle sync, and diff hygiene after the documentation sweep
- **Status:** complete

## Key Questions
1. Beyond the fixed wrapper/direct-run issues already handled, are there still other repo-level workflow entrypoint defects in the standalone bundle checkout?
2. Which issues are true workflow breakages versus maintainability risks that should be scheduled but not treated as immediate blockers?
3. What minimum validation set should remain mandatory after future workflow changes?

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Use file-based planning in repo root | The user explicitly invoked `planning-with-files`, and this task spans many tool calls plus ongoing remediation work. |
| Treat repo-level bundle issues separately from thesis workspace issues | The current cwd is the public `workflow_bundle` repo, so fixes should target bundle entrypoints and maintenance surfaces first. |
| Fix only confirmed defects first | The user asked to repair current workflow issues; confirmed breakages should be cleared before broader refactors. |
| Record repo orientation in `docs/repo_orientation/` | The user asked for a dedicated directory, and repo-level orientation should persist in the repository rather than in chat only. |
| Keep standalone checkout behavior safe by default | This checkout has no parent repo mirror, so wrappers that assume a parent repo should degrade safely instead of writing outside the bundle. |

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| `bash workflow/scripts/selftest.sh` resolved `/home/ub/myproject/tools/cli.py` instead of bundle-local `tools/cli.py` | 1 | Fixed wrapper root from `../../..` to `../..`. |
| `python3 tools/core/verify_citation_links.py --help` failed due to missing `core` import path | 1 | Injected `tools/` into `sys.path` before imports. |
| `python3 tools/postprocess_word_format.py --help` failed on non-Windows hosts because the compat launcher imported Windows-only dependencies eagerly | 1 | Changed the compat launcher to delegate to `tools/cli.py postprocess`. |
| `bash workflow/scripts/sync_root_compat.sh` would attempt parent-root writes in standalone checkout | 1 | Added a standalone-checkout early exit with an info message. |
| `python3 tools/cli.py example generate-diagrams` and compat example launchers failed with stack traces because the public bundle excludes `tools/examples/health_record/` | 1 | Changed official and compat entrypoints to return a clear “example assets unavailable in this checkout” message. |
| `build_release_docx.sh`, `compare_versions.sh`, `postprocess_release.sh`, and `postprocess_release_linux.sh` treated `--help` as real execution input | 1 | Added explicit help short-circuit behavior so wrapper help no longer requires an active workspace or real build output. |
| `workflow/scripts/postprocess_release.ps1 --help` still failed under PowerShell due to early `chcp`/launcher assumptions and string indexing of the launcher command | 1 | Moved help handling before console setup, added `python3` fallback, and changed launcher resolution to a plain string call. |
| `python3 tools/cli.py selftest` currently fails in the latest takeover recheck because bundled fixture `smoke-intake` times out inside `tools/core/figure_assets.py` while posting Mermaid text to `https://kroki.io/mermaid/png` | 1 | Fixed by moving the built-in flowchart figures off remote Kroki Mermaid rendering onto local Graphviz WASM rendering; `python3 tools/cli.py selftest` is green again in the latest recheck. |

## Notes
- Keep external or memory-derived context out of `task_plan.md`; only store trusted planning state here.
- Re-run `check_bundle_sync.sh` and `selftest` after workflow-facing fixes.
- If a new confirmed repo-level workflow defect is found, add it to `findings.md` and update this plan before patching.
- The latest takeover recheck on 2026-05-04 found that an earlier selftest/interrupted smoke-intake path could leave `workflow/configs/active_workspace.json` pointing at a `/tmp/workflow_bundle_selftest_*` fixture workspace; this has now been mitigated by isolating the selftest active-workspace pointer from the global pointer path.
- Phase 16 now treats the remaining `extract.py` builder bulk as complete: the non-screenshot asset schema/builders have been moved into `tools/core/extract_assets.py`, and future extract follow-up work should focus on pack-tail cleanup or `page_screenshot_assets.py`, not on the old mixed builder bulk.
- Phase 17 now treats Chapter 5 page-screenshot naming as a dedicated contract surface: canonical `workspace_filename` / `selection_group` paths are formalized in `tools/core/page_screenshot_assets.py`, while section/slug paths remain visible fallback routes instead of hidden primary behavior.
- Phase 18 now treats the remaining `extract.py` pack-tail as complete: `tools/core/extract_pack_tail.py` owns section assembly, asset-bucket merging, pack validation, and `material_pack.md` / `source_inventory.md` / `missing_items.md` rendering, while `extract.py` remains focused on discovery, extraction, summary synthesis, and `run_extract(...)`.
- Phase 19 is documentation-only work: current-facing docs should describe the present orchestration boundaries and command behavior, while historical release notes and archived audits should remain historical snapshots with explicit forward links.
- Phase 19 is now complete: planning artifacts, current-facing operator docs, repo-orientation notes, and historical snapshot notices have all been synchronized to the current codebase and validated with `selftest`, bundle-sync check, and diff hygiene.
- Phase 23 now treats the figure-assets boundary cleanup as complete for this batch: `tools/core/figure_assets_orchestration.py` owns the remaining resolved-entry/runtime/output-adoption helper cluster, while `tools/core/figure_assets.py` remains the stable orchestrator/export surface.
- Any further figure-system split should open a new follow-up phase instead of expanding Phase 23 into config, `figure_map`, runtime-policy, or screenshot-contract changes.
- Phase 24 should start from repository information architecture, not from another immediate monolith split:
  - first define the target package/document structure
  - then add low-risk package scaffolding
  - only after that decide whether `writing.py`, `selftest.py`, or `workflow/` docs/assets should move
- Post-Phase-24 bounded splits inside `writing.py` now include:
  - `tools/core/authoring/literature.py`
  - `tools/core/authoring/assets.py`
  - `tools/core/authoring/code_contracts.py`
  - `tools/core/authoring/packet_builder.py`
  - `tools/core/authoring/chapter_orchestrator.py`
  - `tools/core/authoring/chapter_finalizer.py`
- `_chapter_packet(...)` should now be treated as a thinner orchestration shell; future `writing.py` work should prefer bounded top-level orchestration cleanup instead of re-expanding prompt/render helpers in the main file.
- `run_prepare_chapter(...)` / `run_start_chapter(...)` should now be treated as thin wrappers over `core.authoring.chapter_orchestrator`; any later `writing.py` follow-up should evaluate `run_finalize_chapter(...)` separately instead of re-merging prepare/start orchestration into the main file.
- `run_finalize_chapter(...)` should now be treated as a thin wrapper over `core.authoring.chapter_finalizer`; any later `writing.py` follow-up should focus on whether shared helpers like `_resolve_packet_outline_sync(...)` deserve a separate shared/finalization utility layer.

## Wrap-up
- Repo-level workflow breakages identified in this session have been fixed.
- Wrapper/help-path behavior is now substantially more predictable in the standalone public bundle checkout.
- Low-risk structural cleanup has been applied to:
  - `tools/core/verify_citation_links.py`
  - `tools/windows/postprocess_word_format.py`
  - `tools/core/writing.py` literature/reference helper cluster via `tools/core/authoring/literature.py`
  - `tools/core/writing.py` chapter-asset contract helper cluster via `tools/core/authoring/assets.py`
  - `tools/core/writing.py` Chapter 5 code-contract helper cluster via `tools/core/authoring/code_contracts.py`
  - `tools/core/writing.py` chapter-packet builder prompt/render/envelope cluster via `tools/core/authoring/packet_builder.py`
  - `tools/core/writing.py` chapter prepare/start orchestration via `tools/core/authoring/chapter_orchestrator.py`
  - `tools/core/writing.py` chapter finalization orchestration via `tools/core/authoring/chapter_finalizer.py`
  - `tools/windows/postprocess_word_format.ps1`
  - `tools/core/selftest.py`
- Deep maintenance has now started on `tools/core/extract.py`.
- `tools/core/extract.py` has received an initial helper-based cleanup pass focused on table asset construction.
- The first low-risk maintenance passes for `extract.py` and `writing.py` are complete.
- A dedicated template-vs-legacy residue audit is now published under `docs/repo_orientation/04-template-vs-legacy-audit.md`.
- The next sensible cleanup targets are now:
  - Phase 15 is now complete; future extract work should be treated as new scoped follow-up tasks instead of continued screenshot/image cleanup under this phase
  - `tools/core/page_screenshot_assets.py` or the remaining non-screenshot asset builders inside `extract.py`
- As of the latest 2026-05-04 recheck, Phases 12-15 are complete: Mermaid input is removed from the formal figure pipeline, `writing.py` has been split into thinner orchestration plus packet/diagnostics modules, `document_format` has been split into shared profile/rules modules with a stable façade, and `extract.py` has begun the screenshot/image asset extraction split, with `selftest` green.
- As of the latest 2026-05-04 Phase 16 recheck, `extract.py` has also completed the planned non-screenshot asset-builder split: `tools/core/extract_assets.py` now owns the asset schema helpers plus non-screenshot builder chain, `extract.py` is down to 1791 lines, and `python3 tools/cli.py selftest` remains green with `fixture_status=0` in `/tmp/workflow_bundle_selftest_bfaeyvqb/selftest_summary.json`.
- As of the latest 2026-05-04 Phase 17 recheck, `tools/core/page_screenshot_assets.py` has been refactored into a canonical Chapter 5 screenshot registry/resolver layer, `extract_screenshots.py` now delegates filename derivation through that resolver, and `python3 tools/cli.py selftest` remains green with `fixture_status=0` in `/tmp/workflow_bundle_selftest_tz1qgrst/selftest_summary.json`.
- As of the latest 2026-05-04 Phase 18 recheck, `tools/core/extract.py` has also completed the planned pack-tail split: `tools/core/extract_pack_tail.py` now owns section normalization, asset-count validation, and material markdown rendering, and `python3 tools/cli.py selftest` remains green with `fixture_status=0` in `/tmp/workflow_bundle_selftest_azhs1k28/selftest_summary.json`.
- As of the latest 2026-05-04 Phase 19 recheck, the repository-wide documentation convergence pass is also complete: planning artifacts, operator docs, repo-orientation notes, and historical snapshot banners were synchronized to the current codebase, and `python3 tools/cli.py selftest`, `bash workflow/scripts/check_bundle_sync.sh`, and `git diff --check` all passed, with `fixture_status=0` in `/tmp/workflow_bundle_selftest_xs60qd_7/selftest_summary.json`.
- As of the latest 2026-05-04 close-out, Phase 23 is complete: `tools/core/figure_assets_orchestration.py` owns the remaining resolved-entry/runtime/output-adoption helper cluster, `tools/core/figure_assets.py` remains the stable orchestrator/export surface, and no `prepare-figures` / `figure_map` / runtime-blocker / Chapter 5 screenshot contract changes were introduced in this phase.
- As of the latest 2026-05-04 planning recut, the next formal maintenance step is Phase 24: a repository-structure reorganization blueprint plus minimal package scaffolding, before any broader code/file moves.
- As of the latest 2026-05-08 AI-mainline cleanup, the drawio-family executable path is no longer formal: `drawio-desktop` bootstrap/export code has been removed from the active renderer layer, `vendor/drawio_desktop/` is ignored/cleaned, and drawio-family thesis diagrams now resolve only through prepared AI PNGs or explicit `static_figure_specs`.
- As of the latest 2026-05-09 AI quality-gate cleanup, placeholder-style AI PNGs are no longer valid release assets: the real dormitory-management workspace regenerated `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` through Gemini, `prepare-figures -> release-preflight -> release-build -> release-verify` passed, and full selftest is green at `/tmp/workflow_bundle_selftest_f9qeaveh/selftest_summary.json`.
- As of the latest 2026-05-10 real GitHub regression, `lsgwr/spring-boot-online-exam` has passed the current generalized workflow after two fixes:
  - exam/question resources are now localized in AI prompt semantics and E-R fallback instead of leaking raw `exam_record` / `question_type` labels
  - SQL-backed `4.2` E-R generation now sanitizes long comments and caps entity/field/relationship density
  - final validated workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
  - final validated DOCX: `/tmp/workflow_bundle_real_online_exam_workspace/word_output/thesis-workspace.docx`
- As of the latest 2026-05-10 `5.1` follow-up, the function-structure AI contract has been tightened to exactly three layers:
  - first layer: system name
  - second layer: first-level function modules
  - third layer: child function items
  - forbidden: role/user/technology/data/permission/extra grouping layers
  - real online-exam workspace regenerated all AI mainline figures and passed release verify again
- As of the latest 2026-05-11 documentation sync, current-facing docs no longer describe `fabric_trace_demo` as the only retained fixture:
  - `README.md` distinguishes the smoke fixture, ordinary-system regression fixtures, and semantic-profile examples
  - `workflow/09-testing-and-regression.md` documents `selftest --summary` and the 10-family coverage summary
  - `workflow/06-ai-prompt-guide.md` ordered-list formatting is repaired
  - validation passed with `selftest --summary`, bundle sync, and `git diff --check`

## 2026-06-01 Windows-native workflow portability

### Goal
Make the workflow usable by agents in a pure Windows environment, with a path that can later be copied to another Windows machine and started with minimal setup.

### Decisions
- Full workflow should run on Windows, not just light commands.
- Replace CairoSVG/Cairo as the SVG-to-PNG dependency with a `resvg.exe` based path.
- Introduce uv for Python dependency and Python-version management.
- Prefer portable/runtime-local dependencies where practical; otherwise provide environment doctor/bootstrap scripts.
- Implement CLI lazy loading first so light commands remain usable even when figure runtimes are missing.

### Checklist
- [x] Make `tools/cli.py` lazy-load heavy DOCX/figure/selftest modules.
- [x] Fix Windows Git-output decoding in bundle version reporting.
- [x] Split `selftest --summary` coverage metadata into a light module.
- [x] Replace `cairosvg.svg2png(...)` with a Windows-friendly `resvg` runner and runtime check.
- [x] Add uv project metadata and lock-friendly dependency declarations.
- [x] Add Windows `run.ps1`, `doctor.ps1`, and `bootstrap.ps1` entry scripts.
- [x] Remove `bash` as a hard requirement from Python `release-preflight`.
- [x] Add portable Windows runtime bootstrap for `resvg`, JDK, Node.js, and Graphviz WASM dependencies.
- [x] Add a committed `.env.example` template and optional root `.env` loading for CLI/Windows scripts.
- [x] Validate light commands and the available Windows-native checks.
- [x] Validate deterministic `dbdia-er` and `PlantUML` renderer paths on Windows with the portable runtime.

### Status
Complete for this portability slice. Remaining full-workflow blockers are workspace/input dependent: real AI figure generation still needs `NEWAPI_API_KEY` or accepted static figures, and full release validation should be rerun against an actual workspace config.

## 2026-06-02 Financing real-project validation

### Goal
Validate the Windows-native workflow against the real project at `E:\xianyu\Financing` without modifying that source project.

### Checklist
- [x] Inspect the real project structure and identify project family.
- [x] Create an isolated workflow workspace from the project.
- [x] Run extraction, scaffold, outline, writing-prep, and active-workspace resolution under an isolated pointer.
- [x] Run AI figure preparation with the configured `.env` API key if the workspace reaches the figure stage.
- [x] Run `release-preflight`, `release-build`, and `release-verify` where project inputs allow.
- [x] Record blockers and validation output paths.

### Status
Complete for the current real-project validation slice. The workflow ran through release verification after accepting a workspace-local semantic profile and adding an explicit `4.2` ledger E-R spec for the no-central-database Fabric project.
