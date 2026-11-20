"""Durability and reconciliation controls. No model requests or native trust bypass."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest

from wbc.common import Gap, file_hash
from wbc import review_receipts as receipts, reviewer, review_usage


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-receipts-")
        self.base = Path(self.temp.name)
        self.folder = self.base / "receipts"
        self.native = self.base / "events.jsonl"
        self.request = {"review_id": "review-id", "binding_hash": "binding", "obligations": [], "source_files": [], "evidence_files": []}
        self.options = {"model": "protocol-fixture", "max_calls": 2, "token_budget": 1000, "reservation_tokens": 500}
        self.payload = {"session_id": "session", "turn_id": "turn", "model": "protocol-fixture"}
        self.usage = {"input_tokens": 100, "cached_input_tokens": 20, "output_tokens": 50, "total_tokens": 150}

    def tearDown(self):
        self.temp.cleanup()

    def capture(self, kind, **fields):
        return receipts.capture({**self.payload, "hook_event_name": kind, **fields}, self.folder, "review-id", "binding", "protocol-fixture")

    def pair(self, **fields):
        self.capture("PreModelRequest")
        return self.capture("PostModelRequest", status="completed", token_usage=self.usage, **fields)

    def measure(self):
        return receipts.measure(self.folder, "review-id", "binding", "protocol-fixture", ["session"])

    def execution(self, status="completed", terminal=True, usage=None):
        events = [{"type": "thread.started", "thread_id": "session"}, {"type": "turn.started"}]
        if terminal:
            events += [{"type": "item.completed", "item": {"type": "agent_message", "text": '{"rules":[]}'}},
                       {"type": "turn.completed", "usage": usage or self.usage}]
        self.native.write_text("\n".join(json.dumps(e) for e in events) + "\n")
        return {"status": status, "exit_code": 0 if status == "completed" else -9,
                "stdout": str(self.native), "request_receipts": str(self.folder), "artifacts": {},
                "diagnostic_binding": {"review_id": "review-id", "binding_hash": "binding", "model": "protocol-fixture"}}

    def test_normal_agreement_and_cached_counted_once(self):
        self.pair()
        report, usage, issues = reviewer.parse_events(self.execution())
        self.assertFalse(issues)
        self.assertEqual(usage["complete_total"], 150)
        self.assertEqual(usage["known_tokens"]["cached_input_tokens"], 20)
        self.assertIsNotNone(report)
        self.assertEqual(len(self.measure()["artifacts"]), 2)

    def add_event(self, execution, event):
        with self.native.open("a") as stream:
            stream.write(json.dumps(event) + "\n")
        return reviewer.parse_events(execution)

    def test_exact_host_advisory_preserves_report_and_raw_evidence(self):
        self.pair()
        execution = self.execution()
        report, usage, issues = self.add_event(execution, {
            "type": "item.completed", "item": {"id": "notice", "type": "error",
                                                   "message": reviewer.HOST_ADVISORY}})
        self.assertEqual(report, {"rules": []})
        self.assertEqual(usage["status"], "complete")
        self.assertFalse(issues)
        self.assertIn(reviewer.HOST_ADVISORY, self.native.read_text())

    def test_advisory_does_not_hide_other_events_or_missing_usage(self):
        self.pair()
        for event in (
            {"type": "item.completed", "item": {"type": "error", "message": reviewer.HOST_ADVISORY + " altered"}},
            {"type": "item.updated", "item": {"type": "error", "message": reviewer.HOST_ADVISORY}},
            {"type": "error", "message": reviewer.HOST_ADVISORY},
            {"type": "item.completed", "item": {"type": "command_execution", "message": reviewer.HOST_ADVISORY}},
            {"type": "item.completed", "item": {"type": "error", "message": reviewer.HOST_ADVISORY, "command": "unexpected"}},
        ):
            with self.subTest(event=event):
                execution = self.execution()
                self.add_event(execution, {"type": "item.completed", "item": {
                    "type": "error", "message": reviewer.HOST_ADVISORY}})
                report, _, issues = self.add_event(execution, event)
                self.assertIsNone(report)
                self.assertIn("Reviewer semantic result rejected by the event protocol", issues)
                self.assertNotIn("Late semantic result discarded after completed", issues)
        self.folder = self.base / "missing-post"
        self.capture("PreModelRequest")
        execution = self.execution(terminal=False)
        report, usage, _ = self.add_event(execution, {"type": "item.completed", "item": {
            "type": "error", "message": reviewer.HOST_ADVISORY}})
        self.assertIsNone(report)
        self.assertEqual(usage["status"], "partial")

    def test_incomplete_and_failed_execution_diagnostics(self):
        self.pair()
        for status, exit_code, text, expected in (
            ("timeout", -9, "I will review", "Reviewer stopped before a JSON assessment: timeout"),
            ("timeout", -9, '{"rules":[]}', "Late semantic result discarded after timeout"),
            ("completed", 1, '{"rules":[]}', "Reviewer semantic result rejected after nonzero exit"),
            ("completed", 0, '{"rules":[]}', "Reviewer semantic result lacks a single complete turn"),
        ):
            with self.subTest(expected=expected):
                execution = self.execution(status=status, terminal=False)
                execution["exit_code"] = exit_code
                report, _, issues = self.add_event(execution, {"type": "item.completed", "item": {
                    "type": "agent_message", "text": text}})
                self.assertIsNone(report)
                self.assertIn(expected, issues)

    def test_missing_duplicate_and_inconsistent_receipts_block_later_calls(self):
        for mode in ("missing_pre", "missing_post", "duplicate_pre", "duplicate_post", "hash", "binding", "session", "counter", "pending"):
            with self.subTest(mode=mode):
                self.folder = self.base / mode
                pre = self.capture("PreModelRequest")
                post = self.capture("PostModelRequest", status="completed", token_usage=self.usage)
                if mode == "missing_pre": pre.unlink()
                elif mode == "missing_post": post.unlink()
                elif mode == "duplicate_pre": self.capture("PreModelRequest")
                elif mode == "duplicate_post": self.capture("PostModelRequest", status="completed", token_usage=self.usage)
                elif mode == "pending": (self.folder / "unfinished.pending").write_text("{")
                else:
                    envelope = json.loads(post.read_text())
                    record = envelope["record"]
                    if mode == "hash": record["event"]["status"] = "cancelled"
                    elif mode == "binding": record["binding_hash"] = "wrong"
                    elif mode == "session": record["event"]["session_id"] = "different"
                    elif mode == "counter": record["event"]["token_usage"]["cached_input_tokens"] = 101
                    if mode != "hash": envelope["sha256"] = receipts.digest(record)
                    post.write_text(json.dumps(envelope))
                execution = self.execution()
                _, usage, issues = reviewer.parse_events(execution)
                self.assertEqual(usage["status"], "partial")
                self.assertIsNone(usage["complete_total"])
                self.assertTrue(issues)
                state = self.base / f"ledger-{mode}"
                review_usage.reserve(state, self.options, "first", "binding")
                review_usage.settle(state, "first", usage, execution["artifacts"])
                with self.assertRaises(Gap):
                    review_usage.reserve(state, self.options, "second", "binding")

    def test_stream_disagreement_and_missing_native_usage_are_unknown(self):
        self.pair()
        _, usage, issues = reviewer.parse_events(self.execution(usage={**self.usage, "output_tokens": 51, "total_tokens": 151}))
        self.assertIsNone(usage["complete_total"])
        self.assertIn("counters disagree", str(issues))
        execution = self.execution()
        data = self.native.read_text().splitlines()
        data[-1] = json.dumps({"type": "turn.completed"})
        self.native.write_text("\n".join(data) + "\n")
        self.assertEqual(reviewer.parse_events(execution)[1]["status"], "partial")

    def test_finished_receipts_survive_timeout_or_cancel_without_semantic_acceptance(self):
        self.pair()
        before = {str(p): file_hash(p) for p in self.folder.glob("*.json")}
        for status in ("timeout", "cancelled", "interrupted", "stale"):
            report, usage, issues = reviewer.parse_events(self.execution(status, terminal=False))
            self.assertIsNone(report)
            self.assertEqual(usage["complete_total"], 150)
            self.assertIn("final assessment is missing", str(issues))
        self.assertEqual(before, {str(p): file_hash(p) for p in self.folder.glob("*.json")})

    def test_inflight_timeout_and_cancel_remain_unknown(self):
        self.capture("PreModelRequest")
        for status in ("timeout", "cancelled"):
            report, usage, _ = reviewer.parse_events(self.execution(status, terminal=False))
            self.assertIsNone(report)
            self.assertIsNone(usage["complete_total"])
            self.assertEqual(usage["pre_requests"], 1)
            self.assertEqual(usage["post_requests"], 0)

    def test_internal_retry_pairs_and_partial_counters(self):
        self.capture("PreModelRequest")
        self.capture("PostModelRequest", status="failed", token_usage=self.usage)
        self.capture("PreModelRequest")
        self.assertEqual(self.measure()["known_tokens"]["total_tokens"], 150)
        self.assertFalse(self.measure()["complete"])
        self.capture("PostModelRequest", status="completed", token_usage=self.usage)
        self.assertTrue(self.measure()["complete"])
        _, usage, _ = reviewer.parse_events(self.execution(usage={"input_tokens": 200, "cached_input_tokens": 40, "output_tokens": 100, "total_tokens": 300}))
        self.assertEqual(usage["complete_total"], 300)

    def test_no_credentials_or_transcript_content_is_recorded(self):
        path = self.capture("PreModelRequest", error="secret", transcript_path="private", prompt="hidden", token="credential")
        text = path.read_text()
        for secret in ("secret", "private", "hidden", "credential"):
            self.assertNotIn(secret, text)

    def test_untrusted_profile_is_rejected_without_writing_native_trust(self):
        home = self.base / "home"
        reviewer.prepare_diagnostics(home, check_trust=False)
        before = (home / "config.toml").read_bytes()
        with self.assertRaisesRegex(Gap, "normal native trust"):
            reviewer.prepare_diagnostics(home)
        self.assertEqual(before, (home / "config.toml").read_bytes())
        self.assertNotIn(b"trusted_hash", before)

    def test_real_collector_subprocess_and_runtime_cleanup(self):
        # Emulate native events. No native trust bypass, server, or model is used.
        fake = self.base / "codex-fixture"
        fake.write_text("#!/usr/bin/env python3\n" + r'''
import json,os,pathlib,shlex,subprocess,sys,time
sys.stdin.read()
hooks=json.loads((pathlib.Path(os.environ['CODEX_HOME'])/'hooks.json').read_text())['hooks']
payload={'session_id':'session','turn_id':'turn','model':os.environ['WBC_REVIEW_MODEL']}
print(json.dumps({'type':'thread.started','thread_id':'session'}),flush=True)
print(json.dumps({'type':'turn.started'}),flush=True)
for event in ('PreModelRequest','PostModelRequest'):
    if event=='PostModelRequest' and os.environ['WBC_REVIEW_MODEL']=='inflight': break
    value={**payload,'hook_event_name':event}
    if event=='PostModelRequest': value.update(status='completed',token_usage={'input_tokens':100,'cached_input_tokens':20,'output_tokens':50,'total_tokens':150})
    result=subprocess.run(shlex.split(hooks[event][0]['hooks'][0]['command']),input=json.dumps(value),text=True,capture_output=True)
    assert result.returncode==0,result.stderr
if os.environ['WBC_REVIEW_MODEL'] not in ('normal','composed'): time.sleep(30)
print(json.dumps({'type':'item.completed','item':{'type':'agent_message','text':'{"rules":[]}'}}),flush=True)
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':100,'cached_input_tokens':20,'output_tokens':50}}),flush=True)
''')
        fake.chmod(0o755)
        profile = reviewer.prepare_diagnostics(self.base / "profile", check_trust=False)
        for mode in ("normal", "composed", "timeout", "cancelled", "inflight"):
            request = self.request
            if mode == "composed":
                request = {**request, "schema_version": 2, "obligations": [
                    {"pack_id": pack, "pack_version": "1.1.0", "id": "FMT-01", "scope": "."} for pack in ("baseline", "optional")]}
                for collection, origin in (("source_files", "source"), ("evidence_files", "command")):
                    request[collection] = [{"path": "@checks/0/tests.out", "material_id": f"{origin}:0"}]
                request["request_hash"] = receipts.digest(request)
            cancel = threading.Event()
            timer = threading.Timer(0.5, cancel.set) if mode == "cancelled" else None
            if timer: timer.start()
            try:
                execution = reviewer.execute(request, {"model": mode}, {"path": str(fake)}, self.base / mode,
                                             5 if mode in ("normal", "composed") else 0.5, cancel=cancel, diagnostics=profile)
            finally:
                if timer: timer.join()
            self.assertFalse(Path(execution["cwd"]).exists())
            self.assertTrue(Path(execution["request_receipts"]).is_dir())
            expected = None
            if mode == "composed":
                expected = {"review_id": "review-id", "binding_hash": request["request_hash"], "model": mode}
                self.assertEqual(execution["diagnostic_binding"], expected)
                schema = json.loads((self.base / mode / "response.schema.json").read_text())["properties"]
                self.assertEqual(schema["schema_version"]["enum"], [4])
                self.assertEqual(schema["request_hash"]["enum"], [request["request_hash"]])
                fields = schema["rules"]["items"]["properties"]
                self.assertEqual(fields["pack_id"]["enum"], ["baseline", "optional"])
                self.assertTrue({"pack_id", "pack_version", "id", "scope"} <= fields.keys())
                forms = fields["evidence"]["items"]["anyOf"]
                self.assertEqual([set(form["required"]) for form in forms],
                                 [{"path", "line", "end_line"}, {"path", "line", "end_line", "material_id"}])
            report, usage, _ = reviewer.parse_events(execution, expected_binding=expected)
            self.assertEqual(usage["status"], "partial" if mode == "inflight" else "complete")
            if mode not in ("normal", "composed"): self.assertIsNone(report)
            self.assertFalse((Path(profile["home"]) / "auth.json").exists())


if __name__ == "__main__":
    unittest.main()
