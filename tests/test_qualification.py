"""Cross-surface qualification. Protocol controls do not establish model receipt."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from baseline_duties import assert_baseline_duties
from wbc.cli import human, main
from wbc.codex import context_value
from wbc.core import operate


class ResultSurfaceTests(unittest.TestCase):
    def language_project(self, directory, language):
        root = Path(directory) / "project"
        root.mkdir()
        if language == "go":
            (root / "go.mod").write_text("module example.test/exception\n\ngo 1.22\n")
            (root / "value.go").write_text("package exception\n")
        else:
            (root / "src").mkdir()
            (root / "Cargo.toml").write_text('[package]\nname="exception"\nversion="0.1.0"\nedition="2021"\n')
            (root / "src/lib.rs").write_text("pub fn value() {}\n")
        return root

    def prepare(self, root, language):
        with patch(f"wbc.providers.{language}.identities", return_value={}), contextlib.redirect_stdout(io.StringIO()) as stream:
            code = main(["prepare", "--project", str(root), "--language", language,
                         "--state", str(root.parent / "state"), "--json"])
        result = json.loads(stream.getvalue())
        self.assertEqual(code, result["exit_code"])
        return result

    def test_policy_requires_a_supported_integer_schema_version(self):
        cases = ((True, ".wbc.json schema_version must be an integer"),
                 (1.0, ".wbc.json schema_version must be an integer"),
                 (3, "Unsupported .wbc.json schema_version"))
        for language in ("go", "rust"):
            with tempfile.TemporaryDirectory() as directory:
                root = self.language_project(directory, language)
                for version, reason in cases:
                    with self.subTest(language=language, version=version):
                        (root / ".wbc.json").write_text(json.dumps({"schema_version": version}))
                        result = self.prepare(root, language)
                        self.assertEqual((result["exit_code"], result["verdict"]), (2, "incomplete"))
                        self.assertEqual(result["gaps"][0]["reason"], reason)

    def structure_selection(self, language):
        if language == "go":
            profile, scope = "go-http-servemux", {"resources": "internal/httpapi", "router": "router/routes.go"}
        else:
            profile, scope = "rust-cargo-library", {"resources": "src/endpoints"}
        return {"id": "repository-structure", "version": "1.0.0", "profile": profile, "scope": scope}

    def test_schema2_resolves_first_resource_and_preserves_baseline(self):
        exception = {"scope": ".", "exclude": True, "reason": "Declared project scope"}
        for language in ("go", "rust"):
            with tempfile.TemporaryDirectory() as directory:
                root = self.language_project(directory, language)
                selection = self.structure_selection(language)
                for optional in ({}, {"rulesets": []}, {"rulesets": [selection]}):
                    with self.subTest(language=language, optional=optional):
                        policy = {"schema_version": 2, "exceptions": {"DOC-01": exception}, **optional}
                        (root / ".wbc.json").write_text(json.dumps(policy))
                        result = self.prepare(root, language)
                        self.assertEqual(result["exit_code"], 0, result["gaps"])
                        self.assertEqual(result["configuration"], policy)
                        baseline = [r for r in result["obligations"] if r["pack_id"] == result["pack"]["id"]]
                        assert_baseline_duties(self, {**result, "obligations": baseline}, language, policy["exceptions"])
                        structure = [r["id"] for r in result["obligations"] if r["pack_id"] == selection["id"]]
                        self.assertEqual(structure, ["STRUCT-01", "STRUCT-02", "STRUCT-03"]
                                         if optional.get("rulesets") else [])
                        scope_gaps = [g for g in result["gaps"] if "ruleset" in g]
                        expected = [{"ruleset": selection, "reason": "Cargo is unavailable for member discovery"}]
                        self.assertEqual(scope_gaps, expected if structure and language == "rust" else [])
                        self.assertFalse((root / selection["scope"]["resources"]).exists())

    def test_go_first_resource_paths_respect_the_router_file(self):
        cases = (("internal/api", "internal/api", 2),
                 ("internal/router.go/resources", "internal/router.go", 2),
                 ("./internal/api", "internal//api", 2),
                 ("internal/api", "internal/api/routes.go", 0))
        for resources, router, expected in cases:
            with self.subTest(resources=resources, router=router), tempfile.TemporaryDirectory() as directory:
                root = self.language_project(directory, "go")
                selection = self.structure_selection("go")
                selection["scope"] = {"resources": resources, "router": router}
                (root / ".wbc.json").write_text(json.dumps({"schema_version": 2, "rulesets": [selection]}))
                before = set(root.rglob("*"))
                result = self.prepare(root, "go")
                self.assertEqual(result["exit_code"], expected, result["gaps"])
                if expected == 2:
                    reason = result["gaps"][0]["reason"]
                    self.assertIn(f"resources directory '{resources}'", reason)
                    self.assertIn(f"router file '{router}'", reason)
                self.assertEqual(set(root.rglob("*")), before)

    def test_schema2_rejects_invalid_selections_before_evaluation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.language_project(directory, "go")
            selection = self.structure_selection("go")
            scope = selection["scope"]
            # .git is outside the source inventory. The resolver must catch this escape itself.
            (root / ".git").mkdir()
            (root / ".git/link").symlink_to(root.parent)
            cases = [
                ({"rulesets": {}}, "must be a list"),
                ({"rulesets": [selection, selection]}, "Duplicate ruleset"),
                ({"rulesets": [{**selection, "id": "unregistered"}]}, "Unknown built-in ruleset"),
                ({"rulesets": [{**selection, "version": "latest"}]}, "Unsupported pinned version"),
                ({"rulesets": [{**selection, "profile": "unknown"}]}, "Unknown profile"),
                ({"rulesets": [self.structure_selection("rust")]}, "requires rust"),
                ({"rulesets": [{**selection, "scope": {"resources": "internal"}}]}, "scope fields"),
                ({"rulesets": [{**selection, "scope": {**scope, "router": "/outside"}}]}, "inside the project"),
                ({"rulesets": [{**selection, "scope": {**scope, "resources": "../new"}}]}, "inside the project"),
                ({"rulesets": [{**selection, "scope": {**scope, "router": ".git/link/new.go"}}]}, "outside the project"),
                ({"rulesets": [{**selection, "scope": {**scope, "resources": "go.mod"}}]}, "directory"),
                ({"rulesets": [selection], "language": "rust"}, "Selected language differs"),
                ({"rulesets": [selection], "exceptions": {"STRUCT-01": {}}}, "Unknown exception rule"),
                ({"schema_version": 1, "rulesets": [selection]}, "Unsupported configuration fields"),
            ]
            for fields, reason in cases:
                with self.subTest(fields=fields):
                    (root / ".wbc.json").write_text(json.dumps({"schema_version": 2, **fields}))
                    result = self.prepare(root, "go")
                    self.assertEqual(result["exit_code"], 2)
                    self.assertIn(reason, result["gaps"][0]["reason"])
                    self.assertNotIn("pack", result)

    def test_schema1_rejects_rule_ids_from_the_other_language(self):
        for language, foreign in (("go", "ASYNC-01"), ("rust", "CTX-01")):
            with self.subTest(language=language), tempfile.TemporaryDirectory() as directory:
                root = self.language_project(directory, language)
                exception = {"scope": ".", "reason": "Declared scope", "exclude": True}
                check = {"id": "probe", "argv": ["probe"], "phase": "early", "rule_ids": [foreign]}
                for field, value in (("exceptions", {foreign: exception}), ("checks", [check])):
                    with self.subTest(field=field):
                        (root / ".wbc.json").write_text(json.dumps({"schema_version": 1, field: value}))
                        result = self.prepare(root, language)
                        self.assertEqual((result["exit_code"], result["verdict"]), (2, "incomplete"))
                        self.assertIn("rule", result["gaps"][0]["reason"].lower())

    def test_both_pack_exceptions_keep_every_original_definition(self):
        for language, count in (("go", 30), ("rust", 21)):
            with self.subTest(language=language), tempfile.TemporaryDirectory(prefix="wbc-packaged-exception-") as directory:
                root = self.language_project(directory, language)
                exception = {"scope": ".", "reason": "Declared qualification fixture scope", "exclude": True}
                policy = {"schema_version": 1, "language": language, "exceptions": {"DOC-01": exception}}
                for selected in (None, policy):
                    with self.subTest(policy="schema 1" if selected else "absent"):
                        if selected:
                            (root / ".wbc.json").write_text(json.dumps(selected))
                        result = self.prepare(root, language)
                        self.assertEqual(result["exit_code"], 0, result["gaps"])
                        rows = result["obligations"]
                        self.assertEqual(len(rows), count)
                        assert_baseline_duties(self, result, language, selected["exceptions"] if selected else {})
                        self.assertEqual(context_value({"guidance": result})["guidance"]["obligations"], rows)
                        self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)

    def test_current_failed_incomplete_stale_and_operational_results(self):
        cases = {
            "clean": ("pass", "pass", False, False, 0, True),
            "source_failure": ("violation", "pass", False, False, 1, True),
            "incomplete": ("unknown", "unknown", False, False, 2, False),
            "mixed": ("violation", "unknown", False, False, 1, False),
            "stale": ("violation", "unknown", True, False, 2, False),
            "operational": ("pass", "pass", False, True, 2, False),
        }
        for case, (first, rest, stale, operational, code, complete) in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory(prefix="wbc-surfaces-") as directory:
                base = Path(directory)
                root = base / "project"
                root.mkdir()
                (root / "go.mod").write_text("module example.test/surface\n\ngo 1.22\n")
                source = root / "value.go"
                source.write_text("package surface\n")
                def execute(action, *args):
                    if stale:
                        source.write_text("package changed\n")
                    return {"status": first if action == "format" else rest,
                            "reason": "Qualification " + case}
                with patch("wbc.providers.go.identities", return_value={}), \
                     patch("wbc.providers.go.scope", return_value=({"selection": "protocol"}, [])), \
                     patch("wbc.providers.go.execute", side_effect=execute):
                    if operational:
                        (root / ".wbc.json").write_text("invalid JSON")
                    result = operate("check", root, "go", state=base / "state")
                self.assertEqual(result["exit_code"], code)
                self.assertEqual(result["assessment_complete"], complete)
                self.assertEqual(bool(result["findings"]), case in ("source_failure", "mixed"))
                if stale or operational:
                    self.assertFalse(result["findings"])
                if case == "mixed":
                    self.assertTrue(result["gaps"])
                projected = context_value({"current": result})["current"]
                for field in ("requested_scope", "findings", "gaps", "full_policy_acceptance",
                              "assessment_complete", "freshness", "exit_code", "semantic_status"):
                    if field in result:
                        self.assertEqual(projected[field], result[field], field)
                arguments = ["check", "--project", str(root), "--language", "go"]
                for as_json in (False, True):
                    stream = io.StringIO()
                    with patch("wbc.cli.operate", return_value=result), contextlib.redirect_stdout(stream):
                        returned = main(arguments + (["--json"] if as_json else []))
                    self.assertEqual(returned, code)
                    if as_json:
                        self.assertEqual(json.loads(stream.getvalue()), result)
                    else:
                        self.assertEqual(stream.getvalue().rstrip(), human(result))
                        self.assertIn(f"exit {code}", stream.getvalue())
                        self.assertIn("Full policy: " + result["full_policy_acceptance"]["verdict"], stream.getvalue())
                        for field, label in (("findings", "Finding"), ("gaps", "Gap")):
                            for row in result[field]:
                                self.assertIn(label + ": " + json.dumps(row, sort_keys=True), stream.getvalue())
