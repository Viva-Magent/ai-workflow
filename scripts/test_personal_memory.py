from datetime import date, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from personal_memory import memory_root, review_schedule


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

    def test_mission_tracking_is_scoped_and_old_consent_stays_in_history(self):
        save = ("teacher", "save", "排查超时", "--source", "用户", "--kind", "mission")
        topic = ("--topic", "HTTP")
        evidence = ("teacher", "save", "连接超时", "--kind", "learning",
                    "--source", "测验", "--result", "independent")
        first, = self.cli(*save, *topic, body="定位超时阶段")
        self.assertEqual(first["tracking"], "off")
        self.cli(*evidence, *topic, body="未授权", success=False)
        self.cli(*save, *topic, body="重复目标", success=False)
        active, = self.cli(*save, *topic, "--previous", first["id"], "--tracking", "on",
                           body="持续记录")
        updated, = self.cli(*save, *topic, "--previous", active["id"], body="调整目标")
        self.assertEqual(updated["tracking"], "on")
        self.cli(*evidence, "--topic", "HTTPS", body="越界", success=False)
        recorded, = self.cli(*evidence, *topic, body="能区分连接和读取超时")
        self.cli(*save, "--topic", "HTTPS", "--previous", updated["id"], body="越界", success=False)
        stopped, = self.cli(*save, *topic, "--previous", updated["id"], "--tracking", "off",
                            body="停止记录")
        self.cli(*evidence, *topic, "--previous", recorded["id"], body="已撤回", success=False)
        self.cli(*save, *topic, "--previous", active["id"], body="过期版本", success=False)
        self.cli(*save, "--topic", "HTTPS", body="证书排查")
        find = ("teacher", "find", "--kind", "mission", "--topic", "http")
        current, = self.cli(*find)
        self.assertEqual((current["id"], current["tracking"]), (stopped["id"], "off"))
        self.assertEqual(len(self.cli(*find, "--history")), 4)
        self.assertEqual(self.cli(*find, "持续记录"), [])
        self.assertEqual(self.cli("teacher", "find"), [])
        self.assertEqual(self.cli("secretary", "find"), [])

    def test_due_uses_only_current_learning_evidence(self):
        self.assertEqual(self.cli("teacher", "due"), [])
        self.assertFalse(self.root.exists())
        save = ("--kind", "learning", "--topic", "Java", "--source", "测验", "--once")
        args = ("teacher", "save", "原子性", *save)
        self.cli(*args, body="只讲过", success=False)
        first, = self.cli(*args, "--result", "missed", body="把可见性当成原子性")
        self.assertEqual(self.cli("teacher", "due"), [])
        path = Path(first["path"])
        text = path.read_text("utf-8").replace(first["due"], date.today().isoformat())
        path.write_text(text, encoding="utf-8")
        self.assertEqual(self.cli("teacher", "due", "--topic", "JavaScript"), [])
        due, = self.cli("teacher", "due", "--topic", "java")
        self.assertEqual((due["id"], due["result"]), (first["id"], "missed"))
        update = ("--previous", first["id"], "--result", "independent")
        self.cli("teacher", "save", "互斥", *save, *update, body="另一概念", success=False)
        second, = self.cli(*args, *update, body="独立推演丢失更新")
        self.assertGreater(date.fromisoformat(second["due"]), date.today())
        self.assertEqual(self.cli("teacher", "due"), [])
        current, = self.cli("teacher", "find", "--kind", "learning")
        self.assertEqual(current["id"], second["id"])
        self.assertIn("可见性", path.read_text("utf-8"))

    def test_review_spacing_requires_delayed_recall(self):
        today = date(2026, 12, 31)
        previous = None
        for days in (1, 3, 7, 14, 30, 30):
            due = today + timedelta(days=days)
            self.assertEqual(review_schedule(today, "independent", previous),
                             (days, due.isoformat()))
            previous = dict(interval=days, due=due.isoformat())
            self.assertEqual(review_schedule(today, "transfer", previous),
                             (days, due.isoformat()))
            today = due
        for result in ("missed", "assisted", "reported"):
            self.assertEqual(review_schedule(today, result, previous),
                             (1, (today + timedelta(days=1)).isoformat()))

    def test_teacher_preferences_and_study_materials_are_separate(self):
        save = ("teacher", "save", "并发", "--source", "用户")
        prefs = ("--kind", "preference")
        self.cli(*save, *prefs, "--tracking", "on", body="无效", success=False)
        pref, = self.cli(*save, *prefs, body="用中文")
        self.cli(*save, *prefs, body="第二份偏好", success=False)
        lesson = ("--kind", "lesson", "--topic", "Java")
        self.cli(*save, *lesson, "--previous", pref["id"], body="跨类别", success=False)
        html = "<!doctype html><html><body>练习</body></html>"
        page, = self.cli(*save, *lesson, "--html", body=html)
        hit, = self.cli("teacher", "find", *lesson, "并发")
        self.assertEqual(hit["path"], page["path"])
        self.assertEqual(Path(hit["path"]).suffix, ".html")
        self.assertEqual(Path(hit["path"]).read_text("utf-8"), html)
        ref, = self.cli(*save, "--kind", "reference", "--topic", "Java", body="速查表")
        self.assertEqual(Path(ref["path"]).suffix, ".md")
        self.assertIn("速查表", Path(ref["path"]).read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
