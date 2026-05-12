# Workflow Optimization Log

本文件只记录面向公共 `workflow_bundle` 仓库的通用工作流变更。
与某个具体 workspace、某台机器或某篇论文强绑定的执行日记，不再保存在这里，而应保留在对应 workspace 的文档目录或独立 companion 仓库中。

## 记录规则

- 只写 bundle 层的正式入口、配置接口、文档约束和回归链变化。
- 不写绝对机器路径、私人目录名或具体论文项目名。
- 每次修改尽量记录：目的、影响面、验证结果。

## 2026-05-12 (prepare v0.8.2 release cut)

- Purpose: 将 RuoYi/Quartz SQL 过滤修复收口为 `0.8.2` 补丁版本，并同步 release 分支 + tag 的远端发布策略。
- Changes:
  - 根层 `VERSION` 更新为 `0.8.2`。
  - `CHANGELOG.md` 将 Quartz SQL 修复从 `Unreleased` 落成 `0.8.2 - 2026-05-12`，并把 `Unreleased` 置空。
  - 新增 `docs/releases/v0.8.2.md`，说明 RuoYi/Spring Boot 管理系统的业务 SQL 选择和技术表过滤边界。
  - `docs/releases/README.md` 与 `workflow/11-versioning-and-release.md` 同步当前版本。
  - `workflow/11-versioning-and-release.md` 将默认远端发布流程明确为 `release/vX.Y.Z` 分支 + semver tag，推进 `main` 需要单独确认。
- Boundary:
  - 本次只做 patch release 管理与日志同步，不改变工作流阶段顺序、AI 主链图号或 workspace semantic profile 合同。
- Validation:
  - `python3 tools/cli.py version`
    - version: `0.8.2`
    - suggested_tag: `v0.8.2`
    - tag_exists: `false`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 -m compileall -q tools`
  - `git diff --check`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_ysbtxbyd/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 10`

## 2026-05-12 (Quartz technical SQL filtering)

- Purpose: 固化真实 RuoYi 类 Spring Boot 管理系统复验暴露的问题，避免 intake 把 `quartz.sql` 这类调度器技术库脚本当成业务数据库真源，并避免 `QRTZ_*` DDL 污染业务流程、语义画像、E-R 图和 AI 图资源。
- Changes:
  - 新增 `tools/core/shared/sql_filters.py`，集中维护技术表识别、业务表过滤、SQL 文件评分和非业务 SQL hint 判断。
  - `tools/core/intake.py` 选择数据库 SQL 时按业务表数量评分，并降低 Quartz-only SQL 优先级。
  - `tools/core/extraction/sources.py`、`semantic_profile_builder.py`、`assets.py`、`figures/specs.py`、`figures/ai_image_generation.py` 统一复用技术表过滤，避免各链路各自维护不一致的 skip list。
  - `tools/core/extraction/summaries.py` 跳过 SQL DDL 与技术表片段，避免 `CREATE TABLE QRTZ_*` 进入业务流程候选。
  - `tools/core/selftest.py` 新增 RuoYi-like SQL regression，覆盖业务 SQL 选择、Quartz 表抽取过滤、E-R 过滤和业务流程过滤。
- Boundary:
  - 本次只过滤明确技术表和 SQL DDL 噪声，不改变正式阶段顺序，也不把普通业务表词表继续硬编码进 bundle core。
  - 当项目只有技术 SQL 且无业务 SQL 时，intake 仍会回退到原有首个 SQL 选择逻辑，以便后续 `missing_inputs` / 人工审查能继续暴露输入不足。
- Validation:
  - `python3 -m py_compile tools/core/shared/sql_filters.py tools/core/intake.py tools/core/extraction/sources.py tools/core/extraction/semantic_profile_builder.py tools/core/extraction/summaries.py tools/core/extraction/assets.py tools/core/figures/specs.py tools/core/figures/ai_image_generation.py tools/core/selftest.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_t5ywy4kq/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 10`
  - Real RuoYi intake recheck:
    - `source_paths.database: sql/ry_20260417.sql`
    - direct `quartz.sql` table extraction returned no business tables
    - business SQL extraction included `sys_user`, `sys_role`, `sys_menu`

## 2026-05-11 (prepare v0.8.1 release cut)

- Purpose: 将 `v0.8.0` 后已经验证通过的 AI 主链、workspace semantic isolation、AI PNG 质量门禁和 release preflight 阻断收口为正式补丁版本，避免继续停留在已被旧 tag 占用的 `0.8.0` 版本号上。
- Changes:
  - 根层 `VERSION` 更新为 `0.8.1`。
  - `CHANGELOG.md` 将当前 `Unreleased` 修复批次落成 `0.8.1 - 2026-05-11`，并把 `Unreleased` 置为空。
  - 新增 `docs/releases/v0.8.1.md`，说明 AI mainline、语义隔离、质量门禁、release preflight 和 ordinary-system coverage。
  - `docs/releases/README.md` 与 `workflow/11-versioning-and-release.md` 同步当前版本。
  - `workflow/README.md` 清理最后一处“AI 旁路”当前口径，改为“AI 主链图准备”。
- Boundary:
  - `docs/releases/v0.8.0.md` 保持历史快照，不回写其当时的 deterministic drawio / optional AI 描述。
  - 本次只做 release prep 与当前口径修整，不改变 CLI 阶段顺序和图件主链实现。
- Validation:
  - `python3 tools/cli.py version`
    - version: `0.8.1`
    - suggested_tag: `v0.8.1`
    - tag_exists: `false`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 -m compileall -q tools`
  - `git diff --check`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_avsveinl/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 10`

## 2026-05-10 (current-facing AI mainline terminology close-out)

- Purpose: 收掉 drawio 家族切到 AI 主链后遗留在当前面向文档和运行时输出里的旧 `AI override` 叫法，避免维护者误以为 AI 图仍是旁路或兼容分支。
- Changes:
  - `workflow/README.md`、`workflow/09-testing-and-regression.md`、`tools/README.md` 统一改为 AI 主链图 / AI mainline asset 口径。
  - `docs/workflow_generalization_strategy/06-12*.md` 与索引同步为当前主链：
    - drawio 家族：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 走 AI mainline
    - `4.2` 走 `dbdia-er`
    - `4.6` 走 `PlantUML`
  - `docs/repo_orientation/*.md`、`docs/dbdia_er_workflow_reference/`、`docs/plantuml_workflow_reference/` 同步现行术语。
  - `tools/core/figures/orchestrator.py` 和 `tools/core/runtime/workspace_checks_report.py` 的用户可见阻断文案改为 AI mainline wording。
  - `tools/core/validation/selftest_stage_ai_figures.py` 的回归命令标签与断言文本同步到 AI mainline wording。
- Boundary:
  - `override_builtin` 配置字段和 `ai_override_*` 内部函数名暂时保留，避免破坏既有 workspace config 与内部调用兼容。
  - `CHANGELOG.md` 历史版本、`docs/releases/` 和旧开发日志中的 `AI override` 保留历史语境，不作为当前运行口径。
- Validation:
  - `python3 -m py_compile tools/core/figures/orchestrator.py tools/core/runtime/workspace_checks_report.py tools/core/validation/selftest_stage_ai_figures.py`
  - targeted terminology sweep over active docs/code: no remaining `AI override` hits outside historical logs/release notes
  - `git diff --check`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_c6o6puj6/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 10`

## 2026-05-10 (review-found SQL ER and AI domain fixes)

- Purpose: 修复复审发现的 live risks：在线考试类 SQL E-R 真源会因单行表定义/inline 主键/表选项解析不足产生伪关系或错误中文标签，AI 域检测会因英文子串匹配把 `embedded` 误判为宿舍域。
- Issues found:
  - SQL 表解析按行扫描字段，遇到 `CREATE TABLE exam (exam_id bigint primary key, exam_name varchar(...));` 这类单行定义时只识别第一个字段。
  - inline `primary key` 未被标记为主键，后续外键推断会把 `exam.exam_id` 误判成指向 `exam_record` 的关系，生成反向伪关系。
  - table comment 从字段 body 中提取，字段注释如 `COMMENT '主键,编号'` 会被误当成表名来源；`DEFAULT CHARSET ... COMMENT` 与 `` `schema`.`table` `` 表名也未被稳定覆盖。
  - 复审构造 SQL 发现注释中的 `CREATE TABLE`、`PRIMARY KEY USING BTREE (...)`、转义引号注释和 `记录表` 标签过度裁剪仍是实际风险。
  - AI prompt 的 SQL resource 扫描仍有一份旧 `CREATE TABLE` 正则，schema-qualified 表名会绕过 E-R 修复并以 raw label 进入语义白名单。
  - AI domain detection 对英文 token 使用 substring matching，`embedded` 会命中 dormitory token `bed`，导致宿舍禁词没有被加入普通项目 prompt 禁词列表。
- Changes:
  - `tools/core/figures/specs.py`
    - SQL table body 改为按顶层逗号拆分，避免单行字段定义丢失。
    - 支持 inline `PRIMARY KEY` 与 table-level `PRIMARY KEY(...)`。
    - SQL table scanner 改为匹配 `CREATE TABLE` 后扫描成对括号，再从 table options 提取表级 `COMMENT`，同时接受 `DEFAULT CHARSET ... COMMENT`、表注释内部分号和 schema-qualified 表名。
    - SQL scanner 会跳过 `--`、`#` 和 `/* ... */` 注释中的伪建表语句，支持 `PRIMARY KEY USING BTREE (...)`，并正确读取 `COMMENT='分类表;业务''分类'` 这类转义注释。
    - 主键/外键类字段注释不再优先作为展示标签，避免把 `主键,编号` 收敛成 `_主键_`。
    - 中文标签压缩不再把 `考试记录表` 裁成 `考试`，避免实体名丢失业务含义。
    - `parse_sql_table_names()` 作为公共 helper 被 E-R fallback 与 AI prompt resource scanning 复用，避免两条链路的 SQL 表名理解漂移。
    - E-R 关系推断继续跳过已标记主键字段，避免主键被误作外键。
  - `tools/core/figures/ai_image_generation.py`
    - SQL table resource 扫描改为复用 `parse_sql_table_names()`。
    - 新增 `audit_log -> 审计日志` 标签，避免 schema-qualified 审计表进入 AI prompt 时暴露 `audit_log服务`。
    - CJK token 继续用包含匹配。
    - 英文 domain token 改为基于 `[a-z0-9]+` 分词的整词匹配，避免子串误判。
  - `tools/core/selftest.py`
    - 新增 online-exam SQL E-R DSL regression，直接断言核心中文实体、有效关系、`hibernate_sequence` 过滤和无反向主键伪关系。
    - 新增表级 COMMENT、`DEFAULT CHARSET ... COMMENT`、表注释内部分号/转义引号、SQL 注释伪建表、`PRIMARY KEY USING BTREE`、schema-qualified 表名、含逗号字段注释、`记录表` 标签、主键标签 fallback 和 AI SQL-resource 中文标签 regression。
    - 新增 `Embedded Device Monitoring System` 域检测 regression，确保 dormitory 禁词仍被加入 forbidden markers。
- Validation:
  - targeted local SQL/AI reproduction
  - targeted `sql_parser_ai_resource_check`
  - `python3 -m py_compile tools/core/figures/specs.py tools/core/figures/ai_image_generation.py tools/core/selftest.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_y8g2o7kn/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 10`

## 2026-05-09 (real GitHub split-layout acceptance and AI recovery hardening)

- Purpose: 用一个真实 GitHub 普通系统开源项目复验当前 generalized mainline，覆盖前后端分离布局、AI 主链图恢复、确定性 `dbdia-er`/`PlantUML` 图生成与 release 链路。
- Source:
  - GitHub project family: dormitory management system
  - Layout characteristics:
    - Vue 管理后台目录使用 `*-vue`
    - Spring Boot 后端目录使用 `*-java`
    - 前端包含 `src/api`
    - 后端包含 MyBatis-Plus entity
- Issues found:
  - `intake` 会把 Vue 项目的 `src/api` 误判为 backend，导致真实 Spring Boot 后端、Java entity、API controller 与代码证据没有进入材料包。
  - 由于 backend 误判，默认 `4.2` E-R 图没有可用 SQL/entity 真源，`prepare-figures` 只生成了 AI 图和 `4.6`，`release-preflight` 因 `4.2` 缺失被阻断。
  - Gemini 批量 AI 生图在外部服务异常/额度不足后，已生成 PNG 存在，但 manifest 仍停留在 dry-run，后续被发布前检查判定为 stale。
  - Gemini HTTP 403 报错原始 endpoint 中包含 `key=` 查询参数，存在日志泄露风险。
- Changes:
  - `tools/core/intake.py`
    - 新增 marker/score-based source path selection
    - `package.json` + Vue/React 证据优先判定前端根
    - `pom.xml` / Gradle / `go.mod` / Spring Controller 证据优先判定后端根
    - 降低 Vue `src/api` 被误判成后端的可能
  - `tools/core/extraction/sources.py`
    - 前端页面/组件 evidence 扫描覆盖 `layout/components` 等常见 Vue 管理后台目录
  - `tools/core/extraction/code_evidence.py`
    - 前端代码证据选择覆盖 `api/`、`components/`、`layout/`、`permission` 等真实 Vue 管理后台常见目录
  - `tools/core/figures/ai_image_generation.py`
    - `prepare-ai-figures` 每处理一张图就 checkpoint prompt manifest 和 summary
    - 后续 AI 质量门禁收口后，dry-run/selftest PNG 不再允许晋升为正式资产；正式缓存必须来自当前非 dry-run manifest 并通过图像质量检查
    - cached 路径不再提前要求 API key
    - Gemini endpoint 错误消息脱敏 `key=<redacted>`
  - `tools/core/figures/specs.py`
    - Java entity fallback E-R parser 支持注解与字段同一行的写法
    - `@TableId private ...` 会正确标记主键字段
    - `@TableField(exist=false) private ...` 会正确跳过非持久化展示字段
  - `tools/core/figures/reference_guides.py`
    - 参考规范抽取的 Gemini endpoint 错误消息同样脱敏 `key=<redacted>`
  - `tools/core/selftest.py`
    - 新增 split-layout intake detection regression，覆盖 `student-dormitory-vue` + `student-dormitory-java` 这类真实开源项目布局
  - `tools/core/validation/selftest_stage_ai_figures.py`
    - 新增 existing dry-run AI asset rejection regression
    - 新增 Gemini endpoint redaction regression
- Validation:
  - clean real-project rerun after fix:
    - `source_paths.frontend = dormitory-vue`
    - `source_paths.backend = dormitory-java`
    - `detected_stack.frontend_framework = vue`
    - `detected_stack.backend_framework = spring-boot`
    - code evidence entries increased from 0 to 46
  - deterministic figures:
    - `4.2` rendered from Java entity fallback
    - `4.6` rendered from PlantUML
  - drawio-family AI figures:
    - external AI quota was exhausted during the real run, so true live generation could not complete
    - downstream release-chain smoke used explicitly seeded placeholder PNGs adopted through the current manifest path
  - full downstream chain on the clean real-project workspace:
    - `prepare-figures`
    - `release-preflight`
    - `release-build`
    - `release-verify`
    - `release-verify` reported 8 expected figure captions and 0 missing captions
  - repository checks:
    - `python3 -m py_compile tools/core/intake.py tools/core/extraction/sources.py tools/core/extraction/code_evidence.py tools/core/figures/ai_image_generation.py tools/core/figures/reference_guides.py tools/core/selftest.py tools/core/validation/selftest_stage_ai_figures.py`
    - `python3 tools/cli.py selftest --summary`
    - `python3 tools/cli.py selftest`
      - `summary_json: /tmp/workflow_bundle_selftest_hjq_y3nn/selftest_summary.json`
      - `fixture_status: 0`
      - `ordinary_system_coverage_status: 0`
      - `ordinary_system_validated_fixture_count: 10`

## 2026-05-09 (ordinary-system edge-family coverage expansion)

- Purpose: 把此前 `ordinary_system_pending_edge_families` 中保留的三类长尾边界，从“提示后续关注”推进为 fixture-backed regression coverage，降低普通系统泛化合同在分析型、复杂审批型、非校园公共服务型项目上的不确定性。
- Changes:
  - 新增 3 个普通系统 fixture：
    - `workflow/fixtures/general_analytics_demo/`
    - `workflow/fixtures/general_cross_approval_demo/`
    - `workflow/fixtures/general_public_service_demo/`
  - 扩展普通系统角色识别：
    - 运营员 / 客服 / 市民 / 申请人 / 部门负责人 / 会签人
    - operations / support / citizen / applicant / department manager / countersigner
  - `tools/core/selftest.py`
    - ordinary-system fixture coverage 从 7 族扩展到 10 族
    - `ordinary_system_pending_edge_families` 现在为空数组
  - `docs/workflow_generalization_strategy/13-ordinary-system-validation-coverage-matrix.md`
    - 覆盖矩阵同步为 10 族
  - `docs/workflow_generalization_strategy/14-ordinary-system-applicability-and-boundaries.md`
    - 原三类 pending edge 改为已覆盖直连族
    - 剩余边界收缩到推荐/搜索、BI/算法建模、IoT/移动端协同等更外层项目族
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/extraction/specs.py tools/core/extraction/summaries.py tools/core/authoring/chapter_profile.py`
  - `python3 tools/cli.py selftest --summary`
    - `ordinary_system_validated_fixture_count: 10`
    - `ordinary_system_pending_edge_families: []`

## 2026-05-09 (old-project leakage audit and cleanup)

- Purpose: 全面检查当前默认工作流是否还会把旧区块链、健康档案或茶叶溯源项目语义混入普通系统项目，并修复会进入正式主链的高风险路径。
- Changes:
  - `tools/core/intake.py`
    - 无链证据时 `chain_platform` 现在保持为空，不再默认写入 `fabric`
    - 普通系统不再解析 Fabric chaincode path 或填入 Fabric chain SDK fallback
  - `tools/core/shared/project_common.py`
    - workspace config 生成支持空 `chain_platform`
  - `tools/core/authoring/packet_builder.py` / `tools/core/authoring/packets.py` / `tools/core/authoring/chapter_profile.py`
    - Chapter 1/4 写作提示按 `project_capabilities.blockchain` 切换，普通系统不再出现 blockchain suitability、blockchain/chaincode、chain-side effect 等默认提示
    - traceability / health-record 专用合同仅在区块链能力明确开启时使用
    - 茶叶溯源专名泛化为产品/供应链溯源表达
  - `tools/core/extraction/*.py`
    - 普通 material pack 不再 fallback 到 `Gin + GORM + MySQL + Fabric Gateway`
    - 技术栈、测试环境、部署摘要和角色/测试表去除普通系统中的旧链路默认
    - traceability 专用表述去除 tea/garden/farm/mspId 等旧项目槽位
  - `tools/core/figures/ai_image_generation.py` / `tools/core/figures/payloads.py`
    - 普通系统 AI flowchart prompt 不再包含“链上链下协同”
    - traceability 图 payload 只有在区块链能力开启时才使用，并改成通用供应链角色/术语
  - `tools/core/docx/build.py`
    - 无 workspace config 时的默认关键词改为普通系统关键词，默认旧图题去链
  - `workflow/templates/*.json` and current-facing workflow docs
    - 普通系统模板保持空 `chain_platform` / 空 chain SDK / 空 contracts path
    - blockchain example 被明确标为仅区块链项目参考
- Validation:
  - `python3 -m py_compile tools/core/figures/ai_image_generation.py tools/core/docx/build.py tools/core/authoring/packet_builder.py tools/core/authoring/chapter_packet_orchestrator.py`
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_oxewqnys/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - `ordinary_system_validated_fixture_count: 7`
  - generated ordinary-system artifact grep over all 7 general fixtures:
    - no hits for Fabric/FISCO/Hyperledger, chaincode/contract/chain terms, health-record, tea/garden/farm/msp stale terms, or old chain fallback wording
    - all 7 ordinary manifests/configs keep empty `chain_platform` and empty `detected_stack.chain_sdk`
  - `git diff --check`

## 2026-05-09 (old-project leakage final review fixes)

- Purpose: 收掉旧项目混入审阅后剩余的边缘风险，避免普通系统在带测试文档、医疗类标题或历史图件 helper 时再次被拉回旧区块链/健康档案/溯源默认。
- Changes:
  - `tools/core/extraction/summaries.py`
    - `extract_deployment()` 新增 `blockchain_enabled` 参数
    - 普通系统测试前置条件不再出现合约/链码部署
    - Fabric 通道/链码运行环境摘要只在区块链能力开启时输出
  - `tools/core/figures/payloads.py`
    - 图件 domain 推断统一受 `project_capabilities.blockchain` 约束
    - 无链项目即使标题或角色命中 health / traceability 词，也回落到 `general_system`
    - health-record 用例 payload 与 sequence / architecture 分支一致，也必须在区块链能力开启时才使用
  - `tools/core/figures/renderers.py`
    - 物理移除已退出正式主链的旧 Graphviz flowchart helper，避免维护者误以为旧 deterministic drawio-family 流程图仍可作为默认路径
  - `workflow/WORKSPACE_SPEC.md`
    - 清理“当前健康档案项目作为内置示例实例”的 current-facing 旧表述
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extraction/summaries.py tools/core/extraction/section_inputs.py tools/core/figures/payloads.py tools/core/figures/renderers.py tools/core/selftest.py`
  - `python3 tools/cli.py selftest --summary`
  - `git diff --check`

## 2026-05-08 (AI figure mainline full-chain validation)

- Purpose: 对当前正式生图链路做端到端验证，覆盖 AI prompt manifest、真实模型生图、`prepare-figures` 登记、发布前检查、DOCX 构建与发布校验。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - `ai_figure_specs` 的用户局部配置现在先合并内置 AI 主链默认值，再执行归一化
    - 这允许 workspace 只写 `enabled=true` / `override_builtin=true` 等最小覆盖项，同时继续继承默认 caption、intent、diagram_type 和参考图
  - `tools/core/validation/selftest_stage_ai_figures.py`
    - 新增最小 AI spec 的 `prepare-ai-figures --dry-run` 回归
    - 断言默认 caption 与默认参考图会进入 prompt manifest
- Validation:
  - `prepare-ai-figures --dry-run` 覆盖 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
  - 缺少 AI PNG 时 `prepare-figures` 明确阻断，不回退旧图
  - live `zetatechs-gemini` + `gemini-3.1-flash-image-preview` 生成六张 AI PNG
  - `prepare-figures` 生成 8 张正式图记录：
    - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` -> `ai-image`
    - `4.2` -> deterministic `dbdia-er`
    - `4.6` -> deterministic `PlantUML`
  - `release-preflight`
  - `release-build`
  - `release-verify`
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest`
  - `python3 -m py_compile tools/core/figures/ai_image_generation.py tools/core/validation/selftest_stage_ai_figures.py`
  - `git diff --check`

## 2026-05-09 (dbdia-er Chinese display label normalization)

- Purpose: 对齐 `docs/dbdia_er_workflow_reference` 的正式样例，使通用 `dbdia-er` 自动生成的 E-R 图展示层使用中文实体、属性和关系标签，而不是直接暴露 SQL 表名和字段名。
- Changes:
  - `tools/core/figures/specs.py`
    - SQL 表/字段注释会作为中文展示名优先来源
    - 无注释时，通过常见数据库英文标识词典把表名、字段名翻译为中文展示标签
    - 关系两端使用中文实体标签
    - 关系名使用中文语义词，如 `创建`、`包含`、`属于`、`关联`
    - 当多个关系语义同名时，自动扩展为中文组合名，避免 `dbdia` 重复关系名报错
  - `tools/core/validation/selftest_stage_figures.py`
    - 新增通用 E-R DSL 应包含中文展示标签的回归断言
- Validation:
  - regenerated 4.2 `dbdia-er` preview source:
    - entities: Chinese display labels
    - attributes: Chinese display labels
    - relationships: Chinese display labels
    - relationship names: unique
  - `python3 -m py_compile tools/core/figures/specs.py`

## 2026-05-09 (AI figure reusable prompt contract)

- Purpose: 将 AI 主链生图从“单次提示词 + 参考图”收口为可复用合同，避免模型从参考图或泛化提示中发散出彩色海报、UI 插画、高饱和装饰图，或把旧参考图文字带入新项目。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - 新增 `technical-diagram-v2-white-bg-black-text` prompt contract version
    - 默认 prompt 与 `prompt_override` 都会追加同一合同
    - 合同强制白底、黑字、黑线、无图内题注、无页眉页脚、无水印、无旧参考图文字残留
    - 参考图只允许继承布局、图法、节点密度、线框风格和连线风格，不能作为内容真源
    - `prompt_contract_version` 纳入 manifest 与 `spec_hash`；发布前检查与 `prepare-figures` 会要求 AI PNG 具备当前非 dry-run `spec_hash`，旧图缓存会被判定为 stale
  - `tools/core/validation/selftest_stage_ai_figures.py`
    - 新增 reference-guide、默认 prompt、最小默认 spec、`prompt_override` 合同回归断言
  - `workflow/AI_FIGURE_CONTRACT.md`
    - 新增 AI 生图五层约束、执行顺序、图型分工与验收清单
  - `workflow/README.md`、`tools/README.md`、`workflow/06-ai-prompt-guide.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md`
    - 同步说明 AI 技术图只能生成白底黑字黑线图，且参考图不是内容真源
- Validation:
  - `python3 -m py_compile tools/core/figures/ai_image_generation.py tools/core/validation/selftest_stage_ai_figures.py tools/core/selftest.py tools/core/validation/selftest_orchestrator.py`
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest`
    - `summary_json: /tmp/workflow_bundle_selftest_mbobxtvk/selftest_summary.json`
    - `fixture_status: 0`
    - `ordinary_system_coverage_status: 0`
    - AI contract assertions for reference-guide prompt, minimal default spec, `prompt_override`, root manifest version and summary version all passed
  - `git diff --check`

## 2026-05-07 (current-facing docs final consistency close-out)

- Purpose: 收掉 generalized mainline 实施完成后遗留在 `task_plan.md` 中的两处状态漂移，并对 current-facing 文档做一次最终一致性 sweep，确认正式运行口径已经同步。
- Changes:
  - 更新 `task_plan.md`：
    - `Generalization Batch 3` 状态改为 `complete`
    - 图件主链接入批次单独明确为 `Generalization Batch 4`
    - `Keep AI figures as explicit optional side lane only` 改为已完成
    - `Generalization Batch 4` 状态改为 `complete`
    - `Current Phase` 收口为：
      - `Generalized mainline complete; current-facing docs synchronized`
  - 更新 `progress.md` / `findings.md`：
    - 记录 current-facing docs sweep 的正式结论
    - 明确 current truth 与历史快照的边界
- Notes:
  - 这次 sweep 只覆盖 current-facing 文档，不重写 `docs/releases/` 等历史快照资产。
  - close-out 结果是：当前运行口径、figure mainline、AI side-lane policy、review-state runtime、ordinary-system coverage/applicability 文档已经对齐。
  - Validation:
  - `rg` targeted sweep over current-facing docs
  - `git diff --check`

## 2026-05-08 (deterministic figure mainline old-renderer retirement)

- Purpose: 不再只把 `reference_library / template_input / instantiated_source` 当 sidecar 或合同层，而是把默认 builtin 生图主链真正切成“实例化真源 -> 正式 PNG”，彻底退出旧的 direct business renderer 默认路径。
- Changes:
  - `tools/core/figures/template_inputs.py`
    - 新增 `use_case` 的 `template_input` 构造
  - `tools/core/figures/template_instantiation.py`
    - 新增 `use_case -> .drawio` 的实例化能力
  - `tools/core/figures/renderers.py`
    - 新增统一 `render_reference_source_png(...)`
    - 新增：
      - `render_drawio_source_png(...)`
      - `render_dbdia_source_png(...)`
      - `render_plantuml_source_png(...)`
    - 新增轻量 `drawio -> svg -> png` 本地渲染路径
    - `reference-source` sidecar 要求现在显式包含 instantiated source 本体
  - `tools/core/figures/integration.py`
    - 新增 `reference-source` 的 hash/runtime 语义
  - `tools/core/figures/orchestrator.py`
    - builtin `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 4.6 / 5.1` 默认 renderer 改成 `reference-source`
    - `prepare-figures` 执行顺序改成：
      - 先生成 `reference_template_input`
      - 再生成 `reference_instantiated_source`
      - 再从 instantiated source 渲染最终 `png`
    - `use_case` 不再默认停留在 direct `use_case` PNG path；现在也进入 source-driven candidate mainline
  - `tools/core/selftest.py`
    - `3.1` 也纳入 reference-library/reference-source 合同断言
- Notes:
  - 这一步的目标不是删除所有旧 helper，而是让它们退出“默认正式主链”。
  - 真正的默认 deterministic mainline 现在应理解为：
    - `drawio` instantiated source -> `png`
    - `dbdia-er` instantiated source -> `png`
    - `PlantUML` instantiated source -> `png`
  - 旧的 `pillow / pillow-architecture / graphviz-dot / direct use_case` 不再应被视为正式 builtin 主链。
- Close-out:
  - `4.2` 也已切入 `reference-source`，不再保留旧 builtin `dbdia-er` renderer 标签作为默认主链执行标记
  - drawio instantiated-source 的默认执行路径已改成直接本地 rasterization，不再依赖旧的 `svg -> cairosvg` fallback 行为
  - 显式 `er_figure_specs` / `plantuml_figure_specs` 也已统一并入 `reference-source` 执行主链，不再保留 direct `dbdia-er` / direct `plantuml` 生图分支
  - active deterministic execution surface 现在只保留：
    - `reference-source`
    - `static-image`
  - 两个真实 GitHub 普通系统项目 (`dormitory`, `library`) 已在切换后重新通过：
    - `prepare-figures`
    - `release-preflight`
    - `release-build`
    - `release-verify`
  - full repo regression after the physical cleanup is green:
    - `python3 tools/cli.py selftest --out-root /tmp/workflow_bundle_selftest_reference_source_physical_cleanup3`

## 2026-05-08 (drawio active-template dynamic sizing slice)

- Purpose: 收掉“默认 `drawio` 主链虽然已经切到 reference-template/native-export，但内部尺寸和槽位仍然锁死”的问题，避免模块数、服务数或层级数一旦超过参考样例就被截断或比例明显失衡。
- Changes:
  - `tools/core/figures/template_inputs.py`
    - `system_architecture` 不再预先截断：
      - `user_layer_items`
      - `frontend_layer_items`
      - `backend_layer_items`
      - `data_support_layer_items`
    - `function_structure` 左右模块组保持完整 repeatable-block 输入
  - `tools/core/figures/template_instantiation.py`
    - 新增 active-template 动态布局辅助：
      - `_stack_box_height(...)`
      - `_function_structure_layout(...)`
      - `_system_architecture_layout(...)`
    - `reference template` 应用路径不再只改文字：
      - `function_structure`
      - `system_architecture`
      现在会同步调整：
      - `mxGraphModel.pageWidth/pageHeight`
      - 组中心 / 模块中心 / 图层分布区
      - 总线跨度 / 分支线终点
    - 当 repeatable block 数量超过参考模板原始槽位时：
      - 直接克隆额外 `mxCell`
      - 追加对应连线单元
      - 不再默默截断
  - `tools/core/selftest.py`
    - 修正 figure contract 断言缩进，使 `4.6/5.1` 等图件断言真正按每个图号生效
    - 补充：
      - `4.6` 中文字体栈保护
      - `5.1` 旧隐藏槽位标签清空保护
      - `4.1/5.1` template-input repeatable-block 容量不丢失保护
- Notes:
  - 这一步修的是 active reference-template mainline，不是 fallback 生成器。
  - 当前已经能确认：
    - 超量 `function_structure` 会扩展到 `a9/a10/u8/u9`
    - 超量 `system_architecture` 会扩展到 `role_dyn_* / front_dyn_* / svc_dyn_* / data_dyn_*`
  - 因此剩余问题已从“硬截断/硬锁死”收缩为“内容密度和文案长度带来的视觉比例优化”。

## 2026-05-08 (drawio retirement and AI figure mainline cutover)

- Purpose: 响应真实项目验收中对 drawio 家族稳定性与视觉一致性的否决，正式退出 drawio 家族的默认确定性生图主链，改为用提示词 + 参考图驱动的 AI 主链，并把这一决策收口到 runtime、workspace 文档和 planning/log。
- Changes:
  - `tools/core/figures/orchestrator.py`
    - 新增 `AI_REQUIRED_FIGURE_NUMBERS`：
      - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
    - `prepare-figures` 现在会在正式登记 `figure_map` 前强制检查上述图号是否已通过：
      - `ai_figure_specs`
      - `prepare-ai-figures`
      准备完成
    - 缺失时不再静默回退 drawio/native-export/reference-source，而是直接阻断并给出缺失图号与原因
    - builtin `drawio` 规格不再作为默认 `FigureSpec` 主链参与这六张图的 PNG 生成
  - `tools/core/figures/ai_image_generation.py`
    - 新增 drawio 家族 AI 主链默认 spec：
      - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
    - 这些默认 spec 现在自动补齐：
      - `enabled=true`
      - `override_builtin=true`
      - 默认 `intent`
      - 默认 `diagram_type`
      - 默认 `style_notes`
      - 默认 `reference_images`
    - 默认参考图直接指向 bundle 内的：
      - `毕设参考图/images/image_3.png`
      - `image_4.png`
      - `image_8.png`
      - `image_9.png`
    - 结果是：新 workspace 即使没有手写这六个 `ai_figure_specs`，只要 `image_generation.enabled=true`，也能按正式 AI 主链解析默认提示词与参考图
  - workflow docs / planning / findings / progress
    - 当前正式口径改为：
      - AI mainline：`3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
      - deterministic `dbdia-er`：`4.2`
      - deterministic `PlantUML`：`4.6`
    - AI 不再描述为 drawio 家族的“可选旁路”
- Notes:
  - 这次 cutover 的目标不是彻底删除 repo 内所有 drawio 参考资产或历史 helper，而是让 drawio 家族退出“默认正式发布链”。
  - 参考库、guide、prompt 和 reference image 仍然保留，因为它们现在转而服务 AI 主链的提示词约束和视觉冻结输入。
  - `4.2` 与 `4.6` 仍保留确定性链，原因是：
    - E-R 图当前更适合 DSL 约束
    - 时序图当前更适合 `PlantUML` 约束
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/orchestrator.py tools/core/figures/ai_image_generation.py`
  - `python3 tools/cli.py prepare-figures --config <workspace.json>`
    - 现在会在缺失 AI 主链图时明确失败，并提示先执行 `prepare-ai-figures`
  - `python3 tools/cli.py selftest`
    - summary: `/tmp/workflow_bundle_selftest_vtjtguse/selftest_summary.json`
    - `fixture_status=0`
    - `ordinary_system_coverage_status=0`
- Selftest sync:
  - ordinary-system fixture selftests seed offline AI placeholders before `prepare-figures` and then assert drawio-family figures resolve as `renderer=ai-image`
  - retained deterministic assertions for `4.2 / 4.6` run after `prepare-figures`, when `figure_map` is available
  - bundle fixture static-spec checks now expect `ai-image` when the spec is override-backed by the AI mainline
  - `prepare-ai-figures` is still checked as a non-final `figure_map` writer by comparing before/after state rather than assuming the figure has no existing AI entry

## 2026-05-08 (drawio executable chain cleanup after AI mainline cutover)

- Purpose: 在 drawio 家族已经正式切到 AI mainline 后，继续清掉仍可能让执行者误以为可以走 drawio native-export 的运行时残留与当前文档说明。
- Changes:
  - `tools/core/figures/renderers.py`
    - 删除 `drawio-desktop` 下载、自举、`.deb` 预置、native SVG/PNG export helper
    - 删除旧本地 drawio cells rasterization helper
    - `.drawio` `reference-source` 渲染现在直接报策略错误，要求改走：
      - `ai_figure_specs + prepare-ai-figures`
      - 或显式 `static_figure_specs`
  - `tools/core/figures/integration.py`
    - 删除 drawio runtime blocker wrapper
  - `tools/core/figures/orchestrator.py`
    - 不再注册 drawio runtime blocker
    - 遇到显式 `.drawio` `reference-source` 时只提示该执行链已退役
  - `.gitignore`
    - 新增 `vendor/drawio_desktop/`
  - current-facing docs
    - 移除 `WORKFLOW_DRAWIO_DESKTOP_DEB` / `vendor/drawio_desktop/runtime` bootstrap 指令
    - 图件回归说明改为保护 AI mainline、`dbdia-er` 和 `PlantUML`
- Notes:
  - `docs/drawio_workflow_reference/` 保留，因为它现在是 AI prompt / reference image / reference guide 输入，不再是本地 renderer runtime。
- Validation:
  - `python3 -m py_compile tools/core/figures/template_instantiation.py tools/core/figures/renderers.py tools/core/figures/integration.py tools/core/figures/orchestrator.py tools/core/runtime/workspace_checks_orchestrator.py`
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest`
    - summary: `/tmp/workflow_bundle_selftest_m1whk1pn/selftest_summary.json`
    - status: `0`
    - ordinary-system validated fixture count: `7`
  - `git diff --check`
  - missing-AI release-preflight regression now deletes the prepared AI PNG first, then verifies the blocker and the recovery path

## 2026-05-08 (function-structure branch geometry alignment)

- Purpose: 继续收掉 `5.1` 功能结构图里“线段看着不对”的问题，特别是左右横向分支总线过短、标题主连线与主总线不够同心的问题。
- Root cause:
  - active `function_structure` 布局虽然已经支持动态容量，但在可见模块数低于原模板容量时，仍直接按可见中心点收缩左右分支总线
  - 这样会让：
    - `e_admin_branch`
    - `e_user_branch`
    明显短于参考模板家族
  - 同时标题到总线的连接线虽然逻辑正确，但视觉中心感会偏弱
- Changes:
  - `tools/core/figures/template_instantiation.py`
    - `function_structure` 布局新增模板容量基准：
      - 左侧 `8`
      - 右侧 `7`
    - 左右分支跨度不再只随当前可见模块数内缩，而是保留 reference family 的基础分支宽度
    - 标题框位置改为围绕实际 branch center 定位
    - 重新显式设置：
      - `e_title_vertical`
      - `e_title_to_branch`
      - `e_title_branch`
      让标题主连线与总线保持同一中心
  - `tools/core/selftest.py`
    - 新增 `5.1` 几何断言：
      - 标题垂线与 title-to-branch 竖线必须同 X
      - `e_title_branch / e_admin_branch / e_user_branch` 必须保持正常左右跨度顺序
- Validation:
  - 强制删除 `5.1` 的 `figure_map` 缓存并重跑：
    - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
  - 新实例化几何已更新为：
    - `e_admin_branch: 132 -> 762`
    - `e_user_branch: 1012 -> 1552`
    - `e_title_to_branch.x == e_title_vertical.x == 864`

## 2026-05-08 (qwen-image-2.0 AI side-lane probe with reference PNG)

- Purpose: 在用户明确判断 deterministic 生图链“太差也不稳定”之后，先恢复 AI 生图旁路的可用性，并用 `qwen-image-2.0` 做一次“提示词 + 参考图”的真实技术图测试。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - OpenAI-image-compatible provider 现在支持两条路径：
      - `/v1/images/generations`：仅 prompt
      - `/v1/images/edits`：prompt + `reference_images`
    - 移除“`reference_images` 只能配 Gemini provider”的硬限制
    - 新增 multipart `image[]` 提交逻辑，用于把冻结参考图送入 OpenAI-image-compatible 编辑接口
- Probe setup:
  - real workspace:
    - `/tmp/workflow_bundle_acceptance_supermarket_workspace`
  - provider:
    - `zetatechs-openai-image`
  - model:
    - `qwen-image-2.0`
  - figure:
    - `5.1`
  - input mode:
    - prompt override
    - frozen reference PNG:
      - `docs/images/reference_guides_src/function_structure/campus_market_function_structure_exported.png`
- Validation:
  - command:
    - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json --fig 5.1 --force`
  - result:
    - `docs/images/generated_ai/fig5-1-ai.png`
    - `docs/images/generated_ai/prompt_manifest.json`
    - `word_output/ai_figure_prepare_summary.json`
  - model/provider path:
    - `qwen-image-2.0`
    - `zetatechs-openai-image`
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_inputs.py tools/core/figures/template_instantiation.py tools/core/selftest.py`
  - oversubscription probe on instantiated reference drawio:
    - `function_structure` expands beyond original `8 + 7` module slots
    - `system_architecture` expands beyond original layer item counts
  - real workspace rerender:
    - `python3 tools/cli.py prepare-figures --config <supermarket workspace>`
    - `python3 tools/cli.py release-verify --config <supermarket workspace>`

## 2026-05-07 (selective historical strategy-doc cleanup)

- Purpose: 不全量重写历史说明文档，但把最容易被误读成“当前正式口径”的历史策略文档收口，明确它们的角色边界。
- Changes:
  - 更新：
    - `docs/workflow_generalization_strategy/README.md`
    - `01-generalization-roadmap.md`
    - `06-current-workflow-figure-types.md`
    - `07-why-ai-override-is-not-a-stable-primary-path.md`
    - `08-figure-tooling-plan-by-diagram-type.md`
  - 统一补充“状态说明”或索引提示，明确区分：
    - 历史策略/诊断/选型形成过程
    - 当前 runtime truth / current-facing operational docs
- Notes:
  - 这一步不改写历史论证正文，只降低误读风险。
  - `docs/releases/` 等历史快照继续保持历史性质。
- Validation:
  - targeted `rg` sweep over strategy/current-facing docs
  - `git diff --check`

## 2026-05-07 (prepare local v0.8.0 release cut)

- Purpose: 把这轮 generalized mainline 改造、deterministic figure mainline 接线、review-state runtime 和 widened ordinary-system validation 收口为一个正式本地版本，避免后续继续迭代时丢失稳定切点。
- Changes:
  - 更新根层 `VERSION` 到 `0.8.0`。
  - 更新 `CHANGELOG.md`，新增 `0.8.0` minor release 记录。
  - 更新 `workflow/11-versioning-and-release.md` 的当前版本说明到 `0.8.0`。
  - 新增：
    - `docs/releases/v0.8.0.md`
  - 更新：
    - `docs/releases/README.md`
  - 顺手修正 `.gitignore` 中对 `docs/figure_tooling_playground/` 的错误绝对路径写法，改回相对路径。
- Notes:
  - 这次版本切点不是单纯维护性 patch，而是 generalized workflow mainline 的阶段性 minor release。
  - 本地临时 PNG 不纳入版本资产。
- Validation:
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py reference-library --summary`
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 5 explicit review-state runtime slice)

## 2026-05-07 (ordinary-system coverage summary surfaced in selftest CLI)

- Purpose: 把 widened ordinary-system generalized coverage 从“只能翻 `selftest_summary.json` 的机器可读摘要”提升成 workflow-facing 诊断输出，让维护者直接运行 `python3 tools/cli.py selftest` 就能看到当前普通系统覆盖面。
- Changes:
  - 更新 `tools/cli.py`：
    - `selftest` 命令现在在标准输出中追加：
      - `ordinary_system_coverage_status`
      - `ordinary_system_validated_fixture_count`
      - `ordinary_system_project_families`
      - `ordinary_system_module_families`
      - `ordinary_system_pending_edge_families`
  - 保持 `selftest_summary.json` 仍然是真正的完整 machine-readable artifact；CLI 这里只做高信号摘要展示。
- Notes:
  - 这一步不把 coverage summary 接进 `resume`，因为它属于 bundle 自检覆盖事实，不属于某个 workspace 的 runtime 状态。
  - 当前 ordinary-system widened coverage 仍以 `selftest_summary.json` 为完整真源，而 CLI 摘要只负责降低人工查看门槛。
- Validation:
  - `python3 tools/cli.py selftest --out-root /tmp/workflow_bundle_selftest_cli_summary_probe`
  - `git diff --check`

## 2026-05-07 (ordinary-system coverage quick summary CLI)

- Purpose: 继续降低 widened ordinary-system coverage 的查看成本，不要求维护者每次都跑完整 `selftest` 长链回归，才能知道当前普通系统覆盖到了哪些项目族和模块族。
- Changes:
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `ordinary_system_coverage_contract_summary()`
    - 用于直接返回 widened ordinary-system coverage 的只读合同摘要，不依赖一次完整 selftest 运行结果。
  - 更新 `tools/cli.py`：
    - `selftest` 新增：
      - `--summary`
    - 行为：
      - 直接打印 widened ordinary-system coverage 的只读摘要
      - 不运行完整 fixture/release 回归
  - 更新 `workflow/references/command-map.md` 与 `tools/README.md`：
    - 把 `python3 tools/cli.py selftest --summary` 升成正式工作流诊断入口
- Notes:
  - 当前 CLI 诊断层现在分成两级：
    - `selftest --summary`：快速只读 coverage 摘要
    - `selftest`：完整 bundle regression + ordinary-system coverage + artifact 输出
  - 这样 widened `general_system` 合同既有 machine-readable artifact，也有低成本人工诊断入口。
- Validation:
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest --out-root /tmp/workflow_bundle_selftest_cli_summary_probe2`
  - `git diff --check`

## 2026-05-07 (ordinary-system applicability note)

- Purpose: widened `general_system` 已经有 coverage matrix 和 CLI 摘要，但真实新项目接入时仍缺一层“人该怎么判断这个项目能不能直接套 ordinary-system generalized mainline”的说明，因此补一份 workflow-facing 适用范围与边界文档。
- Changes:
  - 新增：
    - `docs/workflow_generalization_strategy/14-ordinary-system-applicability-and-boundaries.md`
  - 文档内容明确：
    - 当前 widened `general_system` 最适合直接接入的普通系统项目族
    - 当前不宜盲目乐观套用的边界
    - 哪些真实项目信号应触发未来 ordinary-system variant 拆分
  - 更新：
    - `docs/workflow_generalization_strategy/README.md`
    - `workflow/README.md`
    - 把该文档挂入 generalized workflow 和 workflow-facing 入口索引
- Notes:
  - 这一步不引入新代码路径，重点是让 widened `general_system` 从“已验证”进一步变成“可判断、可接入、可识别边界”的正式合同说明。
  - 后续真实项目接入时，不应只看 fixture 数量，而应先看它属于 direct-fit 还是 near-boundary family。
- Validation:
  - `git diff --check`

## 2026-05-08 (second real GitHub ordinary-system acceptance and ordinary-system drift fixes)

- Purpose: 在第一个宿舍管理真实项目 acceptance 已经通过的基础上，再用第二个不同项目族的真实 GitHub 普通系统项目复验 generalized mainline，确认不是单项目偶然通过，并收掉第二次 acceptance 暴露出的普通系统漂移问题。
- Real project:
  - source repo: `xiejiahao-715/LibraryManagementSystem`
  - family: `library-management`
  - workspace: `/tmp/workflow_bundle_acceptance_library_workspace`
- Acceptance chain passed:
  - `intake`
  - `extract-code`
  - `extract`
  - `scaffold`
  - `literature --skip-research-sidecar`
  - `prepare-outline`
  - `prepare-writing`
  - one chapter lifecycle:
    - `start-chapter`
    - `finalize-chapter --status drafted`
    - `finalize-chapter --status polished`
    - `finalize-chapter --status reviewed`
  - `prepare-figures`
  - `release-preflight`
  - `release-build`
  - `release-verify`
- Changes:
  - tightened ordinary-system vs traceability domain heuristics:
    - `tools/core/extraction/assets.py`
    - `tools/core/extraction/code_evidence.py`
    - `tools/core/authoring/chapter_profile.py`

## 2026-05-08 (ordinary-system flowchart template differentiation)

- Purpose: 在 `drawio` 原生导出链已经切正之后，继续收口普通系统 `4.3 / 4.4 / 4.5` 三张流程图“看起来还是同一张图换文字”的问题，让 Chapter 4 三张流程图在 reference template 家族内形成不同语义骨架。
- Changes:
  - `tools/core/figures/template_inputs.py`
    - `flowchart` 的 `template_input` 现在输出：
      - `variant`
      - `slot_labels`
    - `variant` 明确区分：
      - `core`
      - `access`
      - `feedback`
    - `slot_labels` 允许按图号语义收不同槽位，而不是强制套一个 generic order-flow payload。
  - `tools/core/figures/template_instantiation.py`
    - `_apply_flowchart_template(...)` 现在真正读取 `variant / slot_labels`
    - `4.3`：
      - 保留 reference 的双判断 core-flow 结构
    - `4.4`：
      - 调整成“权限门禁 + 处理结果”双判断流
      - 第一判断的否分支直接进入失败/越权分支
    - `4.5`：
      - 调整成“查询/反馈”单判断流
      - 隐藏 reference 模板里的第一菱形与其分支边
    - `_hide_cell(...)` 现在会同步清空 `value`
      - 避免 native drawio export 仍漏出被隐藏模板节点的旧文字
- Notes:
  - 这一步不是再修 native export，而是修 reference template 的语义落槽策略。
  - 现在 `4.4` 和 `4.5` 的主要残差已经变成“真实项目业务语义与校园二手交易订单流程不相同”，而不是“模板仍在漏用旧槽位/旧文字”。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_inputs.py tools/core/figures/template_instantiation.py`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
  - refreshed comparison assets under:
    - `/tmp/workflow_bundle_acceptance_supermarket_workspace/docs/images/reference_comparison/`

## 2026-05-08 (ordinary-system use-case complex-template promotion)

- Purpose: 不再让普通系统 `3.1` 默认停留在 `use_case_user_basic` 的单 actor 五椭圆薄模板，而是按真实角色语义切到更接近 reference 资产库的复杂候选模板。
- Changes:
  - `tools/core/figures/orchestrator.py`
    - `3.1` 的默认 use-case reference 选型现在按 actor 语义切换：
      - 管理员场景优先 `use_case_admin_complex`
      - 非管理员场景优先 `use_case_user_complex`
  - `tools/core/figures/template_inputs.py`
    - `_build_use_case_input(...)` 不再丢掉复杂 payload 的辅助用例和关系
    - 新增普通系统辅助用例补全逻辑，能够产出：
      - auxiliary use cases
      - `include/extend` relation descriptors
  - `tools/core/figures/template_instantiation.py`
    - 复杂用例模板现在真正把：
      - 主用例椭圆
      - 辅助用例椭圆
      - dashed relation edges
      映射到 reference template 的真实节点/边 id
- Notes:
  - 这一步修的是 candidate use-case template underfitting，不是 drawio native export。
  - 当前 `3.1` 的 remaining difference 已主要变成“项目业务内容不同”，而不是“模板仍停留在 basic 五椭圆布局”。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_inputs.py tools/core/figures/template_instantiation.py tools/core/figures/orchestrator.py`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
  - refreshed comparison asset:
    - `/tmp/workflow_bundle_acceptance_supermarket_workspace/docs/images/reference_comparison/3.1-complex-admin-reference-vs-generated.png`
  - added safe scaffold stub refresh behavior:
    - if a chapter file is still an untouched scaffold-generated stub and its queue status is still `pending` or `prepared`, rerunning `scaffold` may regenerate it from the current contract
    - landed in:
      - `tools/core/scaffold.py`
      - `tools/cli.py` (`refreshed_chapters` output)
      - `tools/core/selftest.py` (refreshable-stub regression hook)
- Notes:
  - This second acceptance proved the generalized ordinary-system mainline is no longer only “fixture-safe” or “single-project safe”.
  - The external literature sidecar is still the main practical caveat; the deterministic acceptance path remains `literature --skip-research-sidecar`.
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/extraction/assets.py tools/core/extraction/code_evidence.py tools/core/authoring/chapter_profile.py tools/core/scaffold.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest --summary`
  - real-project acceptance workspace:
    - `/tmp/workflow_bundle_acceptance_library_workspace`
  - final acceptance artifacts:
    - `/tmp/workflow_bundle_acceptance_library_workspace/word_output/spring-boot-vue.docx`
    - `/tmp/workflow_bundle_acceptance_library_workspace/word_output/release_summary.json`
    - `/tmp/workflow_bundle_acceptance_library_workspace/word_output/release_runs/release_summary_20260508T100520_0800.json`

## 2026-05-07 (generalization batch 5 explicit review-state runtime slice)

- Purpose: 开始第 5 批，把“人工确认点”从文档约定升级成 runtime 可见的正式状态，不再让 `resume` 和新对话执行者只能靠 `chapter_queue` / 文档提示去猜是否该停下人审。
- Changes:
  - 新增 `tools/core/runtime/review_state.py`：
    - 定义 `review_state.json` 读写与规范化逻辑
    - 当前支持：
      - `intake_pending_review`
      - `project_profile_pending_review`
      - `outline_pending_review`
      - `chapter_review_required`
      - `figure_review_required`
      - `final_delivery_pending_review`
  - 更新 `tools/core/shared/project_common.py`：
    - `workflow_state_paths(...)` 新增：
      - `review_state_json -> docs/workflow/review_state.json`
  - 更新 `tools/core/runtime_state.py` / `workspace_snapshot.py` / `phase_classification.py` / `resume_lines.py` / `handoff_render.py`：
    - `workspace_snapshot` 正式暴露 `review_state`
    - `resume` 文本与 `resume --json` 都能看到 pending review 类型
    - handoff 文档新增 Pending Review 区块
    - phase classification 在 review pending 时优先停到 review gate，而不是继续给出写章/release 下一步
  - 更新 `tools/cli.py`：
    - 新增：
      - `python3 tools/cli.py review-state set --type ... --reason ...`
      - `python3 tools/cli.py review-state clear --notes ...`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 新增 review-state 回归：
      - set `outline_pending_review`
      - `resume --json` 进入 `outline-review`
      - clear review state 后恢复非 pending 状态
- Validation:
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 5 first auto-review hook slice)

- Purpose: 在 review-state runtime 真源已经落地后，把最自然的几条 workflow 主链命令接到自动 review gate 上，让人工确认点不再只能靠手动 `review-state set` 才出现。
- Changes:
  - 更新 `tools/core/runtime_state.py`：
    - 新增：
      - `read_review_state(...)`
      - `maybe_request_review_state(...)`
    - 语义：
      - 若当前已有 pending review，则保留，不覆盖
      - 若当前无 pending review，则按调用命令自动挂上新的 review gate
  - 更新 `tools/cli.py`：
    - `scaffold` 结束后自动请求：
      - `project_profile_pending_review`
    - `prepare-outline` 结束后自动请求：
      - `outline_pending_review`
    - `prepare-writing` 结束后自动请求：
      - `outline_pending_review`
    - `release-verify` 成功后自动请求：
      - `final_delivery_pending_review`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 新增自动 review hook 回归：
      - `prepare-outline` 后自动出现 `outline_pending_review`
      - `prepare-writing` 后自动出现 `outline_pending_review`
- Validation:
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 5 figure/chapter review hook slice)

- Purpose: 把第 5 批从“大纲/画像/终稿 review gate”继续推进到最常用的两个人审点：
  - `prepare-figures`
  - `finalize-chapter --status polished`
- Changes:
  - 更新 `tools/cli.py`：
    - `prepare-figures` 结束后自动请求：
      - `figure_review_required`
    - `finalize-chapter --status polished` 后自动请求：
      - `chapter_review_required`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 新增自动 review hook 回归：
      - `prepare-figures` 后自动出现 `figure_review_required`
      - `finalize-chapter --status polished` 后自动出现 `chapter_review_required`
- Validation:
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 first neutral-system chapter-contract slice)

- Purpose: 开始第 3 批泛化，把 `project_profile -> scaffold -> thesis_outline` 这一条主骨架从“普通项目默认长成区块链章节结构”改成“只有检测到链能力时才默认展开链章节块”。
- Changes:
  - 更新 `tools/core/authoring/chapter_profile.py`：
    - `derive_domain_profile(...)` 在无特定领域且无链能力时，改为返回 `general_system`，不再默认回落到 `generic_blockchain`。
    - generic module detection 维持普通系统模块为默认，并仅在 `project_capabilities.blockchain=true` 时追加链上协同模块。
    - Chapter 2 / 4 / 5 的 generic 章节合同改为区分：
      - ordinary system path：平台/运行环境/安全与运行保障
      - blockchain-enabled path：保留区块链与合约/链码设计
    - 为 `general_system` 单独补齐了更中性的流程图、设计表和测试表命名。
  - 更新 `tools/core/scaffold.py`：
    - `00-摘要.md` 与 `00-Abstract.md` 占位关键词改为按链能力条件分支，普通项目不再默认出现 `区块链 / blockchain`。
    - literature plan 默认检索词改为普通系统项目可接受的系统设计/架构/测试方向词。
  - 更新 `tools/core/authoring/literature.py`：
    - literature query generation 改为按 `project_capabilities.blockchain` 决定是否走链方向检索词。
    - 普通项目不再默认生成 `Fabric/FISCO blockchain` 检索词。
    - Chapter 1 Section 1.1 的 generic prompt 改成更中性的系统问题导向。
  - 更新 `tools/core/authoring/outline_preparer.py`：
    - `thesis_outline` 元数据新增 `project_capabilities`，markdown 展示新增 `blockchain_enabled`。
  - 更新 `tools/core/extraction/pack_emission.py`：
    - `material_pack` 元数据新增 `project_capabilities`，供后续 authoring/scaffold 直接消费。
  - 更新 `tools/core/shared/project_common.py`：
    - `PROJECT_PROFILE_SCHEMA_VERSION` 从 `16` 升到 `17`，触发既有 profile 正常刷新。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/authoring/chapter_profile.py tools/core/authoring/outline_preparer.py tools/core/authoring/literature.py tools/core/scaffold.py tools/core/extraction/pack_emission.py tools/core/shared/project_common.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 second neutral-system extract-scaffold alignment slice)

- Purpose: 继续第 3 批泛化，把普通系统项目在 `scaffold -> extract assets -> Chapter 6 testing contract` 之间剩余的链中心漂移和命名不一致收口，避免已经泛化的章节合同继续被旧的资产命名和文献计划逻辑拉回区块链语义。
- Changes:
  - 更新 `tools/core/scaffold.py`：
    - literature plan 渲染不再单靠 `chain_platform` 推断是否走区块链检索词。
    - 改为由 `material_pack.metadata.project_capabilities.blockchain` 显式决定是否启用链方向文献计划。
  - 更新 `tools/core/extraction/asset_pipeline.py`：
    - 将 `domain_key` 与 `blockchain_enabled` 显式传入图资产和测试资产生成层，减少重复局部猜测。
  - 更新 `tools/core/extraction/assets.py`：
    - `_detect_domain_key(...)` 在无特定领域且无链能力时改为回落到 `general_system`，不再默认 `generic_blockchain`。
    - 普通系统 Chapter 6 测试表命名改为对齐 neutral-system 合同：
      - `identity-test-table`
      - `core-test-table`
      - `security-test-table`
      - `core-flow-test-table`
      - `nonfunctional-test-table`
    - 普通系统测试环境与服务器软件配置表不再默认强制产出区块链平台和链交互组件行。
    - `core-flow-test-table` 的 section candidate 现在会按普通系统 vs 领域化项目的章节层级分别落到 `6.2.4` 或 `6.2.6`。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/scaffold.py tools/core/extraction/asset_pipeline.py tools/core/extraction/assets.py tools/core/extract.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 2 formal ordinary-system validation close-out)

- Purpose: 正式收掉第 2 批“普通 Web/管理系统路径仍缺显式验证”的残留项，把 intake/extract 去链偏结果从“逻辑判断成立”升级为“可执行 selftest 回归成立”。
- Changes:
  - 新增 `workflow/fixtures/general_system_demo/`：
    - 作为最小普通信息系统 fixture，包含：
      - `frontend/` Vue 页面
      - `backend/` Spring Boot 控制器与启动类
      - `sql/init.sql`
      - `docs/requirements.md`
      - `docs/design.md`
      - `scripts/start.sh`
    - 明确不包含区块链源码/合约材料。
  - 更新 `tools/core/selftest.py`：
    - 新增 `GENERAL_SYSTEM_FIXTURE_PROJECT_ROOT`
    - 新增 `general_system_fixture` 阶段，直接走官方：
      - `python3 tools/cli.py smoke-intake --project-root workflow/fixtures/general_system_demo ...`
    - 阶段校验项包括：
      - `project_capabilities.blockchain = false`
      - `missing_inputs` 不包含 `contracts` / `chaincode`
      - `material_pack.sections` 不包含 `blockchain_design`
      - `project_profile.metadata.domain_key = general_system`
      - 普通系统 Chapter 4 标题不含 `区块链 / 链码 / 合约`
      - 文献计划不含 `blockchain / fabric / fisco`
      - neutral-system Chapter 6 测试表命名存在
  - 更新 `tools/core/extraction/pack_tail.py`：
    - `build_material_pack(...)` 与 `render_material_pack_md(...)` 不再无条件遍历固定 `MATERIAL_SECTION_ORDER`
    - 当 `project_capabilities.blockchain = false` 时，正式去掉 `blockchain_design` 段的默认排序/渲染
    - 修掉了普通系统仍会保留空 `blockchain_design` section 的最后一个 Batch 2 残留问题
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py tools/core/extraction/pack_tail.py tools/core/extract.py tools/cli.py`
  - `python3 tools/cli.py smoke-intake --project-root workflow/fixtures/general_system_demo --title "Workflow Bundle General System Fixture Debug" --out /tmp/workflow_bundle_general_system_debug2 --chain auto --min-refs 1 --max-refs 1 --skip-research-sidecar`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 third neutral-system role and code-evidence slice)

- Purpose: 继续第 3 批泛化，把普通系统项目在 `project_profile.roles -> core_modules -> code_evidence_pack` 这一层剩余的“过于抽象 / 仍会回到 blockchain 语义”的问题收口，确保普通 Web/管理系统能稳定长出更真实的角色、模块和第 5 章代码证据分组。
- Changes:
  - 更新 `tools/core/authoring/chapter_profile.py`：
    - `derive_roles(...)` 新增普通系统常见角色识别：
      - `管理员 / 教师 / 学生 / 操作员 / 审核员 / 审计员`
      - 以及对应英文 token
    - `general_system` 模块模板从过于抽象的三块，细化成更贴近普通系统项目的 neutral family：
      - `用户与身份管理`
      - `核心业务与主数据管理`
      - `权限控制与审计保障`
    - 对应 `patterns / subfunctions / sections` 同步扩展到 `asset/order/book/product/status/search/feedback` 等普通系统词汇。
  - 更新 `tools/core/extraction/code_evidence.py`：
    - `_detect_domain_key(...)` 默认回落从 `generic_blockchain` 改成 `general_system`
    - neutral-system `module_specs` 的 backend/frontend 关键词与 preferred paths 扩展为普通 Web/info-system 友好版本
    - 保证第 5 章代码证据分组能更稳定落到：
      - `identity`
      - `core`
      - `security`
  - 更新 `tools/core/extraction/specs.py`：
    - `ROLE_PATTERNS`、`ROLE_ALIAS_GROUPS`、`ROLE_DOMAIN_ORDERS` 新增普通系统角色支持
    - 为 `general_system` 增加正式角色顺序定义
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 新增断言：
      - `project_profile.roles` 必须保留 `管理员 / 教师 / 学生`
      - `code_evidence_pack.metadata.domain_key = general_system`
      - `code_evidence_pack.modules` 必须包含 `identity / core / security`
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/extraction/specs.py tools/core/authoring/chapter_profile.py tools/core/extraction/code_evidence.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (generalization batch 3/4 builtin ordinary-system figure-name de-bias)

- Purpose: 先清 `prepare-figures` 里普通系统仍会默认长出 `batch-flow / record-flow / trace-flow` 这类溯源导向文件名的问题，把 ordinary-system builtin figure naming 从 traceability 旧默认中切出来。
- Changes:
  - 更新 `tools/core/figures/orchestrator.py`：
    - `_build_specs(...)` 现在读取 `project_profile.metadata.domain_key`
    - `traceability` 保留 legacy builtin flow specs：
      - `fig4-3-batch-flow.png`
      - `fig4-4-record-flow.png`
      - `fig4-5-trace-flow.png`
    - 普通系统 / generic 路径改为 neutral builtin flow specs：
      - `fig4-3-core-flow.png`
      - `fig4-4-access-flow.png`
      - `fig4-5-feedback-flow.png`
  - 更新 `tools/core/figures/renderers.py`：
    - 新增普通系统 builtin flowchart builders：
      - `build_general_system_core_flow_dot()`
      - `build_general_system_access_flow_dot()`
      - `build_general_system_feedback_flow_dot()`
  - 更新 `tools/core/figures/payloads.py`：
    - `_infer_domain_key(...)` 的默认回落从 `generic_blockchain` 改成 `general_system`
    - 避免 figure payload 侧再次把普通系统 silently 拉回旧默认域
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/payloads.py tools/core/figures/renderers.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - ordinary-system fixture `figure_map` 验证：
    - `4.3 -> docs/images/generated/fig4-3-core-flow.png`
    - `4.4 -> docs/images/generated/fig4-4-access-flow.png`
    - `4.5 -> docs/images/generated/fig4-5-feedback-flow.png`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 fourth ordinary-system module-contract slice)

- Purpose: 继续打磨第 3 批剩余的 ordinary-system 泛化深度，把 `general_system` 从“只有 `identity/core/security` 的薄弱回退”提升成更稳定的普通信息系统五模块合同，并同步收口第 5/6 章结构、测试资产和代码证据分组。
- Changes:
  - 更新 `tools/core/authoring/chapter_profile.py`：
    - 新增通用 helper：
      - `_generic_module_test_kind(...)`
      - `_generic_module_test_title(...)`
      - `_generic_function_test_section_title(...)`
      - `_generic_core_flow_summary_section(...)`
    - `general_system` 模块模板从三族扩成五族：
      - `identity` -> 用户与身份管理
      - `service` -> 核心业务处理
      - `content` -> 信息发布与主数据管理
      - `query` -> 查询统计与结果反馈
      - `security` -> 权限控制与审计保障
    - `general_system` 关键流程标题改成更贴近普通系统：
      - 核心业务处理流程
      - 信息发布与状态维护流程
      - 查询统计与结果反馈流程
    - `general_system` Chapter 6 所需测试表改成五族功能测试表 + 核心流程汇总 + 非功能测试：
      - `identity-test-table`
      - `service-test-table`
      - `content-test-table`
      - `query-test-table`
      - `security-test-table`
      - `core-flow-test-table`
      - `nonfunctional-test-table`
    - `6.2` 子章节和核心流程汇总位置改为跟随动态模块数，五族普通系统默认落到 `6.2.6`
    - 当普通系统只命中少量关键词时，模块检测现在会优先保留命中的族，同时补齐剩余 ordinary-system family，避免 chapter contract 再次退化成过薄结构。
  - 更新 `tools/core/extraction/code_evidence.py`：
    - neutral-system `module_specs` 同步扩成五族：
      - `identity / service / content / query / security`
    - backend/frontend 关键词和 preferred paths 一起对齐新的 ordinary-system family。
  - 更新 `tools/core/extraction/assets.py`：
    - 新增 `_generic_module_test_specs()` 统一普通系统 Chapter 6 功能测试表定义
    - ordinary-system fallback 测试结果摘要从两项扩成四项：
      - 核心业务链路
      - 信息发布与状态维护
      - 查询统计与结果反馈
      - 权限与界面边界
    - ordinary-system fallback `module_test_assets` 改成五族测试表，而不是旧的三表 fallback
    - ordinary-system `core-flow-test-table` 汇总位置同步落到 `6.2.6`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在要求：
      - `code_evidence_pack.modules` 包含 `identity/service/content/query/security`
      - Chapter 6 测试表资产包含同一组五族 table contract
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/authoring/chapter_profile.py tools/core/extraction/assets.py tools/core/extraction/code_evidence.py tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_ha_i_9na/selftest_summary.json`
    - `fixture_status=0`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 second ordinary-system fixture validation)

- Purpose: 不只依赖原来的校园资产管理 ordinary-system fixture，再拿一个不同项目族做 generalized smoke/selftest，验证新的五族 `general_system` 合同不是只对一个窄例子成立。
- Changes:
  - 新增第二个普通系统 fixture：
    - `workflow/fixtures/general_library_demo/`
    - 最小项目族定位：
      - 图书管理系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 图书目录/库存维护
      - 借阅与归还业务处理
      - 查询、统计与结果反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_LIBRARY_FIXTURE_PROJECT_ROOT`
      - `_run_general_library_fixture_stage(...)`
      - `_run_generic_general_system_fixture_stage(...)`
    - 将原来的 ordinary-system fixture 断言抽成可复用 helper，让：
      - `general_system_fixture`
      - `general_library_fixture`
      两者共享同一套 generalized ordinary-system 回归合同
    - 共享验证内容包括：
      - `project_capabilities.blockchain = false`
      - 无 `contracts/chaincode` missing inputs
      - `material_pack` 不含 `blockchain_design`
      - `project_profile.metadata.domain_key = general_system`
      - ordinary-system 角色识别保留
      - `code_evidence_pack.modules` 包含：
        - `identity`
        - `service`
        - `content`
        - `query`
        - `security`
      - Chapter 6 测试资产包含五族 ordinary-system test table contract
    - 修复一个真实 artifact 真源问题：
      - `run_selftest()` 之前只在 post-suite fixture 失败时才重写 `selftest_summary.json`
      - 现在无论成功或失败，都会在追加：
        - `general_system_fixture`
        - `general_library_fixture`
        后重新写 summary
      - 保证最终 summary artifact 不再丢失这两个 ordinary-system fixture stage
    - 同时将 ordinary-system fixture 的 log 目录改成按 stage 名分开：
      - `logs/general-system-fixture/`
      - `logs/general-library-fixture/`
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_ovbzh0do/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 third ordinary-system fixture validation)

- Purpose: 继续往外扩第三类普通系统项目族，用报修/工单系统验证 widened five-family `general_system` contract 不只是对资产管理和图书管理这种目录/借阅类系统成立。
- Changes:
  - 新增第三个普通系统 fixture：
    - `workflow/fixtures/general_repair_demo/`
    - 最小项目族定位：
      - 报修/工单系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 报修分类与通知发布
      - 工单提交、派单与状态流转
      - 进度查询与结果反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_REPAIR_FIXTURE_PROJECT_ROOT`
      - `_run_general_repair_fixture_stage(...)`
    - `run_selftest()` 现在正式回归 3 个 ordinary-system fixture：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
    - 第三个 fixture 继续复用同一个 generalized ordinary-system regression helper，不新增分叉断言逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest__m1nszkw/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
    - `general_repair_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 fourth ordinary-system fixture validation)

- Purpose: 继续扩第四类普通系统项目族，用预约/订座系统验证 widened five-family `general_system` contract 不只是对资产、图书和工单这类对象流转型项目成立，也能覆盖带有时段/审批/取消流程的普通系统。
- Changes:
  - 新增第四个普通系统 fixture：
    - `workflow/fixtures/general_reservation_demo/`
    - 最小项目族定位：
      - 预约/订座系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 场地与时段发布
      - 预约提交、审批与取消
      - 日程查询与结果反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_RESERVATION_FIXTURE_PROJECT_ROOT`
      - `_run_general_reservation_fixture_stage(...)`
    - `run_selftest()` 现在正式回归 4 个 ordinary-system fixture：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
      - `general_reservation_fixture`
    - 第四个 fixture 继续复用同一个 generalized ordinary-system regression helper，不新增分叉断言逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_u7frbzh4/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
    - `general_repair_fixture.status=0`
    - `general_reservation_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 fifth ordinary-system fixture validation)

- Purpose: 继续扩大普通系统项目族覆盖，验证 widened five-family `general_system` contract 在宿舍/物业管理类系统上是否仍然稳定。
- Changes:
  - 新增第五个普通系统 fixture：
    - `workflow/fixtures/general_dormitory_demo/`
    - 最小项目族定位：
      - 宿舍/物业管理系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 楼栋/房间主数据维护
      - 住宿申请与审批
      - 报修派单、完成与投诉反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_DORMITORY_FIXTURE_PROJECT_ROOT`
      - `_run_general_dormitory_fixture_stage(...)`
    - `run_selftest()` 现在正式回归 5 个 ordinary-system fixture：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
      - `general_reservation_fixture`
      - `general_dormitory_fixture`
    - 第五个 fixture 继续复用同一个 generalized ordinary-system regression helper，不新增分叉断言逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_nj63wcwc/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
    - `general_repair_fixture.status=0`
    - `general_reservation_fixture.status=0`
    - `general_dormitory_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 sixth ordinary-system fixture validation)

- Purpose: 继续扩大普通系统项目族覆盖，验证 widened five-family `general_system` contract 在 analytics-first / dashboard-backoffice 类系统上是否仍然稳定。
- Changes:
  - 新增第六个普通系统 fixture：
    - `workflow/fixtures/general_dashboard_demo/`
    - 最小项目族定位：
      - 报表/看板型后台系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 指标/组件维护与看板发布
      - 预警规则处理
      - 报表查询导出与结果反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_DASHBOARD_FIXTURE_PROJECT_ROOT`
      - `_run_general_dashboard_fixture_stage(...)`
    - `run_selftest()` 现在正式回归 6 个 ordinary-system fixture：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
      - `general_reservation_fixture`
      - `general_dormitory_fixture`
      - `general_dashboard_fixture`
    - 第六个 fixture 继续复用同一个 generalized ordinary-system regression helper，不新增分叉断言逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_at8yi8u6/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
    - `general_repair_fixture.status=0`
    - `general_reservation_fixture.status=0`
    - `general_dormitory_fixture.status=0`
    - `general_dashboard_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 3 seventh ordinary-system fixture validation)

- Purpose: 继续扩大普通系统项目族覆盖，验证 widened five-family `general_system` contract 在强审批流/申请流类系统上是否仍然稳定。
- Changes:
  - 新增第七个普通系统 fixture：
    - `workflow/fixtures/general_approval_demo/`
    - 最小项目族定位：
      - 审批流/申请流系统
      - Vue 前端
      - Spring Boot 后端
      - MySQL 数据库
      - 无区块链模块
    - 真实业务关键词覆盖：
      - 登录与角色校验
      - 模板/审批节点维护
      - 申请提交、审批、驳回与重提
      - 进度查询与结果反馈
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_APPROVAL_FIXTURE_PROJECT_ROOT`
      - `_run_general_approval_fixture_stage(...)`
    - `run_selftest()` 现在正式回归 7 个 ordinary-system fixture：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
      - `general_reservation_fixture`
      - `general_dormitory_fixture`
      - `general_dashboard_fixture`
      - `general_approval_fixture`
    - 第七个 fixture 继续复用同一个 generalized ordinary-system regression helper，不新增分叉断言逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_o8i9so9n/selftest_summary.json`
    - `fixture_status=0`
    - `general_system_fixture.status=0`
    - `general_library_fixture.status=0`
    - `general_repair_fixture.status=0`
    - `general_reservation_fixture.status=0`
    - `general_dormitory_fixture.status=0`
    - `general_dashboard_fixture.status=0`
    - `general_approval_fixture.status=0`
  - `git diff --check`

## 2026-05-07 (ordinary-system coverage-matrix close-out)

- Purpose: 停止继续机械增加普通系统 fixture 数量，把 widened `general_system` 合同当前已经覆盖到的项目族正式收成一份人读文档和一份机器可读摘要，方便后续判断边界，而不是继续靠长日志回忆。
- Changes:
  - 更新 `tools/core/selftest.py`：
    - 新增：
      - `GENERAL_SYSTEM_MODULE_FAMILIES`
      - `GENERAL_SYSTEM_TEST_TABLE_FAMILIES`
      - `GENERAL_SYSTEM_FIXTURE_COVERAGE`
      - `_ordinary_system_coverage_summary(...)`
    - `run_selftest()` 现在会在最终 `selftest_summary.json` 中写入：
      - `ordinary_system_coverage_summary`
    - 该摘要当前包含：
      - 已验证 fixture 数量
      - 已覆盖项目族
      - widened `general_system` 的稳定模块族
      - widened Chapter 6 测试表合同
      - 仍待关注的长尾普通系统边界
  - 新增文档：
    - `docs/workflow_generalization_strategy/13-ordinary-system-validation-coverage-matrix.md`
    - 将 7 个普通系统 fixture 的项目族、覆盖点和当前结论收成正式矩阵
  - 更新：
    - `docs/workflow_generalization_strategy/README.md`
    - `docs/workflow_generalization_strategy/01-generalization-roadmap.md`
    - 将覆盖矩阵纳入当前 generalized ordinary-system contract 的正式索引与阶段结论
- Validation:
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (ordinary-system selftest summary artifact checkpoint fix)

- Purpose: 修复一个在 ordinary-system 长链回归里暴露出来的真实 artifact 问题：`run_selftest()` 虽然在内存里已经追加了 7 个普通系统 fixture 结果和 `ordinary_system_coverage_summary`，但最终 `selftest_summary.json` 在长时间运行场景下可能仍过于接近 base suite 结构，不利于后续机器消费和回归判定。
- Changes:
  - 更新 `tools/core/selftest.py`：
    - 新增 `_write_selftest_summary_checkpoint(...)`
    - `run_selftest()` 在每个 ordinary-system fixture stage 完成后都会 checkpoint 一次 `selftest_summary.json`
    - checkpoint 会在已有普通系统 stage 时同步刷新：
      - `ordinary_system_coverage_summary`
  - 结果：
    - 即使 ordinary-system 长链回归耗时较长，中间与最终 artifact 也不再只保留 base suite 结构
    - `selftest_summary.json` 现在会显式保留：
      - `general_system_fixture`
      - `general_library_fixture`
      - `general_repair_fixture`
      - `general_reservation_fixture`
      - `general_dormitory_fixture`
      - `general_dashboard_fixture`
      - `general_approval_fixture`
      - `ordinary_system_coverage_summary`
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_orchestrator.py`
  - `python3 tools/cli.py selftest --out-root /tmp/workflow_bundle_selftest_final_verify3`
    - `/tmp/workflow_bundle_selftest_final_verify3/selftest_summary.json`
    - `has_general_system=true`
    - `has_coverage=true`
    - `coverage_count=7`
  - `git diff --check`

## 2026-05-05 (phase24 post-close-out bundle version path fix)

- Purpose: 修复 Phase 24 包迁移后 `python3 tools/cli.py version` 仍读取错误 `VERSION` 路径的问题，恢复官方版本入口对根层 `VERSION` 的正确解析。
- Changes:
  - 更新 `tools/core/shared/bundle_version.py`，将 `PRIMARY_WORKFLOW_ROOT` 的深度判断从 `parents[2]` 修正为 `parents[3]`，匹配当前 `tools/core/shared/` 包路径。
  - 修复后，`bundle_version_info()` 不再错误回退到不存在的 `tools/VERSION`，而是重新指向仓库根层 `VERSION`。
- Validation:
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (repo-orientation current-state doc sync)

- Purpose: 清理 `docs/repo_orientation/` 中仍把已退役根层 helper 文件当作当前维护现状来描述的段落，让维护优先级、入口路由和结构蓝图重新对齐本地 live `tools/core` 布局。
- Changes:
  - 更新 `docs/repo_orientation/02-entrypoints-and-command-routing.md`，将发布/验证排障入口切到当前 live 路径，避免继续把 `docx_*.py` 和 `tools/core/verify_citation_links.py` 作为唯一当前实现面来描述。
  - 更新 `docs/repo_orientation/03-maintenance-priorities.md`，把 P0/P2 优先文件与最小验证集改为当前存在的 `core.docx.*`、`core.figures.*`、`core.validation.citation_links` 与 `tools/verify_citation_links.py` 路径。
  - 更新 `docs/repo_orientation/04-template-vs-legacy-audit.md`，将 chapter-profile、code-evidence、packet、document-format-profile、page-screenshot 相关描述改成当前 package 路径，并保留历史 helper 名称仅作为审计证据标签。
  - 更新 `docs/repo_orientation/05-structure-reorganization-blueprint.md`，去掉已经退役的根层 helper family 作为“当前平铺现状”的表达，改为记录当前 surviving 包结构和仍具意义的目标映射。
  - 同步 `task_plan.md`、`progress.md`、`findings.md`，记录这次 current-state doc convergence。
- Validation:
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`
  - `python3 -m py_compile tools/cli.py tools/core/*.py tools/core/*/*.py`

## 2026-05-05 (blueprint wording cleanup plus workspace_checks execution split)

- Purpose: 在不改变 `check-workspace` 命令合同的前提下，先把 structure blueprint 对“历史迁移标签 vs 当前现状”的叙事收口，再对 `workspace_checks.py` 做下一轮 bounded split，抽离剩余的 report-input gathering / execution layer。
- Changes:
  - 更新 `docs/repo_orientation/05-structure-reorganization-blueprint.md`，明确 `extract_*` / `figure_assets_*` / `writing_*` / `docx_*` 这类名称在当前文件中只是历史迁移 family labels，而不是对当前根层文件存在性的声明。
  - 新增 `tools/core/runtime/workspace_checks_execution.py`，承接：
    - workspace-context loading for `run_workspace_check(...)`
    - writing-path resolution
    - runtime helper invocation
    - review-warning summary loading
    - final report-input assembly
  - 更新 `tools/core/workspace_checks.py`，让 `run_workspace_check(...)` 收口为更薄的 façade / call-through surface。
  - 同步 `docs/repo_orientation/01-architecture-map.md`、`task_plan.md`、`progress.md`、`findings.md`，记录新的 `workspace_checks` helper boundary 与下一步维护重心。
- Validation:
  - `python3 -m py_compile tools/cli.py tools/core/*.py tools/core/*/*.py`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-05 (prepare local v0.7.2 release cut)

- Purpose: 把 blueprint wording cleanup 与 `workspace_checks.py` execution-layer split 收口为本地 `v0.7.2` patch release，统一版本面与当前阶段状态。
- Changes:
  - 更新根层 `VERSION` 到 `0.7.2`。
  - 更新 `CHANGELOG.md`，记录 `v0.7.2` 的 patch release 摘要与验证项。
  - 更新 `workflow/11-versioning-and-release.md` 的当前版本示例到 `0.7.2`。
  - 更新 `progress.md` 当前阶段状态到 `Phase 25 complete`。
- Validation:
  - `python3 tools/cli.py version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing literature/reference cluster)

- Purpose: 在不改入口层和 writing-stage 输出合同的前提下，开始对 `tools/core/writing.py` 做第一刀 bounded split，先抽离边界最清楚的 literature/reference helper cluster。
- Changes:
  - 新增 `tools/core/authoring/literature.py`，承接以下 live implementation：
    - theme extraction
    - literature query generation
    - Chapter 1 section 1.1 prompt helper
    - Crossref fetch / HTML cleanup / dedupe
    - literature-pack markdown rendering
    - reference text rendering
    - reference-registry building
    - `run_literature(...)`
  - 更新 `tools/core/writing.py`，将上述逻辑收口为本地 wrapper / call-through surface。
  - 保持 `tools/cli.py literature`、`literature_pack.json`、`literature_pack.md`、`reference_registry.json` 与 research-sidecar 联动合同不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/literature.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter-asset contract cluster)

- Purpose: 继续对 `tools/core/writing.py` 做 bounded split，在不碰 chapter orchestration 壳的前提下，先抽离章节资产选择与合同解析这一簇。
- Changes:
  - 新增 `tools/core/authoring/assets.py`，承接以下 live implementation：
    - material asset flattening
    - asset requirement matching
    - section-prefix scoring / ranking
    - placeholder asset generation
    - literal output marker decisions
    - `resolve_chapter_assets(...)`
  - 更新 `tools/core/writing.py`，将 `_packet_slug(...)`、`_flatten_material_assets(...)`、`_asset_matches_requirement(...)`、`_section_number_prefix(...)`、`_asset_section_match_score(...)`、`_asset_selection_sort_key(...)`、`_pick_ranked_asset(...)`、`_placeholder_asset(...)`、`_needs_literal_output_marker(...)` 与 `_resolve_chapter_assets(...)` 收口为 wrapper / call-through surface。
  - 保持 `prepare-chapter`、`_chapter_packet(...)`、Chapter 5 staged screenshot integration、chapter asset contract shape 与 packet JSON/MD 合同不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/assets.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter5 code-contract cluster)

- Purpose: 继续对 `tools/core/writing.py` 做 bounded split，在不碰 chapter-packet orchestration 壳的前提下，抽离 Chapter 5 code-evidence contract 这一簇。
- Changes:
  - 新增 `tools/core/authoring/code_contracts.py`，承接以下 live implementation：
    - code-evidence pack loading
    - code-entry payload shaping
    - subfunction coverage selection
    - subfunction contract balancing
    - `resolve_chapter5_code_contract(...)`
  - 更新 `tools/core/writing.py`，将 `_load_code_evidence_pack(...)`、`_code_entry_payload(...)`、`_entry_match_text(...)`、`_select_preferred_entry_count(...)`、`_select_entries_for_subfunction_coverage(...)`、`_module_subfunction_contracts(...)`、`_pick_best_subfunction_index(...)`、`_remove_subfunction_entry(...)`、`_rebalance_subfunction_contracts(...)` 与 `_resolve_chapter5_code_contract(...)` 收口为 wrapper / call-through surface。
  - 保持 `prepare-chapter`、`_chapter_packet(...)`、Chapter 5 code-snippet/code-screenshot packet contract 与 staged screenshot integration 不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/code_contracts.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter-packet builder cluster)

- Purpose: 继续对 `tools/core/writing.py` 做 bounded split，这次不再切零散 helper，而是把 `_chapter_packet(...)` 中最清晰的 builder-side 三块先下沉：prompt policy、packet render text、final envelope assembly。
- Changes:
  - 新增 `tools/core/authoring/packet_builder.py`，承接以下 live implementation：
    - section-outline / asset-contract / code-contract / table-spec text rendering
    - chapter-specific prompt-policy assembly
    - raw/polish prompt assembly
    - final chapter-packet envelope assembly
  - 更新 `tools/core/writing.py`，将 `_chapter_packet(...)` 收口为更薄的 orchestration shell：
    - 继续在主文件中汇总 chapter/material/code/reference/research contracts
    - 改为把 builder-side render/prompt/envelope 路径委托给 `core.authoring.packet_builder`
  - 保持 `prepare-chapter`、chapter packet JSON/MD、brief 生成、Chapter 5 staged screenshot integration 与官方 CLI 路由不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/packet_builder.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter prepare/start orchestration)

- Purpose: 在 `_chapter_packet(...)` 已经收成更薄 builder shell 之后，继续对 `tools/core/writing.py` 做 bounded split，把 `run_prepare_chapter(...)` / `run_start_chapter(...)` 这一条 top-level chapter orchestration 链迁到单独的 authoring orchestrator 层。
- Changes:
  - 新增 `tools/core/authoring/chapter_orchestrator.py`，承接以下 live implementation：
    - `prepare_chapter(...)`
    - `start_chapter(...)`
    - chapter queue lookup / mode validation
    - packet / brief / start artifact emission
    - queue status and packet metadata writeback
  - 更新 `tools/core/writing.py`，将 `run_prepare_chapter(...)` 与 `run_start_chapter(...)` 收口为 thin wrapper surfaces。
  - 明确保留在主文件中的职责：
    - `_chapter_packet(...)` orchestration shell
    - `_resolve_packet_outline_sync(...)`
    - `run_finalize_chapter(...)`
  - 保持 `prepare-chapter` / `start-chapter` CLI 行为、chapter packet JSON/MD、brief/start artifact shape 与 Chapter 5 staged screenshot integration 不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/chapter_orchestrator.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter finalization orchestration)

- Purpose: 在 `prepare/start` chapter orchestration 已经迁入 `core.authoring.chapter_orchestrator` 之后，继续对 `tools/core/writing.py` 做 bounded split，把 `run_finalize_chapter(...)` 迁到单独的 finalizer 层，而不顺手搬走仍被其它路径复用的共享 helper。
- Changes:
  - 新增 `tools/core/authoring/chapter_finalizer.py`，承接以下 live implementation：
    - `finalize_chapter(...)`
    - citation normalization dispatch
    - outline-sync blocking evaluation
    - review markdown emission
    - queue finalization metrics writeback
  - 更新 `tools/core/writing.py`，将 `run_finalize_chapter(...)` 收口为 thin wrapper surface。
  - 明确保留在主文件中的共享 helper：
    - `_resolve_packet_outline_sync(...)`
    - `_chapter_outline_snapshot(...)`
    - `_markdown_bullet_lines(...)`
  - 保持 `finalize-chapter` CLI 行为、review markdown shape、citation normalization 路径与 queue metric fields 不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/chapter_finalizer.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing prepare-writing orchestration)

- Purpose: 在 chapter prepare/start/finalize orchestration 已经分别迁出之后，继续对 `tools/core/writing.py` 做 bounded split，把 `run_prepare_writing(...)` 这条 queue/bootstrap 顶层链迁到独立的 authoring preparer 层，而暂时不动 outline/profile builder 主干。
- Changes:
  - 新增 `tools/core/authoring/writing_preparer.py`，承接以下 live implementation：
    - `prepare_writing(...)`
    - workspace/material/profile loading
    - thesis-outline write-out dispatch
    - chapter queue initialization / merge
    - packet / brief / review stub emission
    - packet outline-sync scan/writeback
  - 更新 `tools/core/writing.py`，将 `run_prepare_writing(...)` 收口为 thin wrapper surface。
  - 明确保留在主文件中的共享/后续目标：
    - `_load_or_build_project_profile(...)`
    - `_write_thesis_outline(...)`
    - `_chapter_outline_snapshot(...)`
    - `_resolve_packet_outline_sync(...)`
    - outline/profile pipeline
  - 保持 `prepare-writing` CLI 行为、chapter queue JSON、stub packet/review/brief artifact shape 与 outline-sync fields 不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/writing_preparer.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing outline/profile preparation chain)

- Purpose: 按既定顺序继续对 `tools/core/writing.py` 做 bounded split，在 `prepare-writing` queue/bootstrap 链迁出之后，再把 `run_prepare_outline(...)` 与 project-profile / thesis-outline preparation 主干迁到独立的 authoring outline/preparer 层。
- Changes:
  - 新增 `tools/core/authoring/outline_preparer.py`，承接以下 live implementation：
    - project-profile refresh decisions
    - project-profile load/build writeback
    - chapter title/order derivation
    - thesis-outline build/render/write
    - `prepare_outline(...)`
  - 更新 `tools/core/writing.py`，将 `run_prepare_outline(...)` 以及 `_load_or_build_project_profile(...)`、`_project_profile_needs_refresh(...)`、`_chapter_title_map(...)`、`_final_chapter_order(...)`、`_build_thesis_outline(...)`、`_render_thesis_outline_md(...)` 与 `_write_thesis_outline(...)` 收口为 thin wrapper surfaces。
  - 明确保留在主文件中的更高价值剩余主干：
    - `_chapter_packet(...)`
    - `_chapter_outline_snapshot(...)`
    - `_resolve_packet_outline_sync(...)`
  - 保持 `prepare-outline` CLI 行为、project profile JSON/MD、thesis outline JSON/MD 与 chapter queue/packet outline-sync 兼容边界不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/outline_preparer.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing shared outline-sync helper layer)

- Purpose: 在 outline/profile preparation 主干迁出之后，继续对 `tools/core/writing.py` 做 bounded split，把被 `prepare-writing`、`prepare-chapter` 和 `finalize-chapter` 共同复用的 outline-sync helper 层抽到独立的 authoring 模块，而暂时不动 `_chapter_packet(...)`。
- Changes:
  - 新增 `tools/core/authoring/outline_sync.py`，承接以下 live implementation：
    - outline signature generation
    - chapter outline snapshot shaping
    - packet kind detection
    - packet outline-sync resolution
  - 更新 `tools/core/writing.py`，将 `_outline_signature(...)`、`_build_chapter_outline_snapshot(...)`、`_chapter_outline_snapshot(...)`、`_detect_packet_kind(...)` 与 `_resolve_packet_outline_sync(...)` 收口为 thin wrapper surfaces。
  - 保持 `prepare-writing`、`prepare-chapter`、`finalize-chapter` 的 outline-sync fields、blocking semantics 与 packet compatibility boundary 不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/outline_sync.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of writing chapter packet orchestration body)

- Purpose: 在 outline/profile 与 outline-sync 都迁出之后，继续对 `tools/core/writing.py` 做 bounded split，把 `_chapter_packet(...)` 这个剩余的 chapter-level orchestration body 迁到独立的 authoring orchestrator，而不改变 packet builder、chapter prepare/start、finalize 或 packet 合同。
- Changes:
  - 新增 `tools/core/authoring/chapter_packet_orchestrator.py`，承接以下 live implementation：
    - chapter/material/code/reference/research contract gathering
    - validation shaping
    - outline snapshot injection
    - packet builder dispatch
  - 更新 `tools/core/writing.py`，将 `_chapter_packet(...)` 收口为 thin wrapper surface。
  - 保持 `prepare-chapter`、`start-chapter`、`finalize-chapter`、packet JSON/MD、brief/start/review artifact 与 Chapter 5 staged screenshot integration 行为不变。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/chapter_packet_orchestrator.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (bounded split of extract top-level pipeline)

- Purpose: 把 `tools/core/extract.py` 里 `run_extract(...)` 剩余的顶层 pipeline 按三层正式收口为 `section inputs -> asset pipeline -> pack emission`，避免继续把 material-pack 输入装配、asset family gathering 和最终 pack 写出混在一个主文件中。
- Changes:
  - 新增 `tools/core/extraction/section_inputs.py`，承接：
    - section-summary synthesis
    - evidence-input preparation
    - role/domain normalization inputs
    - document-derived section input shaping
  - 新增 `tools/core/extraction/asset_pipeline.py`，承接：
    - visual/diagram/technology/role/API/database/blockchain/test/code asset-family gathering
    - traceability-only chapter-4 design asset gating
    - extracted code-asset adoption from code-evidence pack
  - 新增 `tools/core/extraction/pack_emission.py`，承接：
    - final section assembly
    - material-pack metadata assembly
    - material-pack/source-inventory/missing-items writeout
  - 更新 `tools/core/extract.py`，将 `run_extract(...)` 收口为更薄的 top-level orchestrator，并移除一个已被覆盖的本地 `_make_asset(...)` dead definition。
  - 保持 `material_pack.json` / `material_pack.md` / `source_inventory.md` / `missing_items.md` 合同不变。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extraction/section_inputs.py tools/core/extraction/asset_pipeline.py tools/core/extraction/pack_emission.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 formal close-out and root-level entrypoint policy freeze)

- Purpose: 正式结束 Phase 24，把已经完成的结构重整结果从“事实完成”收口为“文档和计划也完成”，并冻结当前 `tools/core/` 根层入口策略。
- Changes:
  - 将 Phase 24 在 `task_plan.md` 中正式改为 `complete`。
  - 确认 `tools/core/` 根层现在只保留：
    - 11 个长期正式入口
    - 1 个过渡 facade：`page_screenshot_assets.py`
  - 明确 `tools/core/verify_citation_links.py` 不再作为根层架构待定项讨论；验证入口按 `tools/cli.py verify` 与 `tools/verify_citation_links.py` 理解。
  - 收敛 `progress.md` / `findings.md` 的当前口径：
    - 不再把当前阶段写成仍在持续实施的 Phase 24
    - 不再把“多数 flat `tools/core/*.py` 文件仍是 shim”作为当前事实
    - 改为记录 helper-only shim family 已退役，当前根层是正式入口集合 + 1 个过渡 facade
  - 继续强化历史文档阅读规则：旧 release note / 优化日志 / 审计文档中的旧根层 helper 名字默认按历史快照读，不作为当前入口现实。
- Validation:
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 structure reorganization blueprint and package scaffolding)

- Purpose: 把当前“已拆出的模块仍平铺在同一目录”的问题正式收口为新的结构重整阶段，先建立目标蓝图和低风险包级脚手架，再决定后续真实迁移顺序。
- Changes:
  - 新增 `docs/repo_orientation/05-structure-reorganization-blueprint.md`，定义：
    - `tools/core/` 的目标分层包结构
    - `workflow/` 的目标信息架构
    - 当前文件到目标包的归属映射
    - 迁移规则与推荐批次顺序
  - 验证并确认一个关键约束：在当前平铺模块仍存在时，不能直接创建与其同名的 package 目录，否则会改变 Python 导入解析结果。
  - 已立即回退这类 same-name scaffold 尝试，因此当前 worktree 中只保留蓝图/日志更新，不保留会改变导入解析的目录脚手架。
  - 当前批次不做：
    - 运行时文件移动
    - import rewiring
    - CLI 路由修改
    - output contract 修改
- Validation:
  - `python3 - <<'PY' ... import core.extract / core.document_format resolution probe ... PY`
  - `python3 -m py_compile tools/cli.py tools/core/*.py`
  - `git diff --check`

## 2026-05-04 (phase24 first real shim-first migration on figure-assets)

- Purpose: 在 blueprint 阶段之后，先用一个低风险真实迁移链验证“新 package 承接实现 + 旧平铺文件保留 shim”的可行性，避免再次走 same-name package shadowing 路线。
- Changes:
  - 选择 `figure_assets_*` 子系统作为第一条真实迁移链，而不是 `docx_*`。
  - 新增 `tools/core/figures/__init__.py`。
  - 新增 `tools/core/figures/integration.py`，承接原 `figure_assets_orchestration.py` 的 live implementation。
  - 更新 `tools/core/figure_assets_orchestration.py`，将其收口为 compatibility shim / re-export。
  - 更新 `tools/core/figure_assets.py`，使其直接从 `core.figures.integration` 消费 orchestration helper surface。
  - 当前批次不做：
    - `figure_assets.py` orchestrator body 搬迁
    - `figure_assets_payloads.py` / `pillow.py` / `renderers.py` / `specs.py` 的包化迁移
    - CLI / `figure_map` / runtime-blocker contract 修改
- Validation:
  - `python3 - <<'PY' ... import core.figures.integration / core.figure_assets_orchestration / core.figure_assets ... PY`
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_orchestration.py tools/core/figures/__init__.py tools/core/figures/integration.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 expand figure-assets package migration)

- Purpose: 沿已经验证通过的 shim-first 迁移模式，继续把 `figure_assets` 其余已拆分 helper 模块迁入 `core.figures.*`，让整个 figure-assets 子系统开始形成真实 package 边界。
- Changes:
  - 新增 live implementation files:
    - `tools/core/figures/payloads.py`
    - `tools/core/figures/pillow.py`
    - `tools/core/figures/renderers.py`
    - `tools/core/figures/specs.py`
  - 将以下旧平铺文件收口为 compatibility shims:
    - `tools/core/figure_assets_payloads.py`
    - `tools/core/figure_assets_pillow.py`
    - `tools/core/figure_assets_renderers.py`
    - `tools/core/figure_assets_specs.py`
  - 更新 `tools/core/figure_assets.py`、`tools/core/figures/integration.py` 与 `tools/core/figures/renderers.py`，使 live internal imports 主要经由 `core.figures.*` 解析。
  - 当前批次不做：
    - `figure_assets.py` 主 orchestrator 的包内迁移
    - `page_screenshot_assets.py` 迁移
    - `reference_guides.py` / `ai_image_generation.py` 迁移
    - CLI / output contract 变更
- Validation:
  - `python3 - <<'PY' ... import core.figures.payloads / pillow / renderers / specs and flat shim paths ... PY`
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_orchestration.py tools/core/figure_assets_payloads.py tools/core/figure_assets_pillow.py tools/core/figure_assets_renderers.py tools/core/figure_assets_specs.py tools/core/figures/__init__.py tools/core/figures/integration.py tools/core/figures/payloads.py tools/core/figures/pillow.py tools/core/figures/renderers.py tools/core/figures/specs.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 close figures subsystem at orchestrator level)

- Purpose: 把 `figure_assets` 子系统的 package migration 从 helper 层推进到主 orchestrator 层，使 `core.figures.*` 成为完整 live implementation surface，而旧平铺 `core.figure_assets*` 系列仅保留 compatibility role。
- Changes:
  - 新增 `tools/core/figures/orchestrator.py`，承接原 `figure_assets.py` 的 live main orchestrator implementation。
  - 更新 `tools/core/figure_assets.py`，将其收口为 explicit compatibility shim。
  - 更新以下 live callers 直接消费新 package path：
    - `tools/cli.py`
    - `tools/core/workspace_checks.py`
    - `tools/core/selftest.py`
  - 修复本轮迁移暴露的两处真实回归：
    - `tools/core/figures/orchestrator.py` 的 repo-root / vendor-root 计算需按新目录深度改为 `parents[3]`
    - `tools/core/figure_assets.py` shim 需显式 re-export `_build_generic_er_dsl` 等 underscore-prefixed compatibility symbols
- Validation:
  - `python3 - <<'PY' ... import core.figures.orchestrator / core.figure_assets / core.figures.integration / core.figure_assets_orchestration ... PY`
  - `python3 -m py_compile tools/cli.py tools/core/figure_assets.py tools/core/figure_assets_orchestration.py tools/core/figure_assets_payloads.py tools/core/figure_assets_pillow.py tools/core/figure_assets_renderers.py tools/core/figure_assets_specs.py tools/core/workspace_checks.py tools/core/selftest.py tools/core/figures/__init__.py tools/core/figures/orchestrator.py tools/core/figures/integration.py tools/core/figures/payloads.py tools/core/figures/pillow.py tools/core/figures/renderers.py tools/core/figures/specs.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 migrate docx subsystem into package layout)

- Purpose: 直接复用 figures 线已经验证通过的 shim-first 模式，把 `build_final_thesis_docx.py` 和 `docx_*` helper family 迁入 `core.docx.*`，让第二个大子系统也形成真实 package 边界。
- Changes:
  - 新增 live implementation package files:
    - `tools/core/docx/build.py`
    - `tools/core/docx/assets.py`
    - `tools/core/docx/blocks.py`
    - `tools/core/docx/codeblocks.py`
    - `tools/core/docx/formatting.py`
    - `tools/core/docx/front_matter.py`
    - `tools/core/docx/markdown_rules.py`
    - `tools/core/docx/parser.py`
    - `tools/core/docx/references.py`
    - `tools/core/docx/template_mode.py`
    - `tools/core/docx/text.py`
  - 将以下旧平铺文件收口为 compatibility shims:
    - `tools/core/build_final_thesis_docx.py`
    - `tools/core/docx_assets.py`
    - `tools/core/docx_blocks.py`
    - `tools/core/docx_codeblocks.py`
    - `tools/core/docx_formatting.py`
    - `tools/core/docx_front_matter.py`
    - `tools/core/docx_markdown_rules.py`
    - `tools/core/docx_parser.py`
    - `tools/core/docx_references.py`
    - `tools/core/docx_template_mode.py`
    - `tools/core/docx_text.py`
  - 更新以下 live callers 直接消费新 package path：
    - `tools/cli.py`
    - `tools/core/release_summary.py`
    - `tools/core/project_common.py`
    - `tools/core/selftest.py`
    - `tools/core/postprocess_paths.py`
  - 更新 package-internal imports，使 live `docx` 子系统主要经由 `core.docx.*` 解析。
- Validation:
  - `python3 - <<'PY' ... import core.docx.build / core.build_final_thesis_docx / core.docx.* / core.docx_* ... PY`
  - `python3 -m py_compile tools/cli.py tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py tools/core/release_summary.py tools/core/project_common.py tools/core/selftest.py tools/core/postprocess_paths.py tools/core/docx/__init__.py tools/core/docx/assets.py tools/core/docx/blocks.py tools/core/docx/codeblocks.py tools/core/docx/formatting.py tools/core/docx/front_matter.py tools/core/docx/markdown_rules.py tools/core/docx/parser.py tools/core/docx/references.py tools/core/docx/template_mode.py tools/core/docx/text.py tools/core/docx/build.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 first mid-layer runtime consolidation slice)

- Purpose: 在 `figures` / `docx` 两条大子系统之外，开始做一轮中层收口，但先避开最重的 `runtime_state.py` / `workspace_checks.py`，改为从更轻的 runtime helper 切口验证模式。
- Changes:
  - 新增 live implementation files:
    - `tools/core/runtime/release_summary.py`
    - `tools/core/runtime/postprocess_paths.py`
  - 将以下旧平铺文件收口为 compatibility shims:
    - `tools/core/release_summary.py`
    - `tools/core/postprocess_paths.py`
  - 更新 `tools/cli.py` 直接消费：
    - `core.runtime.release_summary`
    - `core.runtime.postprocess_paths`
  - 更新 `tools/core/runtime/release_summary.py` 使其内部依赖解析到 `core.runtime.postprocess_paths`
- Validation:
  - `python3 - <<'PY' ... import core.runtime.release_summary / core.release_summary / core.runtime.postprocess_paths / core.postprocess_paths ... PY`
  - `python3 -m py_compile tools/cli.py tools/core/release_summary.py tools/core/postprocess_paths.py tools/core/runtime/__init__.py tools/core/runtime/release_summary.py tools/core/runtime/postprocess_paths.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 first shared-layer consolidation slice)

- Purpose: 继续做中层收口，但优先选择最轻的 shared helper，避免过早碰 `project_common.py` 这类中心节点。
- Changes:
  - 新增 live implementation files:
    - `tools/core/shared/bundle_version.py`
    - `tools/core/shared/code_image_renderer.py`
  - 将以下旧平铺文件收口为 compatibility shims:
    - `tools/core/bundle_version.py`
    - `tools/core/code_image_renderer.py`
  - 更新 live callers 直接消费新 package path：
    - `tools/cli.py`
    - `tools/core/runtime_state.py`
    - `tools/core/selftest.py`
    - `tools/core/runtime/release_summary.py`
    - `tools/core/docx/codeblocks.py`
    - `tools/core/code_evidence.py`
- Validation:
  - `python3 - <<'PY' ... import core.shared.bundle_version / core.bundle_version / core.shared.code_image_renderer / core.code_image_renderer ... PY`
  - `python3 -m py_compile tools/cli.py tools/core/bundle_version.py tools/core/code_image_renderer.py tools/core/runtime_state.py tools/core/selftest.py tools/core/runtime/release_summary.py tools/core/docx/codeblocks.py tools/core/code_evidence.py tools/core/shared/__init__.py tools/core/shared/bundle_version.py tools/core/shared/code_image_renderer.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 migrate project_common into shared package)

- Purpose: 在已经验证过轻量 shared helper 迁移模式之后，继续收口 shared 层的第一个重公共支点 `project_common.py`。
- Changes:
  - 新增 live implementation file:
    - `tools/core/shared/project_common.py`
  - 将旧平铺文件收口为 compatibility shim:
    - `tools/core/project_common.py`
  - 更新大量 live callers 直接消费 `core.shared.project_common`
  - 保持 `core.project_common` 作为 compatibility path 不变
- Validation:
  - `python3 - <<'PY' ... import core.shared.project_common / core.project_common ... PY`
  - `python3 -m py_compile tools/core/project_common.py tools/core/shared/project_common.py tools/core/figures/orchestrator.py tools/core/runtime_state.py tools/core/workspace_checks.py tools/core/writing.py tools/core/extract.py tools/core/code_evidence.py tools/core/intake.py tools/core/reference_guides.py tools/core/runtime/release_summary.py tools/core/runtime/postprocess_paths.py tools/core/ai_image_generation.py tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 first runtime_state cluster extraction)

- Purpose: 开始处理 `runtime_state.py`，但坚持“按子簇拆分，不整文件硬迁”的策略，先切出边界最清楚的三簇。
- Changes:
  - 新增：
    - `tools/core/runtime/workspace_pointer.py`
    - `tools/core/runtime/workflow_assets.py`
    - `tools/core/runtime/workspace_lock.py`
  - 将以下 cluster 从 `runtime_state.py` 中抽到独立模块，再由 `runtime_state.py` 通过本地 wrapper/alias 回接：
    - active workspace pointer / default-config resolution
    - workflow asset signature + sync
    - workspace lock lifecycle
  - 保留更重的 snapshot / handoff / phase-classification orchestration 在 `runtime_state.py` 主文件中。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/workspace_pointer.py tools/core/runtime/workflow_assets.py tools/core/runtime/workspace_lock.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert exported runtime-state helpers remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 transition package migration for docformat/extraction/authoring/validation/figures helpers)

- Purpose: 把剩余仍平铺在 `tools/core/` 同一层的大批 helper family 按 blueprint 收进安全过渡包，同时保持旧入口名稳定，不直接创建会破坏 `import core.extract` / `import core.writing` / `import core.document_format` 解析的同名目录。
- Changes:
  - 新增过渡 package：
    - `tools/core/docformat/`
    - `tools/core/extraction/`
    - `tools/core/authoring/`
  - `core.docformat.*` 现在承接 live document-format façade/profile/rule 实现：
    - `facade.py`
    - `profiles.py`
    - `rules.py`
  - `core.extraction.*` 现在承接 live extraction helper family：
    - `assets.py`
    - `discovery.py`
    - `pack_tail.py`
    - `screenshot_profiles.py`
    - `screenshots.py`
    - `sources.py`
    - `summaries.py`
    - `code_evidence.py`
  - `core.authoring.*` 现在承接 live writing-side helper family：
    - `chapter_profile.py`
    - `packets.py`
    - `diagnostics.py`
    - `research_sidecar.py`
  - `core.validation.citation_links` 现在承接 live citation verification implementation，`core.verify_citation_links` 保留 compat shim，并额外保留 direct-run `python3 tools/core/verify_citation_links.py --help` 兼容。
  - `core.figures.*` 继续扩面，新增 live helper modules：
    - `ai_image_generation.py`
    - `reference_guides.py`
    - `page_screenshots.py`
  - 以下平铺文件已统一收口为 compatibility shims：
    - `document_format.py`
    - `document_format_profiles.py`
    - `document_format_rules.py`
    - `verify_citation_links.py`
    - `page_screenshot_assets.py`
    - `ai_image_generation.py`
    - `reference_guides.py`
    - `extract_assets.py`
    - `extract_discovery.py`
    - `extract_pack_tail.py`
    - `extract_screenshot_profiles.py`
    - `extract_screenshots.py`
    - `extract_sources.py`
    - `extract_summaries.py`
    - `code_evidence.py`
    - `writing_packets.py`
    - `writing_diagnostics.py`
    - `chapter_profile.py`
    - `research_sidecar.py`
  - 更新 live callers 优先消费新 package path：
    - `tools/cli.py`
    - `tools/verify_citation_links.py`
    - `tools/core/extract.py`
    - `tools/core/writing.py`
    - `tools/core/scaffold.py`
    - `tools/core/selftest.py`
    - `tools/core/workspace_checks.py`
    - `tools/core/runtime/release_summary.py`
    - `tools/core/figures/orchestrator.py`
- Validation:
  - `python3 -m py_compile ...` 覆盖 new package files、flat shims、主要 live callers
  - `PYTHONPATH=tools python3 - <<'PY' ... import probe for old flat paths and new package paths ... PY`
  - `python3 tools/core/verify_citation_links.py --help`

## 2026-05-04 (phase24 second runtime_state cluster extraction: state paths)

- Purpose: 继续沿 `runtime_state.py` 的低风险边界推进，但仍避免触碰 phase classification 和 handoff orchestration，先把 path/status helper 簇拆出去。
- Changes:
  - 新增：
    - `tools/core/runtime/state_paths.py`
  - 将以下 helper 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接：
    - `_latest_modified_at(...)`
    - `_source_of_truth_paths(...)`
    - `_summary_paths(...)`
  - 保留其余 snapshot / handoff / phase-classification 主逻辑在 `runtime_state.py` 中不变。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/state_paths.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert _latest_modified_at / _source_of_truth_paths / _summary_paths remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 third runtime_state cluster extraction: phase actions)

- Purpose: 继续沿 `runtime_state.py` 的低风险边界推进，把 phase input / chapter-action / release-action 这一组拆出去，但仍不碰 handoff/snapshot 总装配。
- Changes:
  - 新增：
    - `tools/core/runtime/phase_actions.py`
  - 将以下 helper 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接：
    - `_chapter_status_summary(...)`
    - `_next_chapter_action(...)`
    - `_release_action(...)`
  - 保留 `_classify_phase(...)`、`_render_handoff_md(...)`、`build_workspace_snapshot(...)` 及其后续 handoff/log/resume 主链在 `runtime_state.py`。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/phase_actions.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert _chapter_status_summary / _next_chapter_action / _release_action remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 fourth runtime_state cluster extraction: classify phase)

- Purpose: 在 phase input / chapter-action / release-action 已经独立之后，继续把 `_classify_phase(...)` 从 `runtime_state.py` 主文件中拆出去，但仍不碰 snapshot/handoff/log/resume 总装配。
- Changes:
  - 新增：
    - `tools/core/runtime/phase_classification.py`
  - 将 `_classify_phase(...)` 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接。
  - 保留以下更重的 orchestration 仍在 `runtime_state.py`：
    - `_render_handoff_md(...)`
    - `build_workspace_snapshot(...)`
    - `refresh_workspace_handoff(...)`
    - `append_workspace_execution_log(...)`
    - `build_resume_lines(...)`
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/phase_classification.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert _classify_phase remains present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 fifth runtime_state cluster extraction: handoff render and execution log)

- Purpose: 继续沿 `runtime_state.py` 的低风险边界推进，把 handoff markdown render 和 execution-log append 这两块边缘 orchestration helper 拆出去，但仍不直接拆 snapshot 总装配。
- Changes:
  - 新增：
    - `tools/core/runtime/handoff_render.py`
    - `tools/core/runtime/execution_log.py`
  - 将以下 helper 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接：
    - `_render_handoff_md(...)`
    - `append_workspace_execution_log(...)`
  - 保留 `build_workspace_snapshot(...)`、`refresh_workspace_handoff(...)`、`build_resume_lines(...)` 这三个剩余中心 orchestrator 在主文件中。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/handoff_render.py tools/core/runtime/execution_log.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert _render_handoff_md / append_workspace_execution_log remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 sixth runtime_state cluster extraction: resume lines)

- Purpose: 在 snapshot/handoff 核心之外，再切掉最后一个较薄的边缘 helper `build_resume_lines(...)`，为后续只剩 snapshot/handoff 主装配做准备。
- Changes:
  - 新增：
    - `tools/core/runtime/resume_lines.py`
  - 将 `build_resume_lines(...)` 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/resume_lines.py tools/cli.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert build_resume_lines remains present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 seventh runtime_state cluster extraction: handoff refresh)

- Purpose: 在 snapshot/handoff 核心最后收口前，先把 `refresh_workspace_handoff(...)` 从 `runtime_state.py` 中抽出去，但仍保留 `build_workspace_snapshot(...)` 作为最终中心点。
- Changes:
  - 新增：
    - `tools/core/runtime/handoff_refresh.py`
  - 将 `refresh_workspace_handoff(...)` 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/handoff_refresh.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert refresh_workspace_handoff remains present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 final runtime_state cluster extraction: workspace snapshot)

- Purpose: 完成 `runtime_state.py` 最后一块重逻辑的抽取，把 `build_workspace_snapshot(...)` 本体迁到独立 runtime 模块，使主文件最终收口为薄 façade/orchestrator。
- Changes:
  - 新增：
    - `tools/core/runtime/workspace_snapshot.py`
  - 将 `build_workspace_snapshot(...)` 从 `runtime_state.py` 抽到独立模块，再由主文件通过本地 wrapper 回接。
  - 主文件仍保留对外稳定入口，但 live implementation 现已主要由 `core.runtime.*` 子模块承接。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/runtime/workspace_snapshot.py`
  - `python3 - <<'PY' ... import core.runtime_state and assert build_workspace_snapshot remains present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 first workspace_checks cluster extraction)

- Purpose: 在 shim/compat 层和 repo docs 同步之后，正式开始处理 `workspace_checks.py`，先从边界最清楚且最常复用的两簇入手。
- Changes:
  - 新增：
    - `tools/core/runtime/workspace_checks_markdown.py`
    - `tools/core/runtime/workspace_checks_figures.py`
  - 将以下 helper 从 `workspace_checks.py` 抽到独立模块，再由主文件通过本地 wrapper 回接：
    - markdown figure/reference parsing helper cluster
    - figure integration blocking evaluation
  - 保留 `Chapter 5 page screenshot blocking`、warning summary render 和 `run_workspace_check(...)` orchestration 在主文件中。
- Validation:
  - `python3 -m py_compile tools/core/workspace_checks.py tools/core/runtime/workspace_checks_markdown.py tools/core/runtime/workspace_checks_figures.py`
  - `python3 - <<'PY' ... import core.workspace_checks and assert the extracted local helpers remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase24 second workspace_checks cluster extraction)

- Purpose: 继续沿 `workspace_checks.py` 的低风险边界推进，把 Chapter 5 page screenshot blocking 与 warning summary render 这两簇拆出去。
- Changes:
  - 新增：
    - `tools/core/runtime/workspace_checks_ch5.py`
    - `tools/core/runtime/workspace_checks_warnings.py`
  - 将以下 helper/logic 从 `workspace_checks.py` 抽到独立模块，再由主文件通过本地 wrapper/adapter 回接：
    - `_chapter5_page_screenshot_blocking_entries(...)`
    - `_status_line(...)`
    - `_summarize_counter(...)`
    - review warning entry collection
  - 保留 `run_workspace_check(...)` 主装配与 mermaid deprecation warning 在主文件中。
- Validation:
  - `python3 -m py_compile tools/core/workspace_checks.py tools/core/runtime/workspace_checks_ch5.py tools/core/runtime/workspace_checks_warnings.py`
  - `python3 - <<'PY' ... import core.workspace_checks and assert _chapter5_page_screenshot_blocking_entries / _status_line / _summarize_counter remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 first selftest cluster extraction)

- Purpose: 正式开始处理 `selftest.py`，但先从最独立的支持型 helper 下手，而不是直接重排 fixture/workspace 主流程。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_helpers.py`
    - `tools/core/validation/selftest_runtime.py`
    - `tools/core/validation/selftest_assertions.py`
    - `tools/core/validation/selftest_docx.py`
  - 将以下 helper cluster 从 `selftest.py` 抽到独立模块，再由主文件通过本地 wrapper 回接：
    - generic scope scanning
    - command runner / isolated active-workspace pointer helpers
    - assertion helpers
    - DOCX inspection/template helpers
    - small naming/output helper functions
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 和 `run_selftest(...)` 主装配在 `selftest.py` 中。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_helpers.py tools/core/validation/selftest_runtime.py tools/core/validation/selftest_assertions.py tools/core/validation/selftest_docx.py`
  - `python3 - <<'PY' ... import core.selftest and assert the extracted local helpers remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 second selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，但仍不重排 `_run_fixture_stage(...)` 整体控制流，只抽出其中一个完整的独立 regression sub-chain。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_stage_checks.py`
  - 将 fixture stage 中 bundle-example readonly regression 的命令链和断言簇抽到独立模块，再由 `_run_fixture_stage(...)` 调用。
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 与 `run_selftest(...)` 主装配在 `selftest.py`。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_helpers.py tools/core/validation/selftest_runtime.py tools/core/validation/selftest_assertions.py tools/core/validation/selftest_docx.py tools/core/validation/selftest_stage_checks.py`
  - `python3 - <<'PY' ... import core.selftest and assert _run_fixture_stage / run_selftest remain present ... PY`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 third selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，把 fixture stage 中 `figure runtime / prepare-figures regression` 子链整段抽出，但仍不改 `_run_fixture_stage(...)` 的整体控制流。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_stage_figures.py`
  - 将 fixture stage 中 figure runtime blocker、prepare-figures、generic ER rerender、PlantUML sidecar 这整段 regression 子链抽到独立模块，再由 `_run_fixture_stage(...)` 调用。
  - 删除 `selftest.py` 中对应的旧 inline 实现。
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 与 `run_selftest(...)` 主装配在 `selftest.py`。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_stage_figures.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 fourth selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，把 fixture stage 中 `template-backed build regression` 子链整段抽出，但仍不改 `_run_fixture_stage(...)` 的整体控制流。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_stage_template.py`
  - 将 fixture stage 中 template-backed build regression 的命令链和断言簇抽到独立模块，再由 `_run_fixture_stage(...)` 调用。
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 与 `run_selftest(...)` 主装配在 `selftest.py`。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_stage_template.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 fifth selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，把 fixture stage 中 `AI figure guide/override regression` 子链整段抽出，但仍不改 `_run_fixture_stage(...)` 的整体控制流。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_stage_ai_figures.py`
  - 将 fixture stage 中 reference-guide / prepare-ai-figures / AI override register & preflight regression 子链抽到独立模块，再由 `_run_fixture_stage(...)` 调用。
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 与 `run_selftest(...)` 主装配在 `selftest.py`。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_stage_ai_figures.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 sixth selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，这次不再只切 fixture 子链，而是把完整 `_run_workspace_stage(...)` workspace regression 主链迁到独立模块中。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_workspace_stage.py`
  - 将 `_run_workspace_stage(...)` 的 live implementation 迁到独立模块，再由 `selftest.py` 通过 wrapper 回接。
  - `selftest.py` 继续保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)`、`run_selftest(...)` 的稳定 surface。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_workspace_stage.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (phase24 seventh selftest cluster extraction)

- Purpose: 继续沿低风险边界推进 `selftest.py`，把 `_run_fixture_stage(...)` 剩余的 Chapter 5/6 packet、page screenshot、queue consistency regression 大簇整段抽出去。
- Changes:
  - 新增：
    - `tools/core/validation/selftest_stage_chapter_packets.py`
  - 将 fixture stage 中 Chapter 5/6 packet、page screenshot、queue consistency 回归簇抽到独立模块，再由 `_run_fixture_stage(...)` 调用。
  - 保留 `_run_fixture_stage(...)`、`_run_workspace_stage(...)` 与 `run_selftest(...)` 的稳定主装配 surface。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_stage_chapter_packets.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase23 figure-assets boundary close-out)

- Purpose: 完成 Phase 23 的正式收尾，把 `figure_assets.py` 中剩余的 resolved-entry / runtime / output-adoption helper 簇确认下沉到独立模块，并把当前代码边界记录为本阶段的正式完成边界。
- Changes:
  - 将 `tools/core/figure_assets_orchestration.py` 记录为 Phase 23 的 helper boundary，承接：
    - resolved-entry construction from deterministic and AI figure sources
    - figure spec hashing
    - existing-output adoption checks
    - wrapped runtime issue helpers for `dbdia-er` / `graphviz-dot` / `plantuml`
    - Chapter 5 packet-asset loading
    - project-profile loading
    - manifest document iteration
  - 明确 `tools/core/figure_assets.py` 继续作为稳定 orchestrator / export surface，保留：
    - `FigureSpec`
    - `ResolvedFigureEntry`
    - `_build_specs(...)`
    - `resolve_final_figure_entries(...)`
    - `resolved_figure_map(...)`
    - `figure_runtime_blocking_entries(...)`
    - `run_prepare_figures(...)`
  - 同步更新 `task_plan.md`、`progress.md`、`findings.md` 与 `CHANGELOG.md`，把该边界作为 Phase 23 的正式完成状态落盘。
  - 补回 `tools/core/figure_assets.py` 对 `_preferred_dbdia_font_name` 与 `_extract_chapter5_modules` 的导入，修复当前 split 状态下 spec-hash/runtime 路径的接线缺口。
  - 本批未改动：
    - `prepare-figures` CLI 行为
    - `figure_map` 合同
    - `figure_prepare_summary.json`
    - runtime blocker 输出形状
    - Chapter 5 staged screenshot integration
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_orchestration.py tools/core/figure_assets_payloads.py tools/core/figure_assets_pillow.py tools/core/figure_assets_renderers.py tools/core/figure_assets_specs.py tools/core/workspace_checks.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-04 (figure assets phase12 mermaid removal and renderer split)

- Purpose: 完成 Phase 12 的收口批次，彻底移除 Mermaid 输入/远端渲染路径，并继续把 `figure_assets.py` 收缩为编排层。
- Changes:
  - 新增 `tools/core/figure_assets_renderers.py`，承接本地 renderer / runtime / sidecar 相关实现。
  - 更新 `tools/core/figure_assets.py`：
    - 删除 Mermaid fence 解析与 `kroki.io/mermaid/png` 远端渲染路径
    - 停止从项目文档中消费 Mermaid block 作为图件输入
    - 保留本地 deterministic renderer：`use_case`、`pillow-architecture`、`dbdia-er`、`graphviz-dot`、`plantuml`、`static-image`
  - 更新 `tools/core/workspace_checks.py`，当项目文档仍包含 Mermaid fence 时输出非阻塞迁移 warning。
  - 更新 `tools/README.md`、`workflow/references/command-map.md`、`workflow/09-testing-and-regression.md`，同步 Mermaid 停用后的正式口径。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_renderers.py tools/core/figure_assets_specs.py tools/core/workspace_checks.py tools/core/selftest.py`
  - `PYTHONPATH=tools python3` probe for `core.figure_assets` exported helpers
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (writing phase13 packet/diagnostics split and de-bias follow-up)

- Purpose: 完成 `tools/core/writing.py` 的下一轮结构收口，把最大职责簇拆到独立模块，同时继续消除低风险的默认领域偏置。
- Changes:
  - 新增 `tools/core/writing_packets.py`，承接：
    - queue/status transition helpers
    - packet/brief/start rendering
    - finalize contract / execution-step / output-contract helpers
  - 新增 `tools/core/writing_diagnostics.py`，承接：
    - citation normalization helpers
    - style / placeholder diagnostics
    - citation audit report generation
  - 更新 `tools/core/writing.py`，保留正式 orchestrator/export surface，并改为通过薄包装调用新模块。
  - 继续清理默认领域偏置：
    - generic `audit` trigger 不再隐含 `追溯`
    - 默认 FISCO literature query 维持中性
    - traceability literature-query gate 不再把 `batch` 视作足够信号
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/writing_packets.py tools/core/writing_diagnostics.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (document-format phase14 cross-platform boundary cleanup)

- Purpose: 完成 `document_format` 的跨端结构收口，把共享 profile 载入、编号规范化规则和平台消费层边界明确下来，同时保持现有导出面与 template/selftest 路径稳定。
- Changes:
  - 新增 `tools/core/document_format_profiles.py`，承接：
    - shared profile 文件读取
    - pack 目录合并
    - 默认 profile 解析
    - 深度 merge
  - 新增 `tools/core/document_format_rules.py`，承接：
    - 图题/表题编号规范化
    - 文内图表/公式引用编号规范化
  - 更新 `tools/core/document_format.py`，改为稳定 façade，继续导出 `_load_document_format_profiles()`、`resolve_document_format(...)`、`normalize_caption_text(...)`、`normalize_inline_reference_text(...)` 与 `resolve_numbered_caption(...)`
  - 轻量整理 `tools/windows/postprocess_word_format.ps1` 的 profile 解析区块，使其与 Python 侧共享层概念对齐。
  - 更新 `workflow/10-document-format-profiles.md` 与 `tools/README.md`，明确 shared profile layer / rules layer / platform consumers 的三层边界。
- Validation:
  - `python3 -m py_compile tools/core/document_format.py tools/core/document_format_profiles.py tools/core/document_format_rules.py tools/core/build_final_thesis_docx.py tools/core/selftest.py tools/windows/postprocess_word_format.py`
  - `PYTHONPATH=tools python3` probe for `core.document_format` exports
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (extract phase15 screenshot and image asset split)

- Purpose: 开始收口 `extract.py` 这一剩余大文件，从最清晰的一簇入手，把 screenshot/image asset profiling 与 visual asset generation 从主文件中剥离出去，同时让残留 screenshot contract 清理继续沿模块边界推进。
- Changes:
  - 新增 `tools/core/extract_screenshots.py`，承接：
    - image candidate scanning
    - image title normalization
    - legacy screenshot rule matching
    - health-record / traceability screenshot profile mapping
    - `workspace_filename` / `selection_group` derivation
    - visual asset generation
  - 更新 `tools/core/extract.py`，保留 `run_extract(...)` 的正式 orchestrator 角色，并改为委托新模块处理截图/图片簇。
  - 让 screenshot residual logic 的主落点从 `extract.py` 主文件转移到独立模块，为后续继续清 `workspace_filename` / `selection_group` / legacy screenshot contract 打基础。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_screenshots.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-03 (repo orientation pack and wrapper cleanup)

- Purpose: 为公共 `workflow_bundle` 仓库补一组专门的代码通读/接手文档，并修复本仓库内已确认的两个入口级问题，降低后续接手成本。
- Changes:
  - 新增 `docs/repo_orientation/` 目录，补充：
    - `README.md`
    - `01-architecture-map.md`
    - `02-entrypoints-and-command-routing.md`
    - `03-maintenance-priorities.md`
  - 修复 `workflow/scripts/selftest.sh` 在 standalone bundle checkout 下错误上跳到仓库外层 `tools/cli.py` 的路径问题。
  - 修复 `tools/core/verify_citation_links.py`：
    - 去除死掉的重复 `verify_citation_links()` 定义残留
    - 增加脚本直跑时的 `sys.path` 注入，保证 `python3 tools/core/verify_citation_links.py --help` 可直接执行
- Validation:
  - `python3 -m py_compile tools/core/verify_citation_links.py`
  - `python3 tools/core/verify_citation_links.py --help`
  - `bash workflow/scripts/selftest.sh --help`

## 2026-05-03 (public example entrypoint contract cleanup)

- Purpose: 统一公共 bundle checkout 中 example 相关入口的代码行为与文档口径，避免用户看到可运行命令后只得到 Python/Node 栈追踪。
- Changes:
  - 更新 `tools/cli.py`、`tools/generate_thesis_diagrams.py` 与 `tools/generate_thesis_skeleton.js`，当 `tools/examples/health_record/` 不存在时，统一返回明确的 unavailable-assets 提示。
  - 更新 `README.md`、`tools/README.md`、`workflow/references/command-map.md`、`BUNDLE_MANIFEST.md` 与 `docs/repo_orientation/01-architecture-map.md`，明确：
    - `tools/examples/health_record/` 不包含在公共 bundle checkout 中
    - `example generate-diagrams` / `example generate-skeleton` 仅在带 example assets 的完整 checkout 中可运行
- Validation:
  - `python3 tools/cli.py example generate-diagrams`
  - `python3 tools/generate_thesis_diagrams.py`
  - `node tools/generate_thesis_skeleton.js`
  - `git diff --check`

## 2026-05-03 (wrapper help-path hardening)

- Purpose: 统一公共 bundle checkout 中 shell helper 的 `--help` 行为，避免帮助调用意外落入真实 workspace/build 逻辑。
- Changes:
  - 更新以下 wrapper，在收到 `--help` / `-h` 时直接输出帮助或委托到对应 CLI 帮助，而不再继续执行真实流程：
    - `workflow/scripts/build_release_docx.sh`
    - `workflow/scripts/compare_versions.sh`
    - `workflow/scripts/postprocess_release.sh`
    - `workflow/scripts/postprocess_release_linux.sh`
- Validation:
  - `bash workflow/scripts/build_release_docx.sh --help`
  - `bash workflow/scripts/compare_versions.sh --help`
  - `bash workflow/scripts/postprocess_release.sh --help`
  - `bash workflow/scripts/postprocess_release_linux.sh --help`
  - `bash workflow/scripts/check_bundle_sync.sh`

## 2026-05-03 (postprocess helper extraction)

- Purpose: 在不改变外部 `postprocess` 契约的前提下，降低 Windows Word 终排实现的维护复杂度，为后续继续整理平台边界和审计逻辑做准备。
- Changes:
  - 更新 `tools/windows/postprocess_word_format.py`，把以下主流程步骤抽成独立 helper：
    - Word Application 打开/关闭
    - Word Document 打开/关闭
    - TOC placeholder 处理
    - 字段更新与目录更新
    - header/footer 应用
    - figure log 读取/映射/写回
    - 最终 superscript 审计与保存
  - 保持 `tools/postprocess_word_format.py` 兼容入口行为不变，仅验证其路由稳定性。
- Validation:
  - `python3 -m py_compile tools/windows/postprocess_word_format.py`
  - `python3 tools/postprocess_word_format.py --help`
  - `git diff --check`

## 2026-05-03 (powershell wrapper help-path hardening)

- Purpose: 让 `postprocess_release.ps1` 的帮助路径和 shell wrapper 一样可预期，避免在非典型 PowerShell 环境中先撞上编码或 Python launcher 假设。
- Changes:
  - 更新 `workflow/scripts/postprocess_release.ps1`：
    - 在控制台编码初始化前优先处理 `--help` / `-h`
    - Python launcher 探测增加 `python3`
    - 调用方式改为直接执行解析后的 launcher 字符串，避免把字符串按数组索引成单字符命令
- Validation:
  - `pwsh -NoProfile -File workflow/scripts/postprocess_release.ps1 --help`
  - `bash workflow/scripts/check_bundle_sync.sh`

## 2026-05-03 (selftest helper extraction)

- Purpose: 在不改变 `selftest` 回归契约的前提下，降低重复断言代码的维护成本，为后续继续整理 repo-level regression harness 做准备。
- Changes:
  - 更新 `tools/core/selftest.py`，新增共享 assertion helper：
    - `_record_assertion(...)`
    - `_record_path_exists_assertion(...)`
  - 先替换 fixture/workspace 阶段中的一小组低风险调用点，避免一次性重写整段 stage flow。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`

## 2026-05-03 (selftest helper extraction follow-up)

- Purpose: 在保持 bundle selftest 契约不变的前提下，继续压低 fixture/workspace 阶段中的重复断言样板代码，为后续继续维护 repo-level regression harness 降低成本。
- Changes:
  - 继续在 `tools/core/selftest.py` 中以共享 helper 替换低风险的重复 assertion + require 模式。
  - 当前仍避免一次性重写 stage flow，只做小批量替换并立即回归。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`

## 2026-05-03 (selftest helper extraction follow-up 2)

- Purpose: 在不改变 fixture/workspace stage 契约的前提下，继续以小批量方式收口 `selftest.py` 中的重复 assertion + require 模式。
- Changes:
  - 继续在 `tools/core/selftest.py` 中使用共享 assertion helper 替换低风险的重复代码块。
  - 当前仍保持“小改一批就跑一次完整 selftest”的节奏，不做一次性大重写。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`

## 2026-05-03 (selftest helper extraction follow-up 3)

- Purpose: 继续以小批量方式压低 fixture 图件断言段落中的重复样板，同时保持 bundle selftest 作为 repo-level workflow 安全网的行为契约不变。
- Changes:
  - 继续在 `tools/core/selftest.py` 中用共享 assertion helper 替换 fixture 中与 generic ER / PlantUML / runtime-related 图件断言相关的重复代码块。
  - 仍保持“替换一批 -> 立即跑一次完整 selftest”的节奏。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py`
  - `python3 tools/cli.py selftest`

## 2026-05-03 (template vs legacy residue audit)

- Purpose: 为公共 `workflow_bundle` 仓库补一份“哪些属于可保留模板能力、哪些属于旧项目残留”的持久化审计结果，避免后续维护时把领域模板和历史样本混为一谈。
- Changes:
  - 新增 `docs/repo_orientation/04-template-vs-legacy-audit.md`。
  - 在现有 `planning-with-files` 工件中补充：
    - `Phase 7` 已收尾
    - 新增并完成 `Phase 8: Legacy Residue Audit`
    - 明确后续优先清理顺序为 `extract.py` 真实证据常量、`page_screenshot_assets.py`、`writing.py` 领域偏置、`document_format.py` 学校模板下沉
- Validation:
  - `python3 tools/cli.py version`
  - `git diff --check`

## 2026-05-03 (legacy screenshot compatibility isolation)

- Purpose: 继续推进公共 `workflow_bundle` 仓库中的旧项目残留清理，但先保持行为不变，把 Chapter 5 旧截图 stem 兼容规则从正常主路径里显式隔离出来。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把旧 source stem 到 `selection_group` 的兼容映射改为显式 legacy helper。
  - 更新 `tools/core/extract.py`，把旧 screenshot stem 规则收口到单独的 legacy helper，而不再在 `_test_screenshot_profile()` 主体里直接堆叠大量兼容分支。
  - 当前不移除兼容性，只是先把“正常模板路径”和“旧样例 stem 兼容路径”分层。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (health-record screenshot contract loosening)

- Purpose: 在不改变 `health_record` 模板能力的前提下，继续降低 `extract.py` 对旧 screenshot filename 合同的硬依赖。
- Changes:
  - 更新 `tools/core/extract.py` 中 health-record 相关 evidence checks，使其既能识别旧 screenshot 文件名，也能识别语义等价的截图标题/描述文案。
  - 当前仍保留兼容性，但核心判断不再只认单一历史文件名。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (explicit chapter5 screenshot target filename support)

- Purpose: 继续降低 Chapter 5 截图 staging 对旧 source stem / legacy map 的反推依赖，让正常路径逐步转向“资产自己声明目标文件名”。
- Changes:
  - 更新 `tools/core/extract.py`，为 test-screenshot 资产新增 `workspace_filename` 字段。
  - 更新 `tools/core/page_screenshot_assets.py`，让 staging 优先使用资产显式提供的 `workspace_filename`，只有缺失时才回退到 selection-group、section 或 legacy stem 兼容逻辑。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (extraction-side chapter5 screenshot filename derivation)

- Purpose: 让 Chapter 5 截图的目标文件名尽量在资产抽取阶段就被确定，而不是继续主要依赖 staging 阶段的反推。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 selection-group / section 到目标文件名的规则暴露成可复用 helper。
  - 更新 `tools/core/extract.py`，在 test-screenshot profile 已知 `selection_group` 或 `section` 时，直接生成并写回 `workspace_filename`。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (domain-split screenshot contract cleanup)

- Purpose: 继续推进截图合同残留清理，在保持当前行为不变的前提下，把健康档案与溯源方向的截图命名/截图库规则边界显式化。
- Changes:
  - 更新 `tools/core/extract.py`，把 health-record Chapter 5 截图 profile 规则抽成独立 helper。
  - 更新 `tools/core/page_screenshot_assets.py`，把截图目标文件名规则拆成 health-record 与 traceability 两组子表，再合并导出给当前运行路径使用。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (section-to-selection-group screenshot naming cleanup)

- Purpose: 继续减少截图命名规则里的重复真源，让 Chapter 5 目标文件名尽量只在 selection-group 这一层定义。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把大部分 `section -> filename` 规则改成 `section -> selection_group -> filename`。
  - 当前仍保留少量纯兼容 section fallback，但多数正式路径已经不再直接重复文件名常量。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (traceability section fallback reduction)

- Purpose: 继续缩减 `page_screenshot_assets.py` 中仍然直接返回文件名的 traceability section fallback，让更多路径统一走 `selection_group` 真源。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 `5.4.2 仓储物流等流转记录实现` 与 `5.5.2 溯源码管理与状态控制实现` 这两类 section 也改成先映射到 `selection_group`，再统一解析目标文件名。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (final section fallback removal)

- Purpose: 继续压缩截图命名规则中的重复真源，把正常的 section 驱动路径彻底统一到 `selection_group`。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，将最后一处 direct `section -> filename` fallback 改为 `section -> selection_group -> filename`。
  - 当前正常 section 路径已经不再需要直接返回具体文件名。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (legacy stem domain split)

- Purpose: 继续推进 legacy 截图兼容残留的显式边界化，让仍保留的旧 stem fallback 也按业务域拆开。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 legacy screenshot stem 兼容表拆成 `health_record` 与 `traceability` 两组子表，再合并供当前兼容路径使用。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (first redundant legacy stem removal)

- Purpose: 在已经完成主路径收口后，开始真正缩减 legacy 截图兼容表本身。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除第一批与当前 `section -> selection_group -> filename` 路径结果完全重复的 legacy stem alias。
  - 当前仍保留其余兼容项，但这批开始从“纯结构整理”进入“实际缩表”。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (selection-group alias dedup)

- Purpose: 继续减少截图命名层的重复真源，不只压缩 section 和 legacy 层，也开始压缩 selection-group 层自身的重复文件名常量。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把第一批输出文件名完全相同的 `selection_group` 改成 alias 指向 canonical group。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove merged screenshot lookup tables)

- Purpose: 继续减少截图命名层的混合残留，不再把已经拆开的 domain 子表重新合并成一个平铺总表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 merged flat lookup tables，并让 helper 直接查询 `health_record` / `traceability` 子表。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove stale role-admin-default legacy alias)

- Purpose: 继续实际缩减 legacy 兼容层，并优先清掉那些已经与当前 canonical 路径不一致的旧 alias。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 `role-admin-default` 这一项 legacy alias，避免兼容层继续把它强行指向旧 dashboard 截图。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (split legacy screenshot helper by domain)

- Purpose: 继续推进兼容残留的显式边界化，让 `extract.py` 中剩余的 legacy screenshot stem 逻辑也按业务域拆开。
- Changes:
  - 更新 `tools/core/extract.py`，把剩余 legacy screenshot helper 拆成 `health_record` 与 `traceability` 两个子 helper，再由统一入口组合。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (canonicalize emitted screenshot selection groups)

- Purpose: 继续压缩截图命名层的历史别名，让 `extract.py` 直接产出 canonical `selection_group`，而不是依赖后续 alias 解析。
- Changes:
  - 更新 `tools/core/extract.py`，将第一批 alias 型 `selection_group` 改为直接输出 canonical group。
  - 更新 `tools/core/page_screenshot_assets.py`，清空对应已不再需要的 alias 表项。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove empty selection-group alias layer)

- Purpose: 在 canonical `selection_group` 已经成为唯一产出路径后，继续清掉不再承担职责的中间别名层。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除已经为空的 `selection_group` alias map，让 lookup 直接走 canonical domain maps。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove health-record legacy stem table)

- Purpose: 在 health-record 正常路径已经全部收敛到 canonical selection groups 和显式 `workspace_filename` 之后，开始真正移除该域的旧 stem 兼容表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 health-record 侧的 legacy screenshot stem compatibility table。
  - 当前剩余的 stem fallback 层只保留 traceability 侧兼容项。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove traceability legacy stem table)

- Purpose: 在 traceability 正常路径同样已经收敛到 canonical selection groups 和显式 `workspace_filename` 之后，继续移除该域的旧 stem 兼容表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 traceability 侧的 legacy screenshot stem compatibility table。
  - 当前 `page_screenshot_assets.py` 已不再保留 domain-specific stem fallback 表。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove dead legacy stem branch)

- Purpose: 在 legacy stem compatibility tables 已经移除后，继续清掉 `page_screenshot_assets.py` 中已经不可达的兼容分支。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 dead legacy stem helper 和 `legacy-source-stem` fallback 分支。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove redundant extract screenshot stem branches)

- Purpose: 在 staging 侧已经完成 metadata 驱动收口后，继续回头删掉 `extract.py` 中不再改变结果的旧 screenshot stem 识别分支。
- Changes:
  - 更新 `tools/core/extract.py`，删除第一批输出结果已与当前 canonical path 一致的 legacy screenshot stem 分支。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (convert remaining extract stem logic to rule tables)

- Purpose: 继续推进 screenshot stem 残留清理，但先把 `extract.py` 中剩余的兼容分支改成显式规则表，方便后续按条目稳定删除。
- Changes:
  - 更新 `tools/core/extract.py`，把剩余 legacy screenshot stem 识别逻辑从 `if` 链改为显式规则表与统一匹配 helper。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (externalize shared document-format profiles)

- Purpose: 开始做学校模板下沉，把 `legacy` / `cuit-undergrad-zh` 这类 profile 数据从运行时代码中抽到仓库共享配置源。
- Changes:
  - 新增 `workflow/configs/document-format-profiles.json`，作为共享 profile 数据源。
  - 更新 `tools/core/document_format.py`，从该 JSON 文件加载 profile。
  - 更新 `tools/windows/postprocess_word_format.ps1`，PowerShell 端也改为读取同一份 JSON，而不是继续维护第二份内联 profile 表。
- Validation:
  - `python3 -m py_compile tools/core/document_format.py`
  - `pwsh -NoProfile -File tools/windows/postprocess_word_format.ps1 -?`
  - `git diff --check`

## 2026-05-03 (first build_final_thesis_docx document-format accessor cleanup)

- Purpose: 开始对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，先收口重复的 `document_format` section 读取模式。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_document_format_section(...)`。
  - 用该 helper 替换第一批重复的 body/code_blocks/header_footer/page/headings/toc/captions 读取逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (second build_final_thesis_docx document-format accessor cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 headings 和 numbering 的重复 `document_format` 读取也收口掉。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_heading_format(...)` 与 `_numbering_format()`。
  - 用这两个 helper 收口：
    - 标题段落级别样式读取
    - 缺失配图占位时的 figure numbering style 读取
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (third build_final_thesis_docx normalization helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 caption / inline-reference 的格式化入口也收口成局部 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增：
    - `_normalize_figure_caption_text(...)`
    - `_normalize_table_caption_text(...)`
    - `_normalize_inline_reference_value(...)`
  - 用这些 helper 替换第一批重复的 `normalize_caption_text(..., _document_format())` 与 `normalize_inline_reference_text(..., _document_format())` 调用。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (fourth build_final_thesis_docx scalar accessor cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把零散的 scalar `document_format` 读取也逐步收口。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_document_format_scalar(...)`。
  - 用该 helper 收口 `template_body_style_source` 的读取与标准化。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (fifth build_final_thesis_docx template-style helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 donor/body-style 相关的复合条件判断也收口。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_use_template_body_styles()`。
  - 用该 helper 替换第一批重复的 `_using_template_docx() and not _use_workflow_body_styles()` 条件判断。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (sixth build_final_thesis_docx heading helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown Heading 1-4 的重复构造逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_markdown_heading_paragraph(...)`。
  - 用该 helper 替换 markdown 渲染循环里四段近乎重复的 Heading 1/2/3/4 段落构造代码。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (seventh build_final_thesis_docx template-anchor helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 donor/template body anchor 的重复移动逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_flush_to_template_anchor(...)`。
  - 用该 helper 替换中文摘要、英文摘要和目录阶段后重复的 anchor move 代码块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (eighth build_final_thesis_docx front-matter page helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把前置章节翻页与 anchor flush 的重复组合模式也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_advance_front_matter_page(...)`。
  - 用该 helper 替换中文摘要和英文摘要后的重复 page-break / anchor-flush / page-counter 逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (ninth build_final_thesis_docx abstract helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把中英文摘要页的重复装配逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_front_matter_abstract(...)`。
  - 用该 helper 替换中文摘要与英文摘要页的重复 title/body/keywords/page-advance 组合逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (tenth build_final_thesis_docx toc helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把目录前置页的重复装配逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_front_matter_toc(...)`。
  - 用该 helper 替换目录前置页的 inline 组装逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (tenth build_final_thesis_docx toc helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把目录前置页的重复装配逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_front_matter_toc(...)`。
  - 用该 helper 替换目录前置页的 inline 组装逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (ninth build_final_thesis_docx abstract helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把中英文摘要页的重复装配逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_front_matter_abstract(...)`。
  - 用该 helper 替换中文摘要与英文摘要页的重复 title/body/keywords/page-advance 组合逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (eighth build_final_thesis_docx front-matter page helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把前置章节翻页与 anchor flush 的重复组合模式也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_advance_front_matter_page(...)`。
  - 用该 helper 替换中文摘要和英文摘要后的重复 page-break / anchor-flush / page-counter 逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (seventh build_final_thesis_docx template-anchor helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 donor/template body anchor 的重复移动逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_flush_to_template_anchor(...)`。
  - 用该 helper 替换中文摘要、英文摘要和目录阶段后重复的 anchor move 代码块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (sixth build_final_thesis_docx heading helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown Heading 1-4 的重复构造逻辑也收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_markdown_heading_paragraph(...)`。
  - 用该 helper 替换 markdown 渲染循环里四段近乎重复的 Heading 1/2/3/4 段落构造代码。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (fifth build_final_thesis_docx template-style helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 donor/body-style 相关的复合条件判断也收口。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_use_template_body_styles()`。
  - 用该 helper 替换第一批重复的 `_using_template_docx() and not _use_workflow_body_styles()` 条件判断。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (fourth build_final_thesis_docx scalar accessor cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把零散的 scalar `document_format` 读取也逐步收口。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_document_format_scalar(...)`。
  - 用该 helper 收口 `template_body_style_source` 的读取与标准化。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (third build_final_thesis_docx normalization helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 caption / inline-reference 的格式化入口也收口成局部 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增：
    - `_normalize_figure_caption_text(...)`
    - `_normalize_table_caption_text(...)`
    - `_normalize_inline_reference_value(...)`
  - 用这些 helper 替换第一批重复的 `normalize_caption_text(..., _document_format())` 与 `normalize_inline_reference_text(..., _document_format())` 调用。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (second build_final_thesis_docx document-format accessor cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 headings 和 numbering 的重复 `document_format` 读取也收口掉。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_heading_format(...)` 与 `_numbering_format()`。
  - 用这两个 helper 收口：
    - 标题段落级别样式读取
    - 缺失配图占位时的 figure numbering style 读取
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (first build_final_thesis_docx document-format accessor cleanup)

- Purpose: 开始对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，先收口重复的 `document_format` section 读取模式。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_document_format_section(...)`。
  - 用该 helper 替换第一批重复的 body/code_blocks/header_footer/page/headings/toc/captions 读取逻辑。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`

## 2026-05-03 (externalize shared document-format profiles)

- Purpose: 开始做学校模板下沉，把 `legacy` / `cuit-undergrad-zh` 这类 profile 数据从运行时代码中抽到仓库共享配置源。
- Changes:
  - 新增 `workflow/configs/document-format-profiles.json`，作为共享 profile 数据源。
  - 更新 `tools/core/document_format.py`，从该 JSON 文件加载 profile。
  - 更新 `tools/windows/postprocess_word_format.ps1`，PowerShell 端也改为读取同一份 JSON，而不是继续维护第二份内联 profile 表。
- Validation:
  - `python3 -m py_compile tools/core/document_format.py`
  - `pwsh -NoProfile -File tools/windows/postprocess_word_format.ps1 -?`
  - `git diff --check`

## 2026-05-03 (neutralize default Fabric traceability query)

- Purpose: 开始清理 `writing.py` 中默认带出的 traceability 偏置，先从最低风险的 literature query 默认值下手。
- Changes:
  - 更新 `tools/core/writing.py`，将默认 Fabric 查询中的 `Hyperledger Fabric traceability audit` 替换为中性的 `Hyperledger Fabric consortium blockchain application`。
  - traceability 方向的查询仍保留在 theme/domain 条件分支中。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (neutralize default chapter-1 traceability framing)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 叙事偏置，先从最低风险的 Chapter 1 通用提示词下手。
- Changes:
  - 更新 `tools/core/writing.py`，将 Chapter 1 默认提示中的 “traditional ... traceability mechanisms” 改为更通用的 “traditional centralized or conventional mechanisms”，并补充多方信任、隐私、协作与问责等一般性约束。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (domain-condition chapter-1 section 1.1 prompt)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 叙事偏置，让 Chapter 1 的默认引导直接按项目 domain 分叉，而不是由所有 domain 共用一条折中句子。
- Changes:
  - 更新 `tools/core/writing.py`，为 Section 1.1 新增基于 `project_profile.metadata.domain_key` 的提示词 helper，并按 `traceability` / `health_record` / generic 分别输出不同默认表述。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (domain-condition default audit query)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit research query 也按 domain 与源文本条件分叉，而不是默认落到 `traceability`。
- Changes:
  - 更新 `tools/core/writing.py`，把默认 `blockchain audit traceability` 查询改为按 traceability / health-record / generic 三类条件分支生成不同 audit 查询。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (reduce chapter-level traceability preload)

- Purpose: 继续清理 `writing.py` 中对 traceability 的默认前置偏置，让章节主题更多依赖真实内容和 project profile，而不是在大多数核心章节里直接预装 `traceability`。
- Changes:
  - 更新 `tools/core/writing.py`，收紧 `CHAPTER_THEME_MAP` 中默认携带 `traceability` 的章节范围。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (reduce intro-chapter traceability preload)

- Purpose: 继续清理 `writing.py` 中对 traceability 的默认前置偏置，把绪论章节和 traceability-domain 专用提示词再往通用化方向收一步。
- Changes:
  - 更新 `tools/core/writing.py`，移除 `01-绪论.md` 默认 theme preload 中的 `traceability`。
  - 同时把 traceability-domain 的 Section 1.1 专用句子从 “traceability mechanisms” 调整为更宽泛的 “domain coordination and traceability approaches”。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow traceability keyword triggers)

- Purpose: 继续清理 `writing.py` 中会误把 generic 项目往 traceability 方向带偏的默认触发词。
- Changes:
  - 更新 `tools/core/writing.py`，从 `domain` / `audit` / `traceability` 关键词集合中移除过宽的 `trace` token。
  - 让 traceability 分类更多依赖 `traceability`、`溯源`、`supply chain`、`logistics`、`batch` 等更明确的语义词。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (tighten traceability query gating)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 traceability literature query 不再只因为 theme 命中就被整组带出。
- Changes:
  - 更新 `tools/core/writing.py`，为 traceability query bundle 增加更明确的 source-text token gating。
  - 只有在 `source_text` 中也出现更明确的 traceability-domain 信号时，才追加这组三条 traceability literature queries。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (remove sample-like prompt wording)

- Purpose: 继续清理 `writing.py` 中保留下来的模板化措辞，让默认提示词更像正式论文工作流指导，而不是样例模板提示。
- Changes:
  - 更新 `tools/core/writing.py`，把 Chapter 1 和 Chapter 6 默认 prompt lead 里的 `sample-like` 表述改成更中性的 `standard thesis` 说法。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (align chapter 6 selftest wording)

- Purpose: 在去除 `writing.py` 中的 `sample-like` 提示措辞后，让自测断言与当前正式工作流约束保持一致。
- Changes:
  - 更新 `tools/core/selftest.py` 中 `CHAPTER6_PACKET_EXPECTED` 的首条断言，改为匹配当前中性的 Chapter 6 prompt wording。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (align chapter 6 selftest wording)

- Purpose: 在去除 `writing.py` 中的 `sample-like` 提示措辞后，让自测断言与当前正式工作流约束保持一致。
- Changes:
  - 更新 `tools/core/selftest.py` 中 `CHAPTER6_PACKET_EXPECTED` 的首条断言，改为匹配当前中性的 Chapter 6 prompt wording。
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (neutralize remaining prompt coaching tone)

- Purpose: 继续清理 `writing.py` 默认提示中的样稿/教程口吻，让工作流提示更像正式章节合同而不是样例写法指导。
- Changes:
  - 更新 `tools/core/writing.py`，把 Chapter 1 和 Chapter 6 prompt lead 中残留的 “write it as” / “follow a ... pattern” 改成更中性的结构性约束表达。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (neutralize remaining prompt coaching tone)

- Purpose: 继续清理 `writing.py` 默认提示中的样稿/教程口吻，让工作流提示更像正式章节合同而不是样例写法指导。
- Changes:
  - 更新 `tools/core/writing.py`，把 Chapter 1 和 Chapter 6 prompt lead 中残留的 “write it as” / “follow a ... pattern” 改成更中性的结构性约束表达。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (remove sample-like prompt wording)

- Purpose: 继续清理 `writing.py` 中保留下来的模板化措辞，让默认提示词更像正式论文工作流指导，而不是样例模板提示。
- Changes:
  - 更新 `tools/core/writing.py`，把 Chapter 1 和 Chapter 6 默认 prompt lead 里的 `sample-like` 表述改成更中性的 `standard thesis` 说法。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow generic domain keyword bucket)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让通用 `domain` 主题不再混入明确的 traceability 语义词。
- Changes:
  - 更新 `tools/core/writing.py`，从通用 `domain` 关键词集合中移除 `traceability`、`溯源`、`supply chain`、`供应链`。
  - 这些词现在只保留在 dedicated `traceability` 语义线上。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow audit-side traceability gate)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit 侧的 traceability 判定与前面收紧过的 theme/query 逻辑保持一致。
- Changes:
  - 更新 `tools/core/writing.py`，从 audit-side traceability gate 中移除过于泛化的 `batch` token。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (tighten traceability query gating)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 traceability literature query 不再只因为 theme 命中就被整组带出。
- Changes:
  - 更新 `tools/core/writing.py`，为 traceability query bundle 增加更明确的 source-text token gating。
  - 只有在 `source_text` 中也出现更明确的 traceability-domain 信号时，才追加这组三条 traceability literature queries。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (narrow traceability keyword triggers)

- Purpose: 继续清理 `writing.py` 中会误把 generic 项目往 traceability 方向带偏的默认触发词。
- Changes:
  - 更新 `tools/core/writing.py`，从 `domain` / `audit` / `traceability` 关键词集合中移除过宽的 `trace` token。
  - 让 traceability 分类更多依赖 `traceability`、`溯源`、`supply chain`、`logistics`、`batch` 等更明确的语义词。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (reduce intro-chapter traceability preload)

- Purpose: 继续清理 `writing.py` 中对 traceability 的默认前置偏置，把绪论章节和 traceability-domain 专用提示词再往通用化方向收一步。
- Changes:
  - 更新 `tools/core/writing.py`，移除 `01-绪论.md` 默认 theme preload 中的 `traceability`。
  - 同时把 traceability-domain 的 Section 1.1 专用句子从 “traceability mechanisms” 调整为更宽泛的 “domain coordination and traceability approaches”。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (reduce chapter-level traceability preload)

- Purpose: 继续清理 `writing.py` 中对 traceability 的默认前置偏置，让章节主题更多依赖真实内容和 project profile，而不是在大多数核心章节里直接预装 `traceability`。
- Changes:
  - 更新 `tools/core/writing.py`，收紧 `CHAPTER_THEME_MAP` 中默认携带 `traceability` 的章节范围。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (domain-condition default audit query)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 偏置，让 audit research query 也按 domain 与源文本条件分叉，而不是默认落到 `traceability`。
- Changes:
  - 更新 `tools/core/writing.py`，把默认 `blockchain audit traceability` 查询改为按 traceability / health-record / generic 三类条件分支生成不同 audit 查询。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (domain-condition chapter-1 section 1.1 prompt)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 叙事偏置，让 Chapter 1 的默认引导直接按项目 domain 分叉，而不是由所有 domain 共用一条折中句子。
- Changes:
  - 更新 `tools/core/writing.py`，为 Section 1.1 新增基于 `project_profile.metadata.domain_key` 的提示词 helper，并按 `traceability` / `health_record` / generic 分别输出不同默认表述。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (neutralize default chapter-1 traceability framing)

- Purpose: 继续清理 `writing.py` 中默认带出的 traceability 叙事偏置，先从最低风险的 Chapter 1 通用提示词下手。
- Changes:
  - 更新 `tools/core/writing.py`，将 Chapter 1 默认提示中的 “traditional ... traceability mechanisms” 改为更通用的 “traditional centralized or conventional mechanisms”，并补充多方信任、隐私、协作与问责等一般性约束。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (neutralize default Fabric traceability query)

- Purpose: 开始清理 `writing.py` 中默认带出的 traceability 偏置，先从最低风险的 literature query 默认值下手。
- Changes:
  - 更新 `tools/core/writing.py`，将默认 Fabric 查询中的 `Hyperledger Fabric traceability audit` 替换为中性的 `Hyperledger Fabric consortium blockchain application`。
  - traceability 方向的查询仍保留在 theme/domain 条件分支中。
- Validation:
  - `python3 -m py_compile tools/core/writing.py`
  - `git diff --check`

## 2026-05-03 (convert remaining extract stem logic to rule tables)

- Purpose: 继续推进 screenshot stem 残留清理，但先把 `extract.py` 中剩余的兼容分支改成显式规则表，方便后续按条目稳定删除。
- Changes:
  - 更新 `tools/core/extract.py`，把剩余 legacy screenshot stem 识别逻辑从 `if` 链改为显式规则表与统一匹配 helper。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove redundant extract screenshot stem branches)

- Purpose: 在 staging 侧已经完成 metadata 驱动收口后，继续回头删掉 `extract.py` 中不再改变结果的旧 screenshot stem 识别分支。
- Changes:
  - 更新 `tools/core/extract.py`，删除第一批输出结果已与当前 canonical path 一致的 legacy screenshot stem 分支。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove dead legacy stem branch)

- Purpose: 在 legacy stem compatibility tables 已经移除后，继续清掉 `page_screenshot_assets.py` 中已经不可达的兼容分支。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 dead legacy stem helper 和 `legacy-source-stem` fallback 分支。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove traceability legacy stem table)

- Purpose: 在 traceability 正常路径同样已经收敛到 canonical selection groups 和显式 `workspace_filename` 之后，继续移除该域的旧 stem 兼容表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 traceability 侧的 legacy screenshot stem compatibility table。
  - 当前 `page_screenshot_assets.py` 已不再保留 domain-specific stem fallback 表。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove health-record legacy stem table)

- Purpose: 在 health-record 正常路径已经全部收敛到 canonical selection groups 和显式 `workspace_filename` 之后，开始真正移除该域的旧 stem 兼容表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 health-record 侧的 legacy screenshot stem compatibility table。
  - 当前剩余的 stem fallback 层只保留 traceability 侧兼容项。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove empty selection-group alias layer)

- Purpose: 在 canonical `selection_group` 已经成为唯一产出路径后，继续清掉不再承担职责的中间别名层。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除已经为空的 `selection_group` alias map，让 lookup 直接走 canonical domain maps。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (canonicalize emitted screenshot selection groups)

- Purpose: 继续压缩截图命名层的历史别名，让 `extract.py` 直接产出 canonical `selection_group`，而不是依赖后续 alias 解析。
- Changes:
  - 更新 `tools/core/extract.py`，将第一批 alias 型 `selection_group` 改为直接输出 canonical group。
  - 更新 `tools/core/page_screenshot_assets.py`，清空对应已不再需要的 alias 表项。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (split legacy screenshot helper by domain)

- Purpose: 继续推进兼容残留的显式边界化，让 `extract.py` 中剩余的 legacy screenshot stem 逻辑也按业务域拆开。
- Changes:
  - 更新 `tools/core/extract.py`，把剩余 legacy screenshot helper 拆成 `health_record` 与 `traceability` 两个子 helper，再由统一入口组合。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (remove stale role-admin-default legacy alias)

- Purpose: 继续实际缩减 legacy 兼容层，并优先清掉那些已经与当前 canonical 路径不一致的旧 alias。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 `role-admin-default` 这一项 legacy alias，避免兼容层继续把它强行指向旧 dashboard 截图。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (remove merged screenshot lookup tables)

- Purpose: 继续减少截图命名层的混合残留，不再把已经拆开的 domain 子表重新合并成一个平铺总表。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除 merged flat lookup tables，并让 helper 直接查询 `health_record` / `traceability` 子表。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (selection-group alias dedup)

- Purpose: 继续减少截图命名层的重复真源，不只压缩 section 和 legacy 层，也开始压缩 selection-group 层自身的重复文件名常量。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把第一批输出文件名完全相同的 `selection_group` 改成 alias 指向 canonical group。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (first redundant legacy stem removal)

- Purpose: 在已经完成主路径收口后，开始真正缩减 legacy 截图兼容表本身。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，删除第一批与当前 `section -> selection_group -> filename` 路径结果完全重复的 legacy stem alias。
  - 当前仍保留其余兼容项，但这批开始从“纯结构整理”进入“实际缩表”。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (legacy stem domain split)

- Purpose: 继续推进 legacy 截图兼容残留的显式边界化，让仍保留的旧 stem fallback 也按业务域拆开。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 legacy screenshot stem 兼容表拆成 `health_record` 与 `traceability` 两组子表，再合并供当前兼容路径使用。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (final section fallback removal)

- Purpose: 继续压缩截图命名规则中的重复真源，把正常的 section 驱动路径彻底统一到 `selection_group`。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，将最后一处 direct `section -> filename` fallback 改为 `section -> selection_group -> filename`。
  - 当前正常 section 路径已经不再需要直接返回具体文件名。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (traceability section fallback reduction)

- Purpose: 继续缩减 `page_screenshot_assets.py` 中仍然直接返回文件名的 traceability section fallback，让更多路径统一走 `selection_group` 真源。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 `5.4.2 仓储物流等流转记录实现` 与 `5.5.2 溯源码管理与状态控制实现` 这两类 section 也改成先映射到 `selection_group`，再统一解析目标文件名。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (section-to-selection-group screenshot naming cleanup)

- Purpose: 继续减少截图命名规则里的重复真源，让 Chapter 5 目标文件名尽量只在 selection-group 这一层定义。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把大部分 `section -> filename` 规则改成 `section -> selection_group -> filename`。
  - 当前仍保留少量纯兼容 section fallback，但多数正式路径已经不再直接重复文件名常量。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (domain-split screenshot contract cleanup)

- Purpose: 继续推进截图合同残留清理，在保持当前行为不变的前提下，把健康档案与溯源方向的截图命名/截图库规则边界显式化。
- Changes:
  - 更新 `tools/core/extract.py`，把 health-record Chapter 5 截图 profile 规则抽成独立 helper。
  - 更新 `tools/core/page_screenshot_assets.py`，把截图目标文件名规则拆成 health-record 与 traceability 两组子表，再合并导出给当前运行路径使用。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (extraction-side chapter5 screenshot filename derivation)

- Purpose: 让 Chapter 5 截图的目标文件名尽量在资产抽取阶段就被确定，而不是继续主要依赖 staging 阶段的反推。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把 selection-group / section 到目标文件名的规则暴露成可复用 helper。
  - 更新 `tools/core/extract.py`，在 test-screenshot profile 已知 `selection_group` 或 `section` 时，直接生成并写回 `workspace_filename`。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (explicit chapter5 screenshot target filename support)

- Purpose: 继续降低 Chapter 5 截图 staging 对旧 source stem / legacy map 的反推依赖，让正常路径逐步转向“资产自己声明目标文件名”。
- Changes:
  - 更新 `tools/core/extract.py`，为 test-screenshot 资产新增 `workspace_filename` 字段。
  - 更新 `tools/core/page_screenshot_assets.py`，让 staging 优先使用资产显式提供的 `workspace_filename`，只有缺失时才回退到 selection-group、section 或 legacy stem 兼容逻辑。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/page_screenshot_assets.py`
  - `git diff --check`

## 2026-05-03 (health-record screenshot contract loosening)

- Purpose: 在不改变 `health_record` 模板能力的前提下，继续降低 `extract.py` 对旧 screenshot filename 合同的硬依赖。
- Changes:
  - 更新 `tools/core/extract.py` 中 health-record 相关 evidence checks，使其既能识别旧 screenshot 文件名，也能识别语义等价的截图标题/描述文案。
  - 当前仍保留兼容性，但核心判断不再只认单一历史文件名。
- Validation:
  - `python3 -m py_compile tools/core/extract.py`
  - `git diff --check`

## 2026-05-03 (legacy screenshot compatibility isolation)

- Purpose: 继续推进公共 `workflow_bundle` 仓库中的旧项目残留清理，但先保持行为不变，把 Chapter 5 旧截图 stem 兼容规则从正常主路径里显式隔离出来。
- Changes:
  - 更新 `tools/core/page_screenshot_assets.py`，把旧 source stem 到 `selection_group` 的兼容映射改为显式 legacy helper。
  - 更新 `tools/core/extract.py`，把旧 screenshot stem 规则收口到单独的 legacy helper，而不再在 `_test_screenshot_profile()` 主体里直接堆叠大量兼容分支。
  - 当前不移除兼容性，只是先把“正常模板路径”和“旧样例 stem 兼容路径”分层。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract.py`
  - `git diff --check`

## 2026-04-17

- Purpose: 清理远端仓库中的项目残留，使公开仓库保持“通用论文工作流 bundle”定位，而不是某个具体项目的运行快照。
- Changes:
  - 清理 `README.md`、`workflow/README.md`、`workflow/07-current-project-execution-checklist.md`、`workflow/08-dual-platform-release.md`、`workflow/09-testing-and-regression.md` 中的项目化路径与措辞。
  - 将 `workflow/configs/current_project_manifest.json` 与 `workflow/configs/current_workspace.json` 收口为官方示例实例，不再使用真实项目快照。
  - 把 `docs/current_workflow_status_audit_2026-03-31.md` 改为历史说明文件，并新增 `docs/archive/README.md` 作为归档策略入口。
  - 修复 `tools/core/extract.py` 中的项目硬编码输出文案，改为按当前技术栈生成中性环境描述。
- Validation:
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `rg` 复查公开文档与代码中的项目残留关键词

## 2026-04-17 (versioning)

- Purpose: 为 bundle 建立正式版本号治理，避免只有零散 tag 和提交记录、却无法明确回答“当前是什么版本”。
- Changes:
  - 新增 `VERSION` 与 `CHANGELOG.md`。
  - 新增 `tools/core/bundle_version.py`，把版本号、tag、commit、dirty 状态收口成统一读取入口。
  - 为 CLI 增加 `version` 子命令与 `--version`。
  - 将 bundle version 写入 handoff、build/release/final/selftest summary。
  - 新增 `workflow/11-versioning-and-release.md`，明确 semver、tag 和发版流程。
- Validation:
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py version --json`
  - `python3 tools/cli.py --version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (pre-release audit)

- Purpose: 在 `v0.5.0-rc1` 推送前做最后一轮公开仓库一致性复核，修正文档中的旧版本口径，并把未发布提交的作者身份收口到仓库正式身份。
- Changes:
  - 修正 `workflow/11-versioning-and-release.md` 中仍残留的 `0.5.0-dev` 表述，统一为当前预发布版本 `0.5.0-rc1`。
  - 复核公开文档中的版本、tag 与项目化残留口径，确认当前 bundle 对外说明以 `VERSION` 和 semver 为准。
  - 将当前仓库本地 Git 身份与未发布提交作者统一为 `Geek_L <402116500@qq.com>`。
- Validation:
  - `rg` 定向扫描 `0.5.0-dev`、`0.5.0-rc1`、semver 与项目残留关键词
  - `python3 tools/cli.py version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (release notes)

- Purpose: 为 `v0.5.0-rc1` 补齐可对外引用的发布说明，并给后续 semver 版本建立固定的 release note 归档位置。
- Changes:
  - 新增 `docs/releases/README.md`，明确 release note 的目录用途、命名规则和使用边界。
  - 新增 `docs/releases/v0.5.0-rc1.md`，归档首个 semver 预发布版本的中文 release note。
  - 更新 `BUNDLE_MANIFEST.md`，把 `docs/releases/` 纳入公共 bundle 文档清单。
- Validation:
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (v0.5.0 release)

- Purpose: 将 `v0.5.0-rc1` 收口为 `workflow_bundle` 首个正式 semver 版本，并统一仓库中的正式版版本口径。
- Changes:
  - 将根目录 `VERSION`、`CHANGELOG.md` 与 `workflow/11-versioning-and-release.md` 的当前版本说明统一更新为 `0.5.0`。
  - 新增 `docs/releases/v0.5.0.md`，归档正式版 release note，并在 `docs/releases/README.md` 中登记。
  - 保留 `v0.5.0-rc1` 作为预发布历史说明与 tag，不覆盖、不移动。
- Validation:
  - `python3 tools/cli.py version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-18 (v0.5.1 release)

- Purpose: 以补丁版本修复 `latest_semver_tag` 在混合 tag 仓库中的误判问题，避免回改已发布的 `v0.5.0` 正式 tag。
- Changes:
  - 修复 `tools/core/bundle_version.py`，改为先过滤 semver tag 再按语义化版本规则选择最新 tag。
  - 将当前正式版本提升为 `0.5.1`，并新增 `docs/releases/v0.5.1.md` 记录补丁版 release note。
  - 保留 `v0.5.0` 与 `v0.5.0-rc1` 作为已发布历史版本，不重写既有 tag。
- Validation:
  - `python3 tools/cli.py version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-18 (v0.5.1 github release copy)

- Purpose: 为 `v0.5.1` 补充可直接粘贴到 GitHub Release 页面的简版发布文案，避免每次手工从仓库 release note 再二次整理。
- Changes:
  - 在 `docs/releases/v0.5.1.md` 中新增 “GitHub Release 页面文案” 区块，提供可直接复制的 Markdown 内容。
  - 保留原有仓库内 release note 结构，不替代详细版发布说明。
- Validation:
  - `git diff --check`

## 2026-04-18 (generic er fallback hardening)

- Purpose: 修复通用 `dbdia-er` E-R fallback 在多外键场景下生成重复关系名而导致干净 `release-build` 失败的问题，并补齐对应回归覆盖。
- Changes:
  - 更新 `tools/core/figure_assets.py`，将通用 E-R fallback 的关系命名从固定 `关联` 改为基于 `target/current table` 的稳定唯一标识，避免 `dbdia` 在多关系模型中报 `can not be defined again`。
  - 更新 `tools/core/selftest.py`，新增“多关系通用 E-R DSL 唯一性”断言，防止后续修改再次产出重复关系名。
  - 运行 `bash workflow/scripts/sync_root_compat.sh`，同步根目录兼容镜像，确保 bundle 自测与 release-preflight 不会因为镜像漂移误报失败。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/selftest.py`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `python3 tools/cli.py selftest`
  - `python3 tools/cli.py release-build --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name selftest_release.docx`
  - `python3 tools/cli.py release-verify --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name selftest_release.docx`

## 2026-04-18 (v0.5.2 release)

- Purpose: 以补丁版本正式发布通用 `dbdia-er` E-R fallback 稳定性修复，确保远端 `main`、`VERSION`、release note 和 semver tag 口径一致。
- Changes:
  - 将当前正式版本提升为 `0.5.2`，并更新 `CHANGELOG.md` 与 `workflow/11-versioning-and-release.md` 中的当前版本说明。
  - 新增 `docs/releases/v0.5.2.md`，记录本次补丁版发布说明与 GitHub Release 页面文案。
  - 更新 `docs/releases/README.md`，将 `v0.5.2` 纳入正式 release 归档清单。
- Validation:
  - `python3 tools/cli.py version`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-18 (chapter-3 plantuml workflow integration)

- Purpose: 将 PlantUML 纳入正式可重复生成链路，并修复当前环境默认 Java 8 无法直接运行 vendored PlantUML 的问题。
- Changes:
  - 扩展 `tools/core/figure_assets.py`，新增 `plantuml_figure_specs` 输入面、`plantuml` renderer、`.puml/.svg` 侧车产物写出，以及 Java 11+ 运行时自动选择逻辑。
  - 为 `dbdia-er` / `plantuml` 补充侧车存在性判定，避免输出 PNG 命中缓存时遗漏 `generated_src/` 中的源码与 SVG 侧车。
  - 扩展 `tools/core/selftest.py`，新增 PlantUML fixture 回归，验证 `prepare-figures` 能正确渲染 PNG、登记 `figure_map.renderer=plantuml` 并写出 `.puml/.svg`。
  - 更新 `workflow/README.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/templates/workspace-config.template.json`、`workflow/configs/current_workspace.json` 与 `vendor/README.md`，把 PlantUML 明确纳入正式 figure workflow contract。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/selftest.py`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (traditional UML use-case AI workflow template)

- Purpose: 将传统 UML 用例图从不符合论文规范的临时位图/演示路径迁移为“参考图 + 提示词约束”的 AI 可重复生成链路，并把该做法沉淀为通用 workflow 模板。
- Changes:
  - 复核一组本地 UML 教程材料并抽取共性规范，明确传统 UML 用例图必须满足：
    - 参与者使用小人 `Actor`
    - 用例使用椭圆
    - 系统边界使用带系统名的矩形框
    - 参与者位于边界外，用例位于边界内
    - 默认只保留普通关联线，不使用 `include` / `extend` / 泛化
  - 更新 `workflow/06-ai-prompt-guide.md`，新增 `4.8.1 传统 UML 用例图 AI 模板`，明确：
    - `diagram_type` 使用 `use_case`
    - 使用本地教程参考图作为 `reference_images`
    - 用 `prompt_override` 明确禁止角色矩形框、流程图箭头、彩色教程风格与额外说明框
    - 如果正文 Markdown 已显式写死图片路径，需要同步改到 AI 输出路径
  - 在工作区示例中验证 `ai_figure_specs` 能输出黑白论文风格的传统 UML 用例图。
  - 验证当某图号转由 AI 接管时，可通过关闭对应 `plantuml_figure_specs` 项避免 `prepare-figures` 再次覆盖。
- Validation:
  - `python3 tools/cli.py sync-workflow-assets --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2 --dry-run`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2`
  - `python3 tools/cli.py prepare-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-build --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name thesis-workspace_ai-usecase-check.docx`
  - `python3 tools/cli.py release-verify --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name thesis-workspace_ai-usecase-check.docx`
  - 已确认 `figure_map.3.2.renderer = ai-image`，并确认 `word_output/figure_insert_log.csv` 将 `图3-2` 插入自 `docs/images/generated_ai/fig3-2-ai.png`。

## 2026-04-18 (use-case straight-line constraint refinement)

- Purpose: 将“用例图关联线不得拐弯”沉淀为传统 UML 用例图 AI 模板的硬约束，避免 AI 在论文图中生成折线或回折连接。
- Changes:
  - 更新 `workflow/06-ai-prompt-guide.md` 的传统 UML 用例图模板，新增“所有关联线必须为单段直线，禁止折线、回折线、曲线”的明确要求。
  - 同步收紧工作区 `ai_figure_specs.3.2` 的 `style_notes` 与 `prompt_override`，强制：
    - 参与者到用例只能是一条单段直线
    - 可轻微打破绝对均匀网格，但不能为了对称而生成折线
    - 多参与者与多用例示例按同高关系布局，降低 AI 生成折线的概率
- Validation:
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2`
  - `python3 tools/cli.py release-build --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name thesis-workspace_ai-usecase-straight.docx`
  - `python3 tools/cli.py release-verify --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --output-name thesis-workspace_ai-usecase-straight.docx`

## 2026-04-18 (reference guide extraction workflow)

- Purpose: 把“直接把参考图喂给生图模型”的弱约束链路升级为“先抽取参考图规范 guide，再由 AI 生图消费 guide”的两阶段正式 workflow。
- Changes:
  - 新增 `tools/core/reference_guides.py`，实现：
    - `reference_extraction` 配置解析
    - `reference_guide_specs` 规范抽取
    - `prepare-reference-guides` 产物写出到 `docs/images/reference_guides/*.json|*.md`
    - guide 缓存与 `spec_hash` 校验
    - guide 缺失/过期时的阻断校验
  - 扩展 `tools/cli.py`，新增正式入口：
    - `python3 workflow_bundle/tools/cli.py prepare-reference-guides --config <workspace.json> [--guide <guide-name>] [--force] [--dry-run]`
  - 扩展 `tools/core/ai_image_generation.py`：
    - `ai_figure_specs.<fig>.reference_guides`
    - 生图 prompt 可消费 guide JSON 摘要
    - prompt manifest 记录 `reference_guides`
    - 当 guide JSON 缺失或相对当前 spec 已过期时，`prepare-ai-figures` / `release-preflight` 直接失败
  - 扩展 `tools/core/project_common.py`、`workflow/templates/workspace-config.template.json`、`workflow/configs/current_workspace.json` 与 `workflow/WORKSPACE_SPEC.md`，把 `reference_extraction` / `reference_guide_specs` 固化为正式 workspace contract。
  - 更新 `workflow/README.md`、`workflow/references/command-map.md`、`tools/README.md` 与 `workflow/06-ai-prompt-guide.md`，明确“guide 为主、reference_images 为辅”的推荐用法。
  - 扩展 `tools/core/selftest.py`，新增三类 fixture 回归：
    - `prepare-reference-guides --dry-run` 产物登记
    - `prepare-ai-figures` 在 guide 缺失时直接失败
    - `prepare-ai-figures` 在 guide 存在时把 `reference_guides` 正确写入 prompt manifest
- Validation:
  - `python3 -m py_compile tools/core/reference_guides.py tools/core/ai_image_generation.py tools/core/selftest.py tools/cli.py tools/core/project_common.py`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `python3 tools/cli.py selftest`
  - `python3 tools/cli.py prepare-reference-guides --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --guide uml_use_case_traditional_zh --dry-run`
  - `python3 tools/cli.py prepare-reference-guides --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --guide uml_use_case_traditional_zh`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2 --dry-run`
  - `python3 tools/cli.py sync-workflow-assets --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`

## 2026-04-18 (non-er reference-guide rollout)

- Purpose: 将 `reference_guides` 的正式用法从单一用例图扩展到非 ER 技术图全族，统一收口架构图、流程图、功能结构图的“冻结样图 -> 抽 guide -> AI 生图”链路，同时明确 `ER` 图继续保留 `dbdia-er` 确定性渲染路径。
- Changes:
  - 更新 `tools/core/reference_guides.py`：
    - 新增 `guide_type=function_structure` 的抽取重点提示
    - 收紧 `architecture` / `flowchart` 抽取提示
    - 明确“已验收样图只用于提炼图法，不把业务标签当通用规范”
  - 更新 `tools/core/selftest.py`，新增 `function_structure` guide 的 `prepare-reference-guides --dry-run` 回归。
  - 更新 `workflow/WORKSPACE_SPEC.md`、`workflow/README.md`、`tools/README.md`、`workflow/references/command-map.md` 与 `workflow/06-ai-prompt-guide.md`：
    - 推荐非 ER AI 技术图优先启用 `reference_guides`
    - 推荐先把 guide source 冻结到 `docs/images/reference_guides_src/`
    - 明确 `ER` 图通常继续走 `er_figure_specs + dbdia-er`
    - 新增传统分层架构图、传统流程图、传统系统功能结构图模板
  - 更新 `workflow/configs/current_workspace.json` 与 `workflow/templates/workspace-config.template.json`，新增稳定 guide source 的官方示例写法。
- Validation:
  - `python3 -m py_compile tools/core/reference_guides.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py prepare-reference-guides --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --dry-run`
  - `python3 tools/cli.py prepare-reference-guides --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --force`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2 --fig 4.1 --fig 4.3 --fig 4.4 --fig 4.5 --fig 5.1 --dry-run`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 5.1 --force`
  - `python3 tools/cli.py prepare-ai-figures --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json --fig 3.2 --fig 4.1 --fig 4.3 --fig 4.4 --fig 4.5 --fig 5.1`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py sync-workflow-assets --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /home/ub/xianyu/wurenji_work/workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-18 (workspace mutation hard isolation)

- Purpose: 把“新项目不要把配置和运行时状态混回公共 bundle”从约定升级为正式 CLI 硬约束，避免用户继续在 `current_workspace.json` 或 bundle 内 workspace 上执行变更型命令。
- Changes:
  - 更新 `tools/core/runtime_state.py`，新增 `workspace_mutation_safety` / `ensure_workspace_mutation_allowed`，并将以下条件统一判定为 blocked：
    - 配置文件为 `workflow/configs/current_workspace.json`
    - manifest 为 `workflow/configs/current_project_manifest.json`
    - `workspace_root` 仍落在 `workflow_bundle/` 仓库内
  - 将 `set-active-workspace`、`refresh-handoff`、`clear-lock` 以及所有走 workspace lock 的变更型命令接入统一阻断逻辑。
  - 更新 `tools/core/workspace_checks.py` 与 `tools/core/runtime_state.py` 的 handoff/resume 输出，显式暴露：
    - `workspace_mutation_safety`
    - `workspace_mutation_reason_codes`
    - 下一步应先执行 `intake` 创建独立 workspace
  - 更新 `tools/core/selftest.py`，新增 bundle 示例配置只读回归：
    - `resume` 可读但显示 blocked
    - `set-active-workspace` / `extract` 被直接拒绝
    - `check-workspace` 会把 mutation blocking 作为阻塞项输出
  - 更新 `workflow/README.md`、`workflow/MIGRATION.md`、`workflow/WORKSPACE_SPEC.md`、`workflow/references/command-map.md` 与 `workflow/07-current-project-execution-checklist.md`，把示例配置只读化与 in-repo workspace 阻断写入正式文档。
  - 更新 `.gitignore`，忽略 bundle 根目录 `docs/workflow/` 运行时状态产物，避免 handoff/execution log 被误纳入公开仓库。
- Validation:
  - `python3 -m py_compile tools/core/runtime_state.py tools/core/workspace_checks.py tools/cli.py tools/core/selftest.py`
  - `git diff --check`
  - `python3 tools/cli.py resume --config workflow/configs/current_workspace.json`
  - `python3 tools/cli.py set-active-workspace --config workflow/configs/current_workspace.json`
  - `python3 tools/cli.py extract --config workflow/configs/current_workspace.json`
  - `python3 tools/cli.py check-workspace --config workflow/configs/current_workspace.json`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (v0.6.1 release)

- Purpose: 将“bundle 示例配置变更阻断”作为正式补丁版发布，确保 `VERSION`、release note、semver tag 与中文里程碑 tag 一并收口，而不是只有代码提交没有版本标识。
- Changes:
  - 将当前正式版本从 `0.6.0` 提升为 `0.6.1`。
  - 更新 `VERSION`、`CHANGELOG.md`、`workflow/11-versioning-and-release.md` 与 `docs/releases/README.md` 的当前版本口径。
  - 新增 `docs/releases/v0.6.1.md`，归档本次补丁版 release note 与可直接粘贴到 GitHub Release 页面的简版文案。
  - 计划创建：
    - semver tag `v0.6.1`
    - 中文 tag `工作区硬隔离保护-20260418`
- Validation:
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py version --json`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-18 (version tag-existence clarification)

- Purpose: 修正 `version` 命令把“根据 `VERSION` 推导出的目标 tag”与“Git 仓库里真实存在的 tag”混为一谈的问题，避免发布前误判目标 semver tag 已存在，并同步修正文档中的旧版本口径。
- Changes:
  - 更新 `tools/core/bundle_version.py`，把版本读取结果拆分为：
    - `suggested_tag`
    - `tag_exists`
    - `tag_commit`
  - 更新 `tools/cli.py` 的 `version` 输出与 JSON 结构，使 CLI 能明确区分“建议发布的 tag”与“已存在的 tag”。
  - 更新 `tools/README.md`、`workflow/11-versioning-and-release.md`、`workflow/README.md`，把版本检查步骤改为先看 `suggested_tag`，再看 `tag_exists`。
  - 更新 `CHANGELOG.md` 与 release note，把这次 tag 语义澄清纳入 `0.6.0` 的正式版本说明。
- Validation:
  - `python3 -m py_compile tools/core/bundle_version.py tools/cli.py`
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py version --json`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`

## 2026-04-18 (v0.6.0 public release scope cleanup)

- Purpose: 将本轮围绕 `reference_guides`、PlantUML 与版本治理的改动收口为公共 `v0.6.0` 发版，同时剥离当前论文工作区的项目化默认值，避免将实例特例固化进 bundle。
- Changes:
  - 回退 `tools/core/build_final_thesis_docx.py` 中 chapter 3 的项目化默认图题回退，恢复 bundle 公共默认值。
  - 回退 `tools/core/chapter_profile.py` 中基于特定角色集合触发双需求图合同的逻辑，避免把单一工作区的章节合同误写成通用规则。
  - 将本地尚未发布的 `0.5.3` 草稿版本重定级为 `0.6.0`，统一更新 `VERSION`、`CHANGELOG.md`、`docs/releases/README.md`、`workflow/11-versioning-and-release.md` 与正式 release note。
  - 保留并发布本轮真正通用的能力：
    - `prepare-reference-guides`
    - `reference_extraction`
    - `reference_guide_specs`
    - `ai_figure_specs.<fig>.reference_guides`
    - `plantuml_figure_specs`
- Validation:
  - `python3 tools/cli.py version --json`
  - `bash workflow/scripts/sync_root_compat.sh`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-04-27 (generic core rebuild line)

- Purpose: 从 `v0.6.3` 干净基线重新收口一条不含学校模板专属能力的 generic core 线，为后续 companion 增量保留清晰边界。
- Changes:
  - 回迁通用 figure asset controls，包括静态图输入与 E-R 局部布局参数。
  - 回迁 generic donor DOCX 模式，包括 donor 前缀骨架保留、正文样式来源开关、reference-style Markdown 图片支持和 bookmark id 安全递增。
  - 回迁通用 release verification 规则，包括 duplicate bookmark id 检测、本地化引用错误字段检测、reference-style 图片校验与中文紧凑参考文献渲染。
  - 回迁 Windows 通用后处理中的引用错误字段检测，并补上通用两级图表编号约束。
  - 为 generic 分支新增 repo 级 purity guard，自测会直接阻断学校模板专属标记重新混入。
- Validation:
  - `python3 -m py_compile` 覆盖当前 generic 分支所有已改 Python 文件
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (eleventh build_final_thesis_docx front-matter completion helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 front matter 中剩余的“结束当前节、可选换页/分节、flush template anchor、页码状态前进”逻辑统一成一层共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_complete_front_matter_section(...)`。
  - 用该 helper 收口：
    - `_advance_front_matter_page(...)`
    - `_add_front_matter_toc(...)` 的结尾逻辑
  - 更新 `task_plan.md`，把 `Phase 11` 中已完成的 accessor-helper / first-validation 状态与真实进度对齐。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twelfth build_final_thesis_docx list helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown bullet list 和 numbered list 的重复段落构造逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_markdown_list_paragraph(...)`。
  - 用该 helper 收口 markdown 解析里两处重复的：
    - `List Bullet`
    - `List Number`
    段落创建、行距设置和 citation wiring。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirteenth build_final_thesis_docx figure helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown 图像路径里重复的 `FigureItem` 构造、插图和 `figures` 记录逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_append_figure_item(...)`。
  - 用该 helper 收口三处 markdown figure 插入路径中的重复链：
    - `FigureItem(...)`
    - `_add_image_with_caption(...)`
    - `figures.append(...)`
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (fourteenth build_final_thesis_docx code-image helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 rendered code-block image 的重复段落装配逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_code_image_paragraph(...)`。
  - 用该 helper 收口 code-image loop 中重复的：
    - paragraph formatting
    - rendered image scaling
    - `run.add_picture(...)`
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (fifteenth build_final_thesis_docx inline-markup cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 headings 和 table 路径里重复的 markdown-inline 清洗逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_strip_markdown_inline_markup(...)`。
  - 用该 helper 收口：
    - heading text 清洗
    - table caption 清洗
    - table header / cell 文本清洗
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (sixteenth build_final_thesis_docx body-paragraph helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown 解析里普通正文段落的重复装配逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_body_text_paragraph(...)`。
  - 用该 helper 收口普通正文段落路径中的：
    - paragraph creation
    - body paragraph format application
    - citation wiring
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (seventeenth build_final_thesis_docx reference-run helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把参考文献条目里重复的 run 样式设置收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_style_reference_run(...)`。
  - 用该 helper 收口参考文献路径中重复的：
    - `10.5pt`
    - `non-bold`
    - `SimSun/Times New Roman` run font wiring
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (eighteenth build_final_thesis_docx image-dimension helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 figure image 和 rendered code image 的重复显示尺寸计算逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增：
    - `_scaled_image_dimensions_mm(...)`
    - `_scaled_code_image_dimensions_mm(...)`
  - 用这两个 helper 收口重复的：
    - `Image.open(...)`
    - px-to-mm conversion
    - display scaling
  - 在这批改动里即时修复了一个变量名回归，确保最终验证前代码恢复一致。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (nineteenth build_final_thesis_docx table-cell helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把表格路径里重复的 cell paragraph/run 样式设置收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_apply_table_cell_styles(...)`。
  - 用该 helper 收口 `_add_table(...)` 中重复的：
    - cell vertical alignment
    - paragraph alignment and line spacing
    - run font styling
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twentieth build_final_thesis_docx caption helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 figure caption 和 table caption 的 styled paragraph 创建收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_caption_paragraph(...)`。
  - 用该 helper 收口：
    - `FigureCaption`
    - `TableCaption`
    两条 caption paragraph 创建路径。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-first build_final_thesis_docx references-file helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown 解析里 references-file 的重复判定收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_is_references_markdown(...)`。
  - 用该 helper 收口 parser 里重复的 `md_path.name == "REFERENCES.md"` 条件分支。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-second build_final_thesis_docx body-run style helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把表格路径里重复的 SimSun/Times body-run 样式设置收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_style_simsun_times_body_run(...)`。
  - 用该 helper 收口 `_apply_table_cell_styles(...)` 中重复的：
    - font size
    - bold flag
    - SimSun/Times font wiring
    - black run color
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-third build_final_thesis_docx reference-number helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把顶层参考文献编号收集逻辑从 `build()` 中收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_collect_reference_numbers(...)`。
  - 用该 helper 收口 `build()` 中重复的：
    - `REF_ENTRY_RE` scan
    - reference number set construction
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-fourth build_final_thesis_docx references-heading helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 references-section heading 检测从 markdown parser 中收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_has_reference_heading(...)`。
  - 用该 helper 收口 references 路径中重复的 `HEADING_RE` scan。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-fifth build_final_thesis_docx reference-match helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 references 路径里重复的 reference-entry 正则匹配收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_match_reference_entry(...)`。
  - 用该 helper 收口 references 路径中重复的：
    - `_add_reference_paragraph(...)`
    - parser gating
    - top-level reference-number collection
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-sixth build_final_thesis_docx references-flag cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown parser 中 references-file 的重复 helper 调用进一步收口到一个局部布尔量。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，在 `_parse_md_and_add(...)` 中引入局部 `is_references` 标志。
  - 用该标志替换附近多处重复的 `_is_references_markdown(md_path)` 调用。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-seventh build_final_thesis_docx heading-dispatch helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown parser 里 Heading 1/2/3/4 的 style dispatch 收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_heading_style_for_level(...)`。
  - 用该 helper 收口 parser 中重复的 Heading 1/2/3/4 style-selection 分支。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-eighth build_final_thesis_docx list-detection helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown parser 中无序/有序列表的重复判定逻辑收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增：
    - `_is_unordered_list_item(...)`
    - `_match_numbered_list_item(...)`
  - 用这两个 helper 收口 parser 中重复的 list-item detection 条件。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (twenty-ninth build_final_thesis_docx table-start helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown parser 中重复的 table-start 判定收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_starts_markdown_table(...)`。
  - 用该 helper 收口 parser 中重复的 `TABLE_ROW_RE + TABLE_SEP_RE` 起始判定。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirtieth build_final_thesis_docx fenced-code helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 markdown parser 中重复的 fenced-code delimiter 判定收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_is_fenced_code_delimiter(...)`。
  - 用该 helper 收口 parser 中重复的 triple-backtick 检测。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-first build_final_thesis_docx front-matter body helper reuse)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把 front-matter abstract body 的段落装配复用到现有共享 helper 上。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，让 `_add_front_matter_abstract(...)` 复用 `_add_body_text_paragraph(...)`。
  - 这样 abstract body 渲染不再单独 open-code paragraph creation 与 body-format application。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-second build_final_thesis_docx keywords helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把中英文摘要关键词段落的重复装配收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_keywords_paragraph(...)`。
  - 用该 helper 收口 `_add_keywords_cn(...)` 与 `_add_keywords_en(...)` 的重复 paragraph/run 构造，同时保留中英文标签样式差异。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-third build_final_thesis_docx exact-line-spacing paragraph helper cleanup)

- Purpose: 继续对 `tools/core/build_final_thesis_docx.py` 做低风险结构瘦身，把几处“小段落 + 精确行距”的重复装配收口成共享 helper。
- Changes:
  - 更新 `tools/core/build_final_thesis_docx.py`，新增 `_add_exact_line_spacing_paragraph(...)`。
  - 用该 helper 收口 `_add_keywords_paragraph(...)` 与 `_add_markdown_list_paragraph(...)` 的 paragraph 创建与精确行距设置。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-fourth build_final_thesis_docx markdown-rules module split)

- Purpose: 不再继续只做零碎 helper 收口，而是开始对 `tools/core/build_final_thesis_docx.py` 做第一刀真实模块拆分，把纯 markdown/reference 规则层从主构建器里剥离出去。
- Changes:
  - 新增 `tools/core/docx_markdown_rules.py`。
  - 将 markdown/reference regex 常量与纯 parser-rule helpers 抽到新模块中。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为 import 并复用这些规则与 helpers。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-fifth build_final_thesis_docx markdown-rules module expansion)

- Purpose: 继续把 `tools/core/build_final_thesis_docx.py` 里的纯文本规则层从主构建器中剥离，不只停在 markdown/reference 基础判定，还把 abstract/caption-numbering 这类文本扫描逻辑也并入规则模块。
- Changes:
  - 更新 `tools/core/docx_markdown_rules.py`，新增：
    - `_validate_two_level_figure_table_line(...)`
    - `_read_markdown_abstract(...)`
  - 更新 `tools/core/build_final_thesis_docx.py`，让 workspace/docx caption 校验与 abstract-file 解析改走已拆出的规则模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-sixth build_final_thesis_docx references module split)

- Purpose: 继续把 `tools/core/build_final_thesis_docx.py` 里还能自成一组的职责簇整体迁出，这一轮锁定 references/bookmark/footer/citation-field 这条线，不再停留在局部 helper 收口。
- Changes:
  - 新增 `tools/core/docx_references.py`。
  - 将 reference paragraph rendering、bookmark insertion、REF field generation、superscript cite fallback、page-number footer wiring 等逻辑迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 references 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py tools/core/docx_references.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-seventh build_final_thesis_docx front-matter module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 front-matter 组装层，把标题、关键词、摘要页流程、目录页流程从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_front_matter.py`。
  - 将 title rendering、keyword paragraph rendering、abstract page assembly、toc assembly 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 front-matter 模块。
  - 添加本地 `_add_doc_title(...)` wrapper，修正 parser 里“参考文献”标题插入与新 title 接口之间的兼容关系。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-eighth build_final_thesis_docx blocks module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 image/table/code-block rendering 这条线，把正文块渲染层从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_blocks.py`。
  - 将 image dimension scaling、caption paragraph creation、figure append flow、code-image paragraph rendering、markdown table rendering 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 blocks 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py tools/core/docx_blocks.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (thirty-ninth build_final_thesis_docx template-mode module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 template-docx / donor preparation 这条线，把模板内容起点发现、anchor 准备、节点回插、相关辅助函数从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_template_mode.py`。
  - 将 template content-start detection、template body preparation、appended-node relocation、paragraph clearing、style-color helper 等迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 template-mode 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py tools/core/docx_blocks.py tools/core/docx_template_mode.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (fortieth build_final_thesis_docx formatting module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 document-format / page-style scaffolding 这条线，把页面、页眉页脚、样式、body-format、run/style-font helpers 从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_formatting.py`。
  - 将 header/footer setup、page setup、style configuration、body paragraph formatting、zoom/update-fields helpers、run/style font/color helpers 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 formatting 模块。
  - 修正 builder 与 references 回调接口，使新的 formatting 签名在 template-backed 路径下也保持一致。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py tools/core/docx_blocks.py tools/core/docx_template_mode.py tools/core/docx_formatting.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-first build_final_thesis_docx assets module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 image preprocessing / markdown asset resolution 这条线，把图片预处理与路径解析从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_assets.py`。
  - 将 processed image generation 与 markdown image path resolution 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 assets 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py tools/core/docx_blocks.py tools/core/docx_template_mode.py tools/core/docx_formatting.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-second build_final_thesis_docx parser module initial split)

- Purpose: 开始对主 builder 剩余的 parser-adjacent 逻辑动真拆，不再让所有 markdown parser 边界逻辑继续堆在 `build_final_thesis_docx.py` 里。
- Changes:
  - 新增 `tools/core/docx_parser.py`。
  - 先迁出 reference-number collection 与 numbered-figure override resolution 这两块 parser-side helper。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 parser 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_markdown_rules.py tools/core/docx_references.py tools/core/docx_front_matter.py tools/core/docx_blocks.py tools/core/docx_template_mode.py tools/core/docx_formatting.py tools/core/docx_parser.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-third build_final_thesis_docx codeblocks module split)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定 code-image generation / text-code rendering 这条线，把代码块渲染 runtime 从主 builder 中剥离出去。
- Changes:
  - 新增 `tools/core/docx_codeblocks.py`。
  - 将 rendered code-image generation 与 text-code block rendering 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为调用已拆出的 codeblocks 模块。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-fourth build_final_thesis_docx table-helper migration into blocks module)

- Purpose: 继续收紧 `docx_blocks.py` 的边界，把主 builder 里残留的 table-border / three-line-table 细节也并入 blocks 层，不让表格渲染职责继续分裂在两个文件里。
- Changes:
  - 更新 `tools/core/docx_blocks.py`，吸收 `_set_border(...)`、`_set_cell_border(...)`、`_clear_table_style(...)`、`_apply_three_line_table(...)`。
  - 更新 `tools/core/build_final_thesis_docx.py`，删除对应内联实现并改为复用 blocks 模块导出的 helper。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-fifth build_final_thesis_docx text module integration)

- Purpose: 继续沿“整组职责簇”推进真实拆分，这一轮锁定共享 text-rendering 这条线，把 heading/list/body/reference text 渲染层从主 builder 中剥离出来。
- Changes:
  - 新增 `tools/core/docx_text.py`。
  - 将 markdown heading paragraph、list paragraph、body paragraph、reference run styling、inline cite text wiring 迁入新模块。
  - 更新 `tools/core/build_final_thesis_docx.py`，改为通过 `docx_text.py` 完成对应文本层调用，并补齐 front-matter body callback 的新接口。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-sixth build_final_thesis_docx live parser-path switch)

- Purpose: 不再只迁移 parser 周边 helper，而是把主 builder 的**实际 markdown parser 控制流**切换到 `docx_parser.py`，让外提的 parser 模块真正成为运行时主路径。
- Changes:
  - 扩展 `tools/core/docx_parser.py`，新增 `ParserContext` 与完整 `_parse_md_and_add(...)`。
  - 更新 `tools/core/build_final_thesis_docx.py`，在 `build()` 中组装 `ParserContext`，并让章节循环直接调用外提后的 parser 模块。
  - 将原主文件中的 `_parse_md_and_add(...)` 改名为 `_parse_md_and_add_legacy(...)`，避免覆盖新导入的主路径。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-seventh build_final_thesis_docx legacy parser removal)

- Purpose: 在 live parser-path 已经稳定运行之后，清掉主 builder 中过渡期遗留的旧 inline parser 实现，避免双份 parser 逻辑继续长期共存。
- Changes:
  - 删除 `tools/core/build_final_thesis_docx.py` 中旧的 `_parse_md_and_add_legacy(...)` 实现。
  - 现在 markdown parser 控制流只保留 `tools/core/docx_parser.py` 这一条运行路径。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-eighth build_final_thesis_docx dead-helper cleanup)

- Purpose: 在主要职责已经迁出到专门模块之后，清掉主 builder 中已经完全失去调用面的残留 helper，避免“模块拆出去了但旧实现还挂着”继续增加认知负担。
- Changes:
  - 删除 `tools/core/build_final_thesis_docx.py` 中不再被引用的 `_code_block_render_mode(...)`、`_set_cell_shading(...)`、`_set_table_borders_half_pt(...)`。
  - 保持运行路径不变，仅清理已死代码。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (forty-ninth build_final_thesis_docx unused-import cleanup)

- Purpose: 在 live runtime path 已经稳定切到分层模块之后，清掉主 builder 里已经不再参与运行的 import 依赖，进一步压缩 orchestration 文件噪音。
- Changes:
  - 删除 `tools/core/build_final_thesis_docx.py` 中一批已无运行路径的 imports，包括旧 parser 常量/辅助函数、旧 code renderer 依赖、以及若干不再直接参与主 builder 执行的类型/常量引用。
  - 不改变运行逻辑，仅收紧主文件依赖面。
- Validation:
  - `python3 -m py_compile tools/core/build_final_thesis_docx.py tools/core/docx_assets.py tools/core/docx_blocks.py tools/core/docx_codeblocks.py tools/core/docx_formatting.py tools/core/docx_front_matter.py tools/core/docx_markdown_rules.py tools/core/docx_parser.py tools/core/docx_references.py tools/core/docx_template_mode.py tools/core/docx_text.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (phase16 extract non-screenshot asset builder split)

- Purpose: 完成 `Phase 16`，把 `tools/core/extract.py` 剩余最大的非截图 asset builder 主链迁出主文件，让 extractor 真正收口为 orchestrator + pack assembly。
- Changes:
  - 新增 `tools/core/extract_assets.py`。
  - 将 asset schema/id helper、API table builder、database builder、traceability design-table builder、blockchain builder、test-asset builder、code-asset builder 迁入新模块。
  - 更新 `tools/core/extract.py`，使 live runtime path 通过 `core.extract_assets` 承接这些 builder。
  - 删除 `tools/core/extract.py` 中对应的旧 inline non-screenshot builder 实现，完成 live handoff。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_assets.py tools/core/extract_screenshots.py tools/core/selftest.py tools/cli.py`
  - `PYTHONPATH=tools python3 - <<'PY' ... import core.extract ...`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (phase17 chapter5 screenshot contract cleanup)

- Purpose: 完成 `Phase 17`，把 Chapter 5 页面截图命名/落盘路径收口为清晰的 contract surface，让 canonical `workspace_filename` / `selection_group` 成为正式路径，并把 fallback 路径显式暴露出来。
- Changes:
  - 重写 `tools/core/page_screenshot_assets.py` 为 canonical registry + derived indexes + unified resolver 的结构。
  - 新增 `resolve_chapter5_workspace_target(...)`，统一返回 `filename`、`workspace_relpath`、`name_source`、`is_fallback`、`warning`。
  - 更新 `tools/core/extract_screenshots.py`，让 test-screenshot profile 的 `workspace_filename` 通过统一 resolver 派生。
  - 更新 `tools/core/selftest.py`，为 Chapter 5 staged screenshot 结果增加 contract-level 断言，并禁止 required page screenshots 退回 slug fallback。
- Validation:
  - `python3 -m py_compile tools/core/page_screenshot_assets.py tools/core/extract_screenshots.py tools/core/writing.py tools/core/figure_assets.py tools/core/selftest.py tools/cli.py`
  - `PYTHONPATH=tools python3 - <<'PY' ... from core.page_screenshot_assets import resolve_chapter5_workspace_target ...`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (phase18 extract pack-tail split)

- Purpose: 完成 `Phase 18`，把 `tools/core/extract.py` 剩余的 material-pack section assembly、validation 与 markdown render tail 从主文件中剥离出去，让 extractor 真正收口为 discovery/extraction orchestrator。
- Changes:
  - 新增 `tools/core/extract_pack_tail.py`，承接：
    - section `summary/evidence/assets` 规范化
    - asset-bucket merge / dedupe
    - `validation.asset_counts` 统计
    - material pack validation issue 组装
    - `material_pack` assembly
    - `material_pack.md` / `source_inventory.md` / `missing_items.md` rendering
  - 更新 `tools/core/extract.py`，使 `run_extract(...)` 通过新模块完成 pack-tail 组装与 markdown 输出，同时保持现有 `material_pack.json` 顶层合同和 section key 集合不变。
  - 更新 `tools/core/selftest.py`，为 fixture 增加以下 contract-level 断言：
    - `docs/materials/material_pack.md` 仍会生成
    - `docs/materials/source_inventory.md` 仍会生成
    - `docs/materials/missing_items.md` 仍会生成
    - fixture `material_pack["sections"]` 仍保持 `MATERIAL_SECTION_ORDER`
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_pack_tail.py tools/core/selftest.py tools/core/writing.py tools/core/scaffold.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase20 screenshot profile extraction)

- Purpose: 把 `extract_screenshots.py` 里剩余的 Chapter 5 test-screenshot profile 知识抽成显式数据层，同时保持现有 `workspace_filename`、`selection_group`、Chapter 5 输出文件名与下游 staged screenshot contract 不变。
- Changes:
  - 新增 `tools/core/extract_screenshot_profiles.py`。
  - 将以下内容迁入新模块：
    - canonical health-record screenshot profile data
    - legacy health-record compatibility rules
    - legacy traceability compatibility rules
    - canonical/legacy screenshot profile lookup helpers
  - 更新 `tools/core/extract_screenshots.py`，让 `test_screenshot_profile(...)` 只保留：
    - base default profile
    - canonical/legacy profile merge
    - `resolve_chapter5_workspace_target(...)` 调用
    - 最终 `workspace_filename` 产出
  - 保持 `tools/core/page_screenshot_assets.py` 继续作为 canonical Chapter 5 filename/section resolver，不调整现有输出文件名或 fallback 语义。
- Validation:
  - `python3 -m py_compile tools/core/extract_screenshots.py tools/core/extract_screenshot_profiles.py tools/core/page_screenshot_assets.py tools/core/writing.py tools/core/selftest.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase21 writing traceability de-bias)

- Purpose: 完成 Phase 21，继续收紧 `writing.py` 中剩余的 generic-default traceability 偏置，同时保持显式 `traceability` domain 项目的专用行为。
- Changes:
  - 更新 `tools/core/writing.py`，收紧 `CHAPTER_THEME_MAP` 中默认预载的 `audit` 主题范围，避免 generic-default 章节过早带入审计/溯源语气。
  - 更新 generic audit query 路径，使非 traceability 项目落到更中性的 accountability/audit 查询表达，而不是继续沿旧 traceability 审计表述延伸。
  - 更新 `Section 1.1` 的 traceability-domain 专用提示词，使其仍只对 `traceability` 项目生效，但措辞更明确指向产品追溯协同模型而不是沿用更宽泛的旧残留表述。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/writing_packets.py tools/core/writing_diagnostics.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase22 planning recut for extract core boundary cleanup)

- Purpose: 把之前散落在 `findings.md` 里的“下一步维护项”正式收拢成一个明确的下一阶段，而不是继续靠 freeform 风险列表指导后续开发。
- Changes:
  - 更新 `task_plan.md`，新增 `Phase 22: Extract Core Boundary Cleanup` 并将其设为当前活动阶段。
  - 更新 `progress.md` 与 `findings.md`，明确 Phase 22 的目标是：
    - 继续收紧 `tools/core/extract.py`
    - 只抽 discovery / doc parsing / synthesis helper 簇
    - 保持 `extract.py` 作为稳定 orchestrator/export surface
    - 不在这一阶段扩大到 domain data 重组或外部合同变化
- Validation:
  - planning-only recut; no code-path change performed in this step

## 2026-05-04 (phase22 extract discovery helper split)

- Purpose: 开始落地 Phase 22，把 `tools/core/extract.py` 中剩余的 discovery / doc parsing / synthesis helper 簇抽到独立模块，同时保持 `extract.py` 作为稳定 orchestrator/export surface。
- Changes:
  - 新增 `tools/core/extract_discovery.py`。
  - 将以下 helper 簇迁入新模块：
    - path/doc discovery helpers
    - markdown line/section/list/table parsing helpers
    - interface/database/chaincode doc parsing helpers
    - summary/evidence text shaping helpers
  - 更新 `tools/core/extract.py`，通过本地 alias 回接这些 helper，尽量缩小调用点差异。
  - 保留 `_make_asset(...)`、repo-source extraction helpers 和 `run_extract(...)` 在主文件中，不在本批扩大到 data/contract 重组。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_discovery.py tools/core/extract_sources.py tools/core/extract_summaries.py tools/core/extract_assets.py tools/core/extract_pack_tail.py tools/core/extract_screenshots.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase22 extract source-scan helper split)

- Purpose: 继续沿 Phase 22 的低风险边界推进，把 `extract.py` 中与 repo/source 扫描直接相关的一簇 helper 再抽到单独模块中，同时保持 `run_extract(...)` 与输出合同不变。
- Changes:
  - 新增 `tools/core/extract_sources.py`。
  - 将以下 helper 迁入新模块：
    - document text loading
    - frontend page scanning
    - backend API scanning
    - SQL table scanning
    - Solidity contract scanning
    - Fabric chaincode scanning
  - 更新 `tools/core/extract.py`，通过本地 alias 回接这些 helper，继续保留主文件中的 orchestration、role/domain synthesis、summary assembly、section assembly 与最终写出逻辑。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_discovery.py tools/core/extract_sources.py tools/core/extract_summaries.py tools/core/extract_assets.py tools/core/extract_pack_tail.py tools/core/extract_screenshots.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase22 extract summary-synthesis helper split)

- Purpose: 继续沿 Phase 22 的低风险边界推进，把 `extract.py` 中剩余的 role/flow/deployment/demo summary synthesis 簇抽到独立模块中，同时保持 `run_extract(...)` 与当前输出合同稳定。
- Changes:
  - 新增 `tools/core/extract_summaries.py`。
  - 将以下 helper 迁入新模块：
    - role extraction / normalization
    - role-matrix row synthesis
    - business-flow summary/evidence synthesis
    - deployment/runtime summary/evidence synthesis
    - demo/test evidence summary synthesis
  - 更新 `tools/core/extract.py`，通过本地 alias 回接这些 helper，并删除主文件中的旧 inline summary-synthesis 实现。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extract_discovery.py tools/core/extract_sources.py tools/core/extract_summaries.py tools/core/extract_assets.py tools/core/extract_pack_tail.py tools/core/extract_screenshots.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (post-phase24 extract top-level pipeline three-layer split)

- Purpose: 继续把 `extract.py` 从仍承载完整 `run_extract(...)` 顶层 pipeline 的大文件收成更薄的 orchestrator，同时保持 material-pack JSON/MD 合同稳定。
- Changes:
  - 新增 `tools/core/extraction/section_inputs.py`。
  - 将 `run_extract(...)` 中的 section-summary / evidence-input synthesis 迁入新模块，包括：
    - document/source path resolution
    - document text loading / prioritized doc selection
    - frontend/backend/database/blockchain extraction inputs
    - role / flow / deployment / demo synthesis inputs
    - objective / architecture / roles / database / blockchain summaries
    - domain-key / normalized-role shaping
  - 新增 `tools/core/extraction/asset_pipeline.py`。
  - 将 `run_extract(...)` 中的 asset-family gathering orchestration 迁入新模块，包括：
    - visual assets
    - derived diagrams
    - technology / role / API / database / blockchain assets
    - traceability-only Chapter 4 design assets
    - test assets
    - code assets
    - extracted code assets from code-evidence pack
  - 新增 `tools/core/extraction/pack_emission.py`。
  - 将 `run_extract(...)` 中的 final section assembly / material-pack emission 迁入新模块，包括：
    - final section dict shaping
    - material-pack metadata assembly
    - `material_pack.json`
    - `material_pack.md`
    - `source_inventory.md`
    - `missing_items.md`
  - 更新 `tools/core/extract.py`，使 `run_extract(...)` 仅保留三层 orchestration 壳，并删除已被 `core.extraction.assets` 覆盖的死 local `_make_asset(...)` 定义。
- Validation:
  - `python3 -m py_compile tools/core/extract.py tools/core/extraction/section_inputs.py tools/core/extraction/asset_pipeline.py tools/core/extraction/pack_emission.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (post-phase24 writing citation-orchestrator facade cleanup)

- Purpose: 继续收齐 `writing.py` 的 command-facing façade pattern，但只做最小必要的一步，不再扩大到新的大块迁出。
- Changes:
  - 新增 `tools/core/authoring/citation_orchestrator.py`。
  - 将 `run_normalize_citations(...)` 的顶层 orchestration 迁入新模块，包括：
    - workspace context loading
    - writing path resolution
    - registry loading
    - citation normalization dispatch
    - output path return shaping
  - 更新 `tools/core/writing.py`，使 `run_normalize_citations(...)` 变成薄 wrapper，并与其余 `run_*` authoring façade 形态保持一致。
- Validation:
  - `python3 -m py_compile tools/core/writing.py tools/core/authoring/citation_orchestrator.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (workflow generalization batch1 defaults kickoff)

- Purpose: 正式开始 workflow 泛化实施，先做最小安全的第 1 批默认偏置清理，只改默认生成值与 intake 推断，不提前碰章节合同与后续生成主链。
- Changes:
  - 在 `tools/core/shared/project_common.py` 中新增中性默认常量：
    - `DEFAULT_PROJECT_TYPE = "general-system"`
    - `DEFAULT_CHAPTER_TEMPLATE_PROFILE = "general-system"`
    - `DEFAULT_KEYWORDS_CN_GENERIC`
    - `DEFAULT_KEYWORDS_EN_GENERIC`
  - 将 `build_workspace_config(...)` 默认脚手架 profile 从 `blockchain-fullstack` 改为 `general-system`。
  - 将生成 workspace 的默认关键词从 FISCO/健康档案/区块链偏置改为中性系统项目关键词。
  - 在 `tools/core/intake.py` 中：
    - 让 manifest 默认 `project_type` 改为 `general-system`
    - 将“无明显链信号时”的占位默认链从 `fisco` 调整为 `fabric`
    - 把 intake 报告理由改成“lower-assumption blockchain placeholder”，避免继续把 FISCO 当天然默认链
  - 更新模板：
    - `workflow/templates/project-manifest.template.json`
    - `workflow/templates/workspace-config.template.json`
    使其与新的中性默认值保持一致。
- Notes:
  - 这一轮没有删除 blockchain 支持，只是停止把 blockchain/FISCO 作为默认项目画像。
  - `chain_platform` 的进一步去中心化以及 `missing_inputs` 去偏，将放到后续 Batch 2 连同 intake/extract schema 一起处理。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/intake.py tools/core/shared/project_common.py tools/cli.py`
  - `python3 -m json.tool workflow/templates/project-manifest.template.json`
  - `python3 -m json.tool workflow/templates/workspace-config.template.json`
  - `python3 tools/cli.py version`
  - `python3 tools/cli.py reference-library --summary`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (workflow generalization batch2 intake-extract schema first slice)

- Purpose: 开始第 2 批 intake / extract schema 去偏，先用最小安全改动引入“区块链能力是否存在”的显式信号，让普通系统项目不再被默认当成“必须有链模块”。
- Changes:
  - 在 `tools/core/intake.py` 中新增 `detect_project_capabilities(...)`，当前先落地：
    - `project_capabilities.blockchain`
  - `run_intake(...)` 现在会把 `project_capabilities` 写入生成的 manifest。
  - `_collect_missing_inputs(...)` 不再默认强制要求 `contracts/chaincode`；
    - 只有 `project_capabilities.blockchain=true` 时才把链源码路径当成必需项。
    - 若检测到区块链能力但未解析出链源码路径，会额外给出更准确的缺失项提示。
  - 更新 `workflow/templates/project-manifest.template.json` 与 `workflow/WORKSPACE_SPEC.md`，补入：
    - `project_capabilities.blockchain`
  - 在 `tools/core/extraction/section_inputs.py` 中：
    - 引入 `blockchain_enabled`
    - 无区块链能力时，不再默认抽 Solidity/chaincode 项、链模块摘要、链平台目标描述
  - 在 `tools/core/extraction/asset_pipeline.py` 中：
    - 无区块链能力时不再构造 blockchain asset cluster
  - 在 `tools/core/extraction/pack_emission.py` 中：
    - 无区块链能力时不再默认生成 `blockchain_design` section
- Notes:
  - 这一轮仍保留 `chain_platform` 字段与区块链项目支持。
  - 目标是先把“普通项目默认必须有链模块”的假设去掉，而不是一次性重写所有 chapter/profile 逻辑。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/intake.py tools/core/extraction/section_inputs.py tools/core/extraction/asset_pipeline.py tools/core/extraction/pack_emission.py tools/cli.py`
  - `python3 -m json.tool workflow/templates/project-manifest.template.json`
  - `python3 tools/cli.py selftest`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (workflow generalization batch2 narrative de-bias follow-up)

- Purpose: 继续压第 2 批，把 extraction/material pack 中仍然默认以“链层/链交互”为中心的描述降到可选能力，避免普通系统项目的技术栈表和架构草图继续天然长成区块链系统。
- Changes:
  - 更新 `tools/core/extraction/assets.py`：
    - `_build_technology_assets(...)` 现在默认只输出：
      - 前端
      - 后端
      - 数据库
    - 只有 `project_capabilities.blockchain=true` 时，才追加：
      - 区块链
      - 链交互
    - `_build_derived_diagram_assets(...)` 现在默认只生成前端/业务/数据三层架构草图描述；
      只有在 blockchain capability 打开时，才额外加“区块链层”。
- Notes:
  - 这一步继续维持“链能力可选、不是默认形状”的原则。
  - 仍未进入章节合同重写；这里只处理 intake/extract/material pack 的 schema 与默认叙事。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/extraction/assets.py tools/core/extraction/section_inputs.py tools/core/extraction/asset_pipeline.py tools/core/extraction/pack_emission.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-05 (post-phase24 blueprint naming cleanup and extraction spec dedup)

- Purpose: 继续做低风险整理，不再扩大 workflow code 的主流程拆分，而是收齐 blueprint 文档口径，并减少 extraction 子模块之间的共享常量漂移风险。
- Changes:
  - 更新 `docs/repo_orientation/05-structure-reorganization-blueprint.md`，将仍停留在过渡期的目标命名统一到当前 live package reality：
    - `core.extract.*` -> `core.extraction.*`
    - `core.writing.*` -> `core.authoring.*`
    - `core.document_format.*` -> `core.docformat.*`
  - 扩展 `tools/core/extraction/specs.py`，把以下 extraction-side 共享常量/spec 收回到统一 spec 层：
    - non-test artifact doc keywords
    - strong/weak test-doc scoring markers
    - database field-table priority
    - traceability module mapping specs
    - traceability security specs
    - shared role-domain orders / image extension constants
  - 更新 `tools/core/extraction/discovery.py`、`tools/core/extraction/assets.py` 与 `tools/core/extraction/screenshots.py`，改为从 `core.extraction.specs` 读取这些共享常量，删除重复本地定义。
- Validation:
  - `python3 -m py_compile tools/core/extraction/specs.py tools/core/extraction/discovery.py tools/core/extraction/assets.py tools/core/extraction/screenshots.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-04 (phase12-batch1 figure-assets payload module split)

- Purpose: 正式切入 `Phase 12`，先从 `figure_assets.py` 里边界最清楚、风险最低的 payload generation 层下手，把 use-case / architecture payload 组装从主文件中剥离出去。
- Changes:
  - 新增 `tools/core/figure_assets_payloads.py`。
  - 将 use-case payload builders、architecture payload builders、domain-key inference、以及它们的轻量辅助函数迁入新模块。
  - 更新 `tools/core/figure_assets.py`，改为调用已拆出的 payload builders。
  - 修正第一轮接线问题：在 `_build_specs(...)` 中向新签名显式传入 `project_profile`。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_payloads.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (phase12-batch2 figure-assets pillow renderer split)

- Purpose: 继续沿“整组职责簇”推进 `figure_assets.py` 的 Phase 12 清理，这一轮锁定 Pillow drawing/rendering 层，把底层绘图原语与 use-case / architecture 的 PNG 生成从主文件中剥离出去。
- Changes:
  - 新增 `tools/core/figure_assets_pillow.py`。
  - 将 font loading、text layout、node/arrow drawing、use-case PNG 渲染、architecture PNG 渲染等 Pillow 相关逻辑迁入新模块。
  - 更新 `tools/core/figure_assets.py`，改为调用已拆出的 Pillow rendering helpers。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_payloads.py tools/core/figure_assets_pillow.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-04 (phase12-batch3 figure-assets specs module split)

- Purpose: 继续沿“整组职责簇”推进 `figure_assets.py` 的 Phase 12 清理，这一轮锁定 pure spec/config 层，把 figure spec 组装与 render option normalization 从主文件中剥离出去。
- Changes:
  - 新增 `tools/core/figure_assets_specs.py`。
  - 将 configured static/ER/PlantUML spec builders、DBDIA render-option normalization、spec merge helpers 等迁入新模块。
  - 更新 `tools/core/figure_assets.py`，改为调用已拆出的 spec/config helpers。
  - 修正接线问题：在 `_build_specs(...)` 中向新 config-builder 签名显式传入 `FigureSpec`。
  - 删除 `tools/core/figure_assets.py` 中对应的旧 inline spec/config 实现，完成 live handoff 到 `figure_assets_specs.py`。
- Validation:
  - `python3 -m py_compile tools/core/figure_assets.py tools/core/figure_assets_payloads.py tools/core/figure_assets_pillow.py tools/core/figure_assets_specs.py`
  - `git diff --check`
  - `python3 tools/cli.py selftest`

## 2026-05-07 (generalization batch 4 first reference-library mainline routing slice)

- Purpose: 开始把正式默认确定性图件主链切到已经整理好的 `reference_library`，先落“模板合同选择权”和 `figure_map` 元数据，不假装模板实例化已经完成。
- Changes:
  - 更新 `tools/core/figures/orchestrator.py`：
    - `FigureSpec` 新增：
      - `diagram_type`
      - `reference_record`
    - `_build_specs(...)` 现在会读取 `reference_library` 中 `workflow_ready + recommended_for_workflow + template_level=stable` 的记录
    - 当前正式默认 stable 图开始绑定参考库合同：
      - `4.1` -> `drawio::system_architecture`
      - `4.3 / 4.4 / 4.5` -> `drawio::flowchart`
      - `5.1` -> `drawio::function_structure`
    - `run_prepare_figures(...)` 回写 `figure_map` 时新增：
      - `diagram_type`
      - `reference_library_id`
      - `reference_diagram_id`
      - `reference_diagram_type`
      - `reference_template_level`
      - `reference_layout_family`
  - 更新 `tools/core/figures/specs.py`：
    - `_build_generic_er_spec(...)` 现在会绑定 `dbdia-er::er_diagram` 的 stable 参考记录
  - 更新 `tools/core/figures/integration.py`：
    - `figure_spec_hash(...)` 现在把 `diagram_type` 和 `reference_record` 关键字段纳入 hash，确保 stable 模板合同变化时不会错误复用旧缓存
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在验证 `4.1 / 4.2 / 4.3 / 4.4 / 4.5 / 5.1` 的 `figure_map` 已绑定到预期的 `reference_library`
- Notes:
  - 这一步是“正式主链开始受 reference_library 约束”，不是“参数化模板实例化已完成”。
  - 当前 stable 图仍复用现有 deterministic renderers 出正式 `png`，后续再继续做：
    - `sample_input.json + template_manifest.json` -> 实例化源图
  - 用例图依然保持 candidate，不进入默认主链。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/orchestrator.py tools/core/figures/specs.py tools/core/figures/integration.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py reference-library --summary`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (generalization batch 4 stable reference-template input sidecar slice)

- Purpose: 继续推进第 4 批，不直接宣称模板实例化已完成，而是先让 stable 图正式产出统一的 `reference-template-input` sidecar，给后续 `.drawio / .dbdia / .puml` 实例化提供正式输入面。
- Changes:
  - 新增 `tools/core/figures/template_inputs.py`：
    - 为 stable 图生成统一的 `reference-template-input` payload
    - 当前支持：
      - `system_architecture`
      - `function_structure`
      - `flowchart`
      - `er_diagram`
  - 更新 `tools/core/figures/orchestrator.py`：
    - `prepare-figures` 现在在 stable 图渲染后写入：
      - `docs/images/generated_src/*.reference-template-input.json`
    - `figure_map` 现在新增：
      - `reference_template_input`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在验证 stable 图的 template-input sidecar 存在
    - 并验证 sidecar 的 `diagram_type` 与绑定的 stable 模板合同一致
- Notes:
  - 这一步把第 4 批从“只接 reference_library 元数据”推进到了“正式生成模板化输入资产”。
  - 仍未进入真正的 `.drawio / .dbdia / .puml` 源图实例化；当前 sidecar 是后续实例化路径的正式输入契约。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_inputs.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py reference-library --summary`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (generalization batch 4 first stable reference-source instantiation slice)

- Purpose: 继续推进第 4 批，把 stable 图从“模板输入 sidecar”进一步推进到“真源实例化”，先覆盖当前 builtin 主链里最稳的 `drawio` / `dbdia-er` 图型。
- Changes:
  - 新增 `tools/core/figures/template_instantiation.py`：
    - 根据 `reference-template-input` 生成第一批 instantiated source 文件
    - 当前支持：
      - `function_structure` -> `.drawio`
      - `system_architecture` -> `.drawio`
      - `flowchart` -> `.drawio`
      - `er_diagram` -> `.dbdia`
      - `sequence_diagram` -> `.puml`（生成器已补，但默认 builtin 主链尚未接入）
  - 更新 `tools/core/figures/orchestrator.py`：
    - stable 图在写完 `reference-template-input` 后，继续写：
      - `docs/images/generated_src/*.reference-instantiated.drawio`
      - `docs/images/generated_src/*.reference-instantiated.dbdia`
    - `figure_map` 现在新增：
      - `reference_instantiated_source`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在验证 stable 图的 instantiated source 文件存在
- Notes:
  - 这一步已经不只是“模板合同绑定”或“sidecar 输入”，而是 stable 图开始真正生成参考真源文件。
  - 当前 builtin 主链已覆盖：
    - `drawio`：架构图 / 流程图 / 功能结构图
    - `dbdia-er`：E-R 图
  - `PlantUML` 时序图的实例化生成器已补，但默认 builtin 主链尚未接上时序图。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/template_instantiation.py tools/core/figures/orchestrator.py tools/core/selftest.py tools/cli.py`
  - `python3 tools/cli.py selftest`
  - `git diff --check`

## 2026-05-07 (generalization batch 4 builtin PlantUML sequence mainline slice)

- Purpose: 继续推进第 4 批，把 `PlantUML` 时序图从“参考库存在 + 实例化生成器已补”推进到“默认 builtin 主链正式接入”。
- Changes:
  - 更新 `tools/core/figures/payloads.py`：
    - 新增共享时序图 payload 生成器：
      - `health_record`
      - `traceability`
      - `general_system`
    - 新增共享 `PlantUML` 序列图源码序列化函数
  - 更新 `tools/core/figures/template_inputs.py`：
    - stable 参考模板输入现在支持：
      - `sequence_diagram`
  - 更新 `tools/core/figures/template_instantiation.py`：
    - `sequence_diagram` 的 `.puml` 实例化改为复用共享序列图序列化函数
  - 更新 `tools/core/figures/orchestrator.py`：
    - builtin stable 图新增：
      - `4.6 -> 图4.6 关键交互时序图`
      - renderer: `plantuml`
      - diagram_type: `sequence_diagram`
      - reference_record: `plantuml::sequence_diagram`
    - `prepare-figures` 现在会为 `4.6` 正式写入：
      - `docs/images/generated/fig4-6-sequence-diagram.png`
      - `docs/images/generated_src/fig4-6-sequence-diagram.reference-template-input.json`
      - `docs/images/generated_src/fig4-6-sequence-diagram.reference-instantiated.puml`
  - 更新 `tools/core/authoring/chapter_profile.py`：
    - Chapter 4 required figure assets 现在新增：
      - `图4.6 关键交互时序图`
      - section: `4.5.4 关键交互时序设计`
    - Chapter 4 的 `4.5 核心业务流程` 现在新增子节：
      - `4.5.4 关键交互时序设计`
  - 更新 `tools/core/authoring/packet_builder.py`：
    - Chapter 4 prompt 现在明确要求 `4.5.4` 解释参与者、调用顺序与关键状态变化
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在验证 `4.6`：
      - `reference_library_id = plantuml`
      - `reference_diagram_type = sequence_diagram`
      - `reference_template_level = stable`
      - `reference_template_input` 存在
      - `reference_instantiated_source` 存在
  - 更新 `tools/core/validation/selftest_stage_packets.py`
  - 更新 `tools/core/validation/selftest_stage_chapter_packets.py`
    - Chapter 4 figure marker集合现在补入：
      - `<!-- figure:4.6 -->`
- Notes:
  - 这一步意味着 `PlantUML` 时序图已经不再只是“后续建议默认”，而是进入了 builtin deterministic mainline。
  - 当前 stable builtin 图的参考主链已经覆盖：
    - `drawio`：架构图 / 流程图 / 功能结构图
    - `dbdia-er`：E-R 图
    - `plantuml`：时序图
  - 用例图仍然保持 candidate，不进入默认主链。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/figures/payloads.py tools/core/figures/template_inputs.py tools/core/figures/template_instantiation.py tools/core/figures/orchestrator.py tools/core/authoring/chapter_profile.py tools/core/authoring/packet_builder.py tools/core/selftest.py tools/core/validation/selftest_stage_packets.py tools/core/validation/selftest_stage_chapter_packets.py tools/cli.py`
  - `python3 tools/cli.py reference-library --summary`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_8jsomsx1/selftest_summary.json`
    - `fixture_status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 4 candidate use-case exclusion guard)

- Purpose: 继续推进第 4 批，把“用例图当前仍是 candidate，不进入默认主链”的策略从文档判断升级成代码级回归保护。
- Changes:
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在显式验证 builtin `3.1`：
      - 不绑定 `reference_library_id`
      - 不写 `reference_template_input`
      - 不写 `reference_instantiated_source`
- Notes:
  - 这一步不是把用例图接进主链，而是把“暂不接入”的边界固化下来，避免后续改造时被误接到 stable mainline。
  - 当前默认 deterministic mainline 仍是：
    - `drawio`：架构图 / 流程图 / 功能结构图
    - `dbdia-er`：E-R 图
    - `plantuml`：时序图
  - 用例图继续保持 candidate-only。
- Validation:
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_8jsomsx1/selftest_summary.json`
    - `fixture_status=0`
  - `git diff --check`

## 2026-05-07 (generalization batch 5 final review-state lifecycle close-out)

- Purpose: 收掉第 5 批最后一层，把显式 review gate 从“能挂起”推进到“有完整生命周期和优先级”，并让 release 链正式尊重它。
- Changes:
  - 更新 `tools/core/runtime/review_state.py`：
    - 新增 `review_state_matches(...)`
    - 用于按 `review_type + context` 精确匹配待清理的 review gate
  - 更新 `tools/core/runtime_state.py`：
    - 新增 `clear_matching_review_state(...)`
    - 允许 runtime 在只匹配到正确 gate 时执行自动清理，而不是盲清
  - 更新 `tools/cli.py`：
    - `finalize-chapter --status reviewed`
      - 现在会自动清理同一章节触发的 `chapter_review_required`
    - `release-build`
      - 现在会在 `figure_review_required` pending 时直接阻断
    - `release-verify`
      - 现在会在以下 gate pending 时直接阻断：
        - `figure_review_required`
        - `chapter_review_required`
      - 只有在这些更高优先级 review gate 已清理后，才允许自动请求：
        - `final_delivery_pending_review`
  - 更新 `tools/core/selftest.py`：
    - `general_system_fixture` 现在新增完整生命周期验证：
      - `polished -> chapter_review_required`
      - `reviewed -> chapter_review_required auto-clear`
      - `prepare-figures -> figure_review_required`
      - `release-build` 被 `figure_review_required` 阻断
      - `release-verify` 被 `figure_review_required` 阻断
      - 清除更高优先级 gate 后，`release-verify` 才会请求 `final_delivery_pending_review`
  - 顺手修复两处在新 `release-verify` 自检路径下暴露出的 DOCX build 漏 import 问题：
    - `tools/core/docx/build.py`
      - 补入 `_strip_markdown_inline_markup`
    - `tools/core/docx/blocks.py`
      - 补入 `qn`
      - 补入 `OxmlElement`
- Notes:
  - 这一步完成后，第 5 批不再只是“review-state 能显示、能挂起”，而是有了明确的自动清理和优先级规则。
  - 当前 review gate 的实际优先顺序已经成型：
    - `chapter_review_required` / `figure_review_required`
    - 再到 `final_delivery_pending_review`
  - 这也意味着 `release-build` / `release-verify` 不会再悄悄越过图件或单章 review debt。
- Validation:
  - `env PYTHONPATH=tools python3 -m py_compile tools/core/docx/build.py tools/core/docx/blocks.py tools/cli.py tools/core/selftest.py tools/core/runtime_state.py tools/core/runtime/review_state.py`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_6p8odv_y/selftest_summary.json`
    - `fixture_status=0`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`

## 2026-05-07 (generalization batch 6 wrap-up and workflow contract sync)

- Purpose: 收掉第 6 批，把 generalized mainline 的最终状态同步到 workflow 面向使用者的正式文档，并用最新回归结果作为实现完成证据。
- Changes:
  - 更新 `workflow/WORKSPACE_SPEC.md`：
    - `workflow_state` 现在显式列出：
      - `review_state_json`
    - 新增 review gate 说明：
      - 自动触发点
      - `review-state clear` 的继续条件
      - `figure_review_required` / `chapter_review_required` 对 release 链的阻断语义
  - 更新 `workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md`：
    - 新增 `workflow_state.review_state_json` 字段说明
    - 新增当前支持的正式 review types：
      - `project_profile_pending_review`
      - `outline_pending_review`
      - `chapter_review_required`
      - `figure_review_required`
      - `final_delivery_pending_review`
    - 新增：
      - `review-state set`
      - `review-state clear`
      命令说明
  - 更新 `workflow/README.md`：
    - 当前推荐顺序中补入 explicit review-state runtime 说明
    - 明确 `release-build` / `release-verify` 会尊重 pending figure/chapter review gate
    - 当前工作流接手入口中补入：
      - `review-state set`
      - `review-state clear`
  - 更新 `workflow/references/command-map.md`：
    - 把 `review-state set/clear` 纳入官方命令图谱
    - 明确 release 命令被 review gate 阻断时，先清 gate 再继续
  - 更新 `workflow/CHAPTER_EXECUTION.md`：
    - `polished -> chapter_review_required`
    - `reviewed -> matching chapter review gate auto-clear`
    - `prepare-figures -> figure_review_required`
    - release 前若仍有 figure/chapter review debt，则先阻断
- Notes:
  - 到这一步，Batch 6 不是在继续扩内核，而是在把已经做完的 generalized deterministic mainline 和 explicit review runtime 正式提升为“workflow 使用合同”。
  - generalized mainline 当前已由这三层共同保护：
    - `reference_library`
    - `general_system_fixture` selftest
    - workflow-facing docs
- Validation:
  - `python3 tools/cli.py reference-library --summary`
    - `count=8`
    - `workflow_ready_count=8`
  - `python3 tools/cli.py selftest`
    - `/tmp/workflow_bundle_selftest_4_iuoejz/selftest_summary.json`
    - `fixture_status=0`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`


## 2026-05-08 (reference-source visual fidelity normalization on third real acceptance)

- Purpose: 在默认 deterministic mainline 已切到 `reference-source` 之后，继续验证它的视觉保真度，而不是只验证 `prepare-figures -> release-verify` 是否通过。
- Trigger:
  - 第三个真实 GitHub 普通系统项目（supermarket-billing）虽然已经端到端通过，但用户指出生成图和参考图差异仍然过大。
- Changes:
  - `tools/core/figures/template_instantiation.py`
    - 继续沿用真实参考 `.drawio` 模板骨架实例化，避免回退到简化代码骨架
  - `tools/core/figures/renderers.py`
    - drawio edge label 落点从“点位索引中点”改成“最长边段中点”
    - 菱形节点锚点改成真正落在菱形边界上
    - 箭头尺寸进一步收紧，减少本地渲染器的夸张箭头感
    - 所有 `reference-source` PNG 现在在本地生成后都会：
      - 裁掉白边
      - 若 reference library 中存在原生参考 PNG，则再对齐到参考 PNG 的实际画布尺寸
  - `tools/core/figures/orchestrator.py`
    - `render_reference_source_png(...)` 现在传入 `reference_record`，供渲染层读取参考 PNG 尺寸
- Notes:
  - 这一步没有把 drawio 本地渲染器伪装成“已经与 drawio 原生导出完全等价”。
  - 它解决的是当前最显著的视觉偏差：
    - 画布比例不对
    - 白边过大
    - 标签/箭头落点粗糙
  - 结果是第三个真实项目上：
    - `3.1 / 4.1 / 4.3 / 5.1` 的输出尺寸已与参考 PNG 对齐
    - 整体风格和版式显著更接近 archived reference diagrams
    - 但 flowchart 的本地 edge routing 仍未达到 drawio native export 的逐像素等价
- Validation:
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py selftest --summary`
  - generated vs reference PNG dimension checks on:
    - `3.1`
    - `4.1`
    - `4.3`
    - `5.1`

## 2026-05-08 (drawio native export cutover on deterministic mainline)

- Purpose: 不再让 `drawio` 类 deterministic 图停留在“reference template + 本地 Python 模拟渲染”的中间态，而是切到真正和参考库契约一致的原生导出链。
- Trigger:
  - 用户明确指出当前生成图虽然已经参考了 `docs/drawio_workflow_reference/`，但视觉上和参考图差距仍然过大。
  - 根因确认后发现：`drawio` 图仍在走本地模拟渲染，而不是 `jgraph/drawio` 原生导出。
- Changes:
  - `tools/core/figures/renderers.py`
    - 新增 `drawio-desktop` vendored runtime bootstrap
    - 新增 `drawio` native runtime issue detection
    - `render_drawio_source_png(...)` 改成：
      - `.reference-instantiated.drawio`
      - `drawio-desktop --export --format svg`
      - `drawio-desktop --export --format png`
      - 最终 `png`
    - drawio 导出后仍保留画布对齐到 reference PNG 尺寸的收口逻辑
  - `tools/core/figures/orchestrator.py`
    - drawio `reference-source` 路径新增 vendored runtime 根目录
    - `figure_runtime_blocking_entries(...)` 现在会对 `drawio` 给出正式 runtime blockers
  - `tools/core/figures/integration.py`
    - 新增 `drawio_runtime_issue_messages_wrapped(...)`
  - `workflow/README.md`
    - 正式写明 `drawio` deterministic 图默认走 vendored `drawio-desktop` 原生导出
  - `workflow/references/command-map.md`
    - 补充 `drawio-desktop` vendored runtime 说明
  - `workflow/09-testing-and-regression.md`
    - 把 `vendor/drawio_desktop/runtime/` 纳入 figure runtime clean-run 回归清单
- Notes:
  - 这一步并没有改动 `dbdia-er` 与 `PlantUML` 的正式确定性链。
  - 当前 `drawio` runtime 允许三种来源：
    - `WORKFLOW_DRAWIO_DESKTOP_BIN`
    - 系统现成 `drawio` / `drawio-desktop`
    - 从官方 `.deb` 资产自举到 `vendor/drawio_desktop/`
  - 在当前代理条件下，repo-local `.deb` 自举速度偏慢；但这已经属于 runtime 获取问题，不是出图链 correctness 问题。
- Validation:
  - Native CLI probe:
    - `/tmp/drawio_native_probe/pkg/opt/drawio/drawio --help`
    - `.drawio -> png` 直接导出成功
  - Real acceptance workspace:
    - `/tmp/workflow_bundle_acceptance_supermarket_workspace`
      - 强制重绘 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
      - `prepare-figures` 通过
      - `release-verify` 通过
    - `/tmp/workflow_bundle_acceptance_library_workspace`
      - `prepare-figures` 通过
      - `release-verify` 通过
  - 关键 drawio 图最终尺寸已保持与 reference library 一致，例如：

## 2026-05-08 (drawio vendored bootstrap local-deb close-out)

- Purpose: 在默认 drawio deterministic 主链已经切到 `drawio-desktop` 原生导出之后，继续把 repo-local vendored bootstrap 也真正收口，避免 GitHub release 资产在代理/TLS 条件下不稳定时又退回旧渲染链。
- Changes:
  - `tools/core/figures/renderers.py`
    - 新增 `WORKFLOW_DRAWIO_DESKTOP_DEB`
    - `ensure_drawio_desktop_runtime(...)` 现在支持优先从本地 `.deb` 预置恢复 `vendor/drawio_desktop/runtime/`
    - `drawio_runtime_issue_messages(...)` 同步接受本地 `.deb` 预置作为正式 bootstrap 路径
  - `workflow/references/command-map.md`
    - 补充 `WORKFLOW_DRAWIO_DESKTOP_DEB` 说明
  - `workflow/09-testing-and-regression.md`
    - 补充本地 `.deb` 预置 bootstrap 回归步骤与断言
- Notes:
  - 当前代理下，直接访问 GitHub release 资产仍可能出现 TLS EOF。
  - 新的正式运维路径是：
    - 优先现成 `drawio`
    - 或现成 vendored runtime
    - 或 `WORKFLOW_DRAWIO_DESKTOP_DEB=/path/to/drawio-amd64-<version>.deb`
    - 而不是退回旧的本地模拟渲染。
- Validation:
  - 清空 `vendor/drawio_desktop/runtime/`
  - `WORKFLOW_DRAWIO_DESKTOP_BIN` unset
  - `WORKFLOW_DRAWIO_DESKTOP_DEB=/tmp/drawio_native_probe/drawio-amd64-29.7.9.deb`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
    - 成功恢复 `vendor/drawio_desktop/runtime/opt/drawio/drawio`
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json`
    - 通过
    - `fig3-1-use-case-diagram.png -> 647 x 610`
    - `fig4-1-architecture.png -> 1322 x 802`
    - `fig4-3-core-flow.png -> 942 x 524`
    - `fig5-1-function-structure.png -> 1471 x 653`

## 2026-05-08 (plantuml sequence png chinese font repair)

- Purpose: 修复第三个真实 ordinary-system acceptance workspace 中 `4.6` 时序图 PNG 中文乱码，而不改动 `.puml` 生成策略或退回旧渲染链。
- Root cause:
  - `.reference-instantiated.puml` 正常
  - `PlantUML` 导出的 `.svg` 也正常
  - 乱码只出现在 `SVG -> PNG` 光栅化阶段
  - CairoSVG 继承通用 `sans-serif` 后选择了非 CJK fallback，最终把中文渲成 tofu blocks
- Changes:
  - `tools/core/figures/renderers.py`
    - 新增 `_preferred_plantuml_font_name()`
    - 新增 `_patch_plantuml_svg_fonts(...)`
    - `render_plantuml_source_png(...)` 在 `svg2png(...)` 之前先给 PlantUML emitted SVG 注入本机可用的 CJK 字体栈
- Notes:
  - 当前宿主优先命中 `WenQuanYi Zen Hei`
  - 这一步没有修改 `PlantUML` 时序图 payload，也没有修改 figure contract
- Validation:
  - 强制删除并重绘 `/tmp/workflow_bundle_acceptance_supermarket_workspace/docs/images/generated/fig4-6-sequence-diagram.png`
  - 修复后 PNG 中文恢复正常
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_acceptance_supermarket_workspace/workflow/configs/workspace.json` 通过

## 2026-05-09 (AI figure quality gate and real regeneration)

- Purpose: 修复 AI 主链把异常小图、占位白图或 dry-run/selftest 图误当作正式 `adopted` 资产的问题，并在真实 ordinary-system workspace 上重新走一次充值后的 Gemini 生图链路。
- Root cause:
  - 真实 dormitory-management workspace 中 `docs/images/generated_ai/` 下的六张 AI 图只有 `960x640` 且约 7-8 KB。
  - 旧判断层主要信任 `prompt_manifest.json` 的 `status/spec_hash`，没有检查图像文件本身。
  - 旧恢复分支允许 dry-run/selftest 兼容 manifest 对已有 PNG 做 `adopted` 晋升，这会掩盖外部额度不足或占位图残留。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - 新增 AI PNG 质量门禁：文件体积、尺寸、近空白比例、亮度方差。
    - 删除 dry-run/selftest 资产自动晋升为正式 `adopted` 的路径。
    - 对 provider 返回 JPEG 但落盘 `.png` 的情况做 PNG 归一化。
    - `resolved_ai_figure_entries(...)` 现在会把 `low-quality-ai-image` / `invalid-ai-image` 作为正式 blocker。
  - `tools/core/figures/orchestrator.py`
    - `prepare-figures` 的 AI blocker 错误现在带上 blocker reason 与 detail。
  - `tools/core/runtime/workspace_checks_report.py`
    - `release-preflight` 输出 AI blocker 时带上质量门禁细节。
  - selftest fixture:
    - 离线 AI fixture 图改为结构化黑白技术图，并以无压缩 PNG 写出，避免继续用纯白小图掩盖正式门禁。
    - 新增低质量 AI 图应被阻断的回归断言。
- Real workspace validation:
  - workspace: `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed`
  - `python3 tools/cli.py prepare-ai-figures --config ... --force`
    - 重新生成 `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1`
    - 输出均为真实 `1264x848` PNG。
  - `python3 tools/cli.py prepare-figures --config ...`
    - `3.1 / 4.1 / 4.3 / 4.4 / 4.5 / 5.1` 均登记为 `renderer=ai-image`
    - `4.2 / 4.6` 继续保留 deterministic `reference-source`
  - `python3 tools/cli.py release-preflight --config ...`
    - `Blocking AI figure override issues: none`
  - `python3 tools/cli.py release-build --config ...`
    - DOCX 刷新到 `word_output/thesis-workspace.docx`
    - `word_output/processed_images/` 中六张 AI 图均刷新为 `1264x848`
  - `python3 tools/cli.py release-verify --config ...`
    - 通过，expected figure captions: 8，missing figure captions: 0
- Regression:
  - `python3 tools/cli.py selftest`
  - summary: `/tmp/workflow_bundle_selftest_f9qeaveh/selftest_summary.json`
  - fixture_status: `0`
  - ordinary_system_coverage_status: `0`
  - ordinary_system_validated_fixture_count: `10`

## 2026-05-09 (AI figure semantic guard and frontend-API ER fallback)

- Purpose: 修复充值后真实 dormitory-management workspace 中 `4.1 / 4.2 / 5.1` 的可视质量问题，避免“有效 PNG 但语义不对”或“无 SQL 时 ER 图退回占位实体”。
- Root cause:
  - AI 图质量门禁只能判断图片是否真实有效，不能判断图中文字是否属于当前项目。
  - 默认 AI prompt 还允许模型从参考图或训练先验中联想旧业务域，导致架构图/功能结构图出现图书、借阅、归还或乱码模块。
  - `4.2` 没有数据库 SQL 时，旧 generic ER 优先使用稀疏 backend entity 或 material-pack 占位实体，未利用 Vue `src/api` 中更完整的业务资源。
  - dynamic ER 渲染后又按 reference PNG 画布回填，导致正文插图比例过高、空白过多。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - 默认 AI 主链 specs 现在从当前项目 SQL 表名、backend controller 名和 frontend API 资源中推导 `semantic_labels`。
    - prompt 中新增“项目语义白名单”与域感知禁用词；宿舍项目仍禁止图书/借阅/归还等旧域词进入图内，但图书管理项目不再被全局禁用这些合法业务词。
    - 清除宿舍修复过拟合：宿舍管理员、床位分配服务、调宿申请服务等标签不再作为全局默认值，只能由当前项目资源推导出来。
    - `4.1` 架构图和 `5.1` 功能结构图新增图型专用约束，要求组件/模块只能来自当前项目语义并避免重复、截断和过密。
    - Gemini 返回空图、空 candidates、429 或 5xx 等可恢复失败时自动重试，避免批量生图被一次 provider 空响应打断。
  - `tools/core/figures/specs.py`
    - generic ER 新增 ordinary-system resource fallback：从 SQL 表名、backend controller 名和 `/api/<resource>` 推导中文核心实体、属性和关系。
    - 无 SQL 且 frontend API 证据明显更完整时，优先采用 frontend API core ER，而不是被少量 backend entity 抢占。
    - 前端 API ER 兜底只选正文友好的核心闭环实体，并限制属性/关系密度，避免输出过密大图。
    - 占位实体名如 `实体/字段` 不再进入默认 ER 兜底。
  - `tools/core/figures/renderers.py`
    - reference-source 新增 `normalize_to_reference_canvas=false` 支持。
    - generic dynamic ER 默认关闭 reference-canvas 回填，保留裁切后的正文友好比例。
  - selftest:
    - 新增 split-layout fixture 的 frontend API ER fallback 断言。
    - AI prompt manifest 断言现在覆盖语义白名单与跨域禁用词策略。
    - 新增 `general_library_fixture` / `general_dormitory_fixture` 双向域约束：图书项目不得被宿舍默认词污染，宿舍项目仍要阻断图书旧域词。
- Real workspace validation:
  - workspace: `/tmp/workflow_bundle_real_project_dormitory_workspace_fixed`
  - regenerated:
    - `docs/images/generated_ai/fig4-1-ai.png`
    - `docs/images/generated/fig4-2-er-diagram.png`
    - `docs/images/generated_ai/fig5-1-ai.png`
  - `4.1` 新图回到宿舍系统分层架构语义。
  - `5.1` 新图回到宿舍系统功能结构语义，不再出现旧图书/归还/乱码模块。
  - `4.2` 新图来自核心中文 API 实体：学生、楼栋、楼层、宿舍、床位、调宿申请、报修。
  - `4.2` 输出从 reference-canvas 回填后的 `1665x2428` 修正为裁切后的 `1665x1364`。
- Validation:
  - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json --fig 4.1 --fig 5.1 --force`
  - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json --fig 3.1 --fig 4.3 --fig 4.4 --fig 4.5 --force`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-build --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_real_project_dormitory_workspace_fixed/workflow/configs/workspace.json`
  - `python3 tools/cli.py selftest --summary`
  - latest domain-aware prompt regression: `python3 tools/cli.py selftest --summary` passed at `2026-05-10 00:57:37 +0800`
  - full selftest summary `/tmp/workflow_bundle_selftest_y3t7xsy_/selftest_summary.json` recorded `status=0`.

## 2026-05-10 (real online-exam regression and SQL E-R density guard)

- Purpose: 再选一个真实 GitHub 普通系统项目复验 AI 主链、`dbdia-er`、`PlantUML` 和 release 链，确认工作流不是只在宿舍/图书/报修项目族上偶然通过。
- Source project:
  - GitHub repo: `lsgwr/spring-boot-online-exam`
  - project clone: `/tmp/workflow_bundle_real_online_exam_project`
  - workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
- Issues found:
  - AI prompt semantics still leaked raw exam-domain resources such as `exam_record` and `question_type`.
  - Framework table `hibernate_sequence` entered the semantic/resource candidate set.
  - `4.2` E-R source failed dbdia parsing because long Chinese SQL comments with commas, hyphens, and explanatory text were used as diagram labels.
  - Full SQL-backed E-R rendered too many entities/fields for thesis layout, producing an over-tall `1662x6248` image.
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - added exam/question resource aliases, Chinese semantic labels, function labels, and priority order
    - added `hibernate_sequence` to AI resource skip rules
    - added dormitory terms to cross-domain forbidden markers for non-dormitory projects
  - `tools/core/figures/specs.py`
    - added exam/question E-R labels, token translations, relationship labels, fallback columns, and skip rules
    - compacted overlong/unsafe SQL comment labels before dbdia source generation
    - skipped common technical migration/scheduler tables in SQL E-R input
    - capped SQL-backed E-R to core entities, limited attributes, and limited relationships
    - avoided inferring relationships from primary key columns
  - `tools/core/selftest.py`
    - added an online-exam detection regression to protect Chinese exam semantics and prevent raw table-name/sequence-table leakage.
- Validation:
  - `python3 tools/cli.py smoke-intake --project-root /tmp/workflow_bundle_real_online_exam_project --title "在线考试系统" --out /tmp/workflow_bundle_real_online_exam_workspace --chain auto --min-refs 1 --max-refs 1 --skip-research-sidecar`
  - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json --dry-run --force`
  - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json --force`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-build --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
- Results:
  - AI figures regenerated as real `1264x848` PNGs.
  - Compact `4.2` E-R output reduced to `1659x3562` with 8 core entities and 3 relationships.
  - Final DOCX: `/tmp/workflow_bundle_real_online_exam_workspace/word_output/thesis-workspace.docx`
  - Final release verify: passed; expected figure captions `8`, missing figure captions `0`.

## 2026-05-10 (5.1 function-structure three-layer contract)

- Purpose: 修复用户指出的 `5.1` 功能结构图层级错误，正式收紧默认 AI 主链，避免功能结构图被画成四层。
- Issue:
  - `5.1` 是功能结构图，不应出现四层结构。
  - 正式合同应为三层：系统名称、一级功能模块、子功能点。
- Changes:
  - `tools/core/figures/ai_image_generation.py`
    - `5.1` default intent 改为只允许三层结构。
    - function-structure prompt 增加层级硬约束：第一层系统名称、第二层一级功能模块、第三层子功能点。
    - 明确禁止角色层、用户层、技术层、数据层、权限层、说明层或额外分组层。
  - `tools/core/figures/orchestrator.py`
    - release missing-AI default for `5.1` 同步改为三层合同。
  - `workflow/templates/workspace-config.template.json`
    - workspace 模板中的 `5.1` intent/style_notes 同步改为三层约束。
  - `workflow/06-ai-prompt-guide.md`
    - 功能结构图 AI 模板说明同步为三层结构。
  - `tools/core/selftest.py`
    - 新增 `5.1` prompt 与 prompt manifest 断言，防止旧的“角色/功能分组”措辞回流。
- Real workspace validation:
  - workspace: `/tmp/workflow_bundle_real_online_exam_workspace`
  - synced workflow assets to current bundle signature `2a6aa8b10956`
  - `python3 tools/cli.py prepare-ai-figures --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json --force`
  - `python3 tools/cli.py check-workspace --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py prepare-figures --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-preflight --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-build --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
  - `python3 tools/cli.py release-verify --config /tmp/workflow_bundle_real_online_exam_workspace/workflow/configs/workspace.json`
- Results:
  - `5.1` prompt manifest contains the exact three-layer contract and no longer contains the old `角色/功能分组` wording.
  - `5.1` regenerated to `/tmp/workflow_bundle_real_online_exam_workspace/docs/images/generated_ai/fig5-1-ai.png`.
  - Final release verify passed with expected figure captions `8` and missing figure captions `0`.

## 2026-05-10 (workspace semantic profile isolation)

- Purpose: 开始把项目/领域语义从 workflow 核心迁到 workspace-local profile，避免为了适配更多普通系统项目族继续修改核心词表。
- Changes:
  - Added `tools/core/shared/semantic_profile.py` as the shared schema/path/loader/resolver layer.
  - Added `tools/core/extraction/semantic_profile_builder.py` to generate a workspace-local semantic draft from SQL, API, frontend pages, roles, and business-flow evidence.
  - Added `semantics.profile_json`, `semantics.profile_md`, and `semantics.enable_builtin_domain_packs=false` to generated configs and the workspace template.
  - `intake` now creates `docs/writing/semantic_profile.json|md`.
  - `extract` now fills blank semantic profiles from current project evidence without overwriting user-filled effective profiles.
  - Generated semantic profiles are marked `metadata.review_status=pending_review`; `extract` requests `project_profile_pending_review`, and `review-state clear` marks that generated profile as `reviewed`.
  - `extract` now generates/loads semantic profile before rebuilding `code_evidence_pack`, so Chapter 5 code modules are consistent with workspace semantics.
  - AI figure defaults now prefer workspace profile resource labels, function labels, priorities, and forbidden terms.
  - `dbdia-er` generation now prefers workspace profile entity labels, field labels, preferred resources, fallback columns, and relationship labels.
  - Writing project-profile generation now accepts workspace profile domain, roles, modules, and core flows; custom domains default to general-system asset contracts unless explicitly configured.
  - Literature query expansion, screenshot legacy profile rules, and code-evidence legacy domain specs are now gated behind workspace profile data or explicit `enable_builtin_domain_packs=true`.
  - Current-facing docs now identify semantic profile data as the correct place for new project-family semantics.
- Validation so far:
  - `python3 -m py_compile tools/core/shared/semantic_profile.py tools/core/extraction/semantic_profile_builder.py tools/core/extract.py tools/core/intake.py tools/core/scaffold.py tools/core/writing.py tools/core/authoring/chapter_profile.py tools/core/figures/ai_image_generation.py tools/core/figures/specs.py`
  - `python3 -m py_compile tools/core/shared/semantic_profile.py tools/core/extraction/semantic_profile_builder.py tools/core/extract.py tools/cli.py tools/core/selftest.py`
  - `python3 tools/cli.py version`
  - targeted semantic-profile builder smoke with `PYTHONPATH=tools`.
  - targeted ordinary-system fixture probe for auto-generated semantic profile and no legacy health/traceability code modules.
  - targeted library fixture probe for explicit workspace semantic profile and no legacy health/traceability code modules.
  - `python3 tools/cli.py selftest`
    - summary: `/tmp/workflow_bundle_selftest_zxxk5fpi/selftest_summary.json`
    - fixture_status: `0`
    - ordinary_system_coverage_status: `0`
    - ordinary_system_validated_fixture_count: `10`
- Remaining:
  - Physically migrate compatibility domain packs out of generic core modules.
  - Add visible compatibility warnings when `enable_builtin_domain_packs=true` is used.
  - Deepen packet/role-matrix/screenshot/literature isolation regressions.

## 2026-05-10 (builtin domain pack compatibility warning)

- Purpose: 继续收口 workflow/workspace 隔离后剩余的显式兼容边界，避免历史健康档案/溯源 pack 被误认为普通新项目的泛化入口。
- Changes:
  - `tools/core/shared/semantic_profile.py`
    - added a shared `semantic_builtin_domain_pack_warning(...)` helper.
  - `tools/core/extract.py` / `tools/cli.py`
    - `extract` now includes and prints a compatibility warning when `semantics.enable_builtin_domain_packs=true`.
  - `tools/core/workspace_checks.py`
  - `tools/core/runtime/workspace_checks_execution.py`
  - `tools/core/runtime/workspace_checks_report.py`
    - `check-workspace` and release preflight now surface a non-blocking `semantic_compatibility` warning when builtin domain packs are explicitly enabled.
  - `tools/core/selftest.py`
    - added a targeted regression proving the warning is visible in workspace checks.
- Validation:
  - `python3 -m py_compile tools/core/shared/semantic_profile.py tools/core/extract.py tools/cli.py tools/core/runtime/workspace_checks_execution.py tools/core/runtime/workspace_checks_report.py tools/core/workspace_checks.py tools/core/selftest.py`
  - targeted `_run_intake_detection_stage(...)` probe passed with 20 assertions.
- Remaining:
  - Physically migrate legacy compatibility packs out of generic core modules.
  - Deepen packet/role-matrix/screenshot/literature isolation regressions.

## 2026-05-10 (extraction compatibility domain pack split)

- Purpose: 将抽取层最明显的历史领域包数据从通用规格文件中物理拆出，降低新普通系统误读或误用旧健康档案/溯源语义的风险。
- Changes:
  - Added `tools/core/extraction/compatibility_domain_packs.py`.
  - Moved legacy `ROLE_DOMAIN_ORDERS`, `TRACEABILITY_MODULE_MAPPING_SPECS`, and `TRACEABILITY_SECURITY_SPECS` out of `tools/core/extraction/specs.py`.
  - `tools/core/extract.py` and `tools/core/extraction/assets.py` now explicitly import compatibility-domain data from the compatibility pack module instead of the generic extraction specs module.
  - Kept runtime behavior unchanged; this slice only cuts the file/module boundary so the remaining callers are visible and auditable.
- Validation:
  - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extraction/assets.py tools/core/extract.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
  - `python3 tools/cli.py selftest` passed:
    - summary: `/tmp/workflow_bundle_selftest_smb1hb81/selftest_summary.json`
    - fixture_status: `0`
    - ordinary_system_coverage_status: `0`
    - ordinary_system_validated_fixture_count: `10`
- Remaining:
  - Move remaining old-domain compatibility surfaces such as screenshot registries, chapter-profile packs, and figure payload/domain payloads behind explicit profile/compatibility pack modules.
  - Add deeper artifact-grep regressions for generated packets and release summaries.

## 2026-05-10 (Chapter 5 screenshot compatibility registry split)

- Purpose: 将 Chapter 5 健康档案/溯源历史截图文件名合同从通用 figure staging 模块中拆出，避免 `page_screenshots.py` 继续直接承载旧项目族数据。
- Changes:
  - Added `tools/core/figures/screenshot_compatibility_packs.py`.
  - Moved `CHAPTER5_SCREENSHOT_REGISTRY` into the explicit compatibility pack module.
  - `tools/core/figures/page_screenshots.py` now keeps only target resolution, fallback naming, and staging/copy behavior, while explicitly importing compatibility registry data.
  - Runtime behavior is unchanged for existing compatibility workspaces.
- Validation:
  - `python3 -m py_compile tools/core/figures/screenshot_compatibility_packs.py tools/core/figures/page_screenshots.py tools/core/extraction/screenshots.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Continue moving chapter-profile and figure payload legacy domain packs out of generic core modules.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (figure payload compatibility pack split)

- Purpose: 将健康档案/溯源的 use-case、sequence、architecture 图 payload 从通用 `payloads.py` 中拆出，让正式图 payload builder 只保留通用构造和显式兼容调用。
- Changes:
  - Added `tools/core/figures/domain_compatibility_payloads.py`.
  - Moved old-domain `health_record` / `traceability` use-case payloads, PlantUML sequence payloads, and architecture payloads into the compatibility module.
  - `tools/core/figures/payloads.py` now imports those payload builders explicitly and keeps only the domain gate plus generic fallback construction.
  - Runtime behavior is unchanged for explicitly gated old-domain workspaces.
- Validation:
  - `python3 -m py_compile tools/core/figures/domain_compatibility_payloads.py tools/core/figures/payloads.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Continue isolating chapter-profile legacy module/asset contracts and role responsibility mappings.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (chapter-profile compatibility pack split)

- Purpose: 将健康档案/溯源的章节模块、资产合同、默认核心流程和 Chapter 5 截图要求从通用 `chapter_profile.py` 中拆出，使正式写作画像主链只保留中性推导和显式兼容调用。
- Changes:
  - Added `tools/core/authoring/chapter_compatibility_packs.py`.
  - Moved legacy health-record/traceability module specs, required asset contracts, default core flows, and Chapter 5 screenshot requirements into the compatibility module.
  - `tools/core/authoring/chapter_profile.py` now imports those compatibility packs explicitly and keeps neutral/general-system logic in the generic profile module.
  - Unknown-domain fallback Chapter 6 test tables no longer use traceability-oriented `batch/trace/regulator` names; they now use neutral service/query/security/core-flow contracts.
- Validation:
  - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Continue isolating role aliases, role-responsibility matrices, and compatibility ranking hints.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (role-responsibility compatibility pack split)

- Purpose: 将健康档案/溯源角色职责矩阵行从通用 extraction asset/summary 模块中拆出，避免旧领域角色职责继续作为普通系统抽取逻辑的一部分。
- Changes:
  - Extended `tools/core/extraction/compatibility_domain_packs.py` with `ROLE_RESPONSIBILITY_ROWS` and `compatibility_role_matrix_rows(...)`.
  - `tools/core/extraction/assets.py` now delegates role matrix row construction to the compatibility helper and keeps only neutral fallback role descriptions.
  - `tools/core/extraction/summaries.py` now uses the same compatibility helper while preserving the existing `role_domain_orders` parameter path.
  - Runtime behavior is unchanged for explicitly configured compatibility domains.
- Validation:
  - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/assets.py tools/core/extraction/summaries.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Continue isolating role alias/order heuristics and compatibility scoring hints.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (role-alias compatibility pack split)

- Purpose: 将健康档案/溯源角色识别词表从通用 `extraction/specs.py` 中拆出，先完成物理边界分离，为后续按 workspace semantic profile 激活旧域角色词表做准备。
- Changes:
  - Added `LEGACY_ROLE_PATTERNS` and `LEGACY_ROLE_ALIAS_GROUPS` to `tools/core/extraction/compatibility_domain_packs.py`.
  - `tools/core/extraction/specs.py` now keeps `GENERAL_ROLE_PATTERNS` / `GENERAL_ROLE_ALIAS_GROUPS` and exposes behavior-preserving combined `ROLE_PATTERNS` / `ROLE_ALIAS_GROUPS`.
  - Runtime behavior is intentionally unchanged in this slice; the remaining work is switching activation from always-combined tables to profile/config-driven tables.
- Validation:
  - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extract.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Wire role alias activation to workspace semantic profile / explicit compatibility gates.
  - Continue isolating compatibility scoring hints and add artifact-grep regressions over generated packets.

## 2026-05-10 (chapter-profile hint compatibility pack split)

- Purpose: 将写作画像中剩余的旧健康档案/溯源领域 token、角色 alias 和 Chapter 5 截图排序 hint 从通用 `chapter_profile.py` 中拆出，收窄通用写作画像文件携带旧项目族语义的范围。
- Changes:
  - Added `LEGACY_DOMAIN_TOKEN_GROUPS`, `LEGACY_ROLE_ALIAS_PAIRS`, and `CHAPTER5_LEGACY_MODULE_SCORE_RULES` to `tools/core/authoring/chapter_compatibility_packs.py`.
  - `tools/core/authoring/chapter_profile.py` now imports those compatibility hints explicitly instead of keeping the old-domain lists inline.
  - Runtime behavior is unchanged in this slice; the next step is profile-driven activation instead of static compatibility imports.
- Validation:
  - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 59 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Wire compatibility hint activation to workspace semantic profile / explicit compatibility gates.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (role-alias compatibility activation gate)

- Purpose: 将旧健康档案/溯源角色词表从“物理拆出但仍默认组合”推进到显式激活，避免普通系统默认抽取因为 `patient/doctor/producer/logistics` 页面名或文本词命中旧项目族角色。
- Changes:
  - `tools/core/extraction/specs.py` now exposes `role_patterns(...)`, `role_alias_groups(...)`, and `page_role_candidates(...)` with `include_legacy=False` by default.
  - `tools/core/extraction/section_inputs.py` enables legacy role patterns, page-role candidates, and alias groups only when the workspace semantic profile explicitly uses `health_record` / `traceability` or builtin domain packs are enabled.
  - `tools/core/extraction/summaries.py` no longer owns fixed page-role candidates; callers pass the gated list.
  - `tools/core/selftest.py` now asserts that default ordinary-system extraction does not activate legacy page roles, while explicit legacy mode still recognizes health-record roles.
- Validation:
  - `python3 -m py_compile tools/core/extraction/compatibility_domain_packs.py tools/core/extraction/specs.py tools/core/extraction/summaries.py tools/core/extraction/section_inputs.py tools/core/extract.py tools/core/selftest.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 61 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Wire chapter-profile compatibility hint activation to workspace semantic profile / explicit compatibility gates.
  - Add artifact-grep regressions over generated chapter packets and release summaries.

## 2026-05-10 (chapter-profile compatibility hint activation gate)

- Purpose: 将写作画像中的旧健康档案/溯源 hint 从“物理拆出但仍默认可用”推进到显式激活，避免普通系统因 `patient/doctor/producer` 文本或 `溯源码` 模块名继承旧项目族角色和 Chapter 5 截图排序。
- Changes:
  - `tools/core/authoring/chapter_profile.py` now gates `derive_roles(...)` legacy alias pairs behind `include_legacy_aliases=false` by default.
  - Chapter 5 screenshot compatibility requirements and legacy trace-ranking hints now require `include_legacy_hints`; the gate is enabled only for explicit `health_record` / `traceability` semantic profile domains, matching asset keys, or builtin domain packs.
  - `tools/core/authoring/chapter_compatibility_packs.py` keeps compatibility aliases, including English `patient` and `doctor`, so explicit legacy workspaces still retain old-domain behavior without leaking into neutral defaults.
  - `tools/core/selftest.py` now asserts default ordinary systems do not derive legacy roles or trace screenshot priority, while explicit legacy mode still preserves compatibility behavior.
- Validation:
  - `python3 -m py_compile tools/core/authoring/chapter_compatibility_packs.py tools/core/authoring/chapter_profile.py tools/core/selftest.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 65 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
- Remaining:
  - Add artifact-grep regressions over generated chapter packets, prompt manifests, material packs, and release summaries.
  - Add broader conflict downgrade regressions for ambiguous semantic evidence.

## 2026-05-10 (figure semantic compatibility pack split)

- Purpose: 将图件/E-R 生成中剩余的普通项目族兼容词表从核心流程文件中拆出，避免 `figures/specs.py` 和 `figures/ai_image_generation.py` 继续内联图书、宿舍、考试、审批、商品、报修、预约等项目族语义。
- Changes:
  - Added `tools/core/figures/semantic_compatibility_packs.py`.
  - Moved AI domain forbidden/detection tokens, AI API resource labels, aliases, priorities, and function labels into the compatibility pack.
  - Moved E-R exact labels, token labels, relationship labels, frontend API resource aliases, preferred resources, priorities, and fallback columns into the same explicit compatibility pack.
  - `tools/core/figures/specs.py` and `tools/core/figures/ai_image_generation.py` now keep flow logic and neutral fallbacks, while compatibility data is imported explicitly and remains gated by workspace semantic profile data or `enable_builtin_domain_packs`.
  - `tools/core/selftest.py` now asserts default E-R translation and relationship naming do not activate builtin exam semantics, while explicit builtin compatibility mode still preserves old labels.
  - The bundled Fabric trace selftest fixture now writes an explicit reviewed `traceability` semantic profile and refreshes extract/scaffold/prepare-writing before checking legacy role-matrix assets. This keeps the old fixture valid without enabling global builtin packs for AI prompts.
- Validation:
  - `python3 -m py_compile tools/core/figures/semantic_compatibility_packs.py tools/core/figures/specs.py tools/core/figures/ai_image_generation.py tools/core/selftest.py`
  - targeted `_run_general_system_fixture_stage(...)` probe passed with 71 assertions.
  - targeted `_run_fixture_stage(...)` probe passed with 117 assertions.
  - `python3 tools/cli.py selftest --summary` passed with 10 ordinary-system fixture families and no pending edge families.
  - `python3 tools/cli.py selftest` passed with `fixture_status=0`, `ordinary_system_coverage_status=0`, and 10 ordinary-system fixture families.
- Remaining:
  - Migrate ordinary-system fixture/example semantics from the builtin compatibility pack into fixture-local semantic profiles.
  - Add artifact-grep regressions over generated prompt manifests, material packs, chapter packets, figure maps, and release summaries.

## 2026-05-11 (fixture semantic profile migration and artifact isolation regressions)

- Purpose: 将普通系统族、在线考试、健康档案和旧溯源 fixture 的测试语义从运行时硬编码迁移到 fixture/example profile 数据，继续推进 workflow 与 workspace 隔离。
- Changes:
  - Added fixture-owned `semantic_profile.json` files for library, repair, reservation, dormitory, dashboard, approval, analytics, cross-approval, public-service, and the Fabric trace fixture.
  - Added `workflow/fixtures/profile_examples/online_exam.semantic_profile.json` and `health_record.semantic_profile.json` for non-bundled family examples.
  - `tools/core/selftest.py` now loads fixture/example profiles from disk instead of constructing ordinary-system profile dictionaries in code.
  - Ordinary fixture selftest now refreshes `extract -> scaffold -> prepare-outline` after injecting a fixture profile, ensuring code evidence, project profile, thesis outline, E-R labels, and AI prompt semantics all consume the same workspace-local profile.
  - `general_system_demo` remains a no-profile fixture, preserving the regression that `extract` generates a pending semantic profile instead of silently accepting inferred semantics.
  - Added artifact-grep regression coverage over generated prompt manifests, material packs, chapter packets, thesis outline, figure map, build summary, and release summary.
  - Added conflict coverage proving `question` without an online-exam profile does not inherit exam semantics; existing no-chain medical/traceability and `embedded`/`bed` checks remain in the same regression matrix.
- Validation:
  - `python3 -m py_compile tools/core/selftest.py tools/core/validation/selftest_orchestrator.py`
  - JSON validation for new fixture/profile-example JSON files.
  - `python3 tools/cli.py selftest --summary`
  - targeted `_run_general_system_fixture_stage(...)` follow-up after adding explicit health-profile activation coverage:
    - `/tmp/workflow_bundle_targeted_fixture_7bbr14b6`
    - status `0`
    - assertions `73`
  - targeted `_run_general_system_fixture_stage(...)` and `_run_general_library_fixture_stage(...)` probe passed:
    - `/tmp/workflow_bundle_targeted_fixture_bofyp150`
    - statuses `0 / 0`
    - assertions `72 / 74`
  - `python3 tools/cli.py selftest` passed:
    - summary `/tmp/workflow_bundle_selftest_iuyc2nz3/selftest_summary.json`
    - `fixture_status=0`
    - `ordinary_system_coverage_status=0`
    - `ordinary_system_validated_fixture_count=10`
    - stage assertions `892`, failures `0`
    - active workspace pointer remained absent after the run
- Remaining:
  - No remaining item for this subsystem-sized semantic-isolation batch.

## 2026-05-11 (required AI mainline preflight blocker)

- Purpose: 将 `prepare-figures` 已经执行的 AI 主链硬阻断前移到 `check-workspace` / `release-preflight`，避免发布前检查只覆盖手写 `override_builtin=true` spec，却漏掉默认 AI 主链图未准备、`image_generation.enabled=false` 或默认 spec 不可用的情况。
- Changes:
  - Added `required_ai_mainline_blocking_entries(...)` in `tools/core/figures/orchestrator.py`.
  - `tools/core/runtime/workspace_checks_execution.py` now merges explicit AI override blockers with required AI mainline blockers.
  - Required AI mainline blocking allows an explicit `static_figure_specs.<fig>.override_builtin=true` replacement, so already accepted static PNGs remain a deliberate escape hatch.
  - `tools/core/runtime/workspace_checks_report.py` now renders AI mainline blockers defensively when `expected_path` is absent.
  - Updated `workflow/06-ai-prompt-guide.md`, `workflow/08-dual-platform-release.md`, and `workflow/09-testing-and-regression.md` to state that the six AI mainline figures are default release prerequisites, not only hand-written override specs.
- Validation:
  - `python3 -m py_compile tools/core/figures/orchestrator.py tools/core/runtime/workspace_checks_execution.py tools/core/runtime/workspace_checks_report.py tools/core/workspace_checks.py tools/core/validation/selftest_stage_ai_figures.py`
  - targeted `_run_fixture_stage(...)` probe:
    - `/tmp/workflow_bundle_ai_preflight_probe_f6ua1de7`
    - status `0`
    - assertions `120`
    - new disabled-image-generation preflight assertions passed
  - `python3 tools/cli.py selftest --summary`
  - `python3 tools/cli.py selftest` passed:
    - summary `/tmp/workflow_bundle_selftest_r35h7tg0/selftest_summary.json`
    - `fixture_status=0`
    - `ordinary_system_coverage_status=0`
    - `ordinary_system_validated_fixture_count=10`
    - stage assertions `895`, failures `0`
    - active workspace pointer remained absent after the run

## 2026-05-11 (fixture coverage documentation sync)

- Purpose: 同步当前文档对 bundle fixture 覆盖面的描述，避免 README 和测试文档仍把 `fabric_trace_demo` 误写成唯一保留 fixture。
- Changes:
  - Updated `README.md` to distinguish the minimal `fabric_trace_demo` smoke fixture, `general_*_demo` ordinary-system regression fixtures, and `profile_examples` semantic-profile examples.
  - Updated `workflow/09-testing-and-regression.md` to list `selftest --summary` as the ordinary-system coverage diagnostic entrypoint.
  - Added the expected coverage summary shape: `ordinary_system_validated_fixture_count=10` and `ordinary_system_pending_edge_families=[]`.
  - Fixed Markdown numbering in `workflow/06-ai-prompt-guide.md` so workflow regression, version governance, and AI-figure constraints remain one continuous numbered list.
- Validation:
  - `python3 tools/cli.py selftest --summary`
  - `bash workflow/scripts/check_bundle_sync.sh`
  - `git diff --check`
