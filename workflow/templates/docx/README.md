# Bundled DOCX Templates

本目录用于存放会随 `sync-workflow-assets` 一起分发到 workspace 的官方 DOCX 模板资产。

## 当前内置模板

- `cqcst-undergrad-template.docx`
  - 面向重庆城市科技学院本科毕业论文（设计）模板
  - 对应 `document_format.profile = cqcst-undergrad-zh`
  - 默认同步到 workspace 后的引用路径：
    - `workflow/templates/docx/cqcst-undergrad-template.docx`

## 使用方式

- 若 workspace 使用 `cqcst-undergrad-zh`，默认会引用该模板，不必再手写 `document_format.template_docx`
- `cqcst-undergrad-zh` 也会默认启用：
  - `document_format.template_body_style_source = workflow`
  - `document_format.template_layout_source = workflow`
- 若学校更新了官方模板，可在 workspace config 中显式覆盖：
  - `document_format.template_docx = "<custom-template.docx>"`
- 若需要自动回填封面字段，应同时填写：
  - `document_format.front_matter.cover_pages.cn`
  - `document_format.front_matter.cover_pages.en`
- 若需要保留 donor 自己的页边距、页眉页脚和页码字段，可把：
  - `document_format.template_layout_source = "template"`

## 边界

- bundle 只托管通用模板骨架，不托管具体论文项目内容
- 模板中的封面值应保持通用占位，不能包含真实学生信息、具体课题正文或项目截图
