# Changelog

本文件从 `0.5.0` 开始维护结构化版本记录，当前最新版本为 `0.9.0`。
更早的历史提交与中文 milestone tag 仍然存在于 Git 历史中，但未形成统一 changelog；从当前版本起，正式 release 以语义化版本号为准。

## [Unreleased]

## [0.9.0] - 2026-06-02

### Added

- 新增纯 Windows 运行入口：`pyproject.toml` / `uv.lock` / `.python-version` 声明 Python 环境，`run.ps1` 统一通过 `uv run python tools\cli.py ...` 执行 CLI，`doctor.ps1` 检查 uv、便携或系统 JDK/Node、resvg、Word COM 与轻量 CLI 诊断，`bootstrap.ps1` 可下载仓库本地 `resvg.exe`、Temurin JDK、Node.js 并安装 Graphviz WASM 依赖。
- 新增根目录 `.env.example` 样例模板；用户可自行复制为未入库的 `.env`，用于配置 `NEWAPI_API_KEY`、`THESIS_RESVG_EXE`、`THESIS_CODE_SCREENSHOT_FONT` 和 `WORKFLOW_ACTIVE_WORKSPACE_POINTER`。

### Changed

- `release-preflight` 的 bundle sync 校验改为 Python 实现，不再要求 Windows 用户安装 bash 才能进入发布前检查。
- SVG 到 PNG 转换从 `CairoSVG/Cairo` 改为 `resvg.exe`，并让确定性 `dbdia-er` / `PlantUML` 图链优先发现根级 `runtime/` 下的便携 JDK/Node 与 `vendor/resvg/resvg.exe`。
- `tools/cli.py` 改为惰性加载重型 DOCX、图件、selftest 与 workspace 检查模块，`version`、`selftest --summary`、`--help` 等轻量命令不再因缺少图件 runtime 提前失败。
- `tools/cli.py`、`run.ps1`、`doctor.ps1` 和 `bootstrap.ps1` 会在启动时自动读取根目录 `.env`，且默认不覆盖当前进程已设置的同名环境变量。
- 当前口径文档、命令地图、测试/发布规则和 `v0.9.0` release note 已同步为 Windows/uv 默认入口，并明确 Python 依赖、便携 runtime、`.env` 与跨电脑迁移边界。

## [0.8.2] - 2026-05-12

### Fixed

- 修复 RuoYi/Spring Boot 管理系统中 `sql/quartz.sql` 被优先当作业务数据库 SQL 的问题：intake 现在按业务表数量选择 SQL 文件并降低 Quartz-only SQL 优先级；`QRTZ_*`、`hibernate_sequence`、`flyway_schema_history` 等技术表会在数据库表抽取、语义 profile 草稿、E-R 解析、AI 图资源和业务流程 hint 中统一过滤。

## [0.8.1] - 2026-05-11

### Fixed

- 修复真实前后端分离开源项目中的 intake 路径误判：`*-vue/src/api` 不再被当成后端根，`*-java` / Maven / Spring Boot 根目录会被优先识别为后端，Vue 根目录会被识别为前端；同时前端 evidence 扫描覆盖 `api/components/layout/permission` 等 Vue 管理后台常见目录，避免真实项目代码证据为空。
- 修复 Java entity fallback E-R 扫描在 `@TableId private ...`、`@TableField(exist=false) private ...` 等注解与字段同一行写法下的解析问题，确保主键字段可进入 4.2 E-R 真源并跳过非持久化展示字段。
- 修复 `prepare-ai-figures` 在批量 Gemini 生图中断后只在最后落盘 manifest 的问题；现在每处理一张图都会 checkpoint `prompt_manifest.json` 与 summary，并通过真实非 dry-run 状态与图像质量门禁恢复中断批次，避免 dry-run/selftest 图被晋升为正式资产。
- 修复 AI 生图判断层误收占位/异常小图的问题：`prepare-ai-figures`、`prepare-figures` 与 `release-preflight` 现在会实际检查 AI PNG 的体积、尺寸、近空白程度和像素方差；dry-run/selftest 占位图不再能被自动采纳为正式图，provider 返回 JPEG 字节时也会归一化为真正 PNG。
- 修复 AI 主链有效 PNG 仍可能出现错域文字或乱码模块的问题：默认 AI prompt 现在会从项目源代码中推导语义白名单，并按当前项目域动态生成禁词，避免宿舍项目修复误伤图书管理等其他普通系统；`4.1` 架构图与 `5.1` 功能结构图会优先使用当前项目标签，Gemini 偶发返回空图时也会按可恢复错误自动重试。
- 修复 `5.1` 功能结构图可能被 AI 画成四层结构的问题：默认 prompt、release 缺省补全和 workspace 模板现在都明确要求只允许“系统名称 / 一级功能模块 / 子功能点”三层，并禁止角色层、技术层、数据层、权限层或额外分组层。
- 修复无数据库 SQL 的普通系统 `4.2` E-R 图兜底过弱的问题：当前会在后端实体不足时从前端 API 资源推导中文核心实体、属性和关系，并对 API 兜底 ER 做正文友好的实体/属性/关系收敛，避免生成 `实体/字段` 占位图或过高画布。
- 修复真实在线考试开源项目复验暴露的考试域泛化缺口：AI 生图语义与 `4.2` E-R fallback 现在会把 `exam/question/exam_record/question_type` 等资源转换为中文考试、题目、考试记录、题型等论文图标签，并排除 `hibernate_sequence` 等技术表；完整 SQL E-R 会收敛到核心实体、有限字段和有限关系，避免 SQL 长注释导致 dbdia 语法失败或图像过高。
- 修复在线考试 SQL E-R 收敛的主键/关系误判：SQL 表解析现在支持单行 `CREATE TABLE (...)`、顶层逗号拆分、inline `PRIMARY KEY`、table-level `PRIMARY KEY(...)`、表级 `COMMENT`、`DEFAULT CHARSET ... COMMENT`、表注释内部分号和 schema-qualified 表名，避免把主键字段误当外键、把字段注释误当表注释或生成反向伪关系。
- 修复 AI prompt SQL 资源扫描与 E-R SQL 解析不一致的问题：AI 主链现在复用同一 SQL 表名解析逻辑，并将 `audit_log` 等通用审计表转换为中文语义标签，避免 schema-qualified SQL 表以 raw English label 进入生图提示词。
- 修复 AI 域检测的英文子串误判：英文域 token 现在按词边界/分词匹配，避免 `embedded` 这类普通项目标题因为包含 `bed` 子串而误判为宿舍域。
- 修复工作流与工作区语义耦合问题：`semantic_profile.json` 现在作为 workspace-local 语义真源驱动 AI 生图、`dbdia-er`、写作画像、文献 query、代码证据和截图旧域规则；`enable_builtin_domain_packs` 默认关闭，健康档案/溯源等旧域包不会再被标题或弱关键词隐式激活。
- 修复自动生成语义 profile 静默进入正式链路的问题：`extract` 生成的 `docs/writing/semantic_profile.json` 会标记为 `pending_review`，CLI 会自动挂起 `project_profile_pending_review`；执行 `review-state clear` 后才会把该 profile 标记为 `reviewed`。
- 修复 `release-preflight` 对默认 AI 主链图阻断不够严格的问题：`check-workspace` / `release-preflight` 现在会检查 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 是否存在可用 AI 主链配置与已准备 PNG；即使 `image_generation.enabled=false` 或未手写 `ai_figure_specs`，也会明确阻断，除非该图号显式使用已验收 `static_figure_specs` 替代。
- 修复 `extract` 中语义 profile 与代码证据不同步的问题：现在先根据 SQL/API/页面/角色/流程证据生成或读取工作区 profile，再刷新 `code_evidence_pack`，保证 Chapter 5 代码证据模块来自当前工作区语义而不是旧默认域。
- 修复旧领域包兼容开关不可见的问题：当 workspace 显式设置 `semantics.enable_builtin_domain_packs=true` 时，`extract`、`check-workspace` 和 release preflight 报告会输出兼容 warning，提示该开关仅用于历史健康档案/溯源工作区或 fixture。
- 继续收口旧领域包物理边界：旧健康档案/溯源角色顺序、溯源模块映射表和安全风险表已从通用 `extraction/specs.py` 移到 `extraction/compatibility_domain_packs.py`，调用点显式导入兼容包，避免把历史兼容数据误当普通抽取规格。
- 继续收口 Chapter 5 截图兼容边界：旧健康档案/溯源截图文件名 registry 已从通用 `figures/page_screenshots.py` 移到 `figures/screenshot_compatibility_packs.py`，通用 staging 模块只保留解析与拷贝逻辑。
- 继续收口图件 payload 兼容边界：旧健康档案/溯源 use-case、PlantUML 时序图和系统架构图 payload 已从通用 `figures/payloads.py` 移到 `figures/domain_compatibility_payloads.py`，默认图 payload 构造只保留通用逻辑和显式兼容调用。
- 继续收口章节画像兼容边界：旧健康档案/溯源章节模块、资产合同、默认核心流程和 Chapter 5 截图要求已从通用 `authoring/chapter_profile.py` 移到 `authoring/chapter_compatibility_packs.py`，未知域 Chapter 6 测试表兜底也去除了旧溯源导向的 `batch/trace/regulator` 命名。
- 继续收口角色职责兼容边界：旧健康档案/溯源角色职责矩阵行已从通用 `extraction/assets.py` 和 `extraction/summaries.py` 移到 `extraction/compatibility_domain_packs.py`，通用抽取模块只保留中性角色职责兜底。
- 继续收口角色识别兼容边界：旧健康档案/溯源角色 patterns 和 alias groups 已从通用 `extraction/specs.py` 移到 `extraction/compatibility_domain_packs.py`，当前保持组合导出兼容，后续可按 workspace semantic profile 显式激活。
- 修复旧角色词表默认激活问题：`patient/doctor/producer/logistics` 等健康档案/溯源角色 patterns、页面角色候选和 alias groups 现在仅在 workspace semantic profile 明确使用旧域或开启 builtin domain packs 时激活，普通系统默认抽取不再扫描这些旧项目族角色。
- 继续收口写作画像兼容 hint：旧健康档案/溯源领域 token、角色 alias pairs 和 Chapter 5 截图排序规则已从通用 `authoring/chapter_profile.py` 移到 `authoring/chapter_compatibility_packs.py`，当前保持显式导入兼容，后续可按 workspace semantic profile 激活。
- 修复写作画像旧 hint 默认激活问题：`patient/doctor/producer` 角色 alias、Chapter 5 旧域截图要求和溯源截图排序 hint 现在仅在 workspace semantic profile 明确使用健康档案/溯源旧域或开启 builtin domain packs 时激活，普通系统默认章节画像不再继承这些旧项目族行为。
- 继续收口图件语义兼容边界：图书、宿舍、考试、审批、商品、报修、预约等 AI 图与 E-R 兼容词表已从 `figures/specs.py` / `figures/ai_image_generation.py` 移到 `figures/semantic_compatibility_packs.py`，默认图件/E-R 运行仍需 workspace semantic profile 或显式 builtin domain packs 才会使用这些项目族语义。
- 修复旧 Fabric trace fixture 仍依赖隐式溯源语义的问题：selftest 现在为该历史 fixture 写入显式 reviewed `traceability` semantic profile 后再刷新材料和写作资产，保留旧 fixture role-matrix 覆盖，同时不为 AI prompt 开启全局 builtin domain packs。
- 完成 fixture/example 语义迁移：普通系统 fixture 族现在各自携带 reviewed `semantic_profile.json`，在线考试和健康档案覆盖改为 `workflow/fixtures/profile_examples/*.semantic_profile.json`，selftest 不再在代码中硬编码这些普通系统语义；新增 artifact-grep 回归覆盖 prompt manifest、material pack、chapter packets、thesis outline、figure map 和 release summaries，防止旧健康档案/溯源/链路语义重新混入无 profile 普通系统。
- 修复 Gemini 图像生成与参考规范抽取报错可能把 `key=` 查询参数带入错误消息的问题；相关 endpoint 日志现在统一脱敏为 `key=<redacted>`。
- 修复 `ai_figure_specs` 只写最小覆盖项时未继承默认 AI 主链图配置的问题；现在 `enabled/override_builtin` 这类局部配置会自动合并默认 caption、intent、diagram_type 与参考图，避免 `prepare-ai-figures --dry-run` 因缺少 caption 阻断。
- 统一当前面向文档与运行时阻断文案中的 AI 图件叫法：drawio 家族正式称为 AI 主链图，`check-workspace` / `release-preflight` / `prepare-figures` 不再输出旧的 AI override 术语；历史 release note 与旧日志仍保留历史语境。
- 规范通用 `dbdia-er` E-R 自动生成输出：生成器现在参考 `docs/dbdia_er_workflow_reference` 的中文 Chen 风格样例，把 SQL/entity 英文表名和字段名转换为中文实体、属性和关系展示标签，同时保持关系名唯一。
- 收紧 AI 主链生图通用合同：`prepare-ai-figures` 现在会对默认 prompt 与 `prompt_override` 统一追加白色背景、黑色字体、黑色线条、无图内题注、参考图只做版式参考、不得复制旧参考文字等约束；`prompt_contract_version` 会进入 manifest 与 `spec_hash`，发布前检查也会阻断 prompt/spec/contract 已变化但 AI PNG 未重新真实准备的 stale 资产。
- 完成旧项目混入审计收口：普通系统 intake 不再把无链项目写成 `chain_platform=fabric`，写作包、material pack、AI prompt、DOCX 默认关键词和溯源分支均去除会进入普通系统主链的 Fabric/FISCO/健康档案/茶叶溯源旧默认。
- 修复旧项目混入审阅后的边缘回流点：部署摘要现在按 `blockchain_enabled` 输出合约/链码前置条件，图件 domain payload 不再让无链医疗/溯源标题触发专用健康档案或溯源模板，并移除已退出正式主链的旧 Graphviz flowchart helper。
- 扩大 ordinary-system 边界族回归覆盖：新增 analytics-heavy、跨部门多级审批、非校园公共服务 3 个 fixture，并扩展普通系统角色识别到运营员、客服、市民、申请人、部门负责人和会签人；`selftest --summary` 的已验证项目族从 7 类增加到 10 类，当前 `ordinary_system_pending_edge_families` 为空。

## [0.8.0] - 2026-05-07

### Added

- 新增 generalized ordinary-system fixture families：
  - `general_system_demo`
  - `general_library_demo`
  - `general_repair_demo`
  - `general_reservation_demo`
  - `general_dormitory_demo`
  - `general_dashboard_demo`
  - `general_approval_demo`
- 新增 deterministic figure reference libraries：
  - `docs/drawio_workflow_reference/`
  - `docs/dbdia_er_workflow_reference/`
  - `docs/plantuml_workflow_reference/`
- 新增 figure reference runtime/integration modules：
  - `tools/core/figures/reference_library.py`
  - `tools/core/figures/template_inputs.py`
  - `tools/core/figures/template_instantiation.py`
- 新增显式人工确认状态真源：
  - `tools/core/runtime/review_state.py`
  - `docs/workflow/review_state.json` 运行时路径
- 新增 widened ordinary-system 诊断入口：
  - `python3 tools/cli.py selftest --summary`
- 新增 generalized strategy 补充文档：
  - `docs/workflow_generalization_strategy/10-14*.md`

### Changed

- generalized mainline 现已从“区块链系统论文优先”推进为“普通系统论文可直接运行”的默认主线：
  - 默认画像与 config 真源改为中性系统项目
  - intake/extract 不再强制普通项目带 `contracts/chaincode`
  - `project_profile / outline / scaffold / literature` 已按 ordinary-system 路径去链偏
- widened `general_system` 章节合同与模块族已扩成稳定 5 族：
  - `identity`
  - `service`
  - `content`
  - `query`
  - `security`
- deterministic figure mainline 在 v0.8.0 发布时曾收口到 reference-library path；后续 `0.8.1` 已把 drawio 家族正式切到 AI mainline，仅保留 `dbdia-er` 与 `PlantUML` 作为确定性图链。
- AI figures 在 v0.8.0 发布时仍是 explicit optional side lane；后续 `0.8.1` 已把 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 提升为正式 AI 主链。
- `prepare-figures` 已开始把 stable builtin 图绑定到 `reference_library` 合同，并写回：
  - `reference_library_id`
  - `reference_template_input`
  - `reference_instantiated_source`
- runtime 现已支持显式 review gate：
  - `review-state set`
  - `review-state clear`
  - `prepare-figures`、`finalize-chapter --status polished`、`release-verify` 等命令会自动挂 review gate
- `selftest` 现会输出 widened ordinary-system coverage 摘要，并支持快速只读模式。
- current-facing 文档已统一同步到新的 generalized mainline；历史策略文档已补状态说明，降低被误读为当前正式口径的风险。

### Fixed

- 修复 `tools/core/docx/build.py` 与 `tools/core/docx/blocks.py` 中影响 `release-verify` 回归的漏 import 问题。
- 修复 ordinary-system coverage summary 在完整 `selftest` artifact 中可能丢失为 `null` 的问题。
- 修复 `.gitignore` 中误用绝对路径忽略 `docs/figure_tooling_playground/` 的仓库规则问题，改回相对路径。

### Validation

- `python3 tools/cli.py version`
- `python3 tools/cli.py reference-library --summary`
- `python3 tools/cli.py selftest --summary`
- `python3 tools/cli.py selftest`
- `bash workflow/scripts/check_bundle_sync.sh`
- `git diff --check`

## [0.7.2] - 2026-05-05

### Added

- 新增 `tools/core/runtime/workspace_checks_execution.py`，承接 `run_workspace_check(...)` 的 workspace-context loading、writing-path resolution、runtime helper invocation、review-warning summary loading 与 final report-input assembly。

### Changed

- `tools/core/workspace_checks.py` 继续收口为更薄的 façade：markdown/figure/chapter-5 helper、queue/review-warning loading、execution-layer report-input gathering 与 final report rendering 现通过 `core.runtime.workspace_checks_*` 子模块组合完成。
- `docs/repo_orientation/05-structure-reorganization-blueprint.md` 现明确区分历史迁移 family labels 与当前 live file layout，不再把 `extract_*`、`writing_*`、`docx_*` 这类名称读成当前根层文件存在性声明。
- `docs/repo_orientation/01-architecture-map.md`、`progress.md`、`findings.md`、`task_plan.md` 与 `docs/workflow_optimization_log.md` 已同步到 `Phase 25` 的 `workspace_checks.py` execution-layer cleanup 结果。

### Validation

- `python3 -m py_compile tools/cli.py tools/core/*.py tools/core/*/*.py`
- `bash workflow/scripts/check_bundle_sync.sh`
- `python3 tools/cli.py selftest`
- `git diff --check`

## [0.7.1] - 2026-05-05

### Added

- 新增 `docs/repo_orientation/` 目录，补充面向公共 `workflow_bundle` 仓库本身的代码架构、命令路由与维护优先级梳理文档。
- 新增 `docs/repo_orientation/04-template-vs-legacy-audit.md`，区分可保留模板能力与旧项目/旧学校/旧证据残留。
- 新增 `workflow/configs/document-format-profiles.json`，作为 Python 与 PowerShell 共用的 document-format profile 数据源。
- 新增 `workflow/configs/document-format-profiles/`，用于承载 school/profile packs；当前已拆出 `cuit-undergrad-zh.json`。
- 新增 `tools/core/figure_assets_orchestration.py`，承接 figure assets 的 resolved-entry/runtime/output-adoption helper 簇。
- 新增 `tools/core/figure_assets_renderers.py`，承接 figure assets 的本地 renderer/runtime/sidecar 逻辑。
- 新增 `tools/core/figure_assets_specs.py`，承接 figure spec/config 组装、generic fallback E-R spec 生成与 render option normalization。
- 新增 `tools/core/writing_packets.py` 与 `tools/core/writing_diagnostics.py`，承接 `writing.py` 的 packet/rendering 与 diagnostics 大簇。
- 新增 `tools/core/document_format_profiles.py` 与 `tools/core/document_format_rules.py`，承接 document_format 的共享 profile 载入层与编号规范化规则层。
- 新增 `tools/core/extract_screenshots.py`，承接 `extract.py` 的 screenshot/image asset profiling 与 visual asset generation 簇。
- 新增 `tools/core/extract_assets.py`，承接 `extract.py` 的非截图 asset schema/builders 主链。
- 新增 `tools/core/extract_pack_tail.py`，承接 `extract.py` 的 material-pack section assembly、asset-bucket merge/validation 与 markdown render tail。
- 新增 `tools/core/extract_screenshot_profiles.py`，承接 `extract_screenshots.py` 的 canonical health-record screenshot profile data 与 legacy screenshot compatibility rules。
- 新增 `tools/core/docx_markdown_rules.py`、`tools/core/docx_references.py`、`tools/core/docx_front_matter.py`、`tools/core/docx_blocks.py`、`tools/core/docx_template_mode.py`、`tools/core/docx_formatting.py`、`tools/core/docx_assets.py`、`tools/core/docx_parser.py`、`tools/core/docx_codeblocks.py` 与 `tools/core/docx_text.py`，承接 `build_final_thesis_docx.py` 的主要结构簇。
- 新增 `tools/core/authoring/literature.py`，承接 `writing.py` 的 literature/reference helper cluster 与 `run_literature(...)` live implementation。
- 新增 `tools/core/authoring/assets.py`，承接 `writing.py` 的 chapter-asset selection / contract-resolution helper cluster。
- 新增 `tools/core/authoring/code_contracts.py`，承接 `writing.py` 的 Chapter 5 code-evidence contract helper cluster。
- 新增 `tools/core/authoring/packet_builder.py`，承接 `writing.py` 的 chapter-packet builder-side prompt-policy、packet-render text 与 final envelope assembly cluster。
- 新增 `tools/core/authoring/chapter_orchestrator.py`，承接 `writing.py` 的 chapter prepare/start orchestration chain。
- 新增 `tools/core/authoring/chapter_finalizer.py`，承接 `writing.py` 的 chapter finalization orchestration chain。
- 新增 `tools/core/authoring/writing_preparer.py`，承接 `writing.py` 的 prepare-writing queue/bootstrap orchestration chain。
- 新增 `tools/core/authoring/outline_preparer.py`，承接 `writing.py` 的 project-profile / thesis-outline preparation chain。
- 新增 `tools/core/authoring/outline_sync.py`，承接 `writing.py` 的 shared outline-sync helper layer。
- 新增 `tools/core/authoring/chapter_packet_orchestrator.py`，承接 `writing.py` 的 chapter-level packet orchestration body。
- 新增 `tools/core/authoring/citation_orchestrator.py`，承接 `writing.py` 的 citation-normalization command orchestration。
- 新增 `tools/core/extraction/section_inputs.py`、`tools/core/extraction/asset_pipeline.py` 与 `tools/core/extraction/pack_emission.py`，承接 `extract.py` 中 `run_extract(...)` 的 section-input synthesis、asset-family gathering 与 final material-pack emission 三层顶层 pipeline。

### Fixed

- 修复 `tools/core/shared/bundle_version.py` 在 Phase 24 包迁移后仍按旧目录深度推导仓库根路径的问题，恢复 `python3 tools/cli.py version` 对根层 `VERSION` 的正确解析，不再错误回退到 `0.0.0-dev` / `tools/VERSION`。
- 修复 `workflow/scripts/selftest.sh` 在 standalone bundle checkout 下错误定位仓库根路径的问题。
- 修复 `tools/core/verify_citation_links.py` 的脚本直跑导入路径，并清理死掉的重复 `verify_citation_links()` 定义残留。
- 修复公共 bundle checkout 中 example 入口暴露但实际缺失 example assets 时返回 Python/Node 栈追踪的问题，统一改为明确的 unavailable-assets 提示。
- 修复多组 shell wrapper 将 `--help` 误当成真实 workflow 输入的问题，统一收口为可预期帮助输出。
- 修复 `selftest` 对全局 active workspace 指针的污染风险，改为在隔离的 `WORKFLOW_ACTIVE_WORKSPACE_POINTER` 下运行 fixture/workspace 回归。

### Changed

- Phase 24 现正式收尾：`tools/core/` 根层入口策略已冻结为 11 个长期正式入口 + 1 个过渡 facade（`page_screenshot_assets.py`），helper-only flat shim families 已完成退役，不再把多数历史根层 helper 文件视为当前 live surface。
- 当前文档口径也已同步收口：`verify` 入口按 `tools/cli.py verify` 与 `tools/verify_citation_links.py` 理解，旧 release / audit / workflow optimization 历史文档中的根层 helper 名字默认按历史快照读，不再当作当前入口现实。
- 对 `tools/core/verify_citation_links.py` 与 `tools/windows/postprocess_word_format.py` 做行为保持型内部整理，抽离重复 helper，降低后续维护复杂度。
- `tools/core/document_format.py` 与 `tools/windows/postprocess_word_format.ps1` 现开始共用仓库内 `document-format-profiles.json`，不再各自维护一份内置学校模板数据。
- `cuit-undergrad-zh` 已从基础共享 profile 文件中拆到独立 school profile pack，并由 Python / PowerShell loader 在运行时合并加载。
- `tools/core/figure_assets.py` 继续收口为 orchestrator：resolved-entry/runtime/output-adoption helper 已下沉到 `figure_assets_orchestration.py`，payload、Pillow renderer、本地 renderer/runtime 与 spec/config 逻辑已分别下沉到 `figure_assets_payloads.py`、`figure_assets_pillow.py`、`figure_assets_renderers.py` 与 `figure_assets_specs.py`。
- Mermaid 文档输入与远端 Kroki Mermaid 渲染已从正式图件链中移除；`prepare-figures` 不再消费项目文档中的 Mermaid fence。
- Phase 23 明确把当前 figure-assets 边界作为正式完成态：`prepare-figures` CLI 行为、`figure_map`、`figure_prepare_summary.json`、runtime blocker 输出形状与 Chapter 5 staged screenshot integration 均保持不变。
- `tools/core/writing.py` 继续收口为 orchestrator：packet/brief/start 渲染与 queue helpers 下沉到 `tools/core/writing_packets.py`，citation/style/finalize diagnostics 下沉到 `tools/core/writing_diagnostics.py`。
- `writing.py` 的默认 literature/theme routing 进一步去偏置，generic `audit` 与 traceability literature-query gating 更严格，不再因弱 traceability 信号误偏到旧溯源论文语义。
- `tools/core/document_format.py` 继续收口为稳定 façade；共享 profile 载入与 pack 合并下沉到 `tools/core/document_format_profiles.py`，编号规范化规则下沉到 `tools/core/document_format_rules.py`。
- `tools/core/build_final_thesis_docx.py` 已从单体 builder 收口为 orchestrator/glue 层，markdown rules、references、front matter、blocks、template mode、formatting、assets、parser、codeblocks 与 text 层都已拆到独立模块。
- `tools/core/extract.py` 已从单体 extractor 收口为 orchestrator：screenshot/image asset profiling 下沉到 `tools/core/extract_screenshots.py`，非截图 asset builders 下沉到 `tools/core/extract_assets.py`，material-pack pack-tail/render-tail 下沉到 `tools/core/extract_pack_tail.py`。
- `tools/core/extract_screenshots.py` 继续收口为薄解释层：Chapter 5 test-screenshot canonical/legacy profile 数据已下沉到 `tools/core/extract_screenshot_profiles.py`，主文件仅保留 base profile、profile merge 与 canonical target resolution 路径。
- `tools/core/writing.py` 继续去偏置：generic-default 章节不再广泛预载 `audit`，generic audit query wording 进一步中性化，traceability-domain 的 Chapter 1 引导语也继续收紧到只服务显式 traceability 项目。
- `tools/core/extract.py` 开始 Phase 22 收口：discovery / doc parsing / synthesis helper 簇开始下沉到 `tools/core/extract_discovery.py`，主文件继续保留 orchestrator 和当前输出合同。
- `tools/core/writing.py` 开始 post-Phase-24 bounded split：literature/reference helper cluster 已下沉到 `tools/core/authoring/literature.py`，主文件保留本地 wrapper surface 与其余 writing-stage orchestration。
- `tools/core/writing.py` 的 chapter-asset selection / contract-resolution helper cluster 已下沉到 `tools/core/authoring/assets.py`，主文件继续保留 chapter packet orchestration 与本地 wrapper surface。
- `tools/core/writing.py` 的 Chapter 5 code-evidence contract helper cluster 已下沉到 `tools/core/authoring/code_contracts.py`，主文件继续保留 chapter packet orchestration 与本地 wrapper surface。
- `tools/core/writing.py` 的 `_chapter_packet(...)` 也已开始 builder-side 收口：prompt-policy、packet render text 与 final envelope assembly 已下沉到 `tools/core/authoring/packet_builder.py`，主文件继续保留更薄的 chapter-packet orchestration shell。
- `tools/core/writing.py` 的 `run_prepare_chapter(...)` / `run_start_chapter(...)` 也已开始 top-level orchestration 收口：prepare/start chapter orchestration 已下沉到 `tools/core/authoring/chapter_orchestrator.py`，主文件继续保留更薄的 wrapper surface，并暂时保留 `run_finalize_chapter(...)` 在主文件内。
- `tools/core/writing.py` 的 `run_finalize_chapter(...)` 也已开始 top-level finalization 收口：chapter finalization orchestration 已下沉到 `tools/core/authoring/chapter_finalizer.py`，主文件继续保留更薄的 wrapper surface，并继续保留 `_resolve_packet_outline_sync(...)` / `_chapter_outline_snapshot(...)` / `_markdown_bullet_lines(...)` 作为共享注入 helper。
- `tools/core/writing.py` 的 `run_prepare_writing(...)` 也已开始 top-level queue/bootstrap 收口：prepare-writing orchestration 已下沉到 `tools/core/authoring/writing_preparer.py`，主文件继续保留更薄的 wrapper surface，并暂时保留 outline/profile builder 与 shared outline-sync helper 在主文件内。
- `tools/core/writing.py` 的 `run_prepare_outline(...)` 与 project-profile / thesis-outline preparation 主干也已开始收口：outline/profile preparation 已下沉到 `tools/core/authoring/outline_preparer.py`，主文件继续保留更薄的 wrapper surface，并将 `_chapter_packet(...)` 与 outline-sync helper 留作下一轮剩余核心。
- `tools/core/writing.py` 的 shared outline-sync helper layer 也已开始收口：outline signature、chapter outline snapshot、packet kind detection 与 packet outline-sync resolution 已下沉到 `tools/core/authoring/outline_sync.py`，主文件继续保留更薄的 wrapper surface，并将 `_chapter_packet(...)` 留作下一轮剩余主干。
- `tools/core/writing.py` 的 `_chapter_packet(...)` orchestration body 也已开始收口：chapter/material/code/reference/research contract gathering、validation shaping、outline snapshot injection 与 packet builder dispatch 已下沉到 `tools/core/authoring/chapter_packet_orchestrator.py`，主文件继续保留更薄的 wrapper surface。
- `tools/core/writing.py` 的 `run_normalize_citations(...)` 也已收口为一致的 command-facing façade：其顶层 citation-normalization orchestration 已下沉到 `tools/core/authoring/citation_orchestrator.py`，主文件继续保留更薄的 wrapper surface。
- `tools/core/extract.py` 的 `run_extract(...)` 也已开始 top-level pipeline 收口：section-summary / evidence-input synthesis 已下沉到 `tools/core/extraction/section_inputs.py`，asset-family gathering 已下沉到 `tools/core/extraction/asset_pipeline.py`，final section assembly / material-pack emission 已下沉到 `tools/core/extraction/pack_emission.py`，主文件继续保留更薄的 wrapper/orchestrator surface。
- `docs/repo_orientation/05-structure-reorganization-blueprint.md` 的包命名口径已再次统一到当前 live reality，不再把 `core.extract.*`、`core.writing.*`、`core.document_format.*` 这种过渡期目标名混作当前结构说明。
- `tools/core/extraction/specs.py` 现在承接更宽的 extraction-side 共享常量/spec surface；`discovery.py`、`assets.py` 与 `screenshots.py` 已改为消费统一 spec 层，减少后续常量漂移风险。

## [0.7.0] - 2026-04-27

### Added

- 回迁通用 figure asset controls：
  - `static_figure_specs`
  - `er_figure_specs.render_options`
- 回迁 generic donor DOCX 模式：
  - `template_docx`
  - `template_body_style_source`
  - donor 前缀骨架保留
- 回迁通用发布校验增强：
  - 重复 bookmark id 检测
  - 本地化引用错误字段检测
  - reference-style Markdown 图片支持
  - 中文紧凑参考文献渲染
- 为 generic 分支新增 repo 级 purity guard，自测会直接阻断学校模板专属标记重新混入。

### Changed

- `check_bundle_sync.sh` 现在兼容 standalone worktree 路径，不再假设外层目录名固定为 `workflow_bundle`。
- Windows 通用后处理增强现在会把“引用字段结果为空”与“字段结果文本本身为错误提示”统一视为终排失败。
- 通用两级图表编号约束现在会阻断 `x.x.x` 与 `x-x-x` 这类三级编号进入源稿或导出 DOCX。
- 当前 bundle 正式版本提升为 `0.7.0`。

## [0.6.3] - 2026-04-20

### Added

- 新增仓库级 [AGENTS.md](AGENTS.md)，明确 contributors 在本仓库中的结构、常用命令、测试入口、编码风格与提交/PR 约定。

### Changed

- 当前 bundle 正式版本提升为 `0.6.3`。

## [0.6.2] - 2026-04-20

### Fixed

- 修正 `prepare-ai-figures` 与 `prepare-figures` 的职责边界，避免 AI 资产准备阶段直接改写 `workspace.json.figure_map`，并改由 `prepare-figures` 作为唯一正式登记入口。
- 修正 `check-workspace` / `release-preflight` 对 AI override、deterministic figure runtime 与图件集成状态的阻断提示，避免只返回笼统失败而缺少可执行原因。
- 修正 standalone `workflow_bundle` 仓库运行 `check_bundle_sync.sh` 时误把缺少父仓兼容镜像当成同步失败的问题。

### Changed

- `tools/core/figure_assets.py` 新增最终图件解析层，统一把确定性图件、已准备好的 AI override 与当前 spec 解析成正式 `figure_map`。
- `tools/core/ai_image_generation.py` 现会显式区分：
  - guide 缺失/过期
  - builtin 图号未声明 `override_builtin`
  - AI PNG 尚未准备完成
- `tools/core/workspace_checks.py` 与 `tools/core/release_summary.py` 现会输出：
  - `ai_figure_blocking_entries`
  - `figure_runtime_entries`
  - 基于当前 spec 解析出的图件集成阻塞项
- `tools/core/selftest.py` 新增回归覆盖，明确验证：
  - `prepare-ai-figures` 不直接写 `figure_map`
  - AI PNG 准备完成后需再执行 `prepare-figures`
  - 删除旧 `figure_map` 条目后仍能基于当前 spec 正确解析图件
  - vendored `dbdia-er` / `PlantUML` 运行时阻塞项会被明确暴露
- `tools/README.md`、`workflow/09-testing-and-regression.md` 与本次 release note 已同步到新的图件登记语义与回归要求。
- 当前 bundle 正式版本提升为 `0.6.2`。

## [0.6.1] - 2026-04-18

### Fixed

- 将 `workflow/configs/current_workspace.json` 与 `workflow/configs/current_project_manifest.json` 明确收口为 bundle 示例实例，阻断对示例配置执行 `set-active-workspace`、`extract`、`refresh-handoff`、`clear-lock` 及其他变更型命令。
- 阻断 `workspace_root` 仍落在 `workflow_bundle/` 仓库内的 in-repo workspace 继续写回公共 bundle，避免新项目把 handoff、execution log 与配置状态污染进公开仓库。

### Changed

- `resume`、handoff 与 `check-workspace` 现显式输出：
  - `workspace_mutation_safety`
  - `workspace_mutation_reason_codes`
  - 针对 blocked 配置的迁移提示与推荐下一步命令
- `tools/core/selftest.py` 新增 bundle 示例配置只读回归，覆盖：
  - 只读 `resume`
  - 被拒绝的 `set-active-workspace`
  - 被拒绝的 `extract`
  - `check-workspace` 的 mutation blocking 输出
- `workflow/README.md`、`workflow/MIGRATION.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/references/command-map.md` 与 `workflow/07-current-project-execution-checklist.md` 已同步收口为“示例配置只读、真实项目必须先 `intake`”的正式文档口径。
- `.gitignore` 新增 `docs/workflow/`，避免 bundle 根目录运行时状态产物误入版本库。
- 当前 bundle 正式版本提升为 `0.6.1`。

## [0.6.0] - 2026-04-18

### Added

- 新增 `python3 workflow_bundle/tools/cli.py prepare-reference-guides`，将参考图规范抽取收口为正式 CLI 阶段。
- 新增 `tools/core/reference_guides.py`，提供 `reference_extraction` / `reference_guide_specs` 的解析、guide 产物生成、缓存与依赖校验。
- 为 `prepare-reference-guides` 新增 `guide_type=function_structure` 的正式抽取提示与回归覆盖。
- 新增 `docs/releases/v0.6.0.md`，记录本次 minor 版本发布说明。

### Changed

- 对 `use_case`、`architecture`、`flowchart`、`function_structure` 这类 AI 技术图，文档与模板现统一推荐先把参考资产冻结到 `docs/images/reference_guides_src/`，再抽取 `reference_guides`。
- `workflow/06-ai-prompt-guide.md` 新增传统分层架构图、传统流程图、传统系统功能结构图的 guide 驱动模板，并明确 `ER` 图通常继续走 `dbdia-er`。
- `workflow/WORKSPACE_SPEC.md`、`workflow/templates/workspace-config.template.json` 与 `workflow/configs/current_workspace.json` 新增：
  - `reference_extraction`
  - `reference_guide_specs`
  - `plantuml_figure_specs`
  - `ai_figure_specs.<fig>.reference_guides`
- `workflow/configs/current_workspace.json` 与 `workflow/templates/workspace-config.template.json` 新增稳定 guide source 的官方示例写法。
- `python3 workflow_bundle/tools/cli.py version` 现显式输出 `suggested_tag`、`tag_exists` 与 `tag_commit`，避免把 `VERSION` 推导出来的目标 tag 误判成仓库里已存在的 tag。
- `prepare-figures` 对 `plantuml` / `dbdia-er` 渲染链统一校验 sidecar，并为 vendored PlantUML 自动选择 Java 11+ 运行时。
- `tools/core/extract.py` 现将非截图 asset builder 主链委托给新增的 `tools/core/extract_assets.py`，主 extractor 收口为更薄的 orchestrator + material-pack assembly 层。
- `tools/core/page_screenshot_assets.py` 现以 canonical Chapter 5 screenshot registry + unified resolver 管理页面截图命名，并显式区分 canonical 路径与 fallback 路径。
- 当前 bundle 正式版本提升为 `0.6.0`。

## [0.5.2] - 2026-04-18

### Fixed

- 修复 `tools/core/figure_assets.py` 中 generic `dbdia-er` E-R fallback 的关系命名逻辑，避免在多外键/多关系场景下生成重复关系名并导致 `dbdia` 报 `can not be defined again`。

### Changed

- `tools/core/selftest.py` 新增多关系 generic E-R fallback 回归断言，覆盖通用 `dbdia-er` 渲染链的唯一性约束。
- 当前 bundle 正式版本提升为 `0.5.2`。
- 新增 `docs/releases/v0.5.2.md`，记录本次补丁版发布说明。

## [0.5.1] - 2026-04-18

### Fixed

- 修复 `tools/core/bundle_version.py` 中 `latest_semver_tag` 的选择逻辑，避免在中文 milestone tag 与 semver tag 混排时错误回退到 `v0.5.0-rc1`。

### Changed

- 当前 bundle 正式版本提升为 `0.5.1`。
- 新增 `docs/releases/v0.5.1.md`，记录本次补丁版发布说明。

## [0.5.0] - 2026-04-18

说明：

- 本版本基于 `v0.5.0-rc1` 收口为正式版，核心能力与 RC 保持一致。
- 正式版主要确认版本治理、公共仓库清理与发布识别链路已稳定可用。

### Added

- 新增 `VERSION` 作为 bundle 当前版本的单一真源。
- 新增 `CHANGELOG.md`，用于维护正式版本变更记录。
- 新增 `python3 workflow_bundle/tools/cli.py version` 与 `--version`，可查询当前版本、建议 tag、Git 提交和 dirty 状态。
- 新增 `workflow/11-versioning-and-release.md`，明确版本号、tag 和发版规则。

### Changed

- `build_summary.json`、`release_summary.json`、`final_summary.json`、`selftest_summary.json` 现会记录生成它们时的 bundle 版本信息。
- `resume` / handoff 现会显示当前 bundle version，便于区分不同工作流资产批次。
- 公开文档中的远端仓库说明已去项目化，并开始区分“正式 semver 版本”和“历史中文 milestone tag”。

## Historical Tags

- `v0.7.0`
- `v0.6.3`
- `v0.6.2`
- `v0.6.1`
- `v0.6.0`
- `v0.5.2`
- `v0.5.1`
- `v0.5.0`
- `v0.4.0`
- `v0.3.0`
- `v0.2.0`
- `v0.5.0-rc1`

说明：

- 以上历史 tag 继续有效，但缺少统一 changelog 支撑。
- 中文 tag 可继续作为阶段性里程碑或专项修复标记保留；正式 release 版本建议统一使用 `vX.Y.Z` 或 `vX.Y.Z-<prerelease>`。
