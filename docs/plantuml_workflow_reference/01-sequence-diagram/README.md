# 01 Sequence Diagram

## 图型定位

本目录保存当前时序图的正式参考样例。

对应论文章节通常为：

- 系统设计
- 系统实现中的关键流程说明

## 默认工具

当前默认工具：

- `PlantUML`

默认正式链路：

- `.puml` 源文件
- `PlantUML` 渲染
- `png` 导出图

## 当前文件

- 源文件：[`campus_market_order_sequence.puml`](./campus_market_order_sequence.puml)
- 导出清单：[`export_manifest.json`](./export_manifest.json)
- 模板清单：[`template_manifest.json`](./template_manifest.json)
- 输入样例：[`sample_input.json`](./sample_input.json)
- 导出图：[`campus_market_order_sequence.png`](./campus_market_order_sequence.png)
- 运行时：[`plantuml-lgpl-1.2026.2.jar`](./plantuml-lgpl-1.2026.2.jar)

## 当前案例内容

本案例是“校园二手交易系统”的“用户提交订单”时序图样例。

包含参与者：

- 用户
- 前端页面
- 订单控制器
- 订单服务
- 数据库

包含调用顺序：

1. 用户提交订单
2. 前端提交订单请求
3. 控制器调用服务层
4. 服务层查询商品状态
5. 数据库返回商品信息
6. 服务层写入订单与订单项
7. 数据库返回保存结果
8. 服务层返回订单编号
9. 控制器返回下单成功
10. 前端展示提交结果

## 画法规范

当前画法规范来自 [毕设参考图/article.md](../../../毕设参考图/article.md) 中的时序图说明，重点如下：

- 每个参与者使用独立生命线
- 水平箭头表示消息调用
- 时间顺序自上而下
- 参与者名称明确
- 消息编号严格有序

## 当前判断

这类图目前已经适合进入后续 workflow 的正式候选主链：

- 内容表达稳定
- 顺序关系清楚
- 风格比 AI 图更可控
- 比 `drawio` 更适合做严格时序表达

所以后续如果 workflow 需要正式图件分工，时序图应直接默认：

- `PlantUML`

而不是：

- `drawio`
- AI override

## 生成链路说明

当前参考链路：

1. 编写 `.puml`
2. 使用 vendored `PlantUML` jar 导出 `png`
3. 补齐 `export_manifest.json + template_manifest.json + sample_input.json`
4. 将源文件、运行时信息与导出图一起归档

## 参数化模板判断

- 模板级别：`stable`
- 建议接入 workflow：`true`
- 人工微调风险：`low`

后续 workflow 接入时，建议至少保留这几个字段：

- 图号
- 标题
- `.puml` 源路径
- 导出图路径
- 所属章节
- 主要参与者列表
