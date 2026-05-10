# Workspace Config Field Reference

这份文档专门解释 `workspace.json` 里的字段“是什么意思、做什么、谁会读、一般要不要改”。

如果你想看配置形状，先看 [WORKFLOW_CONFIG_EXAMPLE.md](WORKFLOW_CONFIG_EXAMPLE.md) 和 [templates/workspace-config.template.json](templates/workspace-config.template.json)。`configs/examples/workspace-generic-blockchain.example.json` 只作为区块链项目完整示例。

## 路径规则

- 除了 `metadata.project_root` 这类业务输入路径，`workspace.json` 里的大多数相对路径都以 `workspace_root` 为基准解析。
- `workspace_root` 本身通常写成 `../..`，表示“从 `workflow/configs/workspace.json` 回到 workspace 根目录”。
- `materials`、`workflow_state`、`writing`、`build`、`postprocess` 这几个分组里的字段大多是产物路径，不是业务开关。

## 顶层定位字段

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `workspace_name` | 工作区标识，主要用于日志、状态展示和产物标识。 | `resume`、状态摘要、日志 | 要改 |
| `workspace_root` | 指定当前 `workspace.json` 对应的工作区根目录。 | 全部 CLI | 通常不改，保持 `../..` |
| `project_manifest` | 指向项目清单 `project_manifest.json`。 | `extract`、`scaffold`、`prepare-figures` | 通常不改 |

## `metadata` 项目元信息

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `metadata.project_root` | 真实项目源码/材料根目录。 | `extract-code`、`extract`、图件构建 | 必改 |
| `metadata.title` | 论文标题，也是默认构建输出名和图件标题的重要来源。 | `build`、`prepare-figures`、摘要 | 必改 |
| `metadata.discipline` | 学科门类，用于模板、描述和部分默认文案。 | `intake`、写作侧材料 | 建议改 |
| `metadata.chain_platform` | 链平台类型；普通系统留空，区块链项目才填 `fabric`、`fisco` 等。 | `intake`、project profile、默认关键词 | 按项目能力填写 |

## `materials` 材料产物路径

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `material_pack_json` / `material_pack_md` | 全量材料抽取结果，包含摘要、证据、资产索引。 | `extract`、`scaffold`、写作包生成 | 通常不改 |
| `code_evidence_pack_json` / `code_evidence_pack_md` | 第 5 章代码证据索引。 | `extract-code`、`prepare-chapter` | 通常不改 |
| `code_snippets_dir` | 摘录出的源码片段目录。 | `extract-code`、Chapter 5 写作 | 通常不改 |
| `code_screenshots_dir` | 白底黑字代码截图目录。 | `extract-code`、Chapter 5 写作 | 通常不改 |
| `source_inventory_md` | 原始输入材料清单。 | `extract`、人工核对 | 通常不改 |
| `missing_items_md` | 缺失材料报告。 | `extract`、人工补料 | 通常不改 |
| `intake_report_md` | intake 阶段的输入识别报告。 | `intake`、`resume` | 通常不改 |

## `tasks` 与 `workflow_state`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `tasks.literature_plan_md` | 文献任务规划文件。 | `literature`、人工调研 | 通常不改 |
| `workflow_state.handoff_json` / `handoff_md` | 当前 workspace 的接手快照。 | `resume`、handoff 刷新 | 通常不改 |
| `workflow_state.execution_log_md` | workspace 执行日志。 | 过程审计、人工追踪 | 通常不改 |
| `workflow_state.review_state_json` | 显式人工确认 gate 真源。 | `resume`、`review-state`、phase runtime、release gate | 通常不改 |
| `workflow_state.workspace_lock_json` | 防止并发改写 workspace 的锁文件。 | 所有变更型命令 | 通常不改 |
| `workflow_state.workflow_assets_state_json` | 记录 bundle 资产同步状态。 | `resume`、`sync-workflow-assets` | 通常不改 |

`review_state_json` 当前会承载这些正式 gate：

- `project_profile_pending_review`
- `outline_pending_review`
- `chapter_review_required`
- `figure_review_required`
- `final_delivery_pending_review`

当前自动触发点：

- `scaffold`
- `prepare-outline`
- `prepare-writing`
- `prepare-figures`
- `finalize-chapter --status polished`
- `release-verify`

常用操作：

- 手动挂起 review：`python3 workflow_bundle/tools/cli.py review-state set --config <workspace.json> --type <type> --reason "<reason>"`
- 清除 review gate：`python3 workflow_bundle/tools/cli.py review-state clear --config <workspace.json> --notes "<notes>"`

## `semantics` 工作区语义配置

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `profile_json` | 工作区专属语义配置 JSON，承载领域、角色、模块、实体、字段、关系、文献主题、截图规则、代码证据模块和生图语义标签。 | `extract`、`extract-code`、`scaffold`、`literature`、`prepare-outline`、`prepare-writing`、`prepare-ai-figures`、`prepare-figures` | 路径通常不改，内容按项目调整 |
| `profile_md` | 语义配置说明文件。 | 人工维护 | 通常不改路径 |
| `enable_builtin_domain_packs` | 是否允许继续使用 workflow 内置旧领域包兜底。 | 生图、E-R、写作画像、截图旧域规则、代码证据 | 默认 `false`；只有迁移旧 fixture 或兼容旧项目时才打开 |

`semantic_profile.json` 是项目语义输入真源。新项目的领域词表、实体中文名、字段中文名、E-R 关系名、角色、模块、AI 允许标签和禁用外域词都应写在工作区 profile，不应继续修改 workflow 核心代码去适配某个项目族。

`intake` 会先创建空白 profile，`extract` 会在 profile 尚未人工填写时根据 SQL、API、页面、角色和流程证据生成草稿。用户一旦填写有效语义配置，后续 `extract` 不会覆盖。

自动生成的 profile 会写入 `metadata.review_status=pending_review`，并由 CLI 请求 `project_profile_pending_review`。确认语义草稿适合当前项目后，执行 `review-state clear` 会把该 profile 标记为 `reviewed`；如果语义冲突或证据不足，应先修改 profile 或补充材料，而不是继续扩 workflow 核心词表。

## `writing` 写作与技能路径

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `project_profile_json` / `project_profile_md` | 项目画像，决定章节小节和资产合同。 | `scaffold`、`prepare-writing`、`prepare-chapter` | 通常不改 |
| `thesis_outline_json` / `thesis_outline_md` | 锁定后的论文目录。 | `prepare-outline`、`prepare-chapter` | 通常不改 |
| `literature_pack_json` / `literature_pack_md` | 文献包与综述材料。 | `literature`、章节写作 | 通常不改 |
| `reference_registry_json` | 参考文献注册表。 | `literature`、引用规范化 | 通常不改 |
| `citation_audit_md` | 引用审计报告。 | `finalize-chapter`、校验链路 | 通常不改 |
| `research_dir` / `research_index_json` / `research_index_md` | 文献调研侧车目录和索引。 | `literature`、研究代理 | 通常不改 |
| `chapter_queue_json` | 章节状态队列。 | `prepare-writing`、`resume` | 通常不改 |
| `chapter_packets_dir` | 调试型章节 packet。 | `prepare-chapter`、人工诊断 | 通常不改 |
| `chapter_briefs_dir` | 面向写作者的精简 brief。 | `start-chapter`、人工写章 | 通常不改 |
| `review_dir` | 审阅阶段产物目录。 | review / finalize 流程 | 通常不改 |
| `local_skill_path` | 本地润色/写作 skill 路径。 | handoff / orchestrator | 一般不改 |
| `resume_skill_path` | 接手 skill 路径。 | `resume`、handoff | 一般不改 |
| `orchestrator_skill_path` | 总控 skill 路径。 | orchestrator、handoff | 一般不改 |
| `research_skill_path` / `paper_reader_skill_path` | 文献调研与论文阅读 skill。 | `literature`、handoff | 一般不改 |

## `scaffold` 与 `build`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `scaffold.chapter_template_profile` | 章节骨架策略，如 `general-system`。 | `scaffold` | 一般不改，除非扩模板 |
| `build.input_dir` | 正文真源目录，通常是 `polished_v3`。 | `build`、`prepare-figures`、校验链路 | 通常不改 |
| `build.diagram_dir` | 图件主目录。 | `prepare-figures`、DOCX 构建 | 一般不改 |
| `build.output_dir` | Linux 侧构建产物目录。 | `build`、summary 写入 | 一般不改 |
| `build.output_docx` | 基础排版稿文件名。 | `release-build`、`build` | 可改 |
| `build.figure_log` | 图插入日志。 | DOCX 构建、release summary | 一般不改 |
| `build.processed_image_dir` | 构建中间处理图目录。 | DOCX 构建 | 一般不改 |
| `build.reference_file` | 参考文献正文文件名。 | 构建器 | 一般不改 |
| `build.abstract_cn_file` / `build.abstract_en_file` | 中英文摘要文件名。 | 构建器 | 仅在命名不同的时候改 |
| `build.chapter_order` | 参与正式构建的章节顺序。 | 构建器、写作链路 | 只在章节结构变化时改 |

## `document_format` 与 `postprocess`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `document_format.profile` | 文档版式 profile，如 `legacy`。 | DOCX 构建器 | 需要切学校模板时改 |
| `document_format.template_docx` | 现成 DOCX donor 母版路径；启用后基础稿从 donor 起稿。 | DOCX 构建器 | 有现成模板时可填 |
| `document_format.template_body_style_source` | donor 模式下正文样式来源，`template` 或 `workflow`。 | DOCX 构建器 | 需保留 donor 前缀骨架但正文按 workflow 排版时填 `workflow` |
| `document_format.code_blocks.render_mode` | 代码块导出方式，`image` 或 `text`。 | DOCX 构建器 | 按学校要求改 |
| `document_format.code_blocks.text_style` | 文字代码块样式。 | DOCX 构建器 | 仅 `render_mode=text` 时关注 |
| `postprocess.final_dir` | Windows 终稿目录。 | `postprocess`、final summary | 一般不改 |
| `postprocess.output_docx` | Windows 终稿文件名。 | `postprocess` | 可改 |
| `postprocess.figure_log` | Windows 终稿图日志。 | `postprocess` | 一般不改 |
| `postprocess.windows_bridge.enabled` | 是否允许 WSL 调宿主 Windows 终排。 | `postprocess` | 视环境而定 |
| `postprocess.windows_bridge.powershell_exe` | 宿主 PowerShell 启动器。 | `postprocess` | 仅环境特殊时改 |
| `postprocess.windows_bridge.python_launcher` | 宿主 Python 启动器。 | `postprocess` | 仅环境特殊时改 |

## `defaults`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `defaults.keywords_cn` | 中文关键词默认值。 | 摘要、构建器 | 建议改成真实课题 |
| `defaults.keywords_en` | 英文关键词默认值。 | 摘要、构建器 | 建议改成真实课题 |

## `image_generation` AI 生图基础参数

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `enabled` | 是否启用 AI 生图能力。关掉时 `prepare-ai-figures` 不工作。 | `prepare-ai-figures` | 若要走当前正式图件主链，必须打开 |
| `provider` | AI 生图提供方。 | `prepare-ai-figures` | 仅切 provider 时改 |
| `base_url` | API 根地址。 | `prepare-ai-figures` | 仅切网关时改 |
| `api_key_env` | API key 对应的环境变量名。 | `prepare-ai-figures` | 视环境而定 |
| `default_model` | 默认模型名。 | `prepare-ai-figures` | 仅调模型时改 |
| `default_quality` / `default_size` | 默认质量和尺寸。 | `prepare-ai-figures` | 有画质要求时改 |
| `response_format` / `gemini_image_size` / `gemini_response_modalities` | provider 相关请求参数。 | `prepare-ai-figures` | 除非调接口，一般不改 |
| `timeout_sec` | AI 生图请求超时。 | `prepare-ai-figures` | 网络慢时可调 |
| `output_dir` | AI PNG 输出目录。 | `prepare-ai-figures` | 一般不改 |
| `auto_generate_on_prepare_figures` | 预留字段，当前正式链路不依赖它自动联网生图。 | 保留兼容 | 不建议依赖 |

## `reference_extraction` 参考图规范抽取参数

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `enabled` | 是否启用 guide 抽取。 | `prepare-reference-guides` | 只有要抽 guide 时才开 |
| `provider` / `base_url` / `api_key_env` / `default_model` | guide 抽取接口配置。 | `prepare-reference-guides` | 仅切 provider 时改 |
| `timeout_sec` | guide 抽取超时。 | `prepare-reference-guides` | 网络慢时可调 |
| `output_dir` | guide JSON/Markdown 输出目录。 | `prepare-reference-guides` | 一般不改 |

## 图件输入配置

### `reference_guide_specs`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `<guide>.enabled` | 是否启用该 guide。 | `prepare-reference-guides` | 按需 |
| `<guide>.guide_type` | 图法类型，如 `architecture`、`use_case`。 | `prepare-reference-guides`、AI prompt 构造 | 要填 |
| `<guide>.description` | guide 用途描述。 | manifest / 人工阅读 | 建议填 |
| `<guide>.model` | 该 guide 的抽取模型。 | `prepare-reference-guides` | 可选 |
| `<guide>.sources` | guide 输入材料列表。 | `prepare-reference-guides` | 要填 |
| `<guide>.extract_focus` | 希望抽取的规范重点。 | `prepare-reference-guides` | 建议填 |

`sources` 内部字段：

| 字段 | 作用 |
| --- | --- |
| `kind` | 输入类型，当前常用 `markdown` 或 `image`。 |
| `path` | guide 输入文件路径。 |
| `role` | 告诉模型这份输入扮演的角色，如 `text-spec`、`layout-style`。 |
| `note` | 额外说明，一般用于限制“只参考布局，不复用标题/装饰”。 |

### `ai_figure_specs`

这组字段现在默认应理解成：

- drawio 家族正式主链输入
- AI 图提示词、参考图与版式约束配置
- 少数非 drawio 图号的显式 override 配置

当前正式默认图件主链是：

- AI：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
- `dbdia-er`：`4.2`
- `PlantUML`：`4.6`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `<fig>.enabled` | 是否启用该 AI 图号。 | `prepare-ai-figures` | drawio 家族正式主链图应启用 |
| `<fig>.caption` | 该图的标准题注。 | AI manifest、最终 `figure_map` | 要填 |
| `<fig>.chapter` | 所属章节文件。 | AI manifest、人工定位 | 建议填 |
| `<fig>.intent` | 这张图想表达什么，是项目语义真源。 | prompt 构造 | 要填 |
| `<fig>.diagram_type` | 图类型，如 `architecture`、`function_structure`。 | prompt 构造 | 强烈建议填 |
| `<fig>.style_notes` | 当前项目专属的风格、布局、节点和连线限制。 | prompt 构造 | 强烈建议填 |
| `<fig>.override_builtin` | 是否覆盖默认确定性图。 | `prepare-ai-figures`、`prepare-figures` | drawio 家族正式主链图必须为 `true` |
| `<fig>.reference_guides` | 依赖哪些 guide，用于约束图法、符号、布局节奏和禁止项。 | `prepare-ai-figures` | 有 guide 时填 |
| `<fig>.reference_images` | 直接给模型看的参考图，只能参考布局、图法、节点密度、线框风格和连线风格。 | `prepare-ai-figures` | 可选 |
| `<fig>.prompt_override` | 单图完整提示词覆盖；工具仍会追加全局 AI 图合同，不能绕过白底黑字黑线、无图内题注、无旧参考文字残留等规则。 | `prepare-ai-figures` | 仅确需强收敛时填 |

AI 生图通用合同见 `workflow/AI_FIGURE_CONTRACT.md`。`caption`、`intent`、`diagram_type` 与 `style_notes` 是内容真源，`reference_images` 不是内容真源，不能把旧系统名称、旧模块名或旧图题带入新图。

### `static_figure_specs`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `<fig>.enabled` | 是否启用该静态图号。 | `prepare-figures` | 按需 |
| `<fig>.caption` | 图题。 | `prepare-figures`、最终 `figure_map` | 要填 |
| `<fig>.source_path` | 现成 PNG/JPG 路径。 | `prepare-figures` | 要填 |
| `<fig>.output_name` | 输出 PNG 相对路径。 | `prepare-figures` | 可选 |
| `<fig>.override_builtin` | 是否覆盖同图号默认图。 | `prepare-figures` | 覆盖时建议显式填 |

### `plantuml_figure_specs`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `<fig>.enabled` | 是否启用该 PlantUML 图号。 | `prepare-figures` | 按需 |
| `<fig>.caption` | 图题。 | `prepare-figures`、最终 `figure_map` | 要填 |
| `<fig>.source_path` | `.puml` 源文件路径。 | `prepare-figures` | 要填 |
| `<fig>.output_name` | 输出 PNG 相对路径。 | `prepare-figures` | 可选 |
| `<fig>.override_builtin` | 是否覆盖同图号默认图。 | `prepare-figures` | 覆盖时建议显式填 |

### `er_figure_specs`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `<fig>.enabled` | 是否启用该 E-R 图号。 | `prepare-figures` | 按需 |
| `<fig>.caption` | 图题。 | `prepare-figures`、最终 `figure_map` | 要填 |
| `<fig>.source_path` | `.dbdia` 源文件路径。 | `prepare-figures` | 要填 |
| `<fig>.output_name` | 输出 PNG 相对路径。 | `prepare-figures` | 可选 |
| `<fig>.render_options` | 局部布局参数，如 `rankdir`、`nodesep`、`ranksep`、`fontsize`、`svg_width`。 | `prepare-figures` | 图太乱时建议填 |

## `figure_map`

| 字段 | 作用 | 主要被谁读取 | 一般是否要改 |
| --- | --- | --- | --- |
| `figure_map.<fig>.caption` | 最终进入 DOCX 的图题。 | DOCX 构建器 | 不建议手工长期维护 |
| `figure_map.<fig>.path` | 最终插图文件路径。 | DOCX 构建器、preflight | 不建议手工长期维护 |
| `figure_map.<fig>.renderer` | 记录该图最终由谁生成。 | `check-workspace`、summary | 输出字段 |
| `figure_map.<fig>.spec_hash` | 标记当前图是否可缓存复用。 | `prepare-figures` | 输出字段 |

`figure_map` 现在是输出登记表。正式推荐做法是改 `ai_figure_specs`、`static_figure_specs`、`plantuml_figure_specs`、`er_figure_specs` 这些输入字段，然后重新执行 `prepare-figures`，不要把 `figure_map` 当成长期主配置手工改。
