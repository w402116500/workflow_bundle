# 每类图的当前生成链路

> 状态说明
>
> 本文描述当前正式图件主链，不再保留早期“drawio 本地确定性主链”的执行建议。
> drawio 参考资产仍可用于 prompt、reference image 或 reference guide，但不再作为默认本地渲染链。

## 1. 当前总表

| 图号 / 图类 | 当前主链 | 执行命令 | 备注 |
|---|---|---|---|
| `3.1` 用例图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | drawio 参考图只作为布局和图法约束 |
| `4.1` 系统架构图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | 必须使用当前项目语义白名单 |
| `4.2` E-R 图 | `dbdia-er` | `prepare-figures` | 字段、属性、关系使用中文标签 |
| `4.3` 核心业务流程图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | 白底黑字黑线，禁止旧流程模板文字残留 |
| `4.4` 权限或处理流程图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | 按当前项目流程语义生成 |
| `4.5` 查询或反馈流程图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | 不走旧 flowchart 本地渲染 |
| `4.6` 时序图 | `PlantUML` | `prepare-figures` | 保留可重复生成 `.puml/.svg` 侧车 |
| `5.1` 功能结构图 | AI mainline | `prepare-ai-figures` -> `prepare-figures` | 只允许“系统名称 -> 功能大类 -> 功能项”三层 |
| 页面截图 / 测试截图 | 原始证据图 | `extract-code` 或人工取证后接入 | 不重绘 |
| 代码截图 | `extract-code` 证据图 | `extract-code` | 不交给 AI |

## 2. AI mainline 图的共同规则

`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 是当前 drawio 家族的正式 AI 主链图号。

这些图号必须满足：

- `ai_figure_specs.<fig>.enabled=true`
- `ai_figure_specs.<fig>.override_builtin=true`
- 先执行 `prepare-ai-figures`
- 再执行 `prepare-figures`
- 发布前通过 `release-preflight` 和 `release-verify`

`prepare-ai-figures` 会统一追加通用生图合同：

- 白色背景
- 黑色字体
- 黑色线条
- 传统论文技术图风格
- 不生成彩色图、渐变、装饰插画或海报式视觉
- 不在图内写图号、图题、章节标题、页眉页脚或 `Fig.` / `Figure`
- 不复制参考图中的旧系统名、旧模块名或旧题注

## 3. drawio 参考资产的正确角色

`docs/drawio_workflow_reference/` 保留为参考资产库。它的作用是约束：

- 传统图法
- 布局节奏
- 节点密度
- 线框风格
- 连线风格
- 禁止项

它不再承担：

- 本地 `.drawio` 实例化
- `drawio-desktop` 导出
- Python 模拟 drawio 渲染
- 默认 `reference-source` 执行链

如果维护者看到 drawio 参考文件，不能据此恢复 drawio 本地渲染。当前正式做法是把参考图或 guide 提供给 AI 主链。

## 4. E-R 图

`4.2` 继续走 `dbdia-er`。原因是 E-R 图需要从数据库结构、Java 实体或前端 API 资源中抽取实体、属性和关系，核心要求是可验证和可重复。

当前约束：

- 实体名、属性名、关系名使用中文标签
- 优先使用 SQL 表结构
- SQL 不足时回退到后端实体或前端 API 资源
- 过滤技术表、过长注释和噪声字段
- 输出 `.dbdia/.dot/.svg` 侧车，便于复核

E-R 图默认不交给 AI 生图。

## 5. 时序图

`4.6` 继续走 `PlantUML`。原因是时序图属于强结构 UML 图，参与者顺序、调用顺序、返回关系和状态变化需要可重复生成。

当前约束：

- 由 `prepare-figures` 生成 PNG
- 输出 `.reference-instantiated.puml`
- 输出 `.reference-instantiated.svg`
- SVG 转 PNG 前注入可用中文字体，避免中文乱码

时序图默认不交给 AI 生图。

## 6. 证据图

页面截图、测试截图和代码截图不属于设计图重绘链。

当前原则：

- 页面截图保留真实运行证据
- 测试截图保留真实测试证据
- 代码截图由 `extract-code` 生成
- 只允许裁剪、编号、排版或必要标注
- 不允许 AI 重画成“更好看”的伪证据图

## 7. 当前收口原则

后续维护时按下面边界判断：

- drawio 家族论文主图：AI mainline
- E-R 图：`dbdia-er`
- 时序图：`PlantUML`
- 证据图：原始证据
- 人工冻结图：`static_figure_specs`

如果某张图确实要偏离上述主链，必须在 workspace config 中显式声明，并通过 review state 和 release 检查，不允许静默回退到旧 drawio、Graphviz、Mermaid 或 Pillow fallback。
