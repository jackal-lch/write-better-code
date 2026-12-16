"""D2 protocol controls. Fake transport output is not model calibration."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from baseline_duties import assert_baseline_duties
import evaluated_profile as layout
from wbc import codex
from wbc.cli import main
from wbc.common import digest, file_hash, run, save
from wbc.core import operate, read_pack
from wbc import review_protocol, reviewer, review_receipts

OPTIONS = {"model": "protocol-fixture", "reasoning": "medium", "max_calls": 5,
           "token_budget": 10000, "reservation_tokens": 1000, "timeout_seconds": 5,
           "deadline_seconds": 20, "request_bytes": 512 * 1024}


def report_for(request, status="pass"):
    source = next(f for f in request["source_files"] if f["path"].endswith((".go", ".rs")))
    citation = {"path": source["path"], "sha256": source["sha256"], "line": 1, "end_line": 1,
                "quote": source["text"].splitlines()[0]}
    composed = request.get("schema_version") == 2
    return {"schema_version": 3 if composed else 1, "review_id": request["review_id"], "binding_hash": request["binding_hash"],
            **({"request_hash": request["request_hash"]} if composed else {}),
            "rules": [{"id": r["id"], **({k: r[k] for k in ("pack_id", "pack_version", "scope")} if composed else {}),
                       "status": "excluded" if r["exception"] else status,
                       "reason": "Protocol assertion; not a calibrated semantic judgment",
                       "assessment": {k: "Protocol assessment only" for k in ("scope", "verification", "counterexample_search", "limits")},
                       "evidence": [] if r["exception"] else [deepcopy(citation)], "missing_evidence": [],
                       "trigger": "Protocol trigger", "consequence": "Protocol consequence"} for r in request["obligations"]]}


def events(report, usage=True):
    rows = [{"type": "thread.started", "thread_id": "fresh-fixture"}, {"type": "turn.started"},
            {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(report)}},
            {"type": "turn.completed"}]
    if usage:
        rows[-1]["usage"] = {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 50}
    return rows


def wire_report(report):
    wire = deepcopy(report)
    wire["schema_version"] = 4 if report["schema_version"] == 3 else 2
    for row in wire["rules"]:
        row["evidence"] = [{k: v for k, v in c.items() if k in ("path", "line", "end_line", "material_id")}
                           for c in row["evidence"]]
    return wire


class ReviewTests(unittest.TestCase):
    def test_one_bare_pass_cannot_cover_two_selected_semantic_duties(self):
        with self.protocol():
            self.cli("review")
        request = deepcopy(self.requests[0])
        baseline = next(r for r in request["obligations"] if r["id"] == "FMT-01")
        request["obligations"] = [baseline, {**baseline, "pack_id": layout.PACK}]
        report = report_for(request)
        report["rules"].pop()
        rows, issues = review_protocol.validate(report, request)
        self.assertEqual(([r["status"] for r in rows], bool(issues)), (["unknown", "unknown"], True))
        self.assertEqual({r["pack_id"] for r in rows}, {baseline["pack_id"], layout.PACK})

    @contextmanager
    def composed(self, execute=None, alter_receipt=None):
        self.config.update(schema_version=2, rulesets=[deepcopy(layout.SEMANTIC_SELECTION), layout.SELECTION])
        self.write_config()
        layout.roles(self.root, "entry", "routes")
        self.use_wire = True
        descriptor = layout.semantic_profile()
        with self.protocol(execute), layout.registered(layout.profile(), alter_receipt=alter_receipt), \
             patch.dict(layout.CATALOG, {layout.SEMANTIC_PACK: {layout.VERSION: {"fixture-go": descriptor}}}):
            yield descriptor

    def test_composed_review_order_retention_and_freshness(self):
        reverse = False
        def transform(report):
            optional, = [r for r in report["rules"] if r["pack_id"] == layout.SEMANTIC_PACK]
            optional["status"] = "violation"
            if reverse:
                report["rules"].reverse()
            return report
        self.transform = transform
        with self.composed() as descriptor:
            self.assertEqual(self.cli("check")["exit_code"], 0)
            for reverse in (False, True):
                reviewed = self.cli("review")
                request = self.requests[-1]
                self.assertEqual(request["request_hash"], digest({k: v for k, v in request.items() if k != "request_hash"}))
                self.assertEqual(len(request["obligations"]), 31)
                self.assertNotIn(layout.PACK, {r["pack_id"] for r in request["obligations"]})
                self.assertEqual(reviewed["call_usage"]["pre_requests"], 1)
                self.assertEqual(reviewed["call_usage"]["complete_total"], 150)
                for result in (reviewed, self.cli("status")):
                    self.assertEqual(result["exit_code"], 1, result["gaps"])
                    self.assertTrue(result["report_valid"])
                    self.assertEqual(result["request_hash"], request["request_hash"])
                    rows = {r["pack_id"]: r for r in result["semantic_assessments"] if r["id"] == "FMT-01"}
                    for pack_id, status in ((layout.SEMANTIC_PACK, "violation"), (request["pack"]["id"], "pass")):
                        row = rows[pack_id]
                        self.assertEqual((row["status"], row["pack_version"], row["scope"]), (status, layout.VERSION, "."))
                        self.assertEqual(row["request_hash"], request["request_hash"])
                    finding, = result["findings"]
                    self.assertEqual(finding["pack_id"], layout.SEMANTIC_PACK)
            event = {"hook_event_name": "SessionStart", "session_id": "composed", "source": "startup", "cwd": str(self.root)}
            output = codex.handle(event, self.root, "go", self.state)
            current = json.loads(output["hookSpecificOutput"]["additionalContext"])["current"]
            self.assertEqual(current["findings"], reviewed["findings"])
            self.assertTrue(Path(current["review_evidence_path"], "report.json").is_file())
            self.config["rulesets"][0]["scope"]["resources"] = "internal"
            self.write_config()
            for change in ("scope", "definition"):
                if change == "definition":
                    self.config["rulesets"][0] = layout.SEMANTIC_SELECTION
                    self.write_config()
                    descriptor.rules[0]["title"] = "Changed fixture duty"
                stale = self.cli("status")
                self.assertEqual((stale["exit_code"], stale["freshness"], stale["findings"]), (2, "stale", []))

    def test_invalid_composed_rows_keep_the_valid_sibling(self):
        def transform(report):
            sibling = next(r for r in report["rules"] if r["id"] == "FMT-01" and r["pack_id"] != layout.SEMANTIC_PACK)
            sibling["status"] = "violation"
            duty = next(r for r in report["rules"] if r["pack_id"] == layout.SEMANTIC_PACK)
            if case == "missing":
                report["rules"].remove(duty)
            elif case == "duplicate":
                report["rules"].append(deepcopy(duty))
            elif case == "bare":
                for field in ("pack_id", "pack_version", "scope"):
                    del duty[field]
            elif case == "citation":
                duty["evidence"][0]["path"] = "absent.go"
            else:
                duty[case] = "unselected"
            return report
        self.transform = transform
        with self.composed():
            for case in ("missing", "duplicate", "bare", "pack_id", "pack_version", "scope", "citation"):
                with self.subTest(case=case):
                    self.state = self.base / case
                    for result in (self.cli("review"), self.cli("status")):
                        self.assertEqual((result["exit_code"], result["assessment_complete"], result["report_valid"]), (1, False, False))
                        finding, = result["findings"]
                        self.assertEqual(finding["pack_id"], result["pack"]["id"])
                        self.assertTrue(any(g.get("pack_id") == layout.SEMANTIC_PACK and g["rule_ids"] == ["FMT-01"]
                                            for g in result["gaps"]))

    def test_incomplete_composed_review_retains_original_finding_and_receipt(self):
        def transform(report):
            row = next(r for r in report["rules"] if r["pack_id"] == layout.SEMANTIC_PACK)
            if self.calls == 1:
                row["status"] = "violation"
            else:
                report["rules"].pop(0)
            return report
        self.transform = transform
        with self.composed():
            first = self.cli("review")
            second = self.cli("review")
            for result in (second, self.cli("status")):
                self.assertEqual((result["exit_code"], result["report_valid"]), (1, False))
                row, = [r for r in result["semantic_assessments"] if r["status"] == "violation"]
                self.assertEqual((row["pack_id"], row["review_id"], row["request_hash"]),
                                 (layout.SEMANTIC_PACK, first["review_id"], first["request_hash"]))
                self.assertNotEqual(row["request_hash"], result["request_hash"])
            self.assertIn(first["review_receipt"]["stdout"], second["retained_semantic_artifacts"]["artifacts"])

    def test_foreign_composed_report_or_call_receipt_cannot_establish_acceptance(self):
        def execute(request, options, tool, folder, timeout, **kwargs):
            nonlocal prior
            receipt = self.execute(request, options, tool, folder, timeout, **kwargs)
            if prior is None:
                prior = receipt
            elif case == "execution":
                return prior
            elif case in ("durable", "durable_binding"):
                receipt["request_receipts"] = prior["request_receipts"]
            else:
                # A foreign report arrives on a correctly bound new call.
                Path(receipt["stdout"]).write_bytes(Path(prior["stdout"]).read_bytes())
                receipt["artifacts"][receipt["stdout"]] = file_hash(receipt["stdout"])
            return receipt
        for case in ("execution", "durable", "report", "binding", "durable_binding"):
            with self.subTest(case=case), self.composed(execute):
                prior = None
                self.state = self.base / case
                self.assertEqual(self.cli("review")["exit_code"], 0)
                if case in ("binding", "durable_binding"):
                    self.config["facts"] = {"changed": case}
                    self.write_config()
                for result in (self.cli("review"), self.cli("status")):
                    self.assertEqual((result["exit_code"], result["report_valid"], result["findings"]), (2, False, []))
                    self.assertEqual({r["status"] for r in result["semantic_assessments"]}, {"unknown"})

    def test_composed_exclusions_and_current_deterministic_failure(self):
        self.config["ruleset_exceptions"] = [{"pack_id": layout.SEMANTIC_PACK, "pack_version": layout.VERSION,
                                             "rule_id": "FMT-01", "scope": ".", "reason": "Scoped fixture exception"}]
        fail_routes = False
        def change_observation(receipt):
            if fail_routes:
                path = Path(receipt["stdout"])
                path.write_text(path.read_text().replace(f"ok  {layout.MODULE}/{layout.SCOPE}/routes  0.001s",
                                                         f"?   {layout.MODULE}/{layout.SCOPE}/routes  [no test files]"))
                receipt["artifacts"][str(path)] = file_hash(path)
        with self.composed(alter_receipt=change_observation):
            reviewed = self.cli("review")
            self.assertEqual(reviewed["exit_code"], 0, reviewed["gaps"])
            rows = {r["pack_id"]: r for r in reviewed["semantic_assessments"] if r["id"] == "FMT-01"}
            self.assertEqual(rows[layout.SEMANTIC_PACK]["status"], "excluded")
            self.assertEqual(rows[reviewed["pack"]["id"]]["status"], "pass")
            self.assertEqual(self.cli("status")["exit_code"], 0)
            fail_routes = True
            self.assertEqual(self.cli("check")["exit_code"], 1)
            status = self.cli("status")
            self.assertTrue(status["report_valid"])
            self.assertEqual(status["semantic_status"], "pass")
            self.assertEqual(status["exit_code"], 1)
            self.assertEqual([r["pack_id"] for r in status["findings"]], [layout.PACK])
            self.assertEqual(self.calls, 1)

    def test_request_hash_mismatch_or_missing_duty_without_a_violation_is_incomplete(self):
        with self.composed():
            for case in ("hash", "missing", "fabricated_exclusion"):
                def transform(report):
                    if case == "hash":
                        report["request_hash"] = "from another obligation set"
                    elif case == "missing":
                        report["rules"].pop()
                    else:
                        report["rules"][-1]["status"] = "excluded"
                    return report
                self.transform = transform
                for result in (self.cli("review"), self.cli("status")):
                    self.assertEqual((result["exit_code"], result["findings"], result["report_valid"]), (2, [], False))
            request = deepcopy(self.requests[-1])
            report = report_for(request)
            request["obligations"].pop()
            self.assertTrue(review_protocol.validate(report, request)[1])

    def test_status_rejects_a_foreign_retained_call_even_with_intact_artifacts(self):
        with self.composed():
            first = self.cli("review")
            second = self.cli("review")
            self.assertEqual((first["exit_code"], second["exit_code"]), (0, 0))
            run = Path(second["evidence_path"])
            pointer = run.parents[1] / "latest-review.json"
            original = json.loads(pointer.read_text())["record"]
            for part in ("review_receipt", "request_receipts", "semantic_assessments"):
                with self.subTest(part=part):
                    record = deepcopy(original)
                    if part == "request_receipts":
                        record["review_receipt"][part] = first["review_receipt"][part]
                    else:
                        record[part] = first[part]
                    envelope = {"sha256": digest(record), "record": record}
                    for path in (pointer, run / "result.json"):
                        save(path, envelope)
                    status = self.cli("status")
                    self.assertEqual((status["exit_code"], status["findings"]), (2, []))
                    self.assertIn("does not match the composed request", str(status["gaps"]))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-review-protocol-")
        self.base = Path(self.temp.name)
        self.root = self.base / "project"
        self.root.mkdir()
        (self.root / "go.mod").write_text("module example.test/review\n\ngo 1.22\n")
        (self.root / "source.go").write_text("package review\n\nfunc Value() int { return 42 }\n")
        self.state = self.base / "state"
        self.config = {"schema_version": 1, "review": deepcopy(OPTIONS)}
        self.write_config()
        self.calls = 0
        self.requests = []
        self.transform = lambda r: r
        self.include_usage = True
        self.use_wire = False

    def tearDown(self):
        self.temp.cleanup()

    def write_config(self):
        save(self.root / ".wbc.json", self.config)

    def execute(self, request, options, tool, folder, timeout, **kwargs):
        self.calls += 1
        self.requests.append(request)
        report = self.transform(report_for(request))
        if self.use_wire:
            report = wire_report(report)
        folder.mkdir(parents=True, exist_ok=True)
        stdout = folder / "events.jsonl"
        stderr = folder / "stderr.txt"
        stdout.write_text("\n".join(json.dumps(e) for e in events(report, self.include_usage)) + "\n")
        stderr.write_text("")
        receipts = folder / "request-receipts"
        payload = {"session_id": "fresh-fixture", "turn_id": "turn-fixture", "model": options["model"]}
        call = reviewer.call_binding(request, options["model"])
        review_receipts.capture({**payload, "hook_event_name": "PreModelRequest"}, receipts, request["review_id"], call["binding_hash"], options["model"])
        if self.include_usage:
            review_receipts.capture({**payload, "hook_event_name": "PostModelRequest", "status": "completed",
                 "token_usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 50, "total_tokens": 150}},
                 receipts, request["review_id"], call["binding_hash"], options["model"])
        return {**({"response_schema_version": report["schema_version"]} if self.use_wire else {}),
                "request_receipts": str(receipts), "diagnostic_binding": call, "status": "completed", "exit_code": 0, "stdout": str(stdout), "stderr": str(stderr),
                "artifacts": {str(p): file_hash(p) for p in (stdout, stderr)}}

    @contextmanager
    def protocol(self, execute=None, check_status="pass"):
        with patch("wbc.providers.go.identities", return_value={"fixture": True}), \
             patch("wbc.providers.go.scope", return_value=({"scope": "protocol"}, [])), \
             patch("wbc.providers.go.execute", side_effect=lambda *a: {"status": check_status, "reason": "Protocol checker"}), \
             patch("wbc.reviewer.identity", return_value={"available": True, "path": "/fake/codex", "sha256": "fixture"}), \
             patch("wbc.reviewer.execute", side_effect=execute or self.execute):
            yield

    def call(self, operation="review", **kwargs):
        return operate(operation, self.root, "go", state=self.state, **kwargs)

    def cli(self, operation, language="go"):
        with redirect_stdout(io.StringIO()) as stream:
            code = main([operation, "--project", str(self.root), "--language", language,
                         "--state", str(self.state), "--json"])
        result = json.loads(stream.getvalue())
        self.assertEqual(code, result["exit_code"])
        return result

    def test_complete_report_status_and_full_baseline(self):
        with self.protocol():
            result = self.cli("review")
            status = self.call("status")
        self.assertEqual(result["exit_code"], 0, result["gaps"])
        self.assertEqual(status["exit_code"], 0, status["gaps"])
        self.assertEqual(len(result["obligations"]), 30)
        assert_baseline_duties(self, self.requests[0], "go", {})
        self.assertEqual(self.requests[0]["tools"], {"fixture": True})
        self.assertIn("PATH", self.requests[0]["environment_bindings"])
        self.assertTrue(result["report_valid"])
        self.assertEqual(result["usage"]["known_tokens"]["total_tokens"], 150)
        self.assertEqual(result["usage"]["known_tokens"]["cached_input_tokens"], 20)
        self.assertEqual(self.calls, 1)

    def test_evaluated_duties_and_current_baseline_review_pass_together(self):
        descriptor = layout.profile()
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        self.write_config()
        layout.roles(self.root, "entry", "routes")
        with self.protocol(), layout.registered(descriptor):
            checked = self.cli("check")
            record = json.loads((Path(checked["evidence_path"]) / "result.json").read_text())["record"]
            self.assertEqual(checked, record)
            self.assertEqual(checked["exit_code"], 0, checked["gaps"])
            self.assertEqual(self.cli("status")["full_policy_acceptance"]["exit_code"], 2)
            self.assertEqual(self.cli("review")["exit_code"], 0)
            status = self.cli("status")
            self.assertEqual(status["full_policy_acceptance"]["exit_code"], 0)
            self.assertEqual(status["exit_code"], 0)
            duties = [r for r in status["obligations"] if r["pack_id"] == layout.PACK]
            self.assertEqual([r["deterministic_status"] for r in duties], ["pass", "pass"])
            self.assertTrue(all(r["semantic_status"] == "not_required" for r in duties))
            self.assertEqual(self.calls, 1)
            assert_baseline_duties(self, self.requests[0], "go", {})
            self.assertEqual({r["pack_id"] for r in self.requests[0]["obligations"]}, {status["pack"]["id"]})
            event = {"hook_event_name": "SessionStart", "session_id": "fixture", "source": "startup",
                     "cwd": str(self.root)}
            output = codex.handle(event, self.root, "go", self.state)
            current = json.loads(output["hookSpecificOutput"]["additionalContext"])["current"]
            self.assertEqual(current["full_policy_acceptance"], status["full_policy_acceptance"])
            self.assertTrue(Path(current["review_evidence_path"], "result.json").is_file())

            self.config["facts"] = {"layout_changed": True}
            self.write_config()
            for change in ("policy", "definition"):
                if change == "definition":
                    del self.config["facts"]
                    self.write_config()
                    descriptor.rules[0]["title"] = "Changed role definition"
                stale = self.cli("status")
                self.assertEqual((stale["freshness"], stale["exit_code"], stale["findings"]), ("stale", 2, []))

    def test_receipt_covers_only_observed_optional_duties(self):
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        self.write_config()
        with self.protocol(), layout.registered(layout.profile()):
            for content, code in (("entry", 2), ("wrong", 1)):
                layout.roles(self.root, content, None)
                checked = self.cli("check")
                stored = json.loads((Path(checked["evidence_path"]) / "result.json").read_text())["record"]
                for result in (checked, stored, self.cli("status"), self.cli("review")):
                    self.assertEqual((result["exit_code"], result["assessment_complete"]), (code, False))
                    inventory = next(c for c in result["checks"] if c["id"] == layout.CHECK_ID)
                    self.assertEqual(inventory["receipt"]["exit_code"], 0)
                    gap, = (g for g in result["gaps"] if g.get("check_id") == layout.CHECK_ID)
                    self.assertEqual(gap, {**layout.ROUTES.origin(), "rule_ids": [layout.ROUTES.rule_id],
                                           "check_id": layout.CHECK_ID, "reason": "Check receipt has no observation for this duty"})
                    if code == 1:
                        finding, = result["findings"]
                        self.assertEqual({k: finding[k] for k in layout.ENTRY.origin()}, layout.ENTRY.origin())
                        self.assertEqual(finding["rule_ids"], [layout.ENTRY.rule_id])
                        self.assertEqual(finding["evidence"], inventory["receipt"]["artifacts"])
                    else:
                        self.assertFalse(result["findings"])
            self.assertEqual(self.calls, 0)
            layout.roles(self.root, "wrong", "routes")
            # A complete assessment can still fail. A passing transport cannot admit review.
            self.assertEqual(self.cli("review")["exit_code"], 1)
            self.assertEqual(self.calls, 0)
            entry = {**layout.ENTRY._asdict(), "reason": "Accepted fixture entry"}
            self.config["ruleset_exceptions"] = [entry]
            self.write_config()
            checked = self.cli("check")
            self.assertEqual(checked["exit_code"], 0)
            self.assertFalse(checked["findings"])
            reviewed = self.cli("review")
            self.assertEqual(reviewed["exit_code"], 0)
            for result in (checked, reviewed, self.cli("status")):
                first, second = [r for r in result["obligations"] if r["pack_id"] == layout.PACK]
                self.assertEqual((first["deterministic_status"], first["reason"], first["observation"]["status"]),
                                 ("excluded", entry["reason"], "violation"))
                self.assertEqual((second["deterministic_status"], second["observation"]["status"]), ("pass", "pass"))
            self.assertEqual(self.calls, 1)

    def test_optional_duties_require_the_recorded_stdout(self):
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        layout.roles(self.root, "entry", "routes")
        for case in ("omitted", "changed", "independent"):
            self.state = self.base / case
            if case == "independent":
                self.config["checks"] = [{"id": "contract", "phase": "full", "rule_ids": ["DEP-01"],
                    "argv": [sys.executable, "-c", "raise SystemExit(3)"], "source_failure_codes": [3]}]
            self.write_config()

            def alter(receipt):
                path = receipt["stdout"]
                if case == "changed":
                    with Path(path).open("ab") as stream:
                        stream.write(b"\n")
                else:
                    del receipt["artifacts"][path]

            with self.subTest(case=case), self.protocol(), layout.registered(layout.profile(), alter_receipt=alter):
                checked = self.cli("check")
                self.assertEqual([r["deterministic_status"] for r in checked["obligations"]
                                  if r["pack_id"] == layout.PACK], ["unknown", "unknown"])
                receipt = next(c["receipt"] for c in checked["checks"] if c["id"] == layout.CHECK_ID)
                stdout = Path(receipt["stdout"])
                if case == "omitted":
                    stdout.write_text(f"?  {layout.MODULE}/{layout.SCOPE}/entry  [no test files]\n")
                for result in (checked, self.cli("status"), self.cli("review"), self.cli("status")):
                    self.assertEqual(result["exit_code"], 1 if case == "independent" else 2)
                    self.assertFalse(result["assessment_complete"])
                    self.assertEqual([f["check_id"] for f in result["findings"]],
                                     ["contract"] if case == "independent" else [])
                    self.assertTrue(any(stdout.name in g["reason"] for g in result["gaps"]), result["gaps"])
                self.assertEqual(self.calls, 0)

    def test_reader_consumes_the_verified_bytes_when_stdout_path_changes(self):
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        self.write_config()
        layout.roles(self.root, "entry", "routes")
        descriptor = layout.profile()
        stdout_path = None

        def remember(receipt):
            nonlocal stdout_path
            stdout_path = Path(receipt["stdout"])

        def replace_before_parsing(selection, stdout):
            stdout_path.write_text(f"?  {layout.MODULE}/{layout.SCOPE}/entry  [no test files]\n")
            try:
                return layout.observations(selection, stdout)
            finally:
                stdout_path.write_bytes(stdout)

        evaluator = descriptor.evaluator._replace(observations=replace_before_parsing)
        with self.protocol(), layout.registered(descriptor._replace(evaluator=evaluator), alter_receipt=remember):
            checked = self.cli("check")
            self.assertEqual(checked["exit_code"], 0, checked["gaps"])
            self.assertEqual([r["observation"]["status"] for r in checked["obligations"]
                              if r["pack_id"] == layout.PACK], ["pass", "pass"])
            self.assertEqual(self.cli("review")["exit_code"], 0)
            self.assertEqual(self.cli("status")["exit_code"], 0)

    def test_editing_unlisted_stderr_preserves_a_current_optional_pass(self):
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        self.write_config()
        layout.roles(self.root, "entry", "routes")

        def omit_stderr(receipt):
            del receipt["artifacts"][receipt["stderr"]]

        with self.protocol(), layout.registered(layout.profile(), alter_receipt=omit_stderr):
            checked = self.cli("check")
            self.assertEqual(checked["exit_code"], 0)
            self.assertEqual(self.cli("review")["exit_code"], 0)
            self.assertEqual(self.cli("status")["exit_code"], 0)
            receipt = next(c["receipt"] for c in checked["checks"] if c["id"] == layout.CHECK_ID)
            Path(receipt["stderr"]).write_text(f"?  {layout.MODULE}/{layout.SCOPE}/entry  [no test files]\n")
            status = self.cli("status")
            self.assertEqual((status["exit_code"], status["freshness"], status["findings"]), (0, "current", []))
            self.assertEqual(self.calls, 1)

    def test_evaluator_rejects_an_observation_from_an_unselected_origin(self):
        self.config.update(schema_version=2, rulesets=[layout.SELECTION])
        self.write_config()
        layout.roles(self.root, "entry", "routes")
        descriptor = layout.profile()
        for mismatch in ({"pack_version": "2.0.0"}, {"pack_id": read_pack("go")["id"]}, {"scope": "."}):
            def wrong_origin(selection, stdout):
                obs = layout.observations(selection, stdout)
                obs[layout.ENTRY._replace(**mismatch)] = obs.pop(layout.ENTRY)
                return obs
            evaluator = descriptor.evaluator._replace(observations=wrong_origin)
            with self.subTest(mismatch=mismatch), self.protocol(), layout.registered(descriptor._replace(evaluator=evaluator)):
                for result in (self.cli("check"), self.cli("status"), self.cli("review")):
                    self.assertEqual((result["exit_code"], result["findings"]), (2, []))
                    self.assertTrue(any("unselected duty" in gap["reason"] for gap in result["gaps"]))
        self.assertEqual(self.calls, 0)

    def test_reviewer_receives_only_semantic_duties_even_within_one_pack(self):
        pack = read_pack("go")
        rule = next(r for r in pack["rules"] if r["id"] == "FMT-01")
        rule["duty"] = "deterministic"
        with patch("wbc.rulesets.read_pack", return_value=pack), self.protocol():
            result = self.cli("review")
            status = self.call("status")
        self.assertEqual(self.calls, 1)
        sent = self.requests[0]["obligations"]
        self.assertEqual([r["id"] for r in sent], [r["id"] for r in pack["rules"] if r["id"] != "FMT-01"])
        for observed in (result, status):
            self.assertEqual(observed["exit_code"], 0, observed["gaps"])
            self.assertNotIn("FMT-01", [r["id"] for r in observed["semantic_assessments"]])
            duty = next(r for r in observed["obligations"] if r["id"] == "FMT-01")
            self.assertEqual(duty["semantic_status"], "not_required")

    def test_unavailable_go_inspection_keeps_clean_and_failed_baseline_evidence_distinct(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
                     "scope": {"resources": "internal/httpapi", "router": "router/routes.go"}}
        with self.protocol():
            self.assertEqual(self.call()["exit_code"], 0)
        self.config.update(schema_version=2, rulesets=[selection])
        self.write_config()
        with self.protocol():
            stale = self.call("status")
            self.assertEqual((stale["exit_code"], stale["freshness"]), (2, "stale"))
            self.assertEqual(stale["configuration"]["rulesets"], [selection])
        for check_status, expected in (("pass", 2), ("violation", 1)):
            with self.subTest(check_status=check_status), self.protocol(check_status=check_status):
                for operation in ("check", "status", "review"):
                    result = self.call(operation)
                    self.assertEqual(result["exit_code"], expected, result["gaps"])
                    self.assertFalse(result["assessment_complete"])
                    self.assertEqual(bool(result["findings"]), expected == 1)
                    self.assertEqual(result["full_policy_acceptance"]["exit_code"], expected)
                    self.assertTrue(any("Go is unavailable" in g["reason"] for g in result["gaps"]))
                self.assertEqual(self.calls, 1)  # Only the original baseline review ran.

    def test_v2_wire_roundtrip_retains_raw_and_canonical_and_rejects_mutation(self):
        self.transform = wire_report
        def execute(*args, **kwargs):
            return {**self.execute(*args, **kwargs), "response_schema_version": 2}
        with self.protocol(execute):
            result = self.call()
            status = self.call("status")
            self.assertEqual(status["exit_code"], 0)
            artifacts = result["report_artifact"]["artifacts"]
            self.assertEqual(len(artifacts), 2)
            wire_path = next(Path(p) for p in artifacts if p.endswith("wire-report.json"))
            canonical_path = next(Path(p) for p in artifacts if Path(p).name == "report.json")
            wire = json.loads(wire_path.read_text())
            canonical = json.loads(canonical_path.read_text())
            self.assertEqual(wire["schema_version"], 2)
            self.assertEqual(canonical["schema_version"], 1)
            self.assertEqual(set(wire["rules"][0]["evidence"][0]), {"path", "line", "end_line"})
            self.assertEqual(set(canonical["rules"][0]["evidence"][0]), {"path", "line", "end_line", "sha256", "quote"})
            wire_path.write_text("{}")
            stale = self.call("status")
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(stale["exit_code"], 2)

    def test_citation_origins_survive_review_and_status(self):
        path = "@checks/0/tests.out"
        source = self.root / path
        source_text = "project-owned citation control\n"
        layout.roles(self.root, "entry", "routes")
        self.use_wire = True

        def transform(report):
            request = self.requests[-1]
            command, = [f for f in request["evidence_files"] if f["path"] == path]
            refs = [{"path": path, "line": 1, "end_line": 1}]
            if "material_id" in command and mode != "ambiguous":
                refs[0]["material_id"] = command["material_id"]
            if mode in ("both", "mixed"):
                project, = [f for f in request["source_files"] if f["path"] == path]
                refs.insert(0, {**refs[0], "material_id": project["material_id"]})
            for row in report["rules"]:
                row["evidence"] = deepcopy(refs)
                if mode == "mixed":
                    if row.get("pack_id") == layout.SEMANTIC_PACK:
                        row["status"] = "violation"
                    else:
                        del row["evidence"][0]["material_id"]
            return report

        self.transform = transform
        with self.protocol(), layout.registered(layout.profile()), patch.dict(layout.CATALOG, {
                layout.SEMANTIC_PACK: {layout.VERSION: {"fixture-go": layout.semantic_profile()}}}):
            for composed in (False, True):
                if composed:
                    self.config.update(schema_version=2, rulesets=[layout.SEMANTIC_SELECTION, layout.SELECTION])
                    self.write_config()
                source.unlink(missing_ok=True)
                modes = ["command", "same-name-command", "ambiguous", "both"]
                if composed:
                    modes.append("mixed")
                for mode in modes:
                    with self.subTest(composed=composed, mode=mode):
                        if mode == "same-name-command":
                            source.parent.mkdir(parents=True, exist_ok=True)
                            source.write_text(source_text)
                        self.state = self.base / f"state-{composed}-{mode}"
                        calls = self.calls
                        review = self.cli("review")
                        status = self.cli("status")
                        self.assertEqual(self.calls, calls + 1)
                        expected = {"both": 0, "mixed": 1}.get(mode, 2)
                        self.assertEqual((review["exit_code"], status["exit_code"]), (expected, expected))
                        rows = status["semantic_assessments"]
                        self.assertEqual(rows, review["semantic_assessments"])
                        self.assertEqual(len(rows), 31 if composed else 30)
                        if mode == "both":
                            project, command = rows[0]["evidence"]
                            stdout = next(f for f in self.requests[-1]["evidence_files"] if f["path"] == path)
                            self.assertNotEqual(project["material_id"], command["material_id"])
                            self.assertEqual((project["quote"], project["sha256"]), (source_text.strip(), file_hash(source)))
                            self.assertEqual((command["quote"], command["sha256"]), (stdout["text"].splitlines()[0], stdout["sha256"]))
                        elif mode == "mixed":
                            finding, = status["findings"]
                            self.assertEqual((finding["pack_id"], finding["pack_version"], finding["rule_ids"], finding["scope"]),
                                             (layout.SEMANTIC_PACK, layout.VERSION, ["FMT-01"], "."))
                            self.assertTrue(all(r["status"] == "unknown" for r in rows if r["pack_id"] != layout.SEMANTIC_PACK))
                        else:
                            diagnostic = "Ambiguous citation path" if mode == "ambiguous" else "needs source evidence"
                            self.assertTrue(all(r["status"] == "unknown" and diagnostic in r["reason"] for r in rows))

    def test_v2_invalid_citations_keep_sibling_violation(self):
        with self.protocol():
            self.call()
        request = self.requests[0]
        for mode in ("hash", "quote", "extra", "path", "path_type", "traversal", "zero", "reversed",
                     "end", "bool", "float", "string", "check_only"):
            with self.subTest(mode=mode):
                wire = wire_report(report_for(request))
                wire["rules"][0]["status"] = "violation"
                citation = wire["rules"][-1]["evidence"][0]
                if mode in ("hash", "quote", "extra"):
                    citation[{"hash": "sha256", "quote": "quote", "extra": "unexpected"}[mode]] = "forged"
                elif mode in ("path", "path_type", "traversal", "check_only"):
                    if mode == "check_only":
                        request = deepcopy(request)
                        request["evidence_files"] = [{**request["source_files"][0], "path": "@checks/proof"}]
                    citation["path"] = {"path": "absent.go", "path_type": [], "traversal": "../source.go", "check_only": "@checks/proof"}[mode]
                else:
                    citation["line"] = {"zero": 0, "reversed": 2, "end": 1, "bool": True,
                                        "float": 1.0, "string": "1"}[mode]
                    if mode == "end":
                        citation["end_line"] = 100000
                before_wire, before_request = deepcopy(wire), deepcopy(request)
                canonical = review_protocol.expand_wire(wire, request)
                rows, issues = review_protocol.validate(canonical, request)
                self.assertTrue(issues)
                self.assertEqual(rows[0]["status"], "violation")
                self.assertEqual(rows[-1]["status"], "unknown")
                self.assertEqual(wire, before_wire)
                self.assertEqual(request, before_request)

    def test_canonical_citation_checks_the_range_and_bytes_of_the_named_item(self):
        with self.protocol():
            self.cli("review")
        request = self.requests[0]
        source = next(f for f in request["source_files"] if f["path"] == "source.go")
        source["material_id"] = f"source:{request['source_files'].index(source)}"
        command = {**source, "material_id": "command:0", "text": "command output\n", "line_count": 1,
                   "sha256": hashlib.sha256(b"command output\n").hexdigest()}
        request["evidence_files"] = [command]
        for case, diagnostic in (("unknown ID", "not delivered"), ("wrong hash", "hash differs"),
                                 ("wrong quote", "quote differs"), ("wrong range", "range is outside")):
            with self.subTest(case=case):
                report = report_for(request)
                for row in report["rules"]:
                    row["evidence"][0]["material_id"] = source["material_id"]
                citation = {**report["rules"][0]["evidence"][0], "material_id": command["material_id"],
                            "sha256": command["sha256"], "quote": "command output"}
                if case == "unknown ID":
                    citation["material_id"] = "source:999"
                elif case == "wrong hash":
                    citation["sha256"] = source["sha256"]
                elif case == "wrong quote":
                    citation["quote"] = source["text"].splitlines()[0]
                else:
                    citation["end_line"] = 2
                report["rules"][0]["evidence"].append(citation)
                rows, issues = review_protocol.validate(report, request)
                self.assertEqual(rows[0]["status"], "unknown")
                self.assertEqual(len(issues), 1)
                self.assertIn(diagnostic, issues[0])

    def test_v2_identity_rows_and_versions_remain_strict(self):
        with self.protocol():
            self.call()
        request = self.requests[0]
        for mode in ("identity", "missing", "duplicate", "unknown", "v1", "bool_version", "float_version"):
            with self.subTest(mode=mode):
                wire = wire_report(report_for(request))
                if mode == "identity":
                    wire["binding_hash"] = "wrong"
                elif mode == "missing":
                    wire["rules"].pop()
                elif mode == "duplicate":
                    wire["rules"].append(deepcopy(wire["rules"][-1]))
                elif mode == "unknown":
                    wire["rules"].append({"id": "invented"})
                else:
                    wire["schema_version"] = {"v1": 1, "bool_version": True, "float_version": 2.0}[mode]
                _, issues = review_protocol.validate(review_protocol.expand_wire(wire, request), request)
                self.assertTrue(issues)

    def test_v2_multiline_unicode_and_crlf_use_frozen_text(self):
        with self.protocol():
            self.call()
        request = deepcopy(self.requests[0])
        source = next(f for f in request["source_files"] if f["path"].endswith(".go"))
        source["text"] = "package review\r\n// 中文\r\nfunc Value() int { return 42 }\r\n"
        source["line_count"] = 3
        source["sha256"] = hashlib.sha256(source["text"].encode()).hexdigest()
        wire = wire_report(report_for(request))
        wire["rules"][0]["evidence"][0].update(line=2, end_line=3)
        canonical = review_protocol.expand_wire(wire, request)
        self.assertEqual(canonical["rules"][0]["evidence"][0]["quote"], "// 中文\nfunc Value() int { return 42 }")
        self.assertEqual(canonical["rules"][0]["evidence"][0]["sha256"], source["sha256"])
        self.assertFalse(review_protocol.validate(canonical, request)[1])

    def test_violation_still_fails_without_blocking_a_repeat_when_usage_is_unknown(self):
        def transform(report):
            report["rules"][0]["status"] = "violation"
            return report
        self.transform = transform
        self.include_usage = False
        with self.protocol():
            result = self.call()
            again = self.call()
        self.assertEqual(result["exit_code"], 1, result["gaps"])
        self.assertTrue(result["assessment_complete"])
        self.assertIsNone(result["usage"]["complete_total"])
        self.assertTrue(result["findings"])
        self.assertEqual(again["exit_code"], 1)
        self.assertEqual(self.calls, 2)
        self.assertEqual(again["review_issues"], [])

    def test_missing_duplicate_bad_citations_keep_valid_sibling_failure(self):
        for mode in ("missing", "duplicate", "path", "line", "hash", "quote", "id"):
            with self.subTest(mode=mode):
                def transform(report):
                    report["rules"][0]["status"] = "violation"
                    if mode == "missing":
                        report["rules"].pop()
                    elif mode == "duplicate":
                        report["rules"].append(deepcopy(report["rules"][-1]))
                    elif mode == "id":
                        report["rules"].append({"id": []})
                    else:
                        citation = report["rules"][-1]["evidence"][0]
                        citation[{"path": "path", "line": "line", "hash": "sha256", "quote": "quote"}[mode]] = -1 if mode == "line" else "bad"
                    return report
                self.transform = transform
                self.state = self.base / mode
                with self.protocol():
                    result = self.call()
                self.assertEqual(result["exit_code"], 1, result["gaps"])
                self.assertFalse(result["assessment_complete"])
                self.assertFalse(result["report_valid"])
                self.assertTrue(result["findings"])

    def test_bad_binding_and_fabricated_exclusion_are_incomplete(self):
        for mode in ("binding", "excluded", "not_applicable"):
            def transform(report):
                if mode == "binding":
                    report["binding_hash"] = "different"
                else:
                    report["rules"][0]["status"] = mode
                return report
            self.transform = transform
            self.state = self.base / mode
            with self.protocol():
                result = self.call()
            self.assertEqual(result["exit_code"], 2, result["gaps"])
            self.assertFalse(result["findings"])

    def test_failed_prerequisites_prevent_dispatch(self):
        with self.protocol(check_status="violation"):
            result = self.call()
        self.assertEqual(result["exit_code"], 1)
        self.assertEqual(self.calls, 0)

    def test_subscription_no_project_settings_and_optional_overrides(self):
        for i, overrides in enumerate((None, {}, {"model": "explicit"}, {"timeout_seconds": 42})):
            with self.subTest(overrides=overrides), self.protocol():
                self.state = self.base / str(i)
                path = self.root / ".wbc.json"
                if overrides is None:
                    path.unlink()
                else:
                    save(path, {"schema_version": 1, "review": overrides})
                before = path.read_bytes() if path.exists() else None
                reviewed = self.cli("review")
                self.assertEqual(reviewed["exit_code"], 0, reviewed["gaps"])
                status = self.cli("status")
                self.assertEqual(status["exit_code"], 0, status["gaps"])
                self.assertEqual(status["requested_scope"], "full_policy")
                self.assertEqual(status["review_id"], reviewed["review_id"])
                self.assertEqual(status["usage"], reviewed["usage"])
                self.assertEqual(before, path.read_bytes() if path.exists() else None)
                self.assertNotIn("admission", reviewed)
                self.assertFalse(list(self.state.rglob("review-usage.*")))
        self.assertEqual(self.calls, 4)

    def test_subscription_ignores_existing_ledger_and_retired_options(self):
        from wbc.core import state_location
        location = state_location(self.root.resolve(), "go", self.state)
        location.mkdir(parents=True, exist_ok=True)
        ledger = location / "review-usage.json"
        for cap, data in ((1, b"damaged"), (0, b'{"in_flight":true}'), (None, b'{}')):
            with self.subTest(cap=cap), self.protocol():
                self.config["review"].update(max_calls=cap, reservation_tokens=cap, token_budget=cap)
                self.write_config()
                ledger.write_bytes(data)
                first = self.cli("review")
                again = self.cli("review")
                for result in (first, again, self.cli("status")):
                    self.assertEqual(result["exit_code"], 0, result["gaps"])
                    self.assertEqual(result["usage"]["complete_total"], 150)
                    self.assertNotIn("admission", result)
                self.assertNotEqual(first["review_id"], again["review_id"])
                self.assertEqual(ledger.read_bytes(), data)
                self.assertFalse((location / "review-usage.lock").exists())
        self.assertEqual(self.calls, 6)

    def test_subscription_composed_reports_without_review_settings_or_counters(self):
        self.config.pop("review")
        self.include_usage = False
        with self.composed():
            for operation in ("review", "status", "review", "status"):
                result = self.cli(operation)
                self.assertEqual(result["exit_code"], 0, result["gaps"])
                self.assertEqual(result["requested_scope"], "full_policy")
                self.assertEqual(result["usage"]["status"], "partial")
                self.assertIsNone(result["usage"]["complete_total"])
                self.assertTrue(result["assessment_complete"])
        self.assertEqual(self.calls, 2)

    def test_configured_reviewer_is_optional_until_a_current_review_attempt(self):
        with self.protocol():
            self.assertEqual(self.call("check")["exit_code"], 0)
            status = self.call("status")
            self.assertEqual((status["requested_scope"], status["exit_code"]), ("deterministic_full", 0))
            self.assertEqual(status["full_policy_acceptance"]["exit_code"], 2)
            self.assertEqual(self.calls, 0)
            self.assertEqual(self.call("review")["exit_code"], 0)
            self.assertEqual(self.call("status")["requested_scope"], "full_policy")
            (self.root / "source.go").write_text("package changed\n")
            self.assertEqual(self.call("status")["exit_code"], 2)
            self.assertEqual(self.call("check")["exit_code"], 0)
            status = self.call("status")
            self.assertEqual((status["requested_scope"], status["exit_code"]), ("deterministic_full", 0))
            self.assertEqual(status["full_policy_acceptance"]["exit_code"], 2)
            self.assertEqual(self.calls, 1)
            del self.config["review"]
            self.write_config()
            self.assertEqual(self.call("check")["exit_code"], 0)
            status = self.call("status")
            self.assertEqual((status["exit_code"], status["usage"]["status"]), (0, "not_applicable"))
            self.assertFalse(list(self.state.rglob("review-usage.*")))

    def test_stale_source_during_review_discards_late_report(self):
        def execute(*args, **kwargs):
            receipt = self.execute(*args, **kwargs)
            (self.root / "source.go").write_text("package changed\n")
            return receipt
        with self.protocol(execute):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["freshness"], "stale")
        self.assertFalse(result["findings"])
        self.assertTrue(all(r["status"] == "unknown" for r in result["semantic_assessments"]))

    def test_explicit_repeat_is_fresh_and_repair_drops_old_findings(self):
        def transform(report):
            report["rules"][0]["status"] = "violation"
            return report
        self.transform = transform
        with self.protocol():
            first = self.call()
            self.transform = lambda r: r
            (self.root / "source.go").write_text("package review\n\nfunc Value() int { return 43 }\n")
            repaired = self.call()
            again = self.call()
        self.assertEqual(first["exit_code"], 1)
        self.assertEqual(repaired["exit_code"], 0, repaired["gaps"])
        self.assertFalse(repaired["findings"])
        self.assertNotEqual(first["review_id"], repaired["review_id"])
        self.assertNotEqual(again["review_id"], repaired["review_id"])
        self.assertEqual(self.calls, 3)

    def test_v2_repeat_repair_and_failed_rebuttal(self):
        self.use_wire = True
        self.test_explicit_repeat_is_fresh_and_repair_drops_old_findings()
        self.state = self.base / "v2-rebuttal"
        self.calls = 0
        self.test_pre_dispatch_freshness_and_failed_rebuttal()

    def test_v2_stale_source_discards_late_report(self):
        self.use_wire = True
        self.test_stale_source_during_review_discards_late_report()

    def test_v2_timeout_late_pass_cannot_accept_or_erase_failure(self):
        self.use_wire = True
        self.test_late_full_pass_during_real_grace_cannot_accept_or_erase_current_failure()

    def test_deadline_and_cancellation_prevent_dispatch(self):
        for mode in ("cancel", "deadline"):
            with self.subTest(mode=mode):
                self.state = self.base / mode
                cancel = threading.Event()
                if mode == "cancel":
                    cancel.set()
                else:
                    self.config["review"]["deadline_seconds"] = 0.00001
                    self.write_config()
                with self.protocol():
                    result = self.call(cancel=cancel)
                self.assertEqual(result["exit_code"], 2, result["gaps"])
                self.assertIn(mode, str(result["gaps"]))
        self.assertEqual(self.calls, 0)

    def test_material_limits_binary_and_credentials_prevent_dispatch(self):
        for name, data in (("large.txt", b"a" * (600 * 1024)), ("binary", b"a\x00b"), (".env", b"secret=value")):
            path = self.root / name
            path.write_bytes(data)
            self.state = self.base / name.replace(".", "_")
            with self.protocol():
                result = self.call()
            self.assertEqual(result["exit_code"], 2, result["gaps"])
            path.unlink()
        self.assertEqual(self.calls, 0)

    def test_tampered_review_and_tool_identity_invalidate_status(self):
        with self.protocol():
            result = self.call()
            Path(result["review_receipt"]["stdout"]).write_text("corrupted")
            self.assertEqual(self.call("status")["exit_code"], 2)
        self.state = self.base / "changed-tool"
        with self.protocol():
            self.call()
            with patch("wbc.reviewer.identity", return_value={"available": False}):
                result = self.call("status")
        self.assertEqual(result["exit_code"], 2)

    def test_tool_use_is_rejected_even_with_good_json(self):
        def execute(*args, **kwargs):
            receipt = self.execute(*args, **kwargs)
            path = Path(receipt["stdout"])
            with path.open("a") as stream:
                stream.write(json.dumps({"type": "item.completed", "item": {"type": "command_execution"}}) + "\n")
            receipt["artifacts"][str(path)] = file_hash(path)
            return receipt
        with self.protocol(execute):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertFalse(result["findings"])
        self.assertEqual(result["usage"]["status"], "complete")

    def test_pre_dispatch_freshness_and_failed_rebuttal(self):
        original = review_protocol.material
        def changed(*args):
            request = original(*args)
            (self.root / "source.go").write_text("package changed\n")
            return request
        with self.protocol(), patch("wbc.review_protocol.material", side_effect=changed):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.calls, 0)
        self.transform = lambda r: {**r, "rules": [{**r["rules"][0], "status": "violation"}, *r["rules"][1:]]}
        with self.protocol():
            self.assertEqual(self.call()["exit_code"], 1)
            self.transform = lambda r: {**r, "rules": []}
            result = self.call()
            self.assertEqual(result["exit_code"], 1)
            self.assertIn("unresolved finding", str(result["gaps"]))
            self.call("check")
            self.assertEqual(self.call("status")["exit_code"], 1)

    def test_unknown_usage_does_not_override_a_valid_report(self):
        self.include_usage = False
        with self.protocol():
            for operation in ("review", "status", "review"):
                result = self.cli(operation)
                self.assertEqual(result["exit_code"], 0, result["gaps"])
                self.assertEqual(result["semantic_status"], "pass")
                self.assertTrue(result["assessment_complete"])
                self.assertIsNone(result["usage"]["complete_total"])
                self.assertEqual(result["usage"]["status"], "partial")
        self.assertEqual(self.calls, 2)

    def test_rust_pack_and_project_exception_are_complete(self):
        self.root = self.base / "rust"
        (self.root / "src").mkdir(parents=True)
        (self.root / "Cargo.toml").write_text('[package]\nname = "protocol"\nversion = "0.1.0"\nedition = "2021"\n')
        (self.root / "src/lib.rs").write_text("pub fn value() -> u32 { 42 }\n")
        self.config["exceptions"] = {"ASYNC-01": {"scope": ".", "reason": "No async executor in this fixture", "exclude": True}}
        self.write_config()
        with self.protocol(), patch("wbc.providers.rust.identities", return_value={"fixture": True}), \
             patch("wbc.providers.rust.scope", return_value=({"scope": "protocol"}, [])), \
             patch("wbc.providers.rust.execute", side_effect=lambda *a: {"status": "pass", "reason": "Protocol checker"}):
            result = self.cli("review", "rust")
        self.assertEqual(result["exit_code"], 0, result["gaps"])
        self.assertEqual(len(result["obligations"]), 21)
        assert_baseline_duties(self, self.requests[0], "rust", self.config["exceptions"])
        self.assertEqual(next(r for r in result["semantic_assessments"] if r["id"] == "ASYNC-01")["status"], "excluded")

    def test_spawn_failure_reports_no_usage_and_allows_another_attempt(self):
        def execute(request, options, tool, folder, timeout, **kwargs):
            return run(["/wbc/no-such-executable"], self.base, dict(os.environ), folder / "execution")
        with self.protocol(execute):
            result = self.call()
            second = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(second["exit_code"], 2)
        self.assertEqual(result["usage"]["status"], "not_applicable")
        self.assertIsNone(result["usage"]["complete_total"])
        self.assertIn("could not be started", str(second["gaps"]))

    def test_real_process_group_cleanup(self):
        script = "import subprocess,sys,time; child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); print(child.pid, flush=True); time.sleep(30)"
        receipt = run([sys.executable, "-c", script], self.base, dict(os.environ), self.base / "child-group", timeout=0.3)
        self.assertEqual(receipt["status"], "timeout")
        with self.assertRaises(ProcessLookupError):
            os.kill(receipt["pid"], 0)
        child = int(Path(receipt["stdout"]).read_text().strip())
        # A child may briefly remain as a zombie until the host reaps it.
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(child)], capture_output=True, text=True).stdout.strip()
        self.assertTrue(not state or state.startswith("Z"), state)

    def test_repeat_uses_one_published_review_with_its_own_artifacts(self):
        from wbc.common import read
        with self.composed():
            first = self.cli("review")
            second = self.cli("review")
            saved = read(Path(first["evidence_path"]) / "result.json")
            # A concurrent publish replaces the pointer immediately after the read.
            def switch(path):
                result = read(path)
                if path.name == "latest-review.json":
                    save(path, saved)
                return result
            with patch("wbc.review.read", side_effect=switch):
                current = self.cli("status")
            self.assertEqual(current["exit_code"], 0, current["gaps"])
            self.assertEqual(current["review_id"], second["review_id"])
            self.assertEqual(self.cli("status")["review_id"], first["review_id"])

    def test_subscription_overlapping_reviews_publish_independent_results(self):
        (self.root / ".wbc.json").unlink()
        ready = threading.Barrier(2)
        replace = Path.replace

        def together(source, destination):
            if Path(destination).name == "latest-review.json":
                ready.wait(timeout=10)
            return replace(source, destination)

        with self.protocol(), patch.object(Path, "replace", together):
            self.assertEqual(self.call("check")["exit_code"], 0)
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(self.call) for _ in range(2)]
                results = [future.result() for future in futures]
            status = self.call("status")
        self.assertEqual(self.calls, 2)
        ids = {result["review_id"] for result in results}
        self.assertEqual(len(ids), 2)
        for result in results:
            self.assertEqual(result["exit_code"], 0, result["gaps"])
            saved = json.loads((Path(result["evidence_path"]) / "result.json").read_text())
            self.assertEqual(saved["record"]["review_id"], result["review_id"])
        self.assertEqual(status["exit_code"], 0, status["gaps"])
        self.assertIn(status["review_id"], ids)
        self.assertFalse(list(self.state.rglob("*.tmp")))

    def test_subscription_repeat_after_an_exact_legacy_token_limit(self):
        self.config["review"].update(token_budget=150, reservation_tokens=150)
        self.write_config()
        with self.protocol():
            first = self.call()
            again = self.call()
        self.assertEqual(first["exit_code"], 0, first["gaps"])
        self.assertEqual(again["exit_code"], 0, again["gaps"])
        self.assertEqual(self.calls, 2)
        self.assertEqual(first["usage"], again["usage"])

    def test_partial_counters_survive_failed_turn(self):
        path = self.base / "events"
        path.write_text("\n".join(json.dumps(e) for e in [*events({}, True), {"type": "turn.failed"}]))
        _, usage, _ = reviewer.parse_events({"stdout": str(path), "status": "completed", "exit_code": 1})
        self.assertEqual(usage["known_tokens"]["total_tokens"], 150)
        self.assertIsNone(usage["complete_total"])

    def test_late_full_pass_during_real_grace_cannot_accept_or_erase_current_failure(self):
        from test_process_cleanup import WORKER
        def late(request, options, tool, folder, timeout, **kwargs):
            self.calls += 1
            folder.mkdir(parents=True)
            script = folder / "worker.py"
            script.write_text(WORKER)
            report = report_for(request)
            self.assertFalse(review_protocol.validate(report, request)[1])
            save(folder / "report.json", wire_report(report) if self.use_wire else report)
            env = {**os.environ, "CONTROL_REVIEW_ID": request["review_id"],
                   "CONTROL_BINDING": request["binding_hash"], "CONTROL_MODEL": options["model"]}
            receipt = run([sys.executable, str(script), str(folder), "cooperative", str(Path(review_receipts.__file__))],
                          folder, env, folder / "execution", timeout=0.6, cancel_grace_seconds=0.3)
            self.assertEqual(receipt["status"], "timeout")
            self.assertEqual(receipt["exit_code"], 0)
            receipt.update(request_receipts=str(folder / "receipts"), diagnostic_binding={
                "review_id": request["review_id"], "binding_hash": request["binding_hash"], "model": options["model"]})
            if self.use_wire:
                receipt["response_schema_version"] = 2
            return receipt
        with self.protocol(late):
            result = self.call()
        self.assertEqual(result["exit_code"], 2, result["gaps"])
        self.assertEqual(result["semantic_status"], "unknown")
        self.assertFalse(result["findings"])
        self.assertEqual(result["usage"]["complete_total"], 150)
        self.assertIn("Late semantic result discarded after timeout", str(result["gaps"]))
        def bad(report):
            report["rules"][0]["status"] = "violation"
            return report
        self.transform = bad
        with self.protocol():
            self.assertEqual(self.call()["exit_code"], 1)
        with self.protocol(late):
            result = self.call()
        self.assertEqual(result["exit_code"], 1)
        self.assertFalse(result["assessment_complete"])
        self.assertTrue(result["findings"])
        self.assertEqual(self.calls, 3)

    def test_real_subprocess_timeout_cancel_stale_and_partial_usage(self):
        # Real process controls with synthetic events; this is not a paid reviewer.
        for mode in ("timeout", "cancel", "stale", "deadline"):
            cancel = threading.Event()
            timer = None
            if mode == "cancel":
                timer = threading.Timer(0.1, cancel.set)
                timer.start()
            folder = self.base / mode
            receipt = run([sys.executable, "-c", "import time; print('{}', flush=True); time.sleep(20)"],
                          self.base, dict(os.environ), folder, timeout=0.15 if mode == "timeout" else 3,
                          cancel=cancel, guard=(lambda: False) if mode == "stale" else None, capture_interrupt=True,
                          deadline=time.monotonic() + 0.15 if mode == "deadline" else None)
            if timer:
                timer.join()
            self.assertEqual(receipt["status"], {"timeout": "timeout", "cancel": "cancelled", "stale": "stale", "deadline": "deadline"}[mode])
            _, usage, _ = reviewer.parse_events(receipt)
            self.assertIsNone(usage["complete_total"])
            self.assertEqual(usage["status"], "partial")


if __name__ == "__main__":
    unittest.main()
