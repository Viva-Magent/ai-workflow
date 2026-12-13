# AI Workflow

这个仓库整理了 [Lauren Tan 的 pstack v0.15.51](https://github.com/cursor/plugins/tree/c6a1d764ee9eb0308ee099e17c04e566c76128b9/pstack) 中的开发技能与工作流。保留原作者的 [MIT 许可证](./LICENSE)。

## 从哪里开始

- [总调度](./skills/poteto-mode/SKILL.md) 根据任务选择工作流。
- [22 套工作流](./skills/poteto-mode/playbooks/) 定义执行步骤，例如[修复 Bug](./skills/poteto-mode/playbooks/bug-fix.md)、[开发功能](./skills/poteto-mode/playbooks/feature.md)和[重构](./skills/poteto-mode/playbooks/refactoring.md)。
- [60 个技能](./skills/) 包括 36 个任务技能和 24 条工程原则。
- Codex 子 Agent 包括[任务执行](./agents/poteto-agent.toml)和[注释审查](./agents/comment-sicko.toml)两个角色。
- [使用指南](./docs/guide/README.md) 保留上游示例，供理解各个流程时参考。

## 给 Codex 关联整个目录

在本机使用 `codex` 分支，把两个用户目录直接连到仓库。其他本地项目也能使用这套工作流。先检查仓库来源和分支，确认你信任其中的指令。

| Codex 读取的用户目录 | 指向仓库内的目录 |
| --- | --- |
| `~/.agents/skills` | `skills/`，含 60 个技能与 22 套工作流 |
| `~/.codex/agents` | `agents/`，含两个 TOML 子 Agent |

如果设置了 `CODEX_HOME`，第二行改用该路径下的 `agents/`。已有的 `~/.codex/skills/` 保持不变。两个角色沿用 Codex 的模型和推理设置。

> **链接两端共享文件。** 从用户目录修改或删除文件也会改动仓库。切换分支、更新源码和新增技能会影响所有已关联的本地项目。请保留这个目录的位置，并让它停留在 `codex` 分支。

### 交给 Codex 安装

复制下面的提示词，或展开后面的手动步骤。两种方式任选其一。

```text
请在当前机器为 Codex 本地项目关联 ai-workflow 的整个 skills 和 agents 目录。
使用 https://github.com/Viva-Magent/ai-workflow 的 codex 分支。先检查当前目录和已有仓库。
如果没有本地副本，请克隆到用户主目录下的 ai-workflow，已有同名目录时不要覆盖。
不要切换正在使用的分支。先核对 skills/poteto-mode/SKILL.md 和两个 Agent 的 TOML 文件。

请按仓库 README 操作。Windows 用 PowerShell 的 Junction，Linux 用 Bash 的符号链接。
将用户级 ~/.agents/skills 指向仓库的 skills，将 CODEX_HOME 下的 agents 指向仓库的 agents。
CODEX_HOME 未设置时用 ~/.codex。保留 ~/.codex/skills 和其他个人配置。
先检查两个目标，已有正确链接就跳过。遇到非空目录、普通文件或其他链接时停止并报告冲突。
只允许替换空目录，不要递归删除。验证链接目标、技能和 Agent 数量，并检查 Codex 的实际识别结果。
报告无法验证的部分和安全解除链接的方法。
```

### 手动安装

已有本地副本时，直接在 `codex` 分支的仓库根目录打开终端。首次克隆可在 Windows PowerShell 或 Linux Bash 中运行以下命令。

```sh
git clone --branch codex https://github.com/Viva-Magent/ai-workflow.git
cd ai-workflow
```

两个脚本都会先检查路径。已有正确链接时可重复运行。遇到非空目录或其他链接时，先检查并单独处理已有内容，再重试。脚本只替换空目录。

<details>
<summary>Windows · PowerShell 7 · 目录联接（Junction）</summary>

使用本地磁盘上的目录，可跨盘符。示例仓库在 `D:\ai-workflow` 时，先执行 `Set-Location -LiteralPath 'D:\ai-workflow'`。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $repo = (Get-Location).Path
    $config = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$HOME\.codex" }
    $links = [ordered]@{
        "$HOME\.agents\skills" = "$repo\skills"
        "$config\agents"       = "$repo\agents"
    }
    foreach ($file in 'skills\poteto-mode\SKILL.md','agents\poteto-agent.toml','agents\comment-sicko.toml') {
        if (!(Test-Path -LiteralPath "$repo\$file" -PathType Leaf)) { throw "Missing $file" }
    }
    $pending = @()
    foreach ($dst in $links.Keys) {
        $item = Get-Item -LiteralPath $dst -Force -ErrorAction SilentlyContinue
        if ($item) {
            if ($item.LinkType -eq 'Junction' -and $item.Target -eq $links[$dst]) { continue }
            if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                (Get-ChildItem -LiteralPath $dst -Force)) { throw "Conflict at $dst" }
        }
        $pending += $dst
    }
    foreach ($dst in $pending) {
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $dst))
        if (Test-Path -LiteralPath $dst) { [IO.Directory]::Delete($dst, $false) }
        New-Item -ItemType Junction -Path $dst -Target $links[$dst] | Out-Null
    }
    Get-Item -LiteralPath @($links.Keys) | Select-Object FullName, LinkType, Target
}
```

</details>

<details>
<summary>Linux · Bash 4.4+ 和 GNU coreutils · 符号链接</summary>

在运行 Codex 的 Linux 环境中执行，使用当前用户的主目录。无需 sudo。

```bash
(
  set -eu
  repo=$(pwd -P)
  config=${CODEX_HOME:-"$HOME/.codex"}
  for file in skills/poteto-mode/SKILL.md agents/{poteto-agent,comment-sicko}.toml; do
    [[ -f "$repo/$file" ]] || { echo "Missing $file" >&2; exit 1; }
  done
  pending=()
  for dst in "$HOME/.agents/skills" "$config/agents"; do
    src="$repo/${dst##*/}"
    if [[ -L "$dst" && $(readlink "$dst") == "$src" ]]; then continue; fi
    if [[ -L "$dst" || ( -e "$dst" && ! -d "$dst" ) ]] ||
       [[ -d "$dst" && -n $(ls -A -- "$dst") ]]; then
      echo "Conflict at $dst" >&2
      exit 1
    fi
    pending+=("$dst")
  done
  mkdir -p -- "$HOME/.agents" "$config"
  for dst in "${pending[@]}"; do
    if [[ -d "$dst" ]]; then rmdir -- "$dst"; fi
    ln -sT -- "$repo/${dst##*/}" "$dst"
  done
  ls -ld -- "$HOME/.agents/skills" "$config/agents"
)
```

</details>

### 验证加载

1. 对照上表检查脚本输出的两个目标路径。Windows 应显示 `Junction`，Linux 应显示指向仓库目录的箭头。
2. 在 ChatGPT 桌面端新建一个 Codex 本地项目对话，在技能列表里查找 `poteto-mode`。列表尚未刷新时重启应用。可用下列提示词做一次只读检查。

```text
$poteto-mode 请只读检查当前项目。选择 investigation 工作流，列出项目入口、
主要模块和一条可运行的验证命令，标出参考的文件。不要修改文件或提交代码。
```

识别技能和角色只验证了入口。部分流程还依赖 Cursor 工具或模型配置。委派给 `poteto-agent` 时，可提供 [poteto-mode](./skills/poteto-mode/SKILL.md) 的绝对路径。参见 [Codex 技能目录](https://learn.chatgpt.com/docs/build-skills)和[自定义子 Agent](https://learn.chatgpt.com/docs/agent-configuration/subagents)。

### 解除关联

在安装时的同一个仓库根目录运行。以下命令只移除指向本仓库的联接或符号链接，保留仓库文件。不要递归删除链接下的内容。

<details>
<summary>Windows · PowerShell 7</summary>

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $repo = (Get-Location).Path
    $config = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$HOME\.codex" }
    foreach ($dst in "$HOME\.agents\skills","$config\agents") {
        $item = Get-Item -LiteralPath $dst -Force -ErrorAction SilentlyContinue
        if ($item -and $item.LinkType -eq 'Junction' -and $item.Target -eq "$repo\$($item.Name)") {
            [IO.Directory]::Delete($dst, $false)
        }
    }
}
```

</details>

<details>
<summary>Linux · Bash</summary>

```bash
(
  set -eu
  repo=$(pwd -P)
  config=${CODEX_HOME:-"$HOME/.codex"}
  for dst in "$HOME/.agents/skills" "$config/agents"; do
    if [[ -L "$dst" && $(readlink "$dst") == "$repo/${dst##*/}" ]]; then
      unlink -- "$dst"
    fi
  done
)
```

</details>

## 工作流

<details>
<summary>展开工作流列表</summary>

| playbook | for |
|---|---|
| [investigation](./skills/poteto-mode/playbooks/investigation.md) | a read-only question. how does x work, why was y built this way, are we sure. |
| [bug fix](./skills/poteto-mode/playbooks/bug-fix.md) | reproduce a defect, root-cause it, and fix with runtime evidence. |
| [perf](./skills/poteto-mode/playbooks/perf-issue.md) | trace a measured slowness and improve it against a baseline. |
| [hillclimb](./skills/poteto-mode/playbooks/hillclimb.md) | sustained, scientific improvement of one metric against a target, looping hypotheses with before/after measurement and one commit per accepted win. |
| [runtime forensics](./skills/poteto-mode/playbooks/runtime-forensics.md) | diagnose a live symptom (leak, idle-cpu spin, glitch) from instrumentation. |
| [trace forensics](./skills/poteto-mode/playbooks/trace-forensics.md) | diagnose a captured profiling artifact (cpuprofile, trace, spindump, heap snapshot). |
| [feature](./skills/poteto-mode/playbooks/feature.md) | new or changed behavior, built from a named data shape. |
| [refactoring](./skills/poteto-mode/playbooks/refactoring.md) | a behavior-preserving change to structure or shape. |
| [prototype](./skills/poteto-mode/playbooks/prototype.md) | a throwaway sketch to make a design or behavioral decision cheaply, or to settle an empirical fork by observing it. |
| [visual parity](./skills/poteto-mode/playbooks/visual-parity.md) | pixel-exact ui equivalence between two implementations. |
| [authoring a skill](./skills/poteto-mode/playbooks/authoring-a-skill.md) | writing or editing a SKILL.md. |
| [eval](./skills/poteto-mode/playbooks/eval.md) | test how a skill or prompt change affects agent behavior, blinded. |
| [babysit](./skills/poteto-mode/playbooks/babysit.md) | drive a pr or a stack to merge-ready: conflicts, review threads, ci. |
| [shipping](./skills/poteto-mode/playbooks/shipping.md) | independently verify a green stack, then land the contiguous verified run bottom-up through github by default or origin when available. |
| [autonomous run](./skills/poteto-mode/playbooks/autonomous-run.md) | drive a long task to completion without stopping. |
| [autopilot-full](./skills/poteto-mode/playbooks/autopilot-full.md) | run independent prs to merged with one owner per pr. a swarm verifies each code-ready head, and every later change to the patch gets a fresh check. |
| [autopilot-stack](./skills/poteto-mode/playbooks/autopilot-stack.md) | autopilot-full without the merge. build and verify prs for the operator to review and land, stacking a pr only on a pr it builds on. |
| [session pickup](./skills/poteto-mode/playbooks/session-pickup.md) | resume or take over a prior agent's in-flight work. |
| [pause safely](./skills/poteto-mode/playbooks/pause-safely.md) | suspend in-flight work cleanly so it can be resumed later. |
| [multi-phase plan](./skills/poteto-mode/playbooks/multi-phase-plan.md) | work that spans phases or stacked PRs. |
| [worktree cleanup](./skills/poteto-mode/playbooks/worktree-cleanup.md) | reclaim disk by pruning merged or abandoned worktrees and stale ios simulators, safety-gated. |
| [opening a pr](./skills/poteto-mode/playbooks/opening-a-pr.md) | open a ready pr from small ordered commits with a conventional commits title and a briefing-style body. invoked at the end of every other playbook. |

</details>

## 任务技能

<details>
<summary>展开任务技能列表</summary>

| skill | use it when |
|---|---|
| [`/poteto-mode`](./skills/poteto-mode/SKILL.md) | default entry point for any non-trivial task. |
| [`/poteto-help`](./skills/poteto-help/SKILL.md) | you're new to pstack, or unsure which skill, playbook, or principle fits. finds out what you're trying to do, answers that part, and hands you a prompt to type. runs only when you type `/poteto-help`. |
| [`/in-your-own-words`](./skills/in-your-own-words/SKILL.md) | you want the agent to play back your goal and the problem before it starts. runs only when you type `/in-your-own-words`. |
| [`/sharpen`](./skills/sharpen/SKILL.md) | you want a prompt made deeper, not bigger, before you send it: what a top professional would do that you didn't ask for, the raw material they'd start from, their methods and tools, and an outside check that the result is right. hands back the rewritten prompt, which asks the agent to prototype any choice an experiment can settle and leaves product and preference choices to you. doesn't do the task. runs only when you type `/sharpen`. |
| [`/reframe`](./skills/reframe/SKILL.md) | you can't name what you're building, so you can't ask an agent for it clearly. starts from your files and your own words. if they could describe more than one problem, it lists the two or three it could be, with the sign that tells each apart, and picks the likeliest. then it gives 8 to 12 expert terms ranked by how much they'd change what you build, each tied to the part of your description it names and to a real project whose link it checked. borrows terms from 2 or 3 neighboring fields that solved the same problem under other names, says where each analogy breaks, then rewrites your description with the new words. runs only when you type `/reframe`. |
| [`/how`](./skills/how/SKILL.md) | you want a walkthrough of how a subsystem works. |
| [`/why`](./skills/why/SKILL.md) | you want to know why something was built this way. answers from the record, not the code: the commits and pr discussions that introduced it and each later change, and other sources when that trail is thin. cites what the authors wrote, marks its own inferences, and says what the record does not answer. |
| [`/recall`](./skills/recall/SKILL.md) | you're starting or resuming work and want your recent context on a topic rebuilt from your own chat history and the shared record, handed back as a tight current-state brief. |
| [`/ketchup`](./skills/ketchup/SKILL.md) | you want what changed in this chat since your last message, in plain words and small visuals, with every item waiting on you listed and decidable from the reply alone, even when that makes the reply long. |
| [`/ketchup-video`](./skills/ketchup-video/SKILL.md) | you want the `/ketchup` catch-up as a short subtitled video of slides, with the calls waiting on you as text under it. |
| [`/blast-radius`](./skills/blast-radius/SKILL.md) | you have a small-looking change and want to know what else it could break, with the one fact it's safe because of proven by running code, not asserted. |
| [`/architect`](./skills/architect/SKILL.md) | you're about to write code that crosses a function boundary and want the caller's usage, types, and module shape settled first. |
| [`/arena`](./skills/arena/SKILL.md) | you want N parallel attempts at the same thing, then to grab the best parts of each. |
| [`/swarm`](./skills/swarm/SKILL.md) | you want N parallel workers across different slices or races, then one aggregated report. |
| [`/interrogate`](./skills/interrogate/SKILL.md) | you have a diff and want different models to try to break it, keeping only findings a run proves. |
| [`/automate-me`](./skills/automate-me/SKILL.md) | you want your own `-mode` skill, drafted from how you've actually worked. |
| [`/make-bot-ui`](./skills/make-bot-ui/SKILL.md) | you want a page or dashboard whose buttons wake a Grok Bot over a webhook, including the sender-key handoff and Tailscale. |
| [`/setup-pstack`](./skills/setup-pstack/SKILL.md) | you want to pick which models pstack uses per role. detects your models and writes a config rule. |
| [`/reflect`](./skills/reflect/SKILL.md) | a long task landed and you want the recipe captured as a skill edit. |
| [`/correct`](./skills/correct/SKILL.md) | you keep correcting agents for the same mistakes. mines history for mistake classes, fixes each at the highest level that works (architecture, then types, lint, and ci, then tests, with docs last), and keeps a table pairing each rule with what enforces it. |
| [`/no-prose`](./skills/no-prose/SKILL.md) | you want to cut agent-facing markdown bloat. inventories docs, rules, and skills, replaces enforceable claims with code, types, lints, or tests, deletes dead prose, and drops surviving text that fails blinded ablation. |
| [`/teach`](./skills/teach/SKILL.md) | you want to actually understand a change or subsystem, not just have it summarized. runs how + why and weaves one plain explanation, built up diagram by diagram. |
| [`/tdd`](./skills/tdd/SKILL.md) | you're fixing a bug and there's a cheap local test path. write the failing test first, then the fix. |
| [`/benchmark-checklist`](./skills/benchmark-checklist/SKILL.md) | you ran a benchmark or measured a speedup or regression. vets the number (limiter, tuning, errors, repeat runs, end-to-end relevance) before you report or act on it. |
| [`/no-comments`](./skills/no-comments/SKILL.md) | strip comments before review; spawns Comment Sicko, fixes accepted findings, offers encodings for claimed constraints. |
| [`/typescript-best-practices`](./skills/typescript-best-practices/SKILL.md) | you're reading or editing typescript. grounds the type-system-discipline principle in syntax. |
| [`/figure-it-out`](./skills/figure-it-out/SKILL.md) | no bundled playbook fits. designs a rigorous, auditable playbook for the task. |
| [`/show-me-your-work`](./skills/show-me-your-work/SKILL.md) | you want a reviewable decision trail. logs decisions to a tsv you can commit. |
| [`/create-verification-skill`](./skills/create-verification-skill/SKILL.md) | your project has no scripted way to prove app behavior. generates a project-local verify skill with a feature map, for any language or platform. |
| [`/maintain-verification-skill`](./skills/maintain-verification-skill/SKILL.md) | your verify skill's feature map has drifted from the app. source wave + one live pass, at most one PR of proven corrections. |
| [`/create-formal-verification-skill`](./skills/create-formal-verification-skill/SKILL.md) | tests can't reach the case that breaks a race, retry, state machine, parser, or unsafe code. verifies one property with the tool that fits and generates a project-local skill to recheck it on every change. |
| [`/maintain-formal-verification-skill`](./skills/maintain-formal-verification-skill/SKILL.md) | code your formal verification covers has changed since it was last checked. updates the model, harness, or properties to match the code, reruns, and says whether each failure is drift in the verification or a bug in the code. |
| [`/statechart`](./skills/statechart/SKILL.md) | someone who owns the behavior or proof needs to see it, not read a spec. checks a tla+ model or a lean 4 proof, draws it as mermaid, marks each rule break or unproven gap, and gives the shortest path to each one. |
| [`/unslop`](./skills/unslop/SKILL.md) | you're cleaning up writing. removes AI tells. |
| [`/bro`](./skills/bro/SKILL.md) | you want the last message restated in plain human language, no jargon. |
| [`/technical-writing`](./skills/technical-writing/SKILL.md) | layered doc standard (Diátaxis + Google developer style + STE + Global English) for docs, RFCs, readmes, PR descriptions, commit messages. |

</details>

## 工程原则

<details>
<summary>展开工程原则列表</summary>

| principle | group | rule |
|---|---|---|
| [laziness-protocol](./skills/principle-laziness-protocol/SKILL.md) | core | Bias toward deletion and the smallest change that solves the problem. |
| [foundational-thinking](./skills/principle-foundational-thinking/SKILL.md) | core | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right so downstream code becomes obvious. |
| [redesign-from-first-principles](./skills/principle-redesign-from-first-principles/SKILL.md) | core | Redesign as if the requirement had been a foundational assumption from day one, instead of bolting it on. |
| [attack-the-premise](./skills/principle-attack-the-premise/SKILL.md) | core | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it. |
| [subtract-before-you-add](./skills/principle-subtract-before-you-add/SKILL.md) | core | Remove dead weight, redundant validators, and stub references first, then build on the simpler base. |
| [minimize-reader-load](./skills/principle-minimize-reader-load/SKILL.md) | core | Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope. |
| [outcome-oriented-execution](./skills/principle-outcome-oriented-execution/SKILL.md) | core | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states with throwaway compatibility code. |
| [experience-first](./skills/principle-experience-first/SKILL.md) | core | Choose user delight over implementation convenience; ship fewer polished features over more rough ones. |
| [exhaust-the-design-space](./skills/principle-exhaust-the-design-space/SKILL.md) | core | Build 2-3 competing prototypes and compare side by side before committing. |
| [build-the-lever](./skills/principle-build-the-lever/SKILL.md) | core | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator, or a skill your subagents follow) instead of working by hand. The tool is the artifact a reviewer can rerun. |
| [model-the-domain](./skills/principle-model-the-domain/SKILL.md) | architecture | Encode the domain in a structure instead of scattered conditionals. |
| [boundary-discipline](./skills/principle-boundary-discipline/SKILL.md) | architecture | Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions. |
| [type-system-discipline](./skills/principle-type-system-discipline/SKILL.md) | architecture | Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas. |
| [make-operations-idempotent](./skills/principle-make-operations-idempotent/SKILL.md) | architecture | Converge to the same end state regardless of partial prior runs. |
| [migrate-callers-then-delete-legacy-apis](./skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | architecture | Migrate callers and delete the old API in the same wave instead of preserving compatibility layers. |
| [separate-before-serializing-shared-state](./skills/principle-separate-before-serializing-shared-state/SKILL.md) | architecture | Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant. |
| [prove-it-works](./skills/principle-prove-it-works/SKILL.md) | verification | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'. |
| [fix-root-causes](./skills/principle-fix-root-causes/SKILL.md) | verification | Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate. |
| [sequence-verifiable-units](./skills/principle-sequence-verifiable-units/SKILL.md) | verification | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself to a reviewer. |
| [test-behavior-not-implementation](./skills/principle-test-behavior-not-implementation/SKILL.md) | verification | Apply when you write, change, or keep a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change. |
| [explain-the-number](./skills/principle-explain-the-number/SKILL.md) | verification | Apply before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result. Find what limits it, and rule out that it measured something other than the work you think. |
| [guard-the-context-window](./skills/principle-guard-the-context-window/SKILL.md) | delegation | Route bulk to subagents; keep summaries in the main thread, not raw payloads. |
| [never-block-on-the-human](./skills/principle-never-block-on-the-human/SKILL.md) | delegation | Proceed, present the result, let the human course-correct after the fact; reserve confirmation for irreversible actions. |
| [encode-lessons-in-structure](./skills/principle-encode-lessons-in-structure/SKILL.md) | meta | Encode the rule as a lint, metadata flag, runtime check, or script instead of more text. |

</details>
