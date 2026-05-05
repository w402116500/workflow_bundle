# Structure Reorganization Blueprint

## Purpose

本文件定义 `workflow_bundle` 下一轮仓库结构重整的目标，不直接改变正式入口和行为合同，而是先给出可执行的分层蓝图、迁移顺序和兼容约束。

当前仓库已经完成了多轮“单文件内部拆分”，但新的问题变成了：

- `tools/core/` 已不再是几个单体文件，而是大量已拆出的子模块平铺在同一层目录
- `workflow/` 同时承载操作文档、配置、引用资料、fixture、skills、templates，阅读和维护入口仍不够清晰

因此下一轮工作应从“信息架构重整”开始，而不是继续随机挑一个大文件往下拆。

## Goals

1. 保持 `tools/cli.py` 和当前正式命令面稳定。
2. 让 `tools/core/` 从平铺文件集过渡到按领域分层的包结构。
3. 让 `workflow/` 的文档/资产职责边界更容易理解。
4. 在过渡期保留兼容导入面，避免一次性大搬迁打断回归链。

## Non-Goals

- 本阶段不直接重写 `tools/cli.py` 路由。
- 本阶段不直接改变 `figure_map`、`material_pack.json`、`figure_prepare_summary.json`、release summary 等输出合同。
- 本阶段不做一次性大规模 rename/move。
- 本阶段不在没有迁移 shim 的前提下打断现有 `core.*` 导入路径。

## Current Pain Points

### `tools/core/`

当前平铺问题主要体现在以下几类文件共存于同一层：

- 正式 orchestrator / façade
  - `extract.py`
  - `figure_assets.py`
  - `writing.py`
  - `document_format.py`
  - `build_final_thesis_docx.py`
- 已拆出的领域子模块
  - `extract_*`
  - `figure_assets_*`
  - `writing_*`
  - `docx_*`
  - `document_format_*`
- 运行时/校验/共享工具
  - `runtime_state.py`
  - `workspace_checks.py`
  - `release_summary.py`
  - `project_common.py`
  - `verify_citation_links.py`
  - `bundle_version.py`

这使得“我该先看哪个文件”和“哪些模块其实是同一子系统”都不够直观。

### `workflow/`

当前混合了：

- operator docs
- references
- configs
- templates
- fixtures
- skills
- scripts

这些文件本身未必有错，但目录叙事仍偏平铺，新接手成本较高。

## Target Layout

### Target `tools/core/` package layout

```text
tools/core/
  extract/
    __init__.py
    orchestrator.py
    assets.py
    discovery.py
    pack_tail.py
    screenshot_profiles.py
    screenshots.py
    sources.py
    summaries.py
  figures/
    __init__.py
    orchestrator.py
    payloads.py
    pillow.py
    renderers.py
    specs.py
    integration.py
  writing/
    __init__.py
    orchestrator.py
    packets.py
    diagnostics.py
  docx/
    __init__.py
    build.py
    assets.py
    blocks.py
    codeblocks.py
    formatting.py
    front_matter.py
    markdown_rules.py
    parser.py
    references.py
    template_mode.py
    text.py
  document_format/
    __init__.py
    facade.py
    profiles.py
    rules.py
  runtime/
    __init__.py
    runtime_state.py
    workspace_checks.py
    release_summary.py
  shared/
    __init__.py
    project_common.py
    bundle_version.py
    postprocess_paths.py
    chapter_profile.py
    code_evidence.py
    code_image_renderer.py
  validation/
    __init__.py
    selftest.py
    verify_citation_links.py
  docformat/
    __init__.py
    facade.py
    profiles.py
    rules.py
  extraction/
    __init__.py
    assets.py
    discovery.py
    pack_tail.py
    screenshot_profiles.py
    screenshots.py
    sources.py
    summaries.py
    code_evidence.py
  authoring/
    __init__.py
    chapter_profile.py
    packets.py
    diagnostics.py
    research_sidecar.py
```

### Target `workflow/` information architecture

```text
workflow/
  guides/         # operator-facing current docs
  references/     # command maps / quick refs
  configs/        # shipped config assets and profile packs
  templates/      # workspace / doc templates
  fixtures/       # smoke/selftest fixture inputs
  skills/         # bundled skills consumed by workflow stages
  scripts/        # wrapper scripts
```

说明：

- `workflow/` 第二层这次先不强制搬动文件，但后续文档应开始按这个目标结构叙事。
- `guides/` 是建议目标层，不要求本批立刻创建并迁移全部现有 `.md`。

## Mapping From Current Files

### Current `tools/core/*` to target package ownership

| Current File | Target Package |
|--------------|----------------|
| `extract.py` | `core.extraction.orchestrator` |
| `extract_assets.py` | `core.extraction.assets` |
| `extract_discovery.py` | `core.extraction.discovery` |
| `extract_pack_tail.py` | `core.extraction.pack_tail` |
| `extract_screenshot_profiles.py` | `core.extraction.screenshot_profiles` |
| `extract_screenshots.py` | `core.extraction.screenshots` |
| `extract_sources.py` | `core.extraction.sources` |
| `extract_summaries.py` | `core.extraction.summaries` |
| `figure_assets.py` | `core.figures.orchestrator` |
| `figure_assets_orchestration.py` | `core.figures.integration` |
| `figure_assets_payloads.py` | `core.figures.payloads` |
| `figure_assets_pillow.py` | `core.figures.pillow` |
| `figure_assets_renderers.py` | `core.figures.renderers` |
| `figure_assets_specs.py` | `core.figures.specs` |
| `writing.py` | `core.authoring.orchestrator` |
| `writing_packets.py` | `core.authoring.packets` |
| `writing_diagnostics.py` | `core.authoring.diagnostics` |
| `build_final_thesis_docx.py` | `core.docx.build` |
| `docx_*.py` | `core.docx.*` |
| `document_format.py` | `core.docformat.facade` |
| `document_format_profiles.py` | `core.docformat.profiles` |
| `document_format_rules.py` | `core.docformat.rules` |
| `runtime_state.py` | `core.runtime.runtime_state` |
| `workspace_checks.py` | `core.runtime.workspace_checks` |
| `release_summary.py` | `core.runtime.release_summary` |
| `reference_guides.py` | `core.figures.reference_guides` |
| `ai_image_generation.py` | `core.figures.ai_image_generation` |
| `project_common.py` | `core.shared.project_common` |
| `bundle_version.py` | `core.shared.bundle_version` |
| `postprocess_paths.py` | `core.shared.postprocess_paths` |
| `chapter_profile.py` | `core.authoring.chapter_profile` |
| `code_evidence.py` | `core.extraction.code_evidence` |
| `code_image_renderer.py` | `core.shared.code_image_renderer` |
| `selftest.py` | `core.validation.selftest` |
| `verify_citation_links.py` | `core.validation.citation_links` |

## Migration Rules

1. 先加包，不先删平铺文件。
2. 但不能直接创建与当前平铺模块同名的包目录。
   - 例如当前存在 `tools/core/extract.py` 时，直接创建 `tools/core/extract/` 会改变 `import core.extract` 的解析结果。
   - 因此本蓝图中的目标包名是“目标结构”，不是“当前批次立即可创建的目录名”。
3. 新包初期应通过 shim/rename 路径引入，不直接做一次性大搬家。
4. 当某一子系统开始正式迁移时：
   - 新位置先承接实现
   - 旧文件保留 shim / re-export
   - 回归通过后再决定是否删除旧 shim
5. 每次只迁一个子系统：
   - 先 `extract`
   - 再 `figures`
   - 再 `docx`
   - 再 `writing`
   - 最后 `runtime/shared/validation`
6. `workflow/` 文档资产的重整要晚于 `tools/core/`，避免代码和文档同时大搬迁。

## Immediate Constraint

本轮已验证一个重要约束：

- 当前仓库不能直接创建 `tools/core/extract/`、`tools/core/document_format/` 这类与现有平铺模块同名的包目录
- 否则 Python 会优先解析到包目录，破坏现有 `import core.extract` / `import core.document_format` 路径

因此后续真实迁移必须采用以下其中一种：

1. 先重命名旧平铺入口文件，再引入同名包
2. 先引入不同名目标包，再由旧入口做 shim/re-export
3. 先迁移调用方 import，再做目录切换

## Recommended Order

### Batch A: Blueprint and scaffolding

- 更新 planning/log 文档
- 创建目标包目录与 `__init__.py`
- 不改现有 import surface

### Batch B: `extract` package migration

- 把 `extract_*` 迁到 `core.extraction.*`
- 保留 `extract.py` 作为旧入口和 orchestrator shim

### Batch C: `figures` package migration

- 把 `figure_assets_*` 迁到 `core.figures.*`
- 保留 `figure_assets.py` 作为 orchestrator shim

### Batch D: `docx` + `document_format`

- 把 `docx_*` 编入 `core.docx.*`
- 把 `document_format_*` 编入 `core.docformat.*`

### Batch E: `writing`

- 把 `writing_*` 编入 `core.authoring.*`
- 再判断是否继续切 `writing.py`

### Batch F: `runtime` / `shared` / `validation`

- 最后整理 `runtime_state.py`、`workspace_checks.py`、`selftest.py`、`verify_citation_links.py` 等横切层

## Current Status Snapshot

当前工作树里，以下蓝图项已经不是“未来目标”，而是 live reality：

- `core.figures.*`
  - 已承接 figures 子系统 live implementation
  - 平铺 `figure_assets*.py` 仅保留 compatibility shim 角色
- `core.docx.*`
  - 已承接 docx 子系统 live implementation
  - 平铺 `build_final_thesis_docx.py` 与 `docx_*.py` 仅保留 compatibility shim 角色
- `core.runtime.*`
  - 已承接 `release_summary`、`postprocess_paths` 以及 `runtime_state.py` 的大部分 helper clusters
- `core.shared.*`
  - 已承接 `bundle_version`、`code_image_renderer`、`project_common` 的 live implementation

在这些基础上，下一步最值得继续按 cluster split 收口的是：

- `workspace_checks.py`
- `selftest.py`

其中 `workspace_checks.py` 当前更适合作为下一个目标，因为它仍保留着几簇边界清晰、可独立验证的 helper 逻辑：

- markdown figure/reference parsing helper
- figure integration blocking evaluation
- Chapter 5 page screenshot blocking evaluation
- style/placeholder/citation warning summary render

## Validation Requirements

结构重整阶段必须坚持低风险验证：

- `python3 -m py_compile ...`
- `python3 tools/cli.py selftest`
- `bash workflow/scripts/check_bundle_sync.sh`
- `git diff --check`

如果某一批触及 release/runtime/figure path，还应补相应定向命令。

## Decision

当前最合理的动作不是立即大搬迁，而是：

1. 先把目标结构写清楚
2. 先建包级骨架
3. 让后续每一轮迁移都挂在同一张蓝图上

这样比继续“想到哪拆到哪”更稳，也更容易让后续维护者接手。
