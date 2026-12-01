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

    def delegate(self, accepted_paragraph=None):
        self.record["route"] = "recommend"
        self.record["document_status"] = "accepted"
        document = self.root / "draft.md"
        paragraphs = document.read_text().split("\n\n")
        paragraphs[-1] = accepted_paragraph or (paragraphs[-1].split("We propose")[0]
                                                + "SQLite is accepted for the one-laptop release.")
        document.write_text("\n\n".join(paragraphs) + "\n")
        fresh = yaml.safe_load(self.cli("inventory", "draft.md"))
        self.manifest["document_sha256"] = fresh["document_sha256"]
        self.manifest["sections"]["3"]["passage"] = fresh["sections"]["3"]["passage"]
        self.entry["frame_receipt"] = "accepted.framed.yaml"
        self.frame()
        del self.record["question"]
        del self.record["conditional_advice"]
        (self.root / "instruction.txt").write_text("You may choose storage for the one-laptop release.")
        self.entry.update(status="accepted", authority={
            "covers": {"storage": "The owner delegated storage selection for this release."},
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
        offline = results.pop("offline-save")
        self.assertIn("every framed criterion", self.prepare(success=False))
        results["offline-save"] = offline
        for result in ("unknown", "missed"):
            offline["result"] = result
            self.assertIn("required criterion", self.prepare(success=False))
        offline["result"] = "met"
        results["maintenance"]["result"] = "unknown"
        self.assertIn("decisive criterion", self.prepare(success=False))
        offline["result"] = "missed"
        self.record["route"] = "ask"
        self.record["question"] = "Can offline saving be verified?"
        self.record["conditional_advice"] = "Keep the choice open if saving fails."
        self.assertIn("required criterion", self.prepare(success=False))
        offline["result"] = "unknown"
        self.prepare()
        self.gate("--final", success=False)

    def test_retain_a_sufficient_baseline(self):
        observed = "A saved note remained searchable in the local file after an offline restart."
        self.framing.update(baseline_status="sufficient", existing=observed,
                            gap="No gap for this release.", simplest_design="Keep the local file.")
        self.framing["project"].update(quote=observed, supports="The existing file passes the restart check.")
        self.delegate(accepted_paragraph=observed + " Keep the local file for the one-laptop release.")
        self.assertIn("keep-current", self.prepare(success=False))
        keep = self.record["options"]["plain-file"]
        self.record.update(catalog_decision="index-choice",
                           claims={"storage": "Retain the existing local notebook file."},
                           reason="The existing file survives restart and can be scanned offline.",
                           options={"keep-current": keep}, recommendation="keep-current",
                           simplest_option="keep-current", decisive_criterion="offline-save",
                           catalog_check="A separate search index adds maintenance to an already passing query.")
        self.entry["authority"]["for_option"] = "keep-current"
        self.prepare()
        self.gate("--final")

    def test_combinations_share_tactics_and_bind_the_authorized_plan(self):
        self.delegate()
        brief = ("The notebook uses a local database. If indexing stops after a save, work must "
                 "survive restart. A superseded indexer must not publish. One maintainer runs "
                 "the application without a broker. Use a durable job table and attempt check.")
        (self.root / "draft.md").write_text(brief)
        manifest = yaml.safe_load(self.cli("inventory", "draft.md"))
        manifest["sections"]["1"]["decisions"] = ["note-storage"]
        self.manifest.update(document_sha256=manifest["document_sha256"], sections=manifest["sections"],
                             coverage_review="Checked the local indexing recovery plan.")
        self.framing.update(need="Recover pending index updates after restart.",
                            normal_case="Save a note and dispatch its index update.",
                            existing="The notebook already stores notes in a local database.",
                            gap="Saving a note and dispatching indexing are separate operations.",
                            failure_case="The application closes after saving but before dispatch.",
                            simplest_design="Store the pending job with the note and check the attempt at publication.",
                            criteria={"recover": {"kind": "required", "test": "Resume committed jobs and reject stale attempts."}},
                            project={"locator": "Notebook indexing brief", "snapshot": "draft.md",
                                     "quote": brief, "supports": "The maintainer operates a database without a broker."})
        self.entry["frame_receipt"] = "indexing.frame.yaml"
        self.frame()
        quote = "Use the job table and attempt check for notebook indexing."
        (self.root / "instruction.txt").write_text(quote)
        self.entry["authority"].update(basis="user", quote=quote,
                                       covers={"recovery": "The owner names both the job table and the attempt check."})
        self.record.update(
            catalog_decision="recovery", location="Notebook indexing brief",
            catalog_check="Both the job table and outbox can record pending work during a save.",
            claims={"recovery": "Recover index updates with a durable job table and an attempt check."},
            reason="A single maintainer can reuse the database without running a broker.",
            revisit="A separate consumer requires broker delivery.", decisive_criterion="recover",
            recommendation="table-and-check", simplest_option="table-and-check",
            options={
                "table-and-check": {"uses": ["database-work-queue", "attempt-id"],
                                    "fit": "One commit records work.", "cost": "Database polling."},
                "relay-and-check": {"uses": ["outbox", "attempt-id"],
                                    "fit": "Can relay after commit.", "cost": "Relay and broker."},
            },
        )
        for option in self.record["options"].values():
            option["criteria"] = {
                "recover": {"result": "met", "observation": "The commit retains pending work. "
                            "Publication with a superseded attempt fails the guard."},
            }
        self.record["tradeoffs"] = {"relay-and-check": {
            "difference": "The relay needs a broker and a consumer.",
            "bearer": "The sole operator", "basis": "project", "priority": "supported",
            "why": "The table can use the database already open for the local commit.",
        }}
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

    def test_contradictory_ownership_in_a_losing_option(self):
        self.entry["frame_receipt"] = "ownership.frame.yaml"
        self.framing["criteria"]["write-owner"] = {
            "kind": "required", "test": "The laptop can commit a note offline.",
            "expected_value": "laptop",
        }
        self.assertIn("Expected value: laptop", self.frame())
        for name, option in self.record["options"].items():
            local = name != "server-db"
            option["criteria"]["write-owner"] = {
                "result": "met", "observed_value": "laptop" if local else "server",
                "observation": "The laptop commits locally." if local else "The server must commit.",
            }
        self.assertIn("server-db/write-owner: 'server' contradicts met", self.prepare(success=False))
        self.assertFalse((self.root / self.entry["receipt"]).exists())
        self.record["options"]["server-db"]["criteria"]["write-owner"]["result"] = "missed"
        self.assertIn("server-db/write-owner: missed server | The server must commit.", self.prepare())
        self.gate()

    def test_rating_needs_an_observation(self):
        result = self.record["options"]["server-db"]["criteria"]["maintenance"]
        result.pop("observation")
        self.assertIn("observation", self.prepare(success=False))

    def test_same_threshold_needs_supported_difference_or_an_open_question(self):
        self.record["route"] = "recommend"
        # Both designs pass offline-save. The framed maintenance preference still matters.
        self.record["decisive_criterion"] = "offline-save"
        self.assertIn("tradeoff", self.prepare(success=False))
        difference = {
            "difference": "SQLite provides indexed search. The plain file requires a scan.",
            "bearer": "The notebook maintainer", "basis": "project",
            "why": "Searching saved notes is part of the offline journey.", "priority": "unresolved",
        }
        self.record["tradeoffs"] = {"plain-file": difference}
        self.assertIn("unresolved priority", self.prepare(success=False))
        self.record.update(route="ask", question="Is avoiding a database dependency more important?",
                           conditional_advice="If so, use the plain file and scan notes.")
        shown = self.prepare()
        for value in (difference["difference"], difference["bearer"], difference["why"],
                      "Recommendation: embedded-db", "Downside:", self.record["question"],
                      self.record["conditional_advice"]):
            self.assertIn(value, shown)
        self.entry["status"] = "proposed"
        self.assertIn("keep the unresolved priority open", self.gate(success=False))
        self.entry["status"] = "open"
        self.gate()
        self.assertIn("open, cannot finalize", self.gate("--final", success=False))

    def test_decisive_preference_cannot_favor_the_viable_rival(self):
        self.delegate()
        self.record["recommendation"] = "plain-file"
        self.assertIn("maintenance favors embedded-db over plain-file", self.prepare(success=False))

    def test_partial_authority_cannot_settle_an_additional_claim(self):
        self.delegate()
        self.record["claims"]["sync"] = "Provide synchronization between two laptops."
        self.prepare()
        self.assertIn("cover each recommended claim", self.gate(success=False))
        self.assertIn("cover each recommended claim", self.gate("--final", success=False))
        self.record["claims"].pop("sync")
        self.entry["receipt"] = "narrower.checked.yaml"
        self.prepare()
        self.entry["authority"]["basis"] = "observation"
        self.assertIn("authority basis", self.gate("--final", success=False))
        self.entry["authority"]["basis"] = "delegated"
        shown = self.gate("--final")
        for value in (self.record["claims"]["storage"], self.entry["authority"]["quote"],
                      self.entry["authority"]["covers"]["storage"]):
            self.assertIn(value, shown)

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
        citations = {
            "prior": ("Adopted notebook contract", "The one-laptop release stores notes in SQLite."),
            "user": ("Owner reply", "I approve SQLite for this release."),
            "delegated": ("Owner instruction", "You may choose storage for the one-laptop release."),
        }
        for basis, (locator, quote) in citations.items():
            (self.root / "instruction.txt").write_text(quote)
            self.entry["authority"].update(basis=basis, locator=locator, quote=quote,
                                           covers={"storage": f"{locator} grants the storage choice: {quote}"})
            self.assertIn(quote, self.gate("--final"))

    def test_final_rejects_unreconciled_proposal(self):
        self.delegate()
        self.record["document_status"] = "proposed"
        self.prepare()
        self.gate()
        self.assertIn("source document", self.gate("--final", success=False))


if __name__ == "__main__":
    unittest.main()
