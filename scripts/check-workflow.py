"""Check the Codex workflow source tree with Python 3.11+ and PyYAML."""

import argparse
import os
import re
import tomllib
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
MODE = SKILLS / "poteto-mode"
CHECKLIST = ROOT / "docs/harness/playbook-checks.md"
SKILL_FIELDS = {"name", "description", "license", "allowed-tools", "metadata"}
LEGACY = re.compile(
    r"\b(?:Cursor|Claude|Gemini|AskQuestion|generalPurpose|subagent_type|run_in_background|"
    r"cloud_base_branch|agent-transcripts|cursor-team-kit|pstack-models\.mdc)\b|"
    r"(?:harness/codex|harness/claude-code|poteto-agent|comment-sicko)\.md\b|"
    r"(?<![\w/])/(?:loop|deslop|create-skill)\b",
    re.I,
)


def check_instructions(path, text, errors):
    match = LEGACY.search(text)
    if match:
        errors.append(f"{path.relative_to(ROOT)}: obsolete runtime dependency {match[0]!r}")


def check(root_links=False):
    errors = []
    skills = sorted(SKILLS.glob("*/SKILL.md"))
    flows = sorted((MODE / "playbooks").glob("*.md"))
    index = (ROOT / "README.md").read_text("utf-8")
    if not skills or not flows:
        errors.append("Missing skills or playbooks")
    listed = set(re.findall(r"\]\(\./(skills/poteto-mode/playbooks/[^/()]+\.md)\)", index))
    for missing in listed - {p.relative_to(ROOT).as_posix() for p in flows}:
        errors.append(f"{missing}: listed in README but missing on disk")
    checklist = CHECKLIST.read_text("utf-8")
    cases = re.findall(r"^\| ([a-z][a-z-]*) \|", checklist, re.M)
    if sorted(cases) != sorted(p.stem for p in flows):
        errors.append("List each playbook exactly once in docs/harness/playbook-checks.md")
    for path in skills + flows:
        rel = path.relative_to(ROOT).as_posix()
        if f"(./{rel})" not in index:
            errors.append(f"{rel}: missing from README")
        text = path.read_text("utf-8")
        if path.name != "SKILL.md":
            continue
        parts = text.split("---", 2)
        if len(parts) != 3 or parts[0]:
            errors.append(f"{rel}: missing frontmatter")
            continue
        config = path.parent / "agents/openai.yaml"
        try:
            fields = yaml.safe_load(parts[1])
            implicit = path.parent.name == "setup-pstack"
            if not implicit or config.exists():
                policy = yaml.safe_load(config.read_text("utf-8"))
                if not isinstance(policy, dict) or not isinstance(policy.get("policy"), dict):
                    errors.append(f"{rel}: missing Codex invocation policy")
                elif policy["policy"].get("allow_implicit_invocation") is not implicit:
                    errors.append(f"{rel}: wrong Codex invocation policy")
        except (OSError, yaml.YAMLError) as exc:
            errors.append(f"{rel}: {exc}")
            continue
        if isinstance(fields, dict) and (extra := set(fields) - SKILL_FIELDS):
            errors.append(f"{rel}: unknown YAML fields {extra}")
        if not isinstance(fields, dict) or fields.get("name") != path.parent.name:
            errors.append(f"{rel}: name does not match directory")
        elif not isinstance(fields.get("description"), str) or not fields["description"].strip():
            errors.append(f"{rel}: missing description")


    for name in ("poteto-agent", "comment-sicko", "secretary", "teacher"):
        agent = ROOT / "agents" / name
        role = agent.with_suffix(".toml")
        try:
            raw = role.read_text("utf-8")
            check_instructions(role, raw, errors)
            data = tomllib.loads(raw)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{name}: {exc}")
            continue
        if data.get("name") != name or not all(
            isinstance(data.get(key), str) and data[key].strip()
            for key in ("description", "developer_instructions")
        ):
            errors.append(f"{name}: invalid Codex role")

    instructions = [MODE / "worker.md", *skills, *flows, *SKILLS.glob("*/references/**/*.md")]
    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md"), *instructions]:
        text = path.read_text("utf-8")
        if path in instructions:
            check_instructions(path, text, errors)
        body = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
        for ref in re.findall(r"\]\((\.{1,2}/[^ )#]+)", body):
            if not (path.parent / ref).exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {ref}")


    if root_links:
        home = Path.home()
        config = Path(os.getenv("CODEX_HOME") or home / ".codex")
        for link, target in [(home / ".agents/skills", SKILLS), (config / "agents", ROOT / "agents")]:
            if link.resolve() != target.resolve():
                errors.append(f"{link}: expected {target}")
    print(f"{len(skills)} skills, {len(flows)} playbooks, {len(errors)} errors")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true", help="Also check the two user directory links")
    check(parser.parse_args().installed)
