# 为什么新项目总会逼着我们改 workflow 内核

## 1. 这个问题为什么重要

如果一个新的论文项目接入 workflow 之后，执行写作任务时经常顺手就要改：

- `intake.py`
- `chapter_profile.py`
- `figures/payloads.py`
- `extraction/assets.py`

那通常不是“使用姿势不对”，而是 workflow 的泛化边界还没立住。

也就是说，项目差异没有被很好地吸收到配置层、画像层和合同层，而是直接泄漏进了内核代码。

## 2. 当前现象的本质

一句话概括：

> 当前很多项目差异还没有被数据化，而是被代码化了。

理想状态应该是：

- 新项目主要变的是配置
- 变的是 `project_profile`
- 变的是 `module spec`
- 变的是 `chapter contract`
- 变的是 `figure spec`

而不是每来一个项目就直接改 Python 逻辑。

## 3. 当前为什么会这样

### 3.1 项目类型过拟合

当前 workflow 仍然明显偏向少数几个已知画像。

典型位置：

- [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:154)
  - `derive_domain_profile(...)` 主要只识别：
    - `traceability`
    - `health_record`
    - `generic_blockchain`
- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:213)
  - 图件域推断也主要围绕健康档案、溯源、泛区块链

这意味着，只要新项目不自然落在这些画像里，就会推动你改代码。

### 3.2 默认配置仍把区块链当主路径

典型位置：

- [tools/core/shared/project_common.py](/home/ub/myproject/workflow_bundle/tools/core/shared/project_common.py:177)
  - 默认 `chapter_template_profile` 还是 `blockchain-fullstack`
- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:253)
  - `missing_inputs` 还会默认要求 `contracts/chaincode`
- [tools/core/shared/project_common.py](/home/ub/myproject/workflow_bundle/tools/core/shared/project_common.py:205)
  - 默认关键词仍偏区块链语义

所以很多新项目一开始就被带偏了。

### 3.3 章节合同和图件合同还不是可插拔层

当前项目差异大量体现在：

- 第 3 到第 6 章怎么展开
- 第 5 章模块实现怎么分
- 第 6 章测试证据怎么组织
- 用例图、架构图、页面截图怎么生成

这些规则目前仍主要在内核逻辑里，而不是稳定的 spec / profile 层里。

因此项目一变化，就容易改：

- `chapter_profile.py`
- `figures/payloads.py`
- `extraction/assets.py`
- `screenshot_profiles.py`

### 3.4 当前仍是“专家系统阶段”，不是“通用内核阶段”

更直接地说，当前 workflow 还更像：

- 对几类已知系统论文做得比较深的专家工作流

而不是：

- 新项目来了只换配置和画像就能跑的通用工作流内核

所以“写一个项目就改一次 workflow 代码”并不是偶然，它恰好暴露了内核仍在吸收项目差异。

## 4. 这说明当前真正缺的是什么

它说明当前最缺的不是：

- 再换一个模型
- 再套一个 agent 壳
- 再加一个平台 UI

而是缺下面这些稳定抽象层：

- 通用项目画像层
- 通用模块识别层
- 通用章节合同层
- 通用图件合同层
- 通用 fixture / regression 层

只有这些层成形之后，项目差异才不会继续直冲内核。

## 5. 什么情况算正常，什么情况说明又碰到内核边界了

### 正常的项目变化

如果 workflow 泛化做得足够好，新项目接入时，正常应该主要变化的是：

- workspace 配置
- 输入材料
- `project_profile`
- `thesis_outline`
- 可选的 spec / profile pack

### 不正常的项目变化

如果接一个新项目时，经常需要改下面这些文件，就说明泛化边界还没立住：

- [tools/core/intake.py](/home/ub/myproject/workflow_bundle/tools/core/intake.py:41)
- [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:154)
- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:213)
- [tools/core/extraction/assets.py](/home/ub/myproject/workflow_bundle/tools/core/extraction/assets.py:513)

这不是说这些文件以后永远不能改，而是说：

- 它们不该继续频繁承担“吸收新项目差异”的职责

## 6. 这对当前泛化路线意味着什么

这个问题正好支持当前的泛化顺序：

1. 先改默认画像和配置真源
2. 再改 intake / extract schema
3. 再改项目画像、模块识别和章节合同
4. 再改图件、截图和测试证据规则
5. 最后补画像校准关卡和 regression

因为只有先把项目差异从内核里“抽出来”，后面接再多项目，workflow 才不会一直被项目牵着改。

## 7. 当前结论

一句话总结：

> “写一个新项目就顺手改 workflow 代码” 不是偶发问题，而是当前 workflow 还没有把项目差异封装进可配置画像层和合同层的直接表现。

所以通用化的关键，不只是让 workflow “能处理更多项目”，而是要让新项目带来的变化，尽量落在配置、画像和 spec 层，而不是继续落在内核代码里。
