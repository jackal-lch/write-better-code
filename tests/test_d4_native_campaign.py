"""Native identity controls. No native host or model."""
import copy
import os
import unittest
import queue
import time
import hashlib
import tempfile
import json
from types import SimpleNamespace
from unittest.mock import patch
from wbc.common import inventory
from pathlib import Path
from d4_native_campaign import verify_native, NativeClient, verify_frozen_files, verify_setup, provider_command, verify_native_executable
from d4_trial_control import TrialControl


class NativeCampaignTests(unittest.TestCase):
    def test_effective_identity_must_match_before_dispatch(self):
        plan = {'model': 'gpt-6.1-sol', 'reasoning': 'medium', 'root': '/tmp/project', 'native_version': '0.167.2'}
        native = {'model': plan['model'], 'modelProvider': 'openai', 'reasoningEffort': 'medium',
                  'thread': {'id': 'thread', 'cwd': plan['root'], 'cliVersion': '0.167.2'}}
        verify_native(native, plan, 'thread')
        for field, value in (('reasoningEffort', 'low'), ('model', 'other'),
                             ('modelProvider', 'offline_probe')):
            with self.assertRaises(ValueError):
                verify_native(dict(native, **{field: value}), plan, 'thread')
        for field, value in (('id', 'other'), ('cwd', '/tmp/other'), ('cliVersion', '0.167.1')):
            changed = copy.deepcopy(native)
            changed['thread'][field] = value
            with self.assertRaises(ValueError):
                verify_native(changed, plan, 'thread')

    def test_delayed_start_response_keeps_deadline_and_terminal_event(self):
        client = object.__new__(NativeClient)
        client.sequence, client.events, client.messages = 0, [], queue.Queue()
        sent, retained = [], []
        client.send = sent.append
        usage = {'issues': [], 'stop_conditions': [], 'known_tokens': {'total_tokens': 0},
                 'usage_status': 'partial_or_not_started', 'complete_total': None}
        client.watchdog = TrialControl('thread', None, {'round_seconds': 1,
            'reservation_tokens': 1, 'total_tokens': 10}, time.monotonic() - 2,
            lambda: usage, client.send, retained.append, pending_turn=True)
        for message in (
            {'method': 'turn/started', 'params': {'threadId': 'thread', 'turn': {'id': 'turn'}}},
            {'method': 'turn/completed', 'params': {'threadId': 'thread', 'turn': {'id': 'turn', 'status': 'interrupted'}}},
            {'id': 'campaign-client-1', 'result': {'turn': {'id': 'turn'}}}):
            client.messages.put(message)
        result = client.call('turn/start', {'threadId': 'thread'})
        self.assertEqual(result['turn']['id'], 'turn')
        self.assertEqual([m['method'] for m in sent], ['turn/start', 'turn/interrupt'])
        self.assertEqual(sent[1]['params'], {'threadId': 'thread', 'turnId': 'turn'})
        self.assertEqual(len(retained), 1)
        self.assertEqual(client.watchdog.native_status, 'interrupted')
        self.assertFalse(client.watchdog.acknowledged)
        self.assertIsNone(client.watchdog.usage['complete_total'])

    def test_frozen_file_verification_rejects_changed_missing_and_symlink(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'controller.py'
            path.write_text('frozen')
            files = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()}
            verify_frozen_files(files)
            path.write_text('changed')
            with self.assertRaises(ValueError):
                verify_frozen_files(files)
            path.unlink()
            with self.assertRaises(OSError):
                verify_frozen_files(files)
            target = Path(folder) / 'target'
            target.write_text('frozen')
            path.symlink_to(target)
            with self.assertRaises(ValueError):
                verify_frozen_files(files)

    def test_setup_rejects_unlisted_source_and_configuration(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'lib.rs'
            source.write_text('pub fn value() {}')
            plan = {'root': str(root), 'language': 'rust', 'fixture_hashes': {},
                'fixture_inventory': inventory(root, 'rust'),
                'frozen_files': {str(source): hashlib.sha256(source.read_bytes()).hexdigest()},
                'installed_file_hashes': {'wbc/fixture': 'synthetic'},
                'active_installation': {'python': 'synthetic-interpreter'}}
            def run(argv, **kwargs):
                data = inventory(root, 'rust') if 'inventory' in argv[-1] else plan['installed_file_hashes']
                return SimpleNamespace(stdout=json.dumps(data))
            with patch('d4_native_campaign.subprocess.run', side_effect=run):
                verify_setup(plan)
                for name in ('extra.rs', '.wbc.json'):
                    added = root / name
                    added.write_text('unlisted')
                    with self.assertRaises(ValueError):
                        verify_setup(plan)
                    added.unlink()

    def test_qualification_provider_pins_retry_and_auth_without_credentials(self):
        executable = Path(__import__('sys').executable).resolve()
        command = provider_command('wbc_qualification', {'path': str(executable), 'sha256': hashlib.sha256(executable.read_bytes()).hexdigest()})
        self.assertIn('model_providers.wbc_qualification.request_max_retries=0', command)
        self.assertIn('model_providers.wbc_qualification.stream_max_retries=0', command)
        self.assertIn('model_providers.wbc_qualification.requires_openai_auth=true', command)
        self.assertIn('model_providers.wbc_qualification.supports_websockets=false', command)
        self.assertFalse(any('env_key' in item or 'bearer_token' in item for item in command))

    def test_path_shadow_cannot_replace_pinned_same_version_executable(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            pinned, shadow = base / 'pinned-codex', base / 'codex'
            for path, marker in ((pinned, base / 'pinned-ran'), (shadow, base / 'shadow-ran')):
                path.write_text('#!/bin/sh\nprintf "codex-cli 0.167.2\\n"\nprintf ran > "' + str(marker) + '"\n')
                path.chmod(0o755)
            identity = {'path': str(pinned), 'sha256': hashlib.sha256(pinned.read_bytes()).hexdigest()}
            evidence = base / 'evidence'
            evidence.mkdir()
            with patch.dict(os.environ, {'PATH': str(base) + os.pathsep + os.environ['PATH']}):
                client = NativeClient(evidence, identity, 'wbc_qualification')
                client.process.wait(timeout=5)
                self.assertEqual(client.process.args[0], str(pinned))
                self.assertIn('model_providers.wbc_qualification.request_max_retries=0', client.process.args)
                client.close()
            self.assertTrue((base / 'pinned-ran').exists())
            self.assertFalse((base / 'shadow-ran').exists())

    def test_missing_or_changed_native_bytes_fail_before_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'codex'
            path.write_text('#!/bin/sh\nexit 0\n')
            path.chmod(0o755)
            identity = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            for mutation in ('change', 'remove'):
                if mutation == 'change':
                    path.write_text('#!/bin/sh\nexit 1\n')
                else:
                    path.unlink()
                with patch('d4_native_campaign.subprocess.Popen') as launch:
                    with self.assertRaises(ValueError):
                        provider_command('wbc_qualification', identity)
                    launch.assert_not_called()
