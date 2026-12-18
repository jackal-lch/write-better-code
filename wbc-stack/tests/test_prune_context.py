"""Unit tests for wbc-prune-context inventory and blinded ablation scripts."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


STACK = Path(__file__).resolve().parents[1]
SCRIPTS = STACK / "skills/wbc-prune-context/scripts"


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PruneContextTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-prune-ctx-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_inventory_classifies_multi_ecosystem_files_and_skips_vendor(self):
        repo = self.root / "sample-repo"
        (repo / ".cursor/rules").mkdir(parents=True)
        (repo / ".agents/skills").mkdir(parents=True)
        (repo / "docs/archive").mkdir(parents=True)
        (repo / "node_modules/pkg").mkdir(parents=True)
        (repo / "skills_src/demo").mkdir(parents=True)

        (repo / "AGENTS.md").write_text("# Agents\nKeep concise.\n")
        (repo / "CLAUDE.md").write_text("# Claude\n")
        (repo / ".cursor/rules/go.mdc").write_text("rule text\n")
        (repo / "skills_src/demo/SKILL.md").write_text("# Demo\n")
        (repo / ".agents/skills/demo").symlink_to(repo / "skills_src/demo")
        (repo / "docs/ARCHITECTURE.md").write_text("# Arch\n")
        (repo / "docs/archive/old.md").write_text("# Old\n")
        (repo / "node_modules/pkg/README.md").write_text("ignored\n")

        res = subprocess.run(
            [sys.executable, str(SCRIPTS / "inventory.py"), "--repo", str(repo), "--json"],
            capture_output=True, text=True, check=True,
        )
        data = json.loads(res.stdout)
        cats = data["categories"]
        self.assertIn("AGENTS.md", [e["path"] for e in cats["root_instructions_and_guides"]["entries"]])
        self.assertIn("CLAUDE.md", [e["path"] for e in cats["root_instructions_and_guides"]["entries"]])
        self.assertIn(".cursor/rules/go.mdc", [e["path"] for e in cats["local_agent_rules_and_skills"]["entries"]])
        self.assertIn("docs/ARCHITECTURE.md", [e["path"] for e in cats["active_specs_and_docs"]["entries"]])
        self.assertIn("docs/archive/old.md", [e["path"] for e in cats["historical_archives_and_evals"]["entries"]])
        all_paths = [e["path"] for c in cats.values() for e in c["entries"]]
        self.assertNotIn("node_modules/pkg/README.md", all_paths)
        self.assertEqual([s["path"] for s in data["symlinks"]], [".agents/skills/demo"])

    def test_ablation_dry_run_isolates_only_instruction_diffs(self):
        repo = self.root / "target-repo"
        (repo / ".agents/skills/s1").mkdir(parents=True)
        (repo / "src").mkdir()
        (repo / "AGENTS.md").write_text("# Full instructions\nLots of prose.\n")
        (repo / ".agents/skills/s1/SKILL.md").write_text("# S1\n")
        (repo / "src/app.py").write_text("def add(a, b):\n    return a + b\n")

        init = subprocess.run(
            [sys.executable, str(SCRIPTS / "ablation.py"), "--init-config"],
            capture_output=True, text=True, check=True,
        )
        cfg = json.loads(init.stdout)
        cfg["repo"] = str(repo)
        cfg_path = self.root / "ablation.json"
        cfg_path.write_text(json.dumps(cfg))

        dry = subprocess.run(
            [sys.executable, str(SCRIPTS / "ablation.py"), "--config", str(cfg_path), "--dry-run"],
            capture_output=True, text=True, check=True,
        )
        out = json.loads(dry.stdout)
        self.addCleanup(shutil.rmtree, out["eval_root"], ignore_errors=True)
        self.assertTrue(out["dry_run"])
        self.assertEqual(out["condition_diff_paths"]["A"], [])
        self.assertEqual(out["condition_diff_paths"]["B"], [".agents/skills/s1/SKILL.md", "AGENTS.md"])
        self.assertEqual(out["condition_diff_paths"]["C"], [".agents/skills/s1/SKILL.md", "AGENTS.md"])
        # Source repo remains untouched
        self.assertTrue((repo / ".agents/skills/s1/SKILL.md").is_file())
        self.assertIn("Lots of prose", (repo / "AGENTS.md").read_text())

    def test_blinding_transcript_audit_and_prune_rule(self):
        ablation = load_module("ablation")

        # 1. Diff identifier stripping
        raw_diff = (
            "diff --git a/app.py b/app.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/app.py\n"
            "+++ b/app.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )
        stripped = ablation.strip_diff_identifiers(raw_diff)
        self.assertNotIn("1111111", stripped)
        self.assertIn("+x = 2", stripped)

        # 2. Blinded shuffle mapping
        mapping = ablation.build_blinded_assignments(["A-r1", "B-r1", "C-r1"], seed=42)
        self.assertEqual(sorted(mapping.keys()), ["blind-01", "blind-02", "blind-03"])
        self.assertEqual(sorted(mapping.values()), ["A-r1", "B-r1", "C-r1"])

        # 3. Transcript leak audit
        jsonl = self.root / "transcript.jsonl"
        events = [
            {"type": "item.completed", "item": {"type": "command_execution", "command": "cat docs/ARCHITECTURE.md"}},
            {"type": "item.completed", "item": {"type": "command_execution", "command": "pytest -q"}},
            {"type": "turn.completed", "usage": {"input_tokens": 1000, "cached_input_tokens": 400, "output_tokens": 120}},
            {"type": "turn.completed", "usage": {"input_tokens": 500, "cached_input_tokens": 100, "output_tokens": 80}},
        ]
        jsonl.write_text("\n".join(json.dumps(e) for e in events) + "\n")
        parsed = ablation.parse_codex_transcript(jsonl)
        self.assertEqual(parsed["turns"], 2)
        self.assertEqual(parsed["command_count"], 2)
        self.assertEqual(parsed["opened_docs_and_skills"], ["docs/ARCHITECTURE.md"])
        self.assertEqual(parsed["usage"], {"input_tokens": 1500, "cached_input_tokens": 500, "output_tokens": 200})

        # 4. Pre-registered prune rule boundaries
        self.assertEqual(ablation.evaluate_prune_rule(["A", "B", "C"], {"A": 10, "B": 10, "C": 10}, 2.0)["winner"], "C")
        self.assertEqual(ablation.evaluate_prune_rule(["A", "B", "C"], {"A": 9.5, "B": 9.9, "C": 8.0}, 2.0)["winner"], "C")
        self.assertEqual(ablation.evaluate_prune_rule(["A", "B", "C"], {"A": 9.5, "B": 9.0, "C": 7.0}, 2.0)["winner"], "B")
        self.assertEqual(ablation.evaluate_prune_rule(["A", "B", "C"], {"A": 9.5, "B": 7.5, "C": 7.0}, 2.0)["winner"], "A")


if __name__ == "__main__":
    unittest.main()
