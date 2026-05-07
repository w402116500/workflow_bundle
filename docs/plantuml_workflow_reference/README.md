# PlantUML Workflow Reference

本目录用于收口当前 `PlantUML` 路线下的正式参考资产。

当前先聚焦：

- 时序图

这里和 `drawio`、`dbdia-er` 参考目录分开维护，原因是：

- `PlantUML` 更适合严格源码化的时序图、用例图等结构图
- 后续 workflow 如果要收正式图件链，时序图应优先走确定性 `PlantUML` 路线
- 不把这类图混进 `drawio` 主图参考目录

## 目录约定

每个图单独一个目录，不混放：

- `01-sequence-diagram/`

每个子目录至少包含：

- `README.md`
- `.puml` 源文件
- `export_manifest.json`
- `template_manifest.json`
- `sample_input.json`
- 导出图片
- 当前运行时说明

## 当前结论

基于目前这轮测试，时序图的默认正式方向就是：

- 源文件：`.puml`
- 生成工具：`PlantUML`
- 输出：`png`

原因：

- 参与者、消息顺序、生命线都适合源码表达
- 时序约束清楚
- 比 AI 重画稳定
- 比 `drawio` 更适合严格表达调用顺序

## 与其他目录的关系

本目录不替代：

- [docs/workflow_generalization_strategy/README.md](../workflow_generalization_strategy/README.md)
- [docs/drawio_workflow_reference/README.md](../drawio_workflow_reference/README.md)
- [docs/dbdia_er_workflow_reference/README.md](../dbdia_er_workflow_reference/README.md)

分工如下：

- `workflow_generalization_strategy/`
  - 图件选型和通用化策略
- `drawio_workflow_reference/`
  - `drawio` 路线下的正式参考资产
- `dbdia_er_workflow_reference/`
  - `E-R` 图的正式参考资产
- `plantuml_workflow_reference/`
  - `PlantUML` 路线下的正式参考资产

## 参考规范来源

当前时序图规范主要参考：

- [毕设参考图/article.md](../../毕设参考图/article.md)

其中关键约束包括：

- 每个参与者有独立生命线
- 水平箭头表示消息调用
- 时间顺序自上而下
- 参与者需要明确
- 消息编号必须严格有序

## 当前生成链路

当前这批时序图的整理链路如下：

1. 先写 `.puml` 源文件
2. 用 vendored `PlantUML` 运行时导出正式 `png`
3. 补齐 `export_manifest.json + template_manifest.json + sample_input.json`
4. 把 `.puml + png + README` 收进本目录

对后续 workflow 的含义是：

- 时序图优先走 `PlantUML`
- 不建议把时序图切到 `drawio` 或 AI override 主链
- workflow 接入时优先读取：
  - `export_manifest.json`
  - `template_manifest.json`
  - `sample_input.json`

若需要和 `drawio / dbdia-er` 参考库一起被 workflow 统一读取，直接使用：

- `python3 tools/cli.py reference-library --summary`
- `python3 tools/cli.py reference-library --library plantuml --json`
- `tools/core/figures/reference_library.py`

## 当前校验

- 校验脚本：[validate_plantuml_exports.py](./validate_plantuml_exports.py)
- 校验报告：[plantuml_validation_report.json](./plantuml_validation_report.json)
