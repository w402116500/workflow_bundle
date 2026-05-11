# Workflow Config Example

这份说明的最小配置骨架在 [templates/workspace-config.template.json](templates/workspace-config.template.json)。完整区块链项目示例另见 [configs/examples/workspace-generic-blockchain.example.json](configs/examples/workspace-generic-blockchain.example.json)。

推荐把模板当作字段分组参考，而不是直接在 bundle 内运行。真实项目仍应优先先执行 `intake` 生成独立 workspace，再按项目能力补配。

## 三种起点分别做什么

- `workflow/templates/workspace-config.template.json`
  - 最小骨架。适合了解字段分组，不适合直接拿来判断完整默认值。
- `workflow/configs/examples/workspace-generic-blockchain.example.json`
  - 区块链完整示例。只适合真实区块链论文项目对照，不应作为普通系统默认配置。
- `workflow/configs/current_workspace.json`
  - bundle 自带示例实例，只用于演示和只读检查。不要把它复制成真实项目配置。

## 推荐使用方式

1. 先执行 `python3 workflow_bundle/tools/cli.py intake --project-root <path> --title <title> --out <workspace-dir>`。
2. 打开 `<workspace-dir>/workflow/configs/workspace.json`。
3. 先对照最小模板确认字段分组；只有项目确实包含区块链能力时，才再参考区块链完整示例补链相关字段。
4. 只在真实 workspace 下运行变更型命令，不要直接改 bundle 里的 `current_workspace.json`。

如果你必须手工引导一个 workspace，普通系统应优先从 `templates/workspace-config.template.json` 和 `templates/project-manifest.template.json` 开始；不要把区块链完整示例直接复制成普通系统配置。

## 分阶段看哪些配置

### 1. 初始化后先确认

- `workspace_name`、`workspace_root`、`project_manifest`
- `metadata.project_root`、`metadata.title`、`metadata.chain_platform`
- `defaults.keywords_cn`、`defaults.keywords_en`
- `document_format`、`postprocess`

这部分决定 workspace 定位、论文标题、版式和 Windows 终排行为，通常在项目开始时确认一次即可。

### 2. 材料抽取与写作阶段通常不用改

- `materials`
- `tasks`
- `workflow_state`
- `semantics` 的路径字段
- `writing`
- `scaffold`
- `build.chapter_order`

这些字段主要定义产物路径和工作流约定。除非你要改目录结构或技能入口，否则建议沿用默认值。

但 `docs/writing/semantic_profile.json` 的内容是项目语义配置，不是普通路径配置。`extract` 可自动生成草稿并挂 `project_profile_pending_review`，确认后执行 `review-state clear` 接受；如果要新增领域实体、字段、关系、角色、模块、文献主题或 AI 禁词，改该 workspace profile，不要改 workflow 核心代码。

### 3. 图件阶段按需打开

- 当前正式链路要求先打开 `image_generation.enabled`。
- 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`，先执行 `prepare-ai-figures`，再执行 `prepare-figures`。
- 想先抽教程图规范时，打开 `reference_extraction.enabled` 并填写 `reference_guide_specs`。
- AI 图的通用约束见 [AI_FIGURE_CONTRACT.md](AI_FIGURE_CONTRACT.md)：配置里只写项目语义、图类型和必要参考，白底黑字黑线、参考图只做版式参考等规则由工具统一注入。
- `plantuml_figure_specs` 与 `er_figure_specs` 仍用于 `4.6` 与 `4.2` 这两类保留的确定性图。

当前推荐顺序是：

1. `prepare-reference-guides`（如本轮启用了 guide）
2. `prepare-ai-figures`
3. `prepare-figures`
4. `release-preflight`
5. `release-build`
6. `release-verify`

### 4. 哪些字段不要长期手工维护

- `figure_map`

`figure_map` 是最终输出登记表。现在它由 `prepare-figures` 统一回写，不能再把它当成 AI 图或 E-R 图的主要输入配置长期手改。

## 默认策略

- 当前默认主链是：
  - AI：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - `dbdia-er`：`4.2`
  - `PlantUML`：`4.6`
- `prepare-ai-figures` 负责为 drawio 家族正式主链生成 AI PNG、prompt manifest 和 prepare summary。
- `prepare-ai-figures` 会把 `prompt_contract_version` 写进 prompt manifest 与 spec hash；合同或参考输入变化后，旧 PNG 不能继续发布。
- drawio 家族不再视为本地确定性正式主链。
- 最终哪张图进入论文，以 `prepare-figures` 回写的 `figure_map` 为准。
- `ER` 图通常继续优先使用 `er_figure_specs + dbdia-er`，而不是 AI 生图。
- `semantics.enable_builtin_domain_packs=false` 是普通新项目默认值。只有旧健康档案/溯源兼容工作区或 fixture 显式需要时才打开。

## 和 WORKSPACE_SPEC 的关系

- 想看字段语义和接口边界：读 [WORKSPACE_SPEC.md](WORKSPACE_SPEC.md)
- 想逐项看每个字段“是什么意思、谁在读、通常要不要改”：读 [WORKSPACE_CONFIG_FIELD_REFERENCE.md](WORKSPACE_CONFIG_FIELD_REFERENCE.md)
- 想看完整可抄的配置形状：读 canonical example
- 想看命令顺序：读 [references/command-map.md](references/command-map.md)
