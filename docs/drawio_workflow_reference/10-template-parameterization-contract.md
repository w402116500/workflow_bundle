# Draw.io 参数化模板契约

## 目的

这份文档解决的是另一个问题：

- `drawio` 图现在已经能稳定留存 `.drawio + exported.png`
- 但如果后续 workflow 每次都还要重新摆版式，图件链就不算真正可复用

因此，从这一层开始，`drawio` 参考库不只是一组“参考图”，还要继续收口成：

- 固定版式模板
- 可替换参数字段
- 可重复块
- 需要人工微调的风险点

目标是让后续 workflow 在大多数情况下做到：

1. 选中某个图型模板
2. 只替换参数
3. 尽量不改整体版式
4. 再导出正式 `png`

## 核心概念

### 1. 固定版式

固定版式指的是后续尽量不动的结构部分，例如：

- 标题框位置
- 主分层方向
- 二级分组数量
- 主干线走向
- 默认箭头样式
- 默认黑白风格

这些内容应该被视为“模板骨架”，而不是每次重新设计。

### 2. 参数字段

参数字段指的是后续允许由 workflow 或人工替换的内容，例如：

- 系统名称
- 角色名称
- 模块名称
- 层名称
- 流程步骤文案
- 判断节点文案
- 分支标签

参数字段的目标是：

- 改字，不改图
- 改内容，不重排大版式

### 3. 可重复块

有些图不是单个参数，而是一组重复结构，例如：

- 功能结构图中的三级模块列表
- 架构图中的层内组件列表
- 用例图中的主用例列表
- 流程图中的中间处理步骤

这类内容不应该继续硬编码成单值字段，而应作为“重复块”来理解。

### 4. 人工微调风险

不同图型对自动排版的容忍度不同，当前建议分成：

- `low`
  - 只改参数，通常不需要重新排版
- `medium`
  - 只改参数后，偶尔需要压缩间距或收线
- `high`
  - 改参数后很容易影响观感，仍依赖人工微调

## 每图目录新增的模板清单

从现在开始，每个 `drawio` 图目录除了已有：

- `.drawio`
- `diagram.xml`
- `export_manifest.json`

之外，再增加：

- `template_manifest.json`
- `sample_input.json`

它的作用是：

- 描述这张图作为模板时，哪些部分固定
- 描述哪些部分是参数
- 描述哪些是重复块
- 描述这张图目前是否已经适合 workflow 参数化复用

而 `sample_input.json` 的作用是：

- 给出一份真实可读的参数输入样例
- 让后续 workflow、脚本、人工操作都知道“输入 JSON 应该长什么样”
- 避免只看字段定义却不知道实际嵌套结构

## template_manifest.json 字段约定

建议统一使用以下字段：

- `diagram_id`
- `diagram_type`
- `title`
- `template_level`
- `recommended_for_workflow`
- `layout_family`
- `fixed_layout_rules`
- `parameter_fields`
- `repeatable_blocks`
- `non_parameterized_elements`
- `manual_adjustment_risk`
- `default_generation_order`
- `notes`

### 字段含义

#### template_level

当前建议值：

- `stable`
  - 已经适合当固定模板使用
- `candidate`
  - 基本可用，但仍可能需要人工调版式
- `reference_only`
  - 当前只适合作为参考样式，不适合作为稳定模板

#### recommended_for_workflow

- `true`
  - 当前已经建议 workflow 直接按模板思路接入
- `false`
  - 当前还不建议直接作为参数化模板接入

#### fixed_layout_rules

用于列出这类图不应轻易改动的版式规则，例如：

- 顶层标题居中
- 主体采用横向树状展开
- 流程主线横向优先
- 架构图采用自上而下分层

#### parameter_fields

用于列出可替换字段。建议至少包含：

- `name`
- `required`
- `kind`
- `description`

其中 `kind` 可用：

- `text`
- `enum`
- `list`

#### repeatable_blocks

用于表达一组重复结构。建议至少包含：

- `name`
- `description`
- `item_fields`
- `min_items`
- `max_items`

#### non_parameterized_elements

用于显式标出当前不要交给参数层替换的部分，例如：

- 边框样式
- 线型
- 标题位置
- 主体对齐关系

#### manual_adjustment_risk

当前建议值：

- `low`
- `medium`
- `high`

## 当前建议

基于现在这轮资产，当前最适合先做参数化模板的图型是：

- 功能结构图
- 系统架构图
- 流程图

当前不建议过早宣称“已经稳定模板化”的图型是：

- 用例图

原因不是它不能出图，而是：

- 用例图对角色数量、文案长度、椭圆位置、关系线长度更敏感
- 一旦参数变化较大，更容易破坏观感

因此当前更合适的分层是：

- `drawio` 功能结构图：优先做稳定模板
- `drawio` 系统架构图：优先做稳定模板
- `drawio` 流程图：优先做稳定模板
- `drawio` 用例图：先作为候选模板，不要过早承诺“基本不用改版式”

## workflow 后续接法建议

后续如果主 workflow 要整合这套参数化模板，建议顺序是：

1. 读取 `export_manifest.json`
2. 再读取 `template_manifest.json`
3. 再读取 `sample_input.json`
4. 根据 `template_level` 和 `manual_adjustment_risk` 决定：
   - 是否直接自动替换参数
   - 是否需要人工确认
5. 修改 `.drawio` 真源中的参数内容
6. 原生导出 `png`
7. 跑 `validate_png_exports.py`

压缩成一句话就是：

- `export_manifest.json` 负责“导出资产怎么认”
- `template_manifest.json` 负责“这张图怎么参数化复用”
- `sample_input.json` 负责“参数输入长什么样”
