"""Protocol and evidence regressions. Disposable projects stay outside this tree."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from wbc.cli import human, main
from wbc.common import run, save
from wbc.core import operate, read_pack, verdict
from wbc.providers import go
from wbc.review_protocol import material
from wbc.rulesets import CATALOG, Profile
from wbc.rulesets.identity import RuleIdentity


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

    def layout_fixture(self, *other_ids):
        baseline = read_pack("go")
        rule = next(r for r in baseline["rules"] if r["id"] == "FMT-01")
        fixture_rule = {**rule, "title": "Fixture deterministic duty", "duty": "deterministic"}
        rules = (fixture_rule, *({**fixture_rule, "id": rid} for rid in other_ids))
        profile = Profile("go", {"resources": "directory"}, rules)
        ref = RuleIdentity("fixture-layout", baseline["version"], rule["id"], ".")
        selection = {"id": ref.pack_id, "version": ref.pack_version, "profile": "fixture-go",
                     "scope": {"resources": "."}}
        return ref, profile, selection

    def test_colliding_deterministic_duty_survives_check_and_status(self):
        baseline = read_pack("go")
        ref, profile, selection = self.layout_fixture()
        exception = {"scope": ".", "exclude": True, "reason": "Baseline semantic exception only"}
        policy = {"schema_version": 2, "rulesets": [selection], "exceptions": {ref.rule_id: exception}}
        save(self.root / ".wbc.json", policy)

        def execute(action, *args):
            return {"status": {"format": "violation", "vet": "unknown"}.get(action, "pass"),
                    "reason": "Fixture deterministic evidence"}

        def cli(operation, *, state=None, as_json=True):
            with contextlib.redirect_stdout(io.StringIO()) as stream:
                code = main([operation, "--project", str(self.root), "--language", "go",
                             "--state", str(state or self.state), *(["--json"] if as_json else [])])
            if not as_json:
                self.assertEqual(code, 2)
                return stream.getvalue()
            result = json.loads(stream.getvalue())
            self.assertEqual(code, result["exit_code"])
            return result

        with patch.dict(CATALOG, {ref.pack_id: {ref.pack_version: {"fixture-go": profile}}}), \
             patch.dict(go.MAPPING, {"format": [ref], "vet": [ref]}), self.protocol(execute):
            checked = cli("check")
            stored = json.loads((Path(checked["evidence_path"]) / "result.json").read_text())["record"]
            for result in (checked, stored, cli("status"), cli("review"), cli("status")):
                self.assertEqual((result["schema_version"], result["exit_code"], result["assessment_complete"]), (2, 1, False))
                rows = {RuleIdentity.obligation(r): r for r in result["obligations"]}
                baseline_row = rows[RuleIdentity.baseline(baseline, ref.rule_id)]
                self.assertEqual((baseline_row["semantic_status"], baseline_row["exception"]), ("excluded", exception))
                self.assertIsNone(rows[ref]["exception"])
                self.assertEqual(rows[ref]["semantic_status"], "not_required")
                if "semantic_assessments" in result:
                    assessed = {RuleIdentity.obligation(r) for r in result["semantic_assessments"]}
                    self.assertIn(RuleIdentity.baseline(baseline, ref.rule_id), assessed)
                    self.assertNotIn(ref, assessed)
                finding, = result["findings"]
                gap, = [g for g in result["gaps"] if g.get("check_id") == "vet"]
                for row in (result["checks"][0], finding, gap):
                    self.assertEqual({k: row[k] for k in ref.origin()}, ref.origin())
                    self.assertEqual(row["rule_ids"], [ref.rule_id])

            request = material(checked, policy, baseline, "collision-control", 512 * 1024)
            self.assertEqual([r["id"] for r in request["obligations"]], [r["id"] for r in baseline["rules"]])
            self.assertNotIn(ref, [RuleIdentity.obligation(r) for r in request["obligations"]])
            for invalid in (ref._replace(pack_version="other"), ref._replace(scope="other")):
                with self.subTest(invalid=invalid), patch.dict(go.MAPPING, {"format": [invalid]}), \
                     patch("wbc.reviewer.execute") as dispatch:
                    state = self.base / f"rejected-{invalid.pack_version}-{invalid.scope}"
                    rejected = cli("check", state=state)
                    reason = rejected["gaps"][-1]["reason"]
                    self.assertIn("unselected rule", reason)
                    self.assertIn(str(invalid.origin()), reason)
                    review = cli("review", state=state)
                    for response in (rejected, review):
                        self.assertEqual(response["exit_code"], 2)
                        self.assertFalse(response["findings"])
                        self.assertIn({"reason": reason}, response["gaps"])
                    self.assertFalse(review["checks"])
                    self.assertFalse(review["report_valid"])
                    rendered = cli("review", state=state, as_json=False)
                    self.assertIn("review: incomplete (exit 2)", rendered)
                    self.assertIn(reason, rendered)
                    dispatch.assert_not_called()
                    status = cli("status", state=state)
                    self.assertEqual(status["exit_code"], 2)
                    self.assertFalse(status["findings"])
                    self.assertIn("No retained check evidence", status["gaps"][-1]["reason"])
            profile.rules[0]["title"] = "Changed descriptor"
            stale = cli("status")
            self.assertEqual((stale["exit_code"], stale["freshness"], stale["findings"]), (2, "stale", []))

    def test_optional_exception_is_scoped_and_policy_changes_invalidate_evidence(self):
        ref, profile, selection = self.layout_fixture("LAYOUT-02")
        policy = {"schema_version": 2, "rulesets": [selection]}
        exception = {**ref._asdict(), "reason": "Accepted layout for this scope"}
        baseline = RuleIdentity.baseline(read_pack("go"), ref.rule_id)
        def execute(action, *args):
            return {"status": "violation" if action == "format" else "pass", "reason": "Fixture check"}
        with patch.dict(CATALOG, {ref.pack_id: {ref.pack_version: {"fixture-go": profile}}}), \
             patch.dict(go.MAPPING, {"format": [ref]}), self.protocol(execute):
            for label in ("absent", "present", "removed"):
                with self.subTest(label=label):
                    if label == "present":
                        policy["ruleset_exceptions"] = [exception]
                    elif label == "removed":
                        del policy["ruleset_exceptions"]
                    save(self.root / ".wbc.json", policy)
                    if label != "absent":
                        stale = self.call("status")
                        self.assertEqual((stale["exit_code"], stale["freshness"], stale["findings"]), (2, "stale", []))
                    prepared = self.call("prepare")
                    self.assertEqual(prepared["exit_code"], 0)
                    rows = {RuleIdentity.obligation(r): r for r in prepared["obligations"]}
                    self.assertIsNone(rows[baseline]["exception"])
                    self.assertIsNone(rows[ref._replace(rule_id="LAYOUT-02")]["exception"])
                    self.assertEqual(rows[ref]["exception"], exception if label == "present" else None)
                    for result in (self.call(), self.call("status"), self.call("review")):
                        self.assertTrue(any(g.get("ruleset") == selection for g in result["gaps"]))
                        if label == "present":
                            self.assertEqual((result["exit_code"], result["findings"]), (2, []))
                            gap, = [g for g in result["gaps"] if g.get("ruleset") == selection]
                            self.assertEqual(gap["remaining_rule_ids"], ["LAYOUT-02"])
                            check = result["checks"][0]
                            self.assertEqual((check["status"], check["policy_status"]), ("violation", "excluded"))
                            self.assertIn("Accepted layout for this scope", human(result))
                        else:
                            self.assertEqual(result["exit_code"], 1)
                            self.assertEqual([f["pack_id"] for f in result["findings"]], [ref.pack_id])
            policy["ruleset_exceptions"] = [exception]
            save(self.root / ".wbc.json", policy)
            with patch.dict(go.MAPPING, {"format": [baseline]}):
                self.call()
                status = self.call("status")
                self.assertEqual(status["exit_code"], 1)
                self.assertEqual([f["pack_id"] for f in status["findings"]], [baseline.pack_id])

    def test_optional_exception_filters_only_attributed_diagnostic_ids(self):
        ref, profile, selection = self.layout_fixture("LAYOUT-02")
        other = ref._replace(rule_id="LAYOUT-02")
        save(self.root / ".wbc.json", {"schema_version": 2, "rulesets": [selection],
             "ruleset_exceptions": [{**ref._asdict(), "reason": "Fixture waiver"}]})
        def execute(action, *args):
            if action != "format":
                return self.fake_execute(action)
            return {"status": "violation", "reason": "Fixture diagnostics", "diagnostics": [
                {"level": "error", "code": "fixture", "locations": [], "message": "fixture", "rule_ids": ids}
                for ids in diagnostic_ids]}
        with patch.dict(CATALOG, {ref.pack_id: {ref.pack_version: {"fixture-go": profile}}}), \
             patch.dict(go.MAPPING, {"format": [ref, other]}), self.protocol(execute):
            for diagnostic_ids, expected in (([[ref.rule_id], [ref.rule_id, other.rule_id], []], [[other.rule_id], []]),
                                             ([[ref.rule_id]], []), ([], [])):
                with self.subTest(diagnostic_ids=diagnostic_ids):
                    for result in (self.call(), self.call("status")):
                        self.assertEqual(result["exit_code"], 1 if expected else 2)
                        self.assertEqual([f["rule_ids"] for f in result["findings"]], expected)
                        self.assertEqual([d["rule_ids"] for d in result["checks"][0]["diagnostics"]], diagnostic_ids)
                        if not expected:
                            self.assertEqual(result["checks"][0]["policy_status"], "unknown")
                            self.assertTrue(any(g.get("rule_ids") == [other.rule_id] for g in result["gaps"]))

    def test_optional_exceptions_reject_invalid_references(self):
        ref, profile, selection = self.layout_fixture()
        entry = {**ref._asdict(), "reason": "Declared scope"}
        with patch.dict(CATALOG, {ref.pack_id: {ref.pack_version: {"fixture-go": profile}}}):
            for field, value in (("pack_id", "unselected"), ("pack_version", "latest"), ("pack_version", "1.0.0"),
                                 ("rule_id", "UNKNOWN"), ("scope", "other"), ("pack_id", "write-better-go-baseline")):
                with self.subTest(field=field, value=value):
                    save(self.root / ".wbc.json", {"schema_version": 2, "rulesets": [selection],
                         "ruleset_exceptions": [{**entry, field: value}]})
                    result = self.call("prepare")
                    self.assertEqual(result["exit_code"], 2)
                    self.assertIn("unselected optional duty", result["gaps"][0]["reason"])
                    self.assertIn(value, result["gaps"][0]["reason"])
            for version, entries, diagnostic in ((2, [entry, {**entry, "reason": "Another reason"}], "Duplicate"),
                                                  (2, [{**entry, "reason": " "}], "reason needs"),
                                                  (2, [ref._asdict()], "requires exactly"),
                                                  (2, {}, "must be a list"), (1, [], "Unsupported configuration fields")):
                save(self.root / ".wbc.json", {"schema_version": version, "ruleset_exceptions": entries,
                     **({"rulesets": [selection]} if version == 2 else {})})
                result = self.call("prepare")
                self.assertEqual(result["exit_code"], 2)
                self.assertIn(diagnostic, result["gaps"][0]["reason"])

    def test_narrow_pass_full_unknown_and_prepare(self):
        with self.protocol(), patch("wbc.reviewer.identity", side_effect=AssertionError("Unexpected reviewer lookup")):
            prepared = self.call("prepare")
            self.call(phase="early")
            early = self.call("status")
            self.assertEqual(early["exit_code"], 2)
            self.assertIn("Full deterministic checks are missing", human(early))
            checked = self.call()
            status = self.call("status")
        self.assertEqual(prepared["exit_code"], 0)
        self.assertEqual(len(prepared["obligations"]), 30)
        self.assertIn("After every coding iteration", prepared["feedback_instructions"])
        self.assertIn("Neither review requires project reviewer settings or a usage allowance",
                      prepared["feedback_instructions"])
        self.assertIn(prepared["feedback_instructions"], human(prepared))
        self.assertEqual(checked["exit_code"], 0)
        self.assertEqual(checked["full_policy_acceptance"]["exit_code"], 2)
        self.assertEqual((status["requested_scope"], status["exit_code"]), ("deterministic_full", 0))
        self.assertEqual(status["full_policy_acceptance"]["exit_code"], 2)
        self.assertEqual(status["semantic_status"], "not_run")
        self.assertNotIn("Semantic review has not run", human(status))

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
        self.assertEqual(len([c for c in result["checks"] if c["status"] == "unknown"]), len(go.ACTIONS) - 1)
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

    def test_custom_check_reports_changed_inputs_instead_of_the_command_exit(self):
        source = self.root / "main.go"
        original = source.read_bytes()
        for code in (0, 3):
            with self.subTest(exit_code=code), self.protocol():
                command = "from pathlib import Path; Path('main.go').write_text('changed'); "
                save(self.root / ".wbc.json", {"schema_version": 1, "checks": [
                    {"id": "writes-input", "argv": [sys.executable, "-c", command + f"raise SystemExit({code})"],
                     "phase": "full", "rule_ids": ["TEST-02"], "source_failure_codes": [3]}]})
                for result in (self.call(), self.call("status")):
                    row = result["checks"][-1]
                    self.assertEqual(result["exit_code"], 2)
                    self.assertFalse(result["findings"])
                    self.assertEqual(row["status"], "unknown")
                    self.assertEqual(row["receipt"]["exit_code"], code)
                    self.assertIn("changed declared inputs", row["reason"])
                    self.assertIn("without modifying inputs", human(result))
                self.assertEqual(source.read_bytes(), original)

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
