"""Exercise guide behavior with no host service, user data or project configuration."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
GUIDE = ROOT / ".agents/skills/rguide"
HELPER = ROOT / ".agents/scripts/rguide.py"


class GuideTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".runtime/tmp"
        scratch.mkdir(parents=True, exist_ok=True)
        tmp = tempfile.TemporaryDirectory(prefix="learning profile ", dir=scratch)
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.profile = self.home / "RFlow/learning.json"
        self.project = self.home / "private project"
        self.project.mkdir()
        self.env = dict(os.environ, LOCALAPPDATA=str(self.home))

    def invoke(self, *args, failure=False):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", HELPER, *args],
                                cwd=self.project, env=self.env, text=True, capture_output=True)
        if failure:
            self.assertNotEqual(0, result.returncode)
            return
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_practice_is_read_only_and_progress_is_opt_in(self):
        self.assertEqual("off", self.invoke("mode"))
        self.assertFalse(self.invoke("status")["remember"])
        for name, count in (("intro", 5), ("task", 4), ("project", 3), ("plan", 3), ("specs", 3)):
            self.assertEqual(count, self.invoke("lesson", name, "1")["total"])
            self.assertTrue(self.invoke("lesson", name, str(count))["card"])
        self.invoke("checkpoint", "intro", "1", failure=True)
        self.invoke("lesson", "../other", "1", failure=True)
        self.invoke("lesson", "intro", "0", failure=True)
        self.assertFalse(self.profile.parent.exists())
        self.assertEqual([], list(self.project.iterdir()))

    def test_bookmark_across_projects_and_clear(self):
        self.invoke("learning", "on")
        self.assertEqual("basic", self.invoke("mode"))
        self.invoke("progress", "on")
        self.invoke("checkpoint", "intro", "done")
        self.invoke("checkpoint", "task", "3")
        before = self.profile.read_bytes()
        self.project = self.home / "second"
        self.project.mkdir()
        self.assertEqual(self.invoke("lesson", "task", "3"), self.invoke("resume"))
        self.assertEqual(before, self.profile.read_bytes())
        self.assertNotIn(b"private project", before)
        self.assertNotIn(b"card", before)
        self.invoke("learning", "off")
        self.assertEqual(["intro"], self.invoke("status")["completed"])
        self.invoke("learning", "detailed")
        state = self.invoke("progress", "off")
        self.assertEqual("detailed", state["mode"])
        self.assertIsNone(state["current"])
        self.assertEqual([], state["completed"])
        self.assertEqual([], list(self.project.iterdir()))

    def test_invalid_input_never_replaces_profile(self):
        self.invoke("progress", "on")
        for args in (("learning", "other"), ("checkpoint", "intro", "6"),
                     ("checkpoint", "task", "-1"), ("checkpoint", "plan", "private")):
            before = self.profile.read_bytes()
            self.invoke(*args, failure=True)
            self.assertEqual(before, self.profile.read_bytes())
        state = self.invoke("status")
        for invalid in ({"mode": "execute"}, {"version": True}, {"completed": ["project", "project"]},
                        {"current": {"lesson": "intro", "step": False}}, {"notes": "private"}):
            content = json.dumps({**state, **invalid})
            self.profile.write_text(content)
            self.invoke("learning", "basic", failure=True)
            self.assertEqual(content, self.profile.read_text())

    def test_no_project_fallback_or_linked_writes(self):
        self.env["LOCALAPPDATA"] = "."
        self.invoke("learning", "basic", failure=True)
        self.assertTrue(self.invoke("lesson", "intro", "1")["card"])
        self.env["LOCALAPPDATA"] = str(self.home)
        try:
            self.profile.parent.symlink_to(self.project, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        self.invoke("progress", "on", failure=True)
        self.assertEqual([], list(self.project.iterdir()))

    def test_sheet_and_learning_hooks_match_installed_catalog(self):
        manifest = json.loads((ROOT / ".agents/skill_discovery_manifest.json").read_text())
        sheet = (GUIDE / "cheat-sheet.md").read_text(encoding="utf-8")
        commands = set(re.findall(r"`([a-z-]+)[^`]*`", sheet))
        self.assertEqual({s["name"] for s in manifest["skills"]}, commands)
        for skill in manifest["skills"]:
            self.assertIn("_rflow_shared/learning.md", (ROOT / skill["path"]).read_text(encoding="utf-8"))
        self.assertEqual("rplan", self.invoke("lookup", "rplan")["name"])
        self.invoke("lookup", "rplans", failure=True)

    def test_intro_examples_override_automation(self):
        sys.path.insert(0, str(ROOT / ".agents/skills/_rflow_shared/scripts"))
        from rflow_config import resolve
        from rflow_flags import resolve_flags
        config = resolve(self.project, local={"version": 2, "defaults": {"global": {"exec": True, "auto": True}}})
        intro = (GUIDE / "intro.md").read_text(encoding="utf-8")
        examples = re.findall(r"`(r(?:refine|finalize|plan) --[^`]+)`", intro)
        self.assertEqual(len(examples), 3)
        for example in examples:
            name, *args = example.split()
            values = resolve_flags(config, name, args)["values"]
            self.assertFalse(any(values.get(k) for k in ("auto", "save", "exec", "plan", "spec")))
            if name == "rplan":
                self.assertTrue(values["dry_run"])


if __name__ == "__main__":
    unittest.main()
