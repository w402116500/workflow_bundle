# Entrypoints And Command Routing

## 1. 最重要的正式入口

### CLI

- `.\run.ps1 <command>`
  - 纯 Windows 默认入口，内部执行 `uv run python tools\cli.py <command>`。
  - 会加载根目录 `.env`，并优先使用仓库本地 `runtime\jdk`、`runtime\node` 与 `vendor\resvg\resvg.exe`。

- `uv run python tools\cli.py <command>`
  - 绕过 `run.ps1` 时的直接 CLI 入口。

### 文档入口

- `workflow/README.md`
- `workflow/THESIS_WORKFLOW.md`
- `workflow/CHAPTER_EXECUTION.md`
- `workflow/references/command-map.md`

### 回归入口

- `.\run.ps1 selftest`
- `.\run.ps1 selftest --summary`
- `powershell -NoProfile -ExecutionPolicy Bypass -File .\doctor.ps1`

## 2. 命令到代码的主映射

| 命令 | 主实现 | 说明 |
|---|---|---|
| `version` | `tools/core/shared/bundle_version.py` | 版本、tag、dirty、latest semver |
| `set-active-workspace` | `tools/core/runtime_state.py` + `tools/core/runtime/workspace_pointer.py` | active pointer；受 mutation guard 保护 |
| `resume` | `tools/core/runtime_state.py` + `tools/core/runtime/resume_lines.py` | 生成 phase、next command、read_first |
| `sync-workflow-assets` | `tools/core/runtime_state.py` + `tools/core/runtime/workflow_assets.py` | 同步 workspace 本地 workflow docs/skills |
| `intake` | `tools/core/intake.py` | 建 workspace、manifest、intake report |
| `extract-code` | `tools/core/extraction/code_evidence.py` | 代码证据包 + 代码截图 |
| `extract` | `tools/core/extract.py` | material pack orchestration；具体截图、非截图 assets 与 pack-tail 分别下沉到 `core.extraction.screenshots`、`core.extraction.assets`、`core.extraction.pack_tail` |
| `scaffold` | `tools/core/scaffold.py` | `polished_v3` 章节骨架 + project profile |
| `literature` | `tools/core/writing.py` + `tools/core/authoring/research_sidecar.py` | 文献 registry 与 research sidecar；packet/diagnostics 逻辑已拆到 `core.authoring.packets` / `core.authoring.diagnostics` |
| `prepare-outline` | `tools/core/writing.py` | thesis outline |
| `prepare-writing` | `tools/core/writing.py` | chapter queue + packet stub + brief stub |
| `prepare-chapter` | `tools/core/writing.py` | 完整 chapter packet |
| `start-chapter` | `tools/core/writing.py` | packet + start brief |
| `finalize-chapter` | `tools/core/writing.py` | 状态推进 + citation/style audit |
| `normalize-citations` | `tools/core/writing.py` | 全文引用重排 |
| `prepare-reference-guides` | `tools/core/figures/reference_guides.py` | 图法 guide 抽取 |
| `prepare-ai-figures` | `tools/core/figures/ai_image_generation.py` | AI 图准备，不直接改 `figure_map` |
| `prepare-figures` | `tools/core/figures/orchestrator.py` | 正式 `figure_map` orchestration；平铺 `figure_assets*.py` 文件现为兼容 shim |
| `check-workspace` | `tools/core/workspace_checks.py` | 高信号阻塞项检查 |
| `release-preflight` | `tools/cli.py` + `workspace_checks.py` | 先 bundle sync check，再 workspace check |
| `build` | `tools/core/docx/build.py` | DOCX build orchestration；根层仅 `build_final_thesis_docx.py` 保留 compatibility shim |
| `release-build` | `tools/cli.py` | `prepare-figures -> build -> build summary` |
| `release-verify` | `tools/cli.py` + `tools/core/validation/citation_links.py` | 重建并校验发布产物 |
| `postprocess` | `tools/cli.py` + `tools/windows/postprocess_word_format.py/.ps1` | Windows Word 终排 |
| `selftest` | `tools/core/selftest.py` | fixture + workspace regression；当前在隔离的 active-workspace 指针下运行 |

## 3. 排障时先看哪里

### 3.1 workspace 接手问题

优先看：

- `tools/core/runtime_state.py`
- `tools/core/runtime/workspace_pointer.py`
- `tools/core/runtime/workflow_assets.py`
- `tools/core/runtime/workspace_lock.py`
- `tools/core/runtime/phase_classification.py`
- `tools/core/runtime/workspace_snapshot.py`
- `docs/workflow/handoff.md`
- `docs/workflow/workflow_assets_state.json`
- `docs/writing/chapter_queue.json`

典型问题：

- active workspace 未设置
- `workflow_signature_status = drifted`
- lock 未释放
- bundle 示例 workspace 被 mutation guard 拦截

### 3.2 章节写作/packet 问题

优先看：

- `tools/core/writing.py`
- `tools/core/authoring/packets.py`
- `tools/core/authoring/diagnostics.py`
- `docs/writing/chapter_packets/*.json`
- `docs/writing/chapter_briefs/*.md`
- `docs/writing/project_profile.json`

典型问题：

- `packet_outline_status = stale / legacy / missing`
- Chapter 5 前后端代码合同缺失
- Chapter 6 表格合同未命中
- style / citation warning 持续累积

### 3.3 图件问题

优先看：

- `tools/core/figures/orchestrator.py`
- `tools/core/figures/payloads.py`
- `tools/core/figures/renderers.py`
- `tools/core/figures/specs.py`
- `tools/core/figures/integration.py`
- `tools/core/figures/ai_image_generation.py`
- `tools/core/figures/reference_guides.py`
- `workspace.json` 中的 `static_figure_specs` / `er_figure_specs` / `plantuml_figure_specs` / `ai_figure_specs`

典型问题：

- `figure_map` 没有被正式更新
- AI mainline 只准备了 PNG 但未 `prepare-figures`
- `dbdia` / PlantUML / Graphviz WASM 运行时缺失
- Markdown 中的图引用没有指向实际 mapped asset

### 3.4 发布与 DOCX 问题

优先看：

- `tools/core/docx/build.py`
- `tools/core/docx/parser.py`
- `tools/core/docx/references.py`
- `tools/core/docx/blocks.py`
- `tools/core/validation/citation_links.py`
- `tools/core/document_format.py`
- `tools/core/workspace_checks.py`

典型问题：

- REF/bookmark 不匹配
- 目录域 / 页码域 / `w:updateFields` 丢失
- 代码截图段落格式不符合单倍行距约束
- 图题编号不是两级编号

### 3.5 wrapper / mirror 问题

优先看：

- `run.ps1`
- `bootstrap.ps1`
- `doctor.ps1`
- `workflow/scripts/*.sh`
- `workflow/scripts/check_bundle_sync.sh`
- `workflow/scripts/sync_root_compat.sh`

注意：

- `run.ps1` 是 Windows 默认包装层；多数 shell 脚本只是兼容包装层
- 真问题通常在 `tools/core/*`
- 只有 wrapper 本身路径错、或 root/bundle mirror 漂移时，才需要先修脚本层

## 4. 哪些文件改动风险最高

### 高风险

- `tools/core/build_final_thesis_docx.py`
- `tools/core/writing.py`
- `tools/core/runtime_state.py`
- `tools/core/figure_assets.py`
- `tools/core/selftest.py`

原因：

- 会影响正式发布链或整条 workspace 生命周期

### 中风险

- `tools/core/extract.py`
- `tools/core/extraction/code_evidence.py`
- `tools/core/workspace_checks.py`
- `tools/core/validation/citation_links.py`
- `tools/verify_citation_links.py`
- `tools/core/document_format.py`

原因：

- 会影响章节资产合同、Chapter 5/6 质量、校验结果

### 低风险

- `workflow/scripts/*.sh` 中的薄包装层
- `docs/` 下的说明文档
- fixture 样例代码

原因：

- 主要影响入口体验或理解成本，不直接重写主逻辑

## 5. 当前实用建议

- 要理解命令为什么这么走，先看 `run.ps1` 和 `tools/cli.py`
- 要理解 workspace 为什么被拦截，先看 `runtime_state.py`，再下钻 `tools/core/runtime/*`
- 要理解 chapter brief 为什么长成这样，先看 `writing.py`，再看 `core.authoring.packets`
- 要理解 release 为什么卡住，先跑 `check-workspace`，再看 `workspace_checks.py`
- 要理解图为什么没进 DOCX，不要只查 Markdown，先查 `prepare-figures` 后的 `figure_map`
- 要理解 selftest 为什么没有再污染活动工作区，直接看 `selftest.py` 中隔离的 active-workspace pointer 处理
