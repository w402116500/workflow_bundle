# 当前工作流更像什么：内核还是 skill

## 1. 为什么要回答这个问题

当我们讨论 workflow 的后续方向时，一个容易混淆的问题是：

- 当前这套东西到底只是一个 skill
- 还是已经是一个更重的 workflow 内核

这个判断会直接影响后续泛化思路。

如果它只是 skill，那么问题主要是：

- 提示词怎么写
- skill 协议怎么优化

如果它已经是内核，那么问题就会变成：

- 项目差异是否已经被封装到配置、画像和合同层
- 状态机是否足够稳定
- skill 只是调用层，还是核心逻辑承载层

## 2. 结论先说

更准确的判断是：

> 当前 `workflow_bundle` 不是单纯的 skill，  
> 而是一个“领域工作流内核 + skill 协议层”的组合。

也就是说：

- 它**有 skill 的一面**
- 但它**不只是 skill**

## 3. 为什么它看起来很像 skill

因为当前正文执行协议里，skill 的确是正式执行面的一部分。

典型证据：

- [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:3)
  - 当前阶段不提供一键 `write-chapter`
  - 要求执行者按 packet 与本地 skill 逐章完成写作与润色
- [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:27)
  - 新对话需要先阅读 `workflow/skills/thesis-workflow-orchestrator/SKILL.md`
- [workflow/skills/thesis-workflow-orchestrator/SKILL.md](/home/ub/myproject/workflow_bundle/workflow/skills/thesis-workflow-orchestrator/SKILL.md:1)
  - 明确把自己定义成新的 AI 对话接手 workflow 的执行契约

这说明从“AI 如何被约束来执行 workflow”的角度看，当前系统确实很像一个 repository-specific skill system。

## 4. 为什么它又明显不只是 skill

因为 skill 通常只有：

- 一套提示
- 一套执行规则
- 一套操作约定

而当前 `workflow_bundle` 已经有了大量 skill 之外的正式能力。

### 4.1 正式 CLI 主链

当前已有完整主链：

- `intake`
- `extract-code`
- `extract`
- `scaffold`
- `literature`
- `prepare-outline`
- `prepare-writing`
- `prepare-chapter`
- `release-verify`

这不是单纯 skill 会拥有的结构。

### 4.2 正式状态机

当前章节执行有明确状态流：

- `pending -> prepared -> drafted -> polished -> reviewed`

见 [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:62)

这说明它不是“随便写完就行”，而是一个可恢复、可推进的状态机。

### 4.3 正式 workspace snapshot

当前还存在专门的接手状态快照：

- [tools/core/runtime/workspace_snapshot.py](/home/ub/myproject/workflow_bundle/tools/core/runtime/workspace_snapshot.py:6)

它会返回：

- `phase`
- `next_commands`
- `blocking_issues`
- `chapter_status`
- `constraints`
- `source_of_truth`

这已经是 workflow runtime 的特征，不是普通 skill 的特征。

### 4.4 正式文件产物和交付链

当前 workflow 还有大量正式产物：

- `material_pack`
- `project_profile`
- `thesis_outline`
- `chapter_queue`
- `release_summary`
- `final_summary`

以及正式交付链：

- `release-preflight`
- `release-build`
- `release-verify`
- `postprocess`

这进一步说明它已经超过“提示词套件”的范畴。

## 5. 当前更合理的三层理解

更合适的理解方式是把当前系统看成三层：

```mermaid
flowchart TD
    A[workflow 内核]
    B[skill 协议层]
    C[AI 执行者]

    A --> B
    B --> C
```

### 5.1 `workflow` 内核

负责：

- CLI 主链
- workspace 状态
- 抽材
- 章节状态机
- 图件准备
- 发布与校验

### 5.2 skill 协议层

负责：

- 告诉 AI 如何接手
- 告诉 AI 先读什么
- 告诉 AI 每一章如何 draft / polish / review
- 告诉 AI 什么时候不能乱继续

### 5.3 AI 执行者

负责：

- 按 skill 规则消费 workflow 内核
- 真正去写章、润色、检查问题
- 在需要时调用内核命令推进状态

## 6. 这对后续泛化意味着什么

这个判断很重要，因为它决定了后面优先改哪一层。

如果误把当前系统当成“只是一个 skill”，就容易把后续问题理解成：

- 再改 prompt
- 再调 skill
- 再换模型

但当前最核心的问题其实不在这里。

真正需要泛化的是：

- 项目画像
- 模块识别
- 章节合同
- 图件合同
- 人工确认点

这些都更偏 **workflow 内核层**，而不是 skill 协议层。

skill 当然也要继续优化，但它现在不是最主要的瓶颈。

## 7. 当前结论

一句话总结：

> 当前项目“看起来像 skill”，是因为 skill 在执行层里很重要；  
> 但从结构上看，它已经明显是一个带 skill 协议层的领域工作流内核。

所以后续如果要先做通用化，优先改的应该是：

- workflow 内核里的项目画像、抽材 schema、章节骨架和规则边界

而不是优先把它当成一个纯 skill 系统去优化。
