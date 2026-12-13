### Opening a PR

Use this step when the requested delivery includes a pull request. Otherwise finish with local verification and report the result. Commit or push only within the user's instructions.

Check the base branch, the actual diff and the repository checks. Keep unrelated changes out. Use a separate worktree for concurrent edits. Preserve existing history unless a rewrite was requested.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Prefer the connected GitHub integration, otherwise use an authenticated repository CLI. Default to a draft unless the user requests a ready PR. Confirm the URL and base branch after creation. Monitoring and merging require separate authorization.
