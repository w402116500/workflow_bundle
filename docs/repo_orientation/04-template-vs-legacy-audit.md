# Template vs Legacy Audit

> Historical audit note: older line-number references below come from pre-split snapshots and should be read as approximate evidence anchors rather than current exact locations. Old root-level helper file names in this document are historical evidence labels, not current architectural truth.

本文件用于区分 `workflow_bundle` 仓库中的两类内容：

- 可保留的通用模板能力
- 已经过于绑定旧项目、旧学校模板或旧测试证据的残留

结论不是“凡是旧领域都删掉”，而是按保留方式分层：

1. 可以继续保留在 core
2. 可以保留，但应改成显式 profile / pack / example data
3. 不应继续放在 core，应该移出或归档

## 1. 可保留的内容

### 1.1 工作流骨架与发布链

这些属于 bundle 的核心价值，应继续保留在 core：

- `tools/cli.py`
- `tools/core/runtime_state.py`
- `tools/core/workspace_checks.py`
- `tools/core/build_final_thesis_docx.py`
- `tools/core/validation/citation_links.py`
- `tools/verify_citation_links.py`
- `workflow/scripts/*.sh`

### 1.2 “领域 profile 机制”本身

以下机制本身是可保留的：

- 域识别：`health_record` / `traceability` / `generic_blockchain`
- 角色归一化与排序
- Chapter 5 / Chapter 6 资产合同
- 按 domain 生成架构图 / 用例图 / 流程图
- 按 domain 生成 code evidence / material pack / writing prompt

对应代码位置包括：

- `tools/core/extract.py`
- `tools/core/authoring/chapter_profile.py`
- `tools/core/extraction/code_evidence.py`
- `tools/core/figure_assets.py`
- `tools/core/writing.py`

### 1.3 文档版式 profile 机制

`document_format.profile` 这套扩展点应该保留：

- `tools/core/document_format.py`
- `tools/windows/postprocess_word_format.ps1`
- `workflow/10-document-format-profiles.md`

应保留的是“profile 机制”，不是某一个学校模板一定要留在 core。

## 2. 保留但应改成显式 profile / pack 的内容

### 2.1 `health_record` / `traceability` 领域模板

以下内容说明仓库已经沉淀出两套真实可用的 thesis 模板：

- `tools/core/extract.py` 的 domain detection / role normalization 路径
- `tools/core/authoring/chapter_profile.py` 的 domain-conditioned chapter contract
- `tools/core/extraction/code_evidence.py` 的 domain-conditioned code evidence path
- `tools/core/figure_assets.py` 与 `tools/core/figures/*` 子模块中的 domain-conditioned figure payload path

这些内容本身可保留，因为它们提供了：

- 领域识别
- 角色识别
- 章节分工
- 资产约束
- 图件语义

但更合理的形态应是：

- `profiles/health_record/*`
- `profiles/traceability/*`

而不是继续把全部规则直接堆在 `core/*.py` 里。

### 2.2 领域级的图件/章节模板

以下 domain payload 仍有保留价值：

- `tools/core/figure_assets.py` 与 `tools/core/figures/payloads.py` 中的 domain payload 组装层
- `tools/core/authoring/chapter_profile.py` 中的 domain-conditioned chapter and asset contract layer

它们应保留为显式 domain packs，而不是继续默认埋在 core。

## 3. 明确属于旧项目残留的内容

### 3.1 真实测试证据常量写死在 core

这是当前最强的旧项目残留：

- `tools/core/extract.py` 中仍可能命中的 health-record test/demo wording and evidence sample constants

这里直接写死了：

- 路由：`#/doctor/records`、`#/patient/records`
- 业务 ID：`档案 35`、`授权 19`
- 时间戳：`2026-04-09 14:00:12`、`2026-04-09 14:02:07`、`2026-04-09 14:02:20`
- 手机号：`13705490741`、`13605490742`
- 固定文案：`2026-04-09 真实参数前端全流程手动测试文档`

这类内容不属于模板能力，而是旧项目真实证据样本。

### 3.2 固定截图命名与章节映射

这也是明显的旧项目残留：

- `tools/core/page_screenshot_assets.py`
- `tools/core/figures/page_screenshots.py`
- `tools/core/extract.py` 中仍保留的 screenshot contract call path

这里固定了健康档案旧项目的一整套截图命名体系，例如：

- `03-doctor-profile`
- `09-patient-confirm-dialog`
- `17-doctor-record-view-granted`
- `health-access-status-search`

以及它们和 Chapter 5 小节名之间的绑定。

这类内容应迁移为：

- domain-specific screenshot pack
- workspace-level screenshot mapping contract

而不是继续默认放在 core。

### 3.3 茶叶溯源的数据库/业务命名写入 core

以下位置保留了明显的“茶叶溯源项目”具体命名：

- `tools/core/extract.py`
- `tools/core/authoring/chapter_profile.py`
- `tools/core/extraction/code_evidence.py`
- `tools/core/figure_assets.py` 与其 domain payload path

例如：

- `tea_batch`
- `tea_farm_record`
- `tea_inspection_report`
- `tea_trace_code`
- `茶农 / 加工厂 / 质检机构 / 物流商`

这里需要区分两层：

- `traceability` 作为领域 profile：可保留
- `tea_*` 作为具体项目 schema：属于旧项目残留

### 3.4 学校模板写在 core runtime

以下内容不是 bug，但属于强学校绑定残留：

- `tools/core/document_format.py`
- `tools/core/docformat/profiles.py`
- `tools/windows/postprocess_word_format.ps1`
- `workflow/10-document-format-profiles.md`

其中明确出现了：

- `cuit-undergrad-zh`
- `成都信息工程大学学士学位论文`

这里应区分：

- 保留：profile 机制
- 下沉：某学校的具体 profile 数据

当前已经完成两步下沉：

- 共享 profile 数据源迁移到了 `workflow/configs/document-format-profiles.json`
- Python 与 PowerShell 运行时都开始从这份共享配置读取 profile
- `cuit-undergrad-zh` 已经进一步拆到 `workflow/configs/document-format-profiles/cuit-undergrad-zh.json`

当前剩余的问题是：

- `legacy` 仍然和 profile loader 紧密耦合，是基础共享 profile
- school profile pack 机制已经出现，但还没有完全推广成更通用的 pack 目录约束与文档约束

### 3.5 `writing.py` 的旧领域偏置

以下内容会直接把旧领域偏置带进自动生成流程：

- `tools/core/writing.py`
- `tools/core/authoring/packets.py`
- domain-conditioned literature/theme/query routing around the current chapter-writing path

主要问题有：

- Fabric 默认 literature query 带 `traceability audit`
- chapter theme 默认大量携带 `traceability`
- Chapter 1 引导语直接假设“传统溯源机制无法解决真实性、协作、追责问题”

## 4. 审计结论

### 4.1 可以继续保留在 core

- workflow CLI / runtime / release / verify 骨架
- domain/profile 扩展点机制
- document format/profile 扩展点机制

### 4.2 可以保留，但应尽快从 core 中抽离

- `health_record` 领域模板
- `traceability` 领域模板
- 用例图/架构图/章节资产合同
- 学校模板 profile 数据

### 4.3 应优先视为旧项目残留并清理

- 固定手机号、业务 ID、时间戳、真实路由文案
- 固定截图 stem / selection_group / Chapter 5 文件名映射
- `tea_*` 这类具体 schema 名称进入 core 默认逻辑
- generic writing 流程里默认 traceability prompt/query

## 5. 建议清理顺序

1. 先清 `extract.py` 中的真实测试证据常量
2. 再清 `page_screenshot_assets.py` 与 `extract.py` 中的固定截图合同
3. 再把 `tea_*` schema 从 core traceability 分离到 domain pack
4. 再把 `writing.py` 中的 traceability 偏置改成 domain-conditioned prompt/query
5. 最后把 `cuit-undergrad-zh` 从 core runtime 下沉为可选 school profile pack
