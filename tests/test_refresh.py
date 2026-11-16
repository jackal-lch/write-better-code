"""Owned integration refresh, crash recovery, and user-content preservation."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_installation
from wbc.common import Gap
from wbc import installation as setup
from wbc.codex_installation import hook_configuration
from wbc.core import state_location


class RefreshRecoveryTests(unittest.TestCase):
    def fixture(self, base):
        path = base / 'owned'
        record_path = base / 'record.json'
        record = {'schema_version': 1, 'project': str(base), 'language': 'go',
                  'created': True, 'status': 'installed', 'mode': 0o600,
                  'temporary': '.wbc-install-old.tmp',
                  'sha256': hashlib.sha256(b'old').hexdigest()}
        setup.publish(path, b'old', base / record['temporary'])
        record['publication'] = setup.publication_identity(path, base, record)
        setup.save_journal(record_path, record)
        return path, record_path, record

    def test_interruptions_resume_or_uninstall_without_orphan_witnesses(self):
        for stage in ('journal', 'unlinked', 'staged', 'published', 'retired', 'commit'):
            for operation in ('install', 'uninstall'):
                with self.subTest(stage=stage, operation=operation), tempfile.TemporaryDirectory() as tmp:
                    base = Path(tmp)
                    path, journal, original = self.fixture(base)
                    save, publish, cleanup = setup.save_journal, setup.publish, setup.cleanup_temporary

                    def interrupted_save(destination, record):
                        if stage == 'commit' and 'replacement' not in record:
                            raise KeyboardInterrupt
                        save(destination, record)
                        if stage == 'journal':
                            raise KeyboardInterrupt

                    def interrupted_publish(target, data, witness):
                        if stage == 'unlinked':
                            raise KeyboardInterrupt
                        if stage == 'staged':
                            witness.write_bytes(data)
                            witness.chmod(0o600)
                            raise KeyboardInterrupt
                        publish(target, data, witness)
                        if stage == 'published':
                            raise KeyboardInterrupt

                    def interrupted_cleanup(parent, record):
                        cleanup(parent, record)
                        if stage == 'retired' and record['temporary'] == original['temporary']:
                            raise KeyboardInterrupt

                    with patch.object(setup, 'save_journal', side_effect=interrupted_save), patch.object(setup, 'publish', side_effect=interrupted_publish), patch.object(setup, 'cleanup_temporary', side_effect=interrupted_cleanup):
                        with self.assertRaises(KeyboardInterrupt):
                            setup.refresh_owned('install', path, b'new', journal, original)
                    pending = setup.journal(journal, base, 'go')
                    before = {p.name: p.read_bytes() for p in base.iterdir()}
                    with self.assertRaises(Gap):
                        setup.refresh_owned('doctor', path, b'new', journal, pending)
                    self.assertEqual(before, {p.name: p.read_bytes() for p in base.iterdir()})
                    record, status = setup.refresh_owned(operation, path, None if operation == 'uninstall' else b'new', journal, pending)
                    if operation == 'install':
                        self.assertEqual(status, 'updated')
                        self.assertEqual(path.read_bytes(), b'new')
                        setup.publication_identity(path, base, record)
                    else:
                        if path.exists():
                            setup.publication_identity(path, base, record)
                            path.unlink()
                        setup.cleanup_temporary(base, record)
                    self.assertEqual(len(list(base.glob('.wbc-install-*'))), 1 if operation == 'install' else 0)

    def test_changed_or_replaced_publications_are_not_refreshed(self):
        for kind in ('edit', 'replace', 'symlink', 'permissions', 'missing_witness'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                path, journal, record = self.fixture(base)
                if kind == 'edit':
                    path.write_bytes(b'user content')
                elif kind == 'replace':
                    other = base / 'other'
                    other.write_bytes(b'old')
                    other.chmod(0o600)
                    other.replace(path)
                elif kind == 'symlink':
                    path.unlink()
                    path.symlink_to(base / record['temporary'])
                elif kind == 'permissions':
                    path.chmod(0o644)
                else:
                    (base / record['temporary']).unlink()
                before = journal.read_bytes(), path.read_bytes(), path.lstat()
                for op in ('doctor', 'install'):
                    with self.assertRaises(Gap):
                        setup.refresh_owned(op, path, b'new', journal, record)
                self.assertEqual((journal.read_bytes(), path.read_bytes(), path.lstat().st_ino), (before[0], before[1], before[2].st_ino))

    def test_missing_target_does_not_adopt_a_replaced_previous_witness(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            path, journal, record = self.fixture(base)
            with patch.object(setup, 'publish', side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
                setup.refresh_owned('install', path, b'new', journal, record)
            self.assertFalse(path.exists())
            foreign = base / 'foreign'
            foreign.write_bytes(b'old')
            foreign.chmod(0o600)
            foreign.replace(base / record['temporary'])
            pending = setup.journal(journal, base, 'go')
            for operation in ('install', 'uninstall'):
                with self.assertRaises(Gap):
                    setup.refresh_owned(operation, path, b'new', journal, pending)
                self.assertFalse(path.exists())
                self.assertEqual((base / record['temporary']).read_bytes(), b'old')

    def test_collision_during_publication_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            path, journal, record = self.fixture(base)
            publish = setup.publish

            def collide(target, data, witness):
                target.write_bytes(b'foreign content')
                publish(target, data, witness)

            with patch.object(setup, 'publish', side_effect=collide), self.assertRaises(FileExistsError):
                setup.refresh_owned('install', path, b'new', journal, record)
            for operation in ('install', 'uninstall', 'doctor'):
                with self.assertRaises(Gap):
                    setup.refresh_owned(operation, path, b'new', journal, setup.journal(journal, base, 'go'))
            self.assertEqual(path.read_bytes(), b'foreign content')
            self.assertEqual((base / record['temporary']).read_bytes(), b'old')

    def test_partial_stage_and_changed_retired_witness_need_resolution(self):
        for changed in ('stage', 'old_permissions', 'old_replacement'):
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                path, journal, record = self.fixture(base)
                publish = setup.publish

                def interrupt(target, data, witness):
                    if changed == 'stage':
                        witness.write_bytes(b'partial')
                        witness.chmod(0o600)
                    else:
                        publish(target, data, witness)
                        if changed == 'old_permissions':
                            (base / record['temporary']).chmod(0o644)
                        else:
                            foreign = base / 'foreign'
                            foreign.write_bytes(b'old')
                            foreign.chmod(0o600)
                            foreign.replace(base / record['temporary'])
                    raise KeyboardInterrupt

                with patch.object(setup, 'publish', side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
                    setup.refresh_owned('install', path, b'new', journal, record)
                pending = setup.journal(journal, base, 'go')
                before = {p.name: p.read_bytes() for p in base.iterdir()}
                with self.assertRaises(Gap):
                    setup.refresh_owned('install', path, b'new', journal, pending)
                self.assertEqual(before, {p.name: p.read_bytes() for p in base.iterdir()})


class RepoRefreshTests(unittest.TestCase):
    setUp = test_installation.InstallationTests.setUp
    tearDown = test_installation.InstallationTests.tearDown
    call = test_installation.InstallationTests.call
    protocol = test_installation.InstallationTests.protocol
    scope = test_installation.InstallationTests.scope

    def test_plain_install_refreshes_existing_skill_and_hooks_preserving_policy_and_state(self):
        with self.protocol(), self.scope(), patch('wbc.codex_installation.native_interface', return_value={'version': 'fixture'}):
            self.assertEqual(self.call(host='codex')['exit_code'], 0)
            skill = self.root / '.agents/skills/wbc/SKILL.md'
            hooks = self.root / '.codex/hooks.json'
            location = state_location(self.root, 'go', self.state)
            self.config.write_text('{"schema_version":1,"facts":{"workload":"user policy"}}\n')
            usage = location / 'review-usage.json'
            usage.write_text('retain unknown usage')
            trust = self.root / '.codex/config.toml'
            trust.write_text('# user host configuration\n')
            protected = {p: p.read_bytes() for p in (self.config, usage, trust)}
            original = hook_configuration(self.root, 'go', self.state)
            original['description'] = 'Changed packaged hook template'
            with patch('wbc.codex_installation.hook_configuration', return_value=original), patch('importlib.resources.files') as resource:
                resource.return_value.joinpath.return_value.read_bytes.return_value = b'Updated packaged skill'
                snapshot = {p: p.read_bytes() for p in (skill, hooks, location/'skill-installation.json', location/'codex-installation.json')}
                doctor = self.call('doctor')
                self.assertEqual(doctor['exit_code'], 2, doctor)
                self.assertEqual(doctor['agent_skill']['sync_status'], 'update_available')
                self.assertEqual(doctor['host']['sync_status'], 'update_available')
                self.assertEqual(snapshot, {p: p.read_bytes() for p in snapshot})
                result = self.call()
                self.assertEqual(result['exit_code'], 0, result)
                self.assertEqual(result['host']['sync_status'], 'updated')
                self.assertEqual(result['agent_skill']['sync_status'], 'updated')
                self.assertIn('/hooks', result['host']['trust'])
                self.assertTrue(skill.read_bytes().startswith(b'Updated packaged skill'))
                self.assertEqual(json.loads(hooks.read_text()), original)
                identities = (skill.stat().st_ino, hooks.stat().st_ino)
                self.assertEqual(self.call()['exit_code'], 0)
                self.assertEqual(self.call('doctor')['exit_code'], 0)
                self.assertEqual(identities, (skill.stat().st_ino, hooks.stat().st_ino))
                self.assertEqual(protected, {p: p.read_bytes() for p in protected})

    def test_edited_hooks_stay_a_conflict_even_when_template_changes(self):
        with self.protocol(), self.scope(), patch('wbc.codex_installation.native_interface', return_value={'version': 'fixture'}):
            self.assertEqual(self.call(host='codex')['exit_code'], 0)
            hooks = self.root / '.codex/hooks.json'
            hooks.write_text('user hooks')
            with patch('wbc.codex_installation.hook_configuration', return_value={'hooks': {}}):
                self.assertEqual(self.call()['exit_code'], 2)
                self.assertEqual(self.call('doctor')['exit_code'], 2)
            self.assertEqual(hooks.read_text(), 'user hooks')
