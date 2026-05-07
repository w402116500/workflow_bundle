# Workflow Config Example

这份说明对应的 canonical 示例配置在 [configs/examples/workspace-generic-blockchain.example.json](configs/examples/workspace-generic-blockchain.example.json)。

推荐把它当作“完整参考答案”，而不是直接在 bundle 内运行。真实项目仍应优先先执行 `intake` 生成独立 workspace，再拿这份示例去对照和补配。

## 三种起点分别做什么

- `workflow/templates/workspace-config.template.json`
  - 最小骨架。适合了解字段分组，不适合直接拿来判断完整默认值。
- `workflow/configs/examples/workspace-generic-blockchain.example.json`
  - 标准完整示例。适合照着补一个真实区块链论文项目的 `workspace.json`。
- `workflow/configs/current_workspace.json`
  - bundle 自带示例实例，只用于演示和只读检查。不要把它复制成真实项目配置。

## 推荐使用方式

1. 先执行 `python3 workflow_bundle/tools/cli.py intake --project-root <path> --title <title> --out <workspace-dir>`。
2. 打开 `<workspace-dir>/workflow/configs/workspace.json`。
3. 对照 canonical example，补齐你项目需要的可选配置。
4. 只在真实 workspace 下运行变更型命令，不要直接改 bundle 里的 `current_workspace.json`。

如果你必须手工引导一个 workspace，可以把 canonical example 复制到 `<workspace-dir>/workflow/configs/workspace.json`，再把 `templates/project-manifest.template.json` 复制成同目录下的 `project_manifest.json`。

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
- `writing`
- `scaffold`
- `build.chapter_order`

这些字段主要定义产物路径和工作流约定。除非你要改目录结构或技能入口，否则建议沿用默认值。

### 3. 图件阶段按需打开

- 默认链路只需要 `prepare-figures`，走确定性图件生成。
- 想先抽教程图规范时，打开 `reference_extraction.enabled` 并填写 `reference_guide_specs`。
- 想生成 AI 场景图或临时 override 图时，才打开 `image_generation.enabled` 并填写 `ai_figure_specs`。
- 想强制某张图走本地 UML 或 E-R 源时，填写 `plantuml_figure_specs` 或 `er_figure_specs`。

当前推荐顺序是：

1. `prepare-figures`
2. `release-preflight`
3. `release-build`
4. `release-verify`

只有在本轮显式启用了 AI 旁路时，才追加：

1. `prepare-reference-guides`
2. `prepare-ai-figures`
3. 再执行一次 `prepare-figures`

### 4. 哪些字段不要长期手工维护

- `figure_map`

`figure_map` 是最终输出登记表。现在它由 `prepare-figures` 统一回写，不能再把它当成 AI 图或 E-R 图的主要输入配置长期手改。

## 默认策略

- 默认论文图件优先走本地确定性生成，不强制走 AI。
- 当前默认主链应优先使用：
  - `drawio`：功能结构图、系统架构图、流程图
  - `dbdia-er`：E-R 图
  - `PlantUML`：时序图
- `prepare-ai-figures` 只负责生成 AI PNG、prompt manifest 和 prepare summary。
- `prepare-ai-figures` 应视为“显式开启的旁路可选能力”，而不是正式论文技术图的默认主链。
- 最终哪张图进入论文，以 `prepare-figures` 回写的 `figure_map` 为准。
- `ER` 图通常继续优先使用 `er_figure_specs + dbdia-er`，而不是 AI 生图。

## 和 WORKSPACE_SPEC 的关系

- 想看字段语义和接口边界：读 [WORKSPACE_SPEC.md](WORKSPACE_SPEC.md)
- 想逐项看每个字段“是什么意思、谁在读、通常要不要改”：读 [WORKSPACE_CONFIG_FIELD_REFERENCE.md](WORKSPACE_CONFIG_FIELD_REFERENCE.md)
- 想看完整可抄的配置形状：读 canonical example
- 想看命令顺序：读 [references/command-map.md](references/command-map.md)
