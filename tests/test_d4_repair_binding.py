"""Offline repair input binding controls. No host or model."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from d4_stop_protocol import load_repair_case, repair_records_valid, repair_commands_valid, ordered_repair_records, stale_delivery_valid


class RepairBindingTests(unittest.TestCase):
    def test_binding_rejects_changed_source_wrong_project_and_language(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            source = base / "value.go"
            source.write_text("frozen")
            case = {"language": "go", "root": folder, "expected_offers": 2,
                    "provider_cap": 6, "response_sequence": [{"command": "write fixture"}, {"final": "fixture"}] * 3}
            plan = base / "preparation.json"
            plan.write_text(json.dumps({"cases": [case], "fixture_hashes": {
                "value.go": hashlib.sha256(source.read_bytes()).hexdigest()}}))
            self.assertEqual(load_repair_case(plan, "go", base), case)
            for language, project in (("rust", base), ("go", base / "other")):
                with self.assertRaises(ValueError):
                    load_repair_case(plan, language, project)
            source.write_text("changed")
            with self.assertRaises(ValueError):
                load_repair_case(plan, "go", base)

    def test_stop_record_oracle_rejects_missing_and_conflicting_evidence(self):
        records = [{"event": "Stop", "binding": {"stage": index},
                    "native_output": {"decision": "block", "reason":
                        f"WBC repair token. Origin origin; continuation {index}/2."}}
                   for index in (1, 2)]
        for record in records:
            record["payload"] = {"current": {"freshness": "current", "exit_code": 1, "findings": [{"message": "failure"}]}}
        records.append({"event": "Stop", "binding": {"stage": 3}, "native_output": {},
            "payload": {"current": {"freshness": "current", "exit_code": 1,
                "findings": [{"message": "failure"}],
                "full_policy_acceptance": {"exit_code": 1}}}})
        self.assertTrue(repair_records_valid(records))
        self.assertFalse(repair_records_valid(records[:2]))
        self.assertFalse(repair_records_valid([records[1], records[0], records[2]]))
        self.assertFalse(repair_records_valid([records[2], records[0], records[1]]))
        changed = copy.deepcopy(records)
        changed[1]["native_output"]["reason"] = "Origin other; continuation 2/2."
        self.assertFalse(repair_records_valid(changed))
        for field, value in (("freshness", "stale"), ("findings", []),
                             ("full_policy_acceptance", {}), ("exit_code", 0)):
            changed = copy.deepcopy(records)
            changed[-1]["payload"]["current"][field] = value
            self.assertFalse(repair_records_valid(changed))

    def test_commands_require_exact_write_cwd_and_success(self):
        case = {"root": "/tmp/fixture", "response_sequence": [{"command": "write stage"}]}
        item = {"status": "completed", "exitCode": 0, "source": "unifiedExecStartup",
                "cwd": case["root"], "commandActions": [{"type": "unknown", "command": "write stage"}]}
        self.assertTrue(repair_commands_valid([item], case))
        for key, value in (("exitCode", 1), ("cwd", "/tmp/other"),
                           ("status", "inProgress"), ("commandActions", [])):
            self.assertFalse(repair_commands_valid([dict(item, **{key: value})], case))

    def test_native_order_requires_exact_project_outputs(self):
        records = [{"native_output": {"reason": "offer one"}},
                   {"native_output": {"reason": "offer two"}}]
        def event(text):
            return {"received": {"method": "hook/completed", "params": {
                "threadId": "thread", "run": {"eventName": "stop", "status": "completed",
                "sourcePath": str(Path("/tmp/fixture").resolve() / ".codex/hooks.json"), "entries": [{"text": text}]}}}}
        events = [event("offer one"), event("offer two")]
        self.assertEqual(ordered_repair_records(events, list(reversed(records)), "/tmp/fixture", "thread"), records)
        self.assertEqual(ordered_repair_records(events[:1], records, "/tmp/fixture", "thread"), [])
        self.assertEqual(ordered_repair_records(events, records, "/tmp/other", "thread"), [])
        self.assertEqual(ordered_repair_records(events, records, "/tmp/fixture", "other"), [])

    def test_stale_delivery_requires_mutation_and_explicit_suppression(self):
        root = Path('/tmp/stale-fixture').resolve()
        value = {"continuation": "not_requested", "current": {"exit_code": 2,
                 "findings": [], "freshness": "unavailable", "gaps": [{"reason": "stale findings suppressed"}]}}
        events = [{"external_source_change": str(root / 'src/lib.rs'),
                   "before_sha256": "before", "after_sha256": "after"},
                  {"received": {"method": "hook/completed", "params": {"run": {
                   "eventName": "stop", "sourcePath": str(root / '.codex/hooks.json'),
                   "entries": [{"text": json.dumps(value)}]}}}}]
        self.assertTrue(stale_delivery_valid(events, root))
        self.assertFalse(stale_delivery_valid(events[1:], root))
        changed = copy.deepcopy(events)
        changed[0]['after_sha256'] = 'before'
        self.assertFalse(stale_delivery_valid(changed, root))
        self.assertFalse(stale_delivery_valid(events, root / 'other'))
        changed = copy.deepcopy(events)
        value['current']['exit_code'] = 0
        changed[1]['received']['params']['run']['entries'][0]['text'] = json.dumps(value)
        self.assertFalse(stale_delivery_valid(changed, root))
