# Codex 适配指南

在 Codex 中运行 [poteto-mode](../../skills/poteto-mode/SKILL.md) 时，主对话和子 Agent 都按下表解释上游的 Cursor 指令。沿用当前会话的权限、用户授权范围和工具参数。工作流中提到自动执行的步骤不会扩大授权。

## 入口和路径

- 在 Codex 中输入 `$poteto-mode`，或用 `$architect` 单独调用技能。技能内部的 `/architect` 表示读取同一套技能中的 `skills/architect/SKILL.md` 并执行。
- 从 `skills/poteto-mode/playbooks/` 选择工作流。各项任务仍在用户的项目目录中执行。工作流仓库只提供指令和脚本。
- 按 [README](../../README.md) 关联目录后，Windows PowerShell 7 用 `(Get-Item "$HOME\.agents\skills").Target` 查看真实技能目录，Linux 用 `realpath ~/.agents/skills`。它的父目录是工作流仓库根目录。
- `$poteto-mode` 和依赖平台工具的独立技能都会引用本指南。每次会话读一次即可。解析相对路径前先取得 `SKILL.md` 的物理路径。

60 个技能中，只有 `setup-pstack` 允许自动匹配。其余 59 个通过各自的 `agents/openai.yaml` 设置 `policy.allow_implicit_invocation: false`。在技能选择器里用 `$技能名` 调用。主调度按路径读取所需技能。创建新模式时也使用此配置，避免在 `SKILL.md` 顶层写入 `disable-model-invocation`。

## 日常开发

默认在当前项目完成修改和验证，汇报改动、检查结果和未验证项。走到 `Opening a PR` 时，若任务无需 PR，就在这里结束。按用户要求分别执行提交、推送或发起 PR。只有任务明确涉及 PR 时，才进入审查、等待检查和合并流程。创建 PR 本身不授权合并。

## 独立调用技能

| 任务 | Codex 中的操作 |
| --- | --- |
| `$setup-pstack` | 默认只检查技能、角色和模型继承情况。按需检查相关配置项，隐藏凭据。只有用户明确要求持久化设置时才改 Codex 配置。 |
| `$poteto-help` | 给出 `$技能名` 示例。安装看 [README](../../README.md)，无需 Cursor 的规则、菜单或常驻模式。 |
| `$create-verification-skill`、`$maintain-verification-skill`、`$automate-me`、`$reflect` | 将项目路径 `.cursor/skills/` 映射到 `.agents/skills/`。优先维护已有项目技能。个人技能位于 `~/.agents/skills/`，修改前核对链接实际指向的仓库和授权范围。 |
| `$recall`、`$automate-me`、`$show-me-your-work` 和会话交接 | 使用当前对话、用户指定的历史记录和本项目 Git 记录。不要猜测会话存储路径或跨项目扫描。缺少记录时说明影响。 |
| `$arena`、`$swarm`、`$interrogate` | 遵循下文的角色与模型设置。无法独立并行时注明限制。如果用户要求独立或跨模型复核，保留该项为未验证。 |
| 创建技能 | 优先用已安装的 `$skill-creator`。没有该技能时按 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills) 编写并验证。 |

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
| `comment-sicko` | [comment-sicko](../../agents/comment-sicko.toml) | 会删除范围内的注释。只读审查由主对话完成，不调用此角色。 |
| `generalPurpose` | `default` | 处理通用任务。只读探索可选 `explorer`。 |

两个角色的 TOML 文件都省略了 `model` 和 `model_reasoning_effort`。委派时默认省略 `model` 和 `reasoning_effort`。未设置子 Agent 默认值时继承父 Agent 的模型和推理强度。用户指定模型时先确认当前环境支持。多名 Agent 使用同一模型时，只能称为同模型复核。

跳过上游 `/setup-pstack` 的 Cursor 模型探测与规则写入。不要读写 `~/.cursor/rules/pstack-models.mdc` 或把 Cursor 模型标识传给 Codex。用户级角色放在 `CODEX_HOME` 下的 `agents/` 目录，默认路径是 `~/.codex/agents/`。项目级角色放在 `.codex/agents/`。

## 缺少平台工具时

- 缺少 `/deslop` 时，检查本次差异，运行项目已有的格式检查和静态分析。说明实际运行了哪些检查。
- 缺少 `control-ui` 或 `control-cli` 时，使用可用的界面自动化工具或真实终端复现用户操作。只完成编译时，界面行为仍未验证。
- 处理 PR 时优先使用已连接的 GitHub 工具。无法运行 Bugbot 或 Cursor Automations 时，说明缺少的能力和受影响的结果。不要把未执行的检查报告为通过。

## 执行边界

- 只读请求不调用会写文件的角色，包括 `comment-sicko`。直接报告观察结果。工作流中的提交、推送、创建 PR 和发送消息都服从当前授权范围。
- Windows 用系统临时目录替代 `/tmp`。先确认 Bash、Bun 等脚本依赖可用。缺少依赖时使用等效的本机检查，列出未运行的项目。
- 在 Codex 中清理工作树时先检查 `git worktree list --porcelain` 和各目录的 Git 状态。上游审计脚本只查 Cursor 会话，不能证明工作树闲置。用途不明或有未保存工作时保留目录。
- `$make-bot-ui` 使用外部 webhook。未提供服务端点时只准备本地界面。不得虚构地址、索取聊天中的密钥或声称已触发远端任务。

## 检查仓库和安装

在仓库根目录使用 Python 3.11 或更高版本，环境中需安装 PyYAML。Windows 可将 `python` 替换为 `py -3.11`，Linux 可用 `python3`。

```sh
python scripts/check-workflow.py
python scripts/check-workflow.py --installed
```

第一条检查技能名称和说明、适配入口、工作流中的固定模型、文档链接和角色文件。第二条还会检查本机两个目录联接的实际目标。脚本会拒绝不支持的技能头部字段，并检查调用策略。它不验证客户端是否已加载技能，也不启动子 Agent。

## 工作流回归检查

按[验证清单](./playbook-checks.md)在临时项目里走完任务。下面的命令在本地使用模拟的 GitHub 响应，无需创建 PR。

~~~sh
cd skills/poteto-mode/scripts
bun install --frozen-lockfile --ignore-scripts
bun run typecheck
bun test watch-pr
~~~

## 只读试用

```text
$poteto-mode 请用 investigation 工作流只读分析当前项目，列出入口文件和验证命令。不要修改文件。
```

应使用 [investigation.md](../../skills/poteto-mode/playbooks/investigation.md)，引用当前项目中的证据，并区分建议的命令和实际运行的命令。

配置细节见 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)和[子 Agent 文档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。
