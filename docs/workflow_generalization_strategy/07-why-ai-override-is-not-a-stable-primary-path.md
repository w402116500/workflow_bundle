# 早期无约束 AI 生图旁路决策的废止说明

> 状态说明
>
> 这份文档只保留早期决策背景，不再代表当前执行口径。
> 当前正式主链请以 `workflow/README.md`、`workflow/WORKSPACE_SPEC.md`、
> `workflow/WORKSPACE_CONFIG_FIELD_REFERENCE.md`、`workflow/AI_FIGURE_CONTRACT.md`
> 和 `workflow/06-ai-prompt-guide.md` 为准。

## 1. 已废止的旧判断

早期版本曾经把 AI 生图定位为可选旁路，并倾向让正式技术图回到确定性链路。
这个判断的适用前提是：

- AI 只拿到宽泛的 `caption / intent / reference_images`
- prompt 缺少统一合同
- 缺少 `prompt_manifest` 的 `spec_hash` 追踪
- 缺少图像质量门禁
- 缺少项目语义白名单和跨领域禁词
- drawio 家族还存在本地确定性渲染尝试

这些前提现在已经不再成立。

## 2. 当前正式主链

截至当前版本，drawio 家族正式切到受控 AI mainline：

- `3.1` 用例图：AI 主链
- `4.1` 系统架构图：AI 主链
- `4.3` 核心业务流程图：AI 主链
- `4.4` 权限或处理流程图：AI 主链
- `4.5` 查询或反馈流程图：AI 主链
- `5.1` 功能结构图：AI 主链

保留本地确定性链路的图号是：

- `4.2` E-R 图：`dbdia-er`
- `4.6` 时序图：`PlantUML`

drawio 参考资产仍然保留，但只作为 AI prompt、reference image 或 reference guide 输入，不再作为本地渲染执行链。

## 3. 当前 AI 主链的控制边界

当前 AI 图不是无约束旁路。它必须满足这些条件：

- 先执行 `prepare-ai-figures`
- 再由 `prepare-figures` 登记最终 `figure_map`
- prompt 合同强制白色背景、黑色字体、黑色线条
- 图内不得写图号、图题、章节标题、页眉页脚或 `Fig.` / `Figure`
- 参考图只能约束布局、图法、密度、线框和连线风格，不能覆盖当前项目语义
- prompt manifest 必须匹配当前 `prompt_contract_version` 与 `spec_hash`
- 旧 PNG、dry-run manifest、低质量 PNG、错域 prompt 都会阻断发布链

因此，旧文档中“AI 只适合作为旁路”的结论已经被当前工程合同取代。

## 4. 保留这篇文档的目的

这篇文档的作用不是指导执行，而是提醒维护者：

- 不能回到无约束 AI 生图
- 不能恢复 drawio 本地渲染作为默认正式链
- 不能把参考图里的旧系统名称、旧模块名或旧题注复制进当前项目图
- 不能绕过 `prepare-ai-figures -> prepare-figures -> release-preflight/release-verify`

如果后续要调整图件策略，应直接修改当前合同文档和 selftest，而不是恢复本文废止的旧判断。
