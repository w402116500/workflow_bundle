# 泛化实施总表

## 目的

这份文档不是继续讨论“方向对不对”，而是把前面已经定下来的泛化路线压成一份真正能指导开发开工的实施总表。

它解决 4 个问题：

- 每一批到底先改哪些文件
- 每一批产出什么
- 每一批完成后怎么验证
- 哪一批依赖前一批什么结果

## 推荐实施顺序

```mermaid
flowchart TD
    A[第 0 批 基线与护栏] --> B[第 1 批 默认画像和配置真源]
    B --> C[第 2 批 intake 和 extract schema]
    C --> D[第 3 批 项目画像 模块识别 章节合同]
    D --> E[第 4 批 稳定图件主链接入]
    E --> F[第 5 批 人工确认点显式化]
    F --> G[第 6 批 fixture 和 selftest 收尾]
```

## 当前补充：Workflow / Workspace 语义隔离

泛化主线完成后，新的维护边界是“workflow core 不再为每个项目族继续堆词表”。当前已落地的隔离切片如下：

- 项目/领域语义入口：`docs/writing/semantic_profile.json`。
- 默认配置：`semantics.enable_builtin_domain_packs=false`。
- 自动生成：`extract` 会在 profile 为空时从 SQL、API、页面、角色和流程证据生成 workspace-local 草稿。
- 待审机制：自动生成的 profile 会标记 `metadata.review_status=pending_review`，并请求 `project_profile_pending_review`；人工确认后执行 `review-state clear` 接受。
- 已接入链路：AI 生图、`dbdia-er`、写作画像、文献 query、代码证据、截图旧域规则。
- 已验证：`python3 tools/cli.py selftest` 通过，summary 为 `/tmp/workflow_bundle_selftest_zxxk5fpi/selftest_summary.json`。

剩余迁移项不再阻塞默认主链，但仍应作为后续维护目标：

- 把旧健康档案/溯源兼容 pack 物理迁出 generic core module。
- 对 `enable_builtin_domain_packs=true` 增加显式兼容 warning。
- 深化 chapter packet、role matrix、screenshot map、literature query 的隔离回归。

## 第 0 批：基线与护栏

### 目标

先固定当前基线，确保后续每一批改动都能被回归保护。

### 重点文件

- [tools/core/selftest.py](/home/ub/myproject/workflow_bundle/tools/core/selftest.py:1)
- [tools/core/validation/selftest_orchestrator.py](/home/ub/myproject/workflow_bundle/tools/core/validation/selftest_orchestrator.py:1)
- [tools/core/figures/reference_library.py](/home/ub/myproject/workflow_bundle/tools/core/figures/reference_library.py:1)

### 实施动作

- 跑当前 bundle 基线
- 确认 reference library 统一读取正常
- 确认 selftest 把图参考库也纳入检查

### 产出

- 一份当前可用的 baseline 验证结果
- 参考图资产库的统一读取接口

### 验证命令

```bash
python3 tools/cli.py version
python3 tools/cli.py reference-library --summary
python3 tools/cli.py selftest
```

## 第 1 批：默认画像和配置真源

### 目标

把“默认就是区块链系统项目”的偏置拿掉。

### 重点文件

- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:1)
- [tools/core/shared/project_common.py](/home/ub/myproject/workflow_bundle/tools/core/shared/project_common.py:1)
- [workflow/templates/project-manifest.template.json](/home/ub/myproject/workflow_bundle/workflow/templates/project-manifest.template.json:1)
- [workflow/templates/workspace-config.template.json](/home/ub/myproject/workflow_bundle/workflow/templates/workspace-config.template.json:1)

### 实施动作

- 把默认 `project_type` 收成中性系统画像
- 降低 `chain_platform` 的默认中心性
- 把 config / manifest 的能力字段改得更通用

### 产出

- 中性默认 workspace 配置
- 中性默认 manifest

### 完成标志

- 新建普通 Web 全栈项目 workspace 时，不再自然带出链上语义

## 第 2 批：intake 和 extract schema

### 目标

让普通计算机系统项目也能被正确识别和抽材。

### 重点文件

- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:1)
- [tools/core/extract.py](/home/ub/myproject/workflow_bundle/tools/core/extract.py:1)
- [tools/core/extraction/assets.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/assets.py:1)
- [tools/core/extraction/summaries.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/summaries.py:1)
- [tools/core/extraction/section_inputs.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/section_inputs.py:1)

### 实施动作

- 改 `missing_inputs`
- 把抽材结果先沉淀成中性证据包
- 把能力识别从“是不是某条链”转成“前端/后端/数据库/测试/部署/可选链能力”

### 产出

- 中性 `material_pack`
- 对普通系统友好的 extraction 结果

### 完成标志

- `Spring Boot + Vue + MySQL` 项目也能得到完整抽材结果

## 第 3 批：项目画像、模块识别、章节合同

### 目标

把项目理解和章节骨架真正做成通用内核。

### 重点文件

- [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:1)
- [tools/core/authoring/outline_preparer.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/outline_preparer.py:1)
- [tools/core/authoring/literature.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/literature.py:1)
- [tools/core/scaffold.py](/home/ub/myproject/workflow_bundle/tools/core/scaffold.py:1)

### 实施动作

- 改 domain profile 推导
- 改 module detection
- 重做第 3 到第 6 章合同
- 把区块链章节块从默认主路降成可选块

### 产出

- 更通用的 `project_profile`
- 更通用的 `thesis_outline`
- 更通用的 `chapter_queue`

### 完成标志

- 普通校园系统、管理系统、电商系统都能得到合理章节骨架

## 第 4 批：稳定图件主链接入

### 目标

把已经整理好的图件参考库接进当前正式 workflow 主链：

- drawio 家族论文主图作为 AI mainline 的参考输入
- `dbdia-er` 与 `PlantUML` 作为保留的本地确定性链路

### 依赖前置

- 第 3 批已能提供中性模块、层级、流程、实体信息

### 重点文件

- [tools/core/figures/reference_library.py](/home/ub/myproject/workflow_bundle/tools/core/figures/reference_library.py:1)
- [tools/core/figures/ai_image_generation.py](/home/ub/myproject/workflow_bundle/tools/core/figures/ai_image_generation.py:1)
- [tools/core/figures/orchestrator.py](/home/ub/myproject/workflow_bundle/tools/core/figures/orchestrator.py:1)
- figure spec、prompt manifest 和 final `figure_map` 相关逻辑

### 当前正式主链

- 用例图：AI mainline
- 系统架构图：AI mainline
- 流程图：AI mainline
- 功能结构图：AI mainline
- E-R 图：`dbdia-er`
- 时序图：`PlantUML`

### drawio 参考库的当前角色

- 作为 AI prompt / reference image / reference guide 输入
- 不再作为本地 `.drawio` 实例化或 `drawio-desktop` 导出链
- 不再作为默认 `reference-source` 执行链

### 产出

- `prepare-ai-figures` 可消费 drawio 参考输入并生成 AI PNG
- `prepare-figures` 统一登记 AI PNG、`dbdia-er` PNG、`PlantUML` PNG 到 `figure_map`
- 默认正式导出件统一为 PNG

### 完成标志

- 普通系统项目能按当前混合主链产出主要技术图
- drawio 家族缺少 AI PNG 时会被 `prepare-figures` / release 检查阻断
- `4.2` 和 `4.6` 保留可重复生成侧车文件

## 第 5 批：人工确认点显式化

### 目标

把目前停留在“协议约定”的人工点，升级成正式状态。

### 重点文件

- [tools/core/runtime/workspace_snapshot.py](/home/ub/myproject/workflow_bundle/tools/core/runtime/workspace_snapshot.py:1)
- [tools/core/runtime/phase_actions.py](/home/ub/myproject/workflow_bundle/tools/core/runtime/phase_actions.py:1)
- 相关 runtime / authoring 状态文件

### 实施动作

- 明确画像确认状态
- 明确大纲确认状态
- 明确章节 review 状态
- 明确终稿交付确认状态

### 产出

- 可读的 approval-like workflow state
- 更稳定的新对话接管能力

### 完成标志

- 新对话里的执行者能靠状态而不是靠猜，知道哪里必须停下

## 第 6 批：fixture 和 selftest 收尾

### 目标

让泛化能力有最基本的回归保护。

### 重点文件

- [tools/core/selftest.py](/home/ub/myproject/workflow_bundle/tools/core/selftest.py:1)
- `workflow/fixtures/`
- `workflow/configs/examples/`

### 实施动作

- 增一个非区块链通用 fixture
- 把图参考库和通用项目路线纳入回归
- 校验 AI 图仍保持旁路定位

### 产出

- 通用项目 fixture
- 更完整的 selftest 基线

### 完成标志

- 泛化后的主链有回归保护

## 当前最推荐的开工顺序

如果只按最小风险实施，建议真实动手顺序就是：

1. 第 0 批 基线与护栏
2. 第 1 批 默认画像和配置真源
3. 第 2 批 intake 和 extract schema
4. 第 3 批 项目画像、模块识别、章节合同
5. 第 4 批 稳定图件主链接入
6. 第 5 批 人工确认点显式化
7. 第 6 批 fixture 和 selftest 收尾

## 当前结论

这份总表的核心意思只有一句：

> **先把项目理解层做通，再把稳定图件主链接进来，最后补人工点和回归保护。**
