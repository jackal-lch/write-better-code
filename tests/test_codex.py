"""Offline native protocol controls. These do not prove activation or receipt."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import evaluated_profile as layout
from wbc import codex
from wbc.common import Gap, digest, read, save
from wbc.core import operate, state_location
from wbc.installation import publish


class CodexFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="wbc-codex-protocol-")
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / "project"
        self.root.mkdir()
        (self.root / "go.mod").write_text("module example.test/native\n\ngo 1.22\n")
        (self.root / "main.go").write_text("package native\n")
        self.state = self.base / "state"
        self.calls = []
        self.status = "pass"
        self.patches = [patch("wbc.providers.go.identities", return_value={"go": {"available": True}, "environment": {"CGO_ENABLED": "1"}}),
                        patch("wbc.codex_installation.native_interface", return_value={"version": "protocol fixture; not native qualification"}),
                        patch("wbc.providers.go.scope", return_value=({"selection": "protocol_fixture"}, [])),
                        patch("wbc.providers.go.execute", side_effect=self.execute)]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.tmp.cleanup()

    def execute(self, action, *args):
        self.calls.append(action)
        return {"status": self.status, "reason": "Protocol fixture only"}

    def event(self, name, turn="a", **kw):
        payload = {"hook_event_name": name, "cwd": str(self.root), "session_id": "session",
                   "turn_id": turn, "source": "startup", "stop_hook_active": False, "prompt": "Protocol turn", **kw}
        return codex.handle(payload, self.root, "go", self.state)

    def begin(self):
        self.event("SessionStart")
        self.event("UserPromptSubmit", prompt="Edit the project")

    def edit(self, text="package native\n// changed\n"):
        (self.root / "main.go").write_text(text)

    def value(self, output):
        return json.loads(output["hookSpecificOutput"]["additionalContext"])

class CodexProtocolTests(CodexFixture):
    def test_stop_uses_qualified_findings_and_keeps_gaps_and_exclusions(self):
        policy = {"schema_version": 2, "rulesets": [layout.SELECTION]}
        save(self.root / ".wbc.json", policy)
        with layout.registered(layout.profile()):
            self.begin()
            for case in ("missing", "mixed", "excluded"):
                if case != "missing":
                    self.event("UserPromptSubmit", turn=case)
                turn = "a" if case == "missing" else case
                layout.roles(self.root, "entry" if case == "missing" else "wrong",
                             "routes" if case == "excluded" else None)
                if case == "excluded":
                    policy["ruleset_exceptions"] = [{**layout.ENTRY._asdict(), "reason": "Accepted fixture entry"}]
                    save(self.root / ".wbc.json", policy)
                stop = self.event("Stop", turn=turn)
                if case == "mixed":
                    self.assertEqual(stop["decision"], "block")
                    path = stop["reason"].split("Read the full delivery record: ")[-1]
                    current = read(path)["payload"]["current"]
                    finding, = current["findings"]
                    self.assertEqual(finding["pack_id"], layout.PACK)
                    self.assertEqual(finding["rule_ids"], [layout.ENTRY.rule_id])
                    self.assertIn(layout.ROUTES.rule_id, stop["reason"])
                else:
                    self.assertNotIn("decision", stop)
                    message = json.loads(stop["systemMessage"])
                    current = message["current"]
                    self.assertEqual(read(message["delivery_record"])["payload"]["current"], current)
                    self.assertFalse(current["findings"])
                self.assertTrue(Path(current["evidence_path"], "result.json").is_file())
                self.assertEqual(current["full_policy_acceptance"]["exit_code"], 1 if case == "mixed" else 2)
                first, second = current["optional_duties"]
                if case == "excluded":
                    self.assertEqual((first["status"], first["reason"], first["observation"]["status"]),
                                     ("excluded", "Accepted fixture entry", "violation"))
                    self.assertEqual(second["status"], "pass")
                else:
                    gap, = (g for g in current["gaps"] if g.get("check_id") == layout.CHECK_ID)
                    self.assertEqual({k: gap[k] for k in layout.ROUTES.origin()}, layout.ROUTES.origin())
                    self.assertEqual(gap["rule_ids"], [layout.ROUTES.rule_id])

    def test_guidance_keeps_exact_rules_and_policy_with_full_record_provenance(self):
        save(self.root / ".wbc.json", {"schema_version": 1, "facts": {"workload": "fixture"},
             "contracts": ["main.go"], "exceptions": {
                 "ARC-01": {"scope": ".", "reason": "Explicit fixture exception", "exclude": True}}})
        for language, count in (("go", 30), ("rust", 21)):
            with self.subTest(language=language):
                # Exercise both complete packs without a paid reviewer or native host.
                from wbc.core import obligations, read_pack
                pack = read_pack(language)
                config = {"facts": {"workload": "fixture"}, "contracts": ["main.go"],
                          "exceptions": {"ARC-01": {"scope": ".", "reason": "Fixture", "exclude": True}}}
                rules = obligations(pack, config)
                result = {"obligations": rules, "configuration": config, "pack": pack["id"],
                          "binding": {"source": {"file": {"sha256": "raw-provenance"}}}}
                delivered = codex.context_value({"guidance": result})["guidance"]
                self.assertEqual(len(delivered["obligations"]), count)
                self.assertEqual(delivered["obligations"], rules)
                self.assertEqual(delivered["configuration"], config)
                self.assertEqual(delivered["binding_hash"], digest(result["binding"]))
                self.assertIn("binding", result)
                self.assertNotIn("binding", delivered)
        output = self.value(self.event("SessionStart"))
        raw = read(output["delivery_record"])["payload"]["guidance"]
        self.assertEqual(output["guidance"]["obligations"], raw["obligations"])
        self.assertEqual(output["guidance"]["configuration"], raw["configuration"])
        self.assertEqual(output["guidance"]["binding_hash"], digest(raw["binding"]))

    def test_prompt_status_keeps_gaps_usage_findings_and_binding_reference(self):
        self.begin()
        self.edit()
        self.status = "violation"
        self.event("PostToolUse")
        output = self.value(self.event("UserPromptSubmit", turn="next", prompt="Inspect current evidence"))
        raw = read(output["delivery_record"])["payload"]["current"]
        for field in ("findings", "gaps", "usage", "full_policy_acceptance", "freshness", "exit_code"):
            self.assertEqual(output["current"][field], raw[field])
        self.assertTrue(output["current"]["findings"])
        self.assertTrue(output["current"]["gaps"])
        self.assertEqual(output["current"]["binding_hash"], digest(raw["binding"]))
        self.assertNotIn("binding", output["current"])
        self.assertNotIn("obligations", output["current"])
        self.assertIn("obligations", raw)
        partial = {**raw, "usage": {"status": "partial", "complete_total": None},
                   "review_issues": ["Prior usage is unknown"]}
        compact = codex.context_value({"current": partial})["current"]
        self.assertEqual(compact["usage"], partial["usage"])
        self.assertEqual(compact["review_issues"], partial["review_issues"])

    def test_start_resume_compact_payload_has_all_rules_no_checks(self):
        for source in ("startup", "resume", "clear", "fork", "compact"):
            output = self.event("SessionStart", source=source)
            value = self.value(output)
            self.assertEqual(len(value["guidance"]["obligations"]), 30)
            self.assertIn("After every coding iteration", value["feedback_instructions"])
            self.assertIn("Never ask for a token budget or a reviewer setup", value["feedback_instructions"])
            self.assertEqual(value["delivery"]["model_receipt"], "not_observed")
            self.assertIn("not qualified", value["lifecycle_limit"])
        self.assertEqual(self.calls, [])

    def test_unchanged_discussion_and_read_tools_never_check_or_review(self):
        self.begin()
        with patch("wbc.review.review", side_effect=AssertionError("Paid work forbidden")):
            self.assertEqual(self.event("PostToolUse", tool_name="Bash"), {})
            output = self.event("Stop")
            self.assertNotIn("decision", output)
            self.event("UserPromptSubmit", turn="b", prompt="Discuss the code")
            self.event("Stop", turn="b")
        self.assertEqual(self.calls, [])

    def test_shell_untracked_deleted_and_config_changes_use_actual_inventory(self):
        self.begin()
        for name, content in (("untracked.txt", "shell write"), (".wbc.json", '{"schema_version":1}')):
            (self.root / name).write_text(content)
            output = self.event("PostToolUse", tool_name="unrelated_hint", tool_input={"path": "wrong"})
            self.assertEqual(self.value(output)["automatic_checks"], "early")
        (self.root / "untracked.txt").unlink()
        self.event("PostToolUse")
        self.assertEqual(self.calls, ["format", "vet"] * 3)
        self.event("Stop")
        self.assertEqual(self.calls[-5:], ["format", "vet", "tests", "race", "audit"])

    def test_binding_coalescing_and_duplicate_stop_do_not_repeat_checks(self):
        self.begin()
        self.edit()
        self.event("PostToolUse", tool_use_id="same")
        self.event("PostToolUse", tool_use_id="same")
        self.assertEqual(len(self.calls), 2)
        self.event("Stop")
        self.event("Stop")
        self.assertEqual(len(self.calls), 7)

    def test_temporary_multifile_breakage_is_feedback_not_write_blocking(self):
        self.begin()
        self.status = "violation"
        self.edit()
        output = self.event("PostToolUse")
        self.assertNotIn("decision", output)
        self.assertEqual(self.value(output)["current"]["exit_code"], 1)
        self.status = "pass"
        (self.root / "second.go").write_text("package native\n")
        output = self.event("PostToolUse")
        self.assertEqual(self.value(output)["current"]["exit_code"], 0)
        self.assertNotIn("decision", self.event("Stop"))

    def test_same_agent_protocol_repair_gets_fresh_full_evidence(self):
        self.begin()
        self.edit()
        self.status = "violation"
        self.event("PostToolUse")
        output = self.event("Stop")
        self.assertEqual(output["decision"], "block")
        self.assertIn("Current supported findings", output["reason"])
        self.event("UserPromptSubmit", turn="repair", prompt=output["reason"])
        self.status = "pass"
        self.edit("package native\n// repaired\n")
        self.event("PostToolUse", turn="repair")
        self.assertNotIn("decision", self.event("Stop", turn="repair", stop_hook_active=True))
        result = operate("status", self.root, "go", state=self.state)
        self.assertEqual(result["checks"][-1]["status"], "pass")
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)

    def test_two_continuations_across_new_turn_ids_and_duplicate_prompts(self):
        self.begin()
        self.status = "violation"
        for number, turn in enumerate(("a", "b", "c")):
            self.edit("package native\n// attempt " + str(number))
            self.event("PostToolUse", turn=turn)
            output = self.event("Stop", turn=turn, stop_hook_active=number > 0)
            if number < 2:
                self.assertEqual(output["decision"], "block")
                next_turn = ("b", "c")[number]
                for _ in range(2):
                    self.event("UserPromptSubmit", turn=next_turn, prompt=output["reason"])
            else:
                self.assertNotIn("decision", output)
        self.assertEqual(len(self.calls), 21)

    def test_two_continuations_with_one_native_turn_id(self):
        self.begin()
        self.status = "violation"
        for number in range(4):
            self.edit("package native\n// same-turn attempt " + str(number))
            self.event("PostToolUse")
            output = self.event("Stop", stop_hook_active=number > 0)
            self.assertEqual(output.get("decision"), "block" if number < 2 else None)
            # A repeated Stop must neither offer another repair nor reset the cap.
            self.assertNotIn("decision", self.event("Stop", stop_hook_active=True))
        result = operate("status", self.root, "go", state=self.state)
        self.assertEqual(result["exit_code"], 1)
        self.assertTrue(result["findings"])
        self.assertEqual(result["full_policy_acceptance"]["exit_code"], 1)

    def test_no_acknowledgment_loop_for_unknown_or_unchanged_finding(self):
        self.begin()
        self.edit()
        self.status = "unknown"
        self.event("PostToolUse")
        output = self.event("Stop")
        self.assertNotIn("decision", output)
        self.assertIn('"exit_code": 2', output["systemMessage"])
        self.assertIn("Protocol fixture only", output["systemMessage"])
        self.assertNotIn("decision", self.event("Stop"))

    def test_oversize_stop_gap_keeps_verdict_and_full_record(self):
        self.begin()
        self.edit()
        result = codex.incomplete("Missing evidence " * 1000)
        with patch.object(codex, "checked", return_value=result):
            output = self.event("Stop")
        self.assertNotIn("decision", output)
        preview = json.loads(output["systemMessage"])
        self.assertEqual(preview["full_policy_acceptance"], result["full_policy_acceptance"])
        full = read(preview["delivery_record"])["payload"]["current"]
        self.assertEqual(full["gaps"], result["gaps"])

    def test_unknown_native_continuation_cannot_reset_own_allowance(self):
        self.begin()
        self.edit()
        self.status = "violation"
        self.event("PostToolUse")
        self.assertNotIn("decision", self.event("Stop", stop_hook_active=True))

    def test_repeated_issued_prompt_with_new_ids_does_not_create_new_allowance(self):
        self.begin()
        self.status = "violation"
        self.edit()
        first = self.event("Stop")["reason"]
        for index in (1, 2):
            turn = "duplicate-" + str(index)
            self.event("UserPromptSubmit", turn=turn, prompt=first)
            self.edit("package native\n// changed " + str(index))
            output = self.event("Stop", turn=turn, stop_hook_active=True)
            self.assertEqual(output.get("decision"), "block" if index == 1 else None)

    def test_stale_results_suppress_findings(self):
        self.begin()
        self.edit()
        original = self.execute
        def mutate(action, *args):
            self.edit("package native\n// late " + action)
            return original(action, *args)
        with patch("wbc.providers.go.execute", side_effect=mutate):
            output = self.event("PostToolUse")
        result = self.value(output)["current"]
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["findings"], [])

    def test_interrupt_tombstone_cancels_owned_check_and_suppresses_late_output(self):
        self.begin()
        self.edit()
        def slow(action, *args):
            self.event("Interrupt")
            time.sleep(0.15)
            return {"status": "violation", "reason": "late fixture"}
        with patch("wbc.providers.go.execute", side_effect=slow):
            output = self.event("PostToolUse")
        self.assertEqual(self.value(output)["current"]["findings"], [])
        self.assertNotIn("decision", self.event("Stop"))

    def test_missing_lifecycle_and_neighbor_are_explicitly_unsupported(self):
        with self.assertRaisesRegex(Gap, "cwd is outside"):
            self.event("SessionStart", cwd=str(self.base))
        nested = self.root / "nested"
        nested.mkdir()
        (nested / "go.mod").write_text("module nested")
        with self.assertRaisesRegex(Gap, "Nested"):
            self.event("SessionStart", cwd=str(nested))
        with self.assertRaisesRegex(Gap, "Subagent"):
            self.event("PostToolUse", agent_id="child")
        self.event("UserPromptSubmit", turn="active")
        self.assertNotIn("decision", self.event("Stop", turn="late"))

    def test_context_cap_keeps_full_record_and_explicit_read_instruction(self):
        with patch.object(codex, "CONTEXT_LIMIT", 1):
            output = self.event("SessionStart")
        value = self.value(output)
        self.assertEqual(value["result"]["exit_code"], 2)
        self.assertEqual(len(read(value["delivery_record"])["payload"]["guidance"]["obligations"]), 30)

    def test_status_exposes_native_incomplete_reason_and_rejects_stale_observation(self):
        self.begin()
        self.edit()
        self.status = "unknown"
        self.event("PostToolUse")
        self.event("Stop")
        result = operate("status", self.root, "go", state=self.state)
        self.assertEqual(result["native_integration"]["exit_code"], 2)
        self.assertIn("Protocol fixture", str(result["native_integration"]["gaps"]))
        self.edit("package native\n// later")
        stale = operate("status", self.root, "go", state=self.state)
        self.assertEqual(stale["native_integration"]["findings"], [])
        self.assertIn("stale", str(stale["native_integration"]["gaps"]))

    def test_corrupt_allowance_is_not_reinitialized(self):
        self.begin()
        path = state_location(self.root, "go", self.state) / "codex/sessions" / digest("session") / "state.json"
        record = read(path)
        record["chains"][digest("a")]["count"] = -1
        save(path, record)
        with self.assertRaisesRegex(Gap, "allowance"):
            self.event("Stop")

    def test_new_turn_suppresses_inflight_output_before_waiting_for_work_lock(self):
        self.begin()
        self.edit()
        pending = []
        def supersede(action, *args):
            worker = threading.Thread(target=lambda: self.event("UserPromptSubmit", turn="new", prompt="New work"))
            worker.start()
            pending.append(worker)
            time.sleep(0.15)
            return {"status": "violation", "reason": "late result"}
        with patch("wbc.providers.go.execute", side_effect=supersede):
            output = self.event("PostToolUse")
        for worker in pending:
            worker.join(timeout=3)
            self.assertFalse(worker.is_alive())
        self.assertEqual(self.value(output)["current"]["findings"], [])
        self.assertNotIn("decision", self.event("Stop"))

    def test_interrupt_cleans_real_owned_checker_group_and_keeps_unrelated_process(self):
        ready = self.base / "ready.json"
        runner = r'''
import json,pathlib,sys
from wbc import codex
from wbc.common import run
from wbc.providers import go
root,state,ready=map(pathlib.Path,sys.argv[1:])
go.identities=lambda *a: {"go":{"available":True},"environment":{"CGO_ENABLED":"1"}}
go.scope=lambda *a: ({"selection":"protocol_fixture"},[])
def event(name):
 return codex.handle({"hook_event_name":name,"cwd":str(root),"session_id":"session","turn_id":"a","source":"startup","prompt":"edit"},root,"go",state)
event("SessionStart");event("UserPromptSubmit")
(root/"main.go").write_text("package native\n// changed")
def execute(action,work,files,env,tools,options,folder,timeout):
 code="import json,os,pathlib,subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); pathlib.Path(sys.argv[1]).write_text(json.dumps([os.getpid(),p.pid])); time.sleep(30)"
 receipt=run([sys.executable,"-c",code,str(ready)],work,env,folder,30)
 return {"status":"unknown","reason":"Interrupted fixture","receipt":receipt}
go.execute=execute
print(json.dumps(event("PostToolUse")))
'''
        sentinel = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        process = subprocess.Popen([sys.executable, "-c", runner, str(self.root), str(self.state), str(ready)],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 8
            while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue(ready.exists(), "Owned checker did not start")
            self.event("Interrupt")
            stdout, stderr = process.communicate(timeout=6)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertEqual(self.value(json.loads(stdout))["current"]["findings"], [])
            self.assertIsNone(sentinel.poll())
            for pid in read(ready):
                status = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
                self.assertTrue(not status or status.startswith("Z"), (pid, status))
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
            sentinel.terminate()
            sentinel.wait(timeout=3)


class CodexInstallationTests(CodexFixture):
    def install(self, operation="install", **kwargs):
        return operate(operation, self.root, "go", state=self.state, host="codex", **kwargs)

    def test_additive_repeat_remove_keeps_other_configuration_and_ledgers(self):
        directory = self.root / ".codex"
        directory.mkdir()
        (directory / "config.toml").write_text("# user config\n")
        (self.root / "AGENTS.md").write_text("User instructions\n")
        result = self.install()
        self.assertEqual(result["exit_code"], 0, result)
        hooks = (directory / "hooks.json").read_bytes()
        witness = next(directory.glob(".wbc-install-*"))
        self.assertTrue(witness.samefile(directory / "hooks.json"))
        self.assertEqual(self.install()["exit_code"], 0)
        self.assertEqual((directory / "hooks.json").read_bytes(), hooks)
        self.assertEqual(self.install("doctor")["host"]["qualification"], "not_qualified")
        status = operate("status", self.root, "go", state=self.state)
        self.assertIn("No native hook observation", str(status["native_integration"]["gaps"]))
        self.assertEqual(self.install("uninstall")["exit_code"], 0)
        self.assertFalse((directory / "hooks.json").exists())
        self.assertEqual((directory / "config.toml").read_text(), "# user config\n")
        self.assertEqual((self.root / "AGENTS.md").read_text(), "User instructions\n")

    def test_unowned_hooks_and_symlink_directories_are_preserved(self):
        directory = self.root / ".codex"
        directory.mkdir()
        hooks = directory / "hooks.json"
        hooks.write_text('{"hooks":{}}')
        self.assertEqual(self.install()["exit_code"], 2)
        self.assertEqual(hooks.read_text(), '{"hooks":{}}')
        self.assertEqual(self.install("uninstall")["exit_code"], 0)
        self.assertEqual(hooks.read_text(), '{"hooks":{}}')
        hooks.unlink()
        directory.rmdir()
        directory.symlink_to(self.base, target_is_directory=True)
        self.assertEqual(self.install()["exit_code"], 2)

    def test_native_replacement_missing_witness_and_user_edit_fail_safely(self):
        self.assertEqual(self.install()["exit_code"], 0)
        hooks = self.root / ".codex/hooks.json"
        witness = next(hooks.parent.glob(".wbc-install-*"))
        data = hooks.read_bytes()
        hooks.write_text("user edit")
        self.assertEqual(self.install("uninstall")["exit_code"], 2)
        hooks.write_bytes(data)
        replacement = hooks.with_suffix(".new")
        replacement.write_bytes(data)
        replacement.chmod(0o600)
        replacement.replace(hooks)
        self.assertEqual(self.install("uninstall")["exit_code"], 2)
        hooks.unlink()
        witness.unlink()
        self.assertEqual(self.install("uninstall")["exit_code"], 0)

    def test_native_pending_publication_recovers_by_identity(self):
        def fail(path, data, temporary):
            publish(path, data, temporary)
            raise KeyboardInterrupt
        with patch("wbc.codex_installation.publish", side_effect=fail):
            self.assertEqual(self.install()["exit_code"], 2)
        self.assertEqual(self.install()["exit_code"], 0)
        self.assertEqual(self.install("uninstall")["exit_code"], 0)

    def test_native_cross_state_collision_never_adopts_matching_bytes(self):
        other = self.base / "other-state"
        def collide(path, data, temporary):
            from wbc.codex_installation import native_installation
            from wbc.installation import locked
            location = state_location(self.root, "go", other)
            # Exercise the native journal, independent of project-skill ownership.
            with patch("wbc.codex_installation.publish", publish), locked(location):
                winner = native_installation("install", self.root, "go", other, location)
            self.assertEqual(winner["status"], "configured_unqualified", winner)
            publish(path, data, temporary)
        with patch("wbc.codex_installation.publish", side_effect=collide):
            self.assertEqual(self.install()["exit_code"], 2)
        hooks = self.root / ".codex/hooks.json"
        inode = hooks.stat().st_ino
        for operation in ("install", "doctor", "uninstall"):
            self.assertEqual(self.install(operation)["exit_code"], 2)
            self.assertEqual(hooks.stat().st_ino, inode)
        self.assertEqual(operate("uninstall", self.root, "go", state=other)["exit_code"], 0)
        self.assertEqual(self.install("uninstall")["exit_code"], 0)

    def test_native_lost_witness_preserves_hooks(self):
        self.assertEqual(self.install()["exit_code"], 0)
        hooks = self.root / ".codex/hooks.json"
        next(hooks.parent.glob(".wbc-install-*")).unlink()
        self.assertEqual(self.install("uninstall")["exit_code"], 2)
        self.assertTrue(hooks.exists())

    def test_cli_only_reinstall_after_native_removal_and_unrelated_symlink(self):
        self.assertEqual(self.install()["exit_code"], 0)
        self.assertEqual(self.install("uninstall")["exit_code"], 0)
        self.assertEqual(operate("install", self.root, "go", state=self.state)["exit_code"], 0)
        directory = self.root / ".codex"
        directory.rmdir()
        directory.symlink_to(self.base, target_is_directory=True)
        self.assertEqual(operate("uninstall", self.root, "go", state=self.state)["exit_code"], 0)

    def test_unavailable_native_interface_does_not_publish_hooks(self):
        with patch("wbc.codex_installation.native_interface", side_effect=Gap("Codex unavailable")):
            result = self.install()
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(result["host"]["status"], "incomplete")
        self.assertFalse((self.root / ".codex/hooks.json").exists())
        self.assertEqual(operate("uninstall", self.root, "go", state=self.state)["exit_code"], 0)


if __name__ == "__main__":
    unittest.main()
