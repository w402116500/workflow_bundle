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
  - AI mainline: `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - deterministic `dbdia-er`: `4.2`
  - deterministic `PlantUML`: `4.6`
  - review-state runtime: `review_state_json` + `review-state set/clear`
  - widened ordinary-system diagnostics: `selftest` stdout + `selftest --summary`
  - ordinary-system applicability and validation coverage: docs `13` and `14`
- Real-project ordinary-system validation is now no longer single-project only.
- A second GitHub-sourced ordinary-system acceptance (`library-management`) has now passed through `release-verify`, so the generalized mainline is no longer only evidenced by:
  - fixture coverage
  - one dormitory-management project
- The second real-project acceptance exposed two real generalized-workflow weaknesses:
  - domain detection was still too eager to classify ordinary systems as `traceability` when titles or evidence contained weak generic words like `batch`
  - untouched scaffold stubs could drift stale after profile/outline changes and later fail strict DOCX numbering validation
- Both weaknesses are now patched:
  - domain/profile traceability heuristics require stronger signals
  - scaffold can now refresh untouched auto-generated stubs in `pending/prepared` chapters instead of leaving obsolete asset numbering behind
- The figure mainline had still been only partially generalized:
  - `reference_library`
  - `reference_template_input`
  - `reference_instantiated_source`
  were already present, but final builtin PNG output still mostly came from legacy renderer families:
  - `pillow`
  - `pillow-architecture`
  - `graphviz-dot`
  - direct `use_case`
- That gap is no longer being solved by keeping drawio on the deterministic mainline.
- The accepted steady-state is now:
  - AI mainline for:
    - `3.1`
    - `4.1`
    - `4.3`
    - `4.4`
    - `4.5`
    - `5.1`
  - deterministic mainline for:
    - `4.2` via `dbdia-er`
    - `4.6` via `PlantUML`
  - `prepare-figures` now blocks if those AI-mainline figure numbers have not first been prepared by:
    - `ai_figure_specs`
    - `prepare-ai-figures`
- The AI mainline has now been validated against a live image provider, not only dry-run or seeded fixture assets:
  - provider: `zetatechs-gemini`
  - model: `gemini-3.1-flash-image-preview`
  - all six AI-mainline figures generated as PNG
  - final `figure_map` registered them as `ai-image`
  - release DOCX build/verify consumed 8 total figures successfully
- A concrete configuration ergonomics bug was found and fixed during that live validation:
  - minimal AI specs such as `{"enabled": true, "override_builtin": true}` previously masked the default built-in caption/intent/reference-image metadata
  - the normalization path now merges built-in AI defaults first, then applies user overrides
  - selftest now protects this minimal-spec dry-run behavior
- Current E-R diagram convention is now explicit:
  - generic `dbdia-er` generated source should display Chinese entity names, attribute names, and relationship names
  - English SQL table/column identifiers are parser inputs, not final thesis figure labels
  - `docs/dbdia_er_workflow_reference` remains the controlling style reference for this path
- A real split-layout intake risk has now been confirmed and fixed:
  - projects with a Vue frontend directory and a Java backend directory can also contain `frontend/src/api`
  - treating any directory named `api` as a backend candidate is unsafe, because it can hide the real Spring Boot backend and starve extract/code-evidence/E-R fallback stages
  - intake now scores frontend/backend roots from stronger project markers (`package.json`, Vue/React dependencies, `pom.xml`, Gradle, `go.mod`, Spring annotations, controllers) instead of relying mainly on directory names
  - selftest now includes a minimal `*-vue` + `*-java` split-layout fixture so this failure mode is guarded
- Java entity fallback parsing has a real-world formatting edge:
  - many small Spring Boot/MyBatis-Plus projects put annotations and fields on separate lines, but compact examples and generated code may write `@TableId private Long id;` on one line
  - the E-R fallback parser must process annotations and field declarations on the same line, otherwise it can drop the primary key or accidentally treat the following field as primary
  - the parser now handles same-line `@TableId` and same-line `@TableField(exist=false)` before building the generic 4.2 E-R source
- A real AI-figure recovery risk has now been confirmed and fixed:
  - batch `prepare-ai-figures` can be interrupted after some PNGs are written but before the final manifest write
  - without per-figure checkpointing, those PNGs are later indistinguishable from stale artifacts
  - the current behavior checkpoints after each figure and can adopt an existing PNG when its manifest entry has the same prompt contract/spec hash but still says dry-run/selftest
  - API-key-bearing Gemini URLs must never be emitted in runtime errors; both image generation and reference-guide extraction now redact `key=`
- The only real blocker encountered during the full cutover was drawio instantiated-source rendering:
  - `fillColor=none` in instantiated drawio shapes broke direct Pillow rasterization until paint normalization was added
  - once fixed, both real GitHub ordinary-system workspaces regenerated 8 builtin figures and passed `release-verify`
- The remaining builtin-vs-explicit compatibility split is now also closed:
  - explicit `er_figure_specs` no longer execute through direct `dbdia-er`
  - explicit `plantuml_figure_specs` no longer execute through direct `plantuml`
  - both now instantiate source sidecars and render through `reference-source`
  - the live deterministic execution surface is now effectively:
    - `reference-source`
    - `static-image`
- A real figure-runtime limitation still existed after the renderer cutover:
  - `drawio` figures were no longer on the old direct renderer path
  - but active reference-template application still relied on mostly fixed slot counts and fixed internal geometry
  - this meant that once module counts or layer counts exceeded the archived sample shape, the figure either truncated content or kept obviously wrong proportions
- That limitation is now partially closed in the live path:
  - active `reference template -> instantiated drawio` application for:
    - `function_structure`
    - `system_architecture`
  now recalculates page size and visible node distribution from actual repeatable-block counts
  - when repeatable blocks exceed the original template slot count, additional cells/connector clones are appended instead of silently truncating
  - the `template_input` layer no longer pre-truncates architecture and function-structure repeatable blocks before instantiation
- Remaining proportion risk is now narrower:
  - the mainline should scale past the old slot ceiling
  - but content-density tuning for long labels and highly unbalanced groups is still a visual-quality problem, not fully solved by the current dynamic layout slice
- Current old-project leakage risk is now materially reduced:
  - high-risk leaks found in live paths were fixed rather than documented away
  - fixed categories include no-chain `fabric` defaults, blockchain-first Chapter 1/4 prompts, ordinary material-pack Fabric Gateway fallback, FISCO/health-record DOCX fallback keywords, tea-traceability role/table wording, and ordinary AI flowchart chain wording
  - explicit blockchain/FISCO/Fabric branches remain supported, but are now behind `project_capabilities.blockchain` or explicit chain platform evidence
  - historical docs, explicit Fabric fixture assets, and blockchain example configs remain intentionally present and should not be treated as default workflow truth
- Follow-up review fixes closed the remaining ordinary-system edge cases:
  - deployment/runtime summaries now require `blockchain_enabled` before mentioning Fabric channels or contract/chaincode deployment
  - no-chain health/traceability titles and explicit stale `domain_key` values now fall back to `general_system` for figure payloads
  - obsolete Graphviz flowchart helpers were removed from the active renderer module
- A complete real GitHub RuoYi-style workflow run exposed a new generalized-mainline edge:
  - `sql/quartz.sql` can sort ahead of the actual business schema when intake uses the first matching `*.sql`.
  - Once selected or included as supporting evidence, Quartz scheduler DDL can leak `QRTZ_*` table names into business flows, semantic profile candidates, E-R inputs, and AI resource candidates.
  - The repair direction is to treat `QRTZ_*`, `hibernate_sequence`, and `flyway_schema_history` as technical SQL infrastructure across all extraction/figure paths, while scoring SQL files by business table count during intake.

## Current-Facing Docs Sweep Result

- A final current-facing-only documentation sweep did **not** find another live contradiction after the `task_plan.md` close-out.
- A follow-up terminology sweep closed the remaining current-facing `AI override` wording in active docs and user-visible runtime blockers.
- The current accepted wording is:
  - drawio family: AI mainline assets prepared by `prepare-ai-figures` and registered by `prepare-figures`
  - `4.2`: deterministic `dbdia-er`
  - `4.6`: deterministic `PlantUML`
- Remaining `AI override` mentions are limited to historical release notes or older development-log records and should not be treated as runtime truth.
- Follow-up code review found and closed two live risks:
  - SQL E-R parsing previously missed inline primary keys and single-line table definitions, which could turn primary-key columns into false relationships.
  - SQL E-R parsing previously read table comments from the full column body and did not accept `DEFAULT CHARSET ... COMMENT` or schema-qualified table names, which could make real SQL schemas lose Chinese entity names or inherit primary-key comments as display labels.
  - Follow-up SQL edge review found additional parser risks: commented-out `CREATE TABLE` statements could be parsed as real tables, `PRIMARY KEY USING BTREE (...)` was not recognized, escaped quote comments were truncated, and `记录表` labels could be over-compacted.
  - AI prompt SQL-resource scanning had a separate old `CREATE TABLE` regex, so fixing E-R alone could still leave schema-qualified SQL resources as raw English labels in AI semantic allowlists.
  - AI domain detection previously used substring matching for English tokens, so `embedded` could incorrectly match dormitory token `bed`.
- New regression coverage now directly checks:
  - online-exam SQL E-R DSL keeps Chinese core entities, filters `hibernate_sequence`, and emits valid exam/question relationships.
  - table-level comments, default-charset table options, quoted semicolons/escaped quotes in table comments, SQL comments, `PRIMARY KEY USING BTREE`, schema-qualified table names, comma-containing column comments, primary-key label fallback, record-table labels, and AI prompt SQL-resource labels remain stable.
  - `Embedded Device Monitoring System` still forbids dormitory terms instead of being treated as a dormitory project.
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

## Workflow/Workspace Isolation Finding

- The latest implementation slice has moved the live default semantics path behind a workspace-owned semantic profile:
  - `docs/writing/semantic_profile.json` is now the workspace-local input truth for domain, entities, fields, relationships, roles, modules, figure labels, writing flows, literature themes, and AI forbidden terms.
  - `extract` creates a semantic profile draft from SQL/API/page/role/flow evidence when the profile is blank, then refreshes code evidence against that profile.
  - generated profiles are marked `pending_review`; `extract` requests `project_profile_pending_review`, and `review-state clear` marks the generated profile as reviewed.
  - `enable_builtin_domain_packs` is `false` by default, so old health-record/traceability packs no longer activate from title-only or weak-token detection.
- The original audit remains useful for remaining physical cleanup:
  - business/domain semantics still exist in some core compatibility tables, but the live default path now gates them behind explicit workspace profile or builtin-domain-pack opt-in.
  - the remaining risk is mostly maintainability and compatibility-pack placement, not the previous ordinary-project leakage default.
- High-risk live paths identified and current status:
  - `tools/core/figures/ai_image_generation.py`
    - now prefers workspace profile labels/functions/priorities/forbidden terms; builtin domain tables are opt-in.
  - `tools/core/figures/specs.py`
    - now prefers workspace profile entity/field/relationship/preferred-resource data; builtin aliases and columns are opt-in.
  - `tools/core/authoring/chapter_profile.py`
    - now consumes workspace profile domain/roles/modules/core flows and falls back to neutral asset contracts for custom domains.
  - `tools/core/extraction/assets.py`
    - legacy domain detection is gated behind explicit builtin-domain-pack selection.
  - `tools/core/authoring/literature.py`
    - health/traceability query expansion is gated behind explicit builtin-domain-pack selection; profile domain label can drive neutral domain queries.
  - `tools/core/extraction/code_evidence.py`
    - now derives modules from workspace semantic profile when available and otherwise uses neutral general-system specs unless builtin packs are explicitly enabled.
  - `tools/core/extraction/screenshot_profiles.py`
    - legacy screenshot rules are gated by explicit builtin-domain-pack selection in the active screenshot builder.
  - `tools/core/figures/page_screenshots.py`
    - still contains compatibility registries and should eventually move to explicit profile packs.
- Medium-risk or lower-risk items:
  - `workflow/fixtures/**` should keep project-specific semantics, but only as fixture-owned profile data.
  - `docs/drawio_workflow_reference/**` can keep visual examples with product/library wording, but docs must state they are style/layout references, not semantic defaults.
  - document-format profiles are already config/profile data and are not part of the semantic isolation problem.
- Accepted architectural decision:
  - bundle core owns orchestration, schemas, IO, validation, neutral fallback, and review gates
  - workspace owns project/domain semantics
  - fixture/example packs own sample domain semantics used for regression
  - legacy health-record/traceability behavior can survive only as explicit profile packs or explicit compatibility selection, not implicit title/keyword activation
- Target semantic profile responsibilities:
  - `domain`: explicit domain id/label, confidence/source, capabilities
  - `entities`: canonical entity/resource names and Chinese labels
  - `fields`: entity field labels and display rules
  - `relationships`: E-R/business-flow relation labels
  - `roles`: role aliases, display order, responsibility text, permission boundaries
  - `modules`: chapter 3/4/5/6 module families, subfunctions, keywords, code evidence selectors
  - `figures`: per-figure allowed labels, forbidden terms, prompt constraints, reference-guide intent
  - `writing`: chapter outline deltas, section framing, required assets, table/test contracts
  - `literature`: query themes and domain-specific research prompts
  - `screenshots`: selection groups, filename mapping, section mapping, legacy compatibility
- Resolver precedence decision:
  - explicit workspace semantic profile first
  - reviewed `project_profile` fields second
  - extracted SQL/API/code/doc evidence third
  - neutral fallback last
  - generated or ambiguous evidence should create review/missing-input signals instead of silently choosing a global domain table
- Final isolation success criteria:
  - no new ordinary-system project should require editing bundle core only to teach it project vocabulary
  - generated prompt manifests, E-R labels, chapter packets, literature queries, role matrices, screenshot maps, and test tables should be explainable from workspace evidence/profile data
  - absence of a workspace semantic profile must produce neutral generic output, not health, traceability, library, dormitory, repair, reservation, commerce, or exam defaults
- Remaining isolation work:
  - physically move legacy health-record/traceability profile packs and screenshot registries out of generic core modules.
  - add visible warnings when `enable_builtin_domain_packs=true` is used for historical workspaces.
  - deepen regression coverage for role matrices, screenshot maps, literature queries, and chapter packets beyond the current AI/E-R/code-evidence/module assertions.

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
- The previous edge-family list has now been promoted into fixture-backed coverage:
  - analytics-heavy backoffice
  - multi-step cross-department approval
  - non-campus public service
- Current `ordinary_system_pending_edge_families` is expected to be an empty list.
- Coverage proof alone is not enough for real-project intake decisions.
- The widened `general_system` contract now also needs a human-facing applicability note that answers:
  - which project families are direct fit
  - which families are near the current boundary
  - which recurring signals should trigger a future ordinary-system variant split

## Figure Mainline Decision

- The accepted live figure mainline is now:
  - AI mainline:
    - `3.1` use case
    - `4.1` system architecture
    - `4.3 / 4.4 / 4.5` flowcharts
    - `5.1` function structure
  - deterministic:
    - `4.2` -> `dbdia-er`
    - `4.6` -> `PlantUML`
- Drawio-family deterministic rendering is no longer accepted as the formal thesis-diagram default path.
- `prepare-figures` now treats those six drawio-family figures as required pre-prepared AI assets rather than optional override candidates.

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

## Flowchart Template Differentiation Status

- Native drawio export is no longer the main blocker for ordinary-system flowcharts.
- The real remaining issue had shifted to template semantics:
  - `4.3 / 4.4 / 4.5` were too close because they reused one generic order-flow slot mapping.
- This has now been narrowed by variant-specific template input and instantiation:
  - `4.3`: dual-decision business-processing flow
  - `4.4`: permission-gate plus processing-result flow
  - `4.5`: single-decision query/feedback flow
- A hidden-cell cleanup was required as well:
  - `_hide_cell(...)` now clears cell `value` in addition to opacity/geometry, so native drawio export no longer leaks old reference-template text from hidden nodes.
- The main remaining visual difference for flowcharts is now content-family mismatch:
  - reference business family = campus-market order flow
  - current real business family = ordinary-system admin/query/feedback flow
  rather than a stale template-slot or export-chain bug.

## Use Case Template Status

- The previous `3.1` mismatch was not an export problem.
- The actual issue was:
  - the default reference selection still chose `use_case_user_basic`
  - `_build_use_case_input(...)` collapsed complex payloads into a single actor + five main ellipses
  - auxiliary use cases and `include/extend` relations were being dropped before instantiation
- This has now been narrowed:
  - ordinary-system admin acceptance now defaults `3.1` to `use_case_admin_complex`
  - `template_input` carries:
    - main use cases
    - auxiliary use cases
    - dashed `include/extend` relations
  - the generated `3.1` image is now visually in the same candidate-template family as the archived admin-complex reference
- Remaining visual difference is now mainly project-content difference, not the old basic-template underfitting.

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

- The third real GitHub ordinary-system acceptance exposed a different class of issue from pipeline breakage: generated figures were source-driven but still visually too far from the archived reference diagrams.
- Root cause:
  - the new mainline had switched to `reference-source`, but local drawio rasterization still preserved oversized white canvases and did not align output size with the archived native reference PNGs
- Mitigation now landed:
  - crop white margins after local drawio/dbdia/plantuml PNG generation
  - when a reference PNG exists in the reference library, normalize the final output canvas to that reference PNG size
- Result:
  - `reference-source` figures now match the reference export size for `3.1 / 4.1 / 4.3 / 5.1` on the third real acceptance workspace
  - visual similarity is materially better, but native drawio export parity is still not complete for every drawio family, especially flowchart edge-routing polish

## Drawio Native Export Cutover

- Root cause of the remaining gap was not wrong template selection, but the fact that drawio-family PNGs were still being rasterized by local Python code after template instantiation.
- Historical intermediate fix direction:
  - drawio-family `reference-source` figures no longer use local simulated drawio PNG rendering
  - they exported from `.reference-instantiated.drawio` through `drawio-desktop` native export
- Runtime behavior at that intermediate stage:
  - `drawio` tries an existing binary first (`WORKFLOW_DRAWIO_DESKTOP_BIN`, system `drawio`, system `drawio-desktop`)
  - otherwise it can bootstrap from the official `drawio-desktop` `.deb` asset into `vendor/drawio_desktop/`
- The repo-local bootstrap path was no longer download-only:
  - `WORKFLOW_DRAWIO_DESKTOP_DEB` can preseed a local `.deb`
  - this allows `vendor/drawio_desktop/runtime/` to be restored even when GitHub release TLS is unstable behind the current proxy
- Product-level validation now confirmed:
  - real supermarket ordinary-system workspace: fresh native drawio rerender + `release-verify` green
  - real library ordinary-system workspace: native drawio prepare path + `release-verify` green
- Superseded status:
  - this native-export chain has since been retired from the formal figure pipeline
  - current drawio-family thesis diagrams are prepared through `prepare-ai-figures` and registered as `renderer=ai-image`
  - `drawio-desktop` bootstrap/export helpers have been removed from the active renderer layer

## PlantUML Sequence PNG Font Finding

- Symptom:
  - `fig4-6-sequence-diagram.png` on `/tmp/workflow_bundle_acceptance_supermarket_workspace` showed square tofu glyphs even though the source text should have been Chinese.
- Root cause:
  - the generated `.puml` was correct UTF-8 Chinese
  - the emitted `.svg` was also correct and contained Chinese numeric entities
  - corruption happened only during `PlantUML SVG -> PNG`
  - CairoSVG was inheriting generic `sans-serif` and choosing a non-CJK fallback on this host
- Fix:
  - patch the emitted PlantUML SVG before PNG rasterization
  - replace generic `font-family=\"sans-serif\"` with a host-available CJK stack
  - current host-preferred font is `WenQuanYi Zen Hei`
- Validation:
  - force rerender `4.6`
  - visually confirm repaired PNG
  - rerun `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`

## Function Structure Rerender Consistency Finding

- Symptom:
  - the user observed a bad `5.1` function-structure output right after the sequence-diagram repair
- Diagnosis:
  - the current `fig5-1-function-structure.reference-instantiated.drawio` already had the retired template slots cleared
  - hidden slot values such as `商品类型管理`, `商品管理`, `租赁管理`, `轮播图管理`, and `个人中心` were not present in the current instantiated source
  - a forced clean rerender did not reproduce the bad state
- Conclusion:
  - the bad `5.1` image was an anomalous old export state rather than a persistent current template-instantiation bug
- Validation:
  - clear `5.1` from `figure_map`
  - remove generated/sidecar artifacts
  - rerun `prepare-figures`
  - rerun `release-verify`

## Function Structure Branch Geometry Finding

- Symptom:
  - the user continued to report that figure line segments looked wrong, especially on the generated `5.1` function-structure diagram
- Root cause:
  - the active layout had already become partially dynamic, but when visible module counts were below the original template capacity it still collapsed the left/right horizontal branch span down to only the visible centers
  - this preserved correctness but broke the visual family of the archived template:
    - `e_admin_branch`
    - `e_user_branch`
    became too short
    - the title connector and the main horizontal branch also stopped feeling visually centered as a unit
- Fix:
  - the active `function_structure` layout now keeps its branch span based on the template-family capacity baseline instead of shrinking purely to the visible count
  - `e_title_vertical`, `e_title_to_branch`, and `e_title_branch` are now explicitly realigned around the same computed branch center
- Validation:
  - force rerender `5.1` on `/tmp/workflow_bundle_acceptance_supermarket_workspace`
  - confirm instantiated drawio geometry:
    - `e_admin_branch: 132 -> 762`
    - `e_user_branch: 1012 -> 1552`
    - `e_title_to_branch.x == e_title_vertical.x`
  - visually compare against the archived reference family

## AI Figure Side-Lane Recovery Finding

- Symptom:
  - the user judged the current deterministic drawio-based figure path as still too poor and too unstable for formal use
- Decision:
  - recover the AI side lane for targeted technical-figure testing instead of continuing only XML-level template surgery
- Changes:
  - `tools/core/figures/ai_image_generation.py` now supports two OpenAI-image-compatible paths:
    - prompt-only -> `/v1/images/generations`
    - prompt + reference_images -> `/v1/images/edits`
  - the previous hard restriction that `reference_images` required only the Gemini provider has been removed
- Validation:
  - real workspace: `/tmp/workflow_bundle_acceptance_supermarket_workspace`
  - provider: `zetatechs-openai-image`
  - model: `qwen-image-2.0`
  - figure: `5.1`
  - result: `prepare-ai-figures --fig 5.1 --force` succeeded and produced a usable AI override PNG with the archived function-structure reference image as frozen layout guidance

## AI Figure Mainline Cutover Finding

- Decision:
  - drawio-family thesis diagrams are no longer part of the deterministic formal mainline.
  - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` now require prepared AI PNGs and are registered by `prepare-figures` as `renderer=ai-image`.
  - `4.2` remains deterministic through `dbdia-er`.
  - `4.6` remains deterministic through `PlantUML`.
- Regression updates:
  - ordinary-system fixture selftests now seed offline AI assets before `prepare-figures`.
  - retained deterministic contract assertions for `4.2 / 4.6` run after `prepare-figures`, when `figure_map` is available.
  - bundle fixture selftests no longer expect drawio-family static specs to resolve as `static-image` when `override_builtin=true`.
  - `prepare-ai-figures` is still asserted not to mutate existing `figure_map`; the test now compares the before/after entry instead of assuming no AI entry exists.
  - missing-AI preflight regression explicitly deletes the AI PNG before asserting the blocker.
- Validation:
  - `python3 tools/cli.py selftest`
  - latest summary: `/tmp/workflow_bundle_selftest_vtjtguse/selftest_summary.json`

## Drawio Executable Chain Cleanup Finding

- Decision:
  - The old drawio native-export chain should not remain as an executable fallback after the AI mainline cutover.
- Cleanup:
  - Removed `drawio-desktop` download/bootstrap/export helpers from `tools/core/figures/renderers.py`.
  - Removed drawio runtime blocker plumbing from `tools/core/figures/integration.py` and `tools/core/figures/orchestrator.py`.
  - Explicit `.drawio` `reference-source` rendering now returns a policy error that points to `prepare-ai-figures` or `static_figure_specs`.
  - Added `.gitignore` protection for `vendor/drawio_desktop/`.
- Boundary:
  - `docs/drawio_workflow_reference/` is retained as AI prompt/reference-guide material, not as a formal renderer runtime.
- Validation:
  - `python3 tools/cli.py selftest`
  - latest summary: `/tmp/workflow_bundle_selftest_m1whk1pn/selftest_summary.json`
  - status: `0`
  - ordinary-system validated fixture count: `7`

## AI Figure White-Background Black-Text Policy Finding

- Decision:
  - AI-generated thesis technical diagrams must follow a reusable `technical-diagram-v2-white-bg-black-text` prompt contract.
- Reason:
  - The formal reference family is white-background, black-line thesis graphics; allowing the image model to infer color, broad grayscale, reference-image text, or generic illustration conventions makes outputs drift toward poster, UI illustration, or stale project semantics.
- Fix:
  - `prepare-ai-figures` now appends a global contract to both generated default prompts and user-provided `prompt_override`.
  - Reference images are treated as layout, diagram-method, node-density, frame-style, and line-style guidance only; current project content must come from `caption`, `intent`, `diagram_type`, `style_notes`, and project profile inputs.
  - The contract forbids color, in-image captions, page headers/footers, watermarks, and stale reference text such as old system names, old module names, or old figure titles.
  - Existing AI PNGs are not enough after prompt/spec/contract changes; preflight and `prepare-figures` require `prompt_manifest.json` to contain the current non-dry-run `spec_hash` and prompt contract version, otherwise the asset is reported as stale.
- Regression:
  - selftest checks the reference-guide path, default AI prompt path, minimal default spec path, and `prompt_override` path for the prompt contract text and manifest version.

## AI Figure Quality Gate Finding

- Symptom:
  - The fresh real dormitory-management workspace initially contained six `generated_ai` files that were all `960x640` and only about 7-8 KB, but their manifest entries were marked `adopted`.
  - This let `prepare-figures` and release steps treat seeded placeholder-style images as formal AI diagram assets.
- Root cause:
  - The previous recovery path allowed an existing image with a dry-run/selftest-compatible manifest hash to be promoted to `adopted`.
  - The readiness check trusted manifest status and `spec_hash` but did not inspect the actual image bytes.
- Fix:
  - `prepare-ai-figures` now validates generated/cached images by file size, dimensions, dark-pixel ratio, and luminance variance.
  - Existing dry-run/selftest images are no longer adopted as formal assets without a real generation run.
  - Provider responses saved with `.png` names are normalized to real PNG if the returned bytes are JPEG.
  - `release-preflight` and `prepare-figures` now report `low-quality-ai-image`/`invalid-ai-image` blockers instead of silently accepting bad assets.
- Real-workspace validation:
  - Workspace: `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed`
  - Regenerated AI figures: `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - Final AI PNG size: `1264x848`
  - `release-preflight`, `release-build`, and `release-verify` all passed after regeneration.
- Regression:
  - Full `python3 tools/cli.py selftest` passed with summary `/tmp/workflow_bundle_selftest_f9qeaveh/selftest_summary.json`.

## AI Figure Semantic And ER Fallback Finding

- Symptom:
  - Real dormitory-management generated figures `4.1` and `5.1` were valid large PNGs but still contained wrong-domain or malformed text.
  - The same workspace `4.2` E-R diagram fell back to placeholder-style entities such as `实体/字段` or to a tiny incomplete backend entity subset when no SQL schema was present.
- Root cause:
  - The previous AI quality gate only proved image validity, not project-semantic validity.
  - The default AI prompt let the image model infer labels too freely from reference images and prior domains.
  - Generic E-R generation preferred sparse backend entity classes over richer frontend API evidence and then normalized output back to a fixed reference canvas, producing poor thesis-page proportions.
- Fix:
  - AI default specs now derive a project semantic allowlist from SQL table names, backend controller names, and frontend API routes, then inject it into prompts for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`.
  - AI prompts now use domain-aware forbidden terms: dormitory projects still forbid 图书/借阅/归还 leakage, but library-management projects keep those terms as valid current-domain semantics.
  - The previous dormitory-specific fallback labels such as 宿舍管理员、床位分配服务、调宿申请服务 are no longer default global labels; they appear only when current project evidence actually indicates a dormitory/accommodation domain.
  - Gemini image generation now retries recoverable empty-image/API transient failures instead of leaving a batch half-refreshed.
  - Generic `4.2` E-R fallback now can derive core Chinese entities/attributes/relationships from SQL, backend controllers, and frontend API resources when stronger schema evidence is insufficient.
  - Dynamic fallback E-R output no longer forces normalization back to the archived reference PNG canvas, so cropped output keeps a usable thesis-page aspect ratio.
- Real-workspace validation:
  - Workspace: `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed`
  - `4.1`: regenerated as a宿舍系统架构图 with current-project labels.
  - `5.1`: regenerated as a宿舍功能结构图 without old book/borrow/return leakage.
  - `4.2`: regenerated from frontend API core entities including 学生、楼栋、楼层、宿舍、床位、调宿申请、报修.
  - `release-preflight`, `release-build`, and `release-verify` all passed after regeneration.
- Regression:
  - `python3 tools/cli.py selftest --summary` passed with ordinary-system validated fixture count `10`.
  - Added domain-direction assertions:
    - `general_library_fixture` must allow 图书/借阅 semantics and must not leak dormitory-specific prompt labels.
    - `general_dormitory_fixture` must keep 宿舍/报修 semantics and must continue blocking library-domain leakage.
  - Latest domain-aware prompt regression: `python3 tools/cli.py selftest --summary` passed at `2026-05-10 00:57:37 +0800`.
  - Full selftest summary `/tmp/workflow_bundle_selftest_y3t7xsy_/selftest_summary.json` recorded status `0`.

## Real Online-Exam Regression Finding

- Source project:
  - GitHub: `lsgwr/spring-boot-online-exam`
  - clone: `/tmp/workflow_bundle_real_online_exam_project`
  - workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
- Symptoms:
  - AI prompt semantics initially leaked raw table/controller names such as `exam_record`, `question_type`, and `hibernate_sequence`.
  - `prepare-figures` failed on `4.2` because SQL comments such as “当前考试下的题目的id用-连在一起地字符串” and comma-separated Chinese descriptions were copied into dbdia labels.
  - After syntax cleanup, full SQL E-R output still produced an over-tall `1662x6248` image because all tables and up to six attributes per table were rendered.
- Root cause:
  - Ordinary-system semantic mapping covered library, dormitory, commerce, repair, reservation, and approval-like resources, but not the common exam/question project family.
  - SQL comment labels were trusted too directly; long descriptive comments are useful prose but unsafe as E-R node/attribute labels.
  - SQL-backed E-R had no thesis-page density cap, unlike the frontend API fallback path.
- Fix:
  - Added exam/question resource aliases, Chinese labels, prompt function labels, priority, and technical-table skip rules.
  - Added exam/question E-R entity labels, field token translations, relationship labels, and frontend/API fallback columns.
  - Compact Chinese labels now reject overlong or primary-key-description comments and remove unsafe punctuation before dbdia rendering.
  - SQL-backed E-R now selects core entities and caps entity count, fields per entity, and relationship count.
- Validation:
  - Real AI generation produced six `1264x848` PNG assets for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`.
  - Compact `4.2` E-R output now uses 8 core entities and 3 relationships, with output size reduced to `1659x3562`.
  - `release-preflight`, `release-build`, and `release-verify` passed on the real online-exam workspace after the fix.

## Function Structure Three-Layer Finding

- Symptom:
  - The generated `5.1` function-structure diagram could become a four-layer chart.
  - The accepted thesis figure contract for `5.1` should be exactly three layers: system name, first-level modules, and child functions.
- Root cause:
  - The previous default prompt mixed “角色或功能分组” and reference-image “左右分组框/高密度主总线” wording with the intended tree structure.
  - That wording allowed the image model to insert an extra role/group/technical layer between the title and functional modules.
- Fix:
  - The `5.1` default intent and function-structure prompt now hard-code the three-layer contract.
  - The prompt explicitly forbids role, user, technology, data, permission, explanation, and extra grouping layers.
  - Release missing-AI defaults and the workspace config template now carry the same three-layer wording.
  - Selftest now asserts that the resolved `5.1` prompt and prompt manifest include the three-layer contract and do not reintroduce the old role/group wording.
- Real-workspace validation:
  - Workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
  - Regenerated AI figures: `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - New `5.1` asset: `/tmp/workflow_bundle_real_online_exam_workspace/docs/images/generated_ai/fig5-1-ai.png`
  - `check-workspace`, `prepare-figures`, `release-preflight`, `release-build`, and `release-verify` all passed after regeneration.

## Workspace Semantic Isolation Finding

- Symptom:
  - The previous repair direction still tended to add new project-family words directly to workflow code when a new real ordinary-system project exposed prompt or E-R label gaps.
  - This made the core workflow accumulate library, dormitory, repair, reservation, commerce, approval, exam, health, and traceability semantics as implicit defaults.
- Root cause:
  - Project/domain semantics were not separated from orchestration logic.
  - AI figure labels, E-R labels/relationships, writing modules, roles, and chapter contracts all had partial hardcoded fallback paths.
- Fix in progress:
  - Added a workspace semantic profile loader/resolver under `tools/core/shared/semantic_profile.py`.
  - Added `semantics.profile_json|profile_md|enable_builtin_domain_packs` to generated workspace configs and templates.
  - `intake` creates a workspace-local semantic profile draft; `extract` fills it from SQL/API/page/role/flow evidence when it is still blank.
  - AI figure default labels and forbidden terms now prefer workspace semantic profile data.
  - E-R generation now prefers workspace entity labels, field labels, preferred resources, columns, and relationships.
  - Writing project-profile generation now accepts workspace roles/modules/domain and keeps custom domains on the general-system asset contract unless explicitly configured.
- Remaining risk:
  - Legacy builtin domain tables still exist as compatibility fallback surfaces and must continue moving into fixture/profile packs or explicit compatibility modules.
  - The extraction-pack split moved role ordering plus traceability design-table/security-risk specs out of generic extraction specs.
  - The screenshot-registry split moved Chapter 5 legacy health-record/traceability filename contracts out of generic figure staging.
  - The figure-payload split moved health-record/traceability use-case, sequence, and architecture payloads out of generic figure payload construction.
  - The chapter-profile split moved health-record/traceability module definitions, asset contracts, core flows, and Chapter 5 screenshot requirements out of generic chapter profile logic.
  - The role-responsibility split moved health-record/traceability role matrix rows out of generic extraction assets/summaries into the compatibility-domain pack.
  - The role-alias split moved health-record/traceability role patterns and alias groups out of generic extraction specs into the compatibility-domain pack.
  - The chapter-hint split moved legacy domain tokens, role alias pairs, and Chapter 5 screenshot ranking hints out of generic chapter profile logic.
  - The role-alias activation gate now keeps legacy role patterns, page-role candidates, and alias groups off the ordinary default path unless an explicit legacy semantic profile domain or builtin-domain-pack gate is present.
  - The chapter-profile hint activation gate now keeps legacy role alias pairs, Chapter 5 screenshot compatibility requirements, and trace screenshot ranking hints off the ordinary default path unless an explicit legacy semantic profile domain or builtin-domain-pack gate is present.
  - The figure semantic compatibility split moved ordinary-system project-family labels, aliases, priorities, E-R relationship names, and frontend API fallback columns out of the core figure flow files into an explicit compatibility pack.
  - Default figure/E-R runtime now remains neutral unless workspace semantic profile data or an explicit builtin compatibility gate supplies project-family semantics.
  - The bundled Fabric trace selftest fixture must now carry an explicit reviewed `traceability` semantic profile. This preserves historical fixture coverage without reopening ordinary-system implicit old-domain behavior or AI cross-domain forbidden terms.
  - The ordinary-system fixture families now carry explicit fixture-owned semantic profiles for library, repair, reservation, dormitory, dashboard, approval, analytics, cross-approval, and public-service coverage.
  - The old traceability fixture now carries `workflow/fixtures/fabric_trace_demo/semantic_profile.json`; health-record and online-exam coverage lives under explicit profile examples.
  - `general_system_demo` intentionally remains no-profile so selftest still proves the neutral generated-profile path requests `project_profile_pending_review`.
  - Artifact-level regressions now grep prompt manifests, material packs, chapter packets, thesis outline, figure maps, build summaries, and release summaries for old health/traceability/blockchain leakage.
  - Conflict regressions now cover no-chain medical/traceability titles, `embedded` not matching dormitory `bed`, and `question` not implying exam-question semantics without an explicit profile.
  - Remaining compatibility risk is now narrower: compatibility tables still exist for explicit legacy/profile modes, but the tested default path no longer consumes them implicitly.

## Fixture Coverage Documentation Finding

- Symptom:
  - `README.md` still stated that `workflow/fixtures/fabric_trace_demo/` was the only fixture retained in the bundle.
  - `workflow/09-testing-and-regression.md` described the fixture cold-start path but did not document the `selftest --summary` ordinary-system coverage diagnostic.
  - `workflow/06-ai-prompt-guide.md` had broken Markdown numbering around workflow regression, version governance, and AI-figure constraints.
- Root cause:
  - The ordinary-system fixture expansion and semantic-profile migration updated runtime behavior and release notes, but a small current-facing documentation pocket still reflected the older single-fixture wording.
- Fix:
  - README fixture wording now distinguishes minimal smoke fixture, ordinary-system regression fixtures, and profile examples.
  - Testing docs now describe `selftest --summary` and the expected 10-family ordinary-system coverage summary.
  - Prompt-guide numbering was normalized without changing the underlying workflow rules.

## RuoYi/Quartz SQL Finding

- Symptom:
  - A RuoYi-like project with both `sql/quartz.sql` and a business schema can have the scheduler SQL picked as the main database source.
  - `CREATE TABLE QRTZ_*` lines contain `create`, so the generic business-flow extractor can mistake DDL for workflow hints.
- Root cause:
  - Technical SQL table filtering existed only in isolated figure/semantic paths, while intake SQL selection and business-flow extraction did not share the same boundary.
- Fix in progress:
  - `tools/core/shared/sql_filters.py` now centralizes technical table detection, business table extraction, SQL scoring, and non-business SQL hint detection.
  - Intake, material extraction, semantic-profile drafting, E-R parsing, AI resource collection, and flow extraction now route through this shared boundary.
  - Selftest now includes a RuoYi-like regression fixture covering business SQL selection and Quartz filtering.
- Validation:
  - Full `python3 tools/cli.py selftest` passed with `fixture_status=0` and 10 ordinary-system fixture families.
  - Real RuoYi intake recheck now selects `sql/ry_20260417.sql`; direct Quartz extraction returns no business tables, while the business SQL still yields core `sys_*` tables.

## Windows-Native Portability Finding

- Symptom:
  - On the current Windows PowerShell environment, `python tools/cli.py version` initially failed before argument handling because `tools/cli.py` imported the figure renderer chain eagerly.
  - The immediate native dependency failure was `cairosvg -> cairocffi` not finding a Cairo DLL (`cairo-2`, `libcairo-2.dll`, etc.).
  - After lazy loading, bundle version reporting exposed a second Windows issue: Git subprocess output used the default GBK decoder and could emit background `UnicodeDecodeError` messages.
- Scope:
  - CairoSVG is only needed for SVG-to-PNG conversion in deterministic figure paths:
    - default `4.2` E-R diagram and explicit `er_figure_specs`
    - default `4.6` sequence diagram and explicit `plantuml_figure_specs`
  - AI mainline figures (`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`) do not require SVG conversion.
- Fix direction:
  - Keep CLI imports lazy so lightweight commands stay available while runtime dependencies are incomplete.
  - Replace CairoSVG conversion with a `resvg.exe`-backed runner so pure Windows users do not need GTK/Cairo DLL installation.
  - Use uv for Python environment repeatability.
  - Add Windows bootstrap/doctor scripts and move Python release preflight off hard bash dependency.
- Implemented result:
  - `tools/cli.py` now lazy-loads heavy DOCX, figure, workspace-check, and selftest modules.
  - `tools/core/shared/bundle_version.py` decodes Git subprocess output as UTF-8 with replacement.
  - `selftest --summary` reads coverage metadata from `tools/core/validation/ordinary_system_coverage.py` instead of importing full selftest/runtime chains.
  - `tools/core/figures/renderers.py` now uses `resvg.exe` for SVG-to-PNG conversion and reports missing resvg as an explicit runtime blocker.
  - renderer discovery prefers portable root-level runtime paths:
    - `runtime/jdk/bin/java.exe` and `javac.exe`
    - `runtime/node/node.exe` and `npm`
    - `vendor/resvg/resvg.exe`
  - `tools/core/runtime/bundle_sync.py` replaces the CLI release-preflight shell call to `check_bundle_sync.sh`.
  - `pyproject.toml`, `.python-version`, and `uv.lock` make the Python environment repeatable through uv.
  - `bootstrap.ps1` can hydrate a portable Windows runtime; `doctor.ps1` checks the hydrated runtime; `run.ps1` is the preferred Windows CLI wrapper.
  - `.env.example` is the committed local-environment template; real `.env` files are ignored and loaded automatically by `tools/cli.py` plus the Windows scripts.
- Validation result:
  - `uv sync --frozen` completed.
  - `bootstrap.ps1` installed local `resvg.exe`, Temurin JDK 17, Node.js, and Graphviz WASM dependencies on this machine.
  - `doctor.ps1` passed after portable runtime hydration; it warns only when `NEWAPI_API_KEY` is absent.
  - Direct reference-source rendering probes produced PNGs for both `dbdia-er` and `PlantUML` on Windows.
  - Full `uv run python tools\cli.py selftest` passed on Windows after closing cross-platform path and font-stack assertions.
- Remaining risk:
  - Full workflow release validation still depends on an actual workspace config and AI-mainline image readiness. Without `NEWAPI_API_KEY`, users must use dry-run for prompt checks or provide accepted `static_figure_specs` for AI-mainline figures.

## Financing Real-Project Validation Finding

- The selected validation target `E:\xianyu\Financing` is a completed or near-complete Hyperledger Fabric receivables-financing system.
- The project has enough local materials for workflow intake:
  - implementation documentation under `项目实现文档`
  - backend code under `backend`
  - frontend code under `frontend`
  - Fabric network and chaincode material under `fabric-financing-network`
  - manual frontend workflow/testing material under `frontend-manual-test-*`
- The validation should be run in an external workspace and under an isolated active-workspace pointer because `smoke-intake` includes `set-active-workspace`.
- Real validation result:
  - The Windows-native workflow can run this project through `smoke-intake`, semantic profile acceptance, AI figure generation, deterministic figure preparation, `release-preflight`, `release-build`, and `release-verify`.
  - The final verified DOCX was produced at `C:\Users\yz\AppData\Local\Temp\workflow_bundle_financing_workspace\word_output\thesis-workspace.docx`.
- Important quality finding:
  - The automatic semantic profile draft is not strong enough for this Fabric financing project by itself. It correctly detects a Fabric/blockchain project, but initially over-selects frontend component names such as `ActionConfirm`, `AppShell`, and `KpiStrip`, and derives only `管理员` as a role.
  - A reviewed workspace-local semantic profile is needed to represent the actual domain roles and modules: `供应商`, `核心企业`, `金融机构`, `应收账款凭证`, `确权`, `质押融资`, `风控审批`, `结算`, and lifecycle traceability.
- Figure finding:
  - The default `4.2` E-R generation does not produce a figure when a Fabric project intentionally has no central business SQL/database source.
  - For this project family, `4.2` should be explicitly configured as a ledger/world-state conceptual data model through `er_figure_specs` or replaced with an accepted static figure.
  - Once `docs/figure_specs/ledger-er.dbdia` was configured, `prepare-figures` generated the `4.2` dbdia E-R PNG and release verification passed.
