# AI Figure Contract

本文档定义当前通用 AI 生图主链。目标是让不同普通系统项目复用同一套图件约束，而不是依赖单次提示词或单张参考图碰运气。

## 适用范围

- AI 主链图号：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
- 确定性图号：`4.2` 继续走 `dbdia-er`，`4.6` 继续走 `PlantUML`
- drawio 家族不再走本地 drawio 渲染，参考资产只能作为 AI prompt、reference guide 或 reference image 输入

## 执行顺序

1. `prepare-reference-guides --config <workspace.json>`，仅在本轮启用 guide 时执行。
2. `prepare-ai-figures --config <workspace.json>`，生成 AI PNG、prompt manifest 和 prepare summary。
3. `prepare-figures --config <workspace.json>`，统一登记最终 `figure_map`。
4. `release-preflight -> release-build -> release-verify`。

## 五层约束

- 语义真源：`docs/writing/semantic_profile.json`、`caption`、`chapter`、`intent`、`diagram_type`、`style_notes` 和项目画像决定图内内容；参考图不能覆盖这些字段。
- reference guide：优先把已验收样图和说明文档冻结到 `docs/images/reference_guides_src/`，再抽成 `reference_guides`；guide 用来约束图法、符号、布局节奏和禁止项。
- reference image：只参考布局、图法、节点密度、线框风格和连线风格；不得复制参考图中的旧系统名称、旧模块名、旧图题、页码、噪点、错字或边缘装饰。
- 全局 prompt 合同：`prepare-ai-figures` 会强制追加 `technical-diagram-v2-white-bg-black-text` 合同，`prompt_override` 也不能绕过。
- stale 防护：`prompt_contract_version`、prompt、guide、reference image hash 和 spec 会进入 `spec_hash`；合同或输入变化后，旧 PNG 会被 `prepare-figures` / `release-preflight` 判定为 stale。

## 全局输出约束

- 只生成论文技术图主体，不生成插画、海报、网页截图或宣传信息图。
- 必须是纯白背景、纯黑文字、纯黑线条、纯黑箭头和纯黑边框。
- 禁止彩色、渐变、高饱和装饰色、发光、3D、卡通化和 UI 截图风。
- 图内文本优先使用简体中文短标签，除不可替代的技术专名外不使用英文或中英混排。
- 不得在 PNG 内生成图题、图号、章节标题、页眉页脚、`Fig.`、`Figure`、水印或边缘说明栏。
- 连线应优先使用直线或正交线，避免文字压线、文字出框、节点重叠、交叉线、断线、悬空线和回折装饰线。

## 图型分工

- `use_case`：保留参与者小人、系统边界、椭圆用例和必要的 include/extend 关系；不要退化为概念树。
- `architecture`：保留分层框、层内模块和少量必要依赖线；不要做成产品海报。
- `flowchart`：保留开始/结束、处理框、判断菱形和主流程箭头；节点文字必须短。
- `function_structure`：保留顶层系统名、一级模块、二级子功能和正交分支线；不要变成左右两棵简化树。
- `er`：默认不走 AI 主链，优先使用 `dbdia-er` 生成中文 Chen 风格 E-R 图。
- `sequence`：默认不走 AI 主链，优先使用 PlantUML 生成正式时序图。

## 验收清单

- 图类型是否正确。
- 是否白底、黑字、黑线。
- 是否只使用当前项目语义，没有参考图旧文字残留。
- 是否无图内题注、无页眉页脚、无水印、无边缘说明栏。
- 节点、分组、连线和箭头是否清楚，是否存在压线、断线、悬空线或明显交叉。
- `prompt_manifest.json` 中对应图号是否为当前非 dry-run `spec_hash`，并记录当前 `prompt_contract_version`。
- 若 `semantic_profile.json` 是 `pending_review`，先确认并清理 `project_profile_pending_review`，不要把未确认的自动草稿直接当成最终项目语义。
