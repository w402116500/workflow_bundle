# Progress Log

## Scope

本文件现在只保留**当前状态**与**最近阶段性结果**，不再充当完整历史流水账。

更细的逐批实现/验证过程，统一保留在：

- `docs/workflow_optimization_log.md`

## Current Status

- Current phase: `Generalized mainline complete; current-facing docs synchronized`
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
- widened `general_system` now also has a workflow-facing applicability note:
  - `docs/workflow_generalization_strategy/14-ordinary-system-applicability-and-boundaries.md`
  - it explains which real ordinary-system families should be treated as direct-fit vs near-boundary inputs
- `task_plan.md` leftover status drift has now been closed:
  - `Generalization Batch 3` -> `complete`
  - `Generalization Batch 4` -> `complete`
  - AI figures remain documented as an explicit optional side lane, not a formal technical-diagram mainline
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
- A selective historical-explanation cleanup also landed:
  - `docs/workflow_generalization_strategy/README.md`
  - `01-generalization-roadmap.md`
  - `06-current-workflow-figure-types.md`
  - `07-why-ai-override-is-not-a-stable-primary-path.md`
  - `08-figure-tooling-plan-by-diagram-type.md`
  now all explicitly distinguish:
  - historical strategy / diagnosis / selection-process docs
  - current runtime truth and current-facing operational docs

## Latest Generalization Kickoff

- Confirmed generalized implementation docs are now complete enough to start code work:
  - `docs/workflow_generalization_strategy/10-implementation-checklist.md`
  - `docs/workflow_generalization_strategy/11-figure-reference-library-integration.md`
  - `docs/workflow_generalization_strategy/12-manual-approval-state-definition.md`
- Confirmed deterministic figure mainline and AI side-lane policy are already reflected in workflow docs and configs.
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
