# widened `general_system` 适用范围与边界

## 目的

这份文档回答的不是“普通系统泛化有没有做”，而是：

- widened `general_system` 现在**适合接什么类型的真实项目**
- 哪些项目虽然也算普通信息系统，但**已经接近当前合同边界**
- 出现什么信号时，应该考虑把 `general_system` 再拆成多个 chapter-contract variant

它是 [13-ordinary-system-validation-coverage-matrix.md](13-ordinary-system-validation-coverage-matrix.md) 的解释层：

- `13` 负责证明“已经验证过什么”
- 本文负责说明“后续真实项目来了该怎么判断能不能直接套这条 generalized mainline”

## 当前 widened `general_system` 是什么

当前 widened `general_system` 不是“所有普通项目都能一把梭”的万能模板。

它更准确的定位是：

- 一个适用于**本科系统设计与实现类论文**的普通信息系统主合同
- 默认面向：
  - Web 管理系统
  - 信息管理系统
  - 带角色、模块、业务流、查询反馈、测试资产的常见项目

它当前稳定的核心结构是：

- Chapter 5 模块家族：
  - `identity`
  - `service`
  - `content`
  - `query`
  - `security`
- Chapter 6 测试合同：
  - `identity-test-table`
  - `service-test-table`
  - `content-test-table`
  - `query-test-table`
  - `security-test-table`
  - `core-flow-test-table`
  - `nonfunctional-test-table`
- 图件默认主链：
  - AI mainline：用例图、系统架构图、流程图、功能结构图
  - `dbdia-er`：E-R 图
  - `PlantUML`：时序图

## 当前最适合直接接入的项目族

下面这些类型，当前可以优先视为 widened `general_system` 的直接适用对象：

1. 资产/台账/基础 CRUD 类系统
   - 例如资产管理、物品管理、设备管理、档案管理

2. 图书/课程/库存/目录管理类系统
   - 例如图书管理、教材管理、库存管理、目录检索系统

3. 报修/工单/售后处理类系统
   - 例如校园报修、工单派发、服务处理、状态流转系统

4. 预约/订座/时间槽类系统
   - 例如场地预约、实验室预约、订座、资源预约系统

5. 宿舍/物业/后勤管理类系统
   - 例如宿舍管理、物业管理、住户管理、后勤运维系统

6. 看板/报表/后台分析类系统
   - 例如运营后台、指标看板、告警规则、报表查询导出系统

7. 审批/申请流类系统
   - 例如请假审批、报销审批、申请流、节点流转系统

8. 强分析/决策看板类系统
   - 例如指标目录、预警规则、趋势分析、报表导出系统

9. 跨部门/多级审批类系统
   - 例如升级审批、会签、跨部门退回、重提处理系统

10. 非校园公共服务类系统
   - 例如市民服务、客服受理、运营处理、满意度评价系统

## 为什么这些项目现在能直接接

因为这 10 类已经经过 widened `general_system` 统一合同验证，且共同满足这些前提：

- 有明确角色
- 有相对稳定的业务模块
- 有正常的业务流或审批流
- 有查询/反馈/统计之类结果视图
- 能自然落入 `identity/service/content/query/security` 五族
- 第 6 章测试能自然拆成模块功能测试 + 业务流程测试 + 非功能测试

换句话说，这类项目虽然业务名词不同，但论文结构很像：

- 第 3 章能写需求
- 第 4 章能写架构、流程、数据库、时序
- 第 5 章能按模块实现展开
- 第 6 章能按模块测试和流程测试展开

## 当前仍不建议直接乐观套用的边界

原先的 analytics-heavy、跨部门审批、非校园公共服务边界已经纳入 10 族 fixture 覆盖。下面这些项目仍不是不能接，而是不能默认认为 widened `general_system` 一定自然：

1. 以推荐、排序、搜索召回为核心的系统
   - 当前 `query` 族能容纳常规查询与反馈
   - 但还没有专门为搜索/推荐核心项目设计 chapter contract

2. 高度 BI 化或算法建模型系统
   - 如果系统实现主体不是业务流程，而是数据处理、指标建模、算法推断或复杂可视化分析
   - 当前合同虽然覆盖 analytics-heavy backoffice，但还不是专门的 BI/算法论文合同

3. 强移动端或 IoT 设备协同系统
   - 如果核心实现依赖设备采集、端云协同、离线同步或实时消息
   - 当前合同仍更偏 Web 管理系统与普通信息系统

## 遇到什么信号时该考虑拆 variant

后面接真实项目时，如果出现下面这些信号，不建议继续硬撑单一 `general_system`：

1. 同一类项目连续两次都需要大量改 Chapter 5 模块标题
   - 说明五族模块还不够贴那一类项目

2. 第 6 章测试表总是需要新增一整类测试合同
   - 说明当前测试合同不再适配

3. 第 4 章默认图件总是缺一类核心图
   - 说明这一类项目的系统设计表达方式已经和现有主线有偏差

4. `service/content/query` 的边界频繁混乱
   - 说明该项目族的模块家族需要单独命名体系

5. 同一类真实项目多次逼出专门提示词或章节说明
   - 说明它更适合独立 variant，而不是继续放在 widened `general_system` 里

## 当前建议的使用策略

现在更合理的使用策略不是：

- 看见普通系统就直接套

而是：

1. 先判断项目是不是这 10 类中的近邻
2. 如果是，优先走 widened `general_system`
3. 如果只是部分像，先跑 generalized mainline，但重点盯：
   - Chapter 5 模块展开是否自然
   - Chapter 6 测试表是否自然
   - 图件是否还够用
4. 如果连续逼出特判，再考虑拆 variant

## 与后续 workflow 实施的关系

这份文档意味着后面的 generalized workflow 不该再问：

- “普通系统到底能不能接”

而应该问：

- “当前真实项目属于 widened `general_system` 的哪一类近邻”
- “它是否已经接近 variant 拆分边界”

所以后续更重要的动作不是继续盲加 fixture，而是：

- 拿真实项目验 widened `general_system`
- 识别哪些真实项目已经逼近边界
- 只有在边界反复出现时，再拆新的 ordinary-system variant
