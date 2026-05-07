# dbdia-er Workflow Reference

本目录用于收口当前 `E-R` 图的正式参考资产。

这里和 `drawio` 参考目录分开维护，原因很明确：

- `E-R` 图当前默认工具就是 `dbdia-er`
- 不再把 `E-R` 图混进 `drawio` 目录
- 后续 workflow 如果要收正式图件链，`E-R` 图应优先走确定性 `dbdia-er` 路线

## 目录约定

每个图单独一个目录，不混放：

- `01-er-diagram/`

每个子目录至少包含：

- `README.md`
- `.dbdia` 源文件
- `export_manifest.json`
- `template_manifest.json`
- `sample_input.json`
- 导出图片

## 当前结论

基于目前这轮测试，`E-R` 图的默认正式方向就是：

- 源文件：`.dbdia`
- 生成工具：`dbdia-er`
- 输出：`png`

原因：

- 图法和本科论文常见 `Chen` 风格更接近
- 内容结构稳定
- 不依赖 AI 重画
- 比 `drawio` 手工摆实体/关系更一致

## 与其他目录的关系

本目录不替代：

- [docs/workflow_generalization_strategy/README.md](../workflow_generalization_strategy/README.md)
- [docs/drawio_workflow_reference/README.md](../drawio_workflow_reference/README.md)

分工如下：

- `workflow_generalization_strategy/`
  - 图件选型和通用化策略
- `drawio_workflow_reference/`
  - `drawio` 路线下的正式参考资产
- `dbdia_er_workflow_reference/`
  - `E-R` 图的正式参考资产

## 参考规范来源

当前 `E-R` 图规范主要参考：

- [毕设参考图/article.md](../../毕设参考图/article.md)

其中关键约束包括：

- 实体使用矩形
- 属性使用椭圆
- 主键属性加下划线
- 关系使用菱形
- 连线体现 `1:1`、`1:N` 等基数
- 不要把“关系”误画成“实体”

## 当前生成链路

当前这批 `E-R` 图的整理链路如下：

1. 先写 `.dbdia` 源文件
2. 用 `dbdia-er` 生成正式 `png`
3. 补齐 `export_manifest.json + template_manifest.json + sample_input.json`
4. 把 `.dbdia + png + 文档` 收进本目录

对后续 workflow 的含义是：

- `E-R` 图优先走 `dbdia-er`
- 不建议把 `E-R` 图切到 `drawio` 或 AI override 主链
- workflow 接入时优先读取：
  - `export_manifest.json`
  - `template_manifest.json`
  - `sample_input.json`

若需要和 `drawio / PlantUML` 参考库一起被 workflow 统一读取，直接使用：

- `python3 tools/cli.py reference-library --summary`
- `python3 tools/cli.py reference-library --library dbdia-er --json`
- `tools/core/figures/reference_library.py`

## 当前校验

- 校验脚本：[validate_er_exports.py](./validate_er_exports.py)
- 校验报告：[er_validation_report.json](./er_validation_report.json)
