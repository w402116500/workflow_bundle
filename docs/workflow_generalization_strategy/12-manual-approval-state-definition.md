# 人工确认状态定义

## 目的

这份文档不是继续讨论“哪些地方应该人审”，而是把它们收成后续真正可落地的状态定义。

当前问题已经在 [02-manual-checkpoints-and-current-signals.md](02-manual-checkpoints-and-current-signals.md) 里说清楚了：

- 有些人工点已经有显式信号
- 有些仍然只是流程协议

这份文档要做的是把“协议”变成“状态定义”。

## 当前原则

人工确认点应该满足 3 条：

- 能被 `workspace_snapshot` 显式读到
- 能被 `phase_actions` 显式引导
- 新对话里的执行者不需要靠猜来判断是否应停下

## 推荐状态列表

### 1. 项目接入确认

- `intake_pending_review`
- `intake_reviewed`

用途：

- `intake` 后先确认项目识别是否正确
- 确认路径和缺失材料判断是否正确

### 2. 项目画像确认

- `project_profile_pending_review`
- `project_profile_reviewed`

用途：

- `extract / scaffold` 后确认系统类型、模块理解、角色理解是否正确

### 3. 大纲确认

- `outline_pending_review`
- `outline_reviewed`

用途：

- `prepare-outline / prepare-writing` 后确认章节骨架和模块拆分是否合理

### 4. 单章审核确认

- `chapter_review_required`
- `chapter_reviewed`

用途：

- 把当前 `polished -> reviewed` 的约定，进一步显式化

### 5. 图件审核确认

- `figure_review_required`
- `figure_reviewed`

用途：

- 对少数需要人工验收的图件，例如 AI override 图或高风险用例图

### 6. 最终交付确认

- `final_delivery_pending_review`
- `final_delivery_reviewed`

用途：

- `release-verify / postprocess` 后确认终稿是否真的可交付

## 这些状态应挂在哪些阶段

```mermaid
flowchart TD
    A[intake] --> B[intake_pending_review]
    B --> C[extract / scaffold]
    C --> D[project_profile_pending_review]
    D --> E[prepare-outline / prepare-writing]
    E --> F[outline_pending_review]
    F --> G[chapter drafting]
    G --> H[chapter_review_required]
    H --> I[prepare-figures / release]
    I --> J[figure_review_required]
    J --> K[final_delivery_pending_review]
```

## 当前哪些可以复用现有状态

### 已有较强信号

- `polished`
- `reviewed`
- `manual_pending`
- packet / outline drift blocker

### 可在现有基础上升级

- 把 `chapter-review` 相关引导正式映射到 `chapter_review_required`
- 把 `prepare-outline` 后的“请先锁大纲”正式映射到 `outline_pending_review`

## 对 runtime 的接入建议

### `workspace_snapshot`

后续应显式暴露：

- 当前是否存在 pending review
- 当前 pending review 的类型
- 当前 pending review 对应的下一步动作

### `phase_actions`

后续应根据状态明确给出：

- `review-intake`
- `review-project-profile`
- `review-outline`
- `review-chapter`
- `review-figure`
- `review-final-delivery`

## 为什么这一步必须做

如果不把这些人工点正式状态化，就会继续出现：

- 新对话执行者靠文档猜测
- 同一阶段不同操作者理解不一致
- workflow 看起来能自动推进，但其实应该停下

## 当前结论

后续泛化真正要落地，不仅要改项目理解和图件主链，还必须把人审点升级成：

> **正式状态，而不是执行经验。**
