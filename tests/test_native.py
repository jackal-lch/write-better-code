"""Real language checks. Run with WBC_NATIVE_TESTS=1. No model or host trials."""
import json
import os
from pathlib import Path
import tempfile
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

    def test_clean_tools_are_not_semantic_acceptance(self):
        for lang, names in (("go", ["format", "vet", "tests", "race"]), ("rust", ["format", "clippy", "tests"])):
            with self.subTest(language=lang):
                before = inventory(getattr(self, lang), lang)
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 0, result)
                self.assertEqual([c["id"] for c in result["checks"]], names)
                self.assertTrue(all(c["status"] == "pass" for c in result["checks"]))
                self.assertEqual(result["full_policy_acceptance"]["exit_code"], 2)
                self.assertEqual(self.call(lang, "status")["exit_code"], 2)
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
                save(root / ".wbc.json", {"schema_version": 1, "checks": [{"id": "unavailable", "argv": ["wbc-absent-checker"],
                      "phase": "full", "rule_ids": ["DEP-01"]}]})
                result = self.call(lang)
                self.assertEqual(result["exit_code"], 1, result)
                self.assertFalse(result["assessment_complete"])
                self.assertEqual(result["checks"][0]["status"], "violation")
                self.assertEqual(result["checks"][-1]["status"], "unknown")
                self.assertTrue(result["findings"])
                self.assertEqual(self.call(lang, "status")["exit_code"], 1)
                (root / "new-input.txt").write_text("shell write")
                stale = self.call(lang, "status")
                self.assertEqual(stale["exit_code"], 2)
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
