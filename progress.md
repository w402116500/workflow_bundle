# Progress Log

## Scope

本文件现在只保留**当前状态**与**最近阶段性结果**，不再充当完整历史流水账。

更细的逐批实现/验证过程，统一保留在：

- `docs/workflow_optimization_log.md`

## Current Status

- Current phase: `Workflow/workspace semantic isolation planning`
- Repository focus: workflow generalization implementation kickoff
- Official entrypoint remains: `tools/cli.py`
- Root-level `tools/core/` policy is now defined as:
  - 11 long-term official entrypoints
  - 1 transitional facade
- `python3 tools/cli.py selftest` now also exposes the widened ordinary-system coverage summary directly in stdout:
  - `ordinary_system_coverage_status`
  - `ordinary_system_validated_fixture_count`
  - `ordinary_system_project_families`
  - `ordinary_system_module_families`
  - `ordinary_system_pending_edge_families`
- `python3 tools/cli.py selftest --summary` is now available as a fast, read-only coverage diagnostic:
  - no full fixture/release regression run
  - prints the widened ordinary-system project-family and module-family contract directly
- The widened ordinary-system fixture contract now covers 10 project families and has no currently listed pending edge family in `selftest --summary`:
  - the previous analytics-heavy, cross-department approval, and non-campus public-service boundary families have been promoted into fixture-backed coverage
- widened `general_system` now also has a workflow-facing applicability note:
  - `docs/workflow_generalization_strategy/14-ordinary-system-applicability-and-boundaries.md`
  - it explains which real ordinary-system families should be treated as direct-fit vs near-boundary inputs
- `task_plan.md` leftover status drift has now been closed:
  - `Generalization Batch 3` -> `complete`
  - `Generalization Batch 4` -> `complete`
  - drawio-family figure generation is no longer documented as the deterministic formal mainline
  - the accepted live policy is now:
    - AI mainline for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
    - deterministic `dbdia-er` for `4.2`
    - deterministic `PlantUML` for `4.6`
- A final current-facing docs consistency sweep has now been completed across:
  - `workflow/README.md`
  - `workflow/WORKSPACE_SPEC.md`
  - `workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md`
  - `workflow/WORKFLOW_CONFIG_EXAMPLE.md`
  - `workflow/CHAPTER_EXECUTION.md`
  - `workflow/references/command-map.md`
  - `tools/README.md`
  - `docs/workflow_generalization_strategy/README.md`
  - `docs/workflow_generalization_strategy/10-14*.md`
  and no remaining current-facing contradiction was found after the planning-state close-out.
- The follow-up current-facing terminology sweep is now closed:
  - active `tools/`, `workflow/`, `docs/workflow_generalization_strategy/`, `docs/repo_orientation/`, `docs/dbdia_er_workflow_reference/`, and `docs/plantuml_workflow_reference/` no longer use the old `AI override` label
  - runtime blocker headings now report `Blocking AI mainline figure issues`
  - historical release notes and older log entries intentionally remain historical rather than being rewritten as current truth
  - validation passed with `python3 tools/cli.py selftest`; latest summary is `/tmp/workflow_bundle_selftest_c6o6puj6/selftest_summary.json`
- The follow-up review-found SQL/domain fixes are now closed:
  - single-line SQL `CREATE TABLE (...)` is parsed by top-level comma splitting instead of line splitting
  - inline and table-level `PRIMARY KEY` declarations are recognized before generic E-R relationship inference
  - SQL table comments are read from table options instead of column bodies, including `DEFAULT CHARSET ... COMMENT` and semicolons inside quoted comments
  - schema-qualified table names such as `` `demo`.`audit_log` `` are accepted
  - commented-out `CREATE TABLE` statements, `PRIMARY KEY USING BTREE (...)`, escaped SQL comments, and `记录表` labels are now covered by parser regressions
  - primary-key column comments such as `主键,编号` no longer replace the entity/attribute display label
  - AI prompt SQL-resource scanning now reuses the same table-name parser, so schema-qualified tables do not leak raw labels such as `audit_log服务`
  - online-exam SQL E-R no longer treats primary-key fields as foreign keys or emits reverse pseudo-relations
  - English AI domain detection uses word-level matching, so titles such as `Embedded Device Monitoring System` no longer trigger dormitory-domain detection via the `bed` substring
  - validation passed with `python3 tools/cli.py selftest`; latest summary is `/tmp/workflow_bundle_selftest_y8g2o7kn/selftest_summary.json`
- A selective historical-explanation cleanup also landed:
  - `docs/workflow_generalization_strategy/README.md`
  - `01-generalization-roadmap.md`
  - `06-current-workflow-figure-types.md`
  - `07-why-ai-override-is-not-a-stable-primary-path.md`
  - `08-figure-tooling-plan-by-diagram-type.md`
  now all explicitly distinguish:
  - historical strategy / diagnosis / selection-process docs
  - current runtime truth and current-facing operational docs
- A new planning batch has now been opened for workflow/workspace semantic isolation:
  - Goal: bundle core owns process orchestration, schemas, loaders, validation, review gates, and neutral fallbacks only.
  - Goal: workspace/profile data owns project semantics for figures, E-R labels, writing modules, chapter contracts, role matrices, screenshot mapping, code evidence, and literature routing.
  - `task_plan.md` now adds Phase 26-32: isolation contract, figure semantic isolation, formal writing semantic isolation, evidence/screenshot/domain-pack isolation, workspace generation and migration, isolation regression matrix, and docs/versioning/release close-out.
  - `findings.md` now records the current audit result and the accepted resolver precedence: explicit workspace semantic profile, reviewed project profile, extracted evidence, then neutral fallback.
  - No implementation changes have been made in this planning step yet.
- Full AI figure-chain validation has now passed on an isolated ordinary-system workspace:
  - `prepare-ai-figures --dry-run` prepared prompt manifest entries for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` without writing `figure_map`
  - missing AI PNGs correctly blocked `prepare-figures`
  - live `zetatechs-gemini` generation with `gemini-3.1-flash-image-preview` produced all six AI-mainline PNGs
  - `prepare-figures` registered the six AI figures as `ai-image` and retained deterministic `dbdia-er` for `4.2` plus deterministic `PlantUML` for `4.6`
  - `release-preflight -> release-build -> release-verify` passed on the generated figure set, with 8 expected figure captions found
- The full AI figure-chain validation exposed and closed one real default-merge regression:
  - workspace configs that only supplied minimal `ai_figure_specs.<fig>` overrides, such as `enabled` and `override_builtin`, did not inherit default caption/intent/reference-image metadata
  - `tools/core/figures/ai_image_generation.py` now merges built-in AI-mainline defaults before normalizing user overrides
  - `tools/core/validation/selftest_stage_ai_figures.py` now covers this minimal-spec dry-run path
- The deterministic E-R path now follows the `docs/dbdia_er_workflow_reference` display convention:
  - generic `dbdia-er` output uses Chinese entity, attribute, and relationship labels
  - SQL comments are preferred when available
  - otherwise common English database identifiers are translated into Chinese display labels
  - duplicate relationship labels are expanded in Chinese form so `dbdia` can render them safely
- A new real GitHub dormitory-management acceptance exposed and closed a split-layout intake defect:
  - before the fix, Vue `src/api` could be selected as backend, so Spring Boot controllers/entities and code evidence were missed
  - after the fix, the same project resolves as `frontend=dormitory-vue`, `backend=dormitory-java`, `frontend_framework=vue`, `backend_framework=spring-boot`
  - code evidence entries increased from 0 to 46 on the clean rerun
  - deterministic `4.2` now renders from Java entity fallback, and `4.6` renders from PlantUML
  - Java entity fallback now handles annotations and fields written on the same line, including `@TableId private ...` and `@TableField(exist=false) private ...`
  - `release-preflight -> release-build -> release-verify` passed on the clean rerun; AI drawio-family PNGs were seeded placeholders because the external AI account was out of quota during this acceptance
- AI figure preparation is now more resilient:
  - batch runs checkpoint `prompt_manifest.json` and summary after each figure instead of only at the end
  - existing dry-run/selftest PNGs are no longer adopted as formal assets
  - cached paths still require a current non-dry-run manifest entry and a valid image-quality gate
  - Gemini endpoint errors redact `key=` values before surfacing logs
- Latest full selftest after the real-project split-layout and AI recovery hardening pass:
  - `summary_json: /tmp/workflow_bundle_selftest_hjq_y3nn/selftest_summary.json`
  - `fixture_status: 0`
  - `ordinary_system_coverage_status: 0`
  - `ordinary_system_validated_fixture_count: 10`
- The follow-up review of generated `4.1 / 4.2 / 5.1` figures is now closed:
  - `4.1` and `5.1` now use AI prompt semantic allowlists derived from current-project SQL/backend/frontend resources plus domain-aware forbidden terms
  - a follow-up audit found and fixed an overfit dormitory default: library-management prompts now keep 图书/借阅/归还 as valid semantics instead of globally forbidding them, while dormitory prompts still block library-domain leakage
  - new regression assertions protect both directions:
    - `general_library_fixture` must include library-domain labels and must not include dormitory-specific prompt leakage
    - `general_dormitory_fixture` must include dormitory-domain labels and must still forbid library-domain leakage
  - Gemini empty-image responses are retried as recoverable provider failures
  - `4.2` now falls back to frontend API core entities when SQL/backend entity evidence is insufficient, and the dynamic ER output is not padded back to the archived reference canvas
  - validated real workspace: `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed`
  - repaired assets:
    - `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed/docs/images/generated_ai/fig4-1-ai.png`
    - `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed/docs/images/generated/fig4-2-er-diagram.png`
    - `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed/docs/images/generated_ai/fig5-1-ai.png`
  - `release-preflight -> release-build -> release-verify` passed after regeneration
  - `python3 tools/cli.py selftest --summary` passed with `ordinary_system_validated_fixture_count: 10`
  - latest domain-aware prompt regression: `python3 tools/cli.py selftest --summary` passed at `2026-05-10 00:57:37 +0800`
  - full selftest summary `/tmp/workflow_bundle_selftest_y3t7xsy_/selftest_summary.json` recorded `status: 0`
- A second real GitHub ordinary-system acceptance has now passed end to end:
  - source repo: `xiejiahao-715/LibraryManagementSystem`
  - family: `library-management`
  - workspace: `/tmp/workflow_bundle_acceptance_library_workspace`
  - passed chain:
    - `intake`
    - `extract-code`
    - `extract`
    - `scaffold`
    - `literature --skip-research-sidecar`
    - `prepare-outline`
    - `prepare-writing`
    - one chapter lifecycle (`start-chapter -> drafted -> polished -> reviewed`)
    - `prepare-figures`
    - `release-preflight`
    - `release-build`
    - `release-verify`
- This second real-project acceptance exposed and then closed two product-level ordinary-system regressions:
  - domain/profile drift:
    - library-management titles and evidence were being misclassified as `traceability`
    - fixed by tightening traceability token heuristics in:
      - `tools/core/extraction/assets.py`
      - `tools/core/extraction/code_evidence.py`
      - `tools/core/authoring/chapter_profile.py`
  - stale scaffold stub drift:
    - when domain/profile changed after an initial scaffold, untouched auto-generated chapter stubs could keep old required-asset numbering and break `release-build`
    - fixed by allowing `scaffold` to safely refresh chapters that are still auto-generated stubs and still in `pending/prepared`
    - landed in:
      - `tools/core/scaffold.py`
      - `tools/cli.py` (`refreshed_chapters` visibility)
      - `tools/core/selftest.py` (refreshable-stub regression coverage)
- The figure mainline decision has now been revised after real acceptance and visual review:
  - drawio-family figures are no longer treated as a stable deterministic formal mainline
  - the accepted live policy is now:
    - AI mainline for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
    - deterministic `dbdia-er` for `4.2`
    - deterministic `PlantUML` for `4.6`
  - `prepare-figures` now blocks if those six AI-mainline figures have not first been prepared through:
    - `ai_figure_specs`
    - `prepare-ai-figures`
  - the bundled AI layer now has repo-native defaults for those six figure numbers:
    - prompt-governed diagram intent
    - `override_builtin=true`
    - reference-image defaults pointing at `毕设参考图`
  - this means new workspaces no longer need to hand-write the first working AI spec just to satisfy the mainline gate
- The ordinary-system `drawio` flowchart path has now also been specialized at the template-input/template-instantiation layer instead of only relying on the generic order-flow reference skeleton:
  - `4.3` keeps a dual-decision business-processing shape
  - `4.4` now renders as a permission-gate plus processing-result flow
  - `4.5` now renders as a single-decision query/feedback flow
- The latest supermarket acceptance rerender confirms the Chapter 4 three-flow set is no longer “same template, different words” only:
  - `4.4` and `4.5` are now structurally differentiated
  - hidden reference-template rhombus text no longer leaks into the exported `4.5` PNG
  - remaining difference versus the archived campus-market order-flow reference is now mostly business-family/content difference, not stale slot mapping or export-chain drift
- The `use_case` path has now also moved beyond the thin `user_basic` fallback for ordinary-system admin projects:
  - `3.1` for the real supermarket acceptance now selects `use_case_admin_complex` instead of `use_case_user_basic`
  - `template_input` now carries auxiliary use cases plus `include/extend` relations instead of dropping them
  - the exported `3.1` PNG now shows a real complex admin use-case layout with auxiliary ellipses and dashed relation lines
- The latest figure-runtime tuning has now moved beyond fixed canvas-only sizing for active `drawio` reference templates:
  - `function_structure` and `system_architecture` no longer stop at static template-slot coordinates only
  - the live reference-template application path now:
    - recalculates `pageWidth/pageHeight`
    - redistributes active node centers from actual module/layer counts
    - clones additional template cells/edges when repeatable blocks exceed the archived reference slot count
  - the `template_input` layer also no longer truncates:
    - `system_architecture` user/frontend/backend/data items
    - `function_structure` left/right module groups
  - the practical result is that the mainline no longer hard-fails at the old reference slot ceiling when a real project exposes more modules or service boxes than the original campus-market sample
- A repository-wide old-project leakage audit has now been completed for current default workflow paths:
  - ordinary-system intake now writes an empty `chain_platform` instead of defaulting no-chain projects to `fabric`
  - ordinary-system generated manifests/configs keep `project_capabilities.blockchain=false` and empty `detected_stack.chain_sdk`
  - writing packets, material packs, AI prompt defaults, DOCX fallback keywords, and traceability-specific figure/test strings no longer leak Fabric/FISCO/health-record/tea-traceability defaults into ordinary-system artifacts
  - the final generated ordinary-system artifact grep over all 7 general fixtures found no old-project terms such as Fabric/FISCO, chaincode, health-record, tea traceability, or stale chain wording
- The old-project leakage follow-up review items are now closed:
  - deployment summaries no longer mention contract/chaincode setup unless blockchain capability is enabled
  - no-chain medical or traceability-like titles no longer route AI/deterministic payload helpers into health-record or traceability templates
  - the retired Graphviz flowchart helper functions have been physically removed from `tools/core/figures/renderers.py`
- Superseded status:
  - this drawio reference-template path has now been retired from the formal mainline
  - current drawio-family thesis diagrams use AI mainline assets prepared by `prepare-ai-figures`
  - the dynamic sizing work remains historical context only, not the active renderer path

## Latest Generalization Kickoff

- Confirmed generalized implementation docs are now complete enough to start code work:
  - `docs/workflow_generalization_strategy/10-implementation-checklist.md`
  - `docs/workflow_generalization_strategy/11-figure-reference-library-integration.md`
  - `docs/workflow_generalization_strategy/12-manual-approval-state-definition.md`
- Confirmed the current figure policy is now reflected in workflow docs and configs:
  - AI mainline for `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - deterministic `dbdia-er` for `4.2`
  - deterministic `PlantUML` for `4.6`
- Synced `docs/workflow_generalization_strategy/08-figure-tooling-plan-by-diagram-type.md` to the actual accepted mainline:
  - `drawio`: function structure / system architecture / flowchart
  - `dbdia-er`: E-R
  - `PlantUML`: sequence
  - use case remains candidate only
- Baseline checks before implementation:
  - `python3 tools/cli.py version` -> `0.7.2`
  - `python3 tools/cli.py reference-library --summary` -> `8` records (`drawio=6`, `dbdia-er=1`, `plantuml=1`)
  - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_a4hdsd3z/selftest_summary.json` (`fixture_status=0`)
- Shifted planning files from old Phase-25 maintenance framing to the new workflow generalization implementation batches.
- Batch 1 first implementation slice landed:
  - default `project_type` -> `general-system`
  - default `chapter_template_profile` -> `general-system`
  - default generated keywords -> neutral system-project keywords
  - no-strong-chain-signal fallback -> `fabric` instead of `fisco`
  - workspace / manifest templates synced to the same defaults
  - validation after the Batch 1 first slice:
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_5891cuzn/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Batch 2 first implementation slice landed:
  - intake now emits `project_capabilities.blockchain`
  - `missing_inputs` no longer forces `contracts/chaincode` unless blockchain capability is actually detected
  - extraction now suppresses default blockchain summary/assets/section generation for non-blockchain projects
  - validation after the Batch 2 first slice:
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_agfwhbom/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Batch 2 follow-up de-bias slice landed:
  - technology stack summary no longer defaults to blockchain + chain-sdk rows for ordinary projects
  - derived architecture placeholder no longer defaults to a blockchain layer for ordinary projects
  - validation after the follow-up slice:
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_3jtzzc4p/selftest_summary.json` (`fixture_status=0`)
    - `git diff --check` -> pass
- Batch 3 first neutral-system slice landed:
  - `project_profile` now falls back to `general_system` instead of forcing `generic_blockchain` when no domain-specific signal and no blockchain capability exist
  - generic module detection now distinguishes:
    - ordinary system modules
    - optional blockchain module only when `project_capabilities.blockchain=true`
  - Chapter 2/4/5 material mappings and subsection trees now use neutral system-platform / security / runtime sections for ordinary projects instead of default blockchain chapter blocks
  - `scaffold` abstract placeholders and literature-plan defaults no longer force blockchain wording for ordinary projects
  - `thesis_outline` metadata now carries `project_capabilities`, and markdown rendering exposes `blockchain_enabled`
  - `material_pack` metadata now carries `project_capabilities`, allowing downstream profile/scaffold logic to stop inferring from `chain_platform` alone
  - validation after the Batch 3 first slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/authoring/chapter_profile.py tools/core/authoring/outline_preparer.py tools/core/authoring/literature.py tools/core/scaffold.py tools/core/extraction/pack_emission.py tools/core/shared/project_common.py tools/cli.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_1arxwhup/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Batch 3 second neutral-system slice landed:
  - `scaffold` literature plan no longer infers blockchain direction from `chain_platform` alone; it now consumes the explicit blockchain capability signal from `material_pack.metadata.project_capabilities`
  - extraction asset pipeline now passes `domain_key` and `blockchain_enabled` explicitly into derived-diagram and Chapter 6 test-asset builders instead of forcing local re-detection
  - `assets.py` generic fallback domain now returns `general_system` for ordinary projects
  - ordinary-system Chapter 6 extracted assets now align with the neutral contract names:
    - `identity-test-table`
    - `core-test-table`
    - `security-test-table`
    - `core-flow-test-table`
    - `nonfunctional-test-table`
  - ordinary-system test-environment and server-software tables no longer force blockchain rows when blockchain capability is absent
  - validation after the Batch 3 second slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/scaffold.py tools/core/extraction/asset_pipeline.py tools/core/extraction/assets.py tools/core/extract.py tools/cli.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_2soiknal/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Batch 2 formal ordinary-system validation is now closed:
  - added `workflow/fixtures/general_system_demo/` as a minimal non-blockchain web/info-system fixture
  - added a `general_system_fixture` selftest stage in `tools/core/selftest.py`
  - verified the ordinary-system smoke path now keeps:
    - `project_capabilities.blockchain = false`
    - no forced `contracts` / `chaincode` missing inputs
    - no `blockchain_design` section in `material_pack`
    - `project_profile.metadata.domain_key = general_system`
    - neutral-system Chapter 6 test-asset names present
  - fixed the lingering material-pack section-order residue in `tools/core/extraction/pack_tail.py`, so non-blockchain projects no longer emit an empty `blockchain_design` section by default
  - validation after the close-out:
    - manual debug smoke path: `python3 tools/cli.py smoke-intake --project-root workflow/fixtures/general_system_demo --title "Workflow Bundle General System Fixture Debug" --out /tmp/workflow_bundle_general_system_debug2 --chain auto --min-refs 1 --max-refs 1 --skip-research-sidecar` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_4rfh9ip4/selftest_summary.json` (`fixture_status=0`)
    - `git diff --check` -> pass
- Batch 3 third neutral-system slice landed:
  - `chapter_profile.py` now recognizes ordinary-system roles/modules with a richer neutral-system vocabulary:
    - roles: `管理员 / 教师 / 学生 / 操作员 / 审核员 / 审计员`
    - modules: `用户与身份管理 / 核心业务与主数据管理 / 权限控制与审计保障`
  - `code_evidence.py` no longer falls back to `generic_blockchain` for ordinary projects; the default fallback is now `general_system`
  - neutral-system code-evidence module keywords/path preferences were expanded so normal Web/info-system fixtures can map real backend/frontend files into:
    - `identity`
    - `core`
    - `security`
  - extraction role specs were expanded so `teacher/student`-style ordinary-system roles now survive into `project_profile.roles`
  - `general_system_fixture` selftest now also asserts:
    - `project_profile.roles` keeps `管理员 / 教师 / 学生`
    - `code_evidence_pack.metadata.domain_key = general_system`
    - `code_evidence_pack.modules` includes `identity / core / security`
  - validation after the third slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/extraction/specs.py tools/core/authoring/chapter_profile.py tools/core/extraction/code_evidence.py tools/core/selftest.py tools/cli.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_19kdolkg/selftest_summary.json` (`fixture_status=0`)
- Batch 3/4 transition slice landed on builtin figure defaults:
  - `prepare-figures` no longer forces ordinary-system workspaces through traceability-flavored builtin flowchart filenames
  - `figures/orchestrator.py` now branches 4.3 / 4.4 / 4.5 flow specs by `project_profile.metadata.domain_key`
  - `traceability` keeps the legacy builtin path:
    - `fig4-3-batch-flow.png`
    - `fig4-4-record-flow.png`
    - `fig4-5-trace-flow.png`
  - ordinary-system / generic path now uses neutral filenames:
    - `fig4-3-core-flow.png`
    - `fig4-4-access-flow.png`
    - `fig4-5-feedback-flow.png`
  - `figures/renderers.py` now provides dedicated neutral-system flowchart DOT builders
  - `figures/payloads.py` default domain fallback is now also `general_system`, avoiding another silent drift back to `generic_blockchain`
  - validation after the transition slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/payloads.py tools/core/figures/renderers.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_zvyu1vtr/selftest_summary.json` (`fixture_status=0`)
    - ordinary-system fixture `figure_map` now resolves:
      - `4.3 -> docs/images/generated/fig4-3-core-flow.png`
      - `4.4 -> docs/images/generated/fig4-4-access-flow.png`
      - `4.5 -> docs/images/generated/fig4-5-feedback-flow.png`
- Batch 4 first stable-template routing slice landed on the formal deterministic mainline:
  - `prepare-figures` builtin stable figures now bind to accepted `reference_library` contracts instead of remaining pure undocumented builtins
  - current routed stable set:
    - `4.1` -> `drawio::system_architecture`
    - `4.2` -> `dbdia-er::er_diagram`
    - `4.3 / 4.4 / 4.5` -> `drawio::flowchart`
    - `5.1` -> `drawio::function_structure`
  - `FigureSpec` now carries:
    - `diagram_type`
    - `reference_record`
  - `figure_spec_hash(...)` now includes reference-library contract metadata, so stable-template contract changes invalidate old cache adoption
  - `prepare-figures` now writes these stable-template contract fields into `figure_map`:
    - `diagram_type`
    - `reference_library_id`
    - `reference_diagram_id`
    - `reference_diagram_type`
    - `reference_template_level`
    - `reference_layout_family`
  - `general_system_fixture` selftest now verifies those bindings for:
    - `4.1`
    - `4.2`
    - `4.3`
    - `4.4`
    - `4.5`
    - `5.1`
  - validation after the Batch 4 first routing slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/orchestrator.py tools/core/figures/specs.py tools/core/figures/integration.py tools/core/selftest.py tools/cli.py` -> pass
    - `python3 tools/cli.py reference-library --summary` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_1jbx4_si/selftest_summary.json` (`fixture_status=0`)
- Batch 4 second stable-template slice landed on template-input emission:
  - `prepare-figures` now emits stable `reference-template-input` sidecars under:
    - `docs/images/generated_src/*.reference-template-input.json`
  - current emitted stable set:
    - `fig4-1-architecture.reference-template-input.json`
    - `fig4-2-er-diagram.reference-template-input.json`
    - `fig4-3-core-flow.reference-template-input.json`
    - `fig4-4-access-flow.reference-template-input.json`
    - `fig4-5-feedback-flow.reference-template-input.json`
    - `fig5-1-function-structure.reference-template-input.json`
  - `figure_map` now records:
    - `reference_template_input`
  - selftest now verifies:
    - stable reference-template input sidecars exist
    - emitted sidecar `diagram_type` matches the bound stable template contract
  - validation after the Batch 4 sidecar slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_inputs.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py` -> pass
    - `python3 tools/cli.py reference-library --summary` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_76lgy8x1/selftest_summary.json` (`fixture_status=0`)
- Batch 4 third stable-template slice landed on first source instantiation:
  - stable deterministic figures now emit instantiated reference sources under:
    - `docs/images/generated_src/*.reference-instantiated.drawio`
    - `docs/images/generated_src/*.reference-instantiated.dbdia`
  - current instantiated stable set:
    - `fig4-1-architecture.reference-instantiated.drawio`
    - `fig4-2-er-diagram.reference-instantiated.dbdia`
    - `fig4-3-core-flow.reference-instantiated.drawio`
    - `fig4-4-access-flow.reference-instantiated.drawio`
    - `fig4-5-feedback-flow.reference-instantiated.drawio`
    - `fig5-1-function-structure.reference-instantiated.drawio`
  - `figure_map` now records:
    - `reference_instantiated_source`
  - selftest now verifies:
    - instantiated reference source files exist for the stable builtin set
  - validation after the Batch 4 first instantiation slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_instantiation.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_nuxq06_q/selftest_summary.json` (`fixture_status=0`)
- Batch 4 fourth stable-template slice landed on builtin PlantUML sequence integration:
  - builtin deterministic mainline now includes:
    - `4.6` -> `plantuml::sequence_diagram`
  - Chapter 4 required asset contract now includes:
    - `图4.6 关键交互时序图`
    - section `4.5.4 关键交互时序设计`
  - `chapter_profile.py` now emits `4.5.4` under Chapter 4 business-flow design so the builtin sequence figure has an explicit section landing point
  - `payloads.py` now owns the shared sequence payload generation and PlantUML source serialization path
  - `prepare-figures` now:
    - renders `docs/images/generated/fig4-6-sequence-diagram.png`
    - emits `docs/images/generated_src/fig4-6-sequence-diagram.reference-template-input.json`
    - emits `docs/images/generated_src/fig4-6-sequence-diagram.reference-instantiated.puml`
    - writes `reference_library` / template-input / instantiated-source metadata for `4.6` into `figure_map`
- Batch 5 first explicit-review-state slice landed:
  - workflow state now includes:
    - `docs/workflow/review_state.json`
  - new CLI entrypoints:
    - `python3 tools/cli.py review-state set ...`
    - `python3 tools/cli.py review-state clear ...`
  - `workspace_snapshot`, `resume`, and handoff now surface pending manual review state explicitly
  - phase classification now stops on a pending review gate before continuing chapter/release guidance
  - selftest now verifies:
    - a pending `outline_pending_review` state can be created
    - `resume --json` switches phase to `outline-review`
    - clearing the review state returns the workspace to non-pending review status
- Batch 5 second explicit-review-state slice landed:
  - automatic review-state requests now exist for:
    - `scaffold` -> `project_profile_pending_review`
    - `prepare-outline` -> `outline_pending_review`
    - `prepare-writing` -> `outline_pending_review`
    - `release-verify` -> `final_delivery_pending_review`
  - the automatic request is non-destructive:
    - if a review state is already pending, it is preserved
- Batch 5 final review-state lifecycle slice landed:
  - `finalize-chapter --status reviewed` now auto-clears the matching `chapter_review_required` gate for the same chapter
  - `release-build` now stops early when `figure_review_required` is still pending, instead of continuing toward final delivery with stale figure review debt
  - `release-verify` now preserves higher-priority pending review gates:
    - blocks on `figure_review_required`
    - blocks on `chapter_review_required`
    - only requests `final_delivery_pending_review` after those earlier review gates are cleared
  - selftest now covers the full Batch 5 lifecycle:
    - `polished -> chapter_review_required`
    - `reviewed -> review gate auto-clear`
    - `prepare-figures -> figure_review_required`
    - `release-build` blocked by figure review
    - `release-verify` blocked by figure review
    - `release-verify` later requests `final_delivery_pending_review`
  - while closing this slice, two pre-existing DOCX-build regressions that only surfaced under the new `release-verify` selftest path were fixed:
    - missing `_strip_markdown_inline_markup` import in `tools/core/docx/build.py`
    - missing `qn` / `OxmlElement` imports in `tools/core/docx/blocks.py`
  - validation after the Batch 5 final lifecycle slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/docx/build.py tools/core/docx/blocks.py tools/cli.py tools/core/selftest.py tools/core/runtime_state.py tools/core/runtime/review_state.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_6p8odv_y/selftest_summary.json` (`fixture_status=0`)
- Batch 3 fourth ordinary-system module/contract slice landed:
  - `chapter_profile.py` now treats `general_system` as a stable five-family ordinary-system template instead of a minimal three-family fallback:
    - `用户与身份管理`
    - `核心业务处理`
    - `信息发布与主数据管理`
    - `查询统计与结果反馈`
    - `权限控制与审计保障`
  - neutral-system module detection now keeps matched families first but fills out the remaining general-system family set so ordinary projects do not collapse back to a too-thin contract when source keywords are sparse
  - Chapter 4 generic flow names are now more ordinary-system oriented:
    - `核心业务处理流程`
    - `信息发布与状态维护流程`
    - `查询统计与结果反馈流程`
  - Chapter 6 generic test contracts are no longer hard-coded to `identity/core/security` only:
    - required assets now include:
      - `identity-test-table`
      - `service-test-table`
      - `content-test-table`
      - `query-test-table`
      - `security-test-table`
      - `core-flow-test-table`
      - `nonfunctional-test-table`
    - `6.2` subsection structure now follows detected neutral-system module labels and moves the core-flow summary to `6.2.6`
  - `code_evidence.py` neutral-system module specs now align with the same five-family template, keeping backend/frontend code evidence grouped by:
    - `identity`
    - `service`
    - `content`
    - `query`
    - `security`
  - `assets.py` ordinary-system test assets now emit the same five-family Chapter 6 table contract rather than the older three-table fallback
  - `general_system_fixture` selftest now verifies:
    - `code_evidence_pack.modules` includes `identity/service/content/query/security`
    - Chapter 6 table assets include the same five-family neutral-system contract
  - validation after the fourth slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/authoring/chapter_profile.py tools/core/extraction/assets.py tools/core/extraction/code_evidence.py tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_ha_i_9na/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Ordinary-system second-fixture validation landed:
  - added a second non-blockchain fixture family:
    - `workflow/fixtures/general_library_demo/`
  - the new fixture represents a different ordinary-system project family:
    - library management
    - catalog/content maintenance
    - borrow/return service flow
    - query/statistics/result feedback
  - `tools/core/selftest.py` now runs two ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
  - extracted the ordinary-system fixture regression into a reusable helper so both fixtures validate the same generalized contract:
    - no blockchain capability
    - no chain-specific missing inputs
    - no `blockchain_design` section
    - `project_profile.metadata.domain_key = general_system`
    - role detection preserved
    - code evidence modules include `identity/service/content/query/security`
    - Chapter 6 test table contracts include the five-family ordinary-system set
  - fixed a real summary-artifact issue while doing this:
    - `run_selftest()` now rewrites `selftest_summary.json` after appending the post-suite ordinary-system fixture stages, so the final summary artifact keeps both `general_system_fixture` and `general_library_fixture`
  - validation after the second ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_ovbzh0do/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
    - `git diff --check` -> pass
- Ordinary-system third-fixture validation landed:
  - added a third non-blockchain fixture family:
    - `workflow/fixtures/general_repair_demo/`
  - the new fixture represents a different ordinary-system project family:
    - repair/work-order management
    - category/content publishing
    - work-order submission and dispatch flow
    - progress query and result feedback
  - `tools/core/selftest.py` now runs three ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
    - `general_repair_fixture`
  - all three now share the same generalized ordinary-system regression helper and therefore validate the same five-family module/chapter contract
  - validation after the third ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest__m1nszkw/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
      - `general_repair_fixture_status=0`
    - `git diff --check` -> pass
- Ordinary-system fourth-fixture validation landed:
  - added a fourth non-blockchain fixture family:
    - `workflow/fixtures/general_reservation_demo/`
  - the new fixture represents another ordinary-system project family:
    - reservation/booking management
    - venue/time-slot publishing
    - reservation submission, approval, and cancellation flow
    - schedule query and result feedback
  - `tools/core/selftest.py` now runs four ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
    - `general_repair_fixture`
    - `general_reservation_fixture`
  - all four continue to share the same generalized ordinary-system regression helper and therefore validate the same five-family module/chapter contract
  - validation after the fourth ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_u7frbzh4/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
      - `general_repair_fixture_status=0`
      - `general_reservation_fixture_status=0`
    - `git diff --check` -> pass
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
- Ordinary-system fifth-fixture validation landed:
  - added a fifth non-blockchain fixture family:
    - `workflow/fixtures/general_dormitory_demo/`
  - the new fixture represents another ordinary-system project family:
    - dormitory/property management
    - room/building data maintenance and notice publishing
    - accommodation application and approval flow
    - repair dispatch/completion and complaint feedback
  - `tools/core/selftest.py` now runs five ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
    - `general_repair_fixture`
    - `general_reservation_fixture`
    - `general_dormitory_fixture`
  - all five continue to share the same generalized ordinary-system regression helper and therefore validate the same five-family module/chapter contract
  - validation after the fifth ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_nj63wcwc/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
      - `general_repair_fixture_status=0`
      - `general_reservation_fixture_status=0`
      - `general_dormitory_fixture_status=0`
    - `git diff --check` -> pass
- Ordinary-system sixth-fixture validation landed:
  - added a sixth non-blockchain fixture family:
    - `workflow/fixtures/general_dashboard_demo/`
  - the new fixture represents another ordinary-system project family:
    - dashboard/backoffice management
    - metric/widget maintenance and dashboard publication
    - warning-rule processing
    - report query/export and result feedback
  - `tools/core/selftest.py` now runs six ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
    - `general_repair_fixture`
    - `general_reservation_fixture`
    - `general_dormitory_fixture`
    - `general_dashboard_fixture`
  - all six continue to share the same generalized ordinary-system regression helper and therefore validate the same five-family module/chapter contract
  - validation after the sixth ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_at8yi8u6/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
      - `general_repair_fixture_status=0`
      - `general_reservation_fixture_status=0`
      - `general_dormitory_fixture_status=0`
      - `general_dashboard_fixture_status=0`
    - `git diff --check` -> pass
- Ordinary-system seventh-fixture validation landed:
  - added a seventh non-blockchain fixture family:
    - `workflow/fixtures/general_approval_demo/`
  - the new fixture represents another ordinary-system project family:
    - approval/workflow management
    - workflow-template and approval-node maintenance
    - application submission, approval, rejection, and resubmission flow
    - progress query and result feedback
  - `tools/core/selftest.py` now runs seven ordinary-system fixture stages:
    - `general_system_fixture`
    - `general_library_fixture`
    - `general_repair_fixture`
    - `general_reservation_fixture`
    - `general_dormitory_fixture`
    - `general_dashboard_fixture`
    - `general_approval_fixture`
  - all seven continue to share the same generalized ordinary-system regression helper and therefore validate the same five-family module/chapter contract
  - validation after the seventh ordinary-system fixture integration:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_o8i9so9n/selftest_summary.json`
      - `fixture_status=0`
      - `general_system_fixture_status=0`
      - `general_library_fixture_status=0`
      - `general_repair_fixture_status=0`
      - `general_reservation_fixture_status=0`
      - `general_dormitory_fixture_status=0`
      - `general_dashboard_fixture_status=0`
      - `general_approval_fixture_status=0`
- Ordinary-system coverage-matrix close-out landed:
  - `tools/core/selftest.py` now emits `ordinary_system_coverage_summary` into `selftest_summary.json`
  - the summary now records:
    - validated fixture count
    - covered project families
    - stable module families
    - stable Chapter 6 test-table contract
    - pending long-tail edge families
  - added a formal strategy doc:
    - `docs/workflow_generalization_strategy/13-ordinary-system-validation-coverage-matrix.md`
  - generalized-strategy index and roadmap now point at that coverage matrix as the current ordinary-system validation baseline
  - fixed a real `selftest_summary.json` artifact drift:
    - long ordinary-system regression runs previously left the final summary artifact too close to the base suite shape
    - `run_selftest()` now checkpoints the evolving summary after each ordinary-system fixture stage
    - the official fixed-out-root verification now confirms:
      - `/tmp/workflow_bundle_selftest_final_verify3/selftest_summary.json`
      - `has_general_system = true`
      - `has_coverage = true`
      - `coverage_count = 7`
    - `git diff --check` -> pass
- Batch 6 wrap-up is now closed:
  - workflow-facing docs now expose the explicit review-state runtime as a formal user-facing contract, not just an internal implementation detail
  - `WORKSPACE_SPEC.md` now includes:
    - `workflow_state.review_state_json`
    - automatic review-request points
    - release gating semantics for `figure_review_required` / `chapter_review_required`
  - `WORKSPACE_CONFIG_FIELD_REFERENCE.md` now explains:
    - `review_state_json`
    - supported review types
    - `review-state set/clear` commands
  - `workflow/README.md`, `workflow/references/command-map.md`, and `workflow/CHAPTER_EXECUTION.md` now describe:
    - explicit review-state commands
    - chapter/figure/final-delivery review gates
    - the fact that release commands now respect pending figure/chapter review debt
  - validation after the Batch 6 wrap-up:
    - `python3 tools/cli.py reference-library --summary` -> `8` workflow-ready records
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_4_iuoejz/selftest_summary.json` (`fixture_status=0`)
    - `bash workflow/scripts/check_bundle_sync.sh` -> pass
    - `git diff --check` -> pass
    - otherwise the relevant command raises the first matching manual gate
  - selftest now verifies automatic `outline_pending_review` requests from:
    - `prepare-outline`
    - `prepare-writing`
- Batch 5 third explicit-review-state slice landed:
  - automatic review-state requests now also exist for:
    - `prepare-figures` -> `figure_review_required`
    - `finalize-chapter --status polished` -> `chapter_review_required`
  - this means the two highest-frequency human review checkpoints are now explicit runtime gates rather than pure operator convention
  - selftest now verifies:
    - `prepare-figures` automatically requests `figure_review_required`
    - `finalize-chapter --status polished` automatically requests `chapter_review_required`
  - selftest now verifies `4.6` in the ordinary-system fixture alongside `4.1 / 4.2 / 4.3 / 4.4 / 4.5 / 5.1`
  - validation after the Batch 4 builtin PlantUML slice:
    - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/payloads.py tools/core/figures/template_inputs.py tools/core/figures/template_instantiation.py tools/core/figures/orchestrator.py tools/core/authoring/chapter_profile.py tools/core/authoring/packet_builder.py tools/core/selftest.py tools/core/validation/selftest_stage_packets.py tools/core/validation/selftest_stage_chapter_packets.py tools/cli.py` -> pass
    - `python3 tools/cli.py reference-library --summary` -> pass
    - `python3 tools/cli.py selftest` -> `/tmp/workflow_bundle_selftest_8jsomsx1/selftest_summary.json` (`fixture_status=0`)
- Batch 4 fifth stable-template policy slice landed on candidate use-case exclusion:
  - the default builtin deterministic mainline now has an explicit negative guard for `3.1` use-case
  - `general_system_fixture` selftest now asserts that builtin `3.1`:
    - does **not** bind `reference_library_id`
    - does **not** emit `reference_template_input`
    - does **not** emit `reference_instantiated_source`
  - this turns the current policy from “doc decision only” into a regression-protected runtime rule:
    - use-case templates remain candidate-only until explicitly promoted later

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

- A third real GitHub ordinary-system acceptance (`supermarket-billing`) has now been rerun after the `reference-source` cutover specifically to verify visual fidelity instead of only pipeline success.
- The `drawio` `reference-source` mainline now also applies reference-oriented output normalization for final PNG artifacts:
  - clone and mutate real reference `.drawio` templates
  - render from instantiated source
  - crop white margins from local raster output
  - normalize final PNG canvas to the native reference export size when a reference PNG exists
- This materially reduced the visual gap between generated and reference diagrams on the third real project, especially for:
  - `4.1` system architecture
  - `4.3` flowchart
  - `5.1` function structure
  - `3.1` use case
- Current status after the third real-project rerun:
  - pipeline correctness: end-to-end green
  - visual fidelity: materially improved and reference-sized, but still not pixel-identical to drawio native export for every drawio family

- Historical intermediate step: the `drawio` deterministic mainline had been cut over from local Python simulation to true native export:
  - `.reference-instantiated.drawio`
  - `drawio-desktop --export --format png/svg`
  - final `png`
- At that intermediate stage, the bundle treated `drawio-desktop` as a formal vendored/native runtime similar in spirit to:
  - vendored `dbdia + Graphviz WASM`
  - vendored `PlantUML`
- Verified live with a working desktop binary on two real ordinary-system acceptance workspaces:
  - `/tmp/workflow_bundle_acceptance_supermarket_workspace`
  - `/tmp/workflow_bundle_acceptance_library_workspace`
- For the supermarket acceptance workspace, `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` were forced through a fresh native drawio export rerender and then passed `release-verify`.
- The library acceptance workspace also passed `prepare-figures` and `release-verify` on the native drawio path after clearing a stale lock left by an earlier interrupted run.
- At that intermediate stage, vendored bootstrap was also closed on the repo-local path:
  - `WORKFLOW_DRAWIO_DESKTOP_DEB=/tmp/drawio_native_probe/drawio-amd64-29.7.9.deb`
  - `WORKFLOW_DRAWIO_DESKTOP_BIN` unset
  - `rm -rf vendor/drawio_desktop/runtime`
  - `prepare-figures` restored `vendor/drawio_desktop/runtime/opt/drawio/drawio`
  - the same supermarket acceptance workspace then passed `release-verify` without injecting an external drawio binary
- This intermediate drawio native-export path has since been superseded by the AI mainline cleanup:
  - drawio-family executable rendering is no longer formal
  - `drawio-desktop` bootstrap/export helpers have been removed from the active renderer layer
- The `PlantUML` sequence-diagram Chinese PNG corruption on the third real acceptance workspace has now been fixed.
  - Root cause: the `.puml` and emitted `.svg` both contained valid Chinese text, but the `PlantUML SVG -> PNG` step still used generic `sans-serif`, so CairoSVG selected a non-CJK fallback and rasterized tofu blocks.
  - Fix: `tools/core/figures/renderers.py` now patches the emitted PlantUML SVG before PNG rasterization and injects a host-available CJK font stack, currently preferring `WenQuanYi Zen Hei`.
  - Validation:
    - forced rerender of `4.6` in `/tmp/workflow_bundle_acceptance_supermarket_workspace`
    - repaired output: `docs/images/generated/fig4-6-sequence-diagram.png`
    - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json` passed after the fix
- The `5.1` function-structure anomaly reported right after the sequence-diagram repair was resolved by forcing a clean rerender from the current instantiated source.
  - Diagnosis:
    - the current `.reference-instantiated.drawio` already had retired template slots cleared
    - the bad image state was not reproduced once `5.1` was removed from `figure_map` and regenerated
  - Validation:
    - forced rerender of `5.1` in `/tmp/workflow_bundle_acceptance_supermarket_workspace`
    - repaired output: `docs/images/generated/fig5-1-function-structure.png`
    - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json` passed after the rerender
- The active `5.1` function-structure template path has now also had a real line-geometry correction:
  - when visible left/right module counts were below the original template capacity, the live layout had been collapsing branch span directly to visible centers
  - this made `e_admin_branch` / `e_user_branch` much shorter than the reference family and left the title connector visually off relative to the main horizontal branch
  - the active layout now keeps branch span anchored to the reference-capacity baseline and explicitly realigns:
    - `e_title_vertical`
    - `e_title_to_branch`
    - `e_title_branch`
    around the same computed branch center
  - a forced `5.1` rerender on the supermarket acceptance workspace now produces branch-line geometry much closer to the archived reference template
- An initial AI side-lane recovery probe with `qwen-image-2.0` has now been completed on the third real acceptance workspace:
  - provider path: `zetatechs-openai-image`
  - model: `qwen-image-2.0`
  - test figure: builtin `5.1` function structure with `override_builtin=true`
  - input mode: prompt + frozen reference PNG
  - the repo AI image path now supports:
    - prompt-only OpenAI-image-compatible generation via `/v1/images/generations`
    - prompt + reference image generation via `/v1/images/edits`
  - result: `prepare-ai-figures --fig 5.1 --force` succeeded and emitted:
    - `docs/images/generated_ai/fig5-1-ai.png`
    - prompt manifest
    - prepare summary
- The drawio-family formal mainline has now been switched from deterministic drawio execution to required AI figure preparation:
  - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` now require `prepare-ai-figures` before `prepare-figures`
  - `4.2` remains on `dbdia-er`
  - `4.6` remains on `PlantUML`
  - `prepare-figures` blocks early when required AI assets are missing
  - bundle and ordinary-system selftest fixtures now seed offline AI placeholders and verify AI registration through `prepare-figures`
  - old selftest assumptions that static drawio-family specs must resolve to `static-image` have been replaced with AI-mainline assertions
  - validation is green:
    - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_vtjtguse/selftest_summary.json`
- The follow-up cleanup has now removed the drawio executable path from the formal runtime surface:
  - `tools/core/figures/renderers.py` no longer contains `drawio-desktop` download/bootstrap/export helpers
  - explicit `.drawio` `reference-source` rendering now fails with a policy message that points to `prepare-ai-figures` or `static_figure_specs`
  - current-facing docs no longer instruct `WORKFLOW_DRAWIO_DESKTOP_DEB` or `vendor/drawio_desktop/runtime` recovery
  - `.gitignore` now guards `vendor/drawio_desktop/` if old local runtime artifacts reappear
  - validation is green:
    - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_m1whk1pn/selftest_summary.json`
- The AI figure mainline now has a hard white-background black-text prompt policy:
  - `prepare-ai-figures` appends the same `technical-diagram-v2-white-bg-black-text` contract to both default prompts and `prompt_override`
  - reference images may guide layout, diagram method, node density, frame style, and line style only; current project semantics still come from `caption` / `intent` / `diagram_type` / `style_notes`
  - the contract blocks color drift, in-image captions, page headers/footers, watermarks, and stale reference text such as old system names, old module names, or old figure titles
  - regression coverage checks the reference-guide path, default minimal spec path, and `prompt_override` path so future AI diagram prompts do not silently bypass the contract
  - `release-preflight` / `prepare-figures` now treat existing AI PNGs as stale unless `prompt_manifest.json` records the current non-dry-run `spec_hash` and prompt contract version, so old outputs cannot be reused after policy changes
- The AI figure readiness layer now also rejects placeholder-style or invalid image files:
  - the real dormitory-management workspace initially had six `960x640` / 7-8 KB `generated_ai` files marked as adopted, which was incorrect
  - `prepare-ai-figures`, `prepare-figures`, and `release-preflight` now validate real image bytes by size, dimensions, near-blank ratio, luminance variance, and PNG format normalization
  - dry-run/selftest images can no longer be promoted to formal `adopted` assets without a real generation run
  - after quota refill, `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed` regenerated all six AI-mainline figures as true `1264x848` PNGs, then passed `prepare-figures`, `release-preflight`, `release-build`, and `release-verify`
  - full `python3 tools/cli.py selftest` is green again with `/tmp/workflow_bundle_selftest_f9qeaveh/selftest_summary.json`
- A new real GitHub ordinary-system regression has now been run against `lsgwr/spring-boot-online-exam`:
  - project clone: `/tmp/workflow_bundle_real_online_exam_project`
  - workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
  - `smoke-intake` detected Vue frontend, Spring Boot backend, and `doc/sql/exam.sql`; the only declared missing input was the expected absent design document category.
  - The first AI dry-run exposed raw exam-domain resources such as `exam_record`, `question_type`, and `hibernate_sequence` in prompt semantics.
  - The fix extends ordinary-system semantic localization for exam/question resources and blocks technical sequence tables from AI prompt and E-R fallback.
  - The same real project also exposed `dbdia-er` fragility when SQL column/table comments were long Chinese descriptions with commas or `-` separated ID text; E-R labels are now compacted and SQL-backed E-R output is capped to core entities, fields, and relationships.
  - Validation after fixes:
    - `prepare-ai-figures --dry-run --force`
    - `prepare-ai-figures --force`
    - `prepare-figures`
    - `release-preflight`
    - `release-build`
    - `release-verify`
  - Final release artifact: `/tmp/workflow_bundle_real_online_exam_workspace/word_output/thesis-workspace.docx`
- The same online-exam regression workspace has now been used to close the `5.1` function-structure layering issue:
  - Problem: `5.1` can be generated as a four-layer diagram even though the accepted thesis function-structure graph should only have three layers.
  - Fix: the default `5.1` AI contract now requires exactly three layers: system name, first-level function modules, and child function items.
  - The prompt explicitly forbids role/user/technology/data/permission/extra grouping layers.
  - The real workspace regenerated all six AI-mainline figures after the prompt hash changed, then passed `check-workspace`, `prepare-figures`, `release-preflight`, `release-build`, and `release-verify`.
  - New `5.1` asset: `/tmp/workflow_bundle_real_online_exam_workspace/docs/images/generated_ai/fig5-1-ai.png`
- Workflow/workspace semantic isolation implementation has started:
  - Added `tools/core/shared/semantic_profile.py` as the common loader/resolver for workspace-owned domain semantics.
  - `workspace.json` templates and generated configs now include `semantics.profile_json`, `semantics.profile_md`, and `enable_builtin_domain_packs=false`.
  - `intake` creates `docs/writing/semantic_profile.json|md`; `extract` now fills the profile from SQL/API/page/role/flow evidence when the profile is still blank.
  - AI figure prompt defaults and E-R generation now prefer workspace semantic profile labels, aliases, priorities, columns, relationships, and forbidden terms.
  - Writing project-profile generation now accepts workspace semantic profile roles/modules/domain and keeps custom domains on the general-system asset contract unless explicitly configured.
  - Current-facing docs now state that new project-family semantics belong in workspace profile data, not workflow core code.
- Workflow/workspace semantic isolation implementation has now advanced to the evidence/review-gate slice:
  - `extract` now generates or loads `semantic_profile.json` before refreshing `code_evidence_pack`, so Chapter 5 code modules follow workspace semantics instead of old title/domain defaults.
  - Generated semantic profiles now carry `metadata.review_status=pending_review` and request `project_profile_pending_review`.
  - `review-state clear` accepts an extract-generated semantic profile by marking it `reviewed` and clearing `review_required`.
  - Legacy health-record/traceability screenshot rules, code-evidence module specs, literature query expansion, and domain detection are gated behind explicit workspace profile data or `semantics.enable_builtin_domain_packs=true`.
  - Selftest assertions now cover profile-driven code evidence, no legacy health/traceability code modules, and generated-profile review state.
  - Targeted probes already passed:
    - `/tmp/workflow_bundle_probe_general3_043se54o/general_system_fixture_workspace`
    - `/tmp/workflow_bundle_probe_library2_zwgemmpm/general_library_fixture_workspace`
  - Syntax validation passed for the semantic-profile, extract, CLI, and selftest changes.
  - `git diff --check` passed.
  - Full `python3 tools/cli.py selftest` passed:
    - summary: `/tmp/workflow_bundle_selftest_zxxk5fpi/selftest_summary.json`
    - fixture_status: `0`
    - ordinary_system_coverage_status: `0`
    - ordinary_system_validated_fixture_count: `10`
  - Remaining follow-up is no longer a default-path blocker: physical migration of legacy compatibility packs plus deeper packet/role-matrix/screenshot/literature isolation regressions.
- Local checkpoint committed:
  - commit: `d09abdb workflow: isolate workspace semantic profiles`
- Next isolation slice started and implemented:
  - `semantics.enable_builtin_domain_packs=true` now emits a non-blocking compatibility warning from `extract`, `check-workspace`, and release preflight.
  - The warning states that builtin domain packs are only for historical health-record/traceability compatibility workspaces or fixtures, not new ordinary-system semantics.
  - Added a targeted selftest assertion for warning visibility.
  - Validation passed:
    - `python3 -m py_compile tools/core/shared/semantic_profile.py tools/core/extract.py tools/cli.py tools/core/runtime/workspace_checks_execution.py tools/core/runtime/workspace_checks_report.py tools/core/workspace_checks.py tools/core/selftest.py`
    - targeted `_run_intake_detection_stage(...)` probe with 20 assertions
  - Committed as `02bb700 workflow: warn on builtin domain packs`.
- Next physical-migration slice completed:
  - Added `tools/core/extraction/compatibility_domain_packs.py`.
  - Moved legacy role ordering plus traceability module-mapping/security-risk specs out of generic `tools/core/extraction/specs.py`.
  - `tools/core/extract.py` and `tools/core/extraction/assets.py` now explicitly import those compatibility-domain packs.
  - Behavior is intentionally unchanged; this makes the legacy extraction-pack callers visible and keeps the generic specs file closer to neutral extraction rules.
  - Validation passed:
    - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extraction/assets.py tools/core/extract.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
    - `python3 tools/cli.py selftest`
      - summary: `/tmp/workflow_bundle_selftest_smb1hb81/selftest_summary.json`
      - fixture_status: `0`
      - ordinary_system_coverage_status: `0`
      - ordinary_system_validated_fixture_count: `10`
  - Committed as `ce85600 workflow: split extraction compatibility packs`.
- Next screenshot-registry physical-migration slice completed:
  - Added `tools/core/figures/screenshot_compatibility_packs.py`.
  - Moved the Chapter 5 legacy health-record/traceability screenshot filename registry out of generic `tools/core/figures/page_screenshots.py`.
  - `page_screenshots.py` now keeps staging/target resolution logic and imports compatibility registry data explicitly.
  - Validation passed:
    - `python3 -m py_compile tools/core/figures/screenshot_compatibility_packs.py tools/core/figures/page_screenshots.py tools/core/extraction/screenshots.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `e2bd9bb workflow: split screenshot compatibility packs`.
- Next figure-payload physical-migration slice completed:
  - Added `tools/core/figures/domain_compatibility_payloads.py`.
  - Moved health-record/traceability use-case, PlantUML sequence, and architecture payload functions out of generic `tools/core/figures/payloads.py`.
  - `payloads.py` now keeps generic payload construction plus explicit compatibility calls for gated old-domain workspaces.
  - Validation passed:
    - `python3 -m py_compile tools/core/figures/domain_compatibility_payloads.py tools/core/figures/payloads.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `668cba7 workflow: split figure compatibility payloads`.
- Next chapter-profile physical-migration slice completed:
  - Added `tools/core/authoring/chapter_compatibility_packs.py`.
  - Moved health-record/traceability chapter module definitions, required asset contracts, default core flows, and Chapter 5 screenshot requirements out of generic `tools/core/authoring/chapter_profile.py`.
  - `chapter_profile.py` now keeps neutral profile derivation and explicitly delegates historical health-record/traceability chapter contracts to the compatibility pack.
  - Neutralized the unknown-domain fallback test-table names so it no longer emits old traceability-oriented `batch/trace/regulator` table contracts.
  - Validation passed:
    - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `329515d workflow: split chapter compatibility packs`.
- Next role-responsibility physical-migration slice completed:
  - Moved legacy health-record/traceability role responsibility rows out of `tools/core/extraction/assets.py` and `tools/core/extraction/summaries.py`.
  - `tools/core/extraction/compatibility_domain_packs.py` now owns `ROLE_RESPONSIBILITY_ROWS` and `compatibility_role_matrix_rows(...)`.
  - Generic extraction asset/summary modules now call the compatibility helper and keep only neutral role-row fallback behavior.
  - Validation passed:
    - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/assets.py tools/core/extraction/summaries.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `385f49a workflow: split role responsibility packs`.
- Next role-alias physical-migration slice completed:
  - Moved legacy health-record/traceability role patterns and role alias groups out of `tools/core/extraction/specs.py`.
  - `tools/core/extraction/compatibility_domain_packs.py` now owns `LEGACY_ROLE_PATTERNS` and `LEGACY_ROLE_ALIAS_GROUPS`.
  - `specs.py` now exposes `GENERAL_ROLE_PATTERNS`, `GENERAL_ROLE_ALIAS_GROUPS`, and behavior-preserving combined `ROLE_PATTERNS` / `ROLE_ALIAS_GROUPS`.
  - Validation passed:
    - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extract.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `7a1c39f workflow: split role alias packs`.
- Next chapter-profile hint physical-migration slice completed:
  - Moved legacy domain-detection token groups, role alias pairs, and Chapter 5 screenshot-ranking hint rules out of `tools/core/authoring/chapter_profile.py`.
  - `tools/core/authoring/chapter_compatibility_packs.py` now owns `LEGACY_DOMAIN_TOKEN_GROUPS`, `LEGACY_ROLE_ALIAS_PAIRS`, and `CHAPTER5_LEGACY_MODULE_SCORE_RULES`.
  - `chapter_profile.py` now imports those compatibility hints explicitly and keeps behavior unchanged until profile-driven activation is wired.
  - Validation passed:
    - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 59 assertions
    - `python3 tools/cli.py selftest --summary`
  - Committed as `8c89b5a workflow: split chapter compatibility hints`.
- Role-alias activation gate completed:
  - `tools/core/extraction/specs.py` now exposes `role_patterns(...)`, `role_alias_groups(...)`, and `page_role_candidates(...)` helpers with `include_legacy=False` by default.
  - `extract` / `section_inputs` now enable legacy health-record/traceability role patterns, page-role candidates, and alias groups only when the workspace has an explicit legacy semantic profile domain or `enable_builtin_domain_packs=true`.
  - Added selftest assertions proving default ordinary-system extraction does not activate legacy `patient/doctor/producer` page roles, while explicit legacy mode still preserves compatibility roles.
  - Validation passed:
    - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extraction/summaries.py tools/core/extraction/section_inputs.py tools/core/extract.py tools/core/selftest.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 61 assertions
    - `python3 tools/cli.py selftest --summary`
- Chapter-profile hint activation gate completed:
  - `derive_roles(...)` now keeps legacy health-record/traceability alias pairs disabled by default and enables them only for explicit legacy semantic profile domains or builtin domain packs.
  - Chapter 5 screenshot compatibility requirements and legacy trace-ranking hints now require `include_legacy_hints`; ordinary systems no longer inherit old traceability screenshot priority from static imports.
  - Added selftest assertions proving default ordinary systems do not derive `患者/医生/生产方` from `patient/doctor/producer`, while explicit legacy mode still preserves compatibility aliases and trace screenshot ordering.
  - The targeted regression initially exposed missing English `patient` / `doctor` aliases in explicit legacy mode; those aliases were added to the compatibility pack rather than the neutral profile path.
  - Validation passed:
    - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py tools/core/selftest.py`
    - targeted `_run_general_system_fixture_stage(...)` probe with 65 assertions
    - `python3 tools/cli.py selftest --summary`
