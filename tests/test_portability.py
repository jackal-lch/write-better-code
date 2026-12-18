"""Guard WBC runtime and wbc-stack templates against external-project overfitting."""
from pathlib import Path
import re
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCANNED_DIRS = (REPO_ROOT / "wbc", REPO_ROOT / "wbc-stack/templates")
SCANNED_SUFFIXES = (".py", ".go", ".rs", ".json", ".md")

# Terms from motivating external projects that must not leak into shipped WBC
# runtime code or copyable project templates. Historical records in docs/,
# evaluations/, skill reference footnotes, and tests/ fixtures are excluded.
FORBIDDEN_PATTERNS = (
    (re.compile(r"\bcapsule\b", re.I), "external project name"),
    (re.compile(r"\bbedrock\w*", re.I), "external vendor/model identifier"),
    (re.compile(r"\bevsub\b", re.I), "external project variable name"),
    (re.compile(r"\bonresume\b", re.I), "external project callback name"),
    (re.compile(r"\bsummarizer\b", re.I), "external project collaborator name"),
    (re.compile(r"\bprompt_cache\b", re.I), "external project feature flag"),
    (re.compile(r"\bhitl\b", re.I), "external domain workflow acronym"),
    (re.compile(r"\bstore\.store\b", re.I), "external project type reference"),
)


def scan_text(rel_path, text):
    findings = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for pattern, label in FORBIDDEN_PATTERNS:
            if match := pattern.search(line):
                findings.append(f"{rel_path}:{line_no}: unexpected {label} ({match.group(0)!r})")
    return findings


class PortabilityTests(unittest.TestCase):
    @unittest.skipUnless((REPO_ROOT / "pyproject.toml").is_file(), "Requires repository checkout")
    def test_runtime_and_templates_contain_no_external_project_leakage(self):
        findings = []
        scanned = 0
        for root in SCANNED_DIRS:
            if not root.is_dir():
                continue
            for path in sorted(root.rglob("*")):
                if not path.is_file() or path.suffix not in SCANNED_SUFFIXES:
                    continue
                if "__pycache__" in path.parts:
                    continue
                scanned += 1
                rel = path.relative_to(REPO_ROOT).as_posix()
                findings.extend(scan_text(rel, path.read_text(errors="replace")))
        self.assertGreater(scanned, 0)
        self.assertEqual(findings, [], "External-project terms leaked into runtime or templates:\n" + "\n".join(findings))

    def test_portability_scanner_rejects_leaked_terms_and_accepts_generic_code(self):
        bad = scan_text("wbc/example.go", "if r.Encoding.BedrockCachePoints {\n\tOnResume()\n}\n")
        self.assertEqual(len(bad), 2, bad)
        self.assertTrue(any("BedrockCachePoints" in row for row in bad))
        self.assertTrue(any("OnResume" in row for row in bad))

        good = scan_text(
            "wbc-stack/templates/go/e2e/walking_skeleton_test.go",
            "http.Error(w, err.Error(), http.StatusBadGateway)\n// lifecycle/resume hook\n",
        )
        self.assertEqual(good, [])


if __name__ == "__main__":
    unittest.main()
