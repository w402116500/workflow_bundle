# Release Notes

本目录用于存放 `workflow_bundle` 的正式发布说明。

## 使用规则

- 文件名统一使用 semver tag，例如 `v0.5.0-rc1.md`、`v0.5.0.md`。
- `CHANGELOG.md` 负责记录结构化变更摘要；本目录负责补充更适合对外说明的发布内容。
- `CHANGELOG.md` 的 `Unreleased` 区块与 `workflow/README.md` / `tools/README.md` / `workflow/references/command-map.md` 才是当前运行行为的正式口径；本目录下各版本文件是历史发布快照，不会随代码继续重写。
- 预发布版本和正式版本都可以在这里落说明，但对外版本号仍以根目录 `VERSION` 与 Git tag 为准。
- 如果某次发布只完成本地 tag、尚未推送远端，不应在这里补最终对外发布说明。
- 历史 release note 中出现的旧根层 helper 文件名，只代表当时版本快照；当前真实入口与包结构应以 repo-orientation 文档和当前 `workflow/README.md` / `tools/README.md` 为准。
- 读取旧 release note 时，优先把其中的旧根层 helper 名字当作“当时的实现边界说明”，不要直接把它们投射成当前仓库仍应保留的文件结构。

## 当前记录

- `v0.9.0.md`
  - 纯 Windows 源码运行、uv 依赖管理、PowerShell 初始化/检查入口、resvg 图件链和便携 runtime 迁移说明的 minor 版本。
- `v0.8.2.md`
  - RuoYi/Spring Boot 管理系统中 Quartz 调度表过滤、业务 SQL 选择和 RuoYi-like 回归保护的 patch 版本。
- `v0.8.1.md`
  - AI 主链、workspace semantic profile 隔离、AI PNG 质量门禁、release preflight 阻断和 widened ordinary-system coverage 的 patch 版本。
- `v0.8.0.md`
  - generalized ordinary-system mainline、deterministic figure mainline、review-state runtime 与 widened ordinary-system validation 的 minor 版本。
- `v0.7.2.md`
  - `workspace_checks.py` execution-layer cleanup 与 repo-orientation / blueprint wording convergence 的 patch 版本。
- `v0.7.1.md`
  - Phase 24 结构收尾后的 patch 版本，收口 `tools/core/` 分层包布局、runtime/validation façade、authoring façade、extraction façade 与版本入口修复。
- `v0.7.0.md`
  - 从 `v0.6.3` 干净基线重建的通用核心版本，收口静态图输入、generic donor DOCX、通用引用校验与 generic purity guard。
- `v0.6.3.md`
  - 新增仓库级 `AGENTS.md` contributor guide，补充 contributors 在 workflow bundle 中的常用命令、测试入口和提交规范。
- `v0.6.2.md`
  - 收口 AI 图准备与 `figure_map` 正式登记的职责边界，并补齐 runtime blocker、release preflight 与自测覆盖。
- `v0.6.1.md`
  - 为 bundle 示例配置和 in-repo workspace 增加正式的变更型命令阻断，避免新项目写回公共 workflow 仓库。
- `v0.6.0.md`
  - 新增 `prepare-reference-guides` 正式入口，收口 guide 抽取、guide 驱动 AI 技术图与 PlantUML/ER 图共存的通用发布版本。
- `v0.5.2.md`
  - 修复通用 `dbdia-er` E-R fallback 在多关系场景下的重复关系名问题，并补齐回归覆盖。
- `v0.5.1.md`
  - 修复 semver tag 识别逻辑后的补丁版正式发布说明。
- `v0.5.0.md`
  - 首个采用 semver 统一治理的 bundle 正式版说明。
- `v0.5.0-rc1.md`
  - 首个采用 semver 统一治理的 bundle 预发布版本说明。
