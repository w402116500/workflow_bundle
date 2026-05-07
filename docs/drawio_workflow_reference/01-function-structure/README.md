# 功能结构图参考

## 图定位

本图用于展示系统的整体功能层级结构，适合出现在：

- 需求分析章节
- 系统设计章节
- 系统功能总览位置

这是当前 `drawio` 路线里，最适合优先进入正式 workflow 的图型之一。

## 当前文件

- 源文件：`campus_market_function_structure.drawio`
- XML 副本：`diagram.xml`
- 模板清单：`template_manifest.json`
- 输入样例：`sample_input.json`
- 正式导出 PNG：`campus_market_function_structure_exported.png`

## 当前画法规范

本图按传统毕设“功能模块图/整体功能结构图”的思路整理，核心规范如下：

- 顶层保留一个系统名称框
- 结构采用树状分层
- 二级可作为角色或功能域分组
- 三级功能模块使用统一尺寸的矩形框
- 三级框顶边和底边应齐平
- 图整体以黑白风格为优先，避免花哨配色

当前这版已经落实的关键点：

- 黑白风格
- 顶层系统框
- 二级分组
- 三级窄框统一
- 三级框齐平
- 整体版式比早期测试稿更紧凑

## 适合 workflow 的原因

这类图的结构天然稳定：

- 顶层系统名
- 二级模块分组
- 三级功能点

它比用例图更容易规则化生成，也更适合：

- 先由 workflow 输出模块树
- 再映射成 `drawio` 排版

## 当前生成链路

1. 先根据测试案例抽出模块树
2. 在本地 `drawio` editor 中调整排版
3. 保留 `.drawio` 正式源文件
4. 导出 `png`

## 当前结论

功能结构图是当前最适合用 `drawio` 进入后续 workflow 的图型之一。

## 参数化模板判断

- 模板级别：`stable`
- 建议接入 workflow：`true`
- 人工微调风险：`low`

也就是说，这一类图后续最适合优先走：

- 固定版式
- 只替换系统标题、分组标题和模块列表
- 尽量不重排主体骨架

当前推荐的 workflow 消费顺序是：

1. `campus_market_function_structure_exported.png`
