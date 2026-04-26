# Changelog

本文件从 `0.5.0` 开始维护结构化版本记录，当前最新版本为 `0.6.5`。
更早的历史提交与中文 milestone tag 仍然存在于 Git 历史中，但未形成统一 changelog；从当前版本起，正式 release 以语义化版本号为准。

## [0.6.5] - 2026-04-26

### Added

- 新增 bundle 内置模板资产 `workflow/templates/docx/cqcst-undergrad-template.docx`，并附带说明文件。
- `sync-workflow-assets` 现会同步 `workflow/templates/docx/*` 到 workspace，本地工作区可以直接消费内置学校模板。
- `cqcst-undergrad-zh` 现在默认引用内置模板，无需再手工指定 `template_docx`。

### Changed

- 模板封面回填增强：`document_format.front_matter.cover_pages.cn/en` 现可回填中英文封面的标题、学院/School、专业班级、学号、姓名、导师和日期。
- 自测新增 bundled CQCST 模板分发与构建回归，验证默认模板可被同步、封面字段可被覆盖、源模板不会被构建过程改写。
- 当前 bundle 正式版本提升为 `0.6.5`。

## [0.6.4] - 2026-04-26

### Added

- 新增 `cqcst-undergrad-zh` 文档格式 profile，用于重庆城市科技学院本科毕业论文（设计）模板化交付。
- 新增 `document_format.template_docx` / `template_body_style_source=workflow` 模板母版模式，支持保留学校封面、英文封面、原创性声明、节结构和页码规则，同时让正文继续采用工作流稳定段落样式。
- 新增 `static_figure_specs` 与 `er_figure_specs.<fig>.render_options`，支持显式接管静态图件和按图号微调 `dbdia-er` 布局。
- 新增参考文献来源审计配置示例，鼓励工作区记录知网、维普等可检索来源证据。

### Fixed

- 修复模板 DOCX 自带书签 ID 与参考文献 bookmark 冲突后，Word 终排出现“错误!未找到引用源”的问题。
- 修复 Markdown 参考式图片在 DOCX 导出、工作区检查和自测中的识别缺口。
- 增强图表编号校验，阻断 `图/表 x.x.x` 这类三级编号进入最终文档。

### Changed

- 参考文献默认渲染调整为中文紧凑格式，例如 `[1]作者.题名[J].期刊,年份,卷(期):页码.`。
- `release-verify`、Windows postprocess 与 final summary 现在会检测重复 bookmark ID、缺失引用 bookmark 和 Word 本地化错误引用字段。
- 当前 bundle 正式版本提升为 `0.6.4`。

## [0.6.3] - 2026-04-20

### Added

- 新增仓库级 [AGENTS.md](AGENTS.md)，明确 contributors 在本仓库中的结构、常用命令、测试入口、编码风格与提交/PR 约定。

### Changed

- 当前 bundle 正式版本提升为 `0.6.3`。

## [0.6.2] - 2026-04-20

### Fixed

- 修正 `prepare-ai-figures` 与 `prepare-figures` 的职责边界，避免 AI 资产准备阶段直接改写 `workspace.json.figure_map`，并改由 `prepare-figures` 作为唯一正式登记入口。
- 修正 `check-workspace` / `release-preflight` 对 AI override、deterministic figure runtime 与图件集成状态的阻断提示，避免只返回笼统失败而缺少可执行原因。
- 修正 standalone `workflow_bundle` 仓库运行 `check_bundle_sync.sh` 时误把缺少父仓兼容镜像当成同步失败的问题。

### Changed

- `tools/core/figure_assets.py` 新增最终图件解析层，统一把确定性图件、已准备好的 AI override 与当前 spec 解析成正式 `figure_map`。
- `tools/core/ai_image_generation.py` 现会显式区分：
  - guide 缺失/过期
  - builtin 图号未声明 `override_builtin`
  - AI PNG 尚未准备完成
- `tools/core/workspace_checks.py` 与 `tools/core/release_summary.py` 现会输出：
  - `ai_figure_blocking_entries`
  - `figure_runtime_entries`
  - 基于当前 spec 解析出的图件集成阻塞项
- `tools/core/selftest.py` 新增回归覆盖，明确验证：
  - `prepare-ai-figures` 不直接写 `figure_map`
  - AI PNG 准备完成后需再执行 `prepare-figures`
  - 删除旧 `figure_map` 条目后仍能基于当前 spec 正确解析图件
  - vendored `dbdia-er` / `PlantUML` 运行时阻塞项会被明确暴露
- `tools/README.md`、`workflow/09-testing-and-regression.md` 与本次 release note 已同步到新的图件登记语义与回归要求。
- 当前 bundle 正式版本提升为 `0.6.2`。

## [0.6.1] - 2026-04-18

### Fixed

- 将 `workflow/configs/current_workspace.json` 与 `workflow/configs/current_project_manifest.json` 明确收口为 bundle 示例实例，阻断对示例配置执行 `set-active-workspace`、`extract`、`refresh-handoff`、`clear-lock` 及其他变更型命令。
- 阻断 `workspace_root` 仍落在 `workflow_bundle/` 仓库内的 in-repo workspace 继续写回公共 bundle，避免新项目把 handoff、execution log 与配置状态污染进公开仓库。

### Changed

- `resume`、handoff 与 `check-workspace` 现显式输出：
  - `workspace_mutation_safety`
  - `workspace_mutation_reason_codes`
  - 针对 blocked 配置的迁移提示与推荐下一步命令
- `tools/core/selftest.py` 新增 bundle 示例配置只读回归，覆盖：
  - 只读 `resume`
  - 被拒绝的 `set-active-workspace`
  - 被拒绝的 `extract`
  - `check-workspace` 的 mutation blocking 输出
- `workflow/README.md`、`workflow/MIGRATION.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/references/command-map.md` 与 `workflow/07-current-project-execution-checklist.md` 已同步收口为“示例配置只读、真实项目必须先 `intake`”的正式文档口径。
- `.gitignore` 新增 `docs/workflow/`，避免 bundle 根目录运行时状态产物误入版本库。
- 当前 bundle 正式版本提升为 `0.6.1`。

## [0.6.0] - 2026-04-18

### Added

- 新增 `python3 workflow_bundle/tools/cli.py prepare-reference-guides`，将参考图规范抽取收口为正式 CLI 阶段。
- 新增 `tools/core/reference_guides.py`，提供 `reference_extraction` / `reference_guide_specs` 的解析、guide 产物生成、缓存与依赖校验。
- 为 `prepare-reference-guides` 新增 `guide_type=function_structure` 的正式抽取提示与回归覆盖。
- 新增 `docs/releases/v0.6.0.md`，记录本次 minor 版本发布说明。

### Changed

- 对 `use_case`、`architecture`、`flowchart`、`function_structure` 这类 AI 技术图，文档与模板现统一推荐先把参考资产冻结到 `docs/images/reference_guides_src/`，再抽取 `reference_guides`。
- `workflow/06-ai-prompt-guide.md` 新增传统分层架构图、传统流程图、传统系统功能结构图的 guide 驱动模板，并明确 `ER` 图通常继续走 `dbdia-er`。
- `workflow/WORKSPACE_SPEC.md`、`workflow/templates/workspace-config.template.json` 与 `workflow/configs/current_workspace.json` 新增：
  - `reference_extraction`
  - `reference_guide_specs`
  - `plantuml_figure_specs`
  - `ai_figure_specs.<fig>.reference_guides`
- `workflow/configs/current_workspace.json` 与 `workflow/templates/workspace-config.template.json` 新增稳定 guide source 的官方示例写法。
- `python3 workflow_bundle/tools/cli.py version` 现显式输出 `suggested_tag`、`tag_exists` 与 `tag_commit`，避免把 `VERSION` 推导出来的目标 tag 误判成仓库里已存在的 tag。
- `prepare-figures` 对 `plantuml` / `dbdia-er` 渲染链统一校验 sidecar，并为 vendored PlantUML 自动选择 Java 11+ 运行时。
- 当前 bundle 正式版本提升为 `0.6.0`。

## [0.5.2] - 2026-04-18

### Fixed

- 修复 `tools/core/figure_assets.py` 中 generic `dbdia-er` E-R fallback 的关系命名逻辑，避免在多外键/多关系场景下生成重复关系名并导致 `dbdia` 报 `can not be defined again`。

### Changed

- `tools/core/selftest.py` 新增多关系 generic E-R fallback 回归断言，覆盖通用 `dbdia-er` 渲染链的唯一性约束。
- 当前 bundle 正式版本提升为 `0.5.2`。
- 新增 `docs/releases/v0.5.2.md`，记录本次补丁版发布说明。

## [0.5.1] - 2026-04-18

### Fixed

- 修复 `tools/core/bundle_version.py` 中 `latest_semver_tag` 的选择逻辑，避免在中文 milestone tag 与 semver tag 混排时错误回退到 `v0.5.0-rc1`。

### Changed

- 当前 bundle 正式版本提升为 `0.5.1`。
- 新增 `docs/releases/v0.5.1.md`，记录本次补丁版发布说明。

## [0.5.0] - 2026-04-18

说明：

- 本版本基于 `v0.5.0-rc1` 收口为正式版，核心能力与 RC 保持一致。
- 正式版主要确认版本治理、公共仓库清理与发布识别链路已稳定可用。

### Added

- 新增 `VERSION` 作为 bundle 当前版本的单一真源。
- 新增 `CHANGELOG.md`，用于维护正式版本变更记录。
- 新增 `python3 workflow_bundle/tools/cli.py version` 与 `--version`，可查询当前版本、建议 tag、Git 提交和 dirty 状态。
- 新增 `workflow/11-versioning-and-release.md`，明确版本号、tag 和发版规则。

### Changed

- `build_summary.json`、`release_summary.json`、`final_summary.json`、`selftest_summary.json` 现会记录生成它们时的 bundle 版本信息。
- `resume` / handoff 现会显示当前 bundle version，便于区分不同工作流资产批次。
- 公开文档中的远端仓库说明已去项目化，并开始区分“正式 semver 版本”和“历史中文 milestone tag”。

## Historical Tags

- `v0.6.5`
- `v0.6.4`
- `v0.6.3`
- `v0.6.2`
- `v0.6.1`
- `v0.6.0`
- `v0.5.2`
- `v0.5.1`
- `v0.5.0`
- `v0.4.0`
- `v0.3.0`
- `v0.2.0`
- `v0.5.0-rc1`

说明：

- 以上历史 tag 继续有效，但缺少统一 changelog 支撑。
- 中文 tag 可继续作为阶段性里程碑或专项修复标记保留；正式 release 版本建议统一使用 `vX.Y.Z` 或 `vX.Y.Z-<prerelease>`。
