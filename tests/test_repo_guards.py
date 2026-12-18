"""Executable guards replacing mechanically enforceable prose rules in AGENTS.md."""
import contextlib
from fnmatch import fnmatch
import importlib.util
import io
from pathlib import Path
import re
import tomllib
import unittest


def _load_check_docs():
    spec = importlib.util.spec_from_file_location("check_docs", Path(__file__).with_name("check_docs.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REPO_ROOT = Path(__file__).resolve().parents[1]
IN_CHECKOUT = (REPO_ROOT / "pyproject.toml").is_file() and (REPO_ROOT / "wbc").is_dir()


@unittest.skipUnless(IN_CHECKOUT, "Repository-layout guards require a source checkout")
class RepoGuardTests(unittest.TestCase):
    def test_only_three_active_product_docs(self):
        active = {p.name for p in (REPO_ROOT / "docs").glob("*.md") if p.is_file()}
        self.assertEqual(
            active,
            {"PRD.md", "ARCHITECTURE.md", "DEVELOPMENT-PLAN.md"},
            "Keep only the three active product documents in docs/; place historical records in docs/archive/.",
        )

    def test_wbc_runtime_does_not_depend_on_wbc_stack(self):
        manifest = (REPO_ROOT / "MANIFEST.in").read_text()
        self.assertIn("prune wbc-stack", manifest)
        pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
        includes = pyproject.get("tool", {}).get("setuptools", {}).get("packages", {}).get("find", {}).get("include", [])
        self.assertEqual(includes, ["wbc", "wbc.*"])
        pattern = re.compile(r"wbc[-_]stack", re.I)
        hits = []
        for path in sorted((REPO_ROOT / "wbc").rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in (".py", ".go", ".json", ".md"):
                continue
            text = path.read_text(errors="replace")
            if pattern.search(text):
                hits.append(path.relative_to(REPO_ROOT).as_posix())
        self.assertEqual(hits, [], f"WBC runtime must not depend on or reference wbc-stack: {hits}")

    def test_all_wbc_package_data_files_are_declared(self):
        pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
        declared = pyproject.get("tool", {}).get("setuptools", {}).get("package-data", {})
        covered = set()
        for pkg, globs in declared.items():
            pkg_dir = REPO_ROOT.joinpath(*pkg.split("."))
            for pattern in globs:
                for path in pkg_dir.glob(pattern):
                    if path.is_file():
                        covered.add(path.relative_to(REPO_ROOT).as_posix())
        missing = []
        for path in sorted((REPO_ROOT / "wbc").rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.name == ".DS_Store":
                continue
            if path.suffix == ".py":
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            if rel not in covered:
                missing.append(rel)
        self.assertEqual(missing, [], f"Unlisted wbc package-data files in pyproject.toml: {missing}")

    def test_no_generated_trial_outputs_in_repo_tree(self):
        forbidden = (
            ".wbc-evaluations*",
            "wbc-package-smoke-*",
            "wbc-native-*",
            "wbc-regression-*",
            "wbc-hardening-*",
            ".wbc-install-*.tmp",
        )
        leaked = []
        for entry in sorted(REPO_ROOT.iterdir()):
            if entry.name in (".git", ".venv", "build"):
                continue
            if any(fnmatch(entry.name, pat) for pat in forbidden):
                leaked.append(entry.name)
        self.assertEqual(leaked, [], f"Generated trial/temp artifacts must stay outside repo tree: {leaked}")

    def test_markdown_links_and_anchors_valid(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            failed = _load_check_docs().main()
        self.assertFalse(failed, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
