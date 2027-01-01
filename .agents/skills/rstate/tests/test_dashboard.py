"""Exercise local and installed dashboard generation against isolated projects."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest
import uuid

SKILLS = Path(__file__).resolve().parents[2]
SHARED = SKILLS / "_rflow_shared"
SCRIPT = SKILLS / "rstate/scripts/dashboard.py"
sys.path[:0] = [str(SHARED / "scripts"), str(SHARED / "tests")]

from execution_test_helpers import accepted_run, git, initialize_git_repo, remove_test_path
from rflow_runtime.candidates import candidate_from_git
from speckit import Project


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.root = SKILLS.parents[1] / ".runtime/tmp/rstate-dashboard-tests" / uuid.uuid4().hex
        self.root.mkdir(parents=True)
        self.addCleanup(remove_test_path, self.root)
        self.output = self.root / "reports/rflow-dashboard.html"

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def generate(self, *args, reject=False, explicit=False):
        cmd = [sys.executable, "-B", str(SCRIPT), *args]
        if explicit:
            cmd.extend(["--repo-root", str(self.root)])
        result = subprocess.run(cmd, cwd=self.root.parent if explicit else self.root, capture_output=True, text=True)
        if reject:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        self.html = self.output.read_text(encoding="utf-8")
        return json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', self.html)[1])

    def test_custom_roots_safe_content_and_views(self):
        self.write("rflow.yml", "version: 1\npaths: {specs: design, prompts: work, reports: team reports}\n")
        self.output = self.root / "team reports/rflow-dashboard.html"
        self.write("design/orders/spec.md", """# Orders
## Requirements
- FR-1: Review an order </script><script>alert(42)</script>
### Acceptance scenarios
Given an order, when it ships, then send a receipt.
<!-- OMIT-COMMENT -->
~~~text
OMIT-FENCE
~~~
## Architecture decisions
Use queues.
## Deviations
Delay receipts.
## Open questions
Allow returns?
""")
        self.write("design/orders/tasks.md", "- [x] T001 Finish\n- [ ] T002 Depends on T001")
        self.write("work/orders/saved.md", "OMIT-PROMPT")
        self.write("work/.rflow/wt/other/plan-other.md", "OMIT-WORKTREE")
        self.write("specs/other.md", "OMIT-UNCONFIGURED")
        plan = (SKILLS / "rplan/tests/fixtures/lifecycle/additive-single.md").read_text(encoding="utf-8")
        self.write("work/orders/plan-orders.md", plan)
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        report = self.generate("--business", explicit=True)
        self.assertTrue(report["business"])
        self.assertIsNone(report["baseline"])
        self.assertNotIn("OMIT-", self.html)
        self.assertNotIn("<script>alert", self.html)
        self.assertNotIn("Add an optional telemetry label", self.html)
        self.assertNotIn("Run the focused helper test", self.html)
        self.assertIn("check-telemetry-label", self.html)
        row, = report["rows"]
        self.assertEqual(row["questions"][0]["text"], "Allow returns?")
        self.assertEqual(len(row["decisions"]), 2)
        self.assertEqual([item["done"] for item in row["tasks"]], [True, False])
        visible = [group["title"] for doc in row["specs"] for group in doc["groups"] if group["business"]]
        self.assertIn("Acceptance scenarios", visible)
        self.assertNotIn("Architecture decisions", visible)
        self.assertFalse(self.generate()["business"])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file() and p != self.output})

    def test_changes_use_explicit_git_baseline_and_working_files(self):
        initialize_git_repo(self.root)
        spec = self.write("specs/a/spec.md", "# Before\n")
        old = self.write("specs/a/old.md", "# Old")
        git(self.root, "add", "specs")
        git(self.root, "commit", "-qm", "review")
        git(self.root, "tag", "reviewed")
        spec.write_text("# After\n", encoding="utf-8")
        git(self.root, "commit", "-qam", "revision")
        old.unlink()
        self.write("specs/a/tasks.md", "- [ ] T002 Publish")
        self.write("prompts/saved.md", "OMIT-SECRET")
        reviewed = self.generate("--since", "reviewed")
        self.assertEqual(reviewed["baseline"], git(self.root, "rev-parse", "reviewed"))
        diff = next(c for c in reviewed["rows"][0]["changes"] if c["status"] == "Modified")
        self.assertEqual(diff["lines"], [[1, "# After"]])
        self.assertNotIn("# Before", self.html)
        self.assertEqual({c["status"] for c in reviewed["rows"][0]["changes"]}, {"Added", "Modified", "Deleted"})
        self.assertEqual(len(self.generate()["rows"][0]["changes"]), 2)
        previous = self.output.read_bytes()
        self.assertIn("baseline", self.generate("--since", "not-a-ref", reject=True))
        self.assertEqual(previous, self.output.read_bytes())

    def test_only_intact_judge_evidence_counts(self):
        base, commit = initialize_git_repo(self.root)
        candidate = candidate_from_git(self.root, base_commit=base, candidate_commit=commit)
        run, _ = accepted_run(self.root, candidate, "test-run")
        self.write("prompts/group/runs/test-run/logs/plan-private.md", "OMIT-LOG")
        row, = self.generate()["rows"]
        self.assertNotIn("OMIT-LOG", self.html)
        record, = row["runs"]
        self.assertEqual((record["outcome"], record["candidate"], record["verdict"]), ("accepted", commit, "ACCEPT"))
        self.assertEqual(record["digest"], run["acceptance"]["judge_result_digest"])
        self.assertIn("check-1 · passed", record["checks"])
        self.write(record["evidence"], "{}")
        row, = self.generate()["rows"]
        self.assertTrue(row["attention"])
        self.assertFalse(row["runs"])

    def test_managed_status_does_not_refresh_the_index(self):
        shutil.copytree(SHARED / "tests/fixtures/speckit-to-rflow", self.root, dirs_exist_ok=True)
        def login():
            return next(row for row in self.generate()["rows"] if row["id"] == "001-login")
        self.assertEqual(login()["freshness"], "missing")
        index = self.root / "prompts/flowspecs/001-login/index.yml"
        self.assertFalse(index.exists())
        project = Project(self.root)
        digest = project.sync("001-login", "sync")["sync_sha256"]
        project.sync("001-login", "sync", True, expected_digest=digest)
        original = index.read_bytes()
        row = login()
        self.assertEqual(row["freshness"], "current")
        self.assertEqual(row["chunks"][0]["state"], "unplanned")
        self.assertIn("FR-001", row["chunks"][0]["covers"])
        spec = self.root / "specs/001-login/spec.md"
        spec.write_text(spec.read_text(encoding="utf-8").replace("authenticate", "validate"), encoding="utf-8")
        row = login()
        self.assertEqual(row["freshness"], "stale")
        self.assertTrue(row["attention"])
        self.assertEqual(index.read_bytes(), original)

    def test_empty_invalid_and_unrelated_output(self):
        self.assertEqual(self.generate()["rows"], [])
        self.write("prompts/demo/runs/run1/run.json", '{"outcome":"accepted"}')
        self.write("specs/demo/spec.md", "# Invalid\n~~~")
        row, = self.generate()["rows"]
        self.assertEqual(len(row["warnings"]), 2)
        self.assertFalse(row["runs"] or row["specs"])
        self.output.write_text("private report", encoding="utf-8")
        self.assertIn("unrelated file", self.generate(reject=True))
        self.assertEqual(self.output.read_text(encoding="utf-8"), "private report")

    def test_symlinks_never_read_or_replaced(self):
        private = self.write("private.md", "OMIT-LINK")
        linked = self.root / "specs/linked.md"
        linked.parent.mkdir()
        try:
            linked.symlink_to(private)
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.assertTrue(self.generate()["warnings"])
        self.assertNotIn("OMIT-LINK", self.html)
        self.output.unlink()
        self.output.symlink_to(private)
        self.generate(reject=True)
        self.assertEqual(private.read_text(encoding="utf-8"), "OMIT-LINK")


if __name__ == "__main__":
    unittest.main()
