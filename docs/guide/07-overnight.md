# Run a task to a measurable finish

![A team monitors an overnight run](./images/overnight.jpg)

Use the [Autonomous run playbook](../../skills/poteto-mode/playbooks/autonomous-run.md) for a task with an observable exit condition. Confirm the target project, permitted actions, stopping conditions and evidence first.

```text
$poteto-mode Fix the parser in this checkout. Finish when the regression case and existing parser tests pass. Log the commands and outcomes. Leave the changes local. Stop if the fix requires a schema change.
```

A running conversation can check progress and respond to events while it is active. For scheduled work, explicitly request a supported Codex automation and confirm it exists. A prompt by itself does not guarantee unattended execution.

## Pause and resume

Ask Codex to [pause safely](../../skills/poteto-mode/playbooks/pause-safely.md) before switching sessions. Keep a note with the branch, commit, outstanding edits, checks and next action. Supply that note to [session pickup](../../skills/poteto-mode/playbooks/session-pickup.md). Compare its claims with the current checkout.

## Audit the evidence

[`$show-me-your-work`](../../skills/show-me-your-work/SKILL.md) records decisions and outcomes. Check the measured results, commands and revision, then review which independent checks actually ran.

## Optional PR delivery

[Autopilot-full](../../skills/poteto-mode/playbooks/autopilot-full.md) handles independent PRs under a defined delivery grant. [Autopilot-stack](../../skills/poteto-mode/playbooks/autopilot-stack.md) handles dependent changes and stops before merging. For local development, keep the result in the checkout.
