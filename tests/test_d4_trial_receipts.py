"""Proposal-bound diagnostic controls. No model calls."""
import json
from pathlib import Path
import tempfile
import unittest
from d4_trial_receipts import collect
from wbc.review_receipts import digest


class TrialReceiptTests(unittest.TestCase):
    def test_bound_pair_retains_incomplete_cancelled_usage(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            root = base / "project"
            root.mkdir()
            plan = {'root': str(root), 'model': 'fixture', 'round_id': 'new-fixture',
                    'frozen_control_sha256': 'frozen-fixture', 'receipts_path': str(base / 'receipts')}
            ready = {'session_id': 'native-fixture', 'plan_sha256': digest(plan)}
            event = {'hook_event_name': 'PreModelRequest', 'cwd': str(root),
                     'model': 'fixture', 'session_id': 'native-fixture', 'turn_id': 'turn'}
            for field, value in (('session_id', 'other'), ('cwd', '/'), ('model', 'other'),
                                 ('hook_event_name', 'Stop')):
                with self.assertRaises(ValueError):
                    collect(dict(event, **{field: value}), plan, ready)
            self.assertFalse((base / 'receipts').exists())
            with self.assertRaises(ValueError):
                collect(event, plan, dict(ready, plan_sha256='wrong'))
            collect(event, plan, ready)
            collect(dict(event, hook_event_name='PostModelRequest', status='cancelled', token_usage=None), plan, ready)
            rows = [json.loads(p.read_text()) for p in sorted((base / 'receipts').glob('*.json'))]
            self.assertEqual(len(rows), 2)
            for row in rows:
                self.assertEqual(row['sha256'], digest(row['record']))
                self.assertEqual(row['record']['review_id'], plan['round_id'])
                self.assertEqual(row['record']['binding_hash'], plan['frozen_control_sha256'])
            self.assertIsNone(rows[-1]['record']['event']['token_usage'])
