# Draw.io Workflow Reference

本目录用于收口当前 `drawio` 路线下，已经整理出的论文图参考资产。

目标不是继续做工具试验，而是把已经验证过的内容整理成后续 workflow 可直接消费的参考库，重点包括：

- 每类图的推荐用途
- 当前保留的 `.drawio` 源文件
- 对应图片导出或预览文件
- 原始 `XML` 副本
- 当前认可的画法规范
- 当前可复用的生成链路

在继续看具体图之前，先以这份文档作为统一入口：

- [00-export-pipeline-and-asset-contract.md](./00-export-pipeline-and-asset-contract.md)
- [10-template-parameterization-contract.md](./10-template-parameterization-contract.md)

后续 workflow 若要统一读取 `drawio / dbdia-er / PlantUML` 三组参考库，不建议再按目录硬编码，而应直接使用：

- `python3 tools/cli.py reference-library --summary`
- `python3 tools/cli.py reference-library --json`
- `tools/core/figures/reference_library.py`

它定义了：

- 哪些文件是正式图源
- 哪些文件是正式导出件
- 哪些文件只是预览或裁切查看件
- 当前每张图的真实导出状态
- 后续哪些图已经适合往“固定版式 + 参数替换”方向收口

## 目录约定

每个图单独一个目录，不混放：

- `00-export-pipeline-and-asset-contract.md`
- `01-function-structure/`
- `02-system-architecture/`
- `03-use-case-user-basic/`
- `04-use-case-user-complex/`
- `05-use-case-admin-complex/`
- `06-flowchart/`

每个子目录至少包含：

- `README.md`
- `.drawio` 源文件
- `diagram.xml`
- `export_manifest.json`
- `template_manifest.json`
- `sample_input.json`
- 图片文件

说明：

- `diagram.xml` 当前直接保留与 `.drawio` 同内容的 XML 副本，方便后续脚本、审阅和规则提取。
- `export_manifest.json` 是每张图的机器可读资产清单，后续 workflow 应优先读它。
- `template_manifest.json` 是每张图的参数化模板清单，用于定义固定版式和可替换字段。
- `sample_input.json` 是每张图对应的输入样例，后续 workflow 接模板时应先参考它组织参数。
- 若图片是 `drawio` 正式导出，会在子目录说明中明确标注为“正式导出”。
- 若图片当前只是编辑器预览或裁切图，也会明确说明，不混淆成正式导出。

## 当前结论

基于目前这轮测试，`drawio` 更适合以下图型：

- 功能结构图
- 系统架构图
- 传统论文风格流程图
- 总览型主图

`drawio` 在以下图型上当前仍偏“参考草图/排版样例”：

- 用例图

其中又要进一步区分：

- 单角色用例图比多角色总览图更适合作为正式论文插图

## 与其他目录的关系

本目录不是工具测试区，不替代：

- [docs/workflow_generalization_strategy/README.md](../workflow_generalization_strategy/README.md)

分工如下：

- `workflow_generalization_strategy/`
  - 工作流通用化策略和图件选型判断
- `drawio_workflow_reference/`
  - 当前已经整理出来、可沉淀给 workflow 使用的 `drawio` 参考资产

## 参考规范来源

本目录的用例图、功能结构图、架构图规范主要参考：

- [毕设参考图/article.md](../../毕设参考图/article.md)

其中当前最关键的约束有：

- 用例图：
  - 参与者用小人
  - 用例用椭圆
  - 只表达“谁能做什么”
  - 单图尽量只承载一个主要角色
- 功能结构图：
  - 顶层系统名
  - 树状层级
  - 矩形模块
  - 每层不宜过多
- 系统架构图：
  - 分层表达
  - 组件之间用箭头表示交互
  - 更适合作为系统总体主图
- 流程图：
  - 开始/结束节点明确
  - 处理步骤使用矩形
  - 判断步骤使用菱形
  - 判断节点必须有 `是/否` 双分支
  - 尽量保持横向主线和单向流程感

## 当前生成链路

当前这批图的来源链路如下：

1. 在本地基于 `jgraph/drawio` 官方 editor 环境打开和调整 `.drawio`
2. 保留 `.drawio` 真源、`diagram.xml` 和 `export_manifest.json`
3. 若导出链稳定，沉淀 `drawio` 导出资产：
   - `_exported.png` 作为唯一正式位图件
4. 若当前只能保留辅助查看件，也必须诚实标记为：
   - `preview.png`
   - `*_trimmed.png`

当前仍需保持诚实标记：

- 功能结构图：已有 `png` 正式导出链
- 系统架构图：当前已补齐 `png` 正式导出，`trimmed.png` 仅保留作人工查看件
- 流程图：当前已补齐 `png` 正式导出
- 用例图：当前已补齐 `drawio` 原生 `png` 导出，但视觉质量和版式成熟度仍低于功能结构图，不应因此误判为最终最佳方案

## manifest 使用约定

从现在开始，这套参考库不只靠 `README` 自然语言说明，还要靠每个目录下的 `export_manifest.json` 来表达：

- 哪个文件是正式图源
- 哪个文件是正式导出件
- 哪个文件是辅助查看件
- workflow 默认应消费哪个文件

后续如果 workflow 整合图件资产，建议优先顺序是：

1. 读取 `export_manifest.json`
2. 取 `primary_export`
3. `primary_export` 默认必须是 `png`
4. 除 `.drawio` 和 `diagram.xml` 外，workflow 默认只消费 `png`

如果 workflow 还需要进一步做参数化复用，则继续：

5. 读取 `template_manifest.json`
6. 判断这张图是 `stable`、`candidate` 还是 `reference_only`
7. 仅对允许的参数字段做替换，不重排主体骨架

## PNG 校验

当前这套参考库已经补了一条统一的 PNG 自检链：

- 校验脚本：[validate_png_exports.py](./validate_png_exports.py)
- 最新校验报告：[png_validation_report.json](./png_validation_report.json)

这条校验会逐个检查每个子目录的：

- `primary_export` 是否存在
- `primary_export` 是否是 `png`
- `primary_export` 是否为空白图

当前 6 组图都已经通过：

- `01-function-structure`
- `02-system-architecture`
- `03-use-case-user-basic`
- `04-use-case-user-complex`
- `05-use-case-admin-complex`
- `06-flowchart`

## 当前状态表

| 目录 | 图型 | 当前正式导出件 | 当前辅助查看件 | 模板级别 | 人工微调风险 |
| --- | --- | --- | --- | --- | --- |
| `01-function-structure/` | 功能结构图 | `png` | 无 | `stable` | `low` |
| `02-system-architecture/` | 系统架构图 | `png` | `trimmed.png` | `stable` | `medium` |
| `03-use-case-user-basic/` | 单角色基础用例图 | `png` | `preview.png` | `candidate` | `high` |
| `04-use-case-user-complex/` | 单角色复杂用例图 | `png` | `preview.png` | `candidate` | `high` |
| `05-use-case-admin-complex/` | 管理员复杂用例图 | `png` | `preview.png` | `candidate` | `high` |
| `06-flowchart/` | 传统流程图 | `png` | 无 | `stable` | `medium` |
