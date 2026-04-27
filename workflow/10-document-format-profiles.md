# Document Format Profiles

## 1. 目标

本工作流把论文版式分成两层：

- `document_format`：控制基础排版稿的页面、标题、题注、页眉页脚、编号风格和代码块导出方式
- `postprocess`：控制 Windows/Word 终排输出路径，以及 WSL -> Windows 桥接参数
- `document_format.template_docx`：可选地指定一份现成 DOCX 作为母版，基础稿会从该母版起稿而不是空白新建
- `document_format.template_body_style_source`：当启用母版 DOCX 时，控制摘要到参考文献正文样式来自母版还是来自工作流 profile
- `document_format.template_layout_source`：当启用母版 DOCX 时，控制页边距、页眉页脚和页码字段来自母版还是来自工作流 profile

这样可以避免把某一个学校模板直接写死成仓库全局默认行为。

## 2. 当前内置 profile

### `legacy`

- 保持原工作流默认输出：
  - 正文固定 23 磅
  - 页边距约 `上25 / 下20 / 左25 / 右20 mm`
  - 图表编号默认 `图4.1 / 表4.1`
  - fenced code block 默认继续转成图片
  - 默认不强制写入学校页眉页脚

### `cuit-undergrad-zh`

- 面向成都信息工程大学中文本科论文模板：
  - 正文固定 20 磅
  - 页边距约 `上25 / 下25 / 左30 / 右30 mm`
  - 一级标题：三号、加粗、居中
  - 二级标题：四号、加粗、左对齐
  - 三级标题：小四、加粗、左对齐
  - 图题/表题：五号、固定 20 磅、居中
  - 页眉：`成都信息工程大学学士学位论文`
  - 页脚：`第X页 共Y页`
  - 图表公式编号：`图4-1 / 表4-1 / 式（4-1）`
  - fenced code block 默认继续转成图片，可单独切成文字代码块

### `cqcst-undergrad-zh`

- 面向“重庆城市科技学院毕业论文（设计）”这一类 donor 视觉效果驱动的学校模板配置：
  - 正文固定 23 磅
  - 页边距约 `上25 / 下20 / 左25 / 右20 mm`
  - 一级标题：左对齐、18pt、非粗体
  - 二级标题：左对齐、15pt、非粗体
  - 三级标题：左对齐、14pt、非粗体
  - 图题/表题：黑体、12pt、加粗、固定 23 磅、居中
  - 页眉：`重庆城市科技学院毕业论文（设计）`
  - 前置页支持独立“原创性声明”页
  - 图表编号保持两级 `图4.2 / 表4.3`
- 默认内置模板路径：`workflow/templates/docx/cqcst-undergrad-template.docx`
- 推荐与 `document_format.template_docx` 配合使用：
  - 不显式填写 `template_docx` 时，profile 会默认使用内置模板
  - 如学校后续更新了官方母版，可在 workspace config 中用 `template_docx` 覆盖内置模板
  - bundled 模板和说明文件会随 `sync-workflow-assets` 一起同步到 workspace
  - donor DOCX 负责中英文封面与分节骨架
  - `template_body_style_source = workflow` 负责摘要到参考文献的正文行距、首行缩进、标题和题注样式
  - `template_layout_source = workflow` 负责页边距、页眉页脚和页码字段
  - `document_format.front_matter.cover_pages` 负责把标题、学院/School、专业班级、学号、姓名、导师、日期回填到封面
  - 构建与后处理都必须继续走 `tools/cli.py`，不要手工复制 Word 内容

## 3. 代码块导出策略

`document_format.code_blocks` 用于控制 Markdown fenced code block 的基础排版稿导出方式。

当前支持：

- `render_mode = image`
  - 兼容旧行为，把代码块渲染为 PNG 再插入 DOCX
- `render_mode = text`
  - 直接把代码块写入 DOCX，适合论文中需要可复制源码的场景

当前支持的 `text_style`：

- `plain-paper`
  - 更接近正文内嵌源码样式，无边框、无底纹、单倍行距
- `mono-block`
  - 更强调英文字母等宽显示，适合更偏工程文档的代码观感

## 4. 差异清单（重庆城市科技学院模板适配重点）

当前适配前后的关键差异集中在：

| 维度 | donor 直套风险 | 工作流模板目标 |
|---|---|---|
| 前置页 | 手工替换容易破坏封面、声明页与页码 | donor DOCX 保留封面、英文封面、原创性声明和分节结构 |
| 正文段落 | 直接继承 donor 容易导致行距、首行缩进不一致 | `template_body_style_source=workflow` 统一正文样式 |
| 图表题注 | 模板多级编号可能串入题注 | 构建器清除题注编号属性，只保留 `图x.x / 表x.x` |
| 表号 | 源稿若使用子表号写法会影响审稿一致性 | 源稿与终稿均使用连续两级编号，如 `表4.3` |
| 引用域 | donor 书签 ID 可能与正文引用冲突 | 后处理校验 `REF ref_<n>` 书签和上标结果 |
| Windows 终排入口 | 仅本机 Windows Python | 支持 WSL 触发宿主 PowerShell/Word |

## 5. 推荐配置

```json
{
  "document_format": {
    "profile": "cqcst-undergrad-zh",
    "template_body_style_source": "workflow",
    "template_layout_source": "workflow",
    "front_matter": {
      "cover_pages": {
        "cn": {
          "college": "（填写学院）",
          "major_class": "（填写专业班级）",
          "student_id": "2026000001",
          "name": "张三",
          "supervisor": "李四 讲师",
          "date": "二〇二六年六月"
        },
        "en": {
          "school": "(Fill in School)",
          "major_class": "(Fill in Major and Class)",
          "student_id": "2026000001",
          "name": "Zhang San",
          "supervisor": "Lecturer Li Si",
          "date": "June, 2026"
        }
      }
    }
  },
  "postprocess": {
    "windows_bridge": {
      "enabled": true,
      "powershell_exe": "powershell.exe",
      "python_launcher": "py"
    }
  }
}
```

配套发布命令应使用正式 CLI：

```bash
python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>
python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>
python3 workflow_bundle/tools/cli.py postprocess --config <workspace.json>
```

## 6. 文献与引用配套规则

- 参考文献格式推荐中文紧凑写法：`[1]作者.题名[J].期刊,年份,卷(期):页码.`
- `reference_registry.json` 应记录 `source`、`source_query` 与 `url`，其中 `source` 可使用 `cnki` 或 `vip`。
- 学校模板交付前应额外整理一份文献来源审计表，确认每条参考文献至少能在知网或维普之一检索到。
- 正文引用按首次出现顺序编号；同一文献尽量只主用一次；避免 `[5][6]` 这类堆叠引用，多个来源应拆成相邻句分别引用。

## 7. WSL 终排说明

- 在 WSL 中执行 `python3 workflow_bundle/tools/cli.py postprocess --config <workspace.json>` 时：
  - 若本地 Python 缺少 `win32com`，CLI 会自动尝试 Windows bridge
  - 桥接链路会：
    - 用 `wslpath -w` 把输入/输出路径转成 Windows 可访问路径
    - 调用宿主 `powershell.exe`
    - 用 Windows Python 执行 `tools/windows/postprocess_word_format.py`
- 一次性 PowerShell 调用会预置 UTF-8 控制台编码，避免中文路径、日志和学校模板文案乱码

## 8. DOCX 母版模式

- `document_format.template_docx` 适合“学校现成论文模板/成稿骨架”场景。
- `cqcst-undergrad-zh` 默认已经绑定 bundle 内置模板；若直接使用内置模板，通常只需要补 `front_matter.cover_pages`，不必再手写 `template_docx`。
- `template_body_style_source` 只控制正文样式；`template_layout_source` 只控制页边距、页眉页脚和页码字段。
- 当前正式行为是“样式骨架模式”：
  - 读取母版 DOCX
  - 保留母版中第一个正文主标题之前的前缀内容（例如原创性声明）
  - 用当前 workspace 的摘要、目录、正文、致谢、参考文献重建后续内容
- `template_layout_source = "template"` 时，保留 donor 的页边距、页眉页脚和页码字段。
- `template_layout_source = "workflow"` 时，保留 donor 的封面/前置页骨架与分节结构，但页边距、页眉页脚和页码字段按当前 `document_format` 正式写入。
- 若设置 `document_format.template_body_style_source = "workflow"`，母版仍提供封面、声明页和节结构，但摘要到参考文献的正文段落会重新套用当前 `profile` 的行距、首行缩进、标题和题注样式。
- 图表题注仍由工作流正文层生成，但会显式清除题注段落的编号属性，避免模板中的多级编号误串到 `FigureCaption` / `TableCaption`。
