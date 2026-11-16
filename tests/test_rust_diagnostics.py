"""Rust diagnostic attribution without new lint policy or semantic verdicts."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from wbc.common import file_hash
from wbc.core import add_findings, read_pack
from wbc.providers import rust


class RustDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-rust-diagnostics-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pack = read_pack("rust")

    def message(self, code, line=3, level="error"):
        return {"reason": "compiler-message", "message": {
            "code": {"code": code} if code else None, "level": level,
            "message": "Diagnostic " + str(code),
            "spans": [{"file_name": "src/with space.rs", "line_start": line,
                       "column_start": 4, "is_primary": True},
                      {"file_name": "src/note.rs", "line_start": 99,
                       "column_start": 1, "is_primary": False}]}}

    def execute(self, rows, *, action="clippy", status="completed", exit_code=101, stderr=""):
        stdout = self.root / "stdout.txt"
        stdout.write_text("\n".join(json.dumps(row) for row in rows) + "\nnot json\n")
        error = self.root / "stderr.txt"
        error.write_text(stderr)
        receipt = {"stdout": str(stdout), "stderr": str(error), "cwd": str(self.root),
                   "status": status, "exit_code": exit_code, "timeout_seconds": 10,
                   "artifacts": {str(p): file_hash(p) for p in (stdout, error)}}
        tools = {name: {"available": True, "path": name}
                 for name in ("cargo", "rustc", "cargo-clippy", "clippy-driver", "rustdoc")}
        with patch("wbc.providers.rust.run", return_value=receipt):
            check = rust.execute(action, self.root, {}, {}, tools, {}, self.root / "run", 10)
        check.update(id=action, rule_ids=rust.MAPPING[action])
        result = {"language": "rust", "checks": [check], "findings": [], "gaps": []}
        add_findings(result, self.pack)
        return result

    def test_exact_mapping_preserves_primary_locations_and_other_failures(self):
        rows = [self.message("missing_docs"), self.message("clippy::cast_possible_truncation", 7),
                self.message("clippy::bool_comparison", 11), self.message("E0425", 15)]
        result = self.execute(rows)
        self.assertEqual(result["checks"][0]["status"], "violation")
        self.assertEqual(result["checks"][0]["rule_ids"], [])
        self.assertEqual([f["rule_ids"] for f in result["findings"]], [["DOC-01"], ["TYPE-02"], [], []])
        self.assertEqual([f["locations"] for f in result["findings"]],
                         [[f"src/with space.rs:{line}:4"] for line in (3, 7, 11, 15)])
        self.assertEqual([f["diagnostic_code"] for f in result["findings"]],
                         [r["message"]["code"]["code"] for r in rows])
        self.assertTrue(all(f["evidence"] for f in result["findings"]))

    def test_duplicate_targets_and_uncoded_errors_remain_visible(self):
        row = self.message("missing_docs")
        result = self.execute([row, row, self.message(None)])
        self.assertEqual(len(result["findings"]), 3)
        self.assertEqual(result["findings"][0], result["findings"][1])
        self.assertIsNone(result["findings"][-1]["diagnostic_code"])
        self.assertEqual(result["findings"][-1]["rule_ids"], [])

    def test_malformed_output_cannot_invent_a_source_failure(self):
        rows = [[], None, "text", {"reason": "compiler-message", "message": []}]
        result = self.execute(rows)
        self.assertEqual(result["checks"][0]["status"], "unknown")
        self.assertFalse(result["findings"])
        self.assertEqual(result["gaps"][0]["rule_ids"], [])
        mixed = self.execute(rows + [self.message("missing_docs")])
        self.assertEqual(mixed["findings"][0]["rule_ids"], ["DOC-01"])

    def test_warning_or_incomplete_execution_does_not_create_a_finding(self):
        passed = self.execute([self.message("missing_docs", level="warning")], exit_code=0)
        self.assertEqual(passed["checks"][0]["status"], "pass")
        self.assertEqual(passed["checks"][0]["diagnostics"][0]["code"], "missing_docs")
        self.assertFalse(passed["findings"])
        for status in ("timeout", "unavailable"):
            with self.subTest(status=status):
                result = self.execute([self.message("missing_docs")], status=status, exit_code=None)
                self.assertEqual(result["checks"][0]["status"], "unknown")
                self.assertFalse(result["findings"])

    def test_plain_test_failure_retains_command_fallback(self):
        result = self.execute([], action="tests", stderr="test result: FAILED")
        self.assertEqual(result["checks"][0]["status"], "violation")
        self.assertEqual(len(result["findings"]), 1)
        self.assertEqual(result["findings"][0]["rule_ids"], rust.MAPPING["tests"])
        self.assertNotIn("diagnostic_code", result["findings"][0])
        compiler = self.execute([self.message("E0425")], action="tests")
        self.assertEqual(compiler["findings"][0]["rule_ids"], [])
