# Draw.io PNG 导出链路与资产契约

## 目的

这份文档专门用于解决一个实际问题：

- 同一个 `drawio` 图目录里，可能同时存在 `.drawio`、`diagram.xml`、`_exported.png`、`preview.png`、`*_trimmed.png`
- 如果不先定义清楚这些文件分别代表什么，后续 workflow 接图件时就很容易把“正式导出件”和“人工查看件”混用

因此，本文件不讨论某一张图画得好不好，而只定义：

- `drawio` 图的标准资产类型
- 允许进入 workflow 的正式导出链
- 当前各图目录的真实导出状态
- 机器可读的 `export_manifest.json` 契约

## 资产类型

### 1. 源文件

- 文件名：`<name>.drawio`
- 作用：唯一正式图源
- 备注：后续 workflow 若要重建图件，必须以 `.drawio` 为真源，而不是以 `png` 反推

### 2. XML 副本

- 文件名：`diagram.xml`
- 作用：便于脚本审查、规则提取、差异对比
- 备注：它是 `.drawio` 内容的 XML 副本，不是独立图源

### 3. 原生 PNG 导出

- 文件名：`<name>_exported.png`
- 作用：正式位图导出件
- 备注：由 `drawio` 原生导出链生成；后续 workflow 默认只认它

### 4. 预览图

- 文件名：`preview.png`
- 作用：排版参考、人工验收参考
- 备注：不应被 workflow 当作正式导出件消费

### 5. 裁切可读图

- 文件名：`<name>_trimmed.png`
- 作用：当正式 `png` 链不稳定时，保留一个便于人工查看的图面裁切版
- 备注：这是“可读版本”，不是正式原生导出件

### 6. 导出清单

- 文件名：`export_manifest.json`
- 作用：把单图目录里的正式图源、正式导出件、辅助查看件、主消费文件显式写清楚
- 备注：后续 workflow 若接入 `drawio` 参考库，应优先读 manifest，而不是猜文件名或解析自然语言 README

## 正式导出链

后续 workflow 若要整合 `drawio` 图，目标链路应统一为：

1. 维护 `.drawio` 源文件
2. 同步保留 `diagram.xml`
3. 在本地 `jgraph/drawio` editor 中完成排版验证
4. 通过 `drawio` 原生导出链生成 `png`
5. 对 `png` 做空白图/可读性校验
6. 仅将正式 `png` 导出件沉淀到参考目录或后续 workflow 产物目录

压缩成一句话就是：

- `.drawio` 是真源
- `_exported.png` 是唯一正式导出件
- `preview.png` / `*_trimmed.png` 只是辅助查看件
- `export_manifest.json` 是机器可读入口

## export_manifest.json 字段约定

每个图目录都应包含一个 `export_manifest.json`，建议字段如下：

- `diagram_id`
- `diagram_type`
- `title`
- `source_file`
- `xml_file`
- `native_png`
- `preview_png`
- `trimmed_png`
- `primary_export`
- `formal_exports`
- `helper_assets`
- `workflow_ready`
- `notes`

其中：

- `primary_export` 表示后续 workflow 默认优先消费的导出件
- `formal_exports` 表示当前被认定为正式导出件的文件集合
- `helper_assets` 表示保留在目录里但不进正式图件主链的查看件
- `workflow_ready` 表示当前这张图是否已经整理到可被后续 workflow 直接引用的状态

## workflow 消费规则

后续 workflow 若直接消费这套图件，建议遵循以下优先级：

1. 先读取 `export_manifest.json`
2. 永远以 `.drawio` 为唯一图源
3. 使用 `primary_export` 作为默认消费文件
4. `primary_export` 必须是 `png`
5. `preview.png` 不进入正式图件主链
6. `*_trimmed.png` 不进入正式图件主链

换句话说：

- `preview.png` 和 `*_trimmed.png` 可以留在参考库
- 但不应进入正式 workflow 的 figure source-of-truth

## 与 template_manifest.json 的分工

从现在开始，这套参考库有两层 manifest：

### 1. export_manifest.json

负责回答：

- 哪个文件是图源
- 哪个文件是正式导出件
- 哪个文件是辅助查看件
- workflow 默认应该消费哪个导出件

### 2. template_manifest.json

负责回答：

- 这张图哪些部分是固定版式
- 哪些字段可以参数化替换
- 哪些块可以重复生成
- 这张图当前是否已经适合“只改参数不改版式”

压缩成一句话就是：

- `export_manifest.json` 管导出链
- `template_manifest.json` 管参数化模板链

## 当前目录状态表

| 目录 | 图型 | `.drawio` | `diagram.xml` | `export_manifest.json` | `_exported.png` | `preview.png` | `*_trimmed.png` | 当前可作为正式导出件 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `01-function-structure/` | 功能结构图 | 有 | 有 | 有 | 有 | 无 | 无 | `png` |
| `02-system-architecture/` | 系统架构图 | 有 | 有 | 有 | 有 | 无 | 有 | `png` |
| `03-use-case-user-basic/` | 单角色基础用例图 | 有 | 有 | 有 | 有 | 有 | 无 | `png` |
| `04-use-case-user-complex/` | 单角色复杂用例图 | 有 | 有 | 有 | 有 | 有 | 无 | `png` |
| `05-use-case-admin-complex/` | 管理员复杂用例图 | 有 | 有 | 有 | 有 | 有 | 无 | `png` |
| `06-flowchart/` | 传统流程图 | 有 | 有 | 有 | 有 | 无 | 无 | `png` |

## 当前阶段的结论

基于现在这套参考库，后续整合 workflow 时可以先直接采用的结论是：

- 功能结构图：最完整，适合作为 `drawio` 正式主链样板
- 系统架构图：当前已补齐正式位图导出链，可作为 `png` 参考样板
- 单角色用例图：可以保留 `png` 归档，但仍应视为“排版依赖人工较高”的图型
- 流程图：当前已补齐 `png` 正式导出件

## 后续建议

如果后续要把 `drawio` 图真正接进 workflow，而不是只保留在参考目录，最值得补的不是再加新图，而是：

1. 后续新增图型时，必须同步补对应目录的 `export_manifest.json`
2. 后续 workflow 整合时，先基于 manifest 做消费，不要绕过 manifest 直接猜文件
3. 后续新增图件后，统一跑 `validate_png_exports.py` 验证 `primary_export` 不是白图
