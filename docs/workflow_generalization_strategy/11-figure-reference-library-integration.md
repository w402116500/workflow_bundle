# 图件参考库接线文档

## 目的

这份文档解决的是一个很具体的问题：

- 图件参考库已经整理好了
- 统一读取器也已经存在
- 但 workflow 还没有正式把这些参考库接进 `prepare-figures` 主链

所以这里不再讨论“选什么工具”，而是说明：

- `reference_library` 怎么被 workflow 消费
- 哪些图先接
- 哪些图暂不接

## 当前正式参考库

当前已有三组正式参考库：

- [docs/drawio_workflow_reference/README.md](../drawio_workflow_reference/README.md)
- [docs/dbdia_er_workflow_reference/README.md](../dbdia_er_workflow_reference/README.md)
- [docs/plantuml_workflow_reference/README.md](../plantuml_workflow_reference/README.md)

统一读取入口：

- [tools/core/figures/reference_library.py](/home/ub/myproject/workflow_bundle/tools/core/figures/reference_library.py:1)

CLI 检查入口：

```bash
python3 tools/cli.py reference-library --summary
python3 tools/cli.py reference-library --json
```

## 当前最适合先接入的图

先接稳定图，不先接高风险图。

### 第一批正式接入

- 功能结构图
- 系统架构图
- 流程图
- E-R 图
- 时序图

### 暂缓正式接入

- 用例图

原因很简单：

- 用例图现在虽然已经有模板和 `png`
- 但它对文案长度、角色数量、关系线长度更敏感
- 目前仍然属于候选模板，不宜过早承诺“基本不用调版式”

## 接线的推荐顺序

```mermaid
flowchart LR
    A[reference_library 读取 manifest] --> B[根据 diagram_type 选模板]
    B --> C[读取 sample_input 组织输入结构]
    C --> D[映射成本地 figure spec]
    D --> E[生成正式 png]
    E --> F[prepare-figures 统一登记 figure_map]
```

## 统一读取后要用的字段

后续 workflow 不应直接靠 `README` 自然语言，而应主要消费这些字段：

### export 层

- `diagram_id`
- `diagram_type`
- `source_file`
- `primary_export`
- `workflow_ready`

### template 层

- `template_level`
- `recommended_for_workflow`
- `layout_family`
- `fixed_layout_rules`
- `parameter_fields`
- `repeatable_blocks`
- `manual_adjustment_risk`

### input 层

- `sample_input`

## 对 `prepare-figures` 的接法建议

后续建议把 `prepare-figures` 分成两层理解：

### 1. 图模板选择层

根据：

- `diagram_type`
- `workflow_ready`
- `recommended_for_workflow`

决定是否优先使用参考库模板。

### 2. 图资产登记层

无论图是：

- `drawio`
- `dbdia-er`
- `PlantUML`

最终都统一回写正式 `png` 到 `figure_map`。

## 按图类型的建议映射

### 功能结构图

- library: `drawio`
- source: `.drawio`
- formal export: `png`
- 参数来源：章节模块树

### 系统架构图

- library: `drawio`
- source: `.drawio`
- formal export: `png`
- 参数来源：分层结构、前后端、数据库、支撑能力

### 流程图

- library: `drawio`
- source: `.drawio`
- formal export: `png`
- 参数来源：业务步骤、判断节点、分支标签

### E-R 图

- library: `dbdia-er`
- source: `.dbdia`
- formal export: `png`
- 参数来源：实体、属性、关系

### 时序图

- library: `plantuml`
- source: `.puml`
- formal export: `png`
- 参数来源：参与者、调用步骤、返回消息

## 当前不建议做的事

- 不要让 `prepare-figures` 默认继续优先走 AI override
- 不要一上来接用例图模板主链
- 不要先把图模板选择写死在自然语言文档里
- 不要让 workflow 直接消费 `preview.png` 这类辅助查看件

## 对 AI 图链路的关系

截至 2026-05-08，drawio 家族图件已经改为正式 AI mainline：

- `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 先由 `prepare-ai-figures` 生成 AI PNG
- `prepare-figures` 再统一登记 `figure_map`，对应 renderer 为 `ai-image`
- `drawio_workflow_reference` 继续作为 prompt / reference image / reference guide 输入，不再作为本地渲染执行链

仍保留确定性主链的图是：

- `dbdia-er`
- `PlantUML`

## 当前结论

图件参考库现在已经不是单纯的文档资料，而是：

> **可以被 `prepare-figures` 正式消费的模板资产层。**

真正实施时，先接稳定图，再接高风险图，顺序不要反。
