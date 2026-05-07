# 01 E-R Diagram

## 图型定位

本目录保存当前 `E-R` 图的正式参考样例。

对应论文章节通常为：

- 数据库设计
- 系统设计中的数据结构小节

## 默认工具

当前默认工具：

- `dbdia-er`

默认正式链路：

- `.dbdia` 源文件
- `dbdia-er` 渲染
- `png` 导出图

## 当前文件

- 源文件：[`campus_market_er.dbdia`](./campus_market_er.dbdia)
- 导出清单：[`export_manifest.json`](./export_manifest.json)
- 模板清单：[`template_manifest.json`](./template_manifest.json)
- 输入样例：[`sample_input.json`](./sample_input.json)
- 导出图：[`campus_market_er.png`](./campus_market_er.png)

## 当前案例内容

本案例是“校园二手交易系统”的最小 `E-R` 图样例。

包含实体：

- 用户
- 商品
- 订单
- 订单项
- 分类

包含关系：

- 用户发布商品
- 用户创建订单
- 订单包含订单项
- 订单项关联商品
- 商品属于分类

## 画法规范

当前画法规范来自 [毕设参考图/article.md](../../../毕设参考图/article.md) 中的 `E-R` 图说明，重点如下：

- 实体使用矩形
- 属性使用椭圆
- 主键属性加下划线
- 关系使用菱形
- 连线需要表达关系方向和基数
- 不把关系误画成实体

## 当前判断

这类图目前是现有工具测试里最成熟的一类：

- 内容表达稳定
- 风格接近传统论文图
- 不需要 AI 重画
- 比 `drawio` 更适合进入后续 workflow 正式主链

所以后续如果 workflow 需要正式图件分工，`E-R` 图应直接默认：

- `dbdia-er`

而不是：

- `drawio`
- AI override

## 生成链路说明

当前参考链路：

1. 编写 `.dbdia`
2. 使用 `dbdia-er` 导出 `png`
3. 补齐 `export_manifest.json + template_manifest.json + sample_input.json`
4. 将源文件与导出图一起归档

## 参数化模板判断

- 模板级别：`stable`
- 建议接入 workflow：`true`
- 人工微调风险：`low`

后续 workflow 接入时，建议至少保留这几个字段：

- 图号
- 标题
- `.dbdia` 源路径
- 导出图路径
- 所属章节
- 主要实体列表
