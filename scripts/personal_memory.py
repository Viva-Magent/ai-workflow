"""Local Markdown storage for the secretary and teacher agents. Python 3.11+."""

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import tomllib
from uuid import uuid4


FOLDERS = {"secretary": "records", "teacher": "knowledge"}
DEFAULT_LIMIT_MIB = 20


def memory_root(platform, home, env):
    override = env.get("PERSONAL_MEMORY_HOME")
    if override:
        if not Path(override).is_absolute():
            raise ValueError("PERSONAL_MEMORY_HOME must be an absolute path")
        return Path(override)
    if platform == "win32":
        local = Path(env.get("LOCALAPPDATA", ""))
        if not local.is_absolute() or "#!sandbox." in str(local).lower():
            local = home / "AppData/Local"
        return local / "PersonalMemory"
    data = Path(env.get("XDG_DATA_HOME", ""))
    return (data if data.is_absolute() else home / ".local/share") / "personal-memory"


def init(root):
    for subdir in ("secretary/inbox", "secretary/attachments", "secretary/records",
                   "teacher/knowledge"):
        (root / subdir).mkdir(parents=True, exist_ok=True)
    try:
        with (root / "config.toml").open("x", encoding="utf-8") as config:
            config.write(f"copy_limit_mib = {DEFAULT_LIMIT_MIB}\n")
    except FileExistsError:
        pass


def copy_limit(root):
    config = root / "config.toml"
    settings = tomllib.loads(config.read_text("utf-8")) if config.exists() else {}
    limit = settings.get("copy_limit_mib", DEFAULT_LIMIT_MIB)
    if type(limit) is not int or limit < 0:
        raise ValueError("copy_limit_mib must be a nonnegative integer")
    return limit * 1024**2


def emit(**data):
    print(json.dumps(data, ensure_ascii=False))


def records(folder):
    if not folder.exists():
        return
    for path in sorted(folder.iterdir(), reverse=True):
        if path.suffix == ".md" and not path.is_symlink() and path.is_file():
            yield path, path.read_text("utf-8")


def fingerprint(path, limit):
    stat = path.stat()
    if not path.is_file() or path.is_symlink():
        raise ValueError("Expected a regular file")
    if limit and stat.st_size <= limit:
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    identity = f"{path.resolve()}:{stat.st_size}:{stat.st_mtime_ns}"
    return "ref-" + hashlib.sha256(identity.encode()).hexdigest()


def inbox(root, folder):
    pending = root / "secretary/inbox"
    if not pending.exists():
        return
    limit = copy_limit(root)
    seen = set()
    for _, text in records(folder):
        header = text.partition("\n---\n")[0]
        seen.update(re.findall(r'^fingerprint: "([^"]+)"$', header, re.M))
    for path in sorted(pending.iterdir()):
        if not path.is_symlink() and path.is_file() and not path.name.startswith("."):
            key = fingerprint(path, limit)
            if key not in seen:
                emit(path=str(path), mode="link" if key.startswith("ref-") else "copy")
                seen.add(key)


def publish(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(content)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def save(root, folder, args):
    body = sys.stdin.read().strip()
    title = args.title.strip()
    if not body or not title or not (args.source or args.file):
        raise ValueError("Provide a title, body and source or file")
    if args.previous and (not re.fullmatch(r"\d{8}T\d{6}-[a-f0-9]{12}", args.previous)
                          or not (folder / f"{args.previous}.md").is_file()):
        raise ValueError("Unknown previous record in this collection")
    now = datetime.now().astimezone()
    key = now.strftime("%Y%m%dT%H%M%S-") + uuid4().hex[:12]
    meta = dict(id=key, title=title, recorded=now.isoformat(timespec="seconds"),
                source=args.source, previous=args.previous)
    copy = None
    if args.file:
        original = args.file.absolute()
        limit = copy_limit(root)
        digest = fingerprint(original, limit)
        meta.update(original=str(original), fingerprint=digest)
        if not digest.startswith("ref-"):
            copy = root / "secretary/attachments" / (digest + original.suffix.lower())
            if not copy.exists():
                with original.open("rb") as stream:
                    data = stream.read(min(limit, original.stat().st_size) + 1)
                if hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError("File changed while copying")
                publish(copy, data)
            if fingerprint(copy, limit) != digest:
                raise ValueError("Attachment verification failed")
            meta["copy"] = str(copy)
    header = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}"
                       for k, v in meta.items() if v is not None)
    path = folder / f"{key}.md"
    content = f"---\n{header}\n---\n\n# {title}\n\n{body}\n".encode()
    publish(path, content)
    if path.read_bytes() != content:
        raise ValueError("Record verification failed")
    emit(id=key, path=str(path), copy=str(copy) if copy else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    roles = parser.add_subparsers(dest="role", required=True)
    roles.add_parser("init")
    for role in FOLDERS:
        commands = roles.add_parser(role).add_subparsers(dest="action", required=True)
        commands.add_parser("find").add_argument("terms", nargs="*")
        new = commands.add_parser("save")
        new.add_argument("title")
        new.add_argument("--source")
        new.add_argument("--previous")
        new.set_defaults(file=None)
        if role == "secretary":
            commands.add_parser("inbox")
            new.add_argument("--file", type=Path)
    args = parser.parse_args()
    root = memory_root(sys.platform, Path.home(), os.environ).resolve()
    if args.role == "init":
        init(root)
        emit(root=str(root))
        return
    folder = root / args.role / FOLDERS[args.role]
    if args.action == "save":
        save(root, folder, args)
    elif args.action == "inbox":
        inbox(root, folder)
    else:
        for path, text in records(folder):
            if all(term.casefold() in text.casefold() for term in args.terms):
                title = next((line[2:] for line in text.splitlines() if line.startswith("# ")), "")
                emit(id=path.stem, title=title, path=str(path))


if __name__ == "__main__":
    if os.name == "posix":
        os.umask(0o077)
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
