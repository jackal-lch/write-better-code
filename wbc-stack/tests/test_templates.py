"""Verify wbc-stack templates, wbc-design-tests rules, and Cross-Layer Milestone Audit."""
from pathlib import Path
import unittest


STACK = Path(__file__).resolve().parents[1]


class StackHardeningTests(unittest.TestCase):
    def test_design_tests_skill_includes_boundary_contract_and_capsule_references(self):
        text = (STACK / "skills/wbc-design-tests/SKILL.md").read_text()
        for phrase in (
            "package <pkg>_test",
            "httptest.Server",
            "Run<Iface>Contract",
            "testing/fstest",
            "N=2",
            "Cap+1",
            "Max+1",
            "ctx",
            "f0a43a4",
            "agent/accounting_events_test.go",
            "agent/provider_contract_test.go",
            "agent/e2e_gateway_contract_test.go",
        ):
            self.assertIn(phrase, text)

    def test_templates_and_milestone_audit_gate_present(self):
        expected_files = (
            "templates/README.md",
            "templates/go/e2e/walking_skeleton_test.go",
            "templates/go/contracttest/contract.go",
            "templates/rust/tests/e2e_walking_skeleton.rs",
            "templates/rust/tests/contracttest.rs",
            "templates/MILESTONE-AUDIT.md",
        )
        for rel in expected_files:
            path = STACK / rel
            self.assertTrue(path.is_file(), f"Missing template: {rel}")

        go_e2e = (STACK / "templates/go/e2e/walking_skeleton_test.go").read_text()
        self.assertIn("package e2e_test", go_e2e)
        self.assertIn("httptest.NewServer", go_e2e)
        self.assertNotIn("//go:build", go_e2e)

        audit = (STACK / "templates/MILESTONE-AUDIT.md").read_text()
        for probe in (
            "Orphan Capability Diff",
            "Vertical Wire Trace",
            "Path Parity Diff",
            "Test-Substitute & Test-Only-Field Audit",
        ):
            self.assertIn(probe, audit)


if __name__ == "__main__":
    unittest.main()
