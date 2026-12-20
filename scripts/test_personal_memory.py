import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from personal_memory import memory_root


SCRIPT = Path(__file__).with_name("personal_memory.py").resolve()


class PersonalMemoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "我的资料"

    def cli(self, *args, body="", success=True):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), *args],
            input=body, capture_output=True, encoding="utf-8",
            env=dict(os.environ, PERSONAL_MEMORY_HOME=str(self.root)),
            cwd=self.root.parent,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_stable_per_user_directories(self):
        home = Path.home() / "example-user"
        data = home / "data"
        self.assertEqual(memory_root("linux", home, {}), home / ".local/share/personal-memory")
        self.assertEqual(memory_root("linux", home, {"XDG_DATA_HOME": str(data)}),
                         data / "personal-memory")
        temporary = {"LOCALAPPDATA": str(home / "Packages/AC/#!sandbox.123")}
        self.assertEqual(memory_root("win32", home, temporary), home / "AppData/Local/PersonalMemory")
        self.assertEqual(memory_root("win32", home, {"LOCALAPPDATA": str(data)}),
                         data / "PersonalMemory")
        with self.assertRaises(ValueError):
            memory_root("linux", home, {"PERSONAL_MEMORY_HOME": "./private"})

    def test_invalid_config_does_not_publish_or_consume(self):
        self.cli("init")
        original = self.root / "secretary/inbox/sample.txt"
        original.write_text("sample", encoding="utf-8")
        (self.root / "config.toml").write_text("copy_limit_mib = -1", encoding="utf-8")
        self.cli("secretary", "save", "样本", "--file", original, body="sample", success=False)
        self.assertTrue(original.is_file())
        self.assertEqual(self.cli("secretary", "find"), [])

    def test_search_is_local_to_role_and_read_only(self):
        self.assertEqual(self.cli("secretary", "find", "保险"), [])
        self.assertFalse(self.root.exists())
        saved, = self.cli("secretary", "save", "车险", "--source", "用户口述",
                          body="保险到期日 2027-03-14")
        self.assertIn("2027-03-14", Path(saved["path"]).read_text("utf-8"))
        self.assertEqual(self.cli("teacher", "find", "保险"), [])
        hit, = self.cli("secretary", "find", "保险")
        self.assertEqual(hit["path"], saved["path"])

    def test_inbox_copy_and_link(self):
        self.cli("init")
        inbox = self.root / "secretary/inbox"
        small = inbox / "保单 第1页.txt"
        small.write_text("凭证", encoding="utf-8")
        self.assertEqual(len(self.cli("secretary", "inbox")), 1)
        saved, = self.cli("secretary", "save", "保险", "--file", small, body="凭证")
        copy = Path(saved["copy"])
        self.assertEqual(copy.read_bytes(), small.read_bytes())
        self.assertEqual(self.cli("secretary", "inbox"), [])
        small.write_text("新凭证", encoding="utf-8")
        self.assertEqual(len(self.cli("secretary", "inbox")), 1)
        (self.root / "config.toml").write_text("copy_limit_mib = 0", encoding="utf-8")
        self.cli("init")
        linked, = self.cli("secretary", "save", "新保险", "--file", small, body="新版")
        self.assertIsNone(linked["copy"])
        self.assertIn("保单 第1页.txt", Path(linked["path"]).read_text("utf-8"))
        self.assertEqual(copy.read_text("utf-8"), "凭证")

    def test_notes_keep_history_and_reject_bad_inputs(self):
        args = ("teacher", "save", "协程", "--source", "本次对话")
        first, = self.cli(*args, body="第一版")
        second, = self.cli(*args, "--previous", first["id"], body="第二版")
        self.assertIn(first["id"], Path(second["path"]).read_text("utf-8"))
        self.assertIn("第一版", Path(first["path"]).read_text("utf-8"))
        self.cli(*args, "--previous", "../outside", body="x", success=False)
        self.cli(*args, body=" ", success=False)
        self.cli("secretary", "save", "附件", "--file", "missing", body="x", success=False)
        self.assertEqual(len(self.cli("teacher", "find", "协程")), 2)


if __name__ == "__main__":
    unittest.main()
