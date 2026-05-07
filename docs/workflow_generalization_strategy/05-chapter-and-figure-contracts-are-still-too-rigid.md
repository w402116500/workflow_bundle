# 当前章节合同和图件合同为什么还偏死

## 1. 这个问题为什么重要

如果一个 workflow 在面对不同项目时：

- 章节虽然能写，但总像在套既有模板
- 图虽然能出，但总像在复用少数几个项目的图件理解

那它通常不是“完全不能扩展”，而是：

> 当前的章节合同和图件合同还没有真正通用化。

这正是当前 `workflow_bundle` 的一个核心现状。

## 2. 结论先说

更准确的判断是：

- 当前章节写法 **不是全文逐句写死**
- 但章节结构、资产要求、证据组织方式 **约束得已经比较重**
- 当前图件生成 **不是每张图完全写死**
- 但图件类型、默认 payload 和生成路径 **模板化程度仍然很高**

也就是说，当前的问题不是“完全静态模板”，而是：

> **章节合同和图件合同仍然偏向少数既有领域项目，灵活性和通用性都还不够。**

## 3. 章节为什么说“没有完全写死，但仍然偏死”

### 3.1 大章节顺序本来就是固定骨架

这部分是设计使然，不是问题本身。

当前执行协议明确要求：

- 大章节顺序固定
- 小节结构按 `project_profile` 和 chapter packet 动态生成

见 [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:109) 和 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:58)。

所以“固定大章节骨架”本身不是坏事，它是系统设计与实现类论文 workflow 的正常约束。

### 3.2 真正偏死的是章节合同层

当前并不是只生成一个目录，然后让写作者自由发挥。  
`chapter_profile.py` 实际会给章节生成比较强的合同，例如：

- `required_assets`
- `required_table_types`
- `placeholder_policy`
- 章节节点结构
- 模块级子功能结构

见 [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:20)。

这意味着“这一章要怎么写”，并不是宽松建议，而是被写成了较具体的规则。

### 3.3 第 5 章当前约束尤其强

第 5 章系统实现不是只要求“按模块写”，而是进一步约束了：

- 模块如何拆
- 子功能如何命名
- 后端实现和前端实现如何落到子功能段里
- 页面截图应该落在哪些节

典型例子见 [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:47) 和 [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:94)。

另外执行协议也明确要求：

- 第 5 章必须优先消费真实代码证据
- 必须按模块合同写后端实现、前端实现和真实代码证据

见 [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:143)。

所以第 5 章当前更像：

- “被约束的实现章生成合同”

而不是：

- “给一个目录后自由撰写”

### 3.4 当前章节合同还带明显的历史领域偏置

当前 `derive_domain_profile(...)` 仍主要落到：

- `traceability`
- `health_record`
- `generic_blockchain`

见 [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:154)。

而 `_detect_modules(...)` 也仍然大量围绕这几类项目组织模块和子功能，见 [tools/core/authoring/chapter_profile.py](/home/ub/myproject/workflow_bundle/tools/core/authoring/chapter_profile.py:199)。

这就导致：

- 新项目虽然不是完全不能接
- 但章节合同仍容易被既有画像牵着走

## 4. 图件为什么说“没有完全写死，但仍然偏死”

### 4.1 图件正式出口并不是随便插图

当前图件有明确链路：

- `prepare-reference-guides`
- `prepare-ai-figures`
- `prepare-figures`

其中正式出口是 `prepare-figures`，它统一回写 `figure_map`。  
见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:69) 和 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:81)。

所以图件本来就是“合同化输出”，不是写作者随便找图替换。

### 4.2 但很多默认 payload 仍然是领域模板

当前 `tools/core/figures/payloads.py` 里已经能看出明显的领域模板分支：

- 溯源用例图 payload
- 健康档案用例图 payload
- 通用区块链用例图 payload

见：

- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:43)
- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:110)
- [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:161)

而域推断本身也仍主要在：

- `health_record`
- `traceability`
- `generic_blockchain`

见 [tools/core/figures/payloads.py](/home/ub/myproject/workflow_bundle/tools/core/figures/payloads.py:196)。

这说明图件逻辑虽然不是单一硬编码，但仍然是：

- “先落入少数几个既有领域模板，再生成图”

### 4.3 当前图件系统已经支持扩展，但默认中心还不够通用

现在并不是完全没有扩展能力。  
当前已经支持：

- `ai_figure_specs`
- `static_figure_specs`
- `plantuml_figure_specs`
- `er_figure_specs`

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:69) 和 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:84)。

这说明图件系统已经不是死板的一条路。

但问题在于：

- 默认内置语义仍然偏少数项目
- 图件合同仍没有完全建立在“项目能力图 / 模块图 / 页面图”上

所以它现在更像：

- “可扩展的领域模板图件系统”

而不是：

- “真正通用的系统论文图件系统”

## 5. 当前真正的问题不是什么

这里要避免两个误判。

### 5.1 不是“章节和图完全固定死了”

因为当前确实已经存在：

- 动态小节生成
- 基于 `project_profile` 的章节展开
- 多种图件 spec 扩展入口

所以不能把它说成是纯静态模板系统。

### 5.2 也不是“已经足够通用了”

因为当前真正起主导作用的，仍然是：

- 少数领域画像
- 既有模块合同
- 既有图件 payload 模板

所以它也远没有达到“随便一个普通计算机系统项目进来都自然匹配”的程度。

## 6. 这对后续泛化意味着什么

这件事会直接影响泛化优先级。

如果章节合同和图件合同仍然偏死，那么后面接普通项目时就很容易发生两种情况：

- 章节结构勉强能生成，但语义不自然
- 图能生成，但表达的是旧画像，不是当前项目

所以后续泛化不应该只停留在：

- 改几个默认词
- 放宽几个判断条件

而应该进一步推进到：

- 让章节合同从“领域模板驱动”转成“模块图 + 能力图驱动”
- 让图件合同从“少数项目 payload 模板”转成“项目结构 spec 驱动”

## 7. 当前结论

一句话总结：

> 当前 workflow 的章节和图都不是完全写死的，  
> 但它们都仍然处在“带扩展能力的强模板阶段”，还没有进入真正通用的合同阶段。

所以如果后续目标是：

- 新项目进来尽量不改内核
- 普通计算机系统论文自然适配

那章节合同和图件合同就是必须继续泛化的核心边界。
