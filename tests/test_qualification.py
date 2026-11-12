"""Cross-surface qualification. Protocol controls do not establish model receipt."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from wbc.cli import human, main
from wbc.codex import context_value
from wbc.core import operate


class ResultSurfaceTests(unittest.TestCase):
    def test_both_pack_exceptions_keep_every_original_definition(self):
        from wbc.core import read_pack
        for language, count in (("go", 30), ("rust", 21)):
            with self.subTest(language=language), tempfile.TemporaryDirectory(prefix="wbc-packaged-exception-") as directory:
                root = Path(directory) / "project"
                root.mkdir()
                if language == "go":
                    (root / "go.mod").write_text("module example.test/exception\n\ngo 1.22\n")
                    (root / "value.go").write_text("package exception\n")
                else:
                    (root / "src").mkdir()
                    (root / "Cargo.toml").write_text('[package]\nname="exception"\nversion="0.1.0"\nedition="2021"\n')
                    (root / "src/lib.rs").write_text("pub fn value() {}\n")
                exception = {"scope": ".", "reason": "Declared qualification fixture scope", "exclude": True}
                (root / ".wbc.json").write_text(json.dumps({"schema_version": 1, "language": language,
                    "exceptions": {"DOC-01": exception}}))
                with patch("wbc.providers." + language + ".identities", return_value={}):
                    result = operate("prepare", root, language, state=Path(directory) / "state")
                self.assertEqual(result["exit_code"], 0, result)
                self.assertEqual(len(result["obligations"]), count)
                for definition, row in zip(read_pack(language)["rules"], result["obligations"]):
                    for key, value in definition.items():
                        self.assertEqual(row[key], value)
                    self.assertEqual(row["scope"], ".")
                    self.assertEqual(row["exception"], exception if row["id"] == "DOC-01" else None)
                self.assertEqual(context_value({"guidance": result})["guidance"]["obligations"], result["obligations"])
                self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)

    def test_current_failed_incomplete_stale_and_operational_results(self):
        cases = {
            "clean": ("pass", "pass", False, False, 0, True),
            "source_failure": ("violation", "pass", False, False, 1, True),
            "incomplete": ("unknown", "unknown", False, False, 2, False),
            "mixed": ("violation", "unknown", False, False, 1, False),
            "stale": ("violation", "unknown", True, False, 2, False),
            "operational": ("pass", "pass", False, True, 2, False),
        }
        for case, (first, rest, stale, operational, code, complete) in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory(prefix="wbc-surfaces-") as directory:
                base = Path(directory)
                root = base / "project"
                root.mkdir()
                (root / "go.mod").write_text("module example.test/surface\n\ngo 1.22\n")
                source = root / "value.go"
                source.write_text("package surface\n")
                def execute(action, *args):
                    if stale:
                        source.write_text("package changed\n")
                    return {"status": first if action == "format" else rest,
                            "reason": "Qualification " + case}
                with patch("wbc.providers.go.identities", return_value={}), \
                     patch("wbc.providers.go.scope", return_value=({"selection": "protocol"}, [])), \
                     patch("wbc.providers.go.execute", side_effect=execute):
                    if operational:
                        (root / ".wbc.json").write_text("invalid JSON")
                    result = operate("check", root, "go", state=base / "state")
                self.assertEqual(result["exit_code"], code)
                self.assertEqual(result["assessment_complete"], complete)
                self.assertEqual(bool(result["findings"]), case in ("source_failure", "mixed"))
                if stale or operational:
                    self.assertFalse(result["findings"])
                if case == "mixed":
                    self.assertTrue(result["gaps"])
                projected = context_value({"current": result})["current"]
                for field in ("requested_scope", "findings", "gaps", "full_policy_acceptance",
                              "assessment_complete", "freshness", "exit_code", "semantic_status"):
                    if field in result:
                        self.assertEqual(projected[field], result[field], field)
                arguments = ["check", "--project", str(root), "--language", "go"]
                for as_json in (False, True):
                    stream = io.StringIO()
                    with patch("wbc.cli.operate", return_value=result), contextlib.redirect_stdout(stream):
                        returned = main(arguments + (["--json"] if as_json else []))
                    self.assertEqual(returned, code)
                    if as_json:
                        self.assertEqual(json.loads(stream.getvalue()), result)
                    else:
                        self.assertEqual(stream.getvalue().rstrip(), human(result))
                        self.assertIn(f"exit {code}", stream.getvalue())
                        self.assertIn("Full policy: " + result["full_policy_acceptance"]["verdict"], stream.getvalue())
                        for field, label in (("findings", "Finding"), ("gaps", "Gap")):
                            for row in result[field]:
                                self.assertIn(label + ": " + json.dumps(row, sort_keys=True), stream.getvalue())
