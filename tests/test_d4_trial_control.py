"""Watchdog decisions with injected transport. No native host or model."""
import unittest
import tempfile
from pathlib import Path
import copy
from d4_trial_control import TrialControl, retain_watchdog, admit_dispatch


class TrialControlTests(unittest.TestCase):
    def setup_control(self, **updates):
        usage = {'issues': [], 'stop_conditions': [], 'known_tokens': {'total_tokens': 0},
                 'usage_status': 'partial_or_not_started', 'complete_total': None, **updates}
        sent = []
        control = TrialControl('thread', 'turn', {'round_seconds': 10,
            'total_tokens': 100, 'reservation_tokens': 20}, 0, lambda: usage, sent.append)
        return control, sent

    def test_deadline_interrupts_once_with_exact_identity(self):
        control, sent = self.setup_control()
        control.tick(10)
        control.tick(11)
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0]['params'], {'threadId': 'thread', 'turnId': 'turn'})
        self.assertFalse(control.snapshot()['interrupt_acknowledged'])
        control.receive({'id': 'wbc-external-stop', 'method': 'item/tool/call'})
        self.assertFalse(control.snapshot()['interrupt_acknowledged'])
        control.receive({'id': 'wbc-external-stop', 'result': {}})
        self.assertTrue(control.snapshot()['interrupt_acknowledged'])
        self.assertIsNone(control.snapshot()['native_status'])

    def test_request_token_and_receipt_failures_stop(self):
        for update in ({'stop_conditions': ['Request bound reached']},
                       {'known_tokens': {'total_tokens': 81}}, {'issues': ['Missing Post receipt']}):
            with self.subTest(update=update):
                control, sent = self.setup_control(**update)
                self.assertTrue(control.tick(1)['later_paid_work_blocked'])
                self.assertEqual(len(sent), 1)

    def test_terminal_missing_usage_blocks_without_inventing_total(self):
        control, sent = self.setup_control()
        result = control.tick(1, native_status='interrupted')
        self.assertTrue(result['later_paid_work_blocked'])
        self.assertIsNone(result['usage']['complete_total'])
        self.assertEqual(sent, [])

    def test_complete_usage_and_native_completion_do_not_imply_policy_pass(self):
        control, sent = self.setup_control(usage_status='complete', complete_total=10)
        result = control.tick(1, native_status='completed')
        self.assertFalse(result['later_paid_work_blocked'])
        self.assertEqual(result['policy_acceptance'], 'not_assessed')
        self.assertEqual(sent, [])

    def test_retained_stops_and_unknown_usage_never_dispatch(self):
        baseline = {'later_paid_work_blocked': False, 'stop_reasons': [], 'usage': {
            'usage_status': 'complete', 'complete_total': 10, 'issues': [],
            'stop_conditions': [], 'in_flight': None, 'requests': [{'status': 'completed'}]}}
        variants = []
        for key, value in (('later_paid_work_blocked', True), ('stop_reasons', ['limit'])):
            row = copy.deepcopy(baseline); row[key] = value; variants.append(row)
        for key, value in (('complete_total', None), ('requests', [{'status': 'cancelled'}]),
                           ('issues', ['missing Post']), ('stop_conditions', ['bound'])):
            row = copy.deepcopy(baseline); row['usage'][key] = value; variants.append(row)
        with tempfile.TemporaryDirectory() as folder:
            calls = []
            for index, snapshot in enumerate(variants):
                path = Path(folder) / str(index)
                retain_watchdog(path, 'binding', snapshot)
                result = admit_dispatch(path, 'binding', {'admitted': True}, lambda: calls.append(1))
                self.assertFalse(result['admitted'])
            path = Path(folder) / 'clean'
            retain_watchdog(path, 'binding', baseline)
            self.assertFalse(admit_dispatch(path, 'stale', {'admitted': True}, lambda: calls.append(1))['admitted'])
            self.assertFalse(admit_dispatch(path, 'binding', {'admitted': False}, lambda: calls.append(1))['admitted'])
            self.assertEqual(calls, [])
            with self.assertRaises(FileExistsError):
                retain_watchdog(path, 'binding', baseline)
            self.assertTrue(admit_dispatch(path, 'binding', {'admitted': True}, lambda: calls.append(1))['admitted'])
            self.assertEqual(calls, [1])

    def test_clean_record_cannot_hide_later_complete_usage_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'watchdog.json'
            clean = {'later_paid_work_blocked': False, 'stop_reasons': [], 'usage': {
                'usage_status': 'complete', 'complete_total': 10, 'issues': [],
                'stop_conditions': [], 'in_flight': None, 'requests': [{'status': 'completed'}]}}
            retain_watchdog(path, 'binding', clean)
            stopped = copy.deepcopy(clean)
            stopped.update(later_paid_work_blocked=True, stop_reasons=['reservation'])
            retain_watchdog(path, 'binding', stopped)
            calls = []
            result = admit_dispatch(path, 'binding', {'admitted': True}, lambda: calls.append(1))
            self.assertFalse(result['admitted'])
            self.assertEqual(calls, [])
            path.with_name(path.name + '.stopped').write_text('partial retained stop')
            self.assertFalse(admit_dispatch(path, 'binding', {'admitted': True}, lambda: calls.append(1))['admitted'])
            self.assertEqual(calls, [])
