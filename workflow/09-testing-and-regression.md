# Testing And Regression

本文件定义 workflow bundle 的本地回归入口，目标是把“修改完 workflow 后如何确认没有把冷启动链和发布链弄坏”收敛成固定命令，而不是每次临时拼一组检查。

## 1. 官方入口

- `python3 workflow_bundle/tools/cli.py selftest`
- `python3 workflow_bundle/tools/cli.py selftest --summary`
- `python3 workflow_bundle/tools/cli.py selftest --workspace-config <workspace.json>`
- `bash workflow_bundle/workflow/scripts/selftest.sh`

其中：

- 默认 `selftest` 只运行 bundle 自带 fixture 的冷启动回归
- `selftest --summary` 是只读 coverage 诊断入口，用于快速查看 widened ordinary-system 覆盖范围，不运行完整 fixture/release 回归
- 传入 `--workspace-config` 后，会在 fixture 回归之后追加真实 workspace 的 Linux 发布回归
- 默认输出目录是系统临时目录；如需指定位置，可传 `--out-root <path>`
- `selftest` 现在在隔离的 `WORKFLOW_ACTIVE_WORKSPACE_POINTER` 下运行，不再污染全局 active workspace 指针

## 2. 覆盖范围

### 2.1 Fixture 冷启动回归

固定使用：

- `workflow/fixtures/fabric_trace_demo/`

固定覆盖：

- `smoke-intake`
- `prepare-chapter --chapter 05-系统实现.md`
- `prepare-chapter --chapter 06-系统测试.md`
- `check-workspace`

说明：

- `selftest` 在 fixture 阶段会以轻量参数运行 `smoke-intake`，把 `literature` 收敛为最小引用数并跳过重型 research sidecar 下载，目的是验证命令链和产物结构，而不是重复执行一次完整研究侧车抓取

固定断言：

- Chapter 5 brief/packet 中仍保留“代码截图内嵌、不得单列关键代码截图小节、不编号不写图题注”的规则
- Chapter 6 brief/packet 中仍保留“测试证据优先、真实测试表优先”的规则
- 目标章节的 `packet_outline_status` 仍为 `current`
- fixture `material_pack["sections"]` 仍保持 `MATERIAL_SECTION_ORDER`
- `docs/materials/material_pack.md`、`docs/materials/source_inventory.md`、`docs/materials/missing_items.md` 仍会生成

### 2.1.1 Ordinary-System 覆盖摘要

当前 bundle 还保留多类 `workflow/fixtures/general_*_demo/` 普通系统 fixture 和 `workflow/fixtures/profile_examples/` 语义 profile 示例，用于验证 widened `general_system` 合同不再只覆盖最小 CRUD 项目。

快速查看覆盖范围：

- `python3 workflow_bundle/tools/cli.py selftest --summary`

当前摘要应至少报告：

- `ordinary_system_validated_fixture_count = 10`
- `ordinary_system_pending_edge_families = []`

这类摘要是 coverage 诊断，不替代完整 `selftest`。当修改普通系统语义、fixture profile、AI prompt、E-R fallback 或 artifact-grep 断言时，仍应运行完整 `python3 workflow_bundle/tools/cli.py selftest`。

### 2.2 真实 workspace 发布回归

仅在传入 `--workspace-config` 时执行。

固定覆盖：

- `resume --json`
- `release-preflight`
- `release-build --output-name selftest_release.docx`
- `release-verify --output-name selftest_release.docx`
- `lock-status --json`

固定断言：

- workspace 进入回归前必须是 `workflow_signature_status: current`
- workspace 进入回归前必须是 `lock_status: unlocked`
- `build_summary.json`、`release_summary.json`、`figure_prepare_summary.json` 和 `selftest_release.docx` 都已生成
- 引用锚点校验结果中 `anchors missing bookmarks = 0`
- 如果第 5 章正文引用了 `docs/materials/code_screenshots/`，导出的 Word 中不应再出现 `关键代码截图` 题注段落

### 2.3 AI 插图覆盖回归

仅在本轮改动涉及 `prepare-ai-figures`、`figure_map` 覆盖逻辑或 `release-preflight` 的 AI 图检查时执行。

固定覆盖：

- `python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace.json> --dry-run`
- `python3 workflow_bundle/tools/cli.py release-preflight --config <workspace.json>`

固定断言：

- `prepare-ai-figures --dry-run` 可以正确读取 `image_generation` 与 `ai_figure_specs`，并生成 `ai_figure_prepare_summary.json`
- `prepare-ai-figures` 不应直接改写 `figure_map`；准备好 AI PNG 后，必须再执行一次 `prepare-figures` 才能把最终条目登记到 `figure_map`
- 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`，若未先准备 AI PNG，则 `prepare-figures` 必须直接失败，不允许回退到旧 drawio 确定性链
- 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`，若对应本地 PNG 尚未准备完成、prompt/spec 已过期、图片质量不合格，或 `image_generation.enabled=false` 导致默认 AI spec 不可用，`release-preflight` 必须直接失败，而不是静默回退到旧图
- 当覆盖图已经准备完成时，后续 `prepare-figures` 必须保留 `figure_map` 中的 AI 条目，而不是重新覆盖为内置渲染结果
- 抽查 AI PNG 时，图内不应出现图号、图题、章节标题、页眉页脚、`Fig.` / `Figure`、边缘竖排标签或其他非图主体装饰文字
- 抽查 `prompt_manifest.json` 时，对应图号应记录当前 `prompt_contract_version`，prompt 应包含白底黑字黑线、参考图只做布局/图法参考、不得复制旧系统名/旧模块名/旧图题等合同约束
- 若某张图因为额度不足或质量不合格需要退出 AI 主链，应先明确修改正式策略或关闭该图号的 AI 主链要求；当前 drawio 家族不应静默切回旧 `drawio` / `graphviz-dot` / `use_case` 确定性执行链

### 2.4 确定性图件与 E-R 回归

当本轮改动涉及 `prepare-figures`、`figure_map.renderer`、`ai_figure_specs`、`er_figure_specs` 或 vendored 图形运行时时执行。

固定命令：

- `rm -rf workflow_bundle/vendor/dbdia/build`
- `rm -rf workflow_bundle/vendor/graphviz_wasm/node_modules`
- `rm -rf workflow_bundle/vendor/plantuml`
- `python3 workflow_bundle/tools/cli.py prepare-ai-figures --config <workspace.json> --fig <3.1|4.1|4.3|4.4|4.5|5.1>`
- `python3 workflow_bundle/tools/cli.py prepare-figures --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-build --config <workspace.json>`
- `python3 workflow_bundle/tools/cli.py release-verify --config <workspace.json>`

固定断言：

- `prepare-figures` 能在干净运行时自动恢复 `vendor/dbdia/build/` 与 `vendor/graphviz_wasm/node_modules/`
- `prepare-figures` 不应恢复 `vendor/drawio_desktop/runtime/`，也不应调用 `drawio-desktop`
- `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 缺少已准备 AI PNG 时，`prepare-figures` 必须明确失败并提示先执行 `prepare-ai-figures`
- 若某个 vendored 图形运行时缺失，`check-workspace` / `release-preflight` 必须先给出明确的 runtime blocker，而不是让 `selftest` 以泛化的“prepare-figures failed”结束
- 对 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`，`figure_map.<fig>.renderer` 必须回写为 `ai-image`
- 对显式声明为 `dbdia-er` 或 `PlantUML` reference-source 的图号，`figure_map.<fig>.renderer` 必须回写为 `reference-source`
- 对已启用的 `er_figure_specs.<fig>`，对应的 `docs/images/generated_src/<stem>.dbdia/.dot/.svg` 必须存在
- 对已启用的 `plantuml_figure_specs.<fig>`，对应的 `docs/images/generated_src/<stem>.reference-instantiated.puml/.svg` 必须存在
- 删除某个确定性图号的旧 `figure_map` 条目后，`check-workspace` 仍应能基于当前 spec 解析最终图路径，而不是误报 `no mapped figure asset is present`
- 发布链不能把显式声明的确定性图件静默回退为其他旧输入链路或手绘 fallback 结果
- 若本轮仅整理 E-R 正式链路，`selftest` 不应再因为未执行与本轮无关的旧样例准备步骤而失败
- 若项目文档中仍存在 Mermaid fence，`check-workspace` 应给出 Mermaid 已停用的迁移 warning，而不是继续把 Mermaid 作为正式图件输入消费

### 2.5 WSL -> Windows Word 终排桥接回归

当本轮改动涉及 `postprocess`、`tools/windows/postprocess_word_format.ps1`、PowerShell UTF-8 输出，或 Windows 终稿标题/图题编号时执行。

推荐做法：

- 保持真实 workspace 仍在 WSL 路径
- 另外准备一个 Windows-backed probe 目录，例如 `/mnt/<drive>/workspace_probe/win_release_probe`
- 把基础排版稿和图日志复制到 probe 目录后，再调用宿主 PowerShell/Word 终排

固定断言：

- 宿主 PowerShell 可以正确输出 UTF-8 中文，不出现 `参考文献`、图题、表题乱码
- `postprocess_word_format.ps1` 在 Windows-backed 目录中可成功生成终稿 DOCX
- 终稿内必须存在 `参考文献` 一级标题
- 图表编号风格保持当前 profile 约定；例如成都信息工程大学本科模板应保留 `图5-1`，不应回退成 `图5.1`
- 正文中的文献交叉引用在 Windows 终稿中仍必须保持上标；`doc.Fields.Update()` 之后不能把 `REF ref_x` 的显示结果降回正文基线
- `figure_insert_log_final.csv` 已生成且能回填图题条目

## 3. 失败时如何解释

`selftest` 不会替你自动修复以下状态，而是直接失败并给出下一条命令：

- `workflow_signature_status: drifted`
- workspace 活动锁未释放
- `prepare-chapter` 或 `check-workspace` 报出 packet 阻塞项
- AI 主链图号尚未通过 `prepare-ai-figures` 准备本地 PNG，或 PNG 已因 spec/prompt/contract 变化而过期
- `release-build` / `release-verify` 失败
- DOCX 引用锚点校验失败
- DOCX 再次回退成带“关键代码截图”题注的导出结果

## 4. 产物

`selftest` 会写出：

- `selftest_summary.json`

其中至少包含：

- bundle 根目录
- 本次测试输出目录
- fixture 阶段命令、断言、日志路径和状态
- workspace 阶段命令、断言、日志路径和状态

日志会落到同一输出目录下的 `logs/` 子目录，便于定位失败命令的 stdout/stderr。

## 5. 推荐使用场景

以下变更完成后，建议至少执行一次 `selftest`：

- 修改 `workflow_bundle/tools/core/`
- 修改 `workflow_bundle/tools/cli.py`
- 修改 `workflow_bundle/workflow/scripts/`
- 修改 `workflow_bundle/workflow/skills/`
- 修改 `workflow_bundle/workflow/*.md`
- 修改 AI 插图配置接口、`ai_figure_specs` 使用说明或 `release-preflight` 的 AI 图约束

如果本轮只改某一篇论文正文，而没有改 workflow，本文件中的回归命令不是必选项。
