# 工作流泛化路线图

> 状态说明
>
> 这份文档保留的是 generalized mainline 实施前后的路线图语义，用来说明为什么按这条顺序推进。
> 当前正式运行口径、命令行为与已落地状态，请优先以：
> `workflow/README.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/references/command-map.md`、
> 以及本目录的 `10-14` 为准。

## 1. 当前目标

这一轮目标不是做平台，而是先把 `workflow_bundle` 做成真正可用的通用计算机类系统论文工作流。

这里的“通用”应当明确限定为：

- 计算机类本科毕业论文
- 系统设计与实现型论文
- 有真实项目代码、前后端、数据库、接口、页面、测试证据

不纳入这一轮的类型：

- 纯算法研究型论文
- 纯实验型论文
- 纯理论型论文
- 只有论文题目、没有真实项目材料的输入

## 2. 这轮为什么先不做平台

因为当前最核心的问题不是：

- 没有 agent 壳
- 没有平台 UI
- 没有多用户能力

而是：

- 默认画像仍偏区块链
- `chain_platform` 仍然是很多逻辑的主轴
- 抽材 schema 仍带链平台和既有行业叙事
- 章节合同仍对健康档案/溯源类项目更友好

如果这些不先改，平台化只会把当前偏差放大。

## 3. 总体原则

这一轮泛化应遵守以下原则：

- 不推翻现有 CLI 主链
- 不打断 `intake -> extract-code -> extract -> scaffold -> literature -> prepare-outline -> prepare-writing`
- 不先碰平台运行时
- 先改项目理解和章节骨架，再改图件和测试规则
- 先支持“通用计算机系统论文”，不要试图一次覆盖所有论文类型

## 4. 推荐实施顺序

建议严格按下面 5 批推进。

```mermaid
flowchart LR
    A[第一批 默认画像和配置真源] --> B[第二批 intake 和抽材 schema]
    B --> C[第三批 项目画像 模块识别 章节合同]
    C --> D[第四批 图件 截图 测试证据规则]
    D --> E[第五批 画像校准关卡 fixture selftest]
```

## 5. 第一批：默认画像和配置真源

### 目标

先把“默认就是区块链项目”的偏置拿掉。

### 重点文件

- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:41)
- [tools/core/shared/project_common.py](/home/ub/myproject/workflow_bundle/tools/core/shared/project_common.py:127)
- [workflow/templates/project-manifest.template.json](/home/ub/myproject/workflow_bundle/workflow/templates/project-manifest.template.json:1)
- [workflow/templates/workspace-config.template.json](/home/ub/myproject/workflow_bundle/workflow/templates/workspace-config.template.json:1)

### 要做什么

- 默认 `project_type` 不再是 `blockchain-fullstack`
- 引入更中性的默认画像，例如 `generic-fullstack-system`
- `chain_platform` 从默认中心字段降级为可选能力字段
- config / manifest 开始表达更通用的系统能力

### 完成标志

- 新建普通 Web 全栈项目 workspace 时，不会默认带出链上语义
- 默认关键词、默认 chapter profile 不再假定项目一定有区块链层

## 6. 第二批：intake 和抽材 schema

### 目标

让系统先正确理解项目，再生成后续写作输入。

### 重点文件

- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:104)
- [tools/core/extract.py](/home/ub/myproject/workflow_bundle/tools/core/extract.py:122)
- [tools/core/extraction/assets.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/assets.py:513)
- [tools/core/extraction/summaries.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/summaries.py:85)
- [tools/core/extraction/section_inputs.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/section_inputs.py:12)

### 要做什么

- `missing_inputs` 不再围绕 `contracts/chaincode`
- 抽材结果先沉淀成中性证据包
- 项目能力识别从“是不是某条链”转成“有没有前端、后端、数据库、测试、部署、可选链模块”
- 减少 `no chain module detected` 这类对普通项目不友好的默认表述

### 完成标志

- 普通 Spring Boot + Vue + MySQL 项目也能得到完整且中性的抽材结果
- 抽材结果不再默认带链平台导向语义

## 7. 第三批：项目画像、模块识别和章节合同

### 目标

把“项目理解”这一层真正做通用。这一批是泛化工作的核心。

### 重点文件

- [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:154)
- [tools/core/authoring/outline_preparer.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/outline_preparer.py:157)
- [tools/core/authoring/literature.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/literature.py:31)
- [tools/core/scaffold.py](/home/ub/myproject/workflow_bundle/tools/core/scaffold.py:122)

### 要做什么

- `derive_domain_profile(...)` 不再只落到 `health_record / traceability / generic_blockchain`
- `_detect_modules(...)` 改成按页面、接口、实体、控制器、业务流抽通用模块
- 第 3 到第 6 章按“模块图 + 能力图”生成
- 区块链章节块从默认主路径改成可选章节块

### 完成标志

- 普通校园系统、管理系统、电商系统都能生成合理的第 3 到第 6 章结构
- 章节骨架不再默认围绕链上、链码、审计来组织

## 8. 第四批：图件、截图和测试证据规则

### 目标

让第 5 章和第 6 章对普通系统项目也真正可用。

### 重点文件

- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:213)
- [tools/core/figures/page_screenshots.py](/home/ub/myproject/workflow_bundle/tools/core/figures/page_screenshots.py:10)
- [tools/core/extraction/screenshot_profiles.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/screenshot_profiles.py:6)
- [tools/core/extraction/code_evidence.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/code_evidence.py:106)

### 要做什么

- 图件生成不再只偏健康档案/溯源
- 页面截图规则支持普通管理系统和业务系统
- 测试截图与测试章节规则支持通用 Web 全栈项目
- 第 5 章代码证据按通用模块稳定组织

### 完成标志

- 普通系统项目无需大量特判，也能产出合理的实现章和测试章支撑材料

## 9. 第五批：画像校准关卡、fixture 和 selftest

### 目标

避免 workflow 因项目误判而把整篇论文带偏。

### 重点范围

- `scaffold` / `prepare-outline` / `prepare-writing` 之间的状态推进
- [tools/core/selftest.py](/home/ub/myproject/workflow_bundle/tools/core/selftest.py:1)
- `workflow/fixtures/`
- `workflow/configs/examples/`

### 要做什么

- 在正式写作前增加显式画像校准关卡
- 必须确认：
  - `project_profile`
  - `thesis_outline`
  - `chapter_queue`
- 新增一个非区块链的通用 fixture
- selftest 同时覆盖：
  - 区块链系统 fixture
  - 普通全栈系统 fixture

### 完成标志

- workflow 在正式进入写作前能显式停下来等待画像确认
- 泛化后的能力有最基本的回归验证保护

## 10. 推荐执行顺序为什么是这样

原因很简单：

- 如果默认画像没改，中后段全都会继续带偏
- 如果抽材 schema 没改，后面章节合同也会建立在错误材料上
- 如果项目画像和模块识别没改，图件和测试规则只能一直打补丁

所以正确顺序不是：

- 先改测试章
- 先改图件
- 先做平台

而应该是：

1. 先改默认画像和配置真源
2. 再改 intake / extract
3. 再改 chapter profile / outline / modules
4. 再改 figures / screenshots / tests
5. 最后补 calibration gate / fixture / selftest

## 11. 当前结论

如果近期只做一件最重要的事，那就是：

> **先把项目识别、材料抽取、章节骨架这三层做通用。**

只要这三层真正通了，`workflow_bundle` 才能从“区块链系统论文优先工作流”走向“可用的通用计算机系统论文工作流”。

## 12. 当前普通系统覆盖结论

截至当前实现阶段，widened `general_system` 合同已经不只是理论路线，而是已经跨 10 类普通系统 fixture 回归通过：

- 资产管理
- 图书管理
- 报修 / 工单
- 预约 / 订座
- 宿舍 / 物业
- 看板 / 后台分析
- 审批 / 申请流
- 强分析 / 决策看板
- 跨部门 / 多级审批
- 公共服务 / 非校园工单

详细覆盖矩阵见：

- [13-ordinary-system-validation-coverage-matrix.md](13-ordinary-system-validation-coverage-matrix.md)

这说明当前普通系统泛化已经越过“只对一个校园 CRUD 例子成立”的阶段，进入“有一套可被回归保护的 widened ordinary-system contract”阶段。
