---
name: setup-pstack
description: Check a local Codex workflow installation, skill discovery, custom roles and model inheritance. Use for setup-pstack or troubleshooting missing workflow skills or agents.
---

# Check the Codex installation

Default to a read-only check. Change installation links or settings only if requested.

1. Resolve the physical path of this file. Its third parent is the workflow repository. Compare the user skill directory `~/.agents/skills` with the repository's `skills/`. Compare `agents/` under `CODEX_HOME` (default `~/.codex`) with the repository's `agents/`. Compare resolved targets on Windows and Linux. Report other installation layouts without replacing them.
2. If available, run `python -B scripts/check-workflow.py --installed` at the repository root with Python 3.11+ and PyYAML. On Linux use `python3` as needed. Without the checker, inspect the skill headers, invocation policies and both TOML roles directly.
3. Check `poteto-agent.toml` and `comment-sicko.toml` for model or reasoning overrides. Without overrides the roles use Codex defaults. Do not infer a specific effective model. Inspect only relevant settings and never print secrets.
4. Distinguish files on disk from the live session's available roles and skills. A manual-only skill may be absent from the automatic context. Use the skill selector or a supported catalog query when available. Mark unavailable runtime checks as unverified.

Report broken links, missing files, overrides, checks run and the smallest repair for any issue. Never change the user's project to perform this check.
