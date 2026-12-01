"""Exercise the companion gate through its CLI with the packaged example."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


SKILL = Path(__file__).resolve().parents[1] / "skills" / "wbc-system-design"


class DocumentGateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(SKILL / "examples/document", self.root, dirs_exist_ok=True)
        self.record = self.load("storage.yaml")
        self.manifest = self.load("inventory.yaml")
        self.entry = self.manifest["decisions"]["note-storage"]
        self.framing = self.load("storage-frame.yaml")
        self.frame()

    def frame(self, success=True):
        self.save("inventory.yaml", self.manifest)
        self.save("storage-frame.yaml", self.framing)
        return self.cli("frame", "draft.md", "inventory.yaml", "note-storage", success=success)

    def load(self, name):
        return yaml.safe_load((self.root / name).read_text())

    def save(self, name, data):
        (self.root / name).write_text(yaml.safe_dump(data))

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, SKILL / "scripts/decision.py", *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result.stdout if success else result.stderr

    def prepare(self, success=True):
        self.save("storage.yaml", self.record)
        self.save("inventory.yaml", self.manifest)
        return self.cli("prepare", "draft.md", "inventory.yaml", "note-storage", success=success)

    def test_area_navigation(self):
        areas = self.cli("areas").splitlines()
        self.assertEqual(len(areas), 15)
        listed = []
        for line in areas:
            area = line.split(":", 1)[0]
            topics = self.cli("list", "--area", area).splitlines()
            self.assertTrue(topics, area)
            listed.extend(topics)
        self.assertCountEqual(listed, self.cli("list").splitlines())
        self.cli("list", "--area", "missing-area", success=False)

    def test_area_index_rejects_unmapped_and_unknown_topics(self):
        directory = self.root / "catalog"
        shutil.copytree(SKILL / "catalog", directory)
        index = directory / "areas.yaml"
        data = yaml.safe_load(index.read_text())
        group = data["areas"]["tooling"]["decisions"]
        group.pop()
        index.write_text(yaml.safe_dump(data))
        self.assertIn("without an area", self.cli("--catalog", directory, "check", success=False))
        group.append("missing-topic")
        index.write_text(yaml.safe_dump(data))
        self.assertIn("unknown or repeated", self.cli("--catalog", directory, "check", success=False))

    def gate(self, *args, success=True):
        self.save("inventory.yaml", self.manifest)
        return self.cli("gate", "draft.md", "inventory.yaml", *args, success=success)

    def delegate(self):
        self.record["route"] = "recommend"
        self.record["document_status"] = "accepted"
        document = self.root / "draft.md"
        document.write_text(document.read_text().split("We propose")[0]
                            + "Local storage is accepted for the one-laptop release.\n")
        fresh = yaml.safe_load(self.cli("inventory", "draft.md"))
        self.manifest["document_sha256"] = fresh["document_sha256"]
        self.manifest["sections"]["3"]["passage"] = fresh["sections"]["3"]["passage"]
        self.entry["frame_receipt"] = "accepted.framed.yaml"
        self.frame()
        del self.record["question"]
        del self.record["conditional_advice"]
        (self.root / "instruction.txt").write_text("You may choose storage for the one-laptop release.")
        self.entry.update(status="accepted", authority={
            "basis": "delegated", "for_option": "embedded-db", "locator": "Owner's instruction",
            "snapshot": "instruction.txt", "quote": "You may choose storage for the one-laptop release.",
        })

    def test_question_is_paired_with_comparison(self):
        shown = self.prepare()
        for key in ("Recommendation:", "Reason:", "Option server-db", "Would change if:",
                    "Question:", "If the answer differs:"):
            self.assertIn(key, shown)
        self.gate()
        self.gate("--final", success=False)
        self.entry["status"] = "accepted"
        self.assertIn("unresolved user question", self.gate(success=False))

    def test_missing_steps_fail_even_for_delegation(self):
        self.delegate()
        for field in ("location", "simplest_option", "catalog_check", "decisive_criterion",
                      "options", "catalog_decision", "reason", "revisit", "evidence", "recommendation"):
            with self.subTest(field=field):
                value = self.record.pop(field)
                self.prepare(success=False)
                self.record[field] = value
        self.gate("--final", success=False)
        self.prepare()
        self.gate("--final")
        del self.entry["authority"]
        self.gate("--final", success=False)

    def test_authority_must_resolve_and_match_option(self):
        self.delegate()
        self.prepare()
        self.entry["authority"]["quote"] = "I picked this vendor."
        self.assertIn("passage missing", self.gate("--final", success=False))
        self.entry["authority"]["for_option"] = "server-db"
        self.assertIn("does not match", self.gate("--final", success=False))

    def test_cannot_skip_coverage(self):
        omitted = self.manifest["sections"].pop("2")
        self.prepare(success=False)
        self.manifest["sections"]["2"] = omitted
        self.manifest["sections"]["1"].pop("no_decision")
        self.prepare(success=False)

    def test_staleness(self):
        self.prepare()
        self.record["reason"] += " New assumption."
        self.save("storage.yaml", self.record)
        self.assertIn("stale", self.gate(success=False))
        self.record["reason"] = self.record["reason"].removesuffix(" New assumption.")
        self.save("storage.yaml", self.record)
        with (self.root / "sqlite-source.txt").open("a") as file:
            file.write("\nDifferent edition")
        self.assertIn("stale", self.gate(success=False))
        with (self.root / "draft.md").open("a") as file:
            file.write("\nAdditional decision.")
        self.assertIn("document changed", self.gate(success=False))

    def test_compare_only_material_challengers(self):
        self.delegate()
        del self.record["options"]["server-db"]
        self.record["screened_out"] = {"plain-file": "Already compared"}
        self.assertIn("screened_out", self.prepare(success=False))
        del self.record["screened_out"]
        self.prepare()
        self.gate("--final")

    def test_framing_is_required_and_independent_of_catalog(self):
        (self.root / self.entry["frame_receipt"]).unlink()
        self.assertIn("frame receipt", self.prepare(success=False))
        self.cli("--catalog", "absent", "frame", "draft.md", "inventory.yaml", "note-storage")
        self.prepare()
        self.framing["criteria"]["offline-save"]["test"] = "Changed promise"
        self.save("storage-frame.yaml", self.framing)
        self.assertIn("stale frame", self.gate(success=False))

    def test_framing_checks_the_scenario_and_source(self):
        self.entry["frame_receipt"] = "new.framed.yaml"
        self.framing["recommendation"] = "embedded-db"
        self.assertIn("later assessment", self.frame(success=False))
        del self.framing["recommendation"]
        for field in ("existing", "need", "normal_case", "failure_case", "gap", "baseline_status",
                      "criteria", "simplest_design", "project"):
            with self.subTest(field=field):
                original = self.framing.pop(field)
                self.frame(success=False)
                self.framing[field] = original
        self.framing["project"]["quote"] = "Never observed."
        self.assertIn("passage missing", self.frame(success=False))

    def test_required_criteria_control_recommendation(self):
        self.delegate()
        results = self.record["options"]["embedded-db"]["criteria"]
        del results["offline-save"]
        self.assertIn("every framed criterion", self.prepare(success=False))
        for result in ("unknown", "missed"):
            results["offline-save"] = result
            self.assertIn("required criterion", self.prepare(success=False))
        results.update({"offline-save": "met", "maintenance": "unknown"})
        self.assertIn("decisive criterion", self.prepare(success=False))
        results["offline-save"] = "missed"
        self.record["route"] = "ask"
        self.record["question"] = "Can offline saving be verified?"
        self.record["conditional_advice"] = "Keep the choice open if saving fails."
        self.assertIn("required criterion", self.prepare(success=False))
        results["offline-save"] = "unknown"
        self.prepare()
        self.gate("--final", success=False)

    def test_retain_a_sufficient_baseline(self):
        self.delegate()
        self.framing.update(baseline_status="sufficient", existing="The local file already persists.",
                            gap="No gap for this release.", simplest_design="Keep the local file.")
        self.entry["frame_receipt"] = "retention.framed.yaml"
        self.frame()
        self.assertIn("keep-current", self.prepare(success=False))
        keep = self.record["options"]["plain-file"]
        self.record.update(catalog_decision="index-choice",
                           options={"keep-current": keep}, recommendation="keep-current",
                           simplest_option="keep-current", decisive_criterion="offline-save",
                           catalog_check="A separate search index adds maintenance to an already passing query.")
        self.entry["authority"]["for_option"] = "keep-current"
        self.prepare()
        self.gate("--final")

    def test_combinations_share_tactics_and_bind_the_authorized_plan(self):
        self.delegate()
        self.record.update(
            catalog_decision="recovery",
            recommendation="table-and-check", simplest_option="table-and-check",
            options={
                "table-and-check": {"uses": ["database-work-queue", "attempt-id"],
                                    "fit": "One commit records work.", "cost": "Database polling."},
                "relay-and-check": {"uses": ["outbox", "attempt-id"],
                                    "fit": "Can relay after commit.", "cost": "Relay and broker."},
            },
        )
        for option in self.record["options"].values():
            option["criteria"] = {"offline-save": "met", "maintenance": "met"}
        self.assertIn("interaction", self.prepare(success=False))
        self.record["interaction"] = "Both dispatch plans need to reject superseded workers."
        alternative = self.record["options"]["relay-and-check"]
        for members, error in [(["unknown", "attempt-id"], "uses"),
                               (["outbox", "outbox"], "uses"),
                               (["attempt-id", "database-work-queue"], "repeated combination")]:
            alternative["uses"] = members
            self.assertIn(error, self.prepare(success=False))
        alternative["uses"] = ["outbox", "attempt-id"]
        self.assertIn("Plan table-and-check uses", self.prepare())
        self.entry["authority"]["for_option"] = "attempt-id"
        self.assertIn("does not match", self.gate("--final", success=False))
        self.entry["authority"]["for_option"] = "table-and-check"
        self.gate("--final")

    def test_changed_scope_invalidates_previous_receipt(self):
        self.prepare()
        directory = self.root / "catalog"
        shutil.copytree(SKILL / "catalog", directory)
        topic = directory / "decisions/storage.yaml"
        row = yaml.safe_load(topic.read_text())
        row["scope"] += " Verify the reader versions."
        topic.write_text(yaml.safe_dump(row))
        self.assertIn("stale", self.cli("--catalog", directory, "gate", "draft.md",
                                        "inventory.yaml", success=False))

    def test_conditional_advice_and_evidence_are_required(self):
        for field in ("question", "conditional_advice"):
            value = self.record.pop(field)
            self.prepare(success=False)
            self.record[field] = value
        self.record["evidence"]["technical"]["quote"] = "Invented claim."
        self.assertIn("passage missing", self.prepare(success=False))

    def test_inconclusive_evidence_recommends_check(self):
        del self.record["recommendation"]
        self.record["recommended_check"] = "Confirm whether both offline devices must make a final edit."
        self.assertIn(self.record["recommended_check"], self.prepare())
        self.gate()
        self.gate("--final", success=False)

    def test_external_options_must_resolve_their_technical_evidence(self):
        self.record.update(catalog_decision="external", catalog_gap="New storage domain.")
        self.prepare(success=False)
        for option in self.record["options"].values():
            option["external_basis"] = "project"
        self.prepare(success=False)
        for option in self.record["options"].values():
            option["external_basis"] = "unknown"
        self.prepare(success=False)
        for option in self.record["options"].values():
            option["external_basis"] = "technical"
        self.prepare()
        self.gate()

    def test_wrong_document_or_missing_second_walk_fails(self):
        self.prepare()
        self.manifest.pop("coverage_review")
        self.gate(success=False)
        self.manifest["sections"]["2"]["passage"] = "Unrelated decision."
        self.prepare(success=False)

    def test_every_authority_route_requires_current_preparation(self):
        self.delegate()
        for basis in ("prior", "user", "delegated"):
            self.entry["authority"]["basis"] = basis
            self.gate("--final", success=False)
        self.prepare()
        for basis in ("prior", "user", "delegated"):
            self.entry["authority"]["basis"] = basis
            self.gate("--final")

    def test_final_rejects_unreconciled_proposal(self):
        self.delegate()
        self.record["document_status"] = "proposed"
        self.prepare()
        self.gate()
        self.assertIn("source document", self.gate("--final", success=False))


if __name__ == "__main__":
    unittest.main()
