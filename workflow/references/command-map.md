# Command Map

## 标准入口

- 首次理解或手工补配 workspace config 时，先读：
  - `workflow/WORKFLOW_CONFIG_EXAMPLE.md`
  - `workflow/templates/workspace-config.template.json`
  - `workflow/configs/examples/workspace-generic-blockchain.example.json`（仅区块链项目参考）
- 冷启动推荐顺序
  - `python3 workflow_bundle/tools/cli.py resume --config <workspace.json>`
  - 若输出 `workflow_signature_status: drifted`：`python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace.json>`
  - 如需刷新 handoff：`python3 workflow_bundle/tools/cli.py refresh-handoff --config <workspace.json>`
  - 如需先把教程图/样图抽成结构化规范（推荐用于用例图/架构图/功能结构图；ER 图继续走 `dbdia-er`）：`python3 workflow_bundle/tools/cli.py prepare-reference-guides --config <workspace.json>`
  - 如需先准备 AI 插图：`python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace.json>`
  - 如需显式生成本地 `dbdia` E-R 图：先在 workspace config 中补 `er_figure_specs`，再执行 `python3 workflow_bundle/tools/cli.py prepare-figures --config <workspace.json>`
  - 进入发布链路：`python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>` -> `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>` -> `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>`
- 回归当前 bundle：`python3 workflow_bundle/tools/cli.py selftest`
- 查看 widened ordinary-system coverage 摘要：`python3 workflow_bundle/tools/cli.py selftest --summary`
- 回归 bundle + 真实 workspace：`python3 workflow_bundle/tools/cli.py selftest --workspace-config <workspace.json>`
- 查询当前 bundle 版本：`python3 workflow_bundle/tools/cli.py version`
- 设置当前活动工作区
  - `python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace.json>`
- 解析当前活动工作区
  - `python3 workflow_bundle/tools/cli.py resolve-active-workspace`
- 冷启动接手
  - `python3 workflow_bundle/tools/cli.py resume --config <workspace.json>`
- 显式挂起人工确认 gate
  - `python3 workflow_bundle/tools/cli.py review-state set --config <workspace.json> --type <review_type> --reason "<reason>"`
- 清除当前人工确认 gate
  - `python3 workflow_bundle/tools/cli.py review-state clear --config <workspace.json> --notes "<notes>"`
- 同步工作流资产
  - `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace.json>`
- 刷新 handoff
  - `python3 workflow_bundle/tools/cli.py refresh-handoff --config <workspace.json>`
- 查看工作区锁
  - `python3 workflow_bundle/tools/cli.py lock-status --config <workspace.json>`
- 清理过期锁
  - `python3 workflow_bundle/tools/cli.py clear-lock --config <workspace.json> --force`
- 检查 root/bundle 兼容镜像是否漂移
  - `bash workflow_bundle/workflow/scripts/check_bundle_sync.sh`
- 回刷 root `tools/core/` 兼容镜像
  - `bash workflow_bundle/workflow/scripts/sync_root_compat.sh`
- 检查工作区
  - `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>`
  - `bash workflow_bundle/workflow/scripts/release_preflight.sh`
  - `bash workflow_bundle/workflow/scripts/check_workspace.sh`
  - `python3 workflow_bundle/tools/cli.py check-workspace --config <workspace.json>`
- 对比草稿与正文
  - `bash workflow_bundle/workflow/scripts/compare_versions.sh`
- 工作流回归
  - `python3 workflow_bundle/tools/cli.py selftest`
  - `python3 workflow_bundle/tools/cli.py selftest --summary`
  - `bash workflow_bundle/workflow/scripts/selftest.sh`
  - `selftest` 现在在隔离的 active-workspace 指针下运行，不再把全局 `workflow/configs/active_workspace.json` 留在 `/tmp` fixture workspace
  - `selftest --summary` 为只读 coverage 诊断入口，用于快速查看 widened ordinary-system 合同覆盖范围，不运行完整 fixture/release 回归
- 构建发布稿
  - `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>`
  - `bash workflow_bundle/workflow/scripts/build_release.sh`
- 平台后处理
  - `bash workflow_bundle/workflow/scripts/postprocess_release.sh`
  - `bash workflow_bundle/workflow/scripts/postprocess_release_linux.sh`
- 校验引用锚点
  - `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>`
  - `bash workflow_bundle/workflow/scripts/verify_release.sh`

## 官方工具 CLI

- `python3 workflow_bundle/tools/cli.py set-active-workspace --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py version`
- `python3 workflow_bundle/tools/cli.py resolve-active-workspace`
- `python3 workflow_bundle/tools/cli.py sync-workflow-assets --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py refresh-handoff --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py resume --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py review-state set --config <workspace.json> --type <review_type> --reason "<reason>"`
- `python3 workflow_bundle/tools/cli.py review-state clear --config <workspace.json> --notes "<notes>"`
- `python3 workflow_bundle/tools/cli.py lock-status --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py clear-lock --config <workspace.json> --force`
- `python3 workflow_bundle/tools/cli.py intake --project-root <path> --title <title> --out <workspace-dir>`
- `python3 workflow_bundle/tools/cli.py smoke-intake --project-root <fixture-path> --title <title> --out <workspace-dir>`
- `python3 workflow_bundle/tools/cli.py extract-code --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py extract --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py scaffold --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py literature --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py prepare-outline --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py prepare-writing --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py prepare-chapter --config <workspace.json> --chapter <chapter-file>`
- `python3 workflow_bundle/tools/cli.py start-chapter --config <workspace.json> --chapter <chapter-file>`
- `python3 workflow_bundle/tools/cli.py finalize-chapter --config <workspace.json> --chapter <chapter-file>`
- `python3 workflow_bundle/tools/cli.py prepare-reference-guides --config <workspace.json> [--guide <guide-name>] [--force] [--dry-run]`
  - 推荐优先用于 `use_case`、`architecture`、`function_structure`；`ER` 图通常继续走本地 `dbdia-er`
- `python3 workflow_bundle/tools/cli.py normalize-citations --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace.json> [--fig <图号>] [--force] [--dry-run]`
  - 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`，这是正式主链前置步骤，不再只是可选旁路
  - 会统一注入 `workflow/AI_FIGURE_CONTRACT.md` 所述的白底黑字黑线、无图内题注、参考图只做版式参考等合同约束
- `python3 workflow_bundle/tools/cli.py check-workspace --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py selftest`
- `python3 workflow_bundle/tools/cli.py selftest --summary`
- `python3 workflow_bundle/tools/cli.py prepare-figures --config <workspace.json>`
  - 现在会强制检查 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 是否已经通过 `prepare-ai-figures` 准备好 AI PNG
- `python3 workflow_bundle/tools/cli.py postprocess --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py write-build-summary --config <workspace.json> --docx <docx-path>`
- `python3 workflow_bundle/tools/cli.py write-release-summary --config <workspace.json> --docx <docx-path>`
- `python3 workflow_bundle/tools/cli.py write-finalization-summary --config <workspace.json> --base-docx <docx-path> --final-docx <docx-path>`
- `python3 workflow_bundle/tools/cli.py build --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py verify <workspace.json|docx-path>`
- `python3 tools/cli.py example generate-diagrams --example health_record`
- `python3 tools/cli.py example generate-skeleton --example health_record`
  - 上述 example 命令仅在带 `tools/examples/health_record/` 的完整 checkout 中可运行；当前公共 bundle checkout 默认会返回 example assets unavailable

## 章节执行说明

- `workflow/CHAPTER_EXECUTION.md`

## 兼容旧入口

- `python3 tools/build_final_thesis_docx.py`
- `python3 tools/verify_citation_links.py word_output/<file>.docx`
- `python3 tools/generate_thesis_diagrams.py`

## 默认配置

- 当前活动工作区指针：`workflow_bundle/workflow/configs/active_workspace.json`
- minimal workspace 模板：`workflow/templates/workspace-config.template.json`
- blockchain workspace 示例：`workflow/configs/examples/workspace-generic-blockchain.example.json`
- 示例工作区配置：`workflow/configs/current_workspace.json`（仅示例，不再作为当前项目默认值）
- 项目清单：`workflow/configs/current_project_manifest.json`
- 若配置仍指向 bundle 示例或 `workspace_root` 位于 `workflow_bundle/` 仓库内，`extract`、`scaffold`、`prepare-writing`、`prepare-figures` 等变更型命令会直接阻断

## 说明

- `VERSION` 是正式版本单一真源；正式 release tag 建议统一使用 `vX.Y.Z` 或 `vX.Y.Z-<prerelease>`
- `workflow_signature_status` 以 workspace 本地 `docs/workflow/workflow_assets_state.json` 为准，不再以 handoff 更新时间代替同步状态。
- `refresh-handoff` 只刷新 handoff 快照，不会把 `workflow_signature_status: drifted` 自动改回 `current`。
- `build_release.sh`、`verify_release.sh`、`check_workspace.sh`、`selftest.sh` 仍可继续使用，但它们现在都是 CLI 官方入口的兼容包装层。
- `figure_map` 是输出登记表；如需显式启用本地 E-R 图，使用 `er_figure_specs` 而不是手工长期编辑 `figure_map`
- `review-state clear` 现在是正式 release gate 操作之一；当 `release-build` / `release-verify` 因 `figure_review_required` 或 `chapter_review_required` 被阻断时，应先清掉对应 gate 再继续
- `extract` 自动生成 `docs/writing/semantic_profile.json` 后会请求 `project_profile_pending_review`；人工确认后执行 `review-state clear` 会把该 profile 标记为 `reviewed`，再继续正式写作和图件链
- `semantics.enable_builtin_domain_packs` 默认关闭；普通新项目不应依赖旧健康档案/溯源 pack 的标题推断，项目语义应写入 workspace-local `semantic_profile.json`
- drawio 家族图号 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 已退出本地确定性执行链，正式发布前必须先通过 `prepare-ai-figures` 准备 AI PNG，再由 `prepare-figures` 登记为 `renderer=ai-image`
- 仓库内 `drawio_workflow_reference` 仅作为 AI prompt / reference image / reference guide 的约束输入，不再触发 `drawio-desktop` runtime bootstrap 或原生导出
- `dbdia-er` 依赖 bundle 内 vendored `dbdia + Graphviz WASM`，首次干净运行需要本机可用 `java/javac` 与 `node/npm`
- Mermaid 文档输入已停用；`prepare-figures` 不再消费项目文档中的 Mermaid fence。旧工作区中的 Mermaid fence 只会触发迁移 warning，不再参与出图。
- `document_format` 是当前 workspace 的正式版式入口；如需学校模板式排版或文字代码块导出，应在 workspace config 中声明，而不是手工改 DOCX
- `postprocess --config` 在 WSL 下会自动桥接宿主 Windows PowerShell / Word，并对正文引用上标做最终审计；如果桥接或审计失败，应先修 workflow 再重新发布
- `extract.py`、`writing.py`、`figure_assets.py`、`document_format.py` 与 `build_final_thesis_docx.py` 现在都只是稳定 orchestrator/façade surfaces；更细的 builder/render/parser 逻辑已经拆到各自的子模块
