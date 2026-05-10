# 当前工作流实际会生成哪些类型的图

> 状态说明
>
> 本文是当前图件类型盘点。正式执行口径仍以 `workflow/README.md`、
> `workflow/WORKSPACE_SPEC.md`、`workflow/AI_FIGURE_CONTRACT.md`
> 和 `docs/workflow_generalization_strategy/08-figure-tooling-plan-by-diagram-type.md` 为准。

## 1. 当前图件层次

当前 workflow 会生成或正式消费的图片大致分成四类：

- drawio 家族论文主图：AI mainline
- 数据库 E-R 图：`dbdia-er`
- UML 时序图：`PlantUML`
- 页面截图、测试截图和代码截图：原始证据图

这四类都由 `prepare-figures` 最终统一登记到 `figure_map`，但它们的生产方式不同。

## 2. drawio 家族论文主图

当前 drawio 家族不再走本地 drawio 渲染，也不再走旧的 Python 模拟渲染。

正式 AI mainline 图号是：

- `3.1` 用例图
- `4.1` 系统架构图
- `4.3` 核心业务流程图
- `4.4` 权限或处理流程图
- `4.5` 查询或反馈流程图
- `5.1` 功能结构图

执行顺序是：

1. `prepare-ai-figures`
2. `prepare-figures`
3. `release-preflight`
4. `release-build`
5. `release-verify`

`prepare-ai-figures` 负责生成 AI PNG、prompt manifest 和 prepare summary；`prepare-figures` 负责把这些 PNG 登记成最终 `figure_map` 条目。

## 3. drawio 参考资产的定位

`docs/drawio_workflow_reference/` 仍然保留，但作用已经改变。

它现在用于：

- prompt 图法约束
- reference image
- reference guide
- 布局、密度、线框和连线风格参考

它不再用于：

- `.drawio` 本地实例化
- `drawio-desktop` 导出
- Python 模拟 drawio 渲染
- 默认 `reference-source` 执行链

因此，看到 drawio 参考资产不代表可以恢复旧 drawio 执行链。

## 4. 数据库 E-R 图

`4.2` 默认走 `dbdia-er`。

E-R 图的主要输入来自：

- SQL 表结构
- Java 实体
- 前端 API 资源

当前要求：

- 实体名、属性名、关系名使用中文标签
- 优先保持可重复生成
- 输出 `.dbdia/.dot/.svg` 侧车文件
- 不默认交给 AI 生图

## 5. UML 时序图

`4.6` 默认走 `PlantUML`。

时序图仍保留源码化链路，因为它需要稳定表达：

- 参与者
- 调用顺序
- 返回消息
- 关键状态变化

当前输出包括：

- PNG
- `.reference-instantiated.puml`
- `.reference-instantiated.svg`

## 6. 证据类图片

页面截图、测试截图和代码截图不是设计图重绘链。

当前原则：

- 页面截图保留真实运行证据
- 测试截图保留真实测试证据
- 代码截图由 `extract-code` 生成
- 只允许裁剪、编号、排版或必要标注
- 不允许 AI 重画

## 7. 当前核心集合

当前 workflow 的图件核心集合是：

- AI mainline：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
- `dbdia-er`：`4.2`
- `PlantUML`：`4.6`
- 证据图：页面截图、测试截图、代码截图

如果某个 workspace 要偏离这套主链，应通过 `static_figure_specs`、`plantuml_figure_specs`、`er_figure_specs` 或 `ai_figure_specs` 显式声明，不能静默回退到旧 drawio、Graphviz、Mermaid 或 Pillow fallback。
