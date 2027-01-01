"""Check plugin setup with a disposable user profile and no package downloads."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agents/scripts"))
import bootstrap_runtime as runtime


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".runtime/tmp"
        scratch.mkdir(parents=True, exist_ok=True)
        tmp = tempfile.TemporaryDirectory(prefix="plugin setup ", dir=scratch)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.enterContext(patch.dict(os.environ, LOCALAPPDATA=str(self.base)))
        self.folder, self.python = runtime.runtime_paths()

    def test_preview_without_packages_from_two_projects(self):
        for name in ("existing", "second"):
            repo = self.base / name
            repo.mkdir()
            (repo / "requirements.txt").write_text("project-only")
            raw = subprocess.check_output([sys.executable, "-I", "-S", "-B", runtime.__file__], cwd=repo)
            plan = json.loads(raw)
            self.assertEqual("create", plan["status"])
            self.assertEqual(str(self.python), plan["python"])
            self.assertEqual((ROOT / "requirements.txt").read_text().splitlines(), plan["requirements"])
            self.assertEqual([repo / "requirements.txt"], list(repo.iterdir()))
        self.assertFalse(self.folder.parent.exists())

    def test_missing_prerequisites_and_unexpected_directory(self):
        with patch.object(runtime.sys, "version_info", (3, 10)), self.assertRaisesRegex(ValueError, "Python"):
            runtime.setup(True)
        with patch.object(runtime.shutil, "which", return_value=None), self.assertRaisesRegex(ValueError, "Git"):
            runtime.setup(True)
        with patch.dict(os.environ, LOCALAPPDATA="relative"), self.assertRaisesRegex(ValueError, "LOCALAPPDATA"):
            runtime.setup(True)
        self.assertFalse(self.folder.exists())
        self.folder.mkdir(parents=True)
        marker = self.folder / "mine"
        marker.touch()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            runtime.setup(True)
        self.assertEqual([marker], list(self.folder.iterdir()))

    def test_linked_destination(self):
        target = self.base / "elsewhere"
        target.mkdir()
        try:
            self.folder.parent.symlink_to(target, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with self.assertRaisesRegex(ValueError, "linked"):
            runtime.setup(True)
        self.assertFalse(list(target.iterdir()))

    def test_install_failure_retry_and_reuse(self):
        # Exercise real venv creation and isolation, substituting only the package operations.
        run = runtime.run
        installs = []
        state = {"installed": False, "online": False}

        def offline(command):
            if "venv" in command:
                return run([*command, "--without-pip"])
            if "pip" in command:
                self.assertEqual(self.python, command[0])
                self.assertIn("--require-virtualenv", command)
                if "install" in command:
                    self.assertIn(ROOT / "requirements.txt", command)
                    if "--dry-run" in command:
                        self.assertIn("--no-index", command)
                    else:
                        installs.append(command)
                        state["installed"] = state["online"]
                return state["installed"]
            if "import filelock" in str(command[-1]):
                return state["installed"]
            return run(command)

        with patch.object(runtime, "run", side_effect=offline):
            with self.assertRaisesRegex(ValueError, "installation failed"):
                runtime.setup(True)
            self.assertEqual("update", runtime.setup()["status"])
            self.assertEqual(1, len(installs))
            state["online"] = True
            self.assertEqual("ready", runtime.setup(True)["status"])
            self.assertEqual("ready", runtime.setup()["status"])
            self.assertEqual("ready", runtime.setup(True)["status"])
            self.assertEqual(2, len(installs))

    def test_offline_install_never_falls_back_to_an_index(self):
        (self.base / "offline.json").write_text("{}")
        wheels = self.base / "dependencies"
        with patch.object(runtime, "ROOT", self.base), patch.object(runtime, "run") as run:
            with self.assertRaisesRegex(ValueError, "Missing offline"):
                runtime.setup(True)
            run.assert_not_called()
            wheels.mkdir()
            (wheels / "placeholder.whl").touch()
            self.assertTrue(runtime.setup()["offline"])
            run.side_effect = lambda cmd: "install" not in cmd
            with patch.object(runtime, "check_target"), self.assertRaisesRegex(ValueError, "Offline installation"):
                runtime.setup(True)
            install = run.call_args.args[0]
            self.assertIn("--no-index", install)
            self.assertEqual(wheels, install[install.index("--find-links") + 1])

    def test_ambient_pip_redirects_are_ignored(self):
        with patch.dict(os.environ, PIP_TARGET="project", PYTHONPATH="project", VIRTUAL_ENV="project"), \
                patch.object(subprocess, "run") as execute:
            runtime.run(["python"])
            env = execute.call_args.kwargs["env"]
            self.assertTrue({"PIP_TARGET", "PYTHONPATH", "VIRTUAL_ENV"}.isdisjoint(env))
            self.assertEqual(os.devnull, env["PIP_CONFIG_FILE"])


if __name__ == "__main__":
    unittest.main()
