"""Inventory local worktrees without fetching, pruning or modifying them."""

import argparse
import json
import os
import subprocess
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", repo, *args], stderr=subprocess.PIPE
    )


def revision(repo, ref):
    try:
        return git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                   ref + "^{commit}").decode().strip()
    except subprocess.CalledProcessError:
        return None


def inspect(repo, base):
    try:
        raw = git(repo, "worktree", "list", "--porcelain", "-z")
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 129:
            raise
        raw = git(repo, "-c", "core.quotePath=false", "worktree", "list", "--porcelain")
        raw = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\0")
    current = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\r\n"))).resolve()
    if not base:
        base = next((name for name in ("origin/HEAD", "origin/main", "origin/master", "main", "master")
                     if revision(repo, name)), None)
    tip = revision(repo, base) if base else None
    if not tip:
        raise ValueError("No local base commit. Pass -b <ref>.")
    rows = []
    for entry in raw.strip(b"\0").split(b"\0\0"):
        if not entry:
            continue
        fields = {}
        for field in entry.split(b"\0"):
            key, _, value = field.partition(b" ")
            fields[key.decode("ascii")] = os.fsdecode(value)
        if "worktree" not in fields or not Path(fields["worktree"]).is_absolute():
            raise ValueError("Cannot parse a worktree path. Inspect git worktree list manually.")
        worktree = Path(fields["worktree"])
        head = fields.get("HEAD")
        holds = [k for k in ("locked", "prunable", "bare") if k in fields]
        if not rows:
            holds.append("main worktree")
        if worktree.resolve() == current:
            holds.append("current worktree")
        status = "unknown"
        merged = None
        if head and worktree.is_dir() and "bare" not in fields:
            try:
                if revision(worktree, "HEAD") != head:
                    raise ValueError("HEAD moved during inventory. Rerun the audit.")
                dirty = git(worktree, "status", "--porcelain=v1", "-z", "--ignored",
                            "--untracked-files=normal", "--ignore-submodules=none")
                status = "changes or local files" if dirty else "clean"
                merged = git(repo, "merge-base", head, tip).decode().strip() == head
            except subprocess.CalledProcessError:
                holds.append("incomplete inspection")
        if status != "clean":
            holds.append(status)
        if not merged:
            holds.append("ancestry unverified")
        rows.append(dict(path=str(worktree), branch=fields.get("branch"), head=head,
                         status=status, ancestor=merged, hold=holds, activity="unknown"))
    return dict(base=base, commit=tip, worktrees=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-b", "--base")
    parser.add_argument("repo", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.repo, args.base), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Audit failed: {error}\n")
