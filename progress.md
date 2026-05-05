# Progress Log

## Scope

本文件现在只保留**当前状态**与**最近阶段性结果**，不再充当完整历史流水账。

更细的逐批实现/验证过程，统一保留在：

- `docs/workflow_optimization_log.md`

## Current Status

- Current phase: `Phase 25 complete`
- Repository focus: structure reorganization close-out + compatibility stabilization
- Official entrypoint remains: `tools/cli.py`
- Root-level `tools/core/` policy is now defined as:
  - 11 long-term official entrypoints
  - 1 transitional facade

## Latest Validation

- Latest full selftest after the blueprint naming cleanup and extraction spec dedup pass:
  - `/tmp/workflow_bundle_selftest_fut5xitj/selftest_summary.json`
  - `fixture_status=0`
- Latest full selftest after the `writing.py` citation-orchestrator façade cleanup:
  - `/tmp/workflow_bundle_selftest_88z32c3p/selftest_summary.json`
  - `fixture_status=0`
- Latest full selftest after the `extract.py` three-layer pipeline extraction:
  - `/tmp/workflow_bundle_selftest_cq5knabv/selftest_summary.json`
  - `fixture_status=0`
- Latest selftest summary:
  - `/tmp/workflow_bundle_selftest_3u069gwb/selftest_summary.json`
  - `fixture_status=0`
- Latest selftest summary after the final root-policy + historical-snapshot doc cleanup pass:
  - `/tmp/workflow_bundle_selftest_0g8rxzo3/selftest_summary.json`
  - `fixture_status=0`
- Latest full selftest after the final `selftest.py` cluster split:
  - `/tmp/workflow_bundle_selftest_qhzbm_pv/selftest_summary.json`
  - `fixture_status=0`
- Latest full selftest after the dedicated progress/doc cleanup pass:
  - `/tmp/workflow_bundle_selftest_t96f98wt/selftest_summary.json`
  - `fixture_status=0`
- Latest lightweight doc-sync validation after repo-orientation current-state cleanup:
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`
  - `python3 -m py_compile tools/cli.py tools/core/*.py tools/core/*/*.py`

## Completed Milestones

### Entrypoints And Wrapper Repair

- Standalone checkout wrapper issues were fixed.
- Direct-run/import issues for utility scripts were fixed.
- Public example entrypoints now fail with explicit unavailable-assets messages instead of stack traces.
- Wrapper `--help` paths were hardened.

### Figures Package Migration

- Live implementation now sits under `tools/core/figures/`.
- Flat `tools/core/figure_assets*.py` files are compatibility shims.
- `tools/core/figures/orchestrator.py` owns the live main figure orchestration path.

### Docx Package Migration

- Live implementation now sits under `tools/core/docx/`.
- Flat `tools/core/build_final_thesis_docx.py` and `tools/core/docx_*.py` files are compatibility shims.
- `tools/core/docx/build.py` owns the live DOCX builder path.

### Runtime And Shared Consolidation

- `tools/core/runtime/` now owns:
  - `release_summary.py`
  - `postprocess_paths.py`
  - `workspace_pointer.py`
  - `workflow_assets.py`
  - `workspace_lock.py`
  - `state_paths.py`
  - `phase_actions.py`
  - `phase_classification.py`
  - `handoff_render.py`
  - `execution_log.py`
  - `resume_lines.py`
  - `handoff_refresh.py`
  - `workspace_snapshot.py`
- `tools/core/shared/` now owns:
  - `bundle_version.py`
  - `code_image_renderer.py`
  - `project_common.py`

### Transition Packages

- `tools/core/docformat/` now owns the live document-format facade/profile/rule implementation.
- `tools/core/extraction/` now owns the live extraction-side helper implementation for:
  - asset builders
  - discovery/doc parsing
  - screenshot profiling/rendering
  - code evidence
- `tools/core/authoring/` now owns the live authoring-side helper implementation for:
  - chapter profiles
  - writing packets
  - writing diagnostics
  - research sidecar
- `tools/core/validation/citation_links.py` now owns the live citation verification implementation.
- `tools/core/figures/` now also owns:
  - `ai_image_generation.py`
  - `reference_guides.py`
  - `page_screenshots.py`

### `extract.py` Three-Layer Pipeline Extraction

- `tools/core/extraction/section_inputs.py` now owns the section-summary / evidence-input synthesis path for `run_extract(...)`.
- `tools/core/extraction/asset_pipeline.py` now owns the asset-family gathering path for `run_extract(...)`.
- `tools/core/extraction/pack_emission.py` now owns the final section assembly / material-pack emission path for `run_extract(...)`.
- `tools/core/extract.py` now keeps `run_extract(...)` as a thinner top-level orchestrator over those three layers.

### `writing.py` Citation Façade Cleanup

- `tools/core/authoring/citation_orchestrator.py` now owns the top-level citation-normalization command orchestration.
- `tools/core/writing.py` now keeps `run_normalize_citations(...)` as a thin wrapper, aligning it with the other authoring command façades.

### Blueprint Naming And Extraction Spec Dedup

- `docs/repo_orientation/05-structure-reorganization-blueprint.md` now reflects the current live package names:
  - `core.extraction.*`
  - `core.authoring.*`
  - `core.docformat.*`
- `tools/core/extraction/specs.py` now also owns a wider shared constant/spec surface for extraction-side modules.
- `tools/core/extraction/discovery.py`, `tools/core/extraction/assets.py`, and `tools/core/extraction/screenshots.py` now consume those shared spec constants instead of keeping duplicate local copies.

### First Shim Retirement Batch

- The first helper-only flat shim batch has been retired from `tools/core/` root.
- Retired root-level helper files:
  - `document_format_profiles.py`
  - `document_format_rules.py`
  - `extract_assets.py`
  - `extract_discovery.py`
  - `extract_pack_tail.py`
  - `extract_screenshot_profiles.py`
  - `extract_screenshots.py`
  - `extract_sources.py`
  - `extract_summaries.py`
  - `writing_packets.py`
  - `writing_diagnostics.py`

### Second Shim Retirement Batch

- A second helper-only flat shim batch has been retired from `tools/core/` root.
- Retired root-level helper files:
  - `chapter_profile.py`
  - `code_evidence.py`
  - `research_sidecar.py`
  - `ai_image_generation.py`
  - `reference_guides.py`

### Third Shim Retirement Batch

- A third helper-only flat shim batch has been retired from `tools/core/` root.
- Retired root-level helper files:
  - `figure_assets_orchestration.py`
  - `figure_assets_payloads.py`
  - `figure_assets_pillow.py`
  - `figure_assets_renderers.py`
  - `figure_assets_specs.py`

### Fourth Shim Retirement Batch

- A fourth helper-only flat shim batch has been retired from `tools/core/` root.
- Retired root-level helper files:
  - `docx_assets.py`
  - `docx_blocks.py`
  - `docx_codeblocks.py`
  - `docx_formatting.py`
  - `docx_front_matter.py`
  - `docx_markdown_rules.py`
  - `docx_parser.py`
  - `docx_references.py`
  - `docx_template_mode.py`
  - `docx_text.py`

### Fifth Shim Retirement Batch

- A fifth helper-only flat shim batch has been retired from `tools/core/` root.
- Retired root-level helper files:
  - `bundle_version.py`
  - `code_image_renderer.py`
  - `release_summary.py`
  - `postprocess_paths.py`

### `runtime_state.py` 收口

- `tools/core/runtime_state.py` has been reduced to a thin façade/orchestrator over the extracted runtime modules.

### Repo Orientation Current-State Cleanup

- `docs/repo_orientation/02-entrypoints-and-command-routing.md` now points release/build/verification troubleshooting at the live package paths instead of retired root-level helper families.
- `docs/repo_orientation/03-maintenance-priorities.md` now treats `core.docx.*`, `core.figures.*`, and `core.validation.citation_links` as the maintained live surfaces, and no longer presents retired helper-only flat files as current priority targets.
- `docs/repo_orientation/04-template-vs-legacy-audit.md` now references the current package paths for chapter-profile, code-evidence, screenshot, packet, and document-format profile logic.
- `docs/repo_orientation/05-structure-reorganization-blueprint.md` now describes the current target package layout using the surviving package names and helper modules that still exist in the repository.

### Blueprint Wording + `workspace_checks.py` Execution Split

- `docs/repo_orientation/05-structure-reorganization-blueprint.md` now distinguishes historical migration-family labels such as `extract_*` / `writing_*` / `docx_*` from the current live root/file layout.
- `tools/core/runtime/workspace_checks_execution.py` now owns `run_workspace_check(...)` report-input gathering and execution-layer orchestration.
- `tools/core/workspace_checks.py` now acts as a thinner façade over:
  - markdown/figure/chapter-5 helper modules
  - queue/review-warning loading
  - execution-layer report-input assembly
  - final report rendering

### `workspace_checks.py` 第一轮收口

- Extracted clusters:
  - markdown figure/reference parsing
  - figure integration blocking evaluation
  - Chapter 5 page screenshot blocking evaluation
  - warning summary collection/render helpers
- `run_workspace_check(...)` remains in the main file.

### `selftest.py` 收口

- Extracted support modules:
  - `selftest_helpers.py`
  - `selftest_runtime.py`
  - `selftest_assertions.py`
  - `selftest_docx.py`
- Extracted regression subchains:
  - `selftest_stage_checks.py`
  - `selftest_stage_figures.py`
  - `selftest_stage_template.py`
  - `selftest_stage_ai_figures.py`
  - `selftest_stage_chapter_packets.py`
  - `selftest_workspace_stage.py`
- `selftest.py` now mainly coordinates fixture/workspace orchestration.

### `writing.py` Literature Cluster Extraction

- `tools/core/authoring/literature.py` now owns the live literature/reference helper cluster for:
  - theme extraction
  - query generation
  - Crossref fetch + dedupe
  - literature-pack rendering
  - reference text rendering
  - reference-registry building
  - `run_literature(...)`
- `tools/core/writing.py` keeps wrapper/local call surfaces while deferring the live implementation of the literature phase to `core.authoring.literature`.

### `writing.py` Asset Contract Cluster Extraction

- `tools/core/authoring/assets.py` now owns the live chapter-asset selection and contract-resolution cluster for:
  - asset flattening
  - requirement matching
  - section scoring / ranking
  - placeholder asset generation
  - literal output marker decisions
  - `_resolve_chapter_assets(...)`
- `tools/core/writing.py` keeps local wrapper surfaces while deferring chapter asset contract resolution to `core.authoring.assets`.

### `writing.py` Chapter 5 Code Contract Extraction

- `tools/core/authoring/code_contracts.py` now owns the live Chapter 5 code-evidence contract cluster for:
  - code-evidence pack loading
  - code-entry payload shaping
  - subfunction coverage selection
  - subfunction rebalancing
  - `resolve_chapter5_code_contract(...)`
- `tools/core/writing.py` keeps local wrapper surfaces while deferring Chapter 5 code contract resolution to `core.authoring.code_contracts`.

### `writing.py` Packet Builder Extraction

- `tools/core/authoring/packet_builder.py` now owns the live chapter-packet builder-side prompt/render/envelope cluster for:
  - section-outline / asset-contract / code-contract / table-spec text rendering
  - chapter-specific prompt-policy assembly
  - raw/polish prompt assembly
  - final chapter-packet envelope assembly
- `tools/core/writing.py` now keeps `_chapter_packet(...)` as a thinner orchestration shell that gathers chapter contracts and delegates the prompt/render/envelope path to `core.authoring.packet_builder`.

### `writing.py` Chapter Prepare/Start Orchestration Extraction

- `tools/core/authoring/chapter_orchestrator.py` now owns the live `prepare/start` chapter orchestration path for:
  - workspace/context loading
  - chapter queue lookup / mode validation
  - packet / brief / start artifact emission
  - queue status + packet metadata writeback
- `tools/core/writing.py` now keeps `run_prepare_chapter(...)` and `run_start_chapter(...)` as thinner wrappers while `run_finalize_chapter(...)` still remains in the main file.

### `writing.py` Chapter Finalization Extraction

- `tools/core/authoring/chapter_finalizer.py` now owns the live chapter finalization orchestration path for:
  - citation normalization dispatch
  - outline-sync blocking evaluation
  - review markdown emission
  - queue finalization metrics writeback
- `tools/core/writing.py` now keeps `run_finalize_chapter(...)` as a thinner wrapper while shared helpers such as `_resolve_packet_outline_sync(...)`, `_chapter_outline_snapshot(...)`, and `_markdown_bullet_lines(...)` remain in the main file for injection/reuse.

### `writing.py` Prepare-Writing Extraction

- `tools/core/authoring/writing_preparer.py` now owns the live `run_prepare_writing(...)` queue/bootstrap orchestration path for:
  - workspace/material/profile loading
  - thesis-outline write-out dispatch
  - chapter queue initialization / merge
  - packet / brief / review stub emission
  - packet outline-sync scan/writeback
- `tools/core/writing.py` now keeps `run_prepare_writing(...)` as a thinner wrapper while outline/profile builders and shared sync helpers remain in the main file for now.

### `writing.py` Outline/Profile Extraction

- `tools/core/authoring/outline_preparer.py` now owns the live outline/profile preparation path for:
  - project-profile refresh decisions
  - project-profile load/build writeback
  - chapter title/order derivation
  - thesis-outline build/render/write
  - `run_prepare_outline(...)`
- `tools/core/writing.py` now keeps `run_prepare_outline(...)` and the related profile/outline helpers as thinner wrappers over `core.authoring.outline_preparer`.

### `writing.py` Outline-Sync Extraction

- `tools/core/authoring/outline_sync.py` now owns the shared outline-sync helper layer for:
  - outline signature generation
  - chapter outline snapshot shaping
  - packet kind detection
  - packet outline-sync resolution
- `tools/core/writing.py` now keeps `_chapter_outline_snapshot(...)` and `_resolve_packet_outline_sync(...)` as thinner wrappers over `core.authoring.outline_sync`.

### `writing.py` Chapter Packet Orchestrator Extraction

- `tools/core/authoring/chapter_packet_orchestrator.py` now owns the live `_chapter_packet(...)` chapter-level orchestration path for:
  - chapter/material/code/reference/research contract gathering
  - validation shaping
  - outline snapshot injection
  - packet builder dispatch
- `tools/core/writing.py` now keeps `_chapter_packet(...)` as a thinner wrapper over `core.authoring.chapter_packet_orchestrator`.

### Compatibility Policy

- Flat shim export behavior has been normalized.
- A dedicated shim policy doc now exists:
  - `docs/repo_orientation/06-compat-shim-policy.md`

## Current Live Package Reality

- `core.figures.*` is the live figures implementation surface.
- `core.docx.*` is the live docx implementation surface.
- `core.runtime.*` is the live runtime helper surface.
- `core.shared.*` is the live shared helper surface.
- `core.docformat.*` is the live document-format helper surface.
- `core.extraction.*` is the live extraction helper surface.
- `core.authoring.*` is the live authoring helper surface.
- `core.validation.citation_links` is the live citation verification surface.
- Helper-only flat shim families have been retired from `tools/core/` root.
- The remaining root-level files are the formal entrypoint set plus one transitional facade.

## Current Root-Level Policy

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

## Open Work

- Keep the 11 long-term official entrypoints stable; do not keep churning their root-level names.
- Decide later whether `page_screenshot_assets.py` should remain as a transitional facade or finally retire into `core.figures.page_screenshots`.
- Treat `tools/verify_citation_links.py` and `tools/cli.py verify` as the supported verification entrypoints; do not keep discussing `tools/core/verify_citation_links.py` as a remaining root-level architectural decision.
- `workspace_checks.py` still has a top-level orchestration body worth further thinning.
- `selftest.py` still has a thin fixture-stage orchestration shell that could be normalized further if needed.
- `tools/core/writing.py` remains large even after moving supporting helpers, `run_prepare_writing(...)`, and the outline/profile preparation path into `core.authoring.*`.
- `tools/core/extract.py` remains large even after moving supporting helpers into `core.extraction.*`.
- Current-facing docs are mostly aligned, but historical release / changelog / audit files still mention many retired root-level helper names.

## Handoff Note

如果后续继续维护，建议优先阅读：

1. `docs/repo_orientation/01-architecture-map.md`
2. `docs/repo_orientation/02-entrypoints-and-command-routing.md`
3. `docs/repo_orientation/06-compat-shim-policy.md`
4. `docs/workflow_optimization_log.md`
