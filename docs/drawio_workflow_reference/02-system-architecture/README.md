# 系统架构图参考

## 图定位

本图用于展示系统的总体技术结构，适合出现在：

- 系统设计章节
- 总体架构小节

它适合表达：

- 用户角色层
- 前端层
- 后端服务层
- 数据与支撑层

## 当前文件

- 源文件：`campus_market_architecture.drawio`
- XML 副本：`diagram.xml`
- 模板清单：`template_manifest.json`
- 输入样例：`sample_input.json`
- 正式导出 PNG：`campus_market_architecture_exported.png`
- 裁切可读 PNG：`campus_market_architecture_trimmed.png`

## 当前画法规范

本图按传统“系统架构图”的思路整理，强调：

- 分层表达
- 层内组件分组
- 层间交互箭头
- 论文主图观感

当前这版采取的是：

- 黑白分层风格
- 自上而下的结构层次
- 组件框和层级边界清楚

## 当前生成链路

1. 在本地 `drawio` editor 中生成和调整 `.drawio`
2. 使用 `drawio` 原生导出链生成 `png`
3. 继续保留 `campus_market_architecture_trimmed.png` 作为人工查看的裁切可读版

## 当前边界

这类图方向是对的，但仍可继续优化：

- 各层间距
- 层内模块密度
- 箭头排布
- 版心紧凑度

## 当前结论

系统架构图同样适合由 `drawio` 承担正式图源角色，是后续 workflow 应优先保留的 `drawio` 图型之一。

## 参数化模板判断

- 模板级别：`stable`
- 建议接入 workflow：`true`
- 人工微调风险：`medium`

也就是说，这一类图已经适合做参数化模板，但当层内组件数量变化较大时，仍建议人工压一轮间距和箭头排布。

当前正式导出状态已收口为：

- `png`

其中：

- `campus_market_architecture_exported.png` 是正式原生位图导出件
- `campus_market_architecture_trimmed.png` 仅作为辅助查看件保留
