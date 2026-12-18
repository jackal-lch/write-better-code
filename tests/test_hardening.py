"""Deterministic hardening checks (WBC-DET-1..3) and semantic red-lines (WBC-SEM-1..3)."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from wbc.cli import human
from wbc.common import file_hash, save
from wbc.core import operate, read_pack
from wbc.providers import go, rust
from wbc.review_protocol import material
from wbc.reviewer import prompt


class HardeningProtocolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-hardening-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.state = self.base / "state"

    def make_go_project(self, name="go-proj"):
        root = self.base / name
        root.mkdir(parents=True, exist_ok=True)
        (root / "go.mod").write_text("module example.test/hardening\n\ngo 1.22\n")
        (root / "main.go").write_text("package hardening\n\nfunc Value() int { return 1 }\n")
        return root

    def make_rust_project(self, name="rust-proj"):
        root = self.base / name
        (root / "src").mkdir(parents=True, exist_ok=True)
        (root / "Cargo.toml").write_text('[package]\nname = "hardening"\nversion = "0.1.0"\nedition = "2021"\n')
        (root / "src/lib.rs").write_text("pub fn value() -> u32 {\n    1\n}\n")
        return root

    def test_semantic_redlines_delivered_in_prepare_and_review(self):
        for language, count in (("go", 30), ("rust", 21)):
            with self.subTest(language=language):
                root = self.make_go_project(f"sem-{language}") if language == "go" else self.make_rust_project(f"sem-{language}")
                with patch(f"wbc.providers.{language}.identities", return_value={}), \
                     patch(f"wbc.providers.{language}.scope", return_value=({"selection": "fixture"}, [])), \
                     patch(f"wbc.providers.{language}.execute", return_value={"status": "pass", "reason": "fixture"}):
                    prepared = operate("prepare", root, language, state=self.state)
                    checked = operate("check", root, language, state=self.state)
                self.assertEqual(prepared["exit_code"], 0)
                self.assertEqual(len(prepared["obligations"]), count)
                ids = [r["id"] for r in prepared["redline_obligations"]]
                self.assertEqual(ids, ["WBC-SEM-1", "WBC-SEM-2", "WBC-SEM-3"])
                rendered = human(prepared)
                for rid in ("WBC-SEM-1", "WBC-SEM-2", "WBC-SEM-3"):
                    self.assertIn(rid, rendered)
                    self.assertIn(rid, prepared["feedback_instructions"])
                self.assertIn("Path Parity", prepared["redline_obligations"][0]["requirement"])
                self.assertIn("lifecycle/resume hook", prepared["redline_obligations"][1]["requirement"])
                self.assertIn("412", prepared["redline_obligations"][2]["requirement"])

                pack = read_pack(language)
                req = material(checked, {}, pack, "rev-redlines", 2 * 1024 * 1024)
                self.assertEqual([r["id"] for r in req["redline_obligations"]], ["WBC-SEM-1", "WBC-SEM-2", "WBC-SEM-3"])
                text = prompt(req)
                for rid in ("WBC-SEM-1", "WBC-SEM-2", "WBC-SEM-3"):
                    self.assertIn(rid, text)

    def test_targets_policy_validation(self):
        go_root = self.make_go_project("go-targets-val")
        save(go_root / ".wbc.json", {"schema_version": 2, "go": {"targets": ["darwin", "linux", "windows", "linux/amd64"]}})
        with patch("wbc.providers.go.identities", return_value={}):
            self.assertEqual(operate("prepare", go_root, "go", state=self.state)["exit_code"], 0)
        for bad in (["darwin", "darwin"], ["-windows"], ["../bad"], "linux"):
            with self.subTest(go_bad=bad):
                save(go_root / ".wbc.json", {"schema_version": 2, "go": {"targets": bad}})
                res = operate("prepare", go_root, "go", state=self.state)
                self.assertEqual(res["exit_code"], 2)

        rust_root = self.make_rust_project("rust-targets-val")
        save(rust_root / ".wbc.json", {"schema_version": 2, "rust": {"targets": ["x86_64-unknown-linux-gnu", "aarch64-apple-darwin"]}})
        with patch("wbc.providers.rust.identities", return_value={}):
            self.assertEqual(operate("prepare", rust_root, "rust", state=self.state)["exit_code"], 0)
        for bad in (["x86_64-unknown-linux-gnu", "x86_64-unknown-linux-gnu"], ["--target"], "linux"):
            with self.subTest(rust_bad=bad):
                save(rust_root / ".wbc.json", {"schema_version": 2, "rust": {"targets": bad}})
                res = operate("prepare", rust_root, "rust", state=self.state)
                self.assertEqual(res["exit_code"], 2)

    def test_rust_det1_test_only_written_field_positive_and_negative(self):
        root = self.make_rust_project("rust-det1")
        # Positive: field read in prod if, 0 prod writes, written only in #[cfg(test)].
        (root / "src/lib.rs").write_text(
            "pub struct WireEncoding {\n"
            "    pub bedrock_cache_points: bool,\n"
            "}\n\n"
            "pub fn encode(enc: &WireEncoding) -> bool {\n"
            "    if enc.bedrock_cache_points {\n"
            "        return true;\n"
            "    }\n"
            "    false\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    #[test]\n"
            "    fn caches() {\n"
            "        let enc = WireEncoding { bedrock_cache_points: true };\n"
            "        assert!(encode(&enc));\n"
            "    }\n"
            "}\n"
        )
        res = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r1-pos", 30)
        self.assertEqual(res["status"], "violation")
        diag, = res["diagnostics"]
        self.assertEqual(diag["code"], "WBC-DET-1")
        self.assertEqual(diag["rule_ids"], ["ARC-01", "TEST-02"])
        self.assertTrue(any("src/lib.rs:6:" in loc for loc in diag["locations"]))
        self.assertTrue(any("src/lib.rs:17:" in loc for loc in diag["locations"]))

        # Negative 1: wired in production.
        (root / "src/lib.rs").write_text(
            "pub struct WireEncoding {\n"
            "    pub bedrock_cache_points: bool,\n"
            "}\n\n"
            "pub fn default_encoding() -> WireEncoding {\n"
            "    WireEncoding { bedrock_cache_points: true }\n"
            "}\n\n"
            "pub fn encode(enc: &WireEncoding) -> bool {\n"
            "    if enc.bedrock_cache_points { return true; }\n"
            "    false\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    #[test]\n"
            "    fn caches() {\n"
            "        let enc = WireEncoding { bedrock_cache_points: true };\n"
            "        assert!(encode(&enc));\n"
            "    }\n"
            "}\n"
        )
        res_wired = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r1-wired", 30)
        self.assertEqual(res_wired["status"], "pass")

        # Negative 2: explicit annotation // wbc:allow external-config.
        (root / "src/lib.rs").write_text(
            "pub struct ExternalConfig {\n"
            "    pub enable_cache: bool, // wbc:allow external-config\n"
            "}\n\n"
            "pub fn encode(cfg: &ExternalConfig) -> bool {\n"
            "    if cfg.enable_cache { return true; }\n"
            "    false\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    #[test]\n"
            "    fn caches() {\n"
            "        let cfg = ExternalConfig { enable_cache: true };\n"
            "        assert!(encode(&cfg));\n"
            "    }\n"
            "}\n"
        )
        res_allow = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r1-allow", 30)
        self.assertEqual(res_allow["status"], "pass")

        # Negative 3: two structs sharing field name `enabled` in separate files do not cross-contaminate.
        (root / "src/a.rs").write_text(
            "pub struct ConfigA { pub enabled: bool }\n"
            "pub fn make_a() -> ConfigA { ConfigA { enabled: true } }\n"
            "pub fn check_a(a: &ConfigA) -> bool { if a.enabled { return true; } false }\n"
        )
        (root / "src/b.rs").write_text(
            "pub struct ConfigB { pub enabled: bool }\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    #[test]\n"
            "    fn constructs_b() { let _ = ConfigB { enabled: true }; }\n"
            "}\n"
        )
        (root / "src/lib.rs").write_text("pub mod a;\npub mod b;\n")
        res_multi = rust.execute(
            "audit", root,
            {"Cargo.toml": {}, "src/lib.rs": {}, "src/a.rs": {}, "src/b.rs": {}},
            {}, {}, {}, self.base / "r1-multi", 30,
        )
        self.assertEqual(res_multi["status"], "pass", res_multi["diagnostics"])

        # Nested workspace member tests/ and #[tokio::test(flavor = "multi_thread")] are classified as test code.
        ws = self.base / "rust-ws-member"
        (ws / "crates/core/src").mkdir(parents=True)
        (ws / "crates/core/tests").mkdir(parents=True)
        (ws / "Cargo.toml").write_text('[workspace]\nmembers = ["crates/core"]\n')
        (ws / "crates/core/Cargo.toml").write_text('[package]\nname = "core"\nversion = "0.1.0"\nedition = "2021"\n')
        (ws / "crates/core/src/lib.rs").write_text(
            "pub struct Options<T> where T: Copy {\n"
            "    pub inner: T,\n"
            "    pub test_only_flag: bool,\n"
            "}\n"
            "pub fn active<T: Copy>(o: &Options<T>) -> bool {\n"
            "    if o.test_only_flag { return true; }\n"
            "    false\n"
            "}\n"
        )
        (ws / "crates/core/tests/integration.rs").write_text(
            "use core::*;\n"
            "#[tokio::test(flavor = \"multi_thread\")]\n"
            "async fn checks_flag() {\n"
            "    let o = Options { inner: 1u8, test_only_flag: true };\n"
            "    assert!(active(&o));\n"
            "}\n"
        )
        ws_files = {
            "Cargo.toml": {},
            "crates/core/Cargo.toml": {},
            "crates/core/src/lib.rs": {},
            "crates/core/tests/integration.rs": {},
        }
        res_ws = rust.execute("audit", ws, ws_files, {}, {}, {}, self.base / "r1-ws", 30)
        self.assertEqual(res_ws["status"], "violation", res_ws)
        self.assertEqual(res_ws["diagnostics"][0]["code"], "WBC-DET-1")
        self.assertIn("Options.test_only_flag", res_ws["diagnostics"][0]["message"])

    def test_rust_det2_subscribe_and_silent_drop_positive_and_negative(self):
        root = self.make_rust_project("rust-det2")
        # Positive: ignored subscribe result + silent try_send drop without overflow test.
        (root / "src/lib.rs").write_text(
            "pub fn subscribe_events() -> Result<(), &'static str> { Ok(()) }\n"
            "pub struct Sender;\n"
            "impl Sender { pub fn try_send(&self, _v: u32) -> Result<(), &'static str> { Ok(()) } }\n"
            "pub fn run(tx: &Sender) {\n"
            "    let _ = subscribe_events();\n"
            "    let _ = tx.try_send(1);\n"
            "}\n"
        )
        res = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r2-pos", 30)
        self.assertEqual(res["status"], "violation")
        self.assertEqual([d["code"] for d in res["diagnostics"]], ["WBC-DET-2", "WBC-DET-2"])

        # Negative: handled subscribe error + overflow test covers try_send.
        (root / "src/lib.rs").write_text(
            "pub fn subscribe_events() -> Result<(), &'static str> { Ok(()) }\n"
            "pub struct Sender;\n"
            "impl Sender { pub fn try_send(&self, _v: u32) -> Result<(), &'static str> { Ok(()) } }\n"
            "pub fn run(tx: &Sender) -> Result<(), &'static str> {\n"
            "    subscribe_events()?;\n"
            "    let _ = tx.try_send(1);\n"
            "    Ok(())\n"
            "}\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    #[test]\n"
            "    fn test_stream_overflow() {}\n"
            "}\n"
        )
        res_ok = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r2-ok", 30)
        self.assertEqual(res_ok["status"], "pass")

        # Negative 2: explicit // wbc:allow lossy-telemetry annotation.
        (root / "src/lib.rs").write_text(
            "pub fn subscribe_events() -> Result<(), &'static str> { Ok(()) }\n"
            "pub struct Sender;\n"
            "impl Sender { pub fn try_send(&self, _v: u32) -> Result<(), &'static str> { Ok(()) } }\n"
            "pub fn run(tx: &Sender) {\n"
            "    let _ = subscribe_events(); // wbc:allow lossy-telemetry\n"
            "    let _ = tx.try_send(1); // wbc:allow lossy-telemetry\n"
            "}\n"
        )
        res_allow = rust.execute("audit", root, {"Cargo.toml": {}, "src/lib.rs": {}}, {}, {}, {}, self.base / "r2-allow", 30)
        self.assertEqual(res_allow["status"], "pass")

    def test_rust_det3_targets_protocol_distinguishes_missing_stdlib_from_source_error(self):
        root = self.make_rust_project("rust-det3-proto")
        tools = {"cargo": {"available": True, "path": "cargo"}, "rustc": {"available": True, "path": "rustc"}}

        def make_receipt(label, stdout, stderr, code):
            out = self.base / f"{label}.out"
            err = self.base / f"{label}.err"
            out.write_text(stdout)
            err.write_text(stderr)
            return {"stdout": str(out), "stderr": str(err), "status": "completed", "exit_code": code,
                    "cwd": str(root), "timeout_seconds": 10,
                    "artifacts": {str(p): file_hash(p) for p in (out, err)}}

        # Case 1: missing stdlib target -> unknown gap (not false source violation).
        missing_msg = json.dumps({"reason": "compiler-message", "message": {
            "code": {"code": "E0463"}, "level": "error", "message": "can't find crate for `core`", "spans": []}})
        r_missing = make_receipt("missing-target", missing_msg + "\n", "error[E0463]: target may not be installed", 101)
        with patch("wbc.providers.rust.run", return_value=r_missing):
            row = rust.execute("targets", root, {}, {}, tools, {"targets": ["x86_64-pc-windows-gnu"]}, self.base / "t1", 10)
        self.assertEqual(row["status"], "unknown")
        self.assertFalse(row["diagnostics"])
        self.assertIn("not installed", row["scope_gap"])

        # Case 2: real target compile error (missing !unix item) -> WBC-DET-3 violation.
        err_msg = json.dumps({"reason": "compiler-message", "message": {
            "code": {"code": "E0425"}, "level": "error", "message": "cannot find function `acquire_lock` in this scope",
            "spans": [{"file_name": "src/lib.rs", "line_start": 4, "column_start": 5, "is_primary": True}]}})
        r_err = make_receipt("target-err", err_msg + "\n", "", 101)
        with patch("wbc.providers.rust.run", return_value=r_err):
            row = rust.execute("targets", root, {}, {}, tools, {"targets": ["x86_64-pc-windows-gnu"]}, self.base / "t2", 10)
        self.assertEqual(row["status"], "violation")
        diag, = row["diagnostics"]
        self.assertEqual(diag["code"], "WBC-DET-3")
        self.assertEqual(diag["rule_ids"], ["DEP-01"])
        self.assertEqual(diag["locations"], ["src/lib.rs:4:5"])


@unittest.skipUnless(os.environ.get("WBC_NATIVE_TESTS") == "1", "Set WBC_NATIVE_TESTS=1 for real tool checks")
class HardeningNativeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-hardening-native-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.state = self.base / "state"

    def init_go(self, name):
        root = self.base / name
        root.mkdir(parents=True, exist_ok=True)
        (root / "go.mod").write_text(f"module example.test/{name}\n\ngo 1.22\n")
        return root

    def fmt_go(self, root):
        subprocess.run(["gofmt", "-w", str(root)], check=True)

    def test_go_det1_capsule_bedrock_cache_points_positive_and_negative(self):
        root = self.init_go("det1")
        # Reproduce exact Capsule f0a43a4~1 pattern: WireEncoding.BedrockCachePoints
        # read in prod condition, 0 prod writes, written only in *_test.go.
        (root / "catalog.go").write_text(
            "package det1\n\n"
            "type WireEncoding struct {\n"
            "\tBedrockCachePoints bool\n"
            "\tBedrockThinking    string\n"
            "}\n\n"
            "type Route struct {\n"
            "\tEncoding WireEncoding\n"
            "}\n"
        )
        (root / "chat_cloud_bedrock.go").write_text(
            "package det1\n\n"
            "import \"strings\"\n\n"
            "func EncodeBedrock(r Route, retention string) bool {\n"
            "\tclaude := strings.HasPrefix(r.Encoding.BedrockThinking, \"claude-\")\n"
            "\tif claude && retention != \"none\" && r.Encoding.BedrockCachePoints {\n"
            "\t\treturn true\n"
            "\t}\n"
            "\treturn false\n"
            "}\n"
        )
        (root / "prompt_cache_test.go").write_text(
            "package det1\n\n"
            "import \"testing\"\n\n"
            "func TestBedrockCachePoints(t *testing.T) {\n"
            "\tr := Route{Encoding: WireEncoding{BedrockCachePoints: true, BedrockThinking: \"claude-budget\"}}\n"
            "\tif !EncodeBedrock(r, \"short\") {\n"
            "\t\tt.Fatal(\"expected cache points\")\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)

        checked = operate("check", root, "go", phase="full", state=self.state)
        retained = operate("status", root, "go", state=self.state)
        for result in (checked, retained):
            self.assertEqual(result["exit_code"], 1, result)
            det1 = [f for f in result["findings"] if f.get("diagnostic_code") == "WBC-DET-1"]
            self.assertEqual(len(det1), 2, det1)  # Both BedrockCachePoints and BedrockThinking
            cp = next(f for f in det1 if "BedrockCachePoints" in f["trigger"])
            self.assertEqual(cp["rule_ids"], ["ARC-01", "TEST-02"])
            self.assertTrue(any(loc.startswith("chat_cloud_bedrock.go:") for loc in cp["locations"]), cp["locations"])
            self.assertTrue(any(loc.startswith("prompt_cache_test.go:") for loc in cp["locations"]), cp["locations"])

        # Negative 1: wire fields in production -> check passes!
        (root / "routes.go").write_text(
            "package det1\n\n"
            "func BuildRoute() Route {\n"
            "\treturn Route{Encoding: WireEncoding{BedrockCachePoints: true, BedrockThinking: \"claude-budget\"}}\n"
            "}\n"
        )
        self.fmt_go(root)
        wired = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(wired["exit_code"], 0, wired["findings"] or wired["gaps"])

        # Negative 2: remove prod wiring and annotate external-config -> check passes!
        (root / "routes.go").unlink()
        (root / "catalog.go").write_text(
            "package det1\n\n"
            "// wbc:allow external-config\n"
            "type WireEncoding struct {\n"
            "\tBedrockCachePoints bool\n"
            "\tBedrockThinking    string\n"
            "}\n\n"
            "type Route struct {\n"
            "\tEncoding WireEncoding\n"
            "}\n"
        )
        self.fmt_go(root)
        annotated = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(annotated["exit_code"], 0, annotated["findings"] or annotated["gaps"])

        # Negative 3: untagged JSON-deserialized struct in production -> check passes!
        (root / "config.go").write_text(
            "package det1\n\n"
            "import \"encoding/json\"\n\n"
            "type Config struct {\n"
            "\tEnableFeature bool\n"
            "}\n\n"
            "func LoadConfig(raw []byte) (Config, error) {\n"
            "\tvar cfg Config\n"
            "\terr := json.Unmarshal(raw, &cfg)\n"
            "\treturn cfg, err\n"
            "}\n\n"
            "func IsEnabled(cfg Config) bool {\n"
            "\tif cfg.EnableFeature {\n"
            "\t\treturn true\n"
            "\t}\n"
            "\treturn false\n"
            "}\n"
        )
        (root / "config_test.go").write_text(
            "package det1\n\n"
            "import \"testing\"\n\n"
            "func TestConfig(t *testing.T) {\n"
            "\tif !IsEnabled(Config{EnableFeature: true}) {\n"
            "\t\tt.Fatal(\"expected enabled\")\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        deser = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(deser["exit_code"], 0, deser["findings"] or deser["gaps"])

    def test_go_det2_capsule_evsub_and_silent_drop_positive_and_negative(self):
        root = self.init_go("det2")
        # Reproduce exact Capsule f0a43a4~1 patterns:
        # 1) evSub, _ := src.SubscribeWithOptions(...) (ignored error)
        # 2) evSub.Err() never checked
        # 3) select { case r.ch <- ev: default: ... } with no overflow test and no allow comment
        (root / "events.go").write_text(
            "package det2\n\n"
            "import \"errors\"\n\n"
            "var ErrOverflow = errors.New(\"overflow\")\n\n"
            "type Event struct{ Seq int }\n"
            "type Subscription struct {\n"
            "\tch  chan Event\n"
            "\terr error\n"
            "}\n"
            "func (s *Subscription) Events() <-chan Event { return s.ch }\n"
            "func (s *Subscription) Err() error { return s.err }\n"
            "func (s *Subscription) Close() { close(s.ch) }\n\n"
            "type Source struct{}\n"
            "func (s *Source) SubscribeWithOptions(cap int) (*Subscription, error) {\n"
            "\treturn &Subscription{ch: make(chan Event, cap)}, nil\n"
            "}\n"
            "func sendToReader(r *Subscription, ev Event) {\n"
            "\tselect {\n"
            "\tcase r.ch <- ev:\n"
            "\tdefault:\n"
            "\t\tr.err = ErrOverflow\n"
            "\t}\n"
            "}\n"
        )
        (root / "execute.go").write_text(
            "package det2\n\n"
            "func Run(src *Source) int {\n"
            "\tevSub, _ := src.SubscribeWithOptions(128)\n"
            "\tif evSub != nil {\n"
            "\t\tsendToReader(evSub, Event{Seq: 1})\n"
            "\t\tevSub.Close()\n"
            "\t\tn := 0\n"
            "\t\tfor range evSub.Events() {\n"
            "\t\t\tn++\n"
            "\t\t}\n"
            "\t\treturn n\n"
            "\t}\n"
            "\treturn 0\n"
            "}\n"
        )
        (root / "execute_test.go").write_text(
            "package det2\n\n"
            "import \"testing\"\n\n"
            "func TestSingleChunk(t *testing.T) {\n"
            "\tif Run(&Source{}) != 1 {\n"
            "\t\tt.Fatal(\"expected 1\")\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)

        checked = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(checked["exit_code"], 1, checked)
        det2 = [f for f in checked["findings"] if f.get("diagnostic_code") == "WBC-DET-2"]
        self.assertEqual(len(det2), 3, det2)
        triggers = "\n".join(f["trigger"] for f in det2)
        self.assertIn("Ignored error return from SubscribeWithOptions", triggers)
        self.assertIn("never checks evSub.Err()", triggers)
        self.assertIn("Non-blocking channel send with default drop/detach", triggers)

        # Negative: check Subscribe error, check evSub.Err(), add overflow test, AND verify chan struct{} wakeup is allowed.
        (root / "execute.go").write_text(
            "package det2\n\n"
            "func Run(src *Source) (int, error) {\n"
            "\tevSub, err := src.SubscribeWithOptions(128)\n"
            "\tif err != nil {\n"
            "\t\treturn 0, err\n"
            "\t}\n"
            "\tsendToReader(evSub, Event{Seq: 1})\n"
            "\tevSub.Close()\n"
            "\tn := 0\n"
            "\tfor range evSub.Events() {\n"
            "\t\tn++\n"
            "\t}\n"
            "\treturn n, evSub.Err()\n"
            "}\n\n"
            "func Wake(notify chan struct{}) {\n"
            "\tselect {\n"
            "\tcase notify <- struct{}{}: \n"
            "\tdefault:\n"
            "\t}\n"
            "}\n"
        )
        (root / "execute_test.go").write_text(
            "package det2\n\n"
            "import \"testing\"\n\n"
            "func TestEventOverflow(t *testing.T) {\n"
            "\tn, err := Run(&Source{})\n"
            "\tif err != nil || n != 1 {\n"
            "\t\tt.Fatalf(\"got %d, %v\", n, err)\n"
            "\t}\n"
            "\tsub, _ := (&Source{}).SubscribeWithOptions(1)\n"
            "\tsendToReader(sub, Event{Seq: 1})\n"
            "\tsendToReader(sub, Event{Seq: 2})\n"
            "\tif sub.Err() == nil {\n"
            "\t\tt.Fatal(\"expected overflow error\")\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        fixed = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(fixed["exit_code"], 0, fixed["findings"] or fixed["gaps"])

        # Negative 2: without overflow test, explicit // wbc:allow lossy-telemetry also passes!
        (root / "execute_test.go").write_text(
            "package det2\n\n"
            "import \"testing\"\n\n"
            "func TestSingleChunk(t *testing.T) {\n"
            "\tn, err := Run(&Source{})\n"
            "\tif err != nil || n != 1 {\n"
            "\t\tt.Fatalf(\"got %d, %v\", n, err)\n"
            "\t}\n"
            "}\n"
        )
        (root / "events.go").write_text(
            (root / "events.go").read_text().replace(
                "\tdefault:\n",
                "\tdefault: // wbc:allow lossy-telemetry\n",
            )
        )
        self.fmt_go(root)
        allowed = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(allowed["exit_code"], 0, allowed["findings"] or allowed["gaps"])

        # General-repo controls:
        # 1) Delegated Err() checking via package helper passes even when caller calls defer sub.Close().
        # 2) TestSuccessful does NOT satisfy overflow test check, whereas TestQueueFull DOES.
        (root / "events.go").write_text(
            (root / "events.go").read_text().replace(
                "\tdefault: // wbc:allow lossy-telemetry\n",
                "\tdefault:\n",
            )
        )
        (root / "execute.go").write_text(
            "package det2\n\n"
            "func drainSub(sub *Subscription) (int, error) {\n"
            "\tn := 0\n"
            "\tfor range sub.Events() {\n"
            "\t\tn++\n"
            "\t}\n"
            "\treturn n, sub.Err()\n"
            "}\n\n"
            "func Run(src *Source) (int, error) {\n"
            "\tsub, err := src.SubscribeWithOptions(128)\n"
            "\tif err != nil {\n"
            "\t\treturn 0, err\n"
            "\t}\n"
            "\tsendToReader(sub, Event{Seq: 1})\n"
            "\tsub.Close()\n"
            "\treturn drainSub(sub)\n"
            "}\n"
        )
        (root / "execute_test.go").write_text(
            "package det2\n\n"
            "import \"testing\"\n\n"
            "func TestSuccessful(t *testing.T) {\n"
            "\tif n, err := Run(&Source{}); err != nil || n != 1 {\n"
            "\t\tt.Fatalf(\"got %d, %v\", n, err)\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        still_missing_overflow = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(still_missing_overflow["exit_code"], 1)
        det2_only_drop = [f for f in still_missing_overflow["findings"] if f.get("diagnostic_code") == "WBC-DET-2"]
        self.assertEqual(len(det2_only_drop), 1, det2_only_drop)
        self.assertIn("Non-blocking channel send", det2_only_drop[0]["trigger"])

        (root / "execute_test.go").write_text(
            "package det2\n\n"
            "import \"testing\"\n\n"
            "func TestQueueFull(t *testing.T) {\n"
            "\tif n, err := Run(&Source{}); err != nil || n != 1 {\n"
            "\t\tt.Fatalf(\"got %d, %v\", n, err)\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        queue_full_ok = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(queue_full_ok["exit_code"], 0, queue_full_ok["findings"] or queue_full_ok["gaps"])

    def test_go_det2_cross_package_err_helper_distinguishes_checked_from_unchecked(self):
        root = self.init_go("det2cross")
        (root / "sub").mkdir()
        (root / "drain").mkdir()
        (root / "app").mkdir()
        (root / "sub/sub.go").write_text(
            "package sub\n\n"
            "type Subscription struct{ err error }\n"
            "func (s *Subscription) Close() {}\n"
            "func (s *Subscription) Err() error { return s.err }\n"
            "type Source struct{}\n"
            "func (Source) Subscribe() (*Subscription, error) { return &Subscription{}, nil }\n"
        )
        (root / "drain/drain.go").write_text(
            "package drain\n\n"
            "import \"example.test/det2cross/sub\"\n\n"
            "func Drain(s *sub.Subscription) error { return s.Err() }\n"
        )
        (root / "app/app.go").write_text(
            "package app\n\n"
            "import (\n"
            "\t\"example.test/det2cross/drain\"\n"
            "\t\"example.test/det2cross/sub\"\n"
            ")\n\n"
            "func Run(src sub.Source) error {\n"
            "\ts, err := src.Subscribe()\n"
            "\tif err != nil {\n"
            "\t\treturn err\n"
            "\t}\n"
            "\tdefer s.Close()\n"
            "\treturn drain.Drain(s)\n"
            "}\n"
        )
        (root / "app/app_test.go").write_text(
            "package app\n\n"
            "import (\n"
            "\t\"testing\"\n"
            "\t\"example.test/det2cross/sub\"\n"
            ")\n\n"
            "func TestRun(t *testing.T) {\n"
            "\tif err := Run(sub.Source{}); err != nil {\n"
            "\t\tt.Fatal(err)\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        checked_ok = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(checked_ok["exit_code"], 0, checked_ok["findings"] or checked_ok["gaps"])

        # Removing s.Err() from the cross-package helper must fail WBC-DET-2.
        (root / "drain/drain.go").write_text(
            "package drain\n\n"
            "import \"example.test/det2cross/sub\"\n\n"
            "func Drain(_ *sub.Subscription) error { return nil }\n"
        )
        self.fmt_go(root)
        unchecked = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(unchecked["exit_code"], 1, unchecked)
        det2 = [f for f in unchecked["findings"] if f.get("diagnostic_code") == "WBC-DET-2"]
        self.assertEqual(len(det2), 1, det2)
        self.assertIn("never checks s.Err()", det2[0]["trigger"])

    def test_go_det3_capsule_missing_non_unix_build_positive_and_negative(self):
        root = self.init_go("det3")
        save(root / ".wbc.json", {"schema_version": 2, "go": {"targets": ["darwin", "linux", "windows"]}})
        # Reproduce exact Capsule pattern: lock_unix.go without !unix counterpart.
        (root / "lock_unix.go").write_text(
            "//go:build unix\n\n"
            "package det3\n\n"
            "func acquireStoreLock() error { return nil }\n"
        )
        (root / "store.go").write_text(
            "package det3\n\n"
            "func Open() error { return acquireStoreLock() }\n"
        )
        (root / "store_test.go").write_text(
            "package det3\n\n"
            "import \"testing\"\n\n"
            "func TestOpen(t *testing.T) {\n"
            "\tif err := Open(); err != nil {\n"
            "\t\tt.Fatal(err)\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)

        checked = operate("check", root, "go", phase="full", state=self.state)
        retained = operate("status", root, "go", state=self.state)
        for result in (checked, retained):
            self.assertEqual(result["exit_code"], 1, result)
            det3 = [f for f in result["findings"] if f.get("diagnostic_code") == "WBC-DET-3"]
            self.assertEqual(len(det3), 1, det3)
            self.assertEqual(det3[0]["rule_ids"], ["BUILD-01"])
            self.assertIn("windows", det3[0]["trigger"])
            self.assertIn("acquireStoreLock", det3[0]["trigger"])
            self.assertTrue(det3[0]["evidence"])

        # Negative: add !unix counterpart -> all 3 OS targets compile cleanly!
        (root / "lock_other.go").write_text(
            "//go:build !unix\n\n"
            "package det3\n\n"
            "func acquireStoreLock() error { return nil }\n"
        )
        self.fmt_go(root)
        fixed = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(fixed["exit_code"], 0, fixed["findings"] or fixed["gaps"])
        target_check = next(c for c in fixed["checks"] if c["id"] == "targets")
        self.assertEqual(target_check["status"], "pass")
        self.assertEqual([r["target"] for r in target_check["target_receipts"]], ["darwin", "linux", "windows"])

    def test_go_det3_root_main_package_builds_cleanly_without_mutating_work_copy(self):
        root = self.init_go("det3main")
        save(root / ".wbc.json", {"schema_version": 2, "go": {"targets": ["darwin", "linux", "windows"]}})
        (root / "main.go").write_text(
            "package main\n\n"
            "func main() { _ = platformTag() }\n"
        )
        (root / "platform_unix.go").write_text(
            "//go:build unix\n\n"
            "package main\n\n"
            "func platformTag() string { return \"unix\" }\n"
        )
        (root / "platform_other.go").write_text(
            "//go:build !unix\n\n"
            "package main\n\n"
            "func platformTag() string { return \"other\" }\n"
        )
        (root / "main_test.go").write_text(
            "package main\n\n"
            "import \"testing\"\n\n"
            "func TestPlatformTag(t *testing.T) {\n"
            "\tif platformTag() == \"\" {\n"
            "\t\tt.Fatal(\"empty tag\")\n"
            "\t}\n"
            "}\n"
        )
        self.fmt_go(root)
        checked = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(checked["exit_code"], 0, checked["findings"] or checked["gaps"])
        target_check = next(c for c in checked["checks"] if c["id"] == "targets")
        self.assertEqual(target_check["status"], "pass")
        self.assertEqual([r["target"] for r in target_check["target_receipts"]], ["darwin", "linux", "windows"])

    def test_rust_native_det1_and_det2_and_host_target(self):
        root = self.base / "rust-native-det"
        (root / "src").mkdir(parents=True)
        (root / "Cargo.toml").write_text('[package]\nname = "det-rust"\nversion = "0.1.0"\nedition = "2021"\n')
        (root / "src/lib.rs").write_text(
            "pub struct Encoding {\n"
            "    pub cache_points: bool,\n"
            "}\n\n"
            "pub fn enabled(enc: &Encoding) -> bool {\n"
            "    if enc.cache_points {\n"
            "        return true;\n"
            "    }\n"
            "    false\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n\n"
            "    #[test]\n"
            "    fn checks_flag() {\n"
            "        let enc = Encoding { cache_points: true };\n"
            "        assert!(enabled(&enc));\n"
            "    }\n"
            "}\n"
        )
        failed = operate("check", root, "rust", phase="full", state=self.state)
        self.assertEqual(failed["exit_code"], 1, failed)
        self.assertTrue(any(f.get("diagnostic_code") == "WBC-DET-1" for f in failed["findings"]))

        # Wire field in prod and test configured host target via rust.targets.
        host_triple = subprocess.check_output(["rustc", "-vV"], text=True)
        host = next(line.split(":", 1)[1].strip() for line in host_triple.splitlines() if line.startswith("host:"))
        save(root / ".wbc.json", {"schema_version": 2, "rust": {"targets": [host]}})
        (root / "src/lib.rs").write_text(
            "pub struct Encoding {\n"
            "    pub cache_points: bool,\n"
            "}\n\n"
            "pub fn default_encoding() -> Encoding {\n"
            "    Encoding { cache_points: true }\n"
            "}\n\n"
            "pub fn enabled(enc: &Encoding) -> bool {\n"
            "    if enc.cache_points {\n"
            "        return true;\n"
            "    }\n"
            "    false\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n\n"
            "    #[test]\n"
            "    fn checks_flag() {\n"
            "        let enc = default_encoding();\n"
            "        assert!(enabled(&enc));\n"
            "    }\n"
            "}\n"
        )
        passed = operate("check", root, "rust", phase="full", state=self.state)
        self.assertEqual(passed["exit_code"], 0, passed["findings"] or passed["gaps"])
        target_check = next(c for c in passed["checks"] if c["id"] == "targets")
        self.assertEqual(target_check["status"], "pass")


if __name__ == "__main__":
    unittest.main()
