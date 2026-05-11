# Thesis Workflow

本目录是论文工作流的统一入口，目标是把“项目材料抽取、章节写作、DOCX 生成、交付校验”收敛为一套可复用流程。

当前正式入口是克隆后的 `workflow_bundle/` 仓库根目录。
如果命令从仓库父目录发起，路径写作 `workflow_bundle/...`；如果已经位于仓库根目录，可直接使用 `tools/cli.py` 与 `workflow/scripts/...` 的相对路径。

根目录下的 `workflow/`、`tools/` 继续保留兼容入口，但新的 AI 对话、无参脚本和接手流程应优先以 `workflow_bundle/` 为准。
当前 root 侧 `tools/cli.py` 与 `workflow/scripts/*.sh` 已收敛为 bundle 转发层，不再承载独立运行逻辑。
当前 root 侧 `tools/core/` 也仅保留为兼容镜像；真实运行实现以 `workflow_bundle/tools/core/` 为准。修改工具链后应执行 `bash workflow_bundle/workflow/scripts/check_bundle_sync.sh` 确认 mirror 未漂移。
如需把 bundle 侧核心实现回刷到 root 兼容镜像，可执行 `bash workflow_bundle/workflow/scripts/sync_root_compat.sh`。
root `tools/*.py` 与 `workflow/scripts/*.sh` 兼容层也由该命令自动重建，不建议再手工编辑这些 wrapper。

## 先读什么

- [06-ai-prompt-guide.md](06-ai-prompt-guide.md)：给人类操作者的 AI 提示词模板与接手规则。
- [THESIS_WORKFLOW.md](THESIS_WORKFLOW.md)：标准阶段说明。
- [CHAPTER_EXECUTION.md](CHAPTER_EXECUTION.md)：逐章写作执行协议。
- [WORKSPACE_SPEC.md](WORKSPACE_SPEC.md)：标准工作区与配置接口。
- [WORKFLOW_CONFIG_EXAMPLE.md](WORKFLOW_CONFIG_EXAMPLE.md)：从初始化到发布的配置总览，以及 canonical 示例配置如何使用。
- [WORKSPACE_CONFIG_FIELD_REFERENCE.md](WORKSPACE_CONFIG_FIELD_REFERENCE.md)：`workspace.json` 字段逐项说明，解释每个字段的用途、读取方和是否建议修改。
- [references/command-map.md](references/command-map.md)：命令清单。
- [11-versioning-and-release.md](11-versioning-and-release.md)：正式版本号、tag 与发版规则。
- [09-testing-and-regression.md](09-testing-and-regression.md)：workflow 自测与回归说明。
- [MIGRATION.md](MIGRATION.md)：旧入口到新入口的映射。
- 如需了解历史审计与归档策略，再看 [../docs/archive/README.md](../docs/archive/README.md)；它不属于默认接手材料。

## 当前仓库如何对应到标准流程

- 工作流框架：本目录 `workflow/`
- CLI 与核心实现：`tools/`
- 官方示例与 smoke fixture：`workflow/fixtures/fabric_trace_demo/`
- 真实论文工作区：通过 `intake` 输出到自定义 workspace 目录

## 推荐执行顺序

接入新项目：

1. `python3 workflow_bundle/tools/cli.py intake --project-root <path> --title <title> --out <workspace-dir>`
   - `intake` 现在会同时把 workspace 本地 `workflow/*.md` 与 `workflow/skills/*` 同步到当前 bundle 版本
2. `python3 workflow_bundle/tools/cli.py version`
3. `python3 workflow_bundle/tools/cli.py extract-code --config <workspace-dir>/workflow/configs/workspace.json`
4. `python3 workflow_bundle/tools/cli.py extract --config <workspace-dir>/workflow/configs/workspace.json`
5. `python3 workflow_bundle/tools/cli.py scaffold --config <workspace-dir>/workflow/configs/workspace.json`
6. `python3 workflow_bundle/tools/cli.py literature --config <workspace-dir>/workflow/configs/workspace.json`
7. `python3 workflow_bundle/tools/cli.py prepare-outline --config <workspace-dir>/workflow/configs/workspace.json`
8. `python3 workflow_bundle/tools/cli.py prepare-writing --config <workspace-dir>/workflow/configs/workspace.json`
9. `python3 workflow_bundle/tools/cli.py start-chapter --config <workspace-dir>/workflow/configs/workspace.json --chapter 04-系统设计.md`
10. 如果本轮启用了 `reference_guides`，先执行 `python3 workflow_bundle/tools/cli.py prepare-reference-guides --config <workspace-dir>/workflow/configs/workspace.json`
11. 完成正文后先执行 `python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace-dir>/workflow/configs/workspace.json`
12. 然后执行 `python3 workflow_bundle/tools/cli.py prepare-figures --config <workspace-dir>/workflow/configs/workspace.json`
12. 如果本轮修改了 workflow 工具、workflow 技能或 workflow 文档，再执行 `python3 workflow_bundle/tools/cli.py selftest`

其中：

- `scaffold` 会生成 `docs/writing/project_profile.json` 与 `docs/writing/project_profile.md`
- `intake` 会创建 `docs/writing/semantic_profile.json|md`，`extract` 会在未人工填写时用当前项目证据补成工作区语义草稿；领域词、角色、模块、实体、字段、关系、文献主题、截图旧域规则和 AI 生图禁词应写在这个 workspace-local profile，不应改 workflow 核心代码适配项目族
- `extract` 自动生成的语义草稿会先标记为 `pending_review` 并请求 `project_profile_pending_review`；确认无误后用 `review-state clear` 接受该 profile，再继续正式写作和图件决策
- `scaffold` 只会初始化 `polished_v3/` 中缺失或空白的章节骨架，不会覆盖已存在的正文文件
- 大章节框架固定，小节结构按项目画像动态生成
- `prepare-outline` 会在写作前生成 `docs/writing/thesis_outline.json` 与 `docs/writing/thesis_outline.md`，并展开到章节、小节、子小节层级，用于先锁定论文大纲和目录
- `extract-code` 会先把第 5 章可直接引用的源码片段摘录到 `docs/materials/code_snippets/`，并同步生成白底黑字代码截图到 `docs/materials/code_screenshots/`
- `extract` 会补充结构化论文资产，不只抽 summary；图、表、附录索引、代码入口、测试证据都会进入 `material_pack`
- `extract` 会在语义 profile 准备好后刷新 `code_evidence_pack`，因此第 5 章代码证据模块应来自当前 workspace profile 或中性 fallback，不再由旧健康档案/溯源标题默认决定
- `prepare-writing` 与 `prepare-chapter` 默认消费该 project profile，而不是旧的固定小节模板
- `chapter packet` 会内置 `outline_snapshot` 与 `outline_sync`，用于记录写作包生成时所依据的大纲快照
- `start-chapter` 会在 packet 基础上额外生成 `*.start.md` 开写 brief，便于直接进入单章执行
- 当前 workflow 已经有显式 `review_state` gate；`resume` / handoff / phase 会先尊重它，再给出下一步命令
- 当前自动 review 请求点包括：
  - `scaffold`
  - `prepare-outline`
  - `prepare-writing`
  - `prepare-figures`
  - `finalize-chapter --status polished`
  - `release-verify`
- 当 `figure_review_required` 或 `chapter_review_required` 仍处于 pending 时：
  - `release-build` 不会继续
  - `release-verify` 也不会继续
  需要先执行 `python3 workflow_bundle/tools/cli.py review-state clear --config <workspace.json>`
- 若 `outline_sync.status` 不是 `current`，表示章节写作包与当前论文目录不同步，应先重新执行 `prepare-chapter`
- `prepare-chapter` 会为每章生成资产合同，显式要求图题、表题、附录项或占位，不允许自然退化为纯文字章节
- `literature` 会继续生成 `literature_pack/reference_registry`，并额外生成 `docs/writing/research/` 侧车调研包
- `finalize-chapter` 之后会自动刷新 `docs/writing/citation_audit.md`，把全文引用按首次出现顺序重排，并对重复引用、单句多引用给出告警
- `prepare-ai-figures` 会读取 `image_generation` 与 `ai_figure_specs`，把 AI 图片显式生成到 `docs/images/generated_ai/`，并刷新 `prompt_manifest` / prepare summary；它不再直接写 `workspace.json.figure_map`
- `prepare-reference-guides` 会读取 `reference_extraction` 与 `reference_guide_specs`，把教程图/参考图/说明文档先抽成 `docs/images/reference_guides/*.json|*.md`
- AI 生图主链的通用合同见 [AI_FIGURE_CONTRACT.md](AI_FIGURE_CONTRACT.md)；后续 prompt、参考图和 guide 都应按该合同收口
- 当前正式默认图件主链已调整为混合主链：
  - AI 主链：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - `dbdia-er`：`4.2` E-R 图
  - `PlantUML`：`4.6` 时序图
- widened `general_system` 当前已经通过 10 类普通系统项目族回归验证；如需判断某个真实新项目是否适合直接走这条 ordinary-system generalized mainline，先读：
  - `docs/workflow_generalization_strategy/13-ordinary-system-validation-coverage-matrix.md`
  - `docs/workflow_generalization_strategy/14-ordinary-system-applicability-and-boundaries.md`
- `prepare-ai-figures` 现在对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 不再只是旁路，而是正式主链前置步骤；这些图号必须先准备 AI PNG，后续 `prepare-figures` 才能继续统一登记 `figure_map`
- 原 `drawio` deterministic 主链已退出上述图号的默认正式执行面；不再把 `use_case / architecture / flowchart / function_structure` 当成本地默认真源
- `prepare-ai-figures` 当前默认走 `zetatechs-gemini` provider，使用 Gemini Generate Content 接口与 `gemini-3.1-flash-image-preview`；如需继续走 OpenAI Image 兼容链，可把 provider 改为 `zetatechs` 或 `zetatechs-openai-image`
- `prepare-ai-figures` 不应继续只靠原始 `reference_images` 猜图法；如有教程图或样图，优先先抽成 `reference_guides`，再由图号消费 guide，`reference_images` 只能作为布局、图法、节点密度、线框风格和连线风格参考
- `prepare-ai-figures` 不应继续使用泛化“学术插画”提示词；`ai_figure_specs` 中的 `diagram_type`、`intent`、`style_notes` 是内容真源，参考图不能覆盖当前项目语义
- `prepare-ai-figures` 的默认实体/功能标签、允许出现的项目词和外域禁词优先读取 `docs/writing/semantic_profile.json`；如果要适配新的普通系统项目族，应先改该 workspace profile，而不是把新领域词表写进 workflow 核心
- `semantics.enable_builtin_domain_packs` 默认是 `false`；只有迁移旧 fixture 或明确兼容历史健康档案/溯源工作区时才应打开，普通系统不要依赖它。
- `prepare-ai-figures` 会统一给默认 prompt 与 `prompt_override` 追加通用生图合同；AI 图必须是白色背景、黑色字体、黑色线条，不能生成彩色图，不能复制参考图里的旧系统名称、旧模块名或旧图题
- `release-preflight` 与 `prepare-figures` 会校验 AI PNG 是否对应当前 prompt/spec/contract version；如果只存在旧 PNG 或 dry-run manifest，会按 stale AI asset 阻断并要求重新真实执行 `prepare-ai-figures`
- `er` 图通常不纳入这轮 guide 驱动优化，继续优先走 `er_figure_specs + dbdia-er` 的确定性链路
- `prepare-ai-figures` 生成的 PNG 只应包含图主体，不能在图内重复写图号、图题、章节标题、页眉页脚或 `Fig.` / `Figure`；论文中的题注仍由正文 Markdown / DOCX 排版层负责
- `prepare-ai-figures` 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 已属于发布前必备步骤；若这些图号缺少 AI PNG，`prepare-figures` 会直接阻断
- 如果图号声明了 `reference_guides`，但 guide JSON 缺失或过期，则 `prepare-ai-figures` 与 `release-preflight` 会直接失败，要求先重新执行 `prepare-reference-guides`
- AI PNG 准备完成后，仍需再执行一次 `prepare-figures`，由它统一解析 AI 主链图、确定性图件与静态图件，并回写最终 `figure_map`
- `4.2` 与 `4.6` 继续优先保留确定性链路；其中：
  - `4.2` -> `dbdia-er`
  - `4.6` -> `PlantUML`
- `prepare-figures` 会从项目原始文档和当前第 5 章结构中生成项目专属图资源，写入 `docs/images/generated/`，并作为唯一正式出口回写 `workspace.json.figure_map`
- `prepare-figures` 会为每张生成图记录 `spec_hash`；当输入未变化时会直接复用已有 PNG，避免每次发布都重复走确定性渲染
- drawio 家族现在不再作为默认正式发布链；相关参考资产和 guide 仍可继续作为 AI 主链的 prompt / reference image / reference guide 输入
- `prepare-figures` 额外支持 `static_figure_specs`：可按图号显式声明某张图直接采用 workspace 内已验收的 PNG/JPG，而不是继续使用内置自动生成图
- `static_figure_specs` 的正式输入是 workspace config；启用后工作流会把源图同步到 `docs/images/generated/` 并以 `renderer=static-image` 回写 `figure_map`
- `VERSION` 是当前 bundle 的正式版本单一真源；`python3 workflow_bundle/tools/cli.py version` 可查询版本号、建议 tag、tag 是否已存在、当前 commit 和 dirty 状态
- `prepare-figures` 额外支持 `plantuml_figure_specs`：可按图号显式声明某张流程图、用例图或其他 UML 图走本地 `PlantUML` 源驱动渲染，而不是继续依赖临时位图
- `plantuml_figure_specs` 的正式输入是 workspace config；启用后工作流会在 `docs/images/generated_src/` 额外写出 `.puml/.svg` 侧车文件，并把最终 PNG 写入 `figure_map`
- `plantuml` renderer 使用 bundle 内 vendored PlantUML jar，并自动寻找 Java 11+ 运行时；建议在 `.puml` 中显式声明 `!pragma layout smetana`，以减少外部 Graphviz 依赖
- `prepare-figures` 额外支持 `er_figure_specs`：可按图号显式声明某张 E-R 图走本地 `dbdia-er` 渲染，而不是依赖 Mermaid `erDiagram` 自动提取
- `er_figure_specs.<fig>.render_options` 可按单图微调 `dbdia-er` 布局，例如把过宽的图切到 `rankdir=TB`
- `er_figure_specs` 的正式输入是 workspace config；`figure_map` 仍然只是输出登记表。启用 `dbdia-er` 后，工作流会在 `docs/images/generated_src/` 额外写出 `.dbdia/.dot/.svg` 侧车文件，便于复核与回归
- `dbdia-er` 使用 bundle 内 vendored `dbdia + Graphviz WASM` 运行时，首次干净运行需要本机可用 `java/javac` 与 `node/npm`，但不依赖系统 Graphviz `dot`
- `document_format` 用于声明当前 workspace 的文档版式 profile 与代码块导出方式；当前共享 profile 数据源为 `workflow/configs/document-format-profiles.json`，并可从 `workflow/configs/document-format-profiles/*.json` 继续合并 school/profile packs；默认支持 `legacy` / `cuit-undergrad-zh`，并支持 `document_format.code_blocks.render_mode=image|text`
- `document_format.template_docx` 可把现成学校/机构 DOCX 作为 donor 母版使用；当前正式模式会保留母版中第一个正文主标题之前的前缀内容，再用 workspace 正文重建后续章节
- `document_format.template_body_style_source=workflow` 可在保留 donor 前缀骨架的同时，让摘要到参考文献继续套用工作流 profile 的段落行距、首行缩进、标题和题注样式
- `postprocess --config` 会在 WSL 下自动桥接宿主 Windows PowerShell / Word 完成终排，并强制校验正文 `REF ref_<n>` 交叉引用是否仍保持上标

对已有工作区发布：

1. `python3 workflow_bundle/tools/cli.py resume --config <workspace-dir>/workflow/configs/workspace.json`
   - 若输出 `workflow_signature_status: drifted`，先执行 `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace-dir>/workflow/configs/workspace.json`
2. `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace-dir>/workflow/configs/workspace.json`
3. `bash workflow_bundle/workflow/scripts/check_workspace.sh <workspace-dir>/workflow/configs/workspace.json`
4. `bash workflow_bundle/workflow/scripts/compare_versions.sh`
5. `python3 workflow_bundle/tools/cli.py release-build --config <workspace-dir>/workflow/configs/workspace.json`
6. `bash workflow_bundle/workflow/scripts/postprocess_release.sh <workspace-dir>/workflow/configs/workspace.json`
7. `python3 workflow_bundle/tools/cli.py release-verify --config <workspace-dir>/workflow/configs/workspace.json`
8. 如果本轮改动的是 workflow 本身，再执行 `python3 workflow_bundle/tools/cli.py selftest --workspace-config <workspace-dir>/workflow/configs/workspace.json`

写作阶段如需单独整理引用编号，也可以显式执行：

- `python3 workflow_bundle/tools/cli.py normalize-citations --config <workspace-dir>/workflow/configs/workspace.json`

图资源阶段也可以显式执行：

- `python3 workflow_bundle/tools/cli.py prepare-figures --config <workspace-dir>/workflow/configs/workspace.json`
- 如需显式准备 AI 主链图：`python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace-dir>/workflow/configs/workspace.json`

Linux 下也可以显式使用：

- `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>`
- `bash workflow_bundle/workflow/scripts/release_preflight.sh`
- `bash workflow_bundle/workflow/scripts/postprocess_release_linux.sh`
- `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>` 是统一发布前检查入口；`check_workspace.sh` 现在只是它的兼容别名
- `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace.json>` 是本地 workflow 文档和技能副本的同步入口；`refresh-handoff` 不会替代它把 drifted 状态改回 current
- `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>` 会自动执行 `release-preflight`、刷新 `figure_map`、构建 DOCX 并写出 build summary
- `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>` 会自动执行 `release-preflight`、刷新配图、重建 DOCX，并校验引用锚点、目录域、页脚页码域、`w:updateFields` 与代码截图段落格式，再写出 release summary
- `python3 workflow_bundle/tools/cli.py selftest` 会先跑 bundle 内 `workflow/fixtures/fabric_trace_demo/` 的冷启动回归；如传入 `--workspace-config`，再追加真实 workspace 发布回归
- `selftest` 现在在隔离的 active-workspace 指针下运行，不再把全局 `workflow/configs/active_workspace.json` 指到 `/tmp/workflow_bundle_selftest_*` fixture workspace
- `bash workflow_bundle/workflow/scripts/check_workspace.sh <workspace.json>` 现在会同时检查 `chapter_queue.json` 中的 `packet_outline_status`，并列出 `stale / legacy / missing` 的阻塞项
- `bash workflow_bundle/workflow/scripts/check_workspace.sh <workspace.json>` 现在还会显示 `workflow_signature_status`、`lock_status` 和 orchestration skills
- `bash workflow_bundle/workflow/scripts/build_release.sh <workspace.json>` 与 `bash workflow_bundle/workflow/scripts/verify_release.sh <workspace.json>` 现在只是上述 CLI 发布命令的薄封装
- `bash workflow_bundle/workflow/scripts/postprocess_release.sh <workspace.json>` 在 Windows 下会自动解析基础排版稿与终稿输出路径，并在终排成功后写出终稿审计摘要
- `workflow_bundle/workflow/scripts/build_release_docx.sh` 仅保留为内部兼容 helper，用于返回 DOCX 路径，不建议作为正常发布入口
- `bash workflow_bundle/workflow/scripts/build_release.sh <workspace.json>` 完成后会在 `word_output/` 下写出：
  - `build_summary.json`
  - `build_runs/build_summary_<timestamp>.json`
- `bash workflow_bundle/workflow/scripts/verify_release.sh <workspace.json>` 完成后会在 `word_output/` 下写出：
  - `figure_prepare_summary.json`
  - `release_summary.json`
  - `release_runs/release_summary_<timestamp>.json`
- Windows `postprocess_release.sh <workspace.json>` 完成后会在 `final/` 下写出：
  - `final_summary.json`
  - `final_runs/final_summary_<timestamp>.json`

## 活动指针与示例配置

默认工作区配置：

- [configs/current_workspace.json](configs/current_workspace.json)
- 它只保留为示例实例配置；无参命令现在优先读取 `workflow_bundle/workflow/configs/active_workspace.json`
- 对该示例配置或任何 `workspace_root` 落在 `workflow_bundle/` 仓库内的配置，变更型命令会直接阻断；真实项目请始终通过 `intake` 生成独立 workspace

当前活动工作区可通过以下命令查看：

- `python3 workflow_bundle/tools/cli.py resolve-active-workspace`
- `python3 workflow_bundle/tools/cli.py lock-status`

当前工作流接手入口：

- `python3 workflow_bundle/tools/cli.py resume`
- `python3 workflow_bundle/tools/cli.py review-state set --config <workspace.json> --type <review_type> --reason "<reason>"`
- `python3 workflow_bundle/tools/cli.py review-state clear --config <workspace.json> --notes "<notes>"`
- `python3 workflow_bundle/tools/cli.py sync-workflow-assets`
- `python3 workflow_bundle/tools/cli.py refresh-handoff`
- `workflow/skills/thesis-workflow-orchestrator/SKILL.md`
- `workflow/06-ai-prompt-guide.md`

官方示例项目清单：

- [configs/current_project_manifest.json](configs/current_project_manifest.json)

本地章节润色 skill：

- [skills/academic-paper-crafter/SKILL.md](skills/academic-paper-crafter/SKILL.md)
- [skills/thesis-workflow-orchestrator/SKILL.md](skills/thesis-workflow-orchestrator/SKILL.md)

本地文献调研与论文阅读 skill 来源：

- `paper-research-agent/`
- `paper-reader/`

新项目模板：

- [templates/workspace-config.template.json](templates/workspace-config.template.json)
- [configs/examples/workspace-generic-blockchain.example.json](configs/examples/workspace-generic-blockchain.example.json)
- [templates/project-manifest.template.json](templates/project-manifest.template.json)

本仓库还提供一个最小 Fabric 样本，用于验证 Hyperledger Fabric 分支：

- [fixtures/fabric_trace_demo](fixtures/fabric_trace_demo)

工作流自身回归建议：

- 先确认当前版本：`python3 workflow_bundle/tools/cli.py version`
- 仅验证 bundle 自包含冷启动链：`python3 workflow_bundle/tools/cli.py selftest`
- 同时验证 bundle 与真实 workspace 发布链：`python3 workflow_bundle/tools/cli.py selftest --workspace-config <workspace.json>`
- `tools/core/build_final_thesis_docx.py`、`tools/core/document_format.py`、`tools/core/writing.py`、`tools/core/extract.py` 与 `tools/core/figure_assets.py` 现在都应被理解为稳定 orchestrator / façade surfaces；更细的实现边界已经拆到对应子模块，而不是继续把主文件视为唯一实现所有者。
- `figure_assets` 与 `docx` 子系统的 live implementation 已分别迁入 `tools/core/figures/` 与 `tools/core/docx/`；原平铺文件保留为 compatibility shims。
- `runtime_state.py` 也已完成多轮 cluster split；其 live helper 簇现在主要位于 `tools/core/runtime/`，主文件保留稳定 façade/orchestrator surface。
