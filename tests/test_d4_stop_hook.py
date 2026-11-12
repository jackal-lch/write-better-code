"""Pure protocol controls for the fixture-only stop probe. No model calls."""
import unittest

from d4_stop_hook import decision
from d4_stop_protocol import is_response, integration_accepted, scripted_step


class StopHookTests(unittest.TestCase):
    def test_checker_acceptance_requires_explicit_cleanup_evidence(self):
        summary = {"local_oracle_passed": True, "sentinel_survived": True,
                   "native_process_exit_code": 0}
        self.assertFalse(integration_accepted(summary, checker_required=True))
        summary["checker_marker"] = {"leader": 10, "child": 11, "pgid": 10}
        for processes in ({}, {"leader": False}, {"leader": False, "child": None},
                          {"leader": False, "child": True}):
            summary["checker_processes_alive_after_interrupt"] = processes
            self.assertFalse(integration_accepted(summary, checker_required=True))
        summary["checker_processes_alive_after_interrupt"] = {"leader": False, "child": False}
        self.assertTrue(integration_accepted(summary, checker_required=True))
        for key, value in (("external_qa_cleanup_required", True),
                           ("native_process_exit_code", 1), ("error", "timeout")):
            rejected = dict(summary, **{key: value})
            self.assertFalse(integration_accepted(rejected, checker_required=True))

    def test_frozen_script_does_not_repeat_after_exhaustion(self):
        active = {"response_sequence": [{"command": "echo fixture"}, {"final": "done"}],
                  "provider_cap": 2}
        self.assertEqual(scripted_step(active, 1), {"command": "echo fixture"})
        self.assertEqual(scripted_step(active, 2), {"final": "done"})
        for ordinal in (0, 3, True):
            with self.assertRaises(ValueError):
                scripted_step(active, ordinal)
        for updates in ({"provider_cap": 3}, {"response_sequence": []},
                        {"response_sequence": [{"command": ""}]},
                        {"response_sequence": [{"command": "x", "final": "y"}]}):
            with self.assertRaises(ValueError):
                scripted_step(dict(active, **updates), 1)

    def test_post_tool_stops_only_at_the_bound(self):
        self.assertEqual(decision("PostToolUse", "post-tool", 2, 3), {})
        self.assertIs(decision("PostToolUse", "post-tool", 3, 3)["continue"], False)

    def test_stop_false_overrides_the_probe_continuation_at_the_bound(self):
        self.assertEqual(decision("Stop", "stop", 2, 3)["decision"], "block")
        result = decision("Stop", "stop", 3, 3)
        self.assertIs(result["continue"], False)
        self.assertEqual(result["decision"], "block")

    def test_new_prompt_and_compaction_have_explicit_stop_shapes(self):
        self.assertEqual(decision("UserPromptSubmit", "post-tool", 3, 3)["decision"], "block")
        self.assertIs(decision("PreCompact", "post-tool", 0, 3)["continue"], False)

    def test_request_diagnostics_do_not_supply_a_blocking_decision(self):
        for event in ("PreModelRequest", "PostModelRequest"):
            self.assertEqual(decision(event, "post-tool", 3, 3), {})

    def test_unsupported_pre_tool_field_is_confined_to_negative_control(self):
        self.assertEqual(decision("PreToolUse", "post-tool", 3, 3), {})
        self.assertIs(decision("PreToolUse", "unsupported-pre-tool", 3, 3)["continue"], False)

    def test_server_tool_request_with_same_id_is_not_an_interrupt_ack(self):
        self.assertFalse(is_response({"id": 4, "method": "item/tool/call", "params": {}}, 4))
        self.assertTrue(is_response({"id": 4, "result": {}}, 4))
        self.assertTrue(is_response({"id": 4, "error": {"code": -32600}}, 4))

    def test_wrong_or_ambiguous_rpc_response_is_rejected(self):
        for message in ({"id": "4", "result": {}}, {"id": 4},
                        {"id": 4, "result": {}, "error": {}}, {"id": True, "result": {}}):
            self.assertFalse(is_response(message, 4))


if __name__ == "__main__":
    unittest.main()
