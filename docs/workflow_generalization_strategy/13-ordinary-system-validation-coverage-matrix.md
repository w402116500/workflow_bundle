# 普通系统验证覆盖矩阵

## 目的

这份文档不再讨论“普通系统泛化是否值得做”，而是回答两个更具体的问题：

- widened five-family `general_system` 合同当前已经实际覆盖了哪些普通系统项目族
- 当前是否还存在已知未覆盖的长尾边界

它和 `selftest` 是一体的：

- 本文负责给人读
- `selftest_summary.json` 里的 `ordinary_system_coverage_summary` 负责给机器读

## 当前稳定普通系统合同

当前 widened `general_system` 合同的稳定部分是：

- Chapter 5 模块家族：
  - `identity`
  - `service`
  - `content`
  - `query`
  - `security`
- Chapter 6 测试表合同：
  - `identity-test-table`
  - `service-test-table`
  - `content-test-table`
  - `query-test-table`
  - `security-test-table`
  - `core-flow-test-table`
  - `nonfunctional-test-table`
- 普通系统共同前提：
  - `project_capabilities.blockchain = false`
  - 不要求 `contracts/chaincode`
  - `material_pack` 不出现 `blockchain_design`
  - `project_profile.metadata.domain_key = general_system`

## 当前已验证的 10 类普通系统项目族

| Fixture | 项目族 | 主要覆盖点 | 当前结论 |
| --- | --- | --- | --- |
| `general_system_demo` | 资产管理 / 基础 CRUD | 核心信息系统基线、资产记录、归属状态 | 通过 |
| `general_library_demo` | 图书管理 | 目录/库存、借阅归还、查询流转 | 通过 |
| `general_repair_demo` | 报修 / 工单 | 提交、派单、状态流转、反馈 | 通过 |
| `general_reservation_demo` | 预约 / 订座 | 时间槽、容量约束、预约结果反馈 | 通过 |
| `general_dormitory_demo` | 宿舍 / 物业 | 后勤运维、住宿资产、住户反馈 | 通过 |
| `general_dashboard_demo` | 看板 / 后台分析 | 看板发布、预警规则、报表查询导出 | 通过 |
| `general_approval_demo` | 审批 / 申请流 | 模板节点、提交/审批/驳回/重提、进度查询 | 通过 |
| `general_analytics_demo` | 强分析 / 决策看板 | 指标目录、预警记录、趋势对比、报表导出 | 通过 |
| `general_cross_approval_demo` | 跨部门 / 多级审批 | 升级审批、会签、跨部门回退、重提 | 通过 |
| `general_public_service_demo` | 公共服务 / 非校园工单 | 市民端、客服端、运营端、处理评价 | 通过 |

## 当前能说明什么

这 10 族联合起来，已经能说明：

- widened `general_system` 合同不只适用于最简单的 CRUD 校园系统
- 它已经跨过了：
  - 事务处理型
  - 查询反馈型
  - 时间预约型
  - 后勤物业型
  - analytics-first 后台型
  - approval-first 申请流型
  - analytics-heavy 决策支撑型
  - 跨部门多级审批型
  - 非校园公共服务型
- 当前 generalized ordinary-system 主线，已经不再依赖旧的：
  - `generic_blockchain`
  - traceability flavored builtin figure naming
  - 隐式人工 review 约定

## 当前边界覆盖状态

截至当前 `selftest --summary`，原先列出的三类长尾边界已经被纳入 fixture-backed coverage：

- 更强 analytics-first 的信息管理系统 -> `general_analytics_demo`
- 更复杂的跨部门审批系统 -> `general_cross_approval_demo`
- 非校园语义、角色不对称更强的公共服务系统 -> `general_public_service_demo`

当前机器可读摘要中 `ordinary_system_pending_edge_families` 应为空数组。

## 当前建议

当前阶段不建议继续机械增加 fixture 数量。更有价值的是：

1. 先把当前 10 族覆盖矩阵作为正式 generalized contract 证据保留。
2. 后续只有在出现真实新项目族冲击当前合同边界时，再新增针对性 fixture。
3. 若某类长尾项目多次逼出特判，再考虑是否把 `general_system` 拆成多个 ordinary-system chapter-contract variant。

## 与后续实施的关系

这份覆盖矩阵意味着：

- 第 3 批剩余工作不再是“继续证明普通系统能不能通”
- 而是“识别什么时候 widened `general_system` 需要分化成多个变体”

所以后面真正的演进信号应该是：

- 是否出现连续真实项目，让同一套 5 族合同明显不自然
- 是否需要把某些 chapter contract 从 `general_system` 中拆成专门 variant
