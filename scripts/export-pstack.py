"""Export a fresh copy with upstream Cursor and Claude Code skill headers."""

import argparse
import shutil
import subprocess
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def export(destination):
    target = destination.resolve()
    if target.is_relative_to(ROOT):
        raise ValueError("Choose a new directory outside this repository")
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "skills", "agents", "docs", "LICENSE", "README.md"],
        cwd=ROOT,
    )
    target.mkdir(parents=True, exist_ok=False)
    for name in files.decode("utf-8").split("\0"):
        if not name or name.endswith("/agents/openai.yaml"):
            continue
        path = Path(name)
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, dest)
        if not (len(path.parts) == 3 and path.match("skills/*/SKILL.md")):
            continue
        policy = ROOT / path.parent / "agents/openai.yaml"
        if not policy.exists():
            continue
        if yaml.safe_load(policy.read_text("utf-8"))["policy"]["allow_implicit_invocation"]:
            continue
        text = dest.read_text("utf-8")
        header, body = text.split("\n---\n", 1)
        if path.parent.name == "typescript-best-practices":
            header += '\npaths: ["**/*.ts", "**/*.tsx"]'
        header += "\ndisable-model-invocation: true"
        if path.parent.name == "poteto-mode":
            header += "\nicon: crown\ncolor: yellow"
        dest.write_text(header + "\n---\n" + body, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New folder outside this repository")
    export(parser.parse_args().destination)
