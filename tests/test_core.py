"""Protocol and evidence regressions. Disposable projects stay outside this tree."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from wbc.cli import human, main
from wbc.common import Gap, inventory, run, save
from wbc.core import digest, operate, read_pack, verdict


class VerdictTests(unittest.TestCase):
    def test_precedence_and_completeness(self):
        cases = [(["pass"], True, 0, True), (["violation"], True, 1, True),
                 (["unknown"], True, 2, False), (["violation", "unknown"], True, 1, False),
                 (["violation", "unknown"], False, 2, False)]
        for statuses, valid, code, complete in cases:
            with self.subTest(statuses=statuses, valid=valid):
                result = verdict(statuses, valid)
                self.assertEqual((result["exit_code"], result["assessment_complete"]), (code, complete))

    def test_complete_original_baselines(self):
        for language, count in (("go", 30), ("rust", 21)):
            pack = read_pack(language)
            self.assertEqual(len(pack["rules"]), count)
            self.assertEqual(len({r["id"] for r in pack["rules"]}), count)
            self.assertEqual(pack["version"], "1.1.0")
            for rule in pack["rules"]:
                for field in ("id", "title", "requirement", "applicability", "exceptions", "evidence"):
                    self.assertTrue(rule[field])


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="wbc-regression-")
        self.base = Path(self.tmp.name)
        self.root = self.base / "project"
        self.root.mkdir()
        (self.root / "go.mod").write_text("module example.test/demo\n\ngo 1.22\n")
        (self.root / "main.go").write_text("package demo\n\nfunc Value() int { return 1 }\n")
        self.state = self.base / "state"

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, op="check", **kwargs):
        return operate(op, self.root, "go", state=self.state, **kwargs)

    def fake_tools(self, root, env, options):
        return {"go": {"available": False, "reason": "Missing test tool"}}

    def fake_scope(self, *args):
        return {"selection": "protocol_fixture"}, []

    def fake_execute(self, action, *args):
        return {"status": "pass", "reason": "Protocol fixture only"}

    @contextlib.contextmanager
    def protocol(self, execute=None):
        with patch("wbc.providers.go.identities", self.fake_tools), patch("wbc.providers.go.scope", self.fake_scope), patch("wbc.providers.go.execute", execute or self.fake_execute):
            yield

    def test_narrow_pass_full_unknown_and_prepare(self):
        with self.protocol():
            prepared = self.call("prepare")
            checked = self.call()
            status = self.call("status")
        self.assertEqual(prepared["exit_code"], 0)
        self.assertEqual(len(prepared["obligations"]), 30)
        self.assertEqual(checked["exit_code"], 0)
        self.assertEqual(checked["full_policy_acceptance"]["exit_code"], 2)
        self.assertEqual(status["exit_code"], 2)
        self.assertEqual(status["semantic_status"], "not_run")
        self.assertIn("Semantic review has not run", human(status))

    def test_support_limits_reach_human_json_and_native_context(self):
        from wbc.codex import context_value
        with self.protocol():
            result = self.call("prepare")
        limits = result["limits"]
        self.assertIn("Codex 0.167.2", limits[0])
        for boundary in ("separate Go and Rust roots", "Uninterrupted compaction",
                         "other Codex versions", "remote/subagent lifecycle",
                         "Mixed-language aggregate acceptance"):
            self.assertIn(boundary, " ".join(limits))
        self.assertNotIn("Native Codex delivery is not qualified", " ".join(limits))
        self.assertEqual(context_value({"guidance": result})["guidance"]["limits"], limits)
        self.assertEqual(json.loads(json.dumps(result))["limits"], limits)
        for limit in limits:
            self.assertIn("Limit: " + limit, human(result))

    def test_mixed_failure_retains_unknown(self):
        def execute(action, *args):
            return {"status": "violation" if action == "format" else "unknown", "reason": "Protocol case"}
        with self.protocol(execute):
            result = self.call()
            status = self.call("status")
        self.assertEqual(result["exit_code"], 1)
        self.assertFalse(result["assessment_complete"])
        self.assertEqual(status["exit_code"], 1)
        self.assertTrue(result["findings"])
        self.assertEqual(len([c for c in result["checks"] if c["status"] == "unknown"]), 3)
        self.assertIn("Protocol case", human(result))

    def test_changes_invalidate_current_evidence(self):
        for kind in ("write", "untracked", "delete", "policy", "tool", "environment", "mode", "runtime"):
            with self.subTest(kind=kind), self.protocol():
                (self.root / "main.go").write_text("package demo\n")
                (self.root / "main.go").chmod(0o644)
                (self.root / ".wbc.json").unlink(missing_ok=True)
                (self.root / "new.txt").unlink(missing_ok=True)
                self.assertEqual(self.call()["exit_code"], 0)
                if kind == "write":
                    (self.root / "main.go").write_text("package changed\n")
                elif kind == "untracked":
                    (self.root / "new.txt").write_text("new shell write")
                elif kind == "delete":
                    (self.root / "main.go").unlink()
                elif kind == "policy":
                    save(self.root / ".wbc.json", {"schema_version": 1, "facts": {"workload": "new"}})
                elif kind == "tool":
                    with patch("wbc.providers.go.identities", return_value={"changed": True}):
                        self.assertEqual(self.call("status")["exit_code"], 2)
                    continue
                elif kind == "environment":
                    with patch.dict(os.environ, {"GOARCH": "wbc-test-changed"}):
                        self.assertEqual(self.call("status")["exit_code"], 2)
                    continue
                elif kind == "runtime":
                    with patch("wbc.core.runtime_identity", return_value={"changed": "runtime"}):
                        self.assertEqual(self.call("status")["exit_code"], 2)
                        self.assertFalse(self.call("status")["findings"])
                    continue
                elif kind == "mode":
                    (self.root / "main.go").chmod(0o755)
                result = self.call("status")
                self.assertEqual(result["exit_code"], 2)
                self.assertFalse(result["findings"])
                self.assertIn("stale", str(result["gaps"]))

    def test_missing_evidence_and_invalid_record(self):
        with self.protocol():
            self.assertEqual(self.call("status")["exit_code"], 2)
            self.call()
            latest = next(self.state.glob("*/latest.json"))
            latest.write_text('{"record":{}}')
            result = self.call("status")
            self.assertEqual(result["exit_code"], 2)
            self.assertFalse(result["findings"])

    def test_snapshot_and_output_integrity(self):
        with self.protocol():
            result = self.call()
            (Path(result["snapshot"]) / "main.go").write_text("corrupted")
            self.assertEqual(self.call("status")["exit_code"], 2)
        def execute(action, root, files, env, tools, options, folder, timeout):
            receipt = run([sys.executable, "-c", "print('receipt')"], root, env, folder / "command")
            return {"status": "pass", "reason": "Protocol subprocess", "receipt": receipt}
        with self.protocol(execute):
            result = self.call()
            Path(result["checks"][0]["receipt"]["stdout"]).write_text("corrupted")
            self.assertEqual(self.call("status")["exit_code"], 2)

    def test_change_during_check_is_historical(self):
        def execute(action, *args):
            (self.root / "main.go").write_text("package changed\n")
            return {"status": "violation", "reason": "Protocol finding"}
        with self.protocol(execute):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["freshness"], "stale")
        self.assertFalse(result["findings"])

    def test_checker_mutation_invalidates_receipt(self):
        def execute(action, work, *args):
            (work / "main.go").write_text("mutated")
            return {"status": "pass", "reason": "Protocol"}
        with self.protocol(execute):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertTrue(all(c["status"] == "unknown" for c in result["checks"]))

    def test_explicit_exceptions_preserve_definitions(self):
        save(self.root / ".wbc.json", {"schema_version": 1, "exceptions": {
            "DOC-01": {"scope": ".", "reason": "Private disposable scope", "exclude": True}}})
        with self.protocol():
            result = self.call("prepare")
        row = next(r for r in result["obligations"] if r["id"] == "DOC-01")
        self.assertEqual(row["semantic_status"], "excluded")
        self.assertTrue(row["requirement"])
        self.assertEqual(len(result["obligations"]), 30)
        save(self.root / ".wbc.json", {"schema_version": 1, "exceptions": {
            "DOC-01": {"scope": "src", "reason": "ambiguous", "exclude": True}}})
        self.assertEqual(self.call("prepare")["exit_code"], 2)

    def test_invalid_config_state_symlink_and_scope(self):
        with self.protocol():
            save(self.root / ".wbc.json", {"schema_version": 1, "rust": {}})
            self.assertEqual(self.call()["exit_code"], 2)
            (self.root / ".wbc.json").unlink()
            self.assertEqual(operate("prepare", self.root, "go", state=self.root / "state")["exit_code"], 2)
            (self.root / "link").symlink_to(self.root / "main.go")
            self.assertEqual(self.call()["exit_code"], 2)
            (self.root / "link").unlink()
            (self.root / "nested").mkdir()
            (self.root / "nested/go.mod").write_text("module nested\n")
            self.assertEqual(self.call()["exit_code"], 2)

    def test_early_status_still_needs_full_checks(self):
        with self.protocol():
            result = self.call(phase="early")
            status = self.call("status")
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(len(result["checks"]), 2)
        self.assertEqual(status["exit_code"], 2)
        self.assertIn("Full deterministic checks are missing", str(status["gaps"]))

    def test_custom_checks_missing_setup_and_confirmed_failure(self):
        save(self.root / ".wbc.json", {"schema_version": 1, "checks": [
            {"id": "contract", "argv": [sys.executable, "-c", "raise SystemExit(3)"], "phase": "full",
             "rule_ids": ["TEST-02"], "source_failure_codes": [3]},
            {"id": "missing", "argv": ["wbc-no-such-tool"], "phase": "full", "rule_ids": ["DEP-01"]}]})
        with self.protocol():
            result = self.call()
        self.assertEqual(result["exit_code"], 1)
        self.assertFalse(result["assessment_complete"])
        self.assertEqual(result["checks"][-1]["status"], "unknown")

    def test_json_human_share_exit_and_findings(self):
        with self.protocol(), contextlib.redirect_stdout(io.StringIO()) as stream:
            code = main(["check", "--project", str(self.root), "--language", "go", "--state", str(self.state), "--json"])
        result = json.loads(stream.getvalue())
        self.assertEqual(code, result["exit_code"])
        self.assertIn(f"exit {code}", human(result))
        self.assertIn("Full policy: incomplete", human(result))

    def test_interruption_keeps_current_failure_and_missing_evidence(self):
        def execute(action, *args):
            if action == "format":
                return {"status": "violation", "reason": "Confirmed protocol failure"}
            raise KeyboardInterrupt
        with self.protocol(execute):
            result = self.call()
            status = self.call("status")
        self.assertEqual(result["exit_code"], 1)
        self.assertFalse(result["assessment_complete"])
        self.assertTrue(result["findings"])
        self.assertIn("interrupted", str(result["gaps"]))
        self.assertEqual(status["exit_code"], 1)

    def test_declared_contract_and_tool_content_invalidate_evidence(self):
        contract = self.root / "contract.txt"
        contract.write_text("first contract")
        script = self.root / "checker"
        script.write_text("#!/bin/sh\nexit 0\n")
        script.chmod(0o755)
        save(self.root / ".wbc.json", {"schema_version": 1, "contracts": ["contract.txt"],
             "inputs": ["checker"], "checks": [{"id": "local", "argv": ["./checker"], "phase": "full", "rule_ids": ["TEST-02"]}]})
        with self.protocol():
            self.assertEqual(self.call()["exit_code"], 0)
            contract.write_text("second contract")
            self.assertEqual(self.call("status")["exit_code"], 2)
            self.call()
            script.write_text("#!/bin/sh\nexit 1\n")
            self.assertEqual(self.call("status")["exit_code"], 2)
            contract.unlink()
            result = self.call("prepare")
            self.assertEqual(result["exit_code"], 2)
            self.assertIn("Declared contracts", str(result["gaps"]))

    def test_bounded_execution(self):
        env = dict(os.environ)
        timed = run([sys.executable, "-c", "import time; time.sleep(10)"], self.root, env, self.base / "timeout", timeout=0.1)
        self.assertEqual(timed["status"], "timeout")
        loud = run([sys.executable, "-c", "print('x' * 100000)"], self.root, env, self.base / "output", output_limit=100)
        self.assertEqual(loud["status"], "output_limit")


if __name__ == "__main__":
    unittest.main()
