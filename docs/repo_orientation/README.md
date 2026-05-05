# Repository Orientation

本目录用于保存针对 `workflow_bundle` 仓库本身的代码通读结果，方便后续接手、维护和继续开发时快速建立上下文。

## 目录用途

- `01-architecture-map.md`
  - 仓库的模块分层、目录职责、运行数据流和自研/样例/vendor 边界。
- `02-entrypoints-and-command-routing.md`
  - 常用命令如何路由到 `tools/core/*`，以及排障时该先看哪些文件。
- `03-maintenance-priorities.md`
  - 当前维护优先级、已确认问题、后续建议修改顺序。
- `04-template-vs-legacy-audit.md`
  - 区分哪些属于可保留的通用模板能力，哪些已经是旧项目/旧学校/旧测试证据残留。
- `05-structure-reorganization-blueprint.md`
  - 定义 `tools/core/` 与 `workflow/` 的下一轮目标结构、迁移规则和分批重整顺序。
- `06-compat-shim-policy.md`
  - 记录当前平铺 compatibility shim 的统一规则、保留边界，以及未来可淘汰前提。

## 阅读顺序

1. 先读 `01-architecture-map.md`
2. 再读 `02-entrypoints-and-command-routing.md`
3. 再读 `03-maintenance-priorities.md`
4. 最后读 `04-template-vs-legacy-audit.md`
5. 如果要继续做仓库结构重整，再读 `05-structure-reorganization-blueprint.md`
6. 如果要判断哪些旧平铺文件还能删、哪些必须继续保留，再读 `06-compat-shim-policy.md`

## 适用边界

- 本目录面向公共 `workflow_bundle` 仓库，而不是某个具体 thesis workspace。
- 这里描述的是 bundle 的正式入口、实现结构和维护建议，不替代真实 workspace 的 `resume` / `handoff` 输出。
- 与具体论文正文、具体学校模板或具体机器环境强绑定的执行细节，不放在这里。
