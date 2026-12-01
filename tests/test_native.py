"""Real language checks. Run with WBC_NATIVE_TESTS=1. No model or host trials."""
import json
import os
from pathlib import Path
import tempfile
import shutil
import signal
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from wbc.common import inventory, save
from wbc.core import operate


@unittest.skipUnless(os.environ.get("WBC_NATIVE_TESTS") == "1", "Set WBC_NATIVE_TESTS=1 for real tool checks")
class NativeTests(unittest.TestCase):
    def setUp(self):
        self.keep = os.environ.get("WBC_KEEP_TRIALS") == "1"
        self.temp = None if self.keep else tempfile.TemporaryDirectory(prefix="wbc-native-")
        self.base = Path(tempfile.mkdtemp(prefix="wbc-native-")) if self.keep else Path(self.temp.name)
        self.calls = 0
        self.state = self.base / "state"
        self.go = self.base / "go"
        self.go.mkdir()
        (self.go / "go.mod").write_text("module example.test/check\n\ngo 1.22\n")
        self.go_source = "package check\n\nfunc Value() int { return 42 }\n"
        (self.go / "value.go").write_text(self.go_source)
        (self.go / "value_test.go").write_text('package check\n\nimport "testing"\n\nfunc TestValue(t *testing.T) {\n\tif Value() != 42 {\n\t\tt.Fatal("wrong value")\n\t}\n}\n')
        self.rust = self.base / "rust"
        (self.rust / "src").mkdir(parents=True)
        (self.rust / "Cargo.toml").write_text('[package]\nname = "wbc-test"\nversion = "0.1.0"\nedition = "2021"\nrust-version = "1.75"\n')
        self.rust_source = "pub fn value() -> u32 {\n    42\n}\n\n#[test]\nfn test_value() {\n    assert_eq!(value(), 42);\n}\n"
        (self.rust / "src/lib.rs").write_text(self.rust_source)

    def tearDown(self):
        if self.temp:
            self.temp.cleanup()
        else:
            print(f"Retained native evidence: {self.base}")

    def call(self, language, op="check", **kwargs):
        result = operate(op, getattr(self, language), language, state=self.state, **kwargs)
        if self.keep:
            self.calls += 1
            save(self.base / f"observation-{self.calls}-{language}-{op}.json", result)
        return result

    def profile_cli(self):
        from wbc import __file__ as runtime
        entry = f"import sys; sys.path.insert(0, {str(Path(runtime).parents[1])!r}); from wbc.cli import main; sys.exit(main())"
        return [sys.executable, "-c", entry]

    def test_go_servemux_profile(self):
        from go_structure_trial import trial
        trial(self.profile_cli(), self.base)

    def test_go_resource_omitted_by_package_wildcard(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
                     "scope": {"resources": "resources", "router": "router/routes.go"}}
        save(self.go / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        resource = self.go / "resources/_credits"
        resource.mkdir(parents=True)
        (resource / "api.go").write_text("package credits\n\nimport \"net/http\"\n\n"
                                         "func Handle(http.ResponseWriter, *http.Request) {}\n")
        router = self.go / "router/routes.go"
        router.parent.mkdir()
        router.write_text('package router\nimport ("net/http"; "example.test/check/resources/_credits")\n'
                          'func Routes(mux *http.ServeMux) { mux.HandleFunc("GET /_credits", credits.Handle) }\n')
        subprocess.run(["gofmt", "-w", router], check=True)
        companion = resource / "api_test.go"
        for source, expected, code in (('import "testing"\n\nfunc TestResource(t *testing.T) {}\n', "pass", 0),
                                       ("", "violation", 1), ("var _ = missing\n", "unknown", 2)):
            with self.subTest(discovery=expected):
                companion.write_text("package credits_test\n" + ("\n" + source if source else ""))
                prepared = self.call("go", "prepare")
                self.assertEqual(prepared["structure_guidance"]["example"]["source"], "local" if code == 0 else "packaged")
                checked = self.call("go")
                retained = self.call("go", "status")
                self.assertEqual(checked["exit_code"], code, checked["findings"])
                self.assertEqual(retained["exit_code"], code)
                self.assertEqual(checked["obligations"][-3:], retained["obligations"][-3:])
                self.assertEqual([r["deterministic_status"] for r in checked["obligations"][-3:]], ["pass", expected, "pass"])
                check = next(c for c in checked["checks"] if c["id"] == "go-servemux")
                receipt, = check["resource_receipts"]
                self.assertIn("./resources/_credits", receipt["argv"])
                if expected == "pass":
                    self.assertIn("TestResource", checked["obligations"][-2]["reason"])
                    Path(receipt["stdout"]).write_text("changed")
                    invalid = self.call("go", "status")
                    self.assertEqual(invalid["exit_code"], 2)
                    self.assertFalse(invalid["findings"])
                    self.assertTrue(any(receipt["stdout"] in gap["reason"] for gap in invalid["gaps"]))

    def test_go_dependency_only_router(self):
        router = self.go / "_transport/routes.go"
        resource = self.go / "features/credits"
        router.parent.mkdir()
        resource.mkdir(parents=True)
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
                     "scope": {"resources": "features", "router": "_transport/routes.go"}}
        save(self.go / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        router.write_text('package transport\nimport ("net/http"; "example.test/check/features/credits")\n'
                          'func Routes() *http.ServeMux { mux := new(http.ServeMux)\n'
                          'mux.HandleFunc("GET /credits", credits.Handle)\nreturn mux }\n')
        entry = resource / "api.go"
        entry.write_text('package credits\nimport "net/http"\nfunc Handle(http.ResponseWriter, *http.Request) {}\n')
        (resource / "api_test.go").write_text('package credits\nimport "testing"\nfunc TestCredits(t *testing.T) {}\n')
        app = self.go / "app.go"
        app.write_text('package check\nimport "example.test/check/_transport"\nvar Routes = transport.Routes\n')
        subprocess.run(["gofmt", "-w", router, resource, app], check=True)
        listing = subprocess.check_output(["go", "list", "-deps", "-f",
            '{{if eq .ImportPath "example.test/check/_transport"}}{{.DepOnly}} {{.GoFiles}}{{end}}', "./..."],
            cwd=self.go, text=True)
        self.assertEqual(listing.strip(), "true [routes.go]")
        for case, code in (("active", 0), ("misplaced", 1), ("inactive", 2)):
            with self.subTest(case=case):
                if case == "misplaced":
                    entry.rename(resource / "handlers.go")
                    entry.write_text("package credits\n")
                elif case == "inactive":
                    app.unlink()
                prepared = self.call("go", "prepare")
                self.assertEqual(prepared["structure_guidance"]["example"]["source"], "local" if code == 0 else "packaged")
                checked = self.call("go")
                retained = self.call("go", "status")
                self.assertEqual(checked["exit_code"], code)
                self.assertEqual(retained["exit_code"], code)
                self.assertEqual(checked["obligations"][-3:], retained["obligations"][-3:])
                rows = checked["obligations"][-3:]
                expected = {"active": ["pass"] * 3, "misplaced": ["violation", "pass", "violation"],
                            "inactive": ["unknown"] * 3}
                self.assertEqual([row["deterministic_status"] for row in rows], expected[case])
                if case == "misplaced":
                    self.assertIn("features/credits/handlers.go", rows[-1]["observation"]["locations"])

    def test_rust_cargo_profile(self):
        from rust_structure_trial import trial
        trial(self.profile_cli(), self.base)

    def test_rust_integration_target_dependency_feature(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                     "scope": {"resources": "src/endpoints"}}
        options = {"members": ["wbc-test"], "features": ["local"]}
        save(self.rust / ".wbc.json", {"schema_version": 2, "rust": options, "rulesets": [selection]})
        entry = self.rust / "src/endpoints/credits/api.rs"
        entry.parent.mkdir(parents=True)
        entry.write_text("pub const VALUE: usize = 1;\n")
        (self.rust / "src/lib.rs").write_text("pub mod endpoints { pub mod credits { pub mod api; } }\n")
        flags = self.rust / "flags"
        (flags / "src").mkdir(parents=True)
        (flags / "src/lib.rs").write_text("")
        (flags / "Cargo.toml").write_text('[package]\nname="flags"\nversion="0.1.0"\nedition="2021"\n[features]\nhttp=[]\n')
        target = self.rust / "tests/credits_api.rs"
        target.parent.mkdir()
        target.write_text("".join(f"#[test]\nfn {name}() {{}}\n" for name in ("first", "second", "third")))
        manifest = self.rust / "Cargo.toml"
        config = (manifest.read_text() + '\n[[test]]\nname="credits_api"\nrequired-features=["flags/http", "local"]\n'
                  + '\n[features]\nlocal=[]\n'
                  + '\n[dependencies]\nflags={ path="flags", features=["http"] }\n')
        manifest.write_text(config)
        subprocess.run(["cargo", "fmt", "--all"], cwd=self.rust, check=True)
        listed = subprocess.check_output(["cargo", "test", "--offline", "-p", "wbc-test", "--features", "local", "--test", "credits_api",
                                          "--", "--list"], cwd=self.rust, text=True)
        self.assertIn("3 tests, 0 benchmarks", listed)
        enabled = self.call("rust")
        self.assertEqual(enabled["exit_code"], 0, enabled["findings"])
        duty = enabled["obligations"][-2]
        self.assertEqual(duty["deterministic_status"], "pass")
        self.assertIn("first, second, third", duty["reason"])

        def assert_discovery_failure(status, reason):
            checked = self.call("rust")
            retained = self.call("rust", "status")
            self.assertEqual(checked["evidence_path"], retained["evidence_path"])
            for result in (checked, retained):
                self.assertEqual(result["exit_code"], 1)
                duty = next(row for row in result["obligations"] if row["id"] == "STRUCT-02")
                self.assertEqual(duty["deterministic_status"], status)
                self.assertIn(reason, duty["reason"])
                findings = [f for f in result["findings"] if "STRUCT-02" in f["rule_ids"]]
                self.assertEqual(bool(findings), status == "violation")

        manifest.write_text(config.replace(', features=["http"]', ''))
        assert_discovery_failure("violation", "Cargo requires `flags/http`, `local`")
        manifest.write_text(config)
        for message in ("inventory unavailable",
                        "target `credits_api` in package `wbc-test` requires the features: `flags/http`, `local`"):
            with self.subTest(compiler_message=message):
                target.write_text(f'compile_error!("{message}");\n')
                assert_discovery_failure("unknown", f"Compiler error while building tests/credits_api.rs: {message}")

    def test_rust_layout_descriptor_selects_the_entry_module(self):
        from wbc import __file__ as runtime
        variant = self.base / "runtime"
        package = variant / "wbc"
        shutil.copytree(Path(runtime).parent, package, ignore=shutil.ignore_patterns("__pycache__"))
        descriptor = package / "rulesets/repository_structure/rust-cargo-library.json"
        layout = json.loads(descriptor.read_text())
        self.assertEqual(layout["entry"], "api.rs")
        layout["entry"] = "endpoint.rs"
        save(descriptor, layout)
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                     "scope": {"resources": "src/endpoints"}}
        save(self.rust / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        entry = Path("src/endpoints/credits/endpoint.rs")
        (self.rust / entry.parent).mkdir(parents=True)
        (self.rust / entry).write_text("pub const VALUE: usize = 1;\n")
        (self.rust / "src/lib.rs").write_text("pub mod endpoints;\n")
        (self.rust / "src/endpoints/mod.rs").write_text('#[path = "credits/endpoint.rs"]\npub mod credits;\n')
        (self.rust / "tests").mkdir()
        (self.rust / "tests/credits_api.rs").write_text(
            "#[test]\nfn credits() {\n    assert_eq!(wbc_test::endpoints::credits::VALUE, 1);\n}\n")
        subprocess.run(["cargo", "test", "--offline"], cwd=self.rust, check=True, capture_output=True)
        args = ["--language", "rust", "--project", str(self.rust), "--state", str(self.state), "--json"]
        cli = [sys.executable, "-m", "wbc"]
        prepared = json.loads(subprocess.check_output([*cli, "prepare", *args], cwd=variant))
        guidance = prepared["structure_guidance"]
        self.assertEqual(guidance["entry"], "src/endpoints/<resource>/endpoint.rs")
        self.assertEqual((guidance["example"]["source"], guidance["example"]["entry"]), ("local", str(entry)))
        checked = json.loads(subprocess.check_output([*cli, "check", *args], cwd=variant))
        self.assertEqual([r["deterministic_status"] for r in checked["obligations"][-3:]], ["pass"] * 3)
        self.assertIn(str(entry), checked["obligations"][-1]["observation"]["locations"])

    def test_rust_item_macro_cfg_and_sibling_order(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                     "scope": {"resources": "src/endpoints"}}
        save(self.rust / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        entry = Path("src/endpoints/credits/api.rs")
        other = entry.with_name("handlers.rs")
        companion = Path("tests/credits_api.rs")
        (self.rust / entry.parent).mkdir(parents=True)
        (self.rust / companion.parent).mkdir()
        for source in (entry, other):
            (self.rust / source).write_text("pub const VALUE: u8 = 7;\n")
        (self.rust / companion).write_text("#[test]\nfn resource() {\n    assert_eq!(wbc_test::endpoints::credits::api::VALUE, 7);\n}\n")
        (self.rust / "src/lib.rs").write_text("pub mod endpoints;\n")
        credits = "pub mod credits;\n"
        definition = "macro_rules! nothing {\n    () => {};\n}\n"
        active = definition + "nothing!();\n"
        disabled = "#[cfg(any())]\n#[cfg_attr(all(), allow(dead_code))]\nmissing_macro!();\n"
        cases = [
            ("clean", credits, False, False),
            ("inactive", "#[cfg(any())]\nmissing_macro!();\n" + credits, False, False),
            ("inactive qualified", "#[cfg(any())]\ncrate::missing![\n    mod decoy;\n];\n" + credits, False, False),
            ("inactive stacked", disabled + credits, False, False),
            ("inactive first", disabled + credits, True, False),
            ("inactive last", credits + disabled, True, False),
            ("active conforming", definition + "nothing! {}\n" + credits, False, True),
            ("active first", active + credits, True, True),
            ("active last", credits + active, True, True),
        ]
        for label, code, misplaced, macro_gap in cases:
            with self.subTest(label=label):
                (self.rust / "src/endpoints/mod.rs").write_text(code)
                override = '#[path = "handlers.rs"]\n' if misplaced else ""
                (self.rust / entry.with_name("mod.rs")).write_text(override + "pub mod api;\n")
                prepared = self.call("rust", "prepare")
                self.assertEqual(prepared["exit_code"], 0)
                example = prepared["structure_guidance"]["example"]
                self.assertEqual(example["source"], "packaged" if misplaced else "local")
                if not misplaced:
                    self.assertEqual((example["entry"], example["companion"]), (str(entry), str(companion)))

                checked = self.call("rust", phase="full")
                retained = self.call("rust", "status")
                expected = 1 if misplaced else 2 if macro_gap else 0
                self.assertEqual(checked["exit_code"], expected, checked["gaps"])
                self.assertEqual(retained["exit_code"], checked["exit_code"])
                self.assertEqual(checked["assessment_complete"], not macro_gap)
                self.assertEqual(retained["assessment_complete"], not macro_gap)
                self.assertEqual(retained["evidence_path"], checked["evidence_path"])
                for result in (checked, retained):
                    self.assertEqual(result["freshness"], "current")
                    rows = [r for r in result["obligations"] if r["pack_id"] == selection["id"]]
                    duties = [r["deterministic_status"] for r in rows]
                    gaps = [g for g in result["gaps"] if g.get("pack_id") == selection["id"]]
                    if not macro_gap:
                        self.assertEqual(duties, ["violation", "pass", "violation"] if misplaced else ["pass"] * 3)
                        self.assertEqual(gaps, [])
                    else:
                        self.assertEqual(duties, ["violation", "unknown", "violation"] if misplaced else ["unknown"] * 3)
                        self.assertCountEqual([g["rule_ids"] for g in gaps], [[r["id"]] for r in rows])
                        for gap in gaps:
                            self.assertIn("nothing!", gap["reason"])
                    findings = [(f["rule_ids"], f["locations"]) for f in result["findings"]]
                    self.assertCountEqual(findings, [([rule], [str(entry), str(other)])
                                                     for rule in ("STRUCT-01", "STRUCT-03")] if misplaced else [])

    def test_rust_unicode_resources_and_sibling_order(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                     "scope": {"resources": "src/endpoints"}}
        save(self.rust / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        helper = "pub mod café {}\n"
        for name, spelling in (("credits", "credits"), ("café", "r#cafe\u0301")):
            project = self.base / name
            shutil.copytree(self.rust, project)
            resource = Path("src/endpoints") / name
            (project / resource).mkdir(parents=True)
            for filename in ("api.rs", "handlers.rs"):
                (project / resource / filename).write_text("pub const VALUE: u8 = 7;\n")
            (project / "tests").mkdir()
            companion = Path("tests") / f"{name}_api.rs"
            (project / companion).write_text(
                f"#[test]\nfn resource() {{\n    assert_eq!(wbc_test::endpoints::{name}::api::VALUE, 7);\n}}\n")
            for misplaced in (False, True):
                override = '        #[path = "handlers.rs"]\n' if misplaced else ""
                endpoints = (f"pub mod endpoints {{\n    pub mod {spelling} {{\n"
                             f"{override}        pub mod api;\n    }}\n}}\n")
                for order, code in (("before", helper + endpoints), ("after", endpoints + helper)):
                    with self.subTest(name=name, misplaced=misplaced, order=order):
                        (project / "src/lib.rs").write_text(code)
                        prepared = operate("prepare", project, "rust", state=self.state)
                        example = prepared["structure_guidance"]["example"]
                        self.assertEqual(example["source"], "packaged" if misplaced else "local")
                        if not misplaced:
                            self.assertEqual((example["entry"], example["companion"]),
                                             (str(resource / "api.rs"), str(companion)))
                        checked = operate("check", project, "rust", phase="full", state=self.state)
                        retained = operate("status", project, "rust", state=self.state)
                        self.assertEqual(checked["exit_code"], int(misplaced), checked["gaps"])
                        self.assertEqual(retained["exit_code"], checked["exit_code"])
                        for result in (checked, retained):
                            duties = result["obligations"][-3:]
                            self.assertEqual([r["deterministic_status"] for r in duties],
                                             ["violation", "pass", "violation"] if misplaced else ["pass"] * 3)
                            if misplaced:
                                self.assertIn(str(resource / "handlers.rs"), duties[-1]["observation"]["locations"])

    def rust_resource_fixture(self, name):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                     "scope": {"resources": "src/endpoints"}}
        save(self.rust / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        entry = self.rust / "src/endpoints" / name / "api.rs"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text("pub const VALUE: u8 = 7;\n")
        (self.rust / "src/lib.rs").write_text(f"pub mod endpoints {{\n    pub mod {name} {{\n        pub mod api;\n    }}\n}}\n")
        (self.rust / "tests").mkdir()
        (self.rust / "tests" / f"{name}_api.rs").write_text(
            f"#[test]\nfn resource() {{\n    assert_eq!(wbc_test::endpoints::{name}::api::VALUE, 7);\n}}\n")
        return entry

    def test_rust_resource_directory_spelling(self):
        decomposed = self.rust / "src/endpoints/cafe\u0301"
        decomposed.mkdir(parents=True)
        entry = self.rust_resource_fixture("café")
        aliases = entry.parent.samefile(decomposed)
        check = self.call("rust")
        retained = self.call("rust", "status")
        self.assertEqual(check["exit_code"], 0 if aliases else 1)
        self.assertEqual(check["obligations"][-3:], retained["obligations"][-3:])
        if aliases:
            self.assertEqual([r["deterministic_status"] for r in check["obligations"][-3:]], ["pass"] * 3)
        else:
            self.assertEqual([r["deterministic_status"] for r in check["obligations"][-3:]], ["violation"] * 3)
            self.assertTrue(all("cafe\u0301" in f["trigger"] for f in check["findings"]))

    def test_rust_entry_attribute_boundary(self):
        entry = self.rust_resource_fixture("credits")
        for attribute, expected in (("#![allow(dead_code)]", "pass"),
                                    ("#![cfg_attr(all(), allow(dead_code))]", "unknown")):
            with self.subTest(attribute=attribute):
                entry.write_text(attribute + "\n#[derive(Debug)]\npub struct Marker;\npub const VALUE: u8 = 7;\n")
                cargo = subprocess.run(["cargo", "test", "--offline", "--test", "credits_api"], cwd=self.rust,
                                       check=True, capture_output=True, text=True)
                self.assertIn("test resource ... ok", cargo.stdout)
                prepared = self.call("rust", "prepare")
                checked = self.call("rust")
                retained = self.call("rust", "status")
                self.assertEqual(prepared["structure_guidance"]["example"]["source"],
                                 "local" if expected == "pass" else "packaged")
                self.assertEqual(checked["exit_code"], 0 if expected == "pass" else 2)
                self.assertEqual(retained["exit_code"], 0 if expected == "pass" else 2)
                self.assertEqual(checked["obligations"][-3:], retained["obligations"][-3:])
                self.assertEqual([r["deterministic_status"] for r in checked["obligations"][-3:]],
                                 ["pass", "pass", expected])

    def test_rust_derive_keeps_independent_endpoint_declarations(self):
        entry = self.rust_resource_fixture("credits")
        library = self.rust / "src/lib.rs"
        valid = library.read_text()
        entry.with_name("handlers.rs").write_text(entry.read_text())
        misplaced = valid.replace("        pub mod api;", '        #[path = "handlers.rs"]\n        pub mod api;')
        for inside, code in ((False, valid), (False, misplaced), (True, misplaced)):
            indent = "    " if inside else ""
            helper = f"{indent}#[derive(Debug)]\n{indent}pub struct Marker;\n"
            for first in (True, False):
                with self.subTest(inside=inside, misplaced=code == misplaced, first=first):
                    if inside:
                        prefix, body = code.split("\n", 1)
                        body = body.removesuffix("}\n")
                        source = prefix + "\n" + (helper + body if first else body + helper) + "}\n"
                    else:
                        source = helper + code if first else code + helper
                    library.write_text(source)
                    prepared = self.call("rust", "prepare")
                    checked = self.call("rust")
                    retained = self.call("rust", "status")
                    self.assertEqual(prepared["structure_guidance"]["example"]["source"], "local" if code == valid else "packaged")
                    self.assertEqual(checked["exit_code"], 0 if code == valid else 1)
                    self.assertEqual(retained["exit_code"], 0 if code == valid else 1)
                    self.assertEqual(checked["obligations"][-3:], retained["obligations"][-3:])
                    for result in (checked, retained):
                        findings = [f for f in result["findings"] if f.get("pack_id") == "repository-structure"]
                        self.assertCountEqual([f["rule_ids"] for f in findings],
                                              [] if code == valid else [["STRUCT-01"], ["STRUCT-03"]])
                        for finding in findings:
                            self.assertIn("src/endpoints/credits/handlers.rs", finding["locations"])
                        gaps = [g["reason"] for g in result["gaps"] if g.get("pack_id") == "repository-structure"]
                        self.assertEqual(bool(gaps), inside)
                        self.assertTrue(all("derive" in g for g in gaps))

    def test_rust_const_generic_helper_boundary(self):
        entry = self.rust_resource_fixture("credits")
        library = self.rust / "src/lib.rs"
        endpoints = library.read_text()
        # Include a nested generic and a function pointer in the same parameter list.
        helpers = ("pub struct Plain<const N: usize = { 1 + 2 }>;\n"
                   "#[derive(Debug)]\npub struct Marker<F = Option<fn() -> u8>, const N: usize = { 1 + 2 }> {\n"
                   "    pub value: Option<F>,\n}\n"
                   "pub type Three = Plain<{ 1 + 2 }>;\n"
                   "impl Plain<{ 1 + 2 }> { pub const VALUE: usize = 3; }\n"
                   "pub trait Info<const N: usize = { 1 + 2 }> {}\n"
                   "pub const COUNT: usize = { let one = 1; one + 2 } + 4;\n"
                   "pub static TOTAL: usize = { let one = 1; one + 2 } + 4;\n"
                   "pub fn marker() -> Plain<{ 1 + 2 }> { Plain }\n"
                   "pub const fn const_marker() -> Plain<{ 1 + 2 }> { Plain }\n"
                   "macro_rules! marker_type { () => { Three }; }\n"
                   "pub fn from_macro() -> marker_type! {} { Plain }\n"
                   "pub fn never() -> ! { panic!() }\n")
        for misplaced in (False, True):
            if misplaced:
                entry.rename(entry.with_name("handlers.rs"))
                entry.write_text("// unused placeholder\n")
                endpoints = endpoints.replace("        pub mod api;", '        #[path = "handlers.rs"]\n        pub mod api;')
            for first in (True, False):
                with self.subTest(misplaced=misplaced, first=first):
                    library.write_text(helpers + endpoints if first else endpoints + helpers)
                    subprocess.run(["cargo", "fmt", "--all"], cwd=self.rust, check=True)
                    prepared = self.call("rust", "prepare")
                    checked = self.call("rust")
                    retained = self.call("rust", "status")
                    self.assertEqual(prepared["structure_guidance"]["example"]["source"], "packaged" if misplaced else "local")
                    self.assertEqual(checked["exit_code"], 1 if misplaced else 0)
                    self.assertEqual(retained["exit_code"], checked["exit_code"])
                    self.assertEqual(checked["obligations"][-3:], retained["obligations"][-3:])
                    self.assertEqual([r["deterministic_status"] for r in checked["obligations"][-3:]],
                                     ["violation", "pass", "violation"] if misplaced else ["pass"] * 3)

    def test_servemux_pattern_bytes_and_handler_identity(self):
        selection = {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
                     "scope": {"resources": "features", "router": "transport/routes.go"}}
        save(self.go / ".wbc.json", {"schema_version": 2, "rulesets": [selection]})
        resource = self.go / "features/credits"
        resource.mkdir(parents=True)
        (resource / "api.go").write_text('package credits\nimport "net/http"\nfunc Handle(w http.ResponseWriter, r *http.Request) {}\n')
        (resource / "api_test.go").write_text('package credits\nimport "testing"\nfunc TestCredits(t *testing.T) {}\n')
        router = self.go / "transport/routes.go"
        router.parent.mkdir()
        cases = [
            ("ordinary", 'mux.HandleFunc("GET /credits", credits.Handle)', None),
            ("trailing space", 'mux.HandleFunc("GET /credits ", credits.Handle)', 'path "/credits "'),
            ("encoded segment", 'mux.HandleFunc("GET /cred%69ts", credits.Handle)', 'path "/cred%69ts"'),
            ("method separator", r'mux.HandleFunc("GET\t  /credits", credits.Handle)', None),
            ("parenthesized handler", 'mux.HandleFunc("GET /credits", ((credits.Handle)))', None),
            ("parenthesized method", '(mux.HandleFunc)("GET /credits", credits.Handle)', None),
            ("function variable", 'mux.HandleFunc("GET /credits", (indirect))', "Unresolved direct handler"),
            ("method variable", 'register := mux.HandleFunc\n(register)("GET /credits", credits.Handle)',
             "Unsupported router call"),
            ("shadowed new", 'new := mux.HandleFunc\nnew("GET /credits", credits.Handle)',
             "Unsupported router call"),
        ]
        for label, registration, gap in cases:
            with self.subTest(label=label):
                router.write_text('package transport\nimport ("net/http"; "example.test/check/features/credits")\n'
                                  'var indirect = credits.Handle\nfunc Routes() *http.ServeMux { mux := http.NewServeMux()\n'
                                  f'{registration}\nreturn mux\n}}\n')
                subprocess.run(["gofmt", "-w", str(resource), str(router)], check=True)
                prepared = self.call("go", "prepare")
                self.assertEqual(prepared["exit_code"], 0)
                example = prepared["structure_guidance"]["example"]
                self.assertEqual(example["source"], "packaged" if gap else "local")
                checked = self.call("go")
                self.assertEqual(checked["exit_code"], 2 if gap else 0, checked["gaps"])
                route = next(r for r in checked["obligations"] if r["id"] == "STRUCT-03")
                retained = self.call("go", "status")
                self.assertEqual(retained["obligations"][-3:], checked["obligations"][-3:])
                self.assertEqual(route["deterministic_status"], "unknown" if gap else "pass")
                if gap:
                    self.assertIn(gap, route["reason"])
                else:
                    self.assertIn("features/credits/api.go", route["observation"]["locations"])

    def test_clean_tools_are_not_semantic_acceptance(self):
        for lang, names in (("go", ["format", "vet", "tests", "race"]), ("rust", ["format", "clippy", "tests"])):
            with self.subTest(language=lang):
                before = inventory(getattr(self, lang), lang)
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 0, result)
                self.assertEqual([c["id"] for c in result["checks"]], names)
                self.assertTrue(all(c["status"] == "pass" for c in result["checks"]))
                self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)
                self.assertEqual(self.call(lang, "status")["exit_code"], 0)
                self.assertEqual(before, inventory(getattr(self, lang), lang))
                if lang == "rust":
                    self.assertTrue(result["checks"][1].get("generated_lockfile"))
                else:
                    self.assertTrue(result["checks"][1]["input_scope"]["packages"])

    def test_format_failure_plus_unavailable_project_check(self):
        for lang, name, text in (("go", "value.go", "package check\nfunc Value()int{return 42}\n"),
                                 ("rust", "src/lib.rs", "pub fn value()->u32{42}\n")):
            with self.subTest(language=lang):
                root = getattr(self, lang)
                (root / name).write_text(text)
                format_rule = "FMT-01" if lang == "go" else "API-01"
                save(root / ".wbc.json", {"schema_version": 1, "exceptions": {
                    format_rule: {"scope": ".", "reason": "Exercise the whole-root semantic exclusion", "exclude": True}},
                    "checks": [{"id": "unavailable", "argv": ["wbc-absent-checker"],
                                "phase": "full", "rule_ids": ["DEP-01"]}]})
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 1, result)
                self.assertFalse(result["assessment_complete"])
                self.assertEqual(result["checks"][0]["status"], "violation")
                self.assertEqual(result["checks"][-1]["status"], "unknown")
                self.assertTrue(any(f["check_id"] == "format" and f["rule_ids"] == [format_rule]
                                    for f in result["findings"]))
                row = next(r for r in result["obligations"] if r["id"] == format_rule)
                self.assertEqual(row["semantic_status"], "excluded")
                self.assertEqual(self.call(lang, "status")["exit_code"], 1)
                (root / "new-input.txt").write_text("shell write")
                stale = self.call(lang, "status")
                self.assertEqual(stale["exit_code"], 2)
                self.assertFalse(stale["findings"])

    def test_cli_custom_check_phase_attribution_and_policy_change(self):
        for lang, rule in (("go", "CTX-01"), ("rust", "ASYNC-02")):
            with self.subTest(language=lang):
                root = getattr(self, lang)
                exit_three = [sys.executable, "-c", "raise SystemExit(3)"]
                policy = {"schema_version": 1, "checks": [
                    {"id": "early-probe", "phase": "early", "rule_ids": [rule],
                     "argv": [sys.executable, "-c", "pass"]},
                    {"id": "contract", "phase": "full", "rule_ids": [rule],
                     "argv": exit_three, "source_failure_codes": [3]},
                    {"id": "unclassified", "phase": "full", "rule_ids": ["DEP-01"], "argv": exit_three},
                ]}
                save(root / ".wbc.json", policy)

                def cli(operation, *options, expected):
                    command = [sys.executable, "-m", "wbc", operation, "--project", str(root),
                               "--language", lang, "--state", str(self.state), *options]
                    process = subprocess.run(command, capture_output=True, text=True, timeout=180)
                    self.assertEqual(process.returncode, expected, process.stderr or process.stdout)
                    if "--json" not in options:
                        return process.stdout
                    result = json.loads(process.stdout)
                    self.assertEqual(result["exit_code"], expected)
                    return result

                early = cli("check", "--phase", "early", "--json", expected=0)
                builtins = ["format", "vet", "tests", "race"] if lang == "go" else ["format", "clippy", "tests"]
                self.assertCountEqual([c["id"] for c in early["checks"]], builtins[:2] + ["early-probe"])
                full = cli("check", "--phase", "full", "--json", expected=1)
                checks = {c["id"]: c for c in full["checks"]}
                self.assertCountEqual(checks, builtins + ["early-probe", "contract", "unclassified"])
                for name in builtins + ["early-probe"]:
                    self.assertEqual(checks[name]["status"], "pass")
                self.assertEqual(checks["contract"]["status"], "violation")
                self.assertEqual(checks["unclassified"]["status"], "unknown")
                finding, = full["findings"]
                self.assertEqual((finding["check_id"], finding["rule_ids"], finding["scope"],
                                  finding["pack_id"], finding["pack_version"]),
                                 ("contract", [rule], ".", f"write-better-{lang}-baseline", "1.1.0"))
                status = cli("status", "--json", expected=1)
                self.assertFalse(status["assessment_complete"])
                self.assertEqual(status["verdict"], "failed")
                self.assertEqual(status["findings"], [finding])
                gap, = [gap for gap in status["gaps"] if gap.get("check_id") == "unclassified"]
                self.assertEqual(gap["rule_ids"], ["DEP-01"])
                rendered = cli("status", expected=1)
                self.assertIn("status: failed (exit 1)", rendered)
                self.assertIn("Assessment complete: False", rendered)
                for item in status["gaps"]:
                    self.assertIn("Gap: " + json.dumps(item, sort_keys=True), rendered)

                del policy["checks"][1]["source_failure_codes"]
                save(root / ".wbc.json", policy)
                stale = cli("status", "--json", expected=2)
                self.assertEqual(stale["freshness"], "stale")
                self.assertFalse(stale["findings"])

    def test_actual_test_failures_and_compiler_diagnostics(self):
        (self.go / "value.go").write_text(self.go_source.replace("42", "41"))
        (self.rust / "src/lib.rs").write_text(self.rust_source.replace("    42", "    41"))
        for lang in ("go", "rust"):
            with self.subTest(language=lang):
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 1, result)
                tests = next(c for c in result["checks"] if c["id"] == "tests")
                self.assertEqual(tests["status"], "violation", tests)
        (self.go / "value.go").write_text("package check\n\nfunc Value() int { return missing }\n")
        (self.rust / "src/lib.rs").write_text("pub fn value() -> u32 {\n    missing\n}\n")
        for lang in ("go", "rust"):
            result = self.call(lang)
            self.assertEqual(result["exit_code"], 1, result)
            self.assertTrue(any(c["status"] == "violation" for c in result["checks"][1:]))

    def test_rust_lint_attribution_and_existing_review_material(self):
        from wbc.core import load_policy
        from wbc.review_protocol import material
        source = self.rust / "src/lib.rs"
        # Defaults remain unchanged: absent docs are not a newly enabled failure.
        self.assertEqual(self.call("rust", phase="early")["exit_code"], 0)
        with (self.rust / "Cargo.toml").open("a") as stream:
            stream.write('\n[lints.rust]\nmissing_docs = "warn"\n'
                         '\n[lints.clippy]\ncast_possible_truncation = "warn"\n')
        cases = [
            ("pub fn value() -> u8 {\n    42\n}\n", "missing_docs", ["DOC-01"]),
            ("/// Convert a count.\npub fn value(v: u64) -> u8 {\n    v as u8\n}\n",
             "clippy::cast_possible_truncation", ["TYPE-02"]),
            ("/// Return the flag.\npub fn value(v: bool) -> bool {\n    v == true\n}\n",
             "clippy::bool_comparison", []),
            ("/// Return a value.\npub fn value() -> u8 {\n    missing\n}\n", "E0425", []),
        ]
        for text, code, rule_ids in cases:
            with self.subTest(code=code):
                source.write_text("//! Diagnostic fixture.\n" + text)
                before = inventory(self.rust, "rust")
                result = self.call("rust", phase="early")
                self.assertEqual(result["exit_code"], 1, result)
                findings = [f for f in result["findings"] if f.get("diagnostic_code") == code]
                self.assertTrue(findings, result)
                self.assertTrue(all(f["rule_ids"] == rule_ids for f in findings))
                self.assertTrue(all(f["locations"] and f["locations"][0].startswith("src/lib.rs:") for f in findings))
                self.assertEqual(self.call("rust", "status")["findings"], result["findings"])
                self.assertEqual(before, inventory(self.rust, "rust"))
        # A justified source exception still works, and a tool pass is not semantic acceptance.
        source.write_text('//! Diagnostic fixture.\n#[allow(clippy::cast_possible_truncation)]\n'
                          '/// Return the low byte as required by the protocol.\n'
                          'pub fn value(v: u64) -> u8 {\n    v as u8\n}\n')
        self.assertEqual(self.call("rust", "status")["exit_code"], 2)
        self.assertFalse(self.call("rust", "status")["findings"])
        result = self.call("rust")
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)
        policy, pack = load_policy(self.rust, "rust")
        request = material(result, policy, pack, "diagnostic-material-control", 2 * 1024 * 1024)
        self.assertEqual(len(request["obligations"]), 21)
        self.assertEqual(request["checks"], result["checks"])
        self.assertTrue(request["evidence_files"])

    def test_go_vet_json_attribution_and_mixed_failures(self):
        from go_lint_feasibility import CASES, make_project
        from wbc.core import load_policy
        from wbc.review_protocol import material
        allowed = {"lostcancel_defer", "lostcancel_transfer", "copylocks_pointer", "errorsas_good", "tag_scope"}
        unknown = {"missing_dependency", "mixed_setup"}
        mapped = {"lostcancel_bad": ("lostcancel", "CTX-01"),
                  "copylocks_used": ("copylocks", "CONC-01"),
                  "errorsas_bad": ("errorsas", "ERR-02")}
        for name in CASES:
            with self.subTest(case=name):
                self.go = make_project(self.base / ("vet-" + name), name)
                before = inventory(self.go, "go")
                result = self.call("go", phase="early")
                expected = 0 if name in allowed else 2 if name in unknown else 1
                self.assertEqual(result["exit_code"], expected, result)
                vet = next(c for c in result["checks"] if c["id"] == "vet")
                self.assertIn("-json", vet["receipt"]["argv"])
                self.assertEqual(vet["rule_ids"], [])
                findings = result["findings"]
                self.assertTrue(all(f["check_id"] == "vet" for f in findings))
                if name in mapped:
                    code, rid = mapped[name]
                    self.assertEqual(vet["receipt"]["exit_code"], 0)
                    self.assertTrue(findings)
                    self.assertTrue(all(f["diagnostic_code"] == code and f["rule_ids"] == [rid] for f in findings))
                if name == "multiple_packages":
                    self.assertEqual({f["diagnostic_code"] for f in findings}, {"lostcancel", "errorsas"})
                if name == "unrelated_printf":
                    self.assertTrue(all(f["diagnostic_code"] == "printf" and not f["rule_ids"] for f in findings))
                if name == "mixed_compiler":
                    self.assertEqual({f["diagnostic_code"] for f in findings}, {"lostcancel", None})
                    self.assertFalse(result["assessment_complete"])
                    self.assertTrue(result["gaps"])
                if name == "test_file":
                    self.assertTrue(any(f["locations"][0].startswith("case_test.go:") for f in findings))
                if name in unknown:
                    self.assertFalse(findings)
                self.assertEqual(self.call("go", "status")["findings"], findings)
                self.assertEqual(before, inventory(self.go, "go"))
                if name == "errorsas_good":
                    full = self.call("go")
                    self.assertEqual(full["exit_code"], 0, full)
                    self.assertEqual(full["full_policy_acceptance"]["exit_code"], 2)
                    policy, pack = load_policy(self.go, "go")
                    request = material(full, policy, pack, "go-diagnostic-material", 2 * 1024 * 1024)
                    self.assertEqual(len(request["obligations"]), 30)
                    self.assertEqual(request["checks"], full["checks"])
                    self.assertTrue(request["evidence_files"])
        self.go = self.base / "vet-tag_scope"
        save(self.go / ".wbc.json", {"schema_version": 1, "go": {"tags": ["extra"]}})
        tagged = self.call("go", phase="early")
        self.assertEqual(tagged["exit_code"], 1, tagged)
        self.assertEqual(tagged["findings"][0]["rule_ids"], ["ERR-02"])
        with (self.go / "case.go").open("a") as stream:
            stream.write("\n// Changed source binding.\n")
        stale = self.call("go", "status")
        self.assertEqual(stale["exit_code"], 2)
        self.assertFalse(stale["findings"])

    def test_missing_dependency_is_unknown(self):
        (self.go / "value.go").write_text('package check\n\nimport _ "example.invalid/no-module"\n\nfunc Value() int { return 42 }\n')
        with (self.rust / "Cargo.toml").open("a") as stream:
            stream.write('\n[dependencies]\nwbc_missing_dependency_xyz = "=0.0.1"\n')
        for lang in ("go", "rust"):
            result = self.call(lang)
            self.assertEqual(result["exit_code"], 2, result)
            self.assertFalse(result["findings"])
            self.assertTrue(any(c["status"] == "unknown" for c in result["checks"]))

    def test_missing_tools_and_invalid_configuration(self):
        for lang in ("go", "rust"):
            with self.subTest(language=lang), patch.dict(os.environ, {"PATH": ""}):
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 2, result)
                self.assertFalse(result["findings"])
            save(getattr(self, lang) / ".wbc.json", {"schema_version": 1, "timeout_seconds": -1})
            self.assertEqual(self.call(lang)["exit_code"], 2)

    def test_cli_review_sigterm_cleans_its_reviewer_group(self):
        # Synthetic Codex events exercise the real CLI and real Go prerequisites.
        bin_dir = self.base / "bin"
        bin_dir.mkdir()
        ready = self.base / "reviewer-ready.json"
        script = bin_dir / "codex"
        script.write_text("#!" + sys.executable + "\n" +
            "import json,os,pathlib,shlex,subprocess,sys,time\n" +
            "sys.stdin.read()\n" +
            "payload={'session_id':'signal-fixture','turn_id':'turn','model':os.environ['WBC_REVIEW_MODEL'],'hook_event_name':'PreModelRequest'}\n" +
            "hook=json.loads((pathlib.Path(os.environ['CODEX_HOME'])/'hooks.json').read_text())['hooks']['PreModelRequest'][0]['hooks'][0]['command']\n" +
            "subprocess.run(shlex.split(hook),input=json.dumps(payload),text=True,check=True)\n" +
            "child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])\n" +
            f"open({str(ready)!r},'w').write(json.dumps([os.getpid(),child.pid]))\n" +
            "print(json.dumps({'type':'thread.started','thread_id':'signal-fixture'}),flush=True)\n" +
            "print(json.dumps({'type':'turn.started'}),flush=True)\n" +
            "time.sleep(30)\n")
        script.chmod(0o755)
        save(self.go / ".wbc.json", {"schema_version": 1, "review": {
             "model": "protocol-fixture", "max_calls": 1, "token_budget": 1000, "reservation_tokens": 1000,
             "timeout_seconds": 20, "deadline_seconds": 40, "request_bytes": 512 * 1024}})
        env = {**os.environ, "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"]}
        process = subprocess.Popen([sys.executable, "-c",
                    "from wbc import reviewer; reviewer.require_trust=lambda *a: None; from wbc.cli import main; raise SystemExit(main())", "review", "--project", str(self.go),
                    "--language", "go", "--state", str(self.state), "--json"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        try:
            deadline = time.monotonic() + 15
            while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertTrue(ready.exists(), "Reviewer process did not start")
            process.send_signal(signal.SIGTERM)
            stdout, stderr = process.communicate(timeout=5)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
        self.assertEqual(process.returncode, 2, stderr)
        result = json.loads(stdout)
        self.assertEqual(result["usage"]["status"], "partial")
        self.assertEqual(result["review_receipt"]["status"], "interrupted")
        self.assertIsNone(result["usage"]["complete_total"])
        self.assertEqual(result["call_usage"]["pre_requests"], 1)
        self.assertEqual(result["call_usage"]["post_requests"], 0)
        for pid in json.loads(ready.read_text()):
            state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
            self.assertTrue(not state or state.startswith("Z"), (pid, state))

    def test_install_keeps_existing_schema1_policy_bytes(self):
        for language in ("go", "rust"):
            with self.subTest(language=language):
                policy = getattr(self, language) / ".wbc.json"
                original = b'{ "schema_version": 1, "facts": {"workload": "declared"} }\n'
                policy.write_bytes(original)
                installed = self.call(language, "install")
                self.assertEqual(installed["exit_code"], 0, installed["gaps"])
                self.assertEqual(installed["pack"], {"id": f"write-better-{language}-baseline", "version": "1.1.0"})
                self.assertFalse(installed["installation"]["created_configuration"])
                self.assertEqual(policy.read_bytes(), original)
                self.assertEqual(self.call(language, "uninstall")["exit_code"], 0)
                self.assertEqual(policy.read_bytes(), original)

    def test_installation_readiness_and_real_unsupported_scopes(self):
        for language in ("go", "rust"):
            root = getattr(self, language)
            before = inventory(root, language)
            installed = self.call(language, "install")
            self.assertEqual(installed["exit_code"], 0, installed)
            self.assertEqual(self.call(language, "doctor")["exit_code"], 0)
            with patch.dict(os.environ, {"PATH": ""}):
                missing = self.call(language, "doctor")
            self.assertEqual(missing["exit_code"], 2, missing)
            self.assertEqual(missing["usage"]["paid_calls"], 0)
            self.assertEqual(self.call(language, "uninstall")["exit_code"], 0)
            self.assertEqual(before, inventory(root, language))
        with (self.go / "go.mod").open("a") as stream:
            stream.write("\nreplace example.test/external => ../external\n")
        unsupported = self.call("go", "install")
        self.assertEqual(unsupported["exit_code"], 2)
        self.assertIn("Local Go replacements", str(unsupported["gaps"]))
        self.assertFalse((self.go / ".wbc.json").exists())
        save(self.rust / ".wbc.json", {"schema_version": 1, "rust": {"members": ["absent"]}})
        unsupported = self.call("rust", "install")
        self.assertEqual(unsupported["exit_code"], 2)
        self.assertIn("Unknown Cargo member", str(unsupported["gaps"]))

    def test_go_tags_and_unsupported_external_replacement(self):
        (self.go / "tagged.go").write_text("//go:build special\n\npackage check\n\nconst Selected = true\n")
        result = self.call("go", phase="early")
        vet = result["checks"][1]
        self.assertIn("tagged.go", vet["input_scope"]["unselected_go_files"])
        save(self.go / ".wbc.json", {"schema_version": 1, "go": {"tags": ["special"]}})
        result = self.call("go", phase="early")
        self.assertIn("tagged.go", result["checks"][1]["input_scope"]["selected_files"])
        with (self.go / "go.mod").open("a") as stream:
            stream.write("\nreplace example.test/external => ../external\n")
        result = self.call("go")
        self.assertEqual(result["exit_code"], 2, result)
        self.assertFalse(result["findings"])

    def test_rust_workspace_features_members_and_external_paths(self):
        (self.rust / "Cargo.toml").write_text('[workspace]\nmembers = ["member"]\nresolver = "2"\n')
        (self.rust / "member/src").mkdir(parents=True)
        (self.rust / "member/Cargo.toml").write_text('[package]\nname = "member"\nversion = "0.1.0"\nedition = "2021"\n[features]\nextra = []\n')
        (self.rust / "member/src/lib.rs").write_text('#[cfg(feature = "extra")]\npub const EXTRA: bool = true;\n')
        save(self.rust / ".wbc.json", {"schema_version": 1, "rust": {"features": ["extra"], "members": ["member"], "offline": True}})
        result = self.call("rust")
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(result["language_scope"]["features"], ["extra"])
        self.assertIn("--package", result["checks"][1]["receipt"]["argv"])
        with (self.rust / "member/Cargo.toml").open("a") as stream:
            stream.write('\n[dependencies]\nexternal = { path = "../../../external" }\n')
        self.assertEqual(self.call("rust")["exit_code"], 2)


if __name__ == "__main__":
    unittest.main()
