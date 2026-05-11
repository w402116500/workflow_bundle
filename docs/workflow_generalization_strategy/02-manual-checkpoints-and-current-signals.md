# 当前人工确认点与识别信号

## 1. 为什么这份文档放在工作流泛化目录

这一轮我们优先做的是 **workflow 泛化**，不是平台化。  
所以“当前工作流里哪些点应该停下来给人确认、这些点现在是怎么被识别出来的”，本质上属于 workflow 设计问题，应该放在这里，而不是平台规划目录。

## 2. 当前问题的本质

当前仓库并不是所有人工点都已经正式建模成 approval state。

现实情况是：

- 有一部分人工点已经能从状态机和产物里直接读出来
- 还有一部分人工点仍主要靠 workflow 协议、执行文档和 operator 经验

这会直接影响：

- 新建项目后，新的 Codex 对话能否自动判断“这里该停”
- 当前 workflow 在没有长期聊天上下文时是否依然稳定
- 后续泛化时，哪些点必须补成正式状态

## 3. 当前人工点识别现状表

| 人工点 | 当前是否有显式信号 | 当前主要依据 | 新对话里的 Codex 能否直接判断 | 当前结论 |
|---|---|---|---|---|
| `intake` 后项目接入确认 | 弱 | `intake report`、`missing_inputs`、执行协议 | 部分可以 | 仍偏人工约定 |
| `extract/scaffold` 后项目画像确认 | 弱 | `project_profile`、执行协议 | 部分可以 | 仍偏人工约定 |
| `prepare-outline/prepare-writing` 后大纲确认 | 中 | `thesis_outline`、outline lock policy、执行文档 | 可以部分判断 | 需要更正式状态 |
| 章节 `polished -> reviewed` | 强 | `chapter_queue.status`、`phase_actions`、packet contract | 可以 | 已半显式化 |
| `manual_pending` 章节处理 | 强 | `chapter_queue.status`、chapter mode | 可以 | 已显式化 |
| packet / outline 不同步时停机 | 强 | `packet_outline_status`、`blocking_issues` | 可以 | 已显式化为阻塞点 |
| AI 图验收确认 | 弱 | 图件产物、执行协议 | 不能稳定判断 | 仍偏人工约定 |
| Windows 终稿确认 | 弱 | `final_summary`、终稿文件、执行协议 | 不能稳定判断 | 仍偏人工约定 |
| 最终交付确认 | 弱 | `release_summary` / `final_summary`、执行协议 | 不能稳定判断 | 仍偏人工约定 |

## 4. 当前新对话里的 Codex 实际靠什么判断

新对话里的 Codex 当前主要靠这几类信号判断：

- `resume / workspace_snapshot`
  - `phase`
  - `next_commands`
  - `blocking_issues`
  - `chapter_status`
- `chapter_queue.json`
  - `pending`
  - `prepared`
  - `drafted`
  - `polished`
  - `reviewed`
  - `manual_pending`
- chapter brief / packet / workflow 文档
  - “人工确认通过后，再进入 reviewed”
  - “目录锁定后再继续写章”
  - “packet 不同步时先重建”

也就是说：

- 对显式状态，它可以较稳定地判断
- 对协议性人工点，它还需要读文档并遵守 execution protocol

## 5. 为什么这会成为泛化工作的关键问题

泛化之后，workflow 面向的项目会更多样：

- 普通校园系统
- 管理系统
- 电商系统
- 业务处理系统

这意味着：

- 项目理解更容易出错
- 大纲更容易生成偏
- 图件和测试规则更容易误配

所以泛化不是只改：

- 默认画像
- 抽材 schema
- 章节合同

还必须考虑：

- 哪些节点必须显式停下来给人确认
- 新对话里的执行者是否能稳定知道这里应该停

## 6. 对当前泛化路线的直接影响

这件事和工作流泛化路线里的第五批直接相关：

- `scaffold` / `prepare-outline` / `prepare-writing` 之间的状态推进
- 画像校准关卡
- fixture 和 selftest 回归保护

也就是说，后续在做通用化时，不应该只改“能生成什么”，还要改“什么时候必须停下来确认”。

## 7. 当前结论

一句话总结：

> 当前 workflow 已经能显式识别一部分人工点，但还不能系统化、稳定地识别全部人工点。

所以在通用化过程中，除了改项目画像、模块识别和章节骨架，还要逐步把关键人工点从“文档约定”升级成“正式状态”。
