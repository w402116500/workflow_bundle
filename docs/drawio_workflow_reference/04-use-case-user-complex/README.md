# 单角色复杂用例图参考

## 图定位

本图是在“普通用户”单角色基础上，进一步加入少量 `include/extend` 关系后的复杂用例图。

它用于验证：

- 单角色图在复杂度提升后是否仍然可读
- `drawio` 是否能承载论文中较复杂但仍可控的用户用例图

## 当前文件

- 源文件：`campus_market_use_case_user_complex.drawio`
- XML 副本：`diagram.xml`
- 模板清单：`template_manifest.json`
- 输入样例：`sample_input.json`
- 原生导出 PNG：`campus_market_use_case_user_complex_exported.png`
- 预览参考图：`preview.png`（仅供排版参考，不作为正式导出件）

## 当前画法规范

本图的约束仍然保持克制：

- 只保留一个主角色
- 中间放主用例
- 右侧放少量扩展或包含用例
- 不把它画成功能结构图
- 不把它画成内部流程图

## 当前生成链路

1. 先保留主用例
2. 再补少量 `include/extend`
3. 在本地 `drawio` editor 中微调布局
4. 通过 `drawio` 原生导出链导出 `png`
5. 保留预览图作为当前参考结果

## 当前结论

这张图说明：

- 复杂单角色用例图比多角色总览图更适合作为论文主力用例图
- `drawio` 在这类图上可用，而且当前已经有原生 `png` 导出
- 但它当前仍更适合做“可调参考图”，还不是最成熟的正式图主链

## 参数化模板判断

- 模板级别：`candidate`
- 建议接入 workflow：`true`
- 人工微调风险：`high`

这类图当前更适合做“候选模板”，后续若参数变化大，通常仍需要人工压椭圆间距和关系线。
