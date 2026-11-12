"""Offline process and late-result controls. No native model requests."""
from contextlib import contextmanager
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

from wbc.common import Gap, run, save
from wbc import review_receipts, reviewer, review_usage

WORKER = r'''
import json,os,pathlib,runpy,signal,subprocess,sys,time
root=pathlib.Path(sys.argv[1]);mode=sys.argv[2];module=sys.argv[3]
capture=runpy.run_path(module)['capture']
model=os.environ.get('CONTROL_MODEL','offline-worker')
identity={'session_id':'session','turn_id':'turn','model':model}
review_id=os.environ.get('CONTROL_REVIEW_ID','control-review')
binding=os.environ.get('CONTROL_BINDING','control-binding')
usage={'input_tokens':100,'cached_input_tokens':20,'output_tokens':50,'total_tokens':150}
def record(event,**fields):
    capture({**identity,'hook_event_name':event,**fields},root/'receipts',review_id,binding,model)
def finish(status='completed',known=True):
    record('PostModelRequest',status=status,token_usage=usage if known else None)
    report=json.loads((root/'report.json').read_text()) if (root/'report.json').exists() else {'rules':[]}
    print(json.dumps({'type':'item.completed','item':{'type':'agent_message','text':json.dumps(report)}}),flush=True)
    print(json.dumps({'type':'turn.completed','usage':usage}),flush=True)
if mode=='logger':
    (root/'child-ready').write_text(str(os.getpid()))
    while not (root/'finish').exists(): time.sleep(0.005)
    time.sleep(0.05)
    finish('cancelled')
    sys.exit(0)
if mode=='ignored-child':
    signal.signal(signal.SIGINT,signal.SIG_IGN)
    (root/'child-ready').write_text(str(os.getpid()))
    time.sleep(30)
    sys.exit(0)
def interrupted(signum,frame):
    (root/'signal').write_text('SIGINT')
    if mode=='amplifier':
        print('x'*10000,flush=True)
        time.sleep(30)
    elif mode=='child-logger':
        (root/'finish').touch()
    else:
        finish('cancelled',known=mode!='unknown-usage')
    sys.exit(0)
signal.signal(signal.SIGINT,signal.SIG_IGN if mode=='unresponsive' else interrupted)
if mode in ('child-logger','unresponsive'):
    child=subprocess.Popen([sys.executable,__file__,str(root),'logger' if mode=='child-logger' else 'ignored-child',module])
    (root/'child-pid').write_text(str(child.pid))
    while not (root/'child-ready').exists(): time.sleep(0.005)
print(json.dumps({'type':'thread.started','thread_id':'session'}),flush=True)
print(json.dumps({'type':'turn.started'}),flush=True)
record('PreModelRequest')
(root/'ready').touch()
if mode=='normal':
    finish()
elif mode=='normal-child-late':
    subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])
else:
    time.sleep(30)
'''


class ProcessCleanupTests(unittest.TestCase):
    def setUp(self):
        self.keep = os.environ.get("WBC_KEEP_TRIALS") == "1"
        self.temp = None if self.keep else tempfile.TemporaryDirectory(prefix="wbc-process-control-")
        self.base = Path(tempfile.mkdtemp(prefix="wbc-process-control-")) if self.keep else Path(self.temp.name)
        self.worker = self.base / "worker.py"
        self.worker.write_text(WORKER)

    def tearDown(self):
        if self.temp:
            self.temp.cleanup()
        else:
            print(f"Retained process-control evidence: {self.base}")

    def execute(self, mode, *, trigger="cancel", grace=0.3, deadline=None, limit=4 * 1024 * 1024, env=None):
        root = self.base / mode
        root.mkdir()
        cancel, failure = threading.Event(), []
        def ready():
            finish = time.monotonic() + 5
            while not (root / "ready").exists() and time.monotonic() < finish:
                time.sleep(0.005)
            if (root / "ready").exists():
                cancel.set()
            else:
                failure.append("Worker readiness was not observed")
        thread = threading.Thread(target=ready) if trigger == "cancel" else None
        if thread:
            thread.start()
        try:
            receipt = run([sys.executable, str(self.worker), str(root), mode, str(Path(review_receipts.__file__))],
                          root, env or dict(os.environ), root / "execution", timeout=0.6 if trigger == "timeout" else 5,
                          cancel=cancel, deadline=deadline, cancel_grace_seconds=grace, output_limit=limit)
        finally:
            if thread:
                thread.join(timeout=6)
        self.assertFalse(failure)
        self.assertTrue((root / "ready").exists())
        receipt.update(request_receipts=str(root / "receipts"), diagnostic_binding={
            "review_id": "control-review", "binding_hash": "control-binding", "model": "offline-worker"})
        save(root / "execution.json", receipt)
        return receipt

    def assert_stopped(self, pid):
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        self.assertTrue(not state or state.startswith("Z"), (pid, state))

    def test_cooperative_timeout_retains_post_but_rejects_late_result(self):
        receipt = self.execute("cooperative", trigger="timeout")
        self.assertEqual(receipt["status"], "timeout")
        self.assertEqual(receipt["exit_code"], 0)
        self.assertEqual(receipt["cleanup"]["signal"], "SIGINT")
        self.assertFalse(receipt["cleanup"]["forced_group_cleanup"])
        report, usage, issues = reviewer.parse_events(receipt)
        self.assertIsNone(report)
        self.assertEqual(usage["complete_total"], 150)
        self.assertIn("Late semantic result discarded after timeout", issues)
        self.assert_stopped(receipt["pid"])

    def test_cooperative_cancel_preserves_unknown_when_post_has_no_usage(self):
        receipt = self.execute("unknown-usage")
        self.assertEqual(receipt["status"], "cancelled")
        report, usage, _ = reviewer.parse_events(receipt)
        self.assertIsNone(report)
        self.assertEqual(usage["post_requests"], 1)
        self.assertIsNone(usage["complete_total"])
        state = self.base / "ledger"
        options = {"max_calls": 2, "token_budget": 1000, "reservation_tokens": 500}
        review_usage.reserve(state, options, "first", "binding")
        review_usage.settle(state, "first", usage, receipt["artifacts"])
        with self.assertRaisesRegex(Gap, "usage is unknown"):
            review_usage.reserve(state, options, "second", "binding")

    def test_receipt_child_can_finish_after_cooperative_leader_exits(self):
        receipt = self.execute("child-logger", grace=0.5)
        self.assertEqual(receipt["status"], "cancelled")
        self.assertEqual(receipt["exit_code"], 0)
        self.assertTrue((self.base / "child-logger/signal").exists())
        report, usage, _ = reviewer.parse_events(receipt)
        self.assertIsNone(report)
        self.assertEqual(usage["complete_total"], 150)
        self.assert_stopped(int((self.base / "child-logger/child-pid").read_text()))

    def test_unresponsive_group_is_forced_and_unrelated_process_is_untouched(self):
        unrelated = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
        try:
            receipt = self.execute("unresponsive", grace=0.2)
            self.assertEqual(receipt["status"], "cancelled")
            self.assertEqual(receipt["exit_code"], -9)
            self.assertTrue(receipt["cleanup"]["forced_group_cleanup"])
            self.assertTrue(receipt["cleanup"]["leader_reaped"])
            self.assertGreaterEqual(receipt["cleanup"]["grace_elapsed_seconds"], 0.18)
            self.assertLess(receipt["duration_seconds"], 3)
            self.assert_stopped(receipt["pid"])
            self.assert_stopped(int((self.base / "unresponsive/child-pid").read_text()))
            self.assertIsNone(unrelated.poll())
            self.assertIsNone(reviewer.parse_events(receipt)[1]["complete_total"])
        finally:
            unrelated.terminate()
            unrelated.wait(timeout=2)

    def test_outer_deadline_caps_grace(self):
        receipt = self.execute("unresponsive", grace=2, deadline=time.monotonic() + 0.5)
        self.assertEqual(receipt["status"], "cancelled")
        self.assertEqual(receipt["cleanup"]["cutoff"], "outer_deadline")
        self.assertLess(receipt["cleanup"]["effective_grace_seconds"], 0.5)
        self.assertLess(receipt["duration_seconds"], 2)
        self.assert_stopped(receipt["pid"])

    def test_expired_outer_deadline_leaves_no_cancellation_grace(self):
        receipt = self.execute("unresponsive", trigger="deadline", grace=2, deadline=time.monotonic() + 0.4)
        self.assertEqual(receipt["status"], "deadline")
        self.assertEqual(receipt["cleanup"]["effective_grace_seconds"], 0)
        self.assertTrue(receipt["cleanup"]["forced_group_cleanup"])
        self.assertLess(receipt["duration_seconds"], 1.5)
        self.assertIsNone(reviewer.parse_events(receipt)[0])

    def test_output_amplification_cuts_grace_without_replacing_cancel_reason(self):
        receipt = self.execute("amplifier", grace=2, limit=1024)
        self.assertEqual(receipt["status"], "cancelled")
        self.assertEqual(receipt["cleanup"]["cutoff"], "output_limit")
        self.assertTrue(receipt["output_limit_exceeded"])
        self.assertTrue(receipt["cleanup"]["forced_group_cleanup"])
        self.assertLess(receipt["cleanup"]["grace_elapsed_seconds"], 0.5)

    def test_normal_completion_does_not_send_interrupt(self):
        receipt = self.execute("normal", trigger="none")
        self.assertEqual(receipt["status"], "completed")
        self.assertIsNone(receipt["cleanup"]["signal"])
        self.assertFalse(receipt["cleanup"]["forced_group_cleanup"])
        report, usage, issues = reviewer.parse_events(receipt)
        self.assertEqual(report, {"rules": []})
        self.assertEqual(usage["complete_total"], 150)
        self.assertFalse(issues)

    def test_interrupt_during_normal_child_drain_cannot_become_success(self):
        import wbc.common as common
        original_cleanup, original_sleep = common._cleanup_process, time.sleep
        state = {"draining": False, "interrupted": False}
        def cleanup(*args, **kwargs):
            state["draining"] = True
            try:
                return original_cleanup(*args, **kwargs)
            finally:
                state["draining"] = False
        def sleep(seconds):
            if state["draining"] and not state["interrupted"]:
                state["interrupted"] = True
                raise KeyboardInterrupt
            return original_sleep(seconds)
        # A controlled controller interruption, with a real remaining child group.
        with patch("wbc.common._cleanup_process", side_effect=cleanup), patch("wbc.common.time.sleep", side_effect=sleep):
            receipt = self.execute("normal-child-late", trigger="none", grace=2)
        self.assertEqual(receipt["status"], "interrupted")
        self.assertEqual(receipt["cleanup"]["cutoff"], "interrupted")
        self.assertTrue(receipt["cleanup"]["forced_group_cleanup"])
        self.assertIsNone(reviewer.parse_events(receipt)[0])

    def test_normal_leader_does_not_extend_deadline_for_leftover_child(self):
        receipt = self.execute("normal-child-late", trigger="timeout", grace=2)
        self.assertEqual(receipt["exit_code"], 0)
        self.assertEqual(receipt["status"], "timeout")
        self.assertEqual(receipt["cleanup"]["cutoff"], "command_deadline")
        self.assertTrue(receipt["cleanup"]["forced_group_cleanup"])


if __name__ == "__main__":
    unittest.main()
