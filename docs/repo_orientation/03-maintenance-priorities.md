# Maintenance Priorities

## 1. 当前优先级

### P0: 保持正式入口和发布链稳定

优先文件：

- `tools/cli.py`
- `tools/core/runtime_state.py`
- `tools/core/workspace_checks.py`
- `tools/core/build_final_thesis_docx.py`
- `tools/core/docx/build.py`
- `tools/core/docx/references.py`
- `tools/core/validation/citation_links.py`
- `tools/verify_citation_links.py`
- `run.ps1`
- `bootstrap.ps1`
- `doctor.ps1`
- `workflow/scripts/*.sh`

目标：

- `resume`
- `check-workspace`
- `release-preflight`
- `release-build`
- `release-verify`
- `postprocess`

这些命令必须持续可用，因为它们决定 bundle 是否还能接手真实 workspace。

### P1: 保持 Chapter 5 / Chapter 6 约束不退化

优先文件：

- `tools/core/writing.py`
- `tools/core/authoring/packets.py`
- `tools/core/authoring/diagnostics.py`
- `tools/core/extraction/code_evidence.py`
- `tools/core/extract.py`
- `tools/core/extraction/assets.py`
- `tools/core/extraction/pack_tail.py`
- `tools/core/page_screenshot_assets.py`

目标：

- Chapter 5 保持“业务模块 -> 子功能 -> 后端实现 -> 前端实现”的合同
- 代码截图只能作为内联证据
- Chapter 6 保持真实测试表与测试证据优先
- 新项目的业务语义应来自 workspace-local `docs/writing/semantic_profile.json`，不要继续把项目族词表塞进 `code_evidence.py`、`assets.py` 或写作 profile 的核心默认表

### P2: 保持图件链可重复生成

优先文件：

- `tools/core/figure_assets.py`
- `tools/core/figures/orchestrator.py`
- `tools/core/figures/payloads.py`
- `tools/core/figures/renderers.py`
- `tools/core/figures/specs.py`
- `tools/core/figures/integration.py`
- `tools/core/figures/reference_guides.py`
- `tools/core/figures/ai_image_generation.py`
- `vendor/dbdia`
- `vendor/graphviz_wasm`

目标：

- deterministic 图件
- static 图件
- ER 图
- PlantUML 图
- AI mainline 图

都能稳定进入统一的 `figure_map` 解析流程。

补充边界：

- `tools/core/figures/ai_image_generation.py` 与 `tools/core/figures/specs.py` 可以保留中性 fallback、schema 解析和兼容读取逻辑，但新项目族的实体、字段、关系、功能标签、禁词和优先级应进入 workspace semantic profile。
- `semantics.enable_builtin_domain_packs` 是历史兼容开关，不是普通系统泛化机制。

## 2. 本轮已确认并已修复的问题

### 已修复

1. `workflow/scripts/selftest.sh`
   - 问题：standalone bundle checkout 下 wrapper 根路径上跳过多，错误定位到仓库外层 `tools/cli.py`
   - 结果：已修正为 bundle 内正确路径

2. `tools/core/verify_citation_links.py`
   - 问题：文件中存在一段死掉的重复 `verify_citation_links()` 定义，且脚本直跑时导入路径不稳定
   - 结果：已去掉死代码，并补了脚本直跑场景的 `sys.path` 处理

## 3. 当前仍值得持续关注的点

### 3.1 单文件复杂度过高

最明显的是：

- `tools/core/extract.py`
- `tools/core/writing.py`
- `tools/core/docx/build.py`
- `tools/core/selftest.py`
- `tools/core/workspace_checks.py`
- 以及它们各自已经拆出的 `core.extraction.*`、`core.authoring.*`、`core.docx.*`、`core.figures.*`、`core.runtime.*` 子模块

问题不一定是 bug，而是维护成本高：

- 虽然主文件已经开始收口为 orchestrator，但核心领域规则、格式规则、运行时依赖和回归断言仍跨多个紧耦合模块
- 小改动容易带出意外副作用

补充现实边界：

- `extract_*` helper family 已经退役；对应 live helper 实现现在在 `core.extraction.*`
- `writing_packets.py`、`writing_diagnostics.py`、`chapter_profile.py`、`research_sidecar.py` helper family 已经退役；对应 live helper 实现现在在 `core.authoring.*`
- `document_format_profiles.py` 与 `document_format_rules.py` helper family 已经退役；对应 live helper 实现现在在 `core.docformat.*`
- `verify_citation_links.py` 的 live 实现已迁到 `core.validation.citation_links`，官方验证入口按 `tools/cli.py verify` 与 `tools/verify_citation_links.py` 理解

建议：

- 后续如果继续演进，优先做“内部拆模块”，不要先大改接口
- 当前最值得继续按 cluster split 收口的高价值候选是 `tools/core/workspace_checks.py`：
  - markdown figure/reference parsing helper
  - figure integration blocking evaluation
  - Chapter 5 page screenshot blocking evaluation
  - style/placeholder/citation warning summary render

### 3.2 wrapper 仍需定期抽查

`run.ps1` 是纯 Windows 默认入口，shell wrapper 则保留为兼容入口。二者都要避免和 `tools/cli.py` 的命令语义漂移。

建议每次改：

- `run.ps1`
- `bootstrap.ps1`
- `doctor.ps1`
- `workflow/scripts/*.sh`
- `tools/cli.py`
- `sync_root_compat.sh`

之后至少跑：

- `powershell -NoProfile -ExecutionPolicy Bypass -File .\doctor.ps1`
- `.\run.ps1 selftest`

### 3.3 citation verification capability 历史堆叠痕迹较重

当前已修掉重复入口，并把 live implementation 迁入 `core.validation.citation_links`，但该能力本身仍混合了：

- REF/bookmark 检查
- 目录域和页码域检查
- 代码媒体段落检查
- figure caption presence 检查
- superscript 结果检查
- base/final DOCX 对比

建议后续按能力拆分，而不是继续往一个文件里叠逻辑。

补充说明：

- 这里讨论的是 verification capability 本身，而不是 `tools/core/verify_citation_links.py` 是否还要继续作为 `tools/core` 根层架构入口。
- 当前官方入口已经更适合理解为：
  - `tools/cli.py verify`
  - `tools/verify_citation_links.py`

### 3.4 vendor 运行时依赖是隐藏风险点

尤其是：

- `runtime\jdk` 或系统 Java / javac
- `runtime\node` 或系统 Node / npm
- `vendor\resvg\resvg.exe` 或 `THESIS_RESVG_EXE`
- PlantUML jar
- Graphviz WASM `node_modules`

这类问题通常不是 Python 主逻辑 bug，但会导致 `prepare-figures` 或 `release-preflight` 失败。

建议：

- 出现图件问题时，先确认 runtime blocker，而不是先怀疑 Markdown 或 figure_map

## 4. 后续修改顺序建议

如果后面继续维护这个仓库，建议按下面顺序下手：

1. 先修正式入口与发布阻塞问题
2. 再修 Chapter 5 / 6 资产合同和写作约束
3. 再修图件生成链
4. 最后才做大规模结构性重构

原因：

- 这个仓库首先是“工作流入口”，不是纯代码演示仓库
- 入口稳定性和发布可用性，比内部优雅更重要

## 5. 推荐最小验证集

### 改了 wrapper / CLI / runtime / checks / release

- `powershell -NoProfile -ExecutionPolicy Bypass -File .\doctor.ps1`
- `.\run.ps1 selftest`

### 改了 citation verification 路径

- `uv run python -m py_compile tools/core/validation/citation_links.py tools/core/verify_citation_links.py tools/verify_citation_links.py`
- `uv run python tools/core/verify_citation_links.py --help`
- `uv run python tools/verify_citation_links.py --help`

### 改了图件链

- `.\run.ps1 prepare-figures --config <workspace.json>`
- `.\run.ps1 release-preflight --config <workspace.json>`

### 改了写作链

- `.\run.ps1 prepare-outline --config <workspace.json>`
- `.\run.ps1 prepare-writing --config <workspace.json>`
- `.\run.ps1 prepare-chapter --config <workspace.json> --chapter 05-系统实现.md`
