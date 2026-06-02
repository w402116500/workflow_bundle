# Architecture Map

## 1. 仓库定位

`workflow_bundle` 是论文工作流 bundle，本身不承载某篇论文正文，而是提供：

- 统一 CLI 入口
- workspace 生成与接手机制
- 章节写作 packet / brief 生成
- 图件准备与图件登记
- DOCX 构建、校验、后处理
- 自带 fixture 与自测回归

论文正文真源始终在真实 workspace 的 `polished_v3/`，不在本仓库内。

## 2. 顶层目录职责

| 目录 | 角色 |
|---|---|
| `tools/` | Python CLI、核心实现、Windows 后处理兼容入口 |
| `workflow/` | 工作流文档、模板、命令地图、脚本、skills、fixture |
| `paper-reader/` | 根级 PDF 阅读 skill 镜像，供 intake/workspace 复制 |
| `paper-research-agent/` | 根级文献研究 skill 镜像，供 intake/workspace 复制 |
| `docs/` | release note、公共优化日志、历史说明、仓库梳理文档 |
| `runtime/` | 可选便携 JDK / Node.js 运行时；默认不进入 Git |
| `vendor/` | vendored 第三方运行时，如 `dbdia`、`graphviz_wasm`、PlantUML、`resvg` |
| `assets/fonts/` | 代码截图和图件渲染所需字体资源 |

## 3. 自研代码分层

### Root-Level Principle

当前 `tools/core/` 根层文件应按两类理解：

- 长期正式入口
  - 稳定代表一个顶层子系统，并保留明确 orchestration / façade 价值
- 过渡 façade
  - 当前仍保留在根层，但更像兼容敏感入口，未来可继续评估是否退役

### 3.1 CLI 编排层

- `tools/cli.py`
  - 唯一正式命令入口。
  - 负责解析子命令、调度 `tools/core/*`、处理 workspace lock，以及组织 `release-build` / `release-verify` / `postprocess` 组合链路。
  - 纯 Windows 下优先通过根目录 `run.ps1` 调用；`run.ps1` 会注入 `.env`、便携 JDK/Node 和 `vendor/resvg/resvg.exe`。

### 3.2 Workspace 生命周期层

- `tools/core/runtime_state.py`
  - 现已收口为 runtime façade/orchestrator surface
  - live helper 簇已下沉到 `tools/core/runtime/`
  - 包括 pointer/sync/lock/phase/handoff/log/resume/snapshot 等子模块

- `tools/core/project_common.py`
  - 兼容 shim；live implementation 已迁到 `tools/core/shared/project_common.py`
  - 统一 schema 常量、路径解析、workspace context 装载、默认配置骨架

- `tools/core/shared/`
  - live shared helper package
  - 当前承接：
    - `bundle_version.py`
    - `code_image_renderer.py`
    - `project_common.py`
  - `bundle_version.py` 与 `code_image_renderer.py` 已不再保留 root-level helper 文件
  - `project_common.py` 继续保留为根层共享入口名

### 3.3 Intake 与材料抽取层

- `tools/core/intake.py`
  - 识别链平台、源码路径、文档路径、技术栈、`missing_inputs`
  - 生成 workspace 初始配置与 manifest

- `tools/core/extract.py`
  - 生成 `material_pack`
  - 从源码与规划文档抽取 summary / evidence / assets
  - 派生章节资产合同、测试表、数据库表、流程图占位、截图资产

- `tools/core/extraction/`
  - live extraction helper package
  - 当前承接：
    - `assets.py`
    - `discovery.py`
    - `pack_tail.py`
    - `screenshot_profiles.py`
    - `screenshots.py`
    - `sources.py`
    - `summaries.py`
    - `code_evidence.py`
  - root-level `extract_*` helper files已退役
  - `code_evidence.py` 已不再保留 root-level helper 文件

### 3.4 章节写作编排层

- `tools/core/scaffold.py`
  - 初始化 `polished_v3/` 骨架
  - 写 `project_profile.json/.md`

- `tools/core/writing.py`
  - `prepare-outline`
  - `literature`
  - `prepare-writing`
  - `prepare-chapter` / `start-chapter`
  - `finalize-chapter`
  - `normalize-citations`
  - 核心职责是把材料包变成 chapter queue、packet、brief、review、citation audit

- `tools/core/authoring/`
  - live authoring helper package
  - 当前承接：
    - `chapter_profile.py`
    - `packets.py`
    - `diagnostics.py`
    - `research_sidecar.py`
  - root-level `writing_packets.py` 与 `writing_diagnostics.py` helper files已退役
  - `chapter_profile.py` 与 `research_sidecar.py` 已不再保留 root-level helper 文件

### 3.5 图件准备层

- `tools/core/figure_assets.py`
  - 兼容 shim；live orchestrator 已迁到 `tools/core/figures/orchestrator.py`
  - 正式图件决策器
  - 合并 AI mainline 图、static 图、ER 图、PlantUML 图
  - 维护最终 `figure_map`
  - 管理 `dbdia` / Graphviz WASM / PlantUML / resvg 的本地运行时

- `tools/core/figures/`
  - 当前除了 `orchestrator.py` / `integration.py` / `payloads.py` / `pillow.py` / `renderers.py` / `specs.py` 之外，还承接：
    - `reference_guides.py`
    - `ai_image_generation.py`
    - `page_screenshots.py`
  - `figure_assets_orchestration.py`、`figure_assets_payloads.py`、`figure_assets_pillow.py`、`figure_assets_renderers.py`、`figure_assets_specs.py` 已不再保留 root-level helper 文件
  - `reference_guides.py` 与 `ai_image_generation.py` 已不再保留 root-level helper 文件
  - `page_screenshot_assets.py` 当前仍保留为 compatibility-sensitive root-level shim

### 3.6 构建与校验层

- `tools/core/build_final_thesis_docx.py`
  - 兼容 shim；live builder 已迁到 `tools/core/docx/build.py`
  - Markdown -> DOCX 主构建器
  - 处理 donor template、目录域、书签、引用上标、图表插入、代码块图片/文本输出

- `tools/core/docx/`
  - live docx helper package
  - 当前承接：
    - `build.py`
    - `assets.py`
    - `blocks.py`
    - `codeblocks.py`
    - `formatting.py`
    - `front_matter.py`
    - `markdown_rules.py`
    - `parser.py`
    - `references.py`
    - `template_mode.py`
    - `text.py`
  - `docx_*.py` helper files已不再保留 root-level 文件

- `tools/core/document_format.py`
  - 版式 profile、图表编号格式、代码块输出风格

- `tools/core/docformat/`
  - live document-format helper package
  - 当前承接：
    - `facade.py`
    - `profiles.py`
    - `rules.py`
  - `document_format.py` 继续保留 façade
  - `document_format_profiles.py` 与 `document_format_rules.py` helper files已退役

- `tools/core/verify_citation_links.py`
  - 兼容 shim；live verification implementation 已迁到 `tools/core/validation/citation_links.py`
  - 当前根层存在的主要原因是 direct-run `--help` / script entry compatibility
  - 但官方入口已主要收敛到 `tools/verify_citation_links.py` 与 `tools/cli.py verify`

- `tools/core/workspace_checks.py`
  - 高信号发布前检查
  - `run_workspace_check(...)` 当前已收口为 façade，live helper 簇分布在 `tools/core/runtime/workspace_checks_*.py`
  - 包含 packet sync、workflow signature、workspace mutation safety、AI 图阻塞、图件集成、Chapter 5 页面截图、样式/引用告警

- `tools/core/runtime/`
  - 除 runtime-state helper clusters 之外，当前也承接：
    - `release_summary.py`
    - `postprocess_paths.py`
    - `workspace_checks_execution.py`
  - `release_summary.py` 与 `postprocess_paths.py` 已不再保留 root-level helper 文件

## 3.8 Root-Level Classification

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

### 3.7 回归层

- `tools/core/selftest.py`
  - fixture 冷启动回归
  - bundle 示例 workspace 只读保护回归
  - 可选真实 workspace release 回归

- `tools/core/validation/`
  - selftest helper/regression package
  - 当前还承接 `citation_links.py`

## 4. 脚本层定位

- `run.ps1`
  - 纯 Windows 默认 CLI 包装层。
  - 负责加载 `.env`，优先发现根级 `runtime\jdk`、`runtime\node` 与 `vendor\resvg\resvg.exe`，再执行 `uv run python tools\cli.py ...`。

- `bootstrap.ps1` / `doctor.ps1`
  - `bootstrap.ps1` 用于创建 uv 环境并补齐便携 runtime。
  - `doctor.ps1` 用于验证 uv、JDK/Node、resvg、Word COM、`.env` 和轻量 CLI 健康状态。

- `workflow/scripts/*.sh`
  - 绝大部分只是 CLI 兼容包装层。
  - 正式逻辑仍在 `tools/cli.py` / `tools/core/*`。

- 例外：
  - `check_bundle_sync.sh`
    - 检查 root mirror 和 wrapper 是否漂移
  - `sync_root_compat.sh`
    - 回刷 root 兼容镜像

## 5. 镜像与样例边界

### 5.1 Skill 镜像

以下脚本在根目录与 `workflow/skills/` 下是镜像关系：

- `paper-reader/scripts/read_paper.py`
- `paper-research-agent/scripts/research_pipeline.py`
- `paper-research-agent/scripts/research_sidecar.py`

根级镜像主要服务 `intake`/复制逻辑；workspace 内实际消费的是 `workflow/skills/*`。

### 5.2 Fixture 样例

`workflow/fixtures/fabric_trace_demo/` 是最小 smoke fixture：

- Java backend
- Go chaincode
- Vue 页面占位
- `network.sh` 启动脚本占位

它的作用是验证工作流命令链，不代表真实业务项目复杂度。

`tools/examples/health_record/` 不在当前公共 bundle checkout 中，因此 `tools/cli.py example ...` 与对应 compat launcher 不属于本 checkout 的正式可运行链路；它们只会返回明确的 unavailable-assets 提示。

### 5.3 Vendor 边界

- `vendor/graphviz_wasm`
  - 本地 dot -> svg 渲染器
- `vendor/dbdia`
  - Java/ANTLR E-R DSL 渲染器
- `vendor/plantuml`
  - PlantUML jar 运行时
- `vendor/resvg`
  - SVG -> PNG rasterizer，纯 Windows 图件链优先使用 `resvg.exe`

这些代码主要作为本地依赖运行时使用，不是 bundle 的主要业务逻辑修改区。

## 6. 运行数据流

### 6.1 新项目接入

`intake -> extract-code -> extract -> scaffold -> literature -> prepare-outline -> prepare-writing`

输出：

- `workflow/configs/workspace.json`
- `workflow/configs/project_manifest.json`
- `docs/materials/*`
- `docs/writing/*`
- `polished_v3/*`

### 6.2 已有 workspace 接手

`resume -> handoff / chapter_briefs -> check-workspace -> release-preflight -> release-build -> release-verify -> postprocess`

核心状态文件：

- `docs/workflow/handoff.json/.md`
- `docs/workflow/workflow_assets_state.json`
- `docs/workflow/workspace.lock.json`
- `docs/writing/chapter_queue.json`

### 6.3 发布链

`release-build`

- 先 `prepare-figures`
- 再构建 DOCX
- 再写 build summary

`release-verify`

- 重新走 preflight
- 重新准备图件
- 重建 DOCX
- 做引用、字段、图题、媒体段落校验

## 7. 当前高价值理解

- 真正的业务收口点不是 shell wrapper，而是 `tools/core/*`
- 这仓库最强的约束层不在 DOCX 构建器，而在 `writing.py` 和 `workspace_checks.py`
- 图件链已经不是单一 renderer，而是 “AI mainline + static + ER + PlantUML” 的统一解析器
- bundle 示例 workspace 被故意做成只读入口，真实项目必须走独立 workspace
