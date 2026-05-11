# PlantUML 资产与模板契约

## 目的

本目录用于把 `PlantUML` 路线下的图件整理成后续 workflow 可直接消费的参考资产。

当前先聚焦：

- 时序图

因此这里同样采用三层结构：

- `export_manifest.json`
- `template_manifest.json`
- `sample_input.json`

## 默认正式链

`PlantUML` 时序图当前默认正式链为：

1. 编写 `.puml`
2. 使用 vendored `PlantUML` jar 导出 `png`
3. workflow 默认消费 `png`

## export_manifest.json 约定

建议至少保留：

- `diagram_id`
- `diagram_type`
- `title`
- `source_file`
- `runtime_file`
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

用于告诉后续 workflow：

- 参与者怎么组织
- 调用顺序怎么表达
- 消息编号怎样排列

## 当前结论

时序图目前可以视为：

- 模板级别：`stable`
- 默认工具：`PlantUML`
- 正式主件：`png`
