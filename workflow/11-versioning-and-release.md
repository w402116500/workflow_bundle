# Versioning And Release

## 1. 目标

本文件定义 `workflow_bundle` 的正式版本治理规则，解决“提交很多，但无法明确当前版本、发布批次和变更边界”的问题。

## 2. 单一真源

- 当前 bundle 版本以仓库根目录的 `VERSION` 文件为准。
- 当前正式版本：`0.9.0`
- 任何 CLI、summary、handoff 或 release 文档中需要展示版本号时，都应从 `VERSION` 读取，而不是手写常量。

## 3. 版本号规则

采用语义化版本格式：

- `MAJOR.MINOR.PATCH`
- 开发中或预发布版本可追加后缀，如 `0.5.0-dev`、`0.5.0-rc1`

推荐含义：

- `PATCH`
  - 文档修正、回归修复、小范围兼容性修正
- `MINOR`
  - 新 CLI 子命令、新配置接口、新工作流阶段能力、非破坏性增强
- `MAJOR`
  - 破坏兼容性的目录、配置 schema、CLI 语义调整

## 4. Tag 规则

- 正式 release tag 统一使用 `vX.Y.Z` 或 `vX.Y.Z-<prerelease>`
- 中文 tag 可以继续保留，但只作为阶段性 milestone / 专项修复标记，不应替代正式版本号
- 对外说明当前版本时，优先使用 `VERSION` 对应的 semver，而不是中文 tag 名称

## 5. 发版最小流程

准备一个正式版本时，至少完成以下动作：

1. 更新 `VERSION`
2. 更新 `CHANGELOG.md`
3. 运行：
   - `uv sync --frozen`
   - `powershell -NoProfile -ExecutionPolicy Bypass -File .\doctor.ps1`
   - `.\run.ps1 version`
   - `.\run.ps1 selftest --summary`
   - `.\run.ps1 selftest`
4. 用 `.\run.ps1 version` 确认版本号、`suggested_tag`、`tag_exists`、commit、dirty 状态
5. 提交后创建正式 semver tag，并默认推送 release 分支 + tag，例如：
   - `git tag v0.9.0`
   - `git push origin HEAD:release/v0.9.0`
   - `git push origin v0.9.0`
   - 如需推进 `main`，应单独确认后再执行 `git push origin main`。

## 6. 查询入口

- `.\run.ps1 version`
- `.\run.ps1 version --json`
- `uv run python tools\cli.py --version`

纯 Windows 环境下，发布前应优先通过 `run.ps1` 进入 CLI。兼容 shell wrapper 仍可用于旧环境或专项排障，但不再是默认发版路径。

其中：

- `suggested_tag` 表示根据当前 `VERSION` 推导出的目标 semver tag
- `tag_exists=true` 才表示该 tag 已经实际存在于 Git 仓库中
- `latest_semver_tag` 用于查看仓库里当前最近的 semver tag，不等同于 `VERSION`

## 7. 产物追踪

以下机器可读产物应记录 bundle 版本信息：

- `word_output/build_summary.json`
- `word_output/release_summary.json`
- `final/final_summary.json`
- `selftest_summary.json`

这样可以反查“某个 DOCX 或某次回归是由哪个 workflow 版本生成的”。

## 8. 分支治理拓扑

自 `v0.7.0` 起，仓库采用“generic core + companion school template”的分支治理方式：

- `main`
  - 指向当前通用核心线
  - 当前对应 `v0.8.2`，`v0.9.0` 发布后可按需单独合并推进
- `release/vX.Y.Z-generic`
  - 保留早期通用核心版本的发布分支
  - 应与对应正式 semver tag 对齐
- `release/vX.Y.Z`
  - 保留当前稳定版本的发布分支
  - 发布后可按需合并回 `main`，但不移动既有 semver tag
- `companion/<school-template>`
  - 承载学校模板专属增量
  - 不直接替代 `main`
  - 需要单独版本化、单独验证、单独发布
- `legacy/<name>`
  - 保留历史主线或专项版本的治理备份
  - 用于回溯旧模板线，而不是继续承载新的通用能力

当前仓库的正式拓扑为：

- `main` -> `v0.8.2` current generic core
- `release/v0.9.0` -> `v0.9.0` stable Windows/uv release branch
- `release/v0.8.2` -> `v0.8.2` stable release branch
- `release/v0.8.1` -> `v0.8.1` stable release branch
- `release/v0.7.0-generic` -> `v0.7.0` historical generic core branch
- `companion/cqcst-template` -> `v0.7.0-cqcst.1`
- `legacy/v0.6.5-school-template` -> 旧学校模板主线备份

这一规则的目的，是把通用工作流核心与学校模板增量解耦，避免学校模板继续污染主线版本语义。
