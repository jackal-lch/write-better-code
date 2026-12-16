"""Project-scoped skill ownership and recovery. No paid calls or host launch."""
import json
import unittest
from importlib.resources import files
from unittest.mock import patch

import test_installation
from wbc.core import operate, state_location
from wbc.installation import publish


class ProjectSkillTests(unittest.TestCase):
    setUp = test_installation.InstallationTests.setUp
    tearDown = test_installation.InstallationTests.tearDown
    call = test_installation.InstallationTests.call
    protocol = test_installation.InstallationTests.protocol
    scope = test_installation.InstallationTests.scope

    @property
    def skill(self):
        return self.root / ".agents/skills/wbc/SKILL.md"

    def skill_record(self):
        return state_location(self.root, "go", self.state) / "skill-installation.json"

    def test_project_only_repeat_doctor_and_remove(self):
        other = self.base / "other"
        other.mkdir()
        (other / "go.mod").write_text("module other\n")
        with self.protocol(), self.scope():
            result = self.call()
            self.assertEqual(result["exit_code"], 0, result)
            self.assertEqual(result["agent_skill"]["scope"], "project")
            self.assertFalse((other / ".agents").exists())
            expected = files("wbc").joinpath("skills/wbc/SKILL.md")
            self.assertTrue(self.skill.read_bytes().startswith(expected.read_bytes()))
            guidance = " ".join(self.skill.read_text().split())
            self.assertIn("Do not ask for project reviewer settings, usage allowances, or balances", guidance)
            self.assertNotIn("configured allowance", guidance)
            binding = json.loads(self.skill.read_text().split("```json\n", 1)[1].split("\n```", 1)[0])
            self.assertEqual(binding, {"project": str(self.root), "language": "go", "state": str(self.state.resolve())})
            inode = self.skill.stat().st_ino
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.skill.stat().st_ino, inode)
            self.assertEqual(self.call("doctor")["exit_code"], 0)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
            self.assertFalse(self.skill.exists())
            self.assertEqual(list(self.skill.parent.glob('.wbc-install-*')), [])

    def test_existing_identical_skill_is_not_adopted(self):
        self.skill.parent.mkdir(parents=True)
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
        content = self.skill.read_bytes()
        with self.protocol(), self.scope():
            self.assertEqual(self.call('uninstall')["exit_code"], 0)
        self.skill.write_bytes(content)
        inode = self.skill.stat().st_ino
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
        self.assertEqual(self.skill.stat().st_ino, inode)

    def test_user_edit_replacement_and_lost_witness_are_preserved(self):
        for kind in ("edit", "replace", "witness"):
            with self.subTest(kind=kind), self.protocol(), self.scope():
                self.assertEqual(self.call()["exit_code"], 0)
                record = json.loads(self.skill_record().read_text())
                if kind == "edit":
                    self.skill.write_text("Owner changed this skill\n")
                elif kind == "replace":
                    replacement = self.skill.with_name('replacement')
                    replacement.write_bytes(self.skill.read_bytes())
                    replacement.chmod(0o600)
                    replacement.replace(self.skill)
                else:
                    (self.skill.parent / record['temporary']).unlink()
                before = self.skill.read_bytes()
                self.assertEqual(self.call("doctor")["exit_code"], 2)
                self.assertEqual(self.call("uninstall")["exit_code"], 2)
                self.assertEqual(self.skill.read_bytes(), before)
                self.skill.unlink()
                if kind == "edit":
                    # An in-place edit also changes its hard-link witness.
                    (self.skill.parent / record['temporary']).unlink()
                self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_symlink_ancestor_is_not_followed(self):
        target = self.base / "user-agent-config"
        target.mkdir()
        (self.root / '.agents').symlink_to(target, target_is_directory=True)
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 2)
        self.assertEqual(list(target.iterdir()), [])

    def test_skill_partial_publication_recovers_without_doctor_mutation(self):
        for stage in ("staged", "published"):
            with self.subTest(stage=stage), self.protocol(), self.scope():
                def interrupt(path, data, temporary):
                    if path == self.skill:
                        if stage == 'published':
                            publish(path, data, temporary)
                        else:
                            temporary.write_bytes(data)
                        raise KeyboardInterrupt
                    publish(path, data, temporary)
                with patch('wbc.installation.publish', side_effect=interrupt):
                    self.assertEqual(self.call()["exit_code"], 2)
                before = self.skill_record().read_bytes()
                self.assertEqual(self.call('doctor')["exit_code"], 2)
                self.assertEqual(self.skill_record().read_bytes(), before)
                self.assertEqual(self.call()["exit_code"], 0)
                self.assertEqual(self.call('uninstall')["exit_code"], 0)

    def test_cross_state_cannot_remove_owned_skill(self):
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            before = self.skill.read_bytes()
            other = self.base / 'other-state'
            self.assertEqual(operate('install', self.root, 'go', state=other)["exit_code"], 2)
            self.assertEqual(operate('uninstall', self.root, 'go', state=other)["exit_code"], 0)
            self.assertEqual(self.skill.read_bytes(), before)
            self.assertEqual(self.call('uninstall')["exit_code"], 0)

    def test_changed_packaged_skill_refreshes_without_uninstall(self):
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            before = self.skill.read_bytes()
            with patch('importlib.resources.files') as resources:
                resources.return_value.joinpath.return_value.read_bytes.return_value = b'new skill'
                journal = self.skill_record().read_bytes()
                doctor = self.call('doctor')
                self.assertEqual(doctor["exit_code"], 2)
                self.assertEqual(doctor["agent_skill"]["sync_status"], "update_available")
                self.assertEqual(self.skill.read_bytes(), before)
                self.assertEqual(self.skill_record().read_bytes(), journal)
                refreshed = self.call()
                self.assertEqual(refreshed["exit_code"], 0, refreshed)
                self.assertEqual(refreshed["agent_skill"]["sync_status"], "updated")
                self.assertTrue(self.skill.read_bytes().startswith(b'new skill'))
                inode = self.skill.stat().st_ino
                self.assertEqual(self.call()["agent_skill"]["sync_status"], "current")
                self.assertEqual(self.skill.stat().st_ino, inode)
                self.assertEqual(self.call('doctor')["exit_code"], 0)
                self.assertEqual(self.call('uninstall')["exit_code"], 0)

    def test_legacy_install_can_add_skill_without_touching_neighbor_skill(self):
        neighbor = self.skill.parent.parent / 'other/SKILL.md'
        neighbor.parent.mkdir(parents=True)
        neighbor.write_text('Another project skill')
        with self.protocol(), self.scope():
            with patch('wbc.installation.project_skill', return_value={}):
                self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.call('doctor')["exit_code"], 2)
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.call('uninstall')["exit_code"], 0)
        self.assertEqual(neighbor.read_text(), 'Another project skill')
