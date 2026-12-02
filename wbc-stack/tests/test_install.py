import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


STACK = Path(__file__).resolve().parents[1]


class StackInstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.dest = self.project / ".agents" / "skills"
        self.project_args = ["--project", str(self.project)]

    def run_install(self, *args, installer=STACK / "install.py", success=True):
        result = subprocess.run(
            [sys.executable, str(installer), *args], capture_output=True, text=True,
            env={**os.environ, "CODEX_HOME": str(self.root / "personal")},
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def test_partial_project_and_repeat(self):
        self.dest.mkdir(parents=True)
        keep = self.dest / "wbc-system-design"
        shutil.copytree(STACK / "skills" / keep.name, keep)
        stamp = (keep / "SKILL.md").stat().st_mtime_ns
        unrelated = self.dest / "unrelated.txt"
        unrelated.write_text("keep")
        for _ in range(2):
            self.run_install(*self.project_args)
            for source in (STACK / "skills").glob("*/SKILL.md"):
                self.assertEqual((self.dest / source.parent.name / source.name).read_bytes(),
                                 source.read_bytes())
            self.assertEqual((keep / "SKILL.md").stat().st_mtime_ns, stamp)
            self.assertEqual(unrelated.read_text(), "keep")

    def test_conflict_before_install(self):
        existing = self.dest / "wbc-system-design"
        existing.mkdir(parents=True)
        (existing / "SKILL.md").write_text("local changes")
        result = self.run_install(*self.project_args, success=False)
        self.assertIn(str(existing), result.stderr)
        self.assertEqual(list(self.dest.iterdir()), [existing])
        self.assertEqual((existing / "SKILL.md").read_text(), "local changes")

    def test_personal_install_includes_future_skill(self):
        checkout = self.root / "checkout"
        shutil.copytree(STACK / "skills", checkout / "skills")
        installer = checkout / "install.py"
        shutil.copyfile(STACK / "install.py", installer)
        self.run_install(installer=installer)
        new = checkout / "skills" / "future"
        new.mkdir()
        (new / "SKILL.md").write_text("# Future")
        self.run_install(installer=installer)
        installed = self.root / "personal" / "skills" / "future" / "SKILL.md"
        self.assertEqual(installed.read_text(), "# Future")
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
