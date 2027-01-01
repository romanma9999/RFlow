"""Exercise the ZIP manager with disposable package and profile directories."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
MANAGER = ROOT / "tools/offline/Manage-RFlow.py"


@unittest.skipUnless(MANAGER.is_file(), "Development distribution only")
class OfflineTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".runtime/tmp"
        scratch.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="offline test ", dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.env = dict(os.environ, HOME=str(self.base), USERPROFILE=str(self.base), LOCALAPPDATA=str(self.base))
        self.target = self.base / "RFlow/offline"
        self.skills = self.base / ".copilot/skills"
        self.source = self.base / "USB drive/plugin"
        self.project = self.base / "another project"
        self.project.mkdir()
        self.manager = self.source.parent / MANAGER.name
        self.source.mkdir(parents=True)
        shutil.copyfile(MANAGER, self.manager)
        self.write(".agents/scripts/bootstrap_runtime.py", "def setup(apply): assert apply")
        self.write("dependencies/package.whl", "placeholder")
        self.package("rcreate", "rinitrepo")

    def write(self, name, value):
        path = self.source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)

    def package(self, *names):
        self.write(".agents/skill_discovery_manifest.json", json.dumps({"skills": [{"name": n} for n in names]}))
        for name in names:
            self.write(f".agents/skills/{name}/SKILL.md", f"---\nname: {name}\n---\nTask")
        files = {p.relative_to(self.source).as_posix(): sha256(p.read_bytes()).hexdigest()
                 for p in self.source.rglob("*") if p.is_file() and p.name != "offline.json"}
        self.write("offline.json", json.dumps({"files": files}))

    def invoke(self, *args, error=None):
        run = subprocess.run([sys.executable, "-I", "-B", self.manager, *args], cwd=self.project,
                             env=self.env, capture_output=True, text=True)
        if error:
            self.assertNotEqual(0, run.returncode)
            self.assertIn(error, run.stderr)
        else:
            self.assertEqual(0, run.returncode, run.stderr)

    def test_preview_update_and_removal(self):
        self.invoke("install", "--preview")
        self.assertFalse(self.target.exists() or self.skills.exists())
        self.invoke("install")
        self.assertIn(self.target.as_posix(), (self.skills / "rcreate/SKILL.md").read_text())
        other = self.skills / "custom"
        other.mkdir()
        self.package("rplan", "rinitrepo")
        self.invoke("install")
        self.assertEqual({"rplan", "rinitrepo", "custom"}, set(os.listdir(self.skills)))
        self.invoke("uninstall")
        self.invoke("uninstall")
        self.assertEqual([other], list(self.skills.iterdir()))
        self.assertFalse(self.target.exists())
        self.assertFalse(list(self.project.iterdir()))

    def test_reject_conflicts_and_edits_before_writes(self):
        conflict = self.skills / "rinitrepo"
        conflict.mkdir(parents=True)
        self.invoke("install", error="Existing or edited")
        self.assertFalse(self.target.exists() or (self.skills / "rcreate").exists())
        conflict.rmdir()
        self.invoke("install")
        (conflict / "SKILL.md").write_text("mine")
        for operation in ("install", "uninstall"):
            self.invoke(operation, error="Existing or edited")
            self.assertEqual("mine", (conflict / "SKILL.md").read_text())
            self.assertTrue(self.target.exists())

    def test_modified_payload_and_installed_data(self):
        self.invoke("install")
        self.write("dependencies/package.whl", "invalid")
        self.invoke("install", error="edited files")
        keep = self.target / "personal"
        keep.touch()
        self.invoke("uninstall", error="edited files")
        self.assertTrue(keep.exists())


if __name__ == "__main__":
    unittest.main()
