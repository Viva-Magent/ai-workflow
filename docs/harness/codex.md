# Codex 使用指南

按 [README](../../README.md) 关联目录后，在目标项目里选择技能。Windows 使用目录联接，Linux 使用符号链接。工作流仓库提供指令和脚本，实际操作留在目标项目。

## 开始使用

- `$poteto-mode 只读分析当前项目，列出入口文件和验证命令` 调用[总调度](../../skills/poteto-mode/SKILL.md)，按任务选择流程。
- `$architect 为这个接口设计两种参数结构` 直接调用[单个技能](../../skills/architect/SKILL.md)。
- `$setup-pstack` 只读检查安装和角色设置。它是当前唯一允许自动匹配的技能。其他技能通过各自的 `agents/openai.yaml` 设置 `policy.allow_implicit_invocation: false`，可从技能选择器显式调用。

同一任务可以直接追问。开始新任务或需要确保使用某个技能时，重新选择该技能。日常开发完成本地验证后汇报结果。提交、推送、创建 PR 和合并分别按用户授权执行。

## 子 Agent

[poteto-agent](../../agents/poteto-agent.toml) 负责单项任务。[comment-sicko](../../agents/comment-sicko.toml) 会修改范围内的代码注释，只读审查时不调用。所有角色沿用 Codex 默认模型和推理设置。缺少独立审查时标明验证范围。

直接使用 `$secretary 整理收件箱` 或 `$teacher 整理当前对话`，无需先调用总调度。两者使用[独立的本机资料目录](./personal-memory.md)。只有整理本次对话的老师需要继承聊天历史。已发送到主对话的附件仍占用上下文。要减少占用，请将文件放入本机 `secretary/inbox` 后调用秘书。

用户角色位于 `$CODEX_HOME/agents`，默认是 `~/.codex/agents`。项目级角色位于 `.codex/agents`。项目技能放在 `.agents/skills`，用户技能放在 `~/.agents/skills`。

## 私人老师

[`$teacher`](../../skills/teacher/SKILL.md) 整理对话时默认保存知识笔记。讲解、学习、复习和测验默认只读。记过某个知识点，不代表已经学会它。

| 你可以这样说 | 老师会怎么做 |
|---|---|
| `$teacher 教我 Java 并发，我想定位计数错误` | 围绕实际目标选一个例子，必要时先了解你的基础。 |
| `$teacher 考考我线程安全` | 一次问一道题。直接回答即可，老师会接着点评。 |
| `$teacher 记住我的 Java 并发学习目标，以后持续记录这个主题的进度` | 保存目标，按答题或实际应用的证据更新该主题的学习记录。 |
| `$teacher 继续学习 Java 并发` | 即使另开对话，也可以根据已保存的目标和记录选择下一步。 |
| `$teacher 今天复习什么` 或 `$teacher 我在 Java 并发上有哪些盲区` | 根据已有证据安排复习或指出薄弱点，证据不足时说明。 |
| `$teacher 记住我喜欢先看例子，再学原理` | 保存教学偏好。 |
| `$teacher 生成一个能单步演示线程交错的 HTML 课件` 或 `$teacher 生成一份锁的速查表` | 生成指定材料，返回本地链接。 |

只想保留一次结果时，可以在答题时补充“记录这次测验的结果”。用 `$teacher 停止记录 Java 并发的进度` 结束该主题的持续记录，已有记录会保留。

## 检查仓库和安装

在工作流仓库根目录使用 Python 3.11 或更高版本，环境需有 PyYAML。Windows 可用 `py -3.11`，Linux 可用 `python3`。

```sh
python scripts/check-workflow.py
python scripts/check-workflow.py --installed
```

第一条检查技能头部、调用策略、工作流清单、文档引用和 TOML 角色。第二条还检查本机的两个目录链接。客户端实际加载情况需另行核对。

## 工作流回归检查

按[验证清单](./playbook-checks.md)在临时项目里走完任务。下面的命令在本地使用模拟的 GitHub 响应，无需创建 PR。

```sh
cd skills/poteto-mode/scripts
bun install --frozen-lockfile --ignore-scripts
bun run typecheck
bun test watch-pr
```

更多配置见 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)和[子 Agent 文档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。
