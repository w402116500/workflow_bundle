# Findings & Decisions

## Purpose

本文件保留**当前高信号现状**、**关键决策**与**剩余风险**，不再堆叠完整历史流水。

详细逐批实现记录见：

- `docs/workflow_optimization_log.md`

## Current State

- The repository has moved from monolithic flat implementation files toward package-based live modules.
- The current live package surfaces are:
  - `core.figures.*`
  - `core.docx.*`
  - `core.runtime.*`
  - `core.shared.*`
  - `core.docformat.*`
  - `core.extraction.*`
  - `core.authoring.*`
  - `core.validation.citation_links`
- The official command entrypoint remains `tools/cli.py`.
- Phase 24 is now treated as formally complete: the repository-structure reorganization blueprint, transition-package migration, shim retirement batches, and root-level entrypoint policy have been closed out in planning/log artifacts.
- Current-facing repo-orientation docs have now been re-aligned with the live `tools/core` file layout, so retired helper-only flat files are no longer described as current maintenance targets.
- The next bounded cleanup batch has now moved `workspace_checks.py` execution/report-input gathering into `core.runtime.workspace_checks_execution`, while keeping `tools/core/workspace_checks.py` as the stable command-facing façade.

## Compatibility Decision

- Keep the remaining flat `tools/core/*.py` compatibility shims selectively, not indefinitely.
- Treat them as compatibility-only, not as the preferred live implementation locations.
- Use one shim pattern consistently:
  - import live `_impl`
  - `globals().update(...)`
  - explicit `__all__`
- Preserve underscore-prefixed exports in shim layers.

Reference:

- `docs/repo_orientation/06-compat-shim-policy.md`

## Root-Level Decision

- Treat the remaining `tools/core/` root files as two classes:
  - long-term official entrypoints
  - transitional facades
- Long-term official entrypoints should stay visible at root because they represent stable subsystem surfaces.
- Transitional facades can be revisited later if the package-local contract and compatibility story fully stabilize.

## High-Confidence Architectural Results

### Figures

- `core.figures.*` now owns the live figures implementation surface.
- `figure_assets.py` and related flat files remain compatibility shims.
- The figures subsystem is a completed package-migration sample.

### Docx

- `core.docx.*` now owns the live docx implementation surface.
- `build_final_thesis_docx.py` and `docx_*.py` flat files remain compatibility shims.
- The docx subsystem is a completed package-migration sample.

### Runtime

- `runtime_state.py` is now a thin façade/orchestrator over extracted runtime modules.
- The following runtime helper clusters now live outside the monolith:
  - pointer/default-config resolution
  - workflow asset signature/sync
  - workspace lock lifecycle
  - state path helpers
  - phase actions
  - phase classification
  - handoff render
  - execution log
  - resume lines
  - handoff refresh
  - workspace snapshot

### Shared

- `core.shared.bundle_version`
- `core.shared.code_image_renderer`
- `core.shared.project_common`

are now the live implementations for those common helpers.

### Transition Packages

- `core.docformat.*` now owns the live document-format façade/profile/rule surface.
- `core.extraction.*` now owns the live extraction-side helper surface for builder/discovery/screenshot/code-evidence clusters.
- `core.authoring.*` now owns the live writing-side helper surface for packets/diagnostics/chapter-profile/research-sidecar clusters.
- `core.validation.citation_links` now owns the live citation verification implementation while `core.verify_citation_links` remains a compat shim.

### Writing Façade Consistency

- `run_normalize_citations(...)` no longer needs to remain as the last obviously local top-level authoring command orchestration.
- `core.authoring.citation_orchestrator` now owns that command-facing orchestration.
- This makes `writing.py` more consistent as a command-facing façade over authoring submodules, without needing another large bounded split.

### Extract

- `extract.py` no longer needs to keep the full `run_extract(...)` top-level pipeline in one file.
- `core.extraction.section_inputs` now owns:
  - section-summary synthesis
  - evidence-input preparation
  - role/domain normalization inputs
  - document-derived section input shaping
- `core.extraction.asset_pipeline` now owns:
  - visual/diagram/technology/role/API/database/blockchain/test/code asset-family gathering
  - traceability-only chapter-4 design asset gating
  - extracted code-asset adoption from code-evidence pack
- `core.extraction.pack_emission` now owns:
  - final section assembly
  - material-pack metadata assembly
  - material-pack/source-inventory/missing-items writeout
- This lets `extract.py` keep `run_extract(...)` as a thinner top-level orchestrator while preserving the material-pack JSON/MD contract.
- The previous dead local `_make_asset(...)` definition in `extract.py` was also removed, leaving the live asset builder path sourced only from `core.extraction.assets`.
- `core.extraction.specs` now owns a broader extraction-side shared spec surface, including:
  - screenshot/image extension constants
  - document-priority rules
  - supporting-doc discovery rules
  - test-doc scoring markers
  - traceability table/module/security specs
- This reduces constant drift risk between `discovery.py`, `assets.py`, and `screenshots.py` without changing `run_extract(...)` output contracts.

### Blueprint Naming Cleanup

- `docs/repo_orientation/05-structure-reorganization-blueprint.md` no longer presents outdated target names like `core.extract.*`, `core.writing.*`, or `core.document_format.*` as if they were the current live package layout.
- The blueprint now points at the current live naming reality:
  - `core.extraction.*`
  - `core.authoring.*`
  - `core.docformat.*`

### First Shim Retirement Result

- A first low-risk shim retirement batch is now feasible and should target helper-only flat files before façade roots.
- Helper-only flat files under `tools/core/` can be retired once:
  - repo-internal imports are already moved
  - current-facing docs point at the live package path
  - selftest remains green

### Second Shim Retirement Result

- `chapter_profile.py`, `code_evidence.py`, `research_sidecar.py`, `ai_image_generation.py`, and `reference_guides.py` no longer need root-level helper files once fallback scripts and current-facing docs point at their live package paths.

### Third Shim Retirement Result

- The figures helper-only shim layer no longer needs root-level files.
- `figure_assets_orchestration.py`, `figure_assets_payloads.py`, `figure_assets_pillow.py`, `figure_assets_renderers.py`, and `figure_assets_specs.py` can be retired once current-facing docs stop presenting them as maintained root-level files.

### Fourth Shim Retirement Result

- The docx helper-only shim layer no longer needs root-level files.
- `docx_assets.py`, `docx_blocks.py`, `docx_codeblocks.py`, `docx_formatting.py`, `docx_front_matter.py`, `docx_markdown_rules.py`, `docx_parser.py`, `docx_references.py`, `docx_template_mode.py`, and `docx_text.py` can be retired once current-facing docs stop presenting them as maintained root-level files.

### Fifth Shim Retirement Result

- The helper-only shared/runtime shim layer no longer needs root-level files for:
  - `bundle_version.py`
  - `code_image_renderer.py`
  - `release_summary.py`
  - `postprocess_paths.py`
- `project_common.py` should remain, because it still acts as a clear shared entrypoint and maintenance anchor.

### Long-Term Official Entrypoints

- `build_final_thesis_docx.py`
- `document_format.py`
- `extract.py`
- `figure_assets.py`
- `intake.py`
- `project_common.py`
- `runtime_state.py`
- `scaffold.py`
- `selftest.py`
- `workspace_checks.py`
- `writing.py`

### Transitional Facades

- `page_screenshot_assets.py`

This file is intentionally *not* treated as a long-term official root yet:

- `page_screenshot_assets.py` is still a compatibility-sensitive contract surface for Chapter 5 screenshot naming/staging.

### Verification Entrypoint Decision

- `tools/core/verify_citation_links.py` no longer needs to be treated as a remaining root-level transitional facade in the architectural sense.
- The supported verification entrypoints are now better understood as:
  - `tools/cli.py verify`
  - `tools/verify_citation_links.py`
- The live implementation remains `core.validation.citation_links`.
- That means the only remaining architectural transitional facade under `tools/core/` is `page_screenshot_assets.py`.

### Documentation Convergence Result

- `docs/repo_orientation/03-maintenance-priorities.md` previously still named retired root-level helper files such as `docx_*.py` and `figure_assets_*.py` as current priority maintenance surfaces.
- The current state is now documented against the live package paths:
  - `core.docx.*`
  - `core.figures.*`
  - `core.validation.citation_links`
  - `core.authoring.*`
  - `core.extraction.*`
- `docs/repo_orientation/04-template-vs-legacy-audit.md` and `05-structure-reorganization-blueprint.md` also now distinguish more clearly between:
  - historical helper names used as evidence labels
  - current live package/module ownership

### Workspace Checks Execution Split

- `tools/core/workspace_checks.py` no longer needs to keep the full report-input gathering and execution-layer orchestration inline.
- `core.runtime.workspace_checks_execution` now owns:
  - workspace-context loading for `run_workspace_check(...)`
  - writing-path resolution for workspace checks
  - runtime helper invocation and review-warning summary loading
  - final report-input assembly before handing off to `core.runtime.workspace_checks_report`
- This keeps `tools/core/workspace_checks.py` focused on:
  - compatibility-facing wrappers around the extracted helper modules
  - the stable `run_workspace_check(...)` entrypoint surface
- With this split landed, the next higher-value bounded cleanup candidates shift more naturally toward:
  - `selftest.py`
  - `runtime_state.py`

### Workspace Checks

- `workspace_checks.py` has entered cluster-split work successfully.
- Already extracted:
  - markdown figure/reference parsing
  - figure integration blocking evaluation
  - Chapter 5 page screenshot blocking evaluation
  - warning summary collection/render helpers
- `run_workspace_check(...)` remains the current orchestration core.

### Selftest

- `selftest.py` has entered cluster-split work successfully.
- Already extracted:
  - generic support helpers
  - runtime helpers
  - assertion helpers
  - DOCX inspection/template helpers
  - bundle-example readonly regression chain
  - figure runtime / prepare-figures regression chain
  - template-backed build regression chain
  - AI figure guide/override regression chain
  - Chapter 5/6 packet + page screenshot + queue consistency regression chain
  - full `_run_workspace_stage(...)`
- `selftest.py` now mainly acts as orchestration over dedicated validation modules.

### Writing

- `writing.py` is still the largest remaining workflow monolith, but the literature/reference cluster no longer needs to live in the main file.
- `core.authoring.literature` now owns:
  - theme extraction
  - query generation
  - Crossref fetch + dedupe
  - literature-pack rendering
  - reference text rendering
  - reference-registry building
  - `run_literature(...)`
- This establishes the first post-Phase-24 bounded split inside `writing.py` without changing the official CLI entrypoint or writing-stage contracts.
- The chapter-asset selection / contract-resolution cluster also no longer needs to live in the main file.
- `core.authoring.assets` now owns:
  - material asset flattening
  - chapter-asset requirement matching
  - section/ranking heuristics
  - placeholder asset generation
  - literal output marker resolution
  - `_resolve_chapter_assets(...)`
- This further reduces `writing.py` without touching `prepare-chapter` / `_chapter_packet(...)` orchestration contracts.
- The Chapter 5 code-evidence contract cluster also no longer needs to live in the main file.
- `core.authoring.code_contracts` now owns:
  - code-evidence pack loading
  - code-entry payload shaping
  - subfunction coverage selection
  - subfunction contract rebalance
  - `resolve_chapter5_code_contract(...)`
- This further thins `writing.py` while preserving Chapter 5 packet, code-snippet, and staged screenshot contracts.
- The `_chapter_packet(...)` builder-side prompt/render/envelope cluster also no longer needs to live entirely in the main file.
- `core.authoring.packet_builder` now owns:
  - section-outline / asset-contract / code-contract / table-spec text rendering
  - chapter-specific prompt-policy assembly
  - raw/polish prompt assembly
  - final chapter-packet envelope assembly
- This lets `writing.py` keep `_chapter_packet(...)` as a thinner orchestration shell without changing packet JSON/MD contracts or the official CLI entrypoint.
- The `prepare/start` chapter orchestration chain also no longer needs to stay entirely in the main file.
- `core.authoring.chapter_orchestrator` now owns:
  - `prepare_chapter(...)`
  - `start_chapter(...)`
  - packet / brief / start artifact emission
  - queue status and packet metadata writeback
- This further reduces `writing.py` while intentionally keeping `run_finalize_chapter(...)` and `_resolve_packet_outline_sync(...)` in place for a later, separate finalization-oriented split.
- The chapter finalization orchestration chain also no longer needs to stay entirely in the main file.
- `core.authoring.chapter_finalizer` now owns:
  - `finalize_chapter(...)`
  - citation normalization dispatch
  - outline-sync blocking evaluation
  - review markdown emission
  - queue finalization metrics writeback
- This lets `writing.py` keep `run_finalize_chapter(...)` as a thin wrapper while intentionally retaining `_resolve_packet_outline_sync(...)`, `_chapter_outline_snapshot(...)`, and `_markdown_bullet_lines(...)` in the main file as shared injected helpers.
- The `prepare-writing` queue/bootstrap orchestration chain also no longer needs to stay entirely in the main file.
- `core.authoring.writing_preparer` now owns:
  - `prepare_writing(...)`
  - workspace/material/profile loading
  - thesis-outline write-out dispatch
  - chapter queue initialization / merge
  - packet / brief / review stub emission
  - packet outline-sync scan/writeback
- This lets `writing.py` keep `run_prepare_writing(...)` as a thin wrapper while intentionally retaining outline/profile builders and shared outline-sync helpers in the main file for a later, separate outline/profile pass.
- The outline/profile preparation chain also no longer needs to stay entirely in the main file.
- `core.authoring.outline_preparer` now owns:
  - project-profile refresh decisions
  - project-profile load/build writeback
  - chapter title/order derivation
  - thesis-outline build/render/write
  - `prepare_outline(...)`
- This lets `writing.py` keep `run_prepare_outline(...)` plus the related project-profile/outline helpers as thin wrappers while leaving `_chapter_packet(...)` and outline-sync helpers as the remaining higher-value main-file core.
- The shared outline-sync helper layer also no longer needs to stay entirely in the main file.
- `core.authoring.outline_sync` now owns:
  - outline signature generation
  - chapter outline snapshot shaping
  - packet kind detection
  - packet outline-sync resolution
- This lets `writing.py` keep `_chapter_outline_snapshot(...)` and `_resolve_packet_outline_sync(...)` as thin wrappers while concentrating the remaining main-file core even further around `_chapter_packet(...)`.
- The chapter-level packet orchestration body also no longer needs to stay entirely in the main file.
- `core.authoring.chapter_packet_orchestrator` now owns:
  - chapter/material/code/reference/research contract gathering
  - validation shaping
  - outline snapshot injection
  - packet builder dispatch
- This lets `writing.py` keep `_chapter_packet(...)` as a thin wrapper and reduces the remaining main-file core primarily to wrapper surfaces and a smaller shared utility set.

## Validation Facts

- Latest selftest summary after the current cleanup pass:
  - `/tmp/workflow_bundle_selftest_0g8rxzo3/selftest_summary.json`
  - `fixture_status=0`
- The main restructuring passes repeatedly held green selftest status after each batch.
- `git diff --check` and targeted `py_compile` validation have remained part of every close-out.

## Remaining Risks

- `tools/core/writing.py` is still large, but its remaining main-file core is now mostly wrapper surface plus a smaller shared utility set rather than packet orchestration, outline/profile, outline-sync, or prepare-writing pipelines.
- `tools/core/extract.py` is still large and mixes multiple extraction concerns even after helper migration into `core.extraction.*`.
- `tools/core/workspace_checks.py` still has a top-level orchestration body worth further thinning.
- `tools/core/selftest.py` still has a thin fixture-stage orchestration shell that could be normalized further if needed.
- `tools/core/page_screenshot_assets.py` remains a compatibility-sensitive surface.
- Historical docs (`CHANGELOG.md`, old release notes, legacy audit notes, long workflow optimization log history) still contain many old root-level helper names. This is not a runtime bug, but it does increase onboarding noise.

## Current Workflow Problems

### Code-Level Problems

- The workflow is structurally much cleaner, but a few orchestration files are still oversized:
  - `writing.py`
  - `extract.py`
  - `workspace_checks.py`
  - `selftest.py`
- `page_screenshot_assets.py` is still a transitional facade rather than a fully settled long-term root.
- `project_common.py` remains intentionally rooted, which is correct for now, but it is also still a central dependency concentration point.

### Documentation Problems

- Current-facing orientation docs are mostly aligned with the new package reality.
- Historical docs still refer to retired root-level helpers by old names.
- This creates a split between:
  - current truth
  - historical narrative
- The split is acceptable operationally, but it means a new maintainer can still get distracted by stale historical file names if they read old logs before current orientation docs.

## Current Recommendation

If work continues, prioritize in this order:

1. Keep current shim/compat policy stable.
2. Thin `workspace_checks.py` only if there is clear value in reducing its remaining top-level orchestration body.
3. Thin `selftest.py` further only if the remaining orchestration shell becomes a maintenance burden.
4. Revisit `writing.py` and `extract.py` only with regression-first, bounded slices.
