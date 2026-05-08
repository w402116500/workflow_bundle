# 为什么早期 AI override 不适合作为无约束技术图主链

> 状态说明
>
> 这份文档保留的是早期把“无约束 AI override”降级为旁路能力时的决策背景。
> 截至 2026-05-08，drawio 家族正式策略已经反向收口为“受提示词、参考图和人工验收约束的 AI mainline”：
> `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 必须先执行 `prepare-ai-figures`，再由 `prepare-figures` 登记。
> 本文不再代表当前执行口径。
> 运行口径请优先以 `workflow/README.md`、`workflow/WORKSPACE_SPEC.md`、
> `workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md` 和 `workflow/06-ai-prompt-guide.md` 为准。

## 1. 这个问题为什么要单独说

在当前 workflow 里，很多图的实际流程是：

1. 先生成一张确定性的正式技术图
2. 再根据提示词、参考图和 guide 生成 AI 图
3. 最后由 `prepare-figures` 统一回写 `figure_map`

从功能上看，这像是“给正式图增强表现力”。  
但从稳定性上看，这一步经常会带来新的问题：

- 图的格式不像传统论文技术图
- 图中的内容和正文不完全一致
- 节点、层次、关系被 AI 改写
- 风格跑成概念插画、海报风或网页视觉图

所以这里真正要回答的不是：

- “AI 能不能画图”

而是：

- “AI override 适不适合作为正式论文技术图主链”

## 2. 结论先说

当前我的判断很明确：

> **AI override 目前不适合作为正式论文技术图的主路径。**

更准确地说：

- AI 图可以作为补充路径
- 可以作为某些图号的可选 override
- 但不应该作为 `use_case / flowchart / function_structure / er` 这类正式技术图的默认主链

原因不是“模型永远不行”，而是：

> 当前系统给 AI 的输入更像“风格提示”，还不是“严格内容合同”。

## 3. 当前 AI 图链路实际吃了什么输入

当前 `ai_figure_specs` 归一化后，主要输入字段是：

- `caption`
- `chapter`
- `intent`
- `diagram_type`
- `style_notes`
- `reference_guides`
- `reference_images`

见 [tools/core/figures/ai_image_generation.py](/home/ub/myproject/workflow_bundle/tools/core/figures/ai_image_generation.py:102)。

这些字段足以告诉模型：

- 这张图大概是什么类型
- 想要什么风格
- 可以参考哪些样图

但它们并不能严格锁定：

- 必须有哪些节点
- 节点之间必须有哪些关系
- 哪些模块必须保留
- 哪些层级不能丢
- 图中哪些语义必须与正文逐项一致

这就是当前不稳的第一根源。

## 4. 当前 prompt 更像“风格控制”，不是“内容重建合同”

当前默认 prompt 已经加了很多限制，例如：

- 这是论文中的正式配图
- 白底、黑线、二维技术图风格
- 不要插画、不要海报、不要 3D
- 对不同 `diagram_type` 给出基本图法要求

见 [tools/core/figures/ai_image_generation.py](/home/ub/myproject/workflow_bundle/tools/core/figures/ai_image_generation.py:269)。

这些约束对“减少明显跑偏”有帮助，  
但它们本质上仍然是：

- 自然语言风格要求

而不是：

- 结构化图内容合同

所以 AI 仍然有很大自由度去：

- 合并节点
- 改写标签
- 省略关系
- 引入正文里并不存在的结构

这对正式论文技术图来说是不安全的。

## 5. `reference_guides` 解决的是“怎么画”，不是“具体画什么”

当前 `prepare-reference-guides` 的抽取重点是：

- 符号规范
- 布局规范
- 关系规范
- 文字规范
- 禁止项
- 常见误判点

见 [tools/core/figures/reference_guides.py](/home/ub/myproject/workflow_bundle/tools/core/figures/reference_guides.py:189)。

这说明 guide 更偏向：

- 传统技术图图法总结

而不是：

- 当前项目图内容真源

所以它确实能改善：

- 图法不传统
- 布局像海报
- 标签风格不统一

但它不能根治：

- 图中内容和正文不一致
- 语义被 AI 自己改写

换句话说，guide 主要约束的是：

- **怎么画**

不是：

- **必须画什么**

## 6. 当前实现里还存在额外的上下文污染风险

当前默认 prompt 会注入：

- `项目主题`
- `技术背景`

其中 `技术背景` 会从 `chain_platform` 推导 `chain_label`，见 [tools/core/figures/ai_image_generation.py](/home/ub/myproject/workflow_bundle/tools/core/figures/ai_image_generation.py:245)。

这会带来一个额外风险：

- 对普通非区块链项目，prompt 可能仍然带入不必要的链平台语义

这不是唯一问题，但它会进一步降低稳定性。

## 7. 当前文档其实已经在承认这条链路本身不该太自由

官方文档里已经写得很直接：

- 不应继续只靠 `reference_images` 猜图法，见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:73)
- 不应继续使用泛化“学术插画”提示词，见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:74)
- AI 图默认不属于自动发布链路，见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:77)
- `prepare-ai-figures` 只负责生成 AI PNG，最终 `figure_map` 仍由 `prepare-figures` 回写，见 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:174)

这几条放在一起，实际上已经说明：

> 当前 AI 图路径在仓库设计里本来就更像补充路径，而不是正式主链。

## 8. 哪些图最不适合默认交给 AI override

就当前 workflow 而言，下面这些图最不适合把 AI override 当默认主路径：

- **用例图**
- **流程图**
- **系统功能结构图**
- **E-R 图**

原因很简单：

- 这几类图都高度结构化
- 节点、关系、层级应当可验证
- 它们更适合走源码或 payload 驱动，而不是“参考后重画”

更适合的链路通常是：

- `PlantUML`
- `dbdia-er`
- `Graphviz`
- 自己的确定性 renderer

## 9. 哪些图相对还能考虑 AI

相对来说，下面这些图还能考虑让 AI 参与，但也不应无约束：

- 偏说明型的系统架构图
- 某些需要视觉整理的总览图

但即便是这些图，也更适合建立在：

- 结构化 payload
- 约束明确的 guide
- 内容真源明确的 spec

之上，而不是只给：

- `caption + intent + 参考图`

## 10. 当前真正的问题不是“模型太差”

把问题全归因给模型，其实会误判改造重点。

当前更真实的判断是：

- 确定性图链负责的是“语义正确”
- AI 覆盖链负责的是“视觉重绘”

但正式论文技术图最重要的首先不是视觉，而是：

- 语义正确
- 结构可信
- 与正文一致
- 可回归

一旦 AI 没有拿到严格内容合同，它再会画，也会天然不稳。

所以当前最大的问题不是：

- 模型本身偶尔不听话

而是：

- **系统把本应结构化锁定的图语义，交给了自由度很高的再生成步骤**

## 11. 对后续泛化的直接启示

如果后续继续推进 workflow 泛化，我认为图件侧最重要的不是：

- 再打磨一轮泛提示词
- 再多塞几张参考图
- 再换一个生图模型

而是：

1. 把 AI override 从“默认增强”继续降级成“显式白名单能力”
2. 对 `use_case / flowchart / function_structure / er` 默认优先回到确定性链路
3. 如果保留 AI 图，就必须给它新增“内容合同输入”
4. 与其让 AI 重画正式技术图，不如继续把确定性 renderer 做得更像传统论文图

## 12. 当前结论

一句话总结：

> 当前 AI override 不稳，不是偶发模型问题，而是因为它解决的是“风格重绘”，却没有拿到“严格内容锁定”。  
> 对正式论文技术图来说，这使它天然不适合作为主链，只适合作为受控补充路径。

所以从工程优先级上看，后续更值得做的是：

- 强化确定性图链
- 降低 AI override 的默认中心性
- 把 AI 图从“重画正式图”改成“在严格合同下补充少数图号”
