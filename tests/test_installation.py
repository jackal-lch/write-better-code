"""Ownership, interruption, readiness, and isolation controls for CLI setup."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from wbc.common import save
from wbc.core import load_policy, operate, state_location
from wbc.installation import publish, save_journal


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-install-test-")
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / "project"
        self.root.mkdir()
        (self.root / "go.mod").write_text("module example.test/setup\n\ngo 1.22\n")
        (self.root / "main.go").write_text("package setup\n")
        self.state = self.base / "state"
        self.config = self.root / ".wbc.json"

    def tearDown(self):
        self.temp.cleanup()

    def call(self, operation="install", **kw):
        return operate(operation, self.root, "go", state=self.state, **kw)

    def protocol(self):
        return patch("wbc.providers.go.identities", return_value={"go": {"available": True},
                     "environment": {"CGO_ENABLED": "1"}})

    def scope(self):
        return patch("wbc.providers.go.scope", return_value=({"selection": "protocol_fixture"}, []))

    def test_install_with_active_repository_environment(self):
        environment = self.root / ".venv-wbc"
        environment.mkdir()
        (environment / "python3").symlink_to(sys.executable)
        (environment / "tool-data").write_text("local tool data\n")
        (self.root / ".gitignore").write_text(".venv-wbc/\n")
        alias = self.base / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.protocol(), self.scope():
            self.assertIn("Unsupported symlink: .venv-wbc/python3", str(self.call()["gaps"]))
            with patch("wbc.common.sys.prefix", str(alias / environment.name)):
                self.config.write_text(json.dumps({"schema_version": 1, "inputs": [".venv-wbc/tool-data"]}))
                self.assertIn("Declared inputs must stay outside the WBC environment", str(self.call()["gaps"]))
                self.config.unlink()
                for operation in ("install", "doctor"):
                    result = self.call(operation)
                    self.assertEqual(result["exit_code"], 0, result["gaps"])
                (self.root / "source-link").symlink_to(self.root / "main.go")
                self.assertIn("Unsupported symlink: source-link", str(self.call("doctor")["gaps"]))
                (self.root / "source-link").unlink()
                (self.root / "env-link").symlink_to(".venv-wbc/tool-data")
                self.assertIn("Unsupported symlink: env-link", str(self.call("doctor")["gaps"]))
                (self.root / "env-link").unlink()
                (self.root / "node_modules/.bin").mkdir(parents=True)
                (self.root / "node_modules/typescript/bin").mkdir(parents=True)
                launcher = self.root / "node_modules/typescript/bin/tsc"
                launcher.write_text("#!/bin/sh\nexit 0\n")
                launcher.chmod(0o755)
                (self.root / "node_modules/.bin/tsc").symlink_to("../typescript/bin/tsc")
                self.assertEqual(self.call("doctor")["exit_code"], 0)

    def test_fresh_repeat_remove_repeat_preserves_neighbors_and_legacy(self):
        protected = [self.root / "AGENTS.md", self.root / ".wbg.json", self.root / ".wbr.json",
                     self.root / "hooks.json", self.base / "neighbor.json", self.base / "user-config"]
        for path in protected:
            path.write_bytes(b"unrelated content\r\n")
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            first = self.config.read_bytes()
            journal = state_location(self.root, "go", self.state) / "installation.json"
            record = journal.read_bytes()
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.config.read_bytes(), first)
            self.assertEqual(journal.read_bytes(), record)
            ready = self.call("doctor")
            self.assertEqual(ready["exit_code"], 0)
            self.assertEqual(ready["full_policy_acceptance"]["exit_code"], 2)
            self.assertEqual(ready["usage"]["status"], "not_applicable")
            self.assertEqual(ready["project_facts"]["status"], "not_verified")
            evidence = journal.parent / "review-usage.json"
            evidence.write_bytes(b"historical unknown ledger")
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
            self.assertFalse(self.config.exists())
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
            self.assertEqual(evidence.read_bytes(), b"historical unknown ledger")
            self.assertEqual(self.call("doctor")["exit_code"], 2)
        for path in protected:
            self.assertEqual(path.read_bytes(), b"unrelated content\r\n")

    def test_install_and_doctor_report_the_pack_from_policy_inspection(self):
        def select_pack(root, language, missing_policy=None):
            policy, pack = load_policy(root, language, missing_policy)
            return policy, {**pack, "version": "inspection-fixture"}

        with self.protocol(), self.scope(), patch("wbc.core.load_policy", side_effect=select_pack):
            for operation in ("install", "doctor"):
                with self.subTest(operation=operation):
                    result = self.call(operation)
                    self.assertEqual(result["exit_code"], 0, result["gaps"])
                    self.assertEqual(result["pack"], {"id": "write-better-go-baseline", "version": "inspection-fixture"})

    def test_go_profile_installs_and_reports_ready(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
                     "scope": {"resources": "internal/httpapi", "router": "router/routes.go"}}
        original = json.dumps({"schema_version": 2, "rulesets": [selection]}, indent=3).encode()
        self.config.write_bytes(original)
        with self.protocol(), self.scope():
            for operation in ("install", "doctor", "install"):
                result = self.call(operation)
                self.assertEqual(result["exit_code"], 0)
                self.assertEqual(result["installation"]["status"], "installed")
                self.assertEqual(result["readiness"]["tools_and_configuration"], "ready")
                self.assertEqual([g for g in result["gaps"] if "ruleset" in g], [])
                self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(self.call("uninstall")["exit_code"], 0)
        self.assertEqual(self.config.read_bytes(), original)

    def test_existing_configuration_is_never_rewritten(self):
        original = b'{ "schema_version": 1, "facts": {"workload": "declared"} }\n'
        self.config.write_bytes(original)
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
        self.assertEqual(self.config.read_bytes(), original)

    def test_new_language_templates_select_the_complete_baseline(self):
        for language, options, count in (
                ("go", {"tags": [], "test_timeout": "90s"}, 30),
                ("rust", {"offline": True, "features": [], "all_features": False,
                          "no_default_features": False, "members": []}, 21)):
            root = self.base / language
            root.mkdir()
            with self.subTest(language=language), patch(f"wbc.providers.{language}.identities",
                    return_value={"environment": {"CGO_ENABLED": "1"}}), patch(
                    f"wbc.providers.{language}.scope", return_value=({"selection": "fixture"}, [])):
                if language == "go":
                    (root / "go.mod").write_text("module example.test/defaults\n")
                else:
                    (root / "Cargo.toml").write_text('[package]\nname="defaults"\nversion="0.1.0"\n')
                result = operate("install", root, language, state=self.state)
                self.assertEqual(result["exit_code"], 0, result["gaps"])
                policy, pack = load_policy(root, language)
                self.assertEqual(len(pack["rules"]), count)
                self.assertEqual(policy["schema_version"], 2)
                self.assertEqual(policy["language"], language)
                self.assertEqual(policy[language], options)
                self.assertEqual(policy["timeout_seconds"], 120)
                for key in ("rulesets", "ruleset_exceptions", "checks", "environment_inputs", "contracts", "inputs"):
                    self.assertEqual(policy[key], [])
                self.assertEqual(policy["facts"], {})
                self.assertEqual(policy["exceptions"], {})
                self.assertNotIn("review", policy)
                self.assertEqual(result["usage"]["status"], "not_applicable")

    def test_pending_legacy_install_recovers_original_template(self):
        legacy = {"schema_version": 1, "language": "go"}
        original = (json.dumps(legacy, indent=2) + "\n").encode()
        with self.protocol(), self.scope():
            with patch("wbc.installation.initial_policy", return_value=legacy), patch(
                    "wbc.installation.publish", side_effect=KeyboardInterrupt):
                self.assertEqual(self.call()["exit_code"], 2)
            journal = state_location(self.root, "go", self.state) / "installation.json"
            record = json.loads(journal.read_text())
            del record["initial_policy"]
            save_journal(journal, record)
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.config.read_bytes(), original)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_install_revalidates_policy_before_committing_ownership(self):
        self.config.write_text('{"schema_version":1}')
        invalid = b'{"schema_version":true}'

        def edit_after_inspection(path, record):
            save_journal(path, record)
            if record["status"] == "pending":
                self.config.write_bytes(invalid)

        with self.protocol(), self.scope(), patch("wbc.installation.save_journal", side_effect=edit_after_inspection):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("schema_version must be an integer", result["gaps"][0]["reason"])
        journal = state_location(self.root, "go", self.state) / "installation.json"
        self.assertEqual(json.loads(journal.read_text())["status"], "pending")
        self.assertEqual(self.call("uninstall")["exit_code"], 0)
        self.assertEqual(self.config.read_bytes(), invalid)

    def test_changed_valid_policy_keeps_fresh_install_pending(self):
        self.config.write_text('{"schema_version":1}')
        changed = json.dumps({"schema_version": 1, "checks": [{"id": "missing", "phase": "full",
            "argv": ["wbc-absent-executable"], "rule_ids": ["DEP-01"]}]}).encode()

        def edit_after_inspection(path, record):
            save_journal(path, record)
            if path.name == "installation.json" and record["status"] == "pending":
                self.config.write_bytes(changed)

        with self.protocol(), self.scope(), patch("wbc.installation.save_journal", side_effect=edit_after_inspection):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("changed after readiness inspection", result["gaps"][0]["reason"])
        self.assertEqual(self.call("doctor")["exit_code"], 2)
        journal = state_location(self.root, "go", self.state) / "installation.json"
        self.assertEqual(json.loads(journal.read_text())["status"], "pending")
        self.assertEqual(self.call("uninstall")["exit_code"], 0)
        self.assertEqual(self.config.read_bytes(), changed)

    def test_pending_recovery_waits_for_readiness_before_commit(self):
        self.config.write_text('{"schema_version":1}')

        def stop_after_pending(path, record):
            save_journal(path, record)
            raise KeyboardInterrupt

        with self.protocol(), self.scope(), patch("wbc.installation.save_journal", side_effect=stop_after_pending):
            self.assertEqual(self.call()["exit_code"], 2)
        with patch("wbc.providers.go.identities", return_value={"go": {"available": False}}):
            result = self.call()
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("Unavailable readiness prerequisites", result["gaps"][0]["reason"])
        journal = state_location(self.root, "go", self.state) / "installation.json"
        self.assertEqual(json.loads(journal.read_text())["status"], "pending")
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
        self.assertEqual(json.loads(journal.read_text())["status"], "installed")

    def test_user_edit_is_preserved_until_explicit_resolution(self):
        with self.protocol(), self.scope():
            self.call()
            original = self.config.read_bytes()
            self.config.write_text('{"schema_version":1,"language":"go","facts":{"workload":"new"}}')
            edited = self.config.read_bytes()
            self.assertEqual(self.call()["exit_code"], 0)
            self.assertEqual(self.call("doctor")["exit_code"], 0)
            removed = self.call("uninstall")
            self.assertEqual(removed["exit_code"], 2)
            self.assertIn("User changed", str(removed["gaps"]))
            self.assertEqual(self.config.read_bytes(), edited)
            self.config.write_bytes(original)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_failed_publish_and_interrupted_commit_recover(self):
        for stage in ("before", "staged", "published"):
            with self.subTest(stage=stage), self.protocol(), self.scope():
                def fail(path, data, temporary):
                    if stage == "staged":
                        temporary.write_bytes(data)
                    if stage == "published":
                        publish(path, data, temporary)
                    raise KeyboardInterrupt
                with patch("wbc.installation.publish", side_effect=fail):
                    self.assertEqual(self.call()["exit_code"], 2)
                self.assertEqual(self.call()["exit_code"], 0)
                self.assertEqual(self.call("uninstall")["exit_code"], 0)
                self.assertEqual(list(self.root.glob(".wbc-install-*")), [])

    def test_failed_setup_uninstall_and_collision_preserve_content(self):
        with self.protocol(), self.scope():
            def fail(path, data, temporary):
                path.write_bytes(b"concurrent user content")
                raise OSError("simulated publication failure")
            with patch("wbc.installation.publish", side_effect=fail):
                self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.assertEqual(self.config.read_bytes(), b"concurrent user content")
            self.config.unlink()
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_other_state_wins_publication_with_identical_bytes_and_mode(self):
        other_state = self.base / "other-state"
        with self.protocol(), self.scope():
            def collide(path, data, temporary):
                # A has journaled creation. B publishes before A's exclusive link.
                with patch("wbc.installation.publish", publish):
                    winner = operate("install", self.root, "go", state=other_state)
                self.assertEqual(winner["exit_code"], 0, winner)
                publish(path, data, temporary)
            with patch("wbc.installation.publish", side_effect=collide):
                failed = self.call()
            self.assertEqual(failed["exit_code"], 2)
            winner_info = self.config.stat()
            winner_bytes = self.config.read_bytes()
            pending = json.loads((state_location(self.root, "go", self.state) / "installation.json").read_text())
            self.assertEqual(pending["sha256"], hashlib.sha256(winner_bytes).hexdigest())
            self.assertEqual(pending["mode"], winner_info.st_mode & 0o7777)
            # Neither recovery nor removal can adopt B's file, even though it matches.
            for operation in ("install", "doctor", "uninstall", "uninstall"):
                result = self.call(operation)
                self.assertEqual(result["exit_code"], 2, result)
                self.assertEqual(self.config.stat().st_ino, winner_info.st_ino)
                self.assertEqual(self.config.read_bytes(), winner_bytes)
            self.assertEqual(operate("doctor", self.root, "go", state=other_state)["exit_code"], 0)
            self.assertEqual(operate("uninstall", self.root, "go", state=other_state)["exit_code"], 0)
            self.assertFalse(self.config.exists())
            self.assertEqual(self.call("uninstall")["exit_code"], 0)
            self.assertEqual(list(self.root.glob(".wbc-install-*")), [])

    def test_other_state_wins_before_publication_existence_guard(self):
        other = self.base / "other-state"
        with self.protocol(), self.scope():
            def interleave(path, record):
                save_journal(path, record)
                if record["status"] == "pending":
                    with patch("wbc.installation.save_journal", save_journal):
                        winner = operate("install", self.root, "go", state=other)
                    self.assertEqual(winner["exit_code"], 0, winner)
            with patch("wbc.installation.save_journal", side_effect=interleave):
                result = self.call()
            self.assertEqual(result["exit_code"], 2, result)
            journal = state_location(self.root, "go", self.state) / "installation.json"
            self.assertEqual(json.loads(journal.read_text())["status"], "pending")
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.assertTrue(self.config.exists())
            self.assertEqual(operate("uninstall", self.root, "go", state=other)["exit_code"], 0)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_unstaged_pending_record_cannot_adopt_another_state(self):
        with self.protocol(), self.scope():
            with patch("wbc.installation.publish", side_effect=KeyboardInterrupt):
                self.assertEqual(self.call()["exit_code"], 2)
            other = self.base / "other-state"
            self.assertEqual(operate("install", self.root, "go", state=other)["exit_code"], 0)
            inode = self.config.stat().st_ino
            self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.assertEqual(self.config.stat().st_ino, inode)
            self.assertEqual(operate("uninstall", self.root, "go", state=other)["exit_code"], 0)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_same_content_replacement_does_not_inherit_ownership(self):
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            installed = self.config.stat()
            replacement = self.root / "replacement"
            replacement.write_bytes(self.config.read_bytes())
            replacement.chmod(installed.st_mode & 0o7777)
            replacement.replace(self.config)
            inode = self.config.stat().st_ino
            self.assertNotEqual(installed.st_ino, inode)
            for operation in ("uninstall", "install", "doctor"):
                result = self.call(operation)
                self.assertEqual(result["exit_code"], 2, result)
                self.assertIn("Publication identity", str(result["gaps"]))
                self.assertEqual(self.config.stat().st_ino, inode)
            self.config.unlink()
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_legacy_or_lost_witness_never_grants_deletion_rights(self):
        for status in ("pending", "installed"):
            with self.subTest(status=status), self.protocol(), self.scope():
                self.assertEqual(self.call()["exit_code"], 0)
                journal = state_location(self.root, "go", self.state) / "installation.json"
                record = json.loads(journal.read_text())
                record.pop("publication")
                record["status"] = status
                save(journal, record)
                (self.root / record["temporary"]).unlink()
                before = self.config.read_bytes()
                self.assertEqual(self.call("uninstall")["exit_code"], 2)
                self.assertEqual(self.call()["exit_code"], 2)
                self.assertEqual(self.config.read_bytes(), before)
                self.config.unlink()
                self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_crash_just_after_link_recovers_from_same_file_witness(self):
        with self.protocol(), self.scope():
            with patch("wbc.installation.sync_directory", side_effect=[None, KeyboardInterrupt]):
                self.assertEqual(self.call()["exit_code"], 2)
            journal = state_location(self.root, "go", self.state) / "installation.json"
            record = json.loads(journal.read_text())
            self.assertEqual(record["status"], "pending")
            self.assertNotIn("publication", record)
            self.assertTrue(os.path.samefile(self.config, self.root / record["temporary"]))
            self.assertEqual(self.call()["exit_code"], 0)
            record = json.loads(journal.read_text())
            self.assertEqual(record["publication"]["inode"], self.config.stat().st_ino)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_ephemeral_device_id_change_across_reboot_preserves_ownership(self):
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            location = state_location(self.root, "go", self.state)
            for name in ("installation.json", "skill-installation.json"):
                journal_path = location / name
                record = json.loads(journal_path.read_text())
                record["publication"]["device"] = record["publication"]["device"] + 1
                save(journal_path, record)
            # doctor must succeed read-only even when APFS/OS assigns a new st_dev after reboot
            doctor = self.call("doctor")
            self.assertEqual(doctor["exit_code"], 0, doctor)
            # install refreshes the stored device ID without error
            reinstall = self.call("install")
            self.assertEqual(reinstall["exit_code"], 0, reinstall)
            refreshed = json.loads((location / "installation.json").read_text())
            self.assertEqual(refreshed["publication"]["device"], self.config.stat().st_dev)
            self.assertEqual(refreshed["publication"]["inode"], self.config.stat().st_ino)
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_recorded_inode_mismatch_still_rejects_and_preserves_files(self):
        with self.protocol(), self.scope():
            self.assertEqual(self.call()["exit_code"], 0)
            journal_path = state_location(self.root, "go", self.state) / "installation.json"
            record = json.loads(journal_path.read_text())
            record["publication"]["inode"] = record["publication"]["inode"] + 1
            save(journal_path, record)
            before = self.config.read_bytes()
            for operation in ("doctor", "install", "uninstall"):
                result = self.call(operation)
                self.assertEqual(result["exit_code"], 2, result)
                self.assertIn("Recorded publication identity differs", str(result["gaps"]))
                self.assertEqual(self.config.read_bytes(), before)
            record["publication"] = {"inode": "bad", "device": 1}
            save(journal_path, record)
            bad = self.call("doctor")
            self.assertEqual(bad["exit_code"], 2, bad)
            self.assertIn("Invalid publication identity record", str(bad["gaps"]))

    def test_invalid_config_missing_tools_unsupported_scope(self):
        with self.protocol(), self.scope():
            self.config.write_text('{"schema_version":1,"unknown":"secret-value"}')
            result = self.call()
            self.assertEqual(result["exit_code"], 2)
            self.assertNotIn("secret-value", json.dumps(result))
            self.config.unlink()
            with patch("wbc.providers.go.identities", return_value={"go": {"available": False}}):
                result = self.call()
                self.assertEqual(result["exit_code"], 2)
                self.assertIn("go", str(result["gaps"]))
            self.assertFalse(self.config.exists())
            (self.root / "nested").mkdir()
            (self.root / "nested/go.mod").write_text("module nested\n")
            self.assertIn("Nested Go modules", str(self.call()["gaps"]))

    def test_disjoint_state_symlink_and_isolation(self):
        with self.protocol(), self.scope():
            self.assertEqual(operate("install", self.root, "go", state=self.root / "state")["exit_code"], 2)
            other = self.base / "other"
            other.mkdir()
            (other / "go.mod").write_text("module other\n")
            self.assertEqual(operate("install", other, "go", state=self.state)["exit_code"], 0)
            self.call()
            self.call("uninstall")
            self.assertTrue((other / ".wbc.json").exists())
            target = self.base / "target"
            target.write_text('{"schema_version":1}')
            self.config.symlink_to(target)
            self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(target.read_text(), '{"schema_version":1}')

    def test_abrupt_process_exit_keeps_a_recoverable_journal(self):
        for stage in ("before", "staged", "published"):
            code = r'''
import os, pathlib, sys
from wbc import installation
from wbc.core import load_policy, operate
root, state, stage = sys.argv[1:]
original = installation.publish
installation.inspect_scope = lambda root, language, location, missing_policy: (*load_policy(root, language, missing_policy), {})
def stopped(path, data, temporary):
    if stage == "staged":
        temporary.write_bytes(data)
    if stage == "published":
        original(path, data, temporary)
    os._exit(17)
installation.publish = stopped
operate("install", root, "go", state=state)
'''
            with self.subTest(stage=stage):
                child = subprocess.run([sys.executable, "-c", code, str(self.root), str(self.state), stage],
                                       capture_output=True, timeout=20)
                self.assertEqual(child.returncode, 17, child.stderr)
                with self.protocol(), self.scope():
                    self.assertEqual(self.call()["exit_code"], 0)
                self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_doctor_does_not_commit_or_clean_pending_setup(self):
        with self.protocol(), self.scope():
            def stopped(path, data, temporary):
                temporary.write_bytes(data)
                raise KeyboardInterrupt
            with patch("wbc.installation.publish", side_effect=stopped):
                self.call()
            temporary = next(self.root.glob(".wbc-install-*"))
            self.assertEqual(self.call("doctor")["exit_code"], 2)
            self.assertTrue(temporary.exists())
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_invalid_journal_does_not_authorize_deletion(self):
        with self.protocol(), self.scope():
            self.call()
            location = state_location(self.root, "go", self.state)
            record = json.loads((location / "installation.json").read_text())
            record["temporary"] = "../user-file"
            save(location / "installation.json", record)
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.assertTrue(self.config.exists())

    def test_mode_edit_and_broken_symlink_are_preserved(self):
        with self.protocol(), self.scope():
            self.call()
            self.config.chmod(0o644)
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.config.unlink()
            self.config.symlink_to(self.base / "missing")
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            self.assertTrue(self.config.is_symlink())

    def test_uninstall_after_interruption_does_not_need_language_tools(self):
        with self.protocol(), self.scope():
            with patch("wbc.installation.publish", side_effect=OSError("simulated disk failure")):
                self.assertEqual(self.call()["exit_code"], 2)
        with patch("wbc.installation.inspect_scope", side_effect=AssertionError("must not probe")):
            self.assertEqual(self.call("uninstall")["exit_code"], 0)

    def test_mixed_and_inherited_cargo_roots_are_explicitly_unsupported(self):
        (self.root / "Cargo.toml").write_text('[package]\nname="nested"\nversion="0.1.0"\n')
        with self.protocol(), self.scope():
            self.assertIn("mixed-language", str(self.call()["gaps"]))
        (self.root / "go.mod").unlink()
        (self.base / "Cargo.toml").write_text('[workspace]\nmembers=["project"]\n')
        with patch("wbc.providers.rust.identities", return_value={}):
            result = operate("install", self.root, "rust", state=self.state)
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("parent Cargo workspace", str(result["gaps"]))
        self.assertFalse(self.config.exists())

    def test_pending_temporary_user_change_is_preserved(self):
        with self.protocol(), self.scope():
            def fail(path, data, temporary):
                temporary.write_bytes(b"partial or user-modified content")
                raise OSError("disk failure")
            with patch("wbc.installation.publish", side_effect=fail):
                self.assertEqual(self.call()["exit_code"], 2)
            self.assertEqual(self.call("uninstall")["exit_code"], 2)
            remaining = next(self.root.glob(".wbc-install-*"))
            self.assertEqual(remaining.read_bytes(), b"partial or user-modified content")
            remaining.unlink()
            self.assertEqual(self.call("uninstall")["exit_code"], 0)


if __name__ == "__main__":
    unittest.main()
