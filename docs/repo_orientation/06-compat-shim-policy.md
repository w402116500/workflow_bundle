# Compat Shim Policy

## Purpose

本文件定义当前仓库中平铺 compatibility shim 的保留原则、导出约束，以及哪些 shim 当前仍必须保留。

经过本轮结构重整后，多个子系统的 live implementation 已迁入分层 package：

- `core.figures.*`
- `core.docx.*`
- `core.runtime.*`
- `core.shared.*`

但平铺旧文件仍需继续保留一段时间，以避免：

- 旧导入路径失效
- fixture / selftest / local scripts / docs examples 漏改
- root compatibility mirror / wrapper 期望被打断

## Current Shim Rule

所有平铺 shim 统一遵守以下规则：

1. 只做 compatibility re-export，不承载新业务逻辑。
2. 统一使用：
   - `from <new package> import <module> as _impl`
   - `globals().update(...)`
   - `__all__ = [...]`
3. 必须显式保留 underscore-prefixed helper 的兼容导出。
4. 不允许再退回到裸 `from ... import *` 形式。

原因：

- `import *` 默认不会导出 `_name`
- 当前仓库中存在大量内部/测试/回归路径依赖 underscore-prefixed helper
- 统一 shim 形态后，更容易批量验证和后续淘汰

## Shim Families That Must Stay For Now

### Figures

以下平铺 shim 当前仍必须继续保留：

- `tools/core/figure_assets.py`

理由：

- `core.figure_assets` 仍是明确的旧入口名
- helper-only figures flat shims 已完成退役，live helper surface 现仅保留在 `core.figures.*`

### Docx

以下平铺 shim 当前仍必须继续保留：

- `tools/core/build_final_thesis_docx.py`

理由：

- `build_final_thesis_docx.py` 仍是明确的旧入口名
- helper-only docx flat shims 已完成退役，live helper surface 现仅保留在 `core.docx.*`

### Runtime / Shared

以下平铺 shim 目前必须继续保留：

- `tools/core/runtime_state.py`
- `tools/core/project_common.py`

理由：

- `runtime_state.py` 与 `project_common.py` 仍然是高层入口或公共支点
- helper-only shared/runtime flat shims 已完成退役，live helper surface 现仅保留在 `core.shared.*` / `core.runtime.*`
- 过早移除会放大对 CLI / checks / selftest / root mirror 的回归风险

## Shim Families That Are Not Ready To Retire

当前没有哪一类平铺 shim 已经适合整体删除。

判断依据：

- `core.*` 平铺名字仍在 repo 内部被直接引用
- 文档和兼容脚本仍在使用这些名字做解释和排障入口
- root compatibility mirror / wrapper 策略仍然存在

## Retirement Preconditions

某一类 shim 只有在以下条件同时满足时，才适合考虑淘汰：

1. repo 内部代码不再直接引用旧平铺导入路径
2. 当前面向维护者的文档和命令路由说明已完全切到新 package 路径
3. selftest / bundle sync / targeted regression 已覆盖新路径
4. root compatibility mirror 策略已确认不再依赖该平铺名字

## Current Decision

当前阶段的正式决定是：

- **把根层剩余文件分成“长期正式入口”和“过渡 façade”两类来管理**
- **长期正式入口保留在 `tools/core/` 根层，作为稳定子系统入口**
- **过渡 façade 继续保留到对应包内 contract 更稳定、兼容路径彻底清理后再评估退役**

### Long-Term Official Entrypoints

以下 root-level files 现在被视为长期正式入口：

- `tools/core/build_final_thesis_docx.py`
- `tools/core/document_format.py`
- `tools/core/extract.py`
- `tools/core/figure_assets.py`
- `tools/core/intake.py`
- `tools/core/project_common.py`
- `tools/core/runtime_state.py`
- `tools/core/scaffold.py`
- `tools/core/selftest.py`
- `tools/core/workspace_checks.py`
- `tools/core/writing.py`

### Transitional Facades

以下 root-level files 当前更像过渡 façade / 后续可退役候选：

- `tools/core/page_screenshot_assets.py`

理由：

- `page_screenshot_assets.py` 的 live contract 已主要落在 `core.figures.page_screenshots`
- 它们当前仍保留在根层，是因为：
  - 兼容敏感路径仍存在
  - Chapter 5 screenshot contract 的排障心智仍依赖旧名字
  - 还没有必要为了视觉整洁而强推最终退役

### Compatibility Scripts Outside `tools/core/`

以下兼容脚本仍然保留，但不再算 `tools/core/` 根层架构入口：

- `tools/verify_citation_links.py`

理由：

- 官方验证入口已经是：
  - `tools/cli.py verify`
  - `tools/verify_citation_links.py`
- live implementation 已稳定在 `core.validation.citation_links`
- 因此它继续保留是脚本兼容策略，而不是 `tools/core` 根层架构问题
