### Worktree cleanup

1. Inventory worktrees with `python scripts/worktree-audit.py -b <base> <repo>` from the poteto-mode folder. Use `python3` on Linux as needed. The audit uses local Git references and makes no network calls. If the script is unavailable use `git worktree list --porcelain` and examine each path with `git -C <path> status --porcelain --ignored`.
2. Protect the main and current worktrees, locked entries, changed or untracked files, ignored data, unmerged work, open PRs, active owners and unknown usage. Confirm recent branch and PR state separately when relevant. A clean status or ancestor check alone cannot establish inactivity.
3. Report candidates with evidence. Only remove a worktree if explicitly authorized, its exact path is in the inventory, the work is preserved, and the owner is known to have finished. Recheck status, HEAD and ownership immediately before `git worktree remove <path>`. Never force removal. Leave branches, caches and unrelated files intact.
4. Repeat the inventory. Report removed paths, protected paths and uncertainties. Report disk savings only when measured.
