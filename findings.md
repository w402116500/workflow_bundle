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
- The generalized mainline implementation batches are now formally closed in `task_plan.md`; the previous residual planning drift was status-only, not behavior-level.
- The current-facing documentation layer is now aligned with the live generalized workflow mainline:
  - deterministic figure mainline: `drawio / dbdia-er / PlantUML`
  - AI figures: explicit optional side lane only
  - review-state runtime: `review_state_json` + `review-state set/clear`
  - widened ordinary-system diagnostics: `selftest` stdout + `selftest --summary`
  - ordinary-system applicability and validation coverage: docs `13` and `14`

## Current-Facing Docs Sweep Result

- A final current-facing-only documentation sweep did **not** find another live contradiction after the `task_plan.md` close-out.
- Historical release/archive notes were intentionally left outside this sweep.
- The remaining distinction is now explicit:
  - current workflow truth lives in `workflow/*.md`, `workflow/references/command-map.md`, `tools/README.md`, and `docs/workflow_generalization_strategy/`
  - historical snapshots remain historical, not runtime truth
- The most reusable-but-potentially-misleading strategy docs have now been selectively cleaned instead of fully rewritten:
  - `01`
  - `06`
  - `07`
  - `08`
  - generalization-strategy `README`
- Those files now keep their historical reasoning value, while explicitly pointing readers back to current runtime truth.

## Workflow Generalization Decision

- Planning is no longer the blocker. The generalization docs are now sufficient to start implementation.
- The accepted implementation order is:
  - baseline and guards
  - default profile/config truth
  - intake/extract schema
  - project profile / module detection / chapter contracts
  - deterministic figure mainline integration
- explicit manual approval states
- fixture/selftest wrap-up

## Selftest Coverage Visibility Decision

- The widened ordinary-system coverage summary should not remain JSON-only.
- It is now surfaced directly in the official `python3 tools/cli.py selftest` stdout.
- Accepted workflow-facing summary fields are:
  - `ordinary_system_coverage_status`
  - `ordinary_system_validated_fixture_count`
  - `ordinary_system_project_families`
  - `ordinary_system_module_families`
- `ordinary_system_pending_edge_families`
- This is intentionally added to `selftest`, not `resume`, because it is a bundle-regression coverage fact rather than a workspace-runtime fact.
- The next low-friction workflow-facing diagnostic layer is now:
  - `python3 tools/cli.py selftest --summary`
- This keeps ordinary-system coverage inspection fast and read-only, without forcing a full selftest long run just to see the current widened contract scope.
- Coverage proof alone is not enough for real-project intake decisions.
- The widened `general_system` contract now also needs a human-facing applicability note that answers:
  - which project families are direct fit
  - which families are near the current boundary
  - which recurring signals should trigger a future ordinary-system variant split

## Figure Mainline Decision

- The accepted deterministic figure mainline is now:
  - `drawio`: function structure, system architecture, flowchart
  - `dbdia-er`: E-R
  - `PlantUML`: sequence
- Use-case diagrams have reference assets, but are still only candidate templates, not yet stable formal mainline.
- AI figure generation is no longer treated as the formal thesis technical-diagram default path.
- AI figures remain an explicit optional side lane for:
  - rare override cases
  - non-formal scenario illustrations
  - manually approved white-list diagrams

## Batch 1 Target

- The first code batch should remove the strongest blockchain-first defaults from:
  - intake inference
  - generated manifest/workspace templates
  - generated keywords and scaffold defaults
- The goal is not to remove blockchain support, but to stop treating blockchain as the default project shape.

## Batch 1 First Slice Result

- The safest first implementation slice is to change default generation values first, before touching downstream chapter logic.
- Landed changes now make these defaults neutral:
  - `project_type = general-system`
  - `chapter_template_profile = general-system`
  - generated keywords no longer default to FISCO/health-record language
- `chain_platform` is still present in the schema and runtime because later stages still consume it, but the weakest default fallback has been reduced from `fisco` to `fabric` until Batch 2 and Batch 3 complete the broader de-bias work.

## Batch 2 First Slice Decision

- The least risky way to de-bias intake/extract is **not** to remove `chain_platform` immediately.
- Instead, the workflow now needs an explicit capability signal that answers:
  - does this project actually have blockchain capability or not?
- The first concrete schema signal is:
  - `project_capabilities.blockchain`
- With that in place:
  - `missing_inputs` can stop forcing chain source paths for ordinary projects
  - extraction can stop generating default blockchain sections/assets when the project has no blockchain capability
- This keeps blockchain projects supported while removing the old “every project must have chain modules” assumption.

## Batch 3 First Slice Result

- The first safe Batch 3 slice is **not** to redesign every chapter contract at once.
- The safer order is:
  - keep `chain_platform` for compatibility
  - let `project_capabilities.blockchain` decide whether blockchain chapter blocks appear by default
  - introduce a real neutral `general_system` domain fallback
  - update scaffold / literature / outline metadata so ordinary projects stop inheriting blockchain-first wording
- Landed result:
  - `derive_domain_profile(...)` now returns `general_system` for non-domain, non-blockchain projects
  - generic module detection now keeps ordinary system modules as the default and adds a blockchain module only when capability exists
  - Chapter 2 and Chapter 4 generic contracts now have neutral “system platform / runtime / security” sections instead of mandatory blockchain sections
  - `scaffold` abstract placeholders and literature-plan defaults now branch on blockchain capability instead of blindly inheriting `chain_platform`
  - `material_pack` metadata now carries `project_capabilities`, so downstream authoring logic can stop guessing from chain labels alone

## Remaining Batch 3 Risk

- Batch 3 is only in its first neutral-system slice.
- Remaining risk is no longer the top-level chapter skeleton, but:
  - richer ordinary-system module detection
  - literature-query heuristics that still use blockchain-heavy theme extraction rules in some paths
- So the next Batch 3 work should continue from “ordinary system detail fit”, not from “remove the first blockchain default”.

## Batch 3 Second Slice Result

- The second safe Batch 3 slice was to stop letting downstream extract/scaffold code silently re-infer blockchain behavior from `chain_platform`.
- Landed result:
  - `scaffold` literature-plan rendering now uses the explicit blockchain capability signal rather than treating any known chain label as proof that the project is blockchain-centered.
  - `asset_pipeline` now passes `domain_key` and `blockchain_enabled` explicitly into derived-diagram and test-asset generation, reducing repeated local guessing.
  - `core.extraction.assets._detect_domain_key(...)` now falls back to `general_system` for ordinary projects instead of `generic_blockchain`.
  - ordinary-system Chapter 6 extracted test-table assets now use the same naming contract as `chapter_profile.py`, so the neutral Chapter 6 contract and extracted asset names no longer drift apart.
  - ordinary-system test-environment assets no longer force blockchain platform / chain-SDK rows when the project has no blockchain capability.

## Remaining Batch 3 Risk

- Batch 3 is now past the first two neutral-system slices, but it is still not complete.
- The remaining risk has narrowed to:
  - richer ordinary-system module detection for broader project families
  - domain detection still duplicated in some extraction-side helper paths, such as code-evidence fallback logic
  - a missing explicit generalized fixture/workspace path that proves a normal web-system can run end-to-end without chain-first assumptions

## Batch 2 Validation Closed

- Batch 2 is no longer only “logically complete”; it is now closed by an executable ordinary-system regression path.
- Landed result:
  - added `workflow/fixtures/general_system_demo/` as a minimal non-blockchain fixture
  - added a dedicated `general_system_fixture` selftest stage
  - confirmed the official smoke path keeps ordinary projects on a non-chain-first track:
    - `project_capabilities.blockchain = false`
    - no forced `contracts` / `chaincode` missing inputs
    - no default blockchain literature plan terms
    - `project_profile.metadata.domain_key = general_system`
- The actual residue that had still prevented formal closure was in material-pack emission, not intake:
  - `build_material_pack(...)` and markdown rendering were still iterating the fixed `MATERIAL_SECTION_ORDER`
  - this caused non-blockchain projects to keep emitting an empty `blockchain_design` section
  - `tools/core/extraction/pack_tail.py` now omits `blockchain_design` from the ordered pack/render path when `project_capabilities.blockchain = false`

## Remaining Batch 3/4 Risk

- The ordinary-system smoke path still exposes legacy traceability-flavored built-in figure defaults.
- Evidence:
  - the new general-system smoke fixture still triggers built-in figure names such as:
    - `fig4-3-batch-flow`
    - `fig4-4-record-flow`
    - `fig4-5-trace-flow`
- This is no longer a Batch 2 extract-schema issue.
- It is now a Batch 3/4 follow-up risk:
  - ordinary-system chapter/figure contracts have been neutralized in profile/outline/extract layers
  - but the built-in figure runtime defaults still lean traceability in some ordinary-project paths

## Batch 3 Third Slice Result

- The third safe Batch 3 slice was to stop letting ordinary-system role/module recognition drift back into overly thin generic placeholders.
- Landed result:
  - `chapter_profile.py` now treats ordinary-system roles and modules as a real neutral family instead of a minimal catch-all.
  - `derive_roles(...)` now recognizes common info-system roles such as:
    - `管理员`
    - `教师`
    - `学生`
    - `操作员`
    - `审核员`
    - `审计员`
  - neutral-system module detection is now closer to real Web/info-system decomposition:
    - `用户与身份管理`
    - `核心业务与主数据管理`
    - `权限控制与审计保障`
  - `code_evidence.py` now falls back to `general_system` instead of `generic_blockchain`, and its neutral-system module keyword/path rules now align with the chapter-5 module contract.
  - the ordinary-system fixture regression now verifies role preservation and code-evidence neutralization, not only intake/extract material-pack behavior.

## Remaining Batch 3 Risk

- Batch 3 is now past the third neutral-system slice, but it is still not complete.
- The remaining risk has narrowed further to:
  - broader ordinary-system module coverage beyond the current login + asset-record style fixture
  - builtin figure runtime still has not been switched to consume the new deterministic reference libraries as the formal default path

## Builtin Figure Default De-bias Result

- The previous ordinary-system smoke path issue is now fixed at the builtin `prepare-figures` layer.
- Landed result:
  - ordinary-system workspaces no longer emit:
    - `fig4-3-batch-flow.png`
    - `fig4-4-record-flow.png`
    - `fig4-5-trace-flow.png`
  - those filenames are now reserved for `traceability`
  - ordinary-system builtin flowcharts now resolve to:
    - `fig4-3-core-flow.png`
    - `fig4-4-access-flow.png`
    - `fig4-5-feedback-flow.png`
- This means the old traceability drift has been removed from ordinary-system builtin figure naming.
- The remaining figure-side work is no longer “stop ordinary systems from looking like traceability”.
- It is now:
  - move the formal default mainline onto the deterministic reference libraries
  - keep builtin legacy paths as compatibility-only where necessary

## Reference-Library Mainline Routing Result

- The deterministic figure mainline has now entered its first real `reference_library` integration slice.
- Landed result:
  - stable builtin figures no longer float as undocumented ad-hoc defaults
  - they now bind to accepted reference-library contracts at spec-generation time
  - the current default routed stable set is:
    - `drawio::system_architecture`
    - `drawio::flowchart`
    - `drawio::function_structure`
    - `dbdia-er::er_diagram`
    - `plantuml::sequence_diagram`
- The current integration is intentionally scoped:
  - `prepare-figures` now consumes reference-library selection/contract metadata
  - but it still reuses the existing deterministic renderers
  - it does **not** yet instantiate new `.drawio/.dbdia/.puml` sources from `sample_input.json`
- This means the mainline is now reference-library-backed in **selection and contract**, but not yet in full **template instantiation**.

## Remaining Batch 4 Risk

- The next figure-side risk is no longer “which stable tools did we pick”.
- It is:
  - implementing real template instantiation from `sample_input.json + template_manifest.json`
  - deciding whether any `use_case` candidate template should enter the default mainline

## Batch 5 First Runtime Review-State Decision

- The safest first Batch 5 slice is not to overload `chapter_queue.json`.
- Instead, manual approval is now treated as a separate workflow-level source of truth:
  - `docs/workflow/review_state.json`
- This keeps:
  - chapter writing status
  - explicit manual review gating
  logically separate.
- The first explicit gate is implemented generically and already works for:
  - `outline_pending_review`
- This means new conversations no longer need to infer “should I stop for review” purely from prose docs when the review state is active.

## Batch 5 First Auto-Request Hook Decision

- The next safe Batch 5 slice is not to auto-gate every command at once.
- The lowest-risk first hooks are:
  - `scaffold`
  - `prepare-outline`

## Batch 5 Final Lifecycle Decision

- The final safe Batch 5 slice is to treat review gates as a real lifecycle, not just a write-once flag.
- Landed result:
  - `chapter_review_required` is now tied to the chapter that created it and auto-clears when the same chapter is finalized as `reviewed`
  - `figure_review_required` is now treated as a higher-priority gate than release delivery commands
  - `final_delivery_pending_review` is no longer allowed to overwrite earlier pending review debt; it is only requested after figure/chapter review gates are already clear
- This means the runtime now has a coherent review priority order:
  - `chapter_review_required` / `figure_review_required`
  - then `final_delivery_pending_review`
- The final Batch 5 selftest also exposed two pre-existing DOCX build regressions in code paths that earlier generalized-fixture checks had not fully exercised:
  - missing `_strip_markdown_inline_markup` import in `core.docx.build`
  - missing `qn` / `OxmlElement` imports in `core.docx.blocks`
- Those were fixed as part of the same close-out so the explicit review-gate lifecycle could be validated end to end with `release-verify`.

## Batch 6 Wrap-up Decision

- Batch 6 does not need another large code-path redesign.
- The remaining value is to close the gap between:

## Batch 3 Fourth Slice Decision

- The remaining Batch 3 weakness was no longer top-level blockchain bias.
- It was that `general_system` still behaved like a thin fallback family:
  - only `identity/core/security`
  - Chapter 6 only three functional test tables
  - code-evidence grouping too coarse for wider ordinary-system projects
- The safe next step was therefore to widen the ordinary-system contract without trying to build per-domain bespoke templates.
- Landed result:
  - `general_system` now has a stable five-family ordinary-system module contract:
    - `identity`
    - `service`
    - `content`
    - `query`
    - `security`
  - Chapter 5 and Chapter 6 contracts now align with that richer family set.
  - extraction-side Chapter 6 assets and code-evidence modules now use the same family split instead of drifting back to older three-table fallbacks.

## Remaining Post-Batch-3 Risk

- Batch 3 is now materially stronger for ordinary information-system projects, but it is still not “all project families solved”.
- The remaining risk is narrower:
  - broader ordinary-system vocabulary coverage for more verticals such as reservation, learning, dormitory, device maintenance, or report-centric systems
  - eventual decision on whether some ordinary-system families should get dedicated chapter-contract variants instead of staying inside one five-family generalized contract

## Second Ordinary-System Fixture Validation Result

- The widened five-family `general_system` contract is no longer only protected by the original campus-asset fixture.
- A second non-blockchain ordinary-system fixture family now also passes the same generalized contract:
  - library management
  - catalog/content maintenance
  - borrow/return core service flow
  - query/statistics/result feedback
- This materially reduces the risk that the new module/chapter contract only works for one narrow ordinary-system example.

## Third Ordinary-System Fixture Validation Result

- The same widened five-family `general_system` contract now also passes a third non-blockchain ordinary-system fixture family:
  - repair/work-order management
  - category/content publishing
  - work-order submission and dispatch flow
  - progress query and result feedback
- This further reduces the risk that the contract only works for “asset + library” style CRUD/query systems.

## Fourth Ordinary-System Fixture Validation Result

- The same widened five-family `general_system` contract now also passes a fourth non-blockchain ordinary-system fixture family:
  - reservation/booking management
  - venue/time-slot publishing
  - reservation approval/cancellation flow
  - schedule query and result feedback
- This reduces the risk that the contract only works for inventory/order-like ordinary systems and improves confidence for time-slot/process-oriented projects.

## Fifth Ordinary-System Fixture Validation Result

- The same widened five-family `general_system` contract now also passes a fifth non-blockchain ordinary-system fixture family:
  - dormitory/property management
  - room/building master-data maintenance
  - accommodation application/approval flow
  - repair dispatch/completion and complaint feedback
- This reduces the risk that the contract only works for service/booking systems and improves confidence for logistics-and-property-style ordinary systems.

## Sixth Ordinary-System Fixture Validation Result

- The same widened five-family `general_system` contract now also passes a sixth non-blockchain ordinary-system fixture family:
  - dashboard/backoffice management
  - metric/widget maintenance and dashboard publication
  - warning-rule processing
  - report query/export and result feedback
- This reduces the risk that the contract only works for transaction-first ordinary systems and improves confidence for analytics-first/backoffice-style projects.

## Seventh Ordinary-System Fixture Validation Result

- The same widened five-family `general_system` contract now also passes a seventh non-blockchain ordinary-system fixture family:
  - approval/workflow management
  - workflow-template and approval-node maintenance
  - application submission, approval, rejection, and resubmission flow
  - progress query and result feedback
- This reduces the risk that the contract only works for dashboard or CRUD-centered systems and improves confidence for approval-first ordinary systems.

## Remaining Post-Validation Risk

- The ordinary-system generalized contract is now validated across seven different fixture families, but broader coverage is still worth adding later for:
  - generalized runtime behavior
  - selftest protection
  - workflow-facing operating docs
- Landed result:
  - the generalized deterministic mainline is now protected by both:
    - machine regression (`selftest`, `reference_library`, `general_system_fixture`)
    - operator-facing docs (`README`, `WORKSPACE_SPEC`, `CHAPTER_EXECUTION`, `command-map`)
  - explicit review gates are now part of the published workflow contract, not only an internal runtime mechanism
  - Batch 6 therefore closes as a wrap-up phase rather than another deep implementation phase

## Selftest Artifact Drift Result

- The ordinary-system coverage work exposed a real artifact issue:
  - the final `selftest_summary.json` could remain too close to the base suite snapshot during long ordinary-system follow-up runs
- Landed result:
  - `run_selftest()` now checkpoints the evolving summary after each ordinary-system fixture stage
  - `ordinary_system_coverage_summary` is no longer only a final in-memory result; it is now part of the persisted summary artifact during the long run as well
- Verified on the official CLI path with a fixed out-root:
  - `/tmp/workflow_bundle_selftest_final_verify3/selftest_summary.json`
  - `has_general_system = true`
  - `has_coverage = true`
  - `coverage_count = 7`

## Remaining Post-Batch-6 Risk

- The largest remaining generalization risk is no longer figure routing or review-state lifecycle.
- It is still:
  - wider ordinary-system module detection and chapter-contract fit beyond the current generalized fixture family
  - long-tail project-family coverage, especially for systems whose chapter structure differs from the current web/info-system center of gravity
  - `prepare-writing`
  - `release-verify`
- These stages naturally produce artifacts that should pause for human confirmation before broad downstream continuation.
- Wider hooks such as figure-specific and per-chapter review promotion should come later.

## Ordinary-System Coverage Matrix Result

- The widened `general_system` contract is now no longer evidenced only by repeated fixture log paragraphs.
- It now has both:
  - a human-facing coverage matrix doc
  - a machine-readable `ordinary_system_coverage_summary` in `selftest_summary.json`
- This changes the post-validation state from:
  - “seven fixtures happened to pass”
  - to:
  - “the current ordinary-system coverage contract is a published and regression-visible workflow asset”

## Batch 5 High-Frequency Review Hook Result

- The next highest-value review hooks were:
  - `prepare-figures`
  - `finalize-chapter --status polished`
- Those are now explicit runtime gates.
- As a result:
  - regenerated figure assets no longer rely on operator memory alone before final delivery
  - polished chapters now have a formal pause before `reviewed`
  - keeping AI figures strictly as an optional side lane while stable deterministic routing expands

## Batch 4 Builtin Sequence Integration Result

- The `PlantUML` sequence path is no longer only a reference-library preference; it is now part of the default builtin deterministic mainline.
- Landed result:
  - builtin `4.6` now resolves to `plantuml::sequence_diagram`
  - Chapter 4 asset contracts now require `图4.6 关键交互时序图`
  - Chapter 4 structure now includes `4.5.4 关键交互时序设计`
  - `prepare-figures` now emits:
    - formal PNG
    - `reference-template-input`
    - instantiated `.puml` source
  - selftest now protects the `4.6` stable-template binding and sidecar/source presence

## Remaining Batch 4 Risk

- Batch 4 is no longer blocked on whether sequence diagrams belong in the builtin deterministic mainline.
- The remaining figure-side work has narrowed to:
  - broadening true template-instantiation depth beyond the first builtin stable set
  - deciding whether `use_case` candidate templates should ever be promoted into the default mainline
  - continuing to keep AI figures as an explicit side lane only

## Batch 4 Candidate Use-Case Policy Result

- The current use-case decision is no longer only documentary.
- Landed result:
  - builtin `3.1` remains deterministic and available
  - but it is now regression-protected as **not** part of the default `reference_library` mainline
  - no `reference_library_id`
  - no `reference_template_input`
  - no `reference_instantiated_source`
- This means the current policy boundary is explicit:
  - stable mainline: architecture / ER / flowchart / sequence / function structure
  - candidate only: use-case

## Reference-Template Input Sidecar Result

- Batch 4 has now moved one step beyond “reference-library metadata only”.
- Landed result:
  - stable figures now emit standardized `reference-template-input` sidecars into `docs/images/generated_src/`
  - `figure_map` now records the sidecar path through:
    - `reference_template_input`
  - the sidecar currently captures:
    - stable template identity
    - layout family / export contract
    - project/domain context
    - normalized template input payload
- This means the mainline now owns three layers for stable deterministic figures:
  - renderer output
  - reference-library contract binding
  - reference-template input sidecar

## Reference-Instantiated Source Result

- Batch 4 has now taken the first real step from template contract toward source generation.
- Landed result:
  - stable builtin figures now emit instantiated reference sources into `docs/images/generated_src/`
  - current source forms are:
    - `drawio` -> `.reference-instantiated.drawio`
    - `dbdia-er` -> `.reference-instantiated.dbdia`
  - `figure_map` now records:
    - `reference_instantiated_source`
- This means the stable mainline now owns four layers for the accepted builtin set:
  - renderer output
  - reference-library contract binding
  - reference-template input sidecar
  - instantiated reference source file

## Remaining Batch 4 Risk

- The remaining figure-side risk is now narrower:
  - the workflow now instantiates builtin `drawio` / `dbdia-er` stable sources, but `PlantUML` sequence diagrams are still only represented in the reference library and not yet emitted from a default builtin path
  - the current instantiated sources are first-pass deterministic outputs, not yet guaranteed to round-trip through a future template-editor workflow without refinement
  - use-case templates remain candidate only and should not silently enter the default mainline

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
