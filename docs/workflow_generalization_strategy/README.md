# Workflow Generalization Strategy

## 目标

本目录用于沉淀 `workflow_bundle` 从“区块链系统论文优先的工作流”继续推进到“真正可用的通用计算机类系统论文工作流”时的判断、边界和实施顺序。

这里讨论的是：

- 如何让当前 workflow 更适合普通计算机本科系统设计与实现类论文
- 如何降低区块链、健康档案、溯源等历史画像的中心性
- 如何安排泛化工作的优先顺序

这里暂时**不讨论**：

- `LangGraph`
- `Temporal`
- 平台 UI
- 多用户平台化
- LLM service layer

这些内容仍然放在 [docs/agent_platform_strategy](../agent_platform_strategy/README.md)。

## 当前状态

- 当前 generalized mainline 实施已经完成，`workflow_bundle` 不再只是“区块链系统论文优先”的工作流。
- 当前 workflow/workspace semantic isolation 切片已经落地：项目族语义优先进入 workspace-local `docs/writing/semantic_profile.json`，自动生成的 profile 需要 `project_profile_pending_review` 确认，旧健康档案/溯源内置域包默认不再启用。
- 当前正式运行口径应优先以这些文档为准：
  - `workflow/README.md`
  - `workflow/WORKSPACE_SPEC.md`
  - `workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md`
  - `workflow/references/command-map.md`
  - 本目录中的 `10-14`
- 本目录中的 `01-09` 仍然保留，但它们现在更适合被理解为：
  - 实施前判断
  - 原始问题诊断
  - 图件策略形成过程
  而不是当前 runtime/命令行为的唯一真源。

## 文档索引

- [01-generalization-roadmap.md](01-generalization-roadmap.md)
  - 当前定位：历史路线图与阶段目标背景
  - 工作流泛化的目标边界
  - 建议的 5 批实施顺序
  - 每一批的重点文件、目标和完成标志

- [02-manual-checkpoints-and-current-signals.md](02-manual-checkpoints-and-current-signals.md)
  - 当前 workflow 里的人工确认点
  - 哪些已经有显式信号
  - 哪些还只是协议约定
  - 这对后续泛化意味着什么

- [03-why-projects-keep-forcing-kernel-changes.md](03-why-projects-keep-forcing-kernel-changes.md)
  - 为什么新项目经常逼着我们改 workflow 内核
  - 当前哪些差异被写进了代码，而不是配置层
  - 这对后续泛化顺序意味着什么

- [04-workflow-kernel-vs-skill-layer.md](04-workflow-kernel-vs-skill-layer.md)
  - 当前 workflow 到底更像 skill 还是更像内核
  - skill 在当前系统中的真实位置
  - 为什么后续泛化重点仍然在内核层

- [05-chapter-and-figure-contracts-are-still-too-rigid.md](05-chapter-and-figure-contracts-are-still-too-rigid.md)
  - 当前章节合同为什么仍然偏死
  - 当前图件合同为什么仍然偏死
  - 这对后续泛化顺序意味着什么

- [06-current-workflow-figure-types.md](06-current-workflow-figure-types.md)
  - 当前定位：图件类型盘点与当前主链总览
  - 当前工作流实际会生成或正式消费哪些类型的图
  - drawio 家族 AI mainline、`dbdia-er`、`PlantUML` 和证据图的边界

- [07-why-ai-override-is-not-a-stable-primary-path.md](07-why-ai-override-is-not-a-stable-primary-path.md)
  - 当前定位：早期无约束 AI 生图旁路决策的废止说明
  - 为什么旧的“AI 只作为旁路”判断已经被当前工程合同取代
  - 当前 AI mainline 必须满足哪些控制边界

- [08-figure-tooling-plan-by-diagram-type.md](08-figure-tooling-plan-by-diagram-type.md)
  - 当前定位：每类图的当前正式生成链路
  - drawio 家族论文主图走 AI mainline
  - E-R 图走 `dbdia-er`
  - 时序图走 `PlantUML`
  - 证据图保留原始证据

- [09-reference-diagram-article-as-style-spec.md](09-reference-diagram-article-as-style-spec.md)
  - 为什么 `毕设参考图/article.md` 更适合作为图法规范源
  - 它适合补哪一层规则
  - 它不应直接承担什么职责

- [10-implementation-checklist.md](10-implementation-checklist.md)
  - 面向开发实施的总表
  - 每一批改哪些文件
  - 每一批如何验收
  - 当前补充：工作流/工作区语义隔离边界、验证结果和剩余迁移项

- [11-figure-reference-library-integration.md](11-figure-reference-library-integration.md)
  - 图件参考库怎样被当前主链消费
  - drawio 参考库如何作为 AI prompt / reference image / reference guide 输入
  - `dbdia-er` 与 `PlantUML` 参考库如何保留确定性链路

- [12-manual-approval-state-definition.md](12-manual-approval-state-definition.md)
  - 把人工确认点收成正式状态定义
  - 后续 runtime 应暴露哪些 review state

- [13-ordinary-system-validation-coverage-matrix.md](13-ordinary-system-validation-coverage-matrix.md)
  - widened `general_system` 合同当前已经覆盖到哪些普通系统项目族
  - 哪些边界已经过 fixture/selftest 验证
  - 哪些长尾普通系统边界仍待后续真实项目触发

- [14-ordinary-system-applicability-and-boundaries.md](14-ordinary-system-applicability-and-boundaries.md)
  - widened `general_system` 现在适合直接接什么类型的普通系统项目
  - 哪些项目已经接近当前合同边界
  - 出现什么信号时应考虑拆 ordinary-system variant

## 阅读建议

如果你现在只关心：

- 这个 workflow 该怎么先做通用化
- 近期该先改哪一层
- 为什么先别做平台

那先读：

1. [01-generalization-roadmap.md](01-generalization-roadmap.md)
2. [10-implementation-checklist.md](10-implementation-checklist.md)
3. [11-figure-reference-library-integration.md](11-figure-reference-library-integration.md)
