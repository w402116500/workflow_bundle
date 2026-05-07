# 当前工作流实际会生成哪些类型的图

> 状态说明
>
> 这份文档保留的是图件类型盘点视角，帮助理解 workflow 曾经有哪些图型入口与分层。
> 当前正式 deterministic mainline、AI side-lane policy 和 reference-library 接线，请优先以：
> `workflow/README.md`、`workflow/WORKSPACE_SPEC.md`、
> `docs/workflow_generalization_strategy/11-figure-reference-library-integration.md`
> 以及各 reference README 为准。

## 1. 为什么要单独回答这个问题

讨论 workflow 泛化时，如果只说“会生成图”，其实不够具体。  
真正重要的是：

- 当前工作流到底主要生成哪些图
- 哪些是正式主路径
- 哪些是可选扩展
- 哪些严格来说属于证据类图片，而不是设计图

把这件事说清楚，后面我们才容易判断：

- 现在哪些图类型已经够用
- 哪些图类型仍然明显带历史领域偏置
- 通用化时最该先泛化哪一层图件合同

## 2. 结论先说

当前工作流实际会生成或正式消费的图，大致可以分成四层：

1. 正文结构图
2. 数据库 E-R 图
3. UML / 可源码化技术图
4. 证据类图片

如果只看最主流、最成熟的部分，当前工作流最典型会出的图是：

- 用例图
- 系统架构图
- 核心业务流程图
- 系统功能结构图
- 数据库 E-R 图
- 页面截图 / 测试截图
- 代码截图

## 3. 第一类：正文结构图

这是当前 workflow 中最核心的一类正式图片资源。

执行协议里已经明确写了：

- 全文章节完成后执行 `prepare-figures`
- 生成第 4/5 章所需结构图、流程图和功能结构图

见 [workflow/CHAPTER_EXECUTION.md](/home/ub/myproject/workflow_bundle/workflow/CHAPTER_EXECUTION.md:37)。

结合当前配置和图件实现，正文结构图主要包括：

- **用例图**
- **系统架构图**
- **核心业务流程图**
- **系统功能结构图**

在当前配置规范里，AI 技术图推荐的 `diagram_type` 也明确包含：

- `use_case`
- `function_structure`
- `flowchart`
- `architecture`

见 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:163)。

因此，这一类图可以理解为：

- 直接服务第 4 章系统设计
- 部分也服务第 5 章系统实现导入说明

## 4. 第二类：数据库 E-R 图

这一类图在当前系统里是单独对待的，不和普通 AI 技术图混成一条链。

正式支持方式是：

- `er_figure_specs`
- `dbdia-er`

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:90) 和 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:192)。

它的特点是：

- 偏确定性生成
- 适合数据库设计章节
- 强调可重复生成和可回归

所以 E-R 图当前已经是一个相对成熟、比较正式的图类，不只是“可能支持一下”。

## 5. 第三类：UML / 可源码化技术图

这类图的特点不是“长什么样”，而是：

- 有源码
- 可重复生成
- 不靠临时截图

当前 workflow 已经支持：

- `plantuml_figure_specs`

它适合承载：

- **流程图**
- **用例图**
- **其他 UML 图**

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:87) 和 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:184)。

这说明当前系统除了内置图件模板之外，也已经支持“用源码驱动正式图”这条路径。

## 6. 第四类：证据类图片

这一类图严格说不全是“系统设计图”，但在论文工作流里同样是正式图片资源。

当前主要包括：

- **页面截图 / 测试截图**
- **代码截图**

### 6.1 页面截图 / 测试截图

当前第 5 章和第 6 章会正式消费这类图。  
在代码里，这类资产使用：

- `asset_type = figures`
- `kind = test-screenshot`

见 [tools/core/figures/page_screenshots.py](/home/ub/myproject/workflow_bundle/tools/core/figures/page_screenshots.py:261)。

它们通常用于：

- 页面实现展示
- 功能测试结果展示
- 关键业务流界面证明

### 6.2 代码截图

这类图不是 `prepare-figures` 才生成，而是更早在 `extract-code` 阶段就准备。

官方说明里已经明确写了：

- `extract-code` 会把代码片段摘录到 `code_snippets/`
- 同时生成白底黑字代码截图到 `docs/materials/code_screenshots/`

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:60)。

因此代码截图可以理解成：

- 第 5 章实现证据的一部分
- 更偏“材料资产”，但在最终论文里仍然是正式图资源

## 7. AI 图和内置图的关系

当前系统并不是所有图都只能靠一种方式出。

现在存在两条正式路径：

### 7.1 内置 / 确定性路径

主要由：

- `prepare-figures`
- 内置 payload
- Pillow / Graphviz / PlantUML / dbdia

构成。

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:79)。

### 7.2 AI 图路径

主要由：

- `prepare-reference-guides`
- `prepare-ai-figures`
- `ai_figure_specs`

构成。

当前推荐优先给这些 AI 技术图启用 guide：

- `use_case`
- `architecture`
- `flowchart`
- `function_structure`

见 [workflow/README.md](/home/ub/myproject/workflow_bundle/workflow/README.md:71) 和 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:172)。

需要注意的是：

- `prepare-ai-figures` 只负责生成 AI PNG
- 最终 `figure_map` 仍由 `prepare-figures` 统一回写

见 [workflow/WORKSPACE_SPEC.md](/home/ub/myproject/workflow_bundle/workflow/WORKSPACE_SPEC.md:174)。

所以 AI 图在当前系统里更像：

- 图件生产的一个分支

而不是：

- 完全独立的最终出口

## 8. 当前最成熟的图类是什么

如果不谈“理论上支持什么”，只谈当前最稳定、最成熟、最像正式主路径的图类，那么主要是：

- 用例图
- 系统架构图
- 系统功能结构图
- 核心业务流程图
- 数据库 E-R 图
- 第 5 章页面截图 / 测试截图
- 第 5 章代码截图

这些基本可以认为已经构成了当前 workflow 的“图件核心集合”。

## 9. 当前图件支持的限制也很明显

虽然图类型已经不少，但它们并不完全通用。

当前比较明显的限制是：

- 用例图和架构图的默认 payload 仍偏健康档案、溯源、泛区块链
- 第 5 章页面截图的组织方式仍偏向既有实现章合同
- AI 技术图虽然支持 guide，但主流类型仍集中在少数几类结构图

所以当前图件系统更准确的状态是：

- 图类型已经不少
- 但“图件合同”还没有完全摆脱既有领域偏置

## 10. 当前结论

一句话总结：

> 当前工作流已经能正式处理结构图、流程图、功能结构图、用例图、E-R 图，以及页面截图和代码截图；  
> 但真正最成熟的主轴仍然是“系统设计图 + 第 5 章证据图”，而不是一个已经完全通用的图件体系。

所以后续如果做 workflow 泛化，图件侧最重要的不是单纯“再增加图的种类”，而是：

- 让这些已有图类对普通计算机系统项目也自然适配
- 让图件合同从领域模板走向项目结构驱动
