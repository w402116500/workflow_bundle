# dbdia-er 资产与模板契约

## 目的

本目录不再只是保留一张 `E-R` 图，而是要整理成后续 workflow 可直接消费的参考资产。

因此这里同样采用三层结构：

- `export_manifest.json`
  - 说明正式导出件是谁
- `template_manifest.json`
  - 说明哪些结构固定、哪些字段可参数化
- `sample_input.json`
  - 给出输入参数样例

## 默认正式链

`E-R` 图当前默认正式链为：

1. 编写 `.dbdia`
2. 使用 `dbdia-er` 导出 `png`
3. workflow 默认消费 `png`

## export_manifest.json 约定

建议至少保留：

- `diagram_id`
- `diagram_type`
- `title`
- `source_file`
- `native_png`
- `primary_export`
- `formal_exports`
- `workflow_ready`
- `notes`

## template_manifest.json 约定

建议至少保留：

- `diagram_id`
- `diagram_type`
- `title`
- `template_level`
- `recommended_for_workflow`
- `fixed_layout_rules`
- `parameter_fields`
- `repeatable_blocks`
- `manual_adjustment_risk`
- `notes`

## sample_input.json 作用

用于给后续 workflow 一个真实样例，告诉它：

- 实体应该如何表达
- 关系应该如何表达
- 主键和外键字段在输入层如何组织

## 当前结论

`E-R` 图目前已经可以视为：

- 模板级别：`stable`
- 默认工具：`dbdia-er`
- 正式主件：`png`
