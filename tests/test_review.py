"""D2 protocol controls. Fake transport output is not model calibration."""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from wbc.common import file_hash, run, save
from wbc.core import operate
from wbc import review_protocol, reviewer, review_usage, review_receipts

OPTIONS = {"model": "protocol-fixture", "reasoning": "medium", "max_calls": 5,
           "token_budget": 10000, "reservation_tokens": 1000, "timeout_seconds": 5,
           "deadline_seconds": 20, "request_bytes": 512 * 1024}


def report_for(request, status="pass"):
    source = next(f for f in request["source_files"] if f["path"].endswith((".go", ".rs")))
    citation = {"path": source["path"], "sha256": source["sha256"], "line": 1, "end_line": 1,
                "quote": source["text"].splitlines()[0]}
    return {"schema_version": 1, "review_id": request["review_id"], "binding_hash": request["binding_hash"],
            "rules": [{"id": r["id"], "status": "excluded" if r["exception"] else status,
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
    wire["schema_version"] = 2
    for row in wire["rules"]:
        row["evidence"] = [{k: c[k] for k in ("path", "line", "end_line")} for c in row["evidence"]]
    return wire


class ReviewTests(unittest.TestCase):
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
        review_receipts.capture({**payload, "hook_event_name": "PreModelRequest"}, receipts, request["review_id"], request["binding_hash"], options["model"])
        if self.include_usage:
            review_receipts.capture({**payload, "hook_event_name": "PostModelRequest", "status": "completed",
                 "token_usage": {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 50, "total_tokens": 150}},
                 receipts, request["review_id"], request["binding_hash"], options["model"])
        return {**({"response_schema_version": 2} if self.use_wire else {}), "request_receipts": str(receipts), "diagnostic_binding": {"review_id": request["review_id"], "binding_hash": request["binding_hash"], "model": options["model"]}, "status": "completed", "exit_code": 0, "stdout": str(stdout), "stderr": str(stderr),
                "artifacts": {str(p): file_hash(p) for p in (stdout, stderr)}}

    @contextmanager
    def protocol(self, execute=None, check_status="pass"):
        with patch("wbc.providers.go.identities", return_value={"fixture": True}), \
             patch("wbc.providers.go.scope", return_value=({"scope": "protocol"}, [])), \
             patch("wbc.providers.go.execute", side_effect=lambda *a: {"status": check_status, "reason": "Protocol checker"}), \
             patch("wbc.reviewer.identity", return_value={"available": True, "path": "/fake/codex", "sha256": "fixture"}), \
             patch("wbc.reviewer.prepare_diagnostics", return_value={"home": str(self.base / "profile"), "identity": {}}), \
             patch("wbc.reviewer.execute", side_effect=execute or self.execute):
            yield

    def call(self, operation="review", **kwargs):
        return operate(operation, self.root, "go", state=self.state, **kwargs)

    def test_complete_report_status_and_full_baseline(self):
        with self.protocol():
            result = self.call()
            status = self.call("status")
        self.assertEqual(result["exit_code"], 0, result["gaps"])
        self.assertEqual(status["exit_code"], 0, status["gaps"])
        self.assertEqual(len(result["obligations"]), 30)
        self.assertEqual(len(self.requests[0]["obligations"]), 30)
        self.assertEqual(self.requests[0]["tools"], {"fixture": True})
        self.assertIn("PATH", self.requests[0]["environment_bindings"])
        self.assertTrue(result["report_valid"])
        self.assertEqual(result["usage"]["known_tokens"]["total_tokens"], 150)
        self.assertEqual(result["usage"]["known_tokens"]["cached_input_tokens"], 20)
        self.assertEqual(self.calls, 1)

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

    def test_violation_and_unknown_usage_still_fail_and_block(self):
        def transform(report):
            report["rules"][0]["status"] = "violation"
            return report
        self.transform = transform
        self.include_usage = False
        with self.protocol():
            result = self.call()
            again = self.call()
        self.assertEqual(result["exit_code"], 1, result["gaps"])
        self.assertFalse(result["assessment_complete"])
        self.assertIsNone(result["usage"]["complete_total"])
        self.assertTrue(result["findings"])
        self.assertEqual(again["exit_code"], 1)
        self.assertEqual(self.calls, 1)
        self.assertIn("usage is unknown", str(again["gaps"]))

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

    def test_failure_prerequisites_and_missing_config_do_not_pay(self):
        with self.protocol(check_status="violation"):
            result = self.call()
        self.assertEqual(result["exit_code"], 1)
        self.assertEqual(self.calls, 0)
        self.config.pop("review")
        self.write_config()
        with self.protocol():
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.calls, 0)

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

    def test_allowances_deadline_and_cancellation_no_dispatch(self):
        for mode in ("reservation", "calls", "cancel", "deadline"):
            with self.subTest(mode=mode):
                self.config["review"] = deepcopy(OPTIONS)
                self.state = self.base / mode
                if mode == "reservation":
                    self.config["review"]["reservation_tokens"] = 20000
                elif mode == "calls":
                    self.config["review"]["max_calls"] = 1
                elif mode == "deadline":
                    self.config["review"]["deadline_seconds"] = 0.00001
                self.write_config()
                cancel = threading.Event()
                if mode == "cancel":
                    cancel.set()
                with self.protocol():
                    result = self.call(cancel=cancel)
                    if mode == "calls":
                        self.assertEqual(result["exit_code"], 0)
                        result = self.call()
                self.assertEqual(result["exit_code"], 2, result["gaps"])
                self.assertIn({"reservation": "reservation", "calls": "allowance", "cancel": "cancelled", "deadline": "deadline"}[mode], str(result["gaps"]))
        self.assertEqual(self.calls, 1)

    def test_material_limits_binary_and_credentials_do_not_pay(self):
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

    def test_unknown_usage_without_failure_never_passes(self):
        self.include_usage = False
        with self.protocol():
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["semantic_status"], "pass")
        self.assertFalse(result["assessment_complete"])
        self.assertIsNone(result["usage"]["complete_total"])

    def test_unsettled_reservation_and_usage_overrun_block_later_calls(self):
        with self.protocol():
            self.call("check")
            from wbc.core import context, state_location
            location = state_location(self.root.resolve(), "go", self.state)
            review_usage.reserve(location, OPTIONS, "unsettled", "binding")
            result = self.call()
            self.assertEqual(result["exit_code"], 2)
            self.assertIn("unsettled", str(result["gaps"]))
        self.assertEqual(self.calls, 0)
        self.state = self.base / "overrun"
        self.config["review"]["reservation_tokens"] = 100
        self.write_config()
        with self.protocol():
            first = self.call()
            second = self.call()
        self.assertEqual(first["exit_code"], 2)
        self.assertEqual(second["exit_code"], 2)
        self.assertIn("reservation", str(second["gaps"]))
        self.assertEqual(self.calls, 1)

    def test_rust_pack_and_project_exception_are_complete(self):
        (self.root / "Cargo.toml").write_text('[package]\nname = "protocol"\nversion = "0.1.0"\nedition = "2021"\n')
        (self.root / "lib.rs").write_text("pub fn value() -> u32 { 42 }\n")
        self.config["exceptions"] = {"ASYNC-01": {"scope": ".", "reason": "No async executor in this fixture", "exclude": True}}
        self.write_config()
        with self.protocol(), patch("wbc.providers.rust.identities", return_value={"fixture": True}), \
             patch("wbc.providers.rust.scope", return_value=({"scope": "protocol"}, [])), \
             patch("wbc.providers.rust.execute", side_effect=lambda *a: {"status": "pass", "reason": "Protocol checker"}):
            result = operate("review", self.root, "rust", state=self.state)
        self.assertEqual(result["exit_code"], 0, result["gaps"])
        self.assertEqual(len(result["obligations"]), 21)
        self.assertEqual(len(self.requests[0]["obligations"]), 21)
        self.assertEqual(next(r for r in result["semantic_assessments"] if r["id"] == "ASYNC-01")["status"], "excluded")

    def test_spawn_failure_releases_only_an_unstarted_reservation(self):
        def execute(request, options, tool, folder, timeout, **kwargs):
            return run(["/wbc/no-such-executable"], self.base, dict(os.environ), folder / "execution")
        with self.protocol(execute):
            result = self.call()
            second = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(second["exit_code"], 2)
        self.assertEqual(result["usage"]["paid_calls"], 0)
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

    def test_exact_token_allowance_passes_current_call_then_blocks_next(self):
        self.config["review"].update(token_budget=150, reservation_tokens=150)
        self.write_config()
        with self.protocol():
            first = self.call()
            second = self.call()
        self.assertEqual(first["exit_code"], 0, first["gaps"])
        self.assertEqual(second["exit_code"], 2)
        self.assertEqual(self.calls, 1)
        self.assertIn("token allowance is exhausted", str(second["gaps"]))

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
