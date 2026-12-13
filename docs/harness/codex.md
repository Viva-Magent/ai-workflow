# Codex 适配指南

在 Codex 中运行 [poteto-mode](../../skills/poteto-mode/SKILL.md) 时，主对话和子 Agent 都按下表解释上游的 Cursor 指令。沿用当前会话的权限、用户授权范围和工具参数。工作流中提到自动执行的步骤不会扩大授权。

## 入口和路径

- 在 Codex 中输入 `$poteto-mode`，或用 `$architect` 单独调用技能。技能内部的 `/architect` 表示读取同一套技能中的 `skills/architect/SKILL.md` 并执行。
- 从 `skills/poteto-mode/playbooks/` 选择工作流。各项任务仍在用户的项目目录中执行。工作流仓库只提供指令和脚本。
- 按 [README](../../README.md) 关联目录后，Windows PowerShell 7 用 `(Get-Item "$HOME\.agents\skills").Target` 查看真实技能目录，Linux 用 `realpath ~/.agents/skills`。它的父目录是工作流仓库根目录。
- `$poteto-mode` 会要求先读本指南。单独调用其他技能时，可在提示词里指定这份文件的绝对路径。

## 工具对照

| 上游指令 | Codex 中的处理方式 |
| --- | --- |
| `AskQuestion` | 需要用户决定时使用当前会话的提问工具。工具不可用时直接在对话中提问。 |
| `todolist` | 有计划工具时就用它跟踪步骤，否则在对话中简述进度。 |
| `Task` | 在允许委派时用 `spawn_agent`。将 `subagent_type` 对应到 `agent_type`，具体参数以当前工具定义为准。 |
| `run_in_background` | 省略该字段。记录子任务标识，继续独立工作。需要结果时用 `wait_agent` 或等待完成通知。 |
| `resume` | 需要保留原任务的上下文时，向原 Agent 发送后续任务。无法恢复时传入已有证据和剩余任务。 |
| `readonly: true` | 明确要求只读并复核工作树变化。不要把文字要求当作沙盒隔离。 |
| `environment: "cloud"` | 需要并行编辑时使用独立工作树。需要真正的远端环境时，先确认该环境可用。 |
| `Grep`、`Glob` | 用文件检索工具或 `rg` 搜索。 |

## 子 Agent 与模型

主对话负责选择工作流、分配任务和核验证据。委派时传入 [worker.md](../../skills/poteto-mode/worker.md) 与 `poteto-mode/SKILL.md` 的绝对路径。没有可用子 Agent 时，在当前对话完成可独立验证的步骤，并注明哪些独立审查未执行。

| 上游角色 | Codex 角色 | 职责 |
| --- | --- | --- |
| `poteto-agent` | [poteto-agent](../../agents/poteto-agent.toml) | 完成单项开发或调查任务。 |
| `comment-sicko` | [comment-sicko](../../agents/comment-sicko.toml) | 会删除范围内的注释。只读审查时跳过删除步骤。 |
| `generalPurpose` | `default` | 处理通用任务。只读探索可选 `explorer`。 |

两个角色的 TOML 文件都省略了 `model` 和 `model_reasoning_effort`。委派时默认省略 `model` 和 `reasoning_effort`。未设置子 Agent 默认值时继承父 Agent 的模型和推理强度。用户指定模型时先确认当前环境支持。多名 Agent 使用同一模型时，只能称为同模型复核。

跳过上游 `/setup-pstack` 的 Cursor 模型探测与规则写入。不要读写 `~/.cursor/rules/pstack-models.mdc` 或把 Cursor 模型标识传给 Codex。用户级角色放在 `CODEX_HOME` 下的 `agents/` 目录，默认路径是 `~/.codex/agents/`。项目级角色放在 `.codex/agents/`。

## 缺少平台工具时

- 缺少 `/deslop` 时，检查本次差异，运行项目已有的格式检查和静态分析。说明实际运行了哪些检查。
- 缺少 `control-ui` 或 `control-cli` 时，使用可用的界面自动化工具或真实终端复现用户操作。只完成编译时，界面行为仍未验证。
- 处理 PR 时优先使用已连接的 GitHub 工具。无法运行 Bugbot 或 Cursor Automations 时，说明缺少的能力和受影响的结果。不要把未执行的检查报告为通过。

## 只读试用

```text
$poteto-mode 请用 investigation 工作流只读分析当前项目，列出入口文件和验证命令。不要修改文件。
```

应使用 [investigation.md](../../skills/poteto-mode/playbooks/investigation.md)，引用当前项目中的证据，并区分建议的命令和实际运行的命令。

配置细节见 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)和[子 Agent 文档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。
