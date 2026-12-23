"""Verify wbc-audit-ui, wbc-design-tests/scripts/mutate.mjs, and templates/js/property-checker.mjs."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


STACK = Path(__file__).resolve().parents[1]
HAS_NODE = shutil.which("node") is not None


class StackVerifyToolsTests(unittest.TestCase):
    def test_expected_files_and_notices_present(self):
        for rel in (
            "skills/wbc-audit-ui/SKILL.md",
            "skills/wbc-audit-ui/NOTICE.md",
            "skills/wbc-audit-ui/agents/openai.yaml",
            "skills/wbc-audit-ui/scripts/dom-audit.mjs",
            "skills/wbc-design-tests/NOTICE.md",
            "skills/wbc-design-tests/scripts/mutate.mjs",
            "templates/js/property-checker.mjs",
            "templates/js/NOTICE.md",
        ):
            self.assertTrue((STACK / rel).is_file(), f"Missing file: {rel}")

    @unittest.skipUnless(HAS_NODE, "Node.js is required to execute JS verification tools")
    def test_property_checker_and_mutate_detect_planted_defects(self):
        checker = STACK / "templates/js/property-checker.mjs"
        mutator = STACK / "skills/wbc-design-tests/scripts/mutate.mjs"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text('{"type":"module"}\n')
            (root / "counter.mjs").write_text(
                "export function add(state, n) {\n"
                "  if (!Number.isInteger(n) || n < 1) throw new Error('positive int');\n"
                "  if (state.count + n > state.max) throw new Error('overflow');\n"
                "  return { ...state, count: state.count + n };\n"
                "}\n"
            )
            (root / "counter.test.mjs").write_text(
                "import assert from 'node:assert/strict';\n"
                "import test from 'node:test';\n"
                f"import {{ checkModel }} from {json.dumps(checker.as_uri())};\n"
                "import { add } from './counter.mjs';\n"
                "test('counter model passes exhaustively', () => {\n"
                "  const res = checkModel({\n"
                "    name: 'counter',\n"
                "    refuses: 'throw',\n"
                "    init: () => ({ count: 0, max: 2 }),\n"
                "    terminal: (s) => s.count === s.max,\n"
                "    actions: [{\n"
                "      name: 'add',\n"
                "      params: () => [-1, 0, 0.5, 1, 1.5, 2, 3],\n"
                "      pre: (s, n) => Number.isInteger(n) && n >= 1 && s.count + n <= s.max,\n"
                "      apply: add,\n"
                "      post: (b, a, n) => a.count === b.count + n,\n"
                "    }],\n"
                "    invariants: [{ name: 'bounds', holds: (s) => s.count >= 0 && s.count <= s.max }],\n"
                "  });\n"
                "  assert.equal(res.ok, true);\n"
                "});\n"
            )

            run = subprocess.run(
                ["node", str(mutator), "--cwd", str(root), "--cmd", "node --test counter.test.mjs",
                 "--file", "counter.mjs", "--min", "90", "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            payload = json.loads(run.stdout)
            self.assertEqual(payload["errors"], [])
            self.assertGreaterEqual(payload["killed"], 10)
            self.assertEqual(payload["survived"], 0, payload)

    @unittest.skipUnless(HAS_NODE, "Node.js is required to execute JS verification tools")
    def test_dom_audit_cli_help_and_exports(self):
        script = STACK / "skills/wbc-audit-ui/scripts/dom-audit.mjs"
        help_run = subprocess.run(["node", str(script), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(help_run.returncode, 0, help_run.stderr)
        self.assertIn("dom-audit.mjs", help_run.stdout)

        export_run = subprocess.run(
            ["node", "--input-type=module", "-e",
             f"import {{ VIEWPORTS, MATRICES }} from {json.dumps(script.as_uri())};"
             "console.log(JSON.stringify({ v: Object.keys(VIEWPORTS).length, m: MATRICES.all.length }));"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(export_run.returncode, 0, export_run.stderr)
        counts = json.loads(export_run.stdout)
        self.assertEqual(counts["v"], 15)
        self.assertEqual(counts["m"], 15)


if __name__ == "__main__":
    unittest.main()
