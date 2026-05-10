# 图件参考库接线文档

## 目的

这份文档解决的是一个很具体的问题：

- 图件参考库已经整理好了
- 统一读取器也已经存在
- 当前 workflow 需要明确这些参考库在 AI mainline 和确定性链路中的边界

所以这里不再讨论“选什么工具”，而是说明：

- `reference_library` 怎么被当前 workflow 消费
- drawio 参考库如何作为 AI 输入
- `dbdia-er` 与 `PlantUML` 如何保留本地确定性生成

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

## 当前正式接入方式

### drawio 家族

drawio 家族已经不再作为本地渲染执行链。

当前正式用途是为这些 AI mainline 图号提供参考输入：

- `3.1` 用例图
- `4.1` 系统架构图
- `4.3` 核心业务流程图
- `4.4` 权限或处理流程图
- `4.5` 查询或反馈流程图
- `5.1` 功能结构图

drawio 参考资产只约束：

- 布局
- 图法
- 节点密度
- 线框风格
- 连线风格
- 禁止项

不再承担 `.drawio` 实例化或 `drawio-desktop` 导出职责。

### 确定性链路

仍保留本地确定性主链的参考库是：

- `dbdia-er`：`4.2` E-R 图
- `plantuml`：`4.6` 时序图

## 接线的推荐顺序

```mermaid
flowchart LR
    A[reference_library 读取 manifest] --> B[根据 diagram_type 选模板]
    B --> C{source_format}
    C -->|drawio| D[作为 AI prompt/reference 输入]
    C -->|dbdia / plantuml| E[实例化本地源码]
    D --> F[prepare-ai-figures 生成 AI PNG]
    E --> G[prepare-figures 渲染 PNG]
    F --> H[prepare-figures 统一登记 figure_map]
    G --> H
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

当前建议把图件链分成两层理解：

### 1. 参考输入层

根据：

- `diagram_type`
- `workflow_ready`
- `recommended_for_workflow`
- `source_format`

决定参考库记录进入 AI mainline，还是进入 `dbdia-er` / `PlantUML` 本地确定性链路。

### 2. 图资产登记层

无论图是：

- AI PNG
- `dbdia-er`
- `PlantUML`

最终都统一回写正式 `png` 到 `figure_map`。

## 按图类型的建议映射

### 功能结构图

- library: `drawio`
- source: `.drawio`
- current role: AI prompt / reference image / reference guide input
- formal renderer: `ai-image`
- 参数来源：章节模块树

### 系统架构图

- library: `drawio`
- source: `.drawio`
- current role: AI prompt / reference image / reference guide input
- formal renderer: `ai-image`
- 参数来源：分层结构、前后端、数据库、支撑能力

### 流程图

- library: `drawio`
- source: `.drawio`
- current role: AI prompt / reference image / reference guide input
- formal renderer: `ai-image`
- 参数来源：业务步骤、判断节点、分支标签

### 用例图

- library: `drawio`
- source: `.drawio`
- current role: AI prompt / reference image / reference guide input
- formal renderer: `ai-image`
- 参数来源：角色、用例、边界、include/extend 关系

### E-R 图

- library: `dbdia-er`
- source: `.dbdia`
- formal export: `png`
- formal renderer: `reference-source`
- 参数来源：实体、属性、关系

### 时序图

- library: `plantuml`
- source: `.puml`
- formal export: `png`
- formal renderer: `reference-source`
- 参数来源：参与者、调用步骤、返回消息

## 当前不建议做的事

- 不要恢复 drawio 本地渲染、`drawio-desktop` 导出或 Python 模拟渲染作为默认主链
- 不要让 `prepare-figures` 在缺少 AI PNG 时静默回退到旧 drawio / Graphviz / Mermaid / Pillow fallback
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

> **当前主链的参考资产层。**

drawio 参考库服务 AI mainline，`dbdia-er` 与 `PlantUML` 参考库服务本地确定性生成。真正实施时，应保持这条边界，不要把历史 drawio 执行链带回默认主路。
