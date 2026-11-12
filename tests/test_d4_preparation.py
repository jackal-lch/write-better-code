"""Offline QA preparation controls. No native model call or trust operation."""
import concurrent.futures
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from d4_preparation import ATTESTATIONS, gate, observe, readiness_issues, stage_headroom
from wbc.review_receipts import capture, digest
from d4_trial_control import retain_watchdog, guarded_dispatch, guarded_turn_start


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="wbc-d4-preparation-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.plan = {"round_id": "synthetic-v2", "root": str(self.base / "project"),
                     "model": "gpt-6.1-sol", "reasoning": "medium", "frozen_control_sha256": "fixture",
                     "limits": {"requests": 3, "total_tokens": 300, "reservation_tokens": 100,
                                "request_tokens": 100, "request_seconds": 300, "round_seconds": 1200}}
        evidence = self.base / "operator.json"
        evidence.write_text("Synthetic evidence only.\n")
        self.ready = {key: True for key in ATTESTATIONS}
        self.ready.update({key: self.plan[key] for key in ("root", "model", "reasoning", "round_id")})
        self.ready.update(session_id="synthetic", interrupt_binding="synthetic-only",
                          evidence={"path": str(evidence), "sha256": hashlib.sha256(evidence.read_bytes()).hexdigest()})
        self.auth = {"approved": True, "round_id": self.plan["round_id"],
                     "proposal_sha256": digest(self.plan), "user_message_reference": "Synthetic only"}
        self.folder = self.base / "receipts"
        self.usage = {"input_tokens": 50, "cached_input_tokens": 20, "output_tokens": 5, "total_tokens": 55}

    def event(self, kind, **kw):
        event = {"hook_event_name": kind, "session_id": "synthetic", "turn_id": "one-turn",
                 "model": self.plan["model"]}
        if kind == "PostModelRequest":
            event.update(status="completed", token_usage=self.usage)
        event.update(kw)
        return capture(event, self.folder, self.plan["round_id"], "fixture", self.plan["model"])

    def pair(self, **kw):
        self.event("PreModelRequest")
        self.event("PostModelRequest", **kw)

    def test_guarded_dispatch_uses_real_gate_and_headroom(self):
        path = self.base / 'watchdog.json'
        retain_watchdog(path, digest(self.plan), {'later_paid_work_blocked': False,
            'stop_reasons': [], 'usage': observe(self.folder, self.plan, self.ready)})
        calls = []
        def attempt(ready, auth, estimate=1):
            return guarded_dispatch(self.folder, self.plan, ready, auth, path,
                estimate, [], lambda: calls.append('synthetic dispatch only'))
        self.assertFalse(attempt(self.ready, {})['admitted'])
        self.assertFalse(attempt({}, self.auth)['admitted'])
        self.assertFalse(attempt(self.ready, self.auth, 2)['admitted'])
        self.assertEqual(calls, [])
        self.assertTrue(attempt(self.ready, self.auth)['admitted'])
        self.assertEqual(len(calls), 1)
        self.event('PreModelRequest')
        calls.clear()
        self.assertFalse(attempt(self.ready, self.auth)['admitted'])
        self.assertEqual(calls, [])

    def test_concurrent_dispatch_claim_allows_only_one_callback(self):
        path = self.base / 'watchdog.json'
        retain_watchdog(path, digest(self.plan), {'later_paid_work_blocked': False,
            'stop_reasons': [], 'usage': observe(self.folder, self.plan, self.ready)})
        calls = []
        def attempt(_):
            return guarded_dispatch(self.folder, self.plan, self.ready, self.auth, path,
                1, [], lambda: calls.append('synthetic'))
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, range(2)))
        self.assertEqual(len(calls), 1)
        self.assertEqual(sum(row['admitted'] for row in results), 1)
        self.assertFalse(attempt(0)['admitted'])
        self.assertEqual(len(calls), 1)

    def test_native_turn_start_is_bound_to_prompt_gate_and_fixed_namespace(self):
        prompt = self.base / 'prompt.txt'
        prompt.write_text('Synthetic prompt only')
        path = self.base / 'fixed-watchdog.json'
        self.plan.update(prompt_sha256=hashlib.sha256(prompt.read_bytes()).hexdigest(),
            watchdog_path=str(path), stage_expected_requests=1, prior_observed_turn_requests=[])
        self.auth['proposal_sha256'] = digest(self.plan)
        retain_watchdog(path, digest(self.plan), {'later_paid_work_blocked': False,
            'stop_reasons': [], 'usage': observe(self.folder, self.plan, self.ready)})
        class Client:
            def __init__(self):
                self.calls = []
            def call(self, method, params):
                self.calls.append((method, params))
                return {'turn': {'id': 'synthetic-turn'}}
        client = Client()
        def attempt(auth):
            return guarded_turn_start(client, self.folder, self.plan, self.ready, auth, prompt)
        self.assertFalse(attempt({})['admitted'])
        self.assertEqual(client.calls, [])
        result = attempt(self.auth)
        self.assertTrue(result['admitted'])
        self.assertEqual(client.calls[0][0], 'turn/start')
        self.assertEqual(client.calls[0][1]['threadId'], 'synthetic')
        self.assertEqual(client.calls[0][1]['input'][0]['text'], 'Synthetic prompt only')
        self.assertFalse(attempt(self.auth)['admitted'])
        self.assertEqual(len(client.calls), 1)
        prompt.write_text('Changed prompt')
        self.assertFalse(attempt(self.auth)['admitted'])
        self.assertEqual(len(client.calls), 1)

    def test_missing_readiness_is_explicit_before_any_request(self):
        result = gate(self.folder, self.plan, {}, self.auth)
        self.assertFalse(result["admitted"])
        self.assertIn("Expected session identity is missing. Register readiness before dispatch.", result["reasons"])
        self.assertIsNone(result["diagnostics"]["complete_total"])
        self.assertEqual(list(self.base.glob("**/*receipt*")), [])

    def test_readiness_and_authorization_are_separate_from_usage(self):
        self.pair()
        result = gate(self.folder, self.plan, self.ready, {})
        self.assertFalse(result["admitted"])
        self.assertEqual(result["diagnostics"]["complete_total"], 55)
        self.assertEqual(result["diagnostics"]["semantic_acceptance"], "not_assessed")
        self.assertFalse(result["diagnostics"]["native_counters_reconciled"])
        self.assertTrue(gate(self.folder, self.plan, self.ready, self.auth)["admitted"])
        changed = copy.deepcopy(self.plan)
        changed["limits"]["requests"] += 1
        self.assertFalse(gate(self.folder, changed, self.ready, self.auth)["admitted"])

    def test_same_turn_complete_pairs_count_all_cached_input_once(self):
        self.pair()
        self.pair()
        result = observe(self.folder, self.plan, self.ready)
        self.assertEqual(result["request_attempts"], 2)
        self.assertEqual(result["complete_total"], 110)
        self.assertEqual(result["known_tokens"]["cached_input_tokens"], 40)

    def test_partial_usage_keeps_known_counters_and_blocks_dispatch(self):
        self.pair(token_usage={"input_tokens": 50, "cached_input_tokens": 20})
        result = gate(self.folder, self.plan, self.ready, self.auth)
        self.assertFalse(result["admitted"])
        self.assertIsNone(result["diagnostics"]["complete_total"])
        self.assertEqual(result["diagnostics"]["known_tokens"]["input_tokens"], 50)

    def test_failed_receipt_keeps_complete_usage_but_stops(self):
        self.pair(status="failed")
        result = gate(self.folder, self.plan, self.ready, self.auth)
        self.assertFalse(result["admitted"])
        self.assertEqual(result["diagnostics"]["complete_total"], 55)
        self.assertTrue(result["diagnostics"]["stop_conditions"])

    def test_wrong_session_and_wrong_model_identify_the_field(self):
        for field in ("session_id", "model"):
            with self.subTest(field=field):
                self.folder = self.base / field
                self.event("PreModelRequest", **{field: "wrong"})
                result = observe(self.folder, self.plan, self.ready)
                self.assertIn("Receipt identity mismatch: " + field, result["issues"][0])
                self.assertIsNone(result["complete_total"])

    def test_inflight_and_pending_receipts_block_dispatch(self):
        self.event("PreModelRequest")
        self.assertFalse(gate(self.folder, self.plan, self.ready, self.auth)["admitted"])
        (self.folder / "unfinished.pending").touch()
        self.assertIn("Unfinished receipt", observe(self.folder, self.plan, self.ready)["issues"])

    def test_bounds_and_clock_are_not_reset_by_a_completed_request(self):
        self.pair()
        for field, bound in (("requests", 1), ("total_tokens", 55), ("request_tokens", 55), ("round_seconds", 0)):
            plan = copy.deepcopy(self.plan)
            plan["limits"][field] = bound
            result = gate(self.folder, plan, self.ready, self.auth)
            self.assertFalse(result["admitted"])
            self.assertTrue(result["diagnostics"]["stop_conditions"])
        plan = copy.deepcopy(self.plan)
        plan["limits"]["total_tokens"] = 100
        self.assertIn("Next reservation does not fit", gate(self.folder, plan, self.ready, self.auth)["reasons"])

    def test_changed_readiness_evidence_cannot_admit(self):
        Path(self.ready["evidence"]["path"]).write_text("Changed\n")
        self.assertIn("Readiness evidence is missing or changed", readiness_issues(self.ready, self.plan))

    def test_denied_admission_stays_denied_after_readiness_is_fixed(self):
        admissions = self.base / "admissions-v2"
        admissions.mkdir()
        (admissions / "first.json").write_text('{"admitted": false}')
        self.assertFalse(gate(self.base / "request-receipts", self.plan, self.ready, self.auth)["admitted"])

    def test_tampered_receipt_is_not_counted_as_complete(self):
        self.event("PreModelRequest")
        path = self.event("PostModelRequest")
        value = json.loads(path.read_text())
        value["record"]["event"]["token_usage"]["total_tokens"] += 1
        path.write_text(json.dumps(value))
        self.assertIsNone(observe(self.folder, self.plan, self.ready)["complete_total"])

    def test_diagnostic_only_limit_keeps_a_late_thirteenth_request_visible(self):
        # Native v3 retained a complete thirteenth request after a 12-request bound.
        # Complete usage must not become controlled-trial acceptance or a reset.
        self.plan["limits"].update(requests=12, total_tokens=1800)
        auth = {**self.auth, "proposal_sha256": digest(self.plan)}
        for _ in range(12):
            self.pair()
        self.assertFalse(gate(self.folder, self.plan, self.ready, auth)["admitted"])
        # A diagnostic gate cannot prevent the native host from dispatching.
        self.pair()
        result = gate(self.folder, self.plan, self.ready, auth)
        self.assertFalse(result["admitted"])
        usage = result["diagnostics"]
        self.assertEqual(usage["request_attempts"], 13)
        self.assertEqual(usage["complete_total"], 715)
        self.assertEqual(usage["usage_status"], "complete")
        self.assertIn("Round request/token bound reached", usage["stop_conditions"])
        self.assertEqual(usage["controlled_trial_acceptance"], "not_established")

    def test_observed_turn_growth_rejects_the_v3_incomplete_stage(self):
        admitted = {"admitted": True, "reasons": [], "diagnostics": {
            "request_attempts": 8, "known_tokens": {"total_tokens": 259174}}}
        limits = {"requests": 12, "total_tokens": 1800000, "reservation_tokens": 150000}
        result = stage_headroom(admitted, limits, 3, [1, 7])
        self.assertFalse(result["planning_allows_stage"])
        self.assertEqual(result["stage_request_reservations"], 9)
        self.assertIn("Stage request headroom does not fit", result["reasons"])

    def test_headroom_does_not_qualify_live_control_or_ignore_gate_failure(self):
        admitted = {"admitted": True, "reasons": [], "diagnostics": {
            "request_attempts": 1, "known_tokens": {"total_tokens": 29876}}}
        limits = {"requests": 12, "total_tokens": 1800000, "reservation_tokens": 150000}
        result = stage_headroom(admitted, limits, 6, [1])
        self.assertTrue(result["planning_allows_stage"])
        self.assertFalse(result["live_stop_control_qualified"])
        admitted.update(admitted=False, reasons=["Native stop readiness is missing"])
        self.assertFalse(stage_headroom(admitted, limits, 6, [1])["planning_allows_stage"])

    def test_stage_headroom_retains_full_token_reservations_and_rejects_unknown_counts(self):
        admitted = {"admitted": True, "reasons": [], "diagnostics": {
            "request_attempts": 1, "known_tokens": {"total_tokens": 29876}}}
        limits = {"requests": 12, "total_tokens": 1000000, "reservation_tokens": 150000}
        result = stage_headroom(admitted, limits, 6, [1])
        self.assertIn("Stage token reservations do not fit", result["reasons"])
        self.assertEqual(result["stage_token_reservations"], 1200000)
        with self.assertRaises(ValueError):
            stage_headroom(admitted, limits, 3, [1, None])

    def test_aggregate_limit_is_checked_across_language_plans(self):
        directory = self.base / "go"
        directory.mkdir()
        self.plan["campaign_path"] = str(self.base / "campaign-proposal.json")
        subpath = directory / "proposal.json"
        subpath.write_text(json.dumps(self.plan))
        (directory / "native-readiness-v2.json").write_text(json.dumps(self.ready))
        self.folder = directory / "request-receipts"
        self.pair()
        campaign = {"campaign_id": "synthetic", "subplans": {"go": hashlib.sha256(subpath.read_bytes()).hexdigest()},
                    "limits": {"requests": 1, "total_tokens": 300, "reservation_tokens": 100, "round_seconds": 1200}}
        campath = self.base / "campaign-proposal.json"
        campath.write_text(json.dumps(campaign))
        (self.base / "authorization.json").write_text(json.dumps({"approved": True, "campaign_id": "synthetic",
             "campaign_proposal_sha256": hashlib.sha256(campath.read_bytes()).hexdigest(), "user_message_reference": "Synthetic only"}))
        auth = {**self.auth, "proposal_sha256": digest(self.plan)}
        result = gate(self.folder, self.plan, self.ready, auth)
        self.assertIn("Aggregate request bound reached", result["reasons"])
        self.assertEqual(result["diagnostics"]["complete_total"], 55)

    def test_collector_retains_denied_admission_without_claiming_enforcement(self):
        (self.base / "proposal.json").write_text(json.dumps(self.plan))
        helper = Path(__file__).with_name("d4_preparation.py")
        command = [sys.executable, "-c", "import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_path(sys.argv.pop(1),run_name='__main__')",
                   str(helper.parent.parent), str(helper), "collect", "--base", str(self.base)]
        event = {"hook_event_name": "PreModelRequest", "session_id": "synthetic", "turn_id": "one-turn", "model": self.plan["model"]}
        result = subprocess.run(command, input=json.dumps(event), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {})
        admission = json.loads(next((self.base / "admissions-v2").glob("*.json")).read_text())
        self.assertFalse(admission["admitted"])
        self.assertTrue(list((self.base / "request-receipts").glob("*.json")))

    def test_register_command_validates_identity_and_never_overwrites(self):
        evidence = {k: v for k, v in self.ready.items() if k != "evidence"}
        source = self.base / "observations.json"
        source.write_text(json.dumps(evidence))
        (self.base / "proposal.json").write_text(json.dumps(self.plan))
        command = [sys.executable, str(Path(__file__).with_name("d4_preparation.py")), "register",
                   "--base", str(self.base), "--session", "synthetic", "--evidence", str(source)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        original = (self.base / "native-readiness-v2.json").read_bytes()
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.base / "native-readiness-v2.json").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
