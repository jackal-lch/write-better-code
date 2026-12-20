"""Relative file symlink inventory, isolated copy behavior, freshness, and Go/Rust npm checks."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import unicodedata
import unittest
from unittest.mock import patch

from wbc.codex_installation import hook_configuration
from wbc.common import Gap, _is_case_insensitive_dir, copy_inputs, file_hash, inventory, project_environment, read, save
from wbc.core import operate, read_pack, state_location
from wbc.providers.structure import directories as structure_directories, guidance_workspace
from wbc.review_protocol import material


TYPESCRIPT_PACKAGE_JSON = {
    "name": "wbc-npm-fixture",
    "version": "1.0.0",
    "private": True,
    "devDependencies": {
        "typescript": "5.9.3",
    },
}

TYPESCRIPT_PACKAGE_LOCK = {
    "name": "wbc-npm-fixture",
    "version": "1.0.0",
    "lockfileVersion": 3,
    "requires": True,
    "packages": {
        "": {
            "name": "wbc-npm-fixture",
            "version": "1.0.0",
            "devDependencies": {
                "typescript": "5.9.3",
            },
        },
        "node_modules/typescript": {
            "version": "5.9.3",
            "resolved": "https://registry.npmjs.org/typescript/-/typescript-5.9.3.tgz",
            "integrity": (
                "sha512-jl1vZzPDinLr9eUt3J/t7V6FgNEw9QjvBPdysz9KfQDD41fQrC2Y4vKQdiaUpFT4bXlb1RHhLpp8wtm6M5TgSw=="
            ),
            "dev": True,
            "bin": {
                "tsc": "bin/tsc",
                "tsserver": "bin/tsserver",
            },
            "engines": {
                "node": ">=14.17",
            },
        },
    },
}


def write_hermetic_typescript_tree(root, version="5.9.3"):
    """Create a hermetic node_modules/.bin/{tsc,tsserver} tree resolving ../lib/*.js."""
    bin_links = root / "node_modules/.bin"
    pkg_bin = root / "node_modules/typescript/bin"
    pkg_lib = root / "node_modules/typescript/lib"
    bin_links.mkdir(parents=True, exist_ok=True)
    pkg_bin.mkdir(parents=True, exist_ok=True)
    pkg_lib.mkdir(parents=True, exist_ok=True)

    (pkg_lib / "tsc.js").write_text(json.dumps({"tool": "tsc", "version": version}) + "\n")
    (pkg_lib / "tsserver.js").write_text(json.dumps({"tool": "tsserver", "version": version}) + "\n")

    tsc_launcher = (
        f"#!{sys.executable}\n"
        "import json, pathlib, sys\n"
        "here = pathlib.Path(__file__).resolve().parent\n"
        "lib = here.parent / 'lib' / 'tsc.js'\n"
        "if not lib.is_file():\n"
        "    sys.stderr.write(\"Error: Cannot find module '../lib/tsc.js'\\n\")\n"
        "    raise SystemExit(1)\n"
        "meta = json.loads(lib.read_text())\n"
        "if '--version' in sys.argv[1:]:\n"
        "    print(f\"Version {meta['version']}\")\n"
        "    raise SystemExit(0)\n"
        "raise SystemExit(0)\n"
    )
    tsserver_launcher = (
        f"#!{sys.executable}\n"
        "import json, pathlib, sys\n"
        "here = pathlib.Path(__file__).resolve().parent\n"
        "lib = here.parent / 'lib' / 'tsserver.js'\n"
        "if not lib.is_file():\n"
        "    sys.stderr.write(\"Error: Cannot find module '../lib/tsserver.js'\\n\")\n"
        "    raise SystemExit(1)\n"
        "meta = json.loads(lib.read_text())\n"
        "for raw in sys.stdin:\n"
        "    raw = raw.strip()\n"
        "    if not raw:\n"
        "        continue\n"
        "    req = json.loads(raw)\n"
        "    cmd = req.get('command')\n"
        "    if cmd == 'status':\n"
        "        body = json.dumps({'seq': 0, 'type': 'response', 'command': 'status',\n"
        "                           'request_seq': req.get('seq', 1), 'success': True,\n"
        "                           'body': {'version': meta['version']}})\n"
        "        sys.stdout.write(f'Content-Length: {len(body)}\\r\\n\\r\\n{body}\\n')\n"
        "        sys.stdout.flush()\n"
        "    elif cmd == 'exit':\n"
        "        raise SystemExit(0)\n"
    )
    for path, content in ((pkg_bin / "tsc", tsc_launcher), (pkg_bin / "tsserver", tsserver_launcher)):
        path.write_text(content)
        path.chmod(0o755)
    for name in ("tsc", "tsserver"):
        link = bin_links / name
        if link.exists() or link.is_symlink():
            link.unlink()
        link.symlink_to(f"../typescript/bin/{name}")


def query_tsc_and_tsserver(copy_root, expected_version="5.9.3"):
    tsc = copy_root / "node_modules/.bin/tsc"
    tsserver = copy_root / "node_modules/.bin/tsserver"
    tsc_run = subprocess.run([str(tsc), "--version"], cwd=copy_root, capture_output=True, text=True, timeout=30)
    if tsc_run.returncode != 0:
        raise AssertionError(f"tsc failed ({tsc_run.returncode}): {tsc_run.stderr or tsc_run.stdout}")
    payload = (
        '{"seq":1,"type":"request","command":"status"}\n'
        '{"seq":2,"type":"request","command":"exit"}\n'
    )
    srv_run = subprocess.run(
        [str(tsserver)], cwd=copy_root, input=payload, capture_output=True, text=True, timeout=30
    )
    if srv_run.returncode != 0:
        raise AssertionError(f"tsserver failed ({srv_run.returncode}): {srv_run.stderr or srv_run.stdout}")
    status_obj = None
    for line in srv_run.stdout.splitlines():
        line = line.strip()
        if line.startswith("{") and '"command":"status"' in line.replace(" ", ""):
            status_obj = json.loads(line)
            break
    if status_obj is None:
        raise AssertionError(f"No status response from tsserver: {srv_run.stdout!r}")
    return tsc_run.stdout.strip(), status_obj


def _require_real_go():
    if not shutil.which("go") or not shutil.which("gofmt") or not shutil.which("cc"):
        raise unittest.SkipTest("Go toolchain with CGO is unavailable")
    probe = subprocess.run(["go", "version"], capture_output=True, text=True, timeout=10)
    if probe.returncode != 0:
        raise unittest.SkipTest("Go toolchain is unavailable")


def _require_real_rust():
    for tool in ("cargo", "rustc", "rustdoc"):
        if not shutil.which(tool):
            raise unittest.SkipTest("Rust toolchain (cargo, rustc, rustdoc) is unavailable")
    for sub in (["cargo", "fmt", "--version"], ["cargo", "clippy", "--version"]):
        if subprocess.run(sub, capture_output=True, timeout=10).returncode != 0:
            raise unittest.SkipTest("Rust rustfmt or clippy component is unavailable")


def install_offline_npm_typescript(root):
    """Install real TypeScript 5.9.3 from the local npm cache or raise SkipTest (never fall back)."""
    if not shutil.which("node") or not shutil.which("npm"):
        raise unittest.SkipTest("Node.js or npm is unavailable for real npm symlink tests")
    save(root / "package.json", TYPESCRIPT_PACKAGE_JSON)
    save(root / "package-lock.json", TYPESCRIPT_PACKAGE_LOCK)
    res = subprocess.run(
        ["npm", "ci", "--bin-links", "--offline", "--no-audit", "--no-fund", "--ignore-scripts"],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if res.returncode != 0:
        for created in ("package.json", "package-lock.json"):
            (root / created).unlink(missing_ok=True)
        shutil.rmtree(root / "node_modules", ignore_errors=True)
        details = f"{res.stderr or ''}\n{res.stdout or ''}".strip()
        if "ENOTCACHED" in details or "only-if-cached" in details:
            raise unittest.SkipTest("Offline npm cache for typescript@5.9.3 is unavailable")
        raise RuntimeError(f"Offline npm ci failed ({res.returncode}): {details}")
    if not (root / "node_modules/.bin/tsc").is_symlink():
        for created in ("package.json", "package-lock.json"):
            (root / created).unlink(missing_ok=True)
        shutil.rmtree(root / "node_modules", ignore_errors=True)
        raise unittest.SkipTest(
            "npm ci completed without creating node_modules/.bin/tsc symlink (bin-links disabled)"
        )


class HermeticSymlinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-symlink-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.state = self.base / "state"

    def make_project(self, language, name="project"):
        root = self.base / name
        root.mkdir(parents=True, exist_ok=True)
        if language == "go":
            (root / "go.mod").write_text("module example.test/symlinks\n\ngo 1.22\n")
            (root / "main.go").write_text("package main\n\nfunc main() {}\n")
        else:
            (root / "src").mkdir(parents=True, exist_ok=True)
            (root / "Cargo.toml").write_text(
                '[package]\nname = "symlinks"\nversion = "0.1.0"\nedition = "2021"\n'
            )
            (root / "src/lib.rs").write_text("pub fn ok() -> bool {\n    true\n}\n")
        return root

    def stub_provider(self, language, execute=None):
        if language == "go":
            identities = {"go": {"available": True}, "environment": {"CGO_ENABLED": "1"}}
        else:
            identities = {"cargo": {"available": True}, "rustc": {"available": True}}
        run_action = execute or (lambda *args: {"status": "pass", "reason": "Protocol pass"})
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(patch(f"wbc.providers.{language}.identities", return_value=identities))
        stack.enter_context(patch(f"wbc.providers.{language}.scope", return_value=({"selection": "fixture"}, [])))
        stack.enter_context(patch(f"wbc.providers.{language}.execute", side_effect=run_action))
        return stack

    def test_hermetic_tsc_and_tsserver_launchers_in_snapshot_and_work_copies(self):
        root = self.make_project("go", "hermetic-launchers")
        (root / ".gitignore").write_text("/node_modules/\n")
        write_hermetic_typescript_tree(root)

        # Confirm flattening breaks relative ../lib/tsc.js module resolution.
        flattened = self.base / "flattened"
        (flattened / "node_modules/.bin").mkdir(parents=True)
        shutil.copy2(root / "node_modules/typescript/bin/tsc", flattened / "node_modules/.bin/tsc")
        broken = subprocess.run(
            [str(flattened / "node_modules/.bin/tsc"), "--version"],
            cwd=flattened,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertNotEqual(broken.returncode, 0)
        self.assertIn("Cannot find module '../lib/tsc.js'", broken.stderr)

        inv = inventory(root, "go")
        for tool in ("tsc", "tsserver"):
            link_key = f"node_modules/.bin/{tool}"
            target_key = f"node_modules/typescript/bin/{tool}"
            self.assertEqual(
                inv[link_key],
                {
                    "kind": "symlink",
                    "link": f"../typescript/bin/{tool}",
                    "target": target_key,
                    "sha256": inv[target_key]["sha256"],
                    "mode": 0o755,
                },
            )

        save(
            root / ".wbc.json",
            {
                "schema_version": 2,
                "language": "go",
                "checks": [
                    {
                        "id": "tsc-version",
                        "argv": ["node_modules/.bin/tsc", "--version"],
                        "phase": "full",
                        "rule_ids": ["BUILD-01"],
                        "source_failure_codes": [1],
                    }
                ],
            },
        )

        with self.stub_provider("go"):
            checked = operate("check", root, "go", phase="full", state=self.state)
            self.assertEqual(checked["exit_code"], 0, checked["gaps"] or checked["findings"])
            status = operate("status", root, "go", state=self.state)
            self.assertEqual(status["exit_code"], 0, status["gaps"])

        snapshot = Path(checked["snapshot"])
        run_folder = Path(checked["evidence_path"])
        work_a = run_folder / "format/work"
        work_b = run_folder / "tsc-version/work"
        copies = (snapshot, work_a, work_b)
        for copy_dir in copies:
            for tool in ("tsc", "tsserver"):
                link = copy_dir / f"node_modules/.bin/{tool}"
                target = copy_dir / f"node_modules/typescript/bin/{tool}"
                self.assertTrue(link.is_symlink())
                self.assertEqual(os.readlink(link), f"../typescript/bin/{tool}")
                self.assertEqual(link.resolve(), target.resolve())
                self.assertNotEqual(link.resolve(), (root / f"node_modules/typescript/bin/{tool}").resolve())
            version_out, srv_status = query_tsc_and_tsserver(copy_dir)
            self.assertEqual(version_out, "Version 5.9.3")
            self.assertTrue(srv_status["success"])
            self.assertEqual(srv_status["body"]["version"], "5.9.3")

        # Writes through one work copy's symlink leave checkout, snapshot, and sibling copies untouched.
        original_tsc_bytes = (root / "node_modules/typescript/bin/tsc").read_bytes()
        (work_a / "node_modules/.bin/tsc").write_text("#!/bin/sh\necho mutated-work-a\n")
        self.assertEqual((root / "node_modules/typescript/bin/tsc").read_bytes(), original_tsc_bytes)
        self.assertEqual((snapshot / "node_modules/typescript/bin/tsc").read_bytes(), original_tsc_bytes)
        self.assertEqual((work_b / "node_modules/typescript/bin/tsc").read_bytes(), original_tsc_bytes)

        # A check mutating inputs through a relative symlink in its work copy is invalidated without touching checkout.
        save(
            root / ".wbc.json",
            {
                "schema_version": 2,
                "language": "go",
                "checks": [
                    {
                        "id": "mutates-through-link",
                        "argv": [
                            sys.executable,
                            "-c",
                            "from pathlib import Path; Path('node_modules/.bin/tsc').write_text('mutated\\n')",
                        ],
                        "phase": "full",
                        "rule_ids": ["BUILD-01"],
                        "source_failure_codes": [1],
                    }
                ],
            },
        )
        with self.stub_provider("go"):
            mutated_res = operate("check", root, "go", phase="full", state=self.state)
        self.assertEqual(mutated_res["exit_code"], 2)
        self.assertEqual(mutated_res["checks"][-1]["status"], "unknown")
        self.assertIn("changed declared inputs", mutated_res["checks"][-1]["reason"])
        self.assertEqual((root / "node_modules/typescript/bin/tsc").read_bytes(), original_tsc_bytes)

    def test_go_and_rust_lifecycle_before_and_after_npm_refresh_and_reinstall(self):
        for language in ("go", "rust"):
            with self.subTest(language=language):
                # 1. npm links exist before WBC setup.
                pre_root = self.make_project(language, f"{language}-npm-first")
                pre_state = self.base / f"{language}-npm-first-state"
                write_hermetic_typescript_tree(pre_root)
                with self.stub_provider(language):
                    self.assertEqual(operate("install", pre_root, language, state=pre_state)["exit_code"], 0)
                    self.assertTrue((pre_root / ".wbc.json").is_file())
                    self.assertTrue((pre_root / ".agents/skills/wbc/SKILL.md").is_file())
                    self.assertEqual(operate("doctor", pre_root, language, state=pre_state)["exit_code"], 0)
                    self.assertEqual(operate("prepare", pre_root, language, state=pre_state)["exit_code"], 0)
                    self.assertEqual(
                        operate("check", pre_root, language, phase="early", state=pre_state)["exit_code"], 0
                    )
                    self.assertEqual(
                        operate("check", pre_root, language, phase="full", state=pre_state)["exit_code"], 0
                    )
                    self.assertEqual(operate("status", pre_root, language, state=pre_state)["exit_code"], 0)
                    self.assertEqual(operate("uninstall", pre_root, language, state=pre_state)["exit_code"], 0)

                # 2. WBC setup first (including Codex hooks for refresh coverage), then npm install, refresh, reinstall.
                post_root = self.make_project(language, f"{language}-wbc-first")
                post_state = self.base / f"{language}-wbc-first-state"
                if shutil.which("git"):
                    subprocess.run(["git", "init", "-q"], cwd=post_root, check=True)
                (post_root / ".gitignore").write_text("/node_modules/\n")
                with self.stub_provider(language), patch(
                    "wbc.codex_installation.native_interface", return_value={"version": "fixture"}
                ):
                    self.assertEqual(
                        operate("install", post_root, language, state=post_state, host="codex")["exit_code"], 0
                    )
                    self.assertEqual(operate("doctor", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(operate("prepare", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(
                        operate("check", post_root, language, phase="full", state=post_state)["exit_code"], 0
                    )
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 0)

                    # Simulate npm ci adding gitignored node_modules/.bin symlinks.
                    write_hermetic_typescript_tree(post_root)
                    if shutil.which("git"):
                        ignored = subprocess.run(
                            ["git", "check-ignore", "node_modules/.bin/tsc", "node_modules/.bin/tsserver"],
                            cwd=post_root,
                            capture_output=True,
                        )
                        self.assertEqual(ignored.returncode, 0)

                    # Prior pre-npm evidence is stale because ignored inputs are part of the inventory.
                    stale = operate("status", post_root, language, state=post_state)
                    self.assertEqual(stale["exit_code"], 2)
                    self.assertEqual(stale["freshness"], "stale")

                    # Setup, doctor, prepare, early/full check, and status all succeed with .bin links present.
                    self.assertEqual(operate("install", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(operate("doctor", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(operate("prepare", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(
                        operate("check", post_root, language, phase="early", state=post_state)["exit_code"], 0
                    )
                    self.assertEqual(
                        operate("check", post_root, language, phase="full", state=post_state)["exit_code"], 0
                    )
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 0)

                    # Refresh owned skill and Codex hook templates while .bin symlinks are present.
                    updated_hooks = hook_configuration(post_root, language, post_state)
                    updated_hooks["description"] = "Updated hook template with npm links present"
                    with patch("wbc.codex_installation.hook_configuration", return_value=updated_hooks), patch(
                        "importlib.resources.files"
                    ) as pkg_files:
                        pkg_files.return_value.joinpath.return_value.read_bytes.return_value = b"Updated skill\n"
                        doc = operate("doctor", post_root, language, state=post_state)
                        self.assertEqual(doc["exit_code"], 2)
                        self.assertEqual(doc["agent_skill"]["sync_status"], "update_available")
                        self.assertEqual(doc["host"]["sync_status"], "update_available")
                        refreshed = operate("install", post_root, language, state=post_state)
                        self.assertEqual(refreshed["exit_code"], 0, refreshed["gaps"])
                        self.assertEqual(refreshed["agent_skill"]["sync_status"], "updated")
                        self.assertEqual(refreshed["host"]["sync_status"], "updated")
                        self.assertEqual(operate("doctor", post_root, language, state=post_state)["exit_code"], 0)

                    # Fresh check after skill refresh; then remove and cleanly reinstall dependencies.
                    self.assertEqual(
                        operate("check", post_root, language, phase="full", state=post_state)["exit_code"], 0
                    )
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 0)

                    shutil.rmtree(post_root / "node_modules")
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 2)
                    write_hermetic_typescript_tree(post_root)
                    # Identical dependency tree matches retained evidence and allows new checks.
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 0)

                    # Editing only an ignored compiler file invalidates prior evidence until restored or re-checked.
                    compiler_lib = post_root / "node_modules/typescript/lib/tsc.js"
                    original_lib = compiler_lib.read_bytes()
                    compiler_lib.write_text('{"tool": "tsc", "version": "5.9.4-patched"}\n')
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 2)
                    compiler_lib.write_bytes(original_lib)
                    self.assertEqual(operate("status", post_root, language, state=post_state)["exit_code"], 0)
                    self.assertEqual(
                        operate("check", post_root, language, phase="full", state=post_state)["exit_code"], 0
                    )
                    self.assertEqual(operate("uninstall", post_root, language, state=post_state)["exit_code"], 0)

    def test_evidence_and_snapshot_invalidation_and_copy_race_detection(self):
        root = self.make_project("go", "freshness-controls")
        write_hermetic_typescript_tree(root)
        # Pre-populate a byte-identical file with identical permissions before the baseline check,
        # so retargeting the symlink changes ONLY the link target without adding/changing any regular file.
        tsc_target = root / "node_modules/typescript/bin/tsc"
        identical_target = root / "node_modules/typescript/bin/tsc_identical"
        shutil.copy2(tsc_target, identical_target)
        link = root / "node_modules/.bin/tsc"

        with self.stub_provider("go"):
            checked = operate("check", root, "go", phase="full", state=self.state)
            self.assertEqual(checked["exit_code"], 0, checked["gaps"])
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)

            # 1. Retarget link to a byte-identical file.
            link.unlink()
            link.symlink_to("../typescript/bin/tsc_identical")
            res = operate("status", root, "go", state=self.state)
            self.assertEqual((res["exit_code"], res["freshness"]), (2, "stale"))

            # 2. Retarget link to an alternate relative spelling of the same target.
            link.unlink()
            link.symlink_to("./../typescript/bin/tsc")
            res = operate("status", root, "go", state=self.state)
            self.assertEqual((res["exit_code"], res["freshness"]), (2, "stale"))

            # 3. Replace link with a byte-identical regular file of the same mode.
            link.unlink()
            shutil.copy2(tsc_target, link)
            res = operate("status", root, "go", state=self.state)
            self.assertEqual((res["exit_code"], res["freshness"]), (2, "stale"))

            # Restore original link -> evidence matches again.
            link.unlink()
            link.symlink_to("../typescript/bin/tsc")
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)

            # 4. Replace regular file with a relative symlink to a byte-identical regular file.
            identical_target.unlink()
            identical_target.symlink_to("tsc")
            res = operate("status", root, "go", state=self.state)
            self.assertEqual((res["exit_code"], res["freshness"]), (2, "stale"))
            identical_target.unlink()
            shutil.copy2(tsc_target, identical_target)
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)

            # 5. Change target contents or target mode.
            original_bytes = tsc_target.read_bytes()
            tsc_target.write_bytes(original_bytes + b"\n# comment\n")
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 2)
            tsc_target.write_bytes(original_bytes)
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)

            tsc_target.chmod(0o644)
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 2)
            tsc_target.chmod(0o755)
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)

            # 6. Altering the retained snapshot rejects reuse across status and review material.
            snapshot = Path(checked["snapshot"])
            snap_link = snapshot / "node_modules/.bin/tsc"
            snap_target = snapshot / "node_modules/typescript/bin/tsc"
            pack = read_pack("go")

            # 6a. Retarget snapshot link to byte-identical file in snapshot.
            snap_link.unlink()
            snap_link.symlink_to("../typescript/bin/tsc_identical")
            snap_res = operate("status", root, "go", state=self.state)
            self.assertEqual(snap_res["exit_code"], 2)
            self.assertIn("Retained snapshot is missing or changed", str(snap_res["gaps"]))
            with self.assertRaisesRegex(Gap, "Review source changed"):
                material(checked, {}, pack, "rev-snap-retarget", 2 * 1024 * 1024)

            # 6b. Replace snapshot link with a byte-identical regular file.
            snap_link.unlink()
            shutil.copy2(snap_target, snap_link)
            snap_res = operate("status", root, "go", state=self.state)
            self.assertEqual(snap_res["exit_code"], 2)
            self.assertIn("Retained snapshot is missing or changed", str(snap_res["gaps"]))
            with self.assertRaisesRegex(Gap, "Review source changed"):
                material(checked, {}, pack, "rev-snap-flattened", 2 * 1024 * 1024)

            # Restore snapshot link and verify clean status + review material.
            snap_link.unlink()
            snap_link.symlink_to("../typescript/bin/tsc")
            self.assertEqual(operate("status", root, "go", state=self.state)["exit_code"], 0)
            req = material(checked, {}, pack, "rev-snap-ok", 2 * 1024 * 1024)
            self.assertIn("node_modules/.bin/tsc", req["change"]["source_manifest"])

        # 7. Detect changes DURING copying before publishing a current pass.
        race_state = self.base / "race-state"
        real_symlink = os.symlink
        real_copy2 = shutil.copy2

        # 7a. Retarget symlink to byte-identical file right before copy_inputs copies it.
        def retarget_before_copy(root_arg, target_arg, files_arg, lang_arg):
            if target_arg.name == "snapshot":
                link.unlink()
                link.symlink_to("../typescript/bin/tsc_identical")
            return copy_inputs(root_arg, target_arg, files_arg, lang_arg)

        with self.stub_provider("go"):
            with patch("wbc.core.copy_inputs", side_effect=retarget_before_copy):
                raced = operate("check", root, "go", phase="full", state=race_state)
            self.assertEqual(raced["exit_code"], 2)
            self.assertIn("Inputs changed while copying", str(raced["gaps"]))
            link.unlink()
            link.symlink_to("../typescript/bin/tsc")
            raced_status = operate("status", root, "go", state=race_state)
            self.assertEqual(raced_status["exit_code"], 2)
            self.assertIn("No retained check evidence", str(raced_status["gaps"]))

        # 7b. Replace symlink with byte-identical regular file right before copy_inputs copies it,
        # and replace regular file with external symlink right before shutil.copy2.
        def flatten_link_before_copy(root_arg, target_arg, files_arg, lang_arg):
            if target_arg.name == "snapshot":
                link.unlink()
                shutil.copy2(tsc_target, link)
            return copy_inputs(root_arg, target_arg, files_arg, lang_arg)

        with self.stub_provider("go"):
            with patch("wbc.core.copy_inputs", side_effect=flatten_link_before_copy):
                raced_flat = operate("check", root, "go", phase="full", state=race_state)
            self.assertEqual(raced_flat["exit_code"], 2)
            self.assertIn("Inputs changed while copying", str(raced_flat["gaps"]))
            link.unlink()
            link.symlink_to("../typescript/bin/tsc")
            flat_status = operate("status", root, "go", state=race_state)
            self.assertEqual(flat_status["exit_code"], 2)
            self.assertIn("No retained check evidence", str(flat_status["gaps"]))

        outside_secret = self.base / "outside-secret.txt"
        outside_secret.write_text("do not copy\n")

        def swap_regular_to_external_symlink(src, dst, *, follow_symlinks=True):
            if Path(src) == tsc_target:
                tsc_target.unlink()
                tsc_target.symlink_to(outside_secret)
            return real_copy2(src, dst, follow_symlinks=follow_symlinks)

        try:
            with self.stub_provider("go"):
                with patch("wbc.common.shutil.copy2", side_effect=swap_regular_to_external_symlink):
                    raced_ext = operate("check", root, "go", phase="full", state=race_state)
                self.assertEqual(raced_ext["exit_code"], 2)
                ext_status = operate("status", root, "go", state=race_state)
                self.assertEqual(ext_status["exit_code"], 2)
                self.assertIn("Unsupported symlink", str(ext_status["gaps"]))
        finally:
            if tsc_target.exists() or tsc_target.is_symlink():
                tsc_target.unlink()
            shutil.copy2(identical_target, tsc_target)
            _ = real_symlink

        # 7c. Retarget symlink to byte-identical file DURING check execution (after snapshot is copied).
        def retarget_during_check(action, *args):
            if action == "format":
                link.unlink()
                link.symlink_to("../typescript/bin/tsc_identical")
            return {"status": "pass", "reason": "Protocol"}

        with self.stub_provider("go", execute=retarget_during_check):
            during = operate("check", root, "go", phase="full", state=race_state)
            during_status = operate("status", root, "go", state=race_state)
        self.assertEqual(during["exit_code"], 2)
        self.assertEqual(during["freshness"], "stale")
        self.assertEqual(during_status["exit_code"], 2)
        self.assertIn("Retained run did not establish current evidence", str(during_status["gaps"]))

    def test_path_specific_refusals_for_unsupported_symlinks(self):
        outside = self.base / "outside.txt"
        outside.write_text("external\n")
        for language in ("go", "rust"):
            with self.subTest(language=language):
                root = self.make_project(language, f"refusals-{language}")
                (root / ".git").mkdir()
                (root / ".git/HEAD").write_text("ref: refs/heads/main\n")
                (root / "target/debug").mkdir(parents=True)
                (root / "target/debug/out").write_text("build output\n")
                (root / "sub").mkdir()
                (root / "sub/real.txt").write_text("real\n")
                anchor = "main.go" if language == "go" else "Cargo.toml"

                cases = [
                    ("sub/external", "../../outside.txt", "external target"),
                    ("sub/reenter", f"../../{root.name}/{anchor}", "external target"),
                    ("sub/dangling", "../missing.txt", "dangling target"),
                    ("sub/missing_parent", "../no_such_dir/../" + anchor, "dangling target"),
                    ("sub/file_parent", f"../{anchor}/../{anchor}", "non-directory parent"),
                    ("sub/self_cycle", "self_cycle", "cyclic symlink"),
                    ("sub/git_excluded", "../.git/HEAD", "excluded target"),
                    ("sub/git_traverse", f"../.git/../{anchor}", "excluded target"),
                    ("sub/abs_internal", str(root / anchor), "absolute target"),
                    ("sub/abs_external", str(outside), "absolute target"),
                    ("sub/dir_internal", "../sub", "directory target"),
                    ("sub/dir_root", "..", "directory target"),
                    ("sub/dir_dot", ".", "directory target"),
                    ("sub/trailing_slash", "real.txt/", "directory target"),
                ]
                if language == "rust":
                    cases.append(("sub/rust_target", "../target/debug/out", "excluded target"))

                for rel, link_target, expected_reason in cases:
                    with self.subTest(case=rel):
                        path = root / rel
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.symlink_to(link_target)
                        try:
                            with self.assertRaises(Gap) as ctx:
                                inventory(root, language)
                            self.assertIn(f"Unsupported symlink: {rel}", str(ctx.exception))
                            self.assertIn(expected_reason, str(ctx.exception))
                            with self.stub_provider(language):
                                res = operate("install", root, language, state=self.base / f"st-{language}-{Path(rel).name}")
                            self.assertEqual(res["exit_code"], 2)
                            self.assertIn(f"Unsupported symlink: {rel}", str(res["gaps"]))
                        finally:
                            path.unlink()

                # Multi-hop symlink chain (hop1 -> hop2 -> real.txt).
                hop2 = root / "sub/hop2"
                hop1 = root / "sub/hop1"
                hop2.symlink_to("real.txt")
                hop1.symlink_to("hop2")
                try:
                    with self.assertRaises(Gap) as ctx:
                        inventory(root, language)
                    self.assertIn("Unsupported symlink: sub/hop1", str(ctx.exception))
                    self.assertIn("chained symlink", str(ctx.exception))
                finally:
                    hop1.unlink()
                    hop2.unlink()

                # Link traversing a symlinked directory (a_via_dir -> z_dir_alias/real.txt).
                dir_alias = root / "z_dir_alias"
                via_dir = root / "a_via_dir"
                dir_alias.symlink_to("sub")
                via_dir.symlink_to("z_dir_alias/real.txt")
                try:
                    with self.assertRaises(Gap) as ctx:
                        inventory(root, language)
                    self.assertIn("Unsupported symlink: a_via_dir", str(ctx.exception))
                    self.assertIn("chained symlink", str(ctx.exception))
                finally:
                    via_dir.unlink()
                    dir_alias.unlink()

                # 2-hop cycle (cycle_a -> cycle_b, cycle_b -> cycle_a) and directory-assisted cycle.
                cycle_a = root / "sub/cycle_a"
                cycle_b = root / "sub/cycle_b"
                cycle_a.symlink_to("cycle_b")
                cycle_b.symlink_to("cycle_a")
                try:
                    with self.assertRaises(Gap) as ctx:
                        inventory(root, language)
                    self.assertIn("Unsupported symlink: sub/cycle_a", str(ctx.exception))
                    self.assertIn("cyclic symlink", str(ctx.exception))
                finally:
                    cycle_a.unlink()
                    cycle_b.unlink()

                loop_dir = root / "z_loop_dir"
                loop_entry = root / "a_loop_entry"
                loop_dir.symlink_to(".")
                loop_entry.symlink_to("z_loop_dir/a_loop_entry")
                try:
                    with self.assertRaises(Gap) as ctx:
                        inventory(root, language)
                    self.assertIn("Unsupported symlink: a_loop_entry", str(ctx.exception))
                    self.assertIn("cyclic symlink", str(ctx.exception))
                finally:
                    loop_entry.unlink()
                    loop_dir.unlink()

                # Active .venv-wbc excluded target.
                venv = root / ".venv-wbc"
                venv.mkdir()
                (venv / "tool-data").write_text("venv internal\n")
                venv_link = root / "sub/venv_link"
                venv_link.symlink_to("../.venv-wbc/tool-data")
                try:
                    with patch("wbc.common.sys.prefix", str(venv)):
                        with self.assertRaises(Gap) as ctx:
                            inventory(root, language)
                        self.assertIn("Unsupported symlink: sub/venv_link", str(ctx.exception))
                        self.assertIn("excluded target", str(ctx.exception))
                finally:
                    venv_link.unlink()
                    shutil.rmtree(venv)

                # Special-file (FIFO) target, both when symlink sorts before and after the FIFO.
                fifo = root / "sub/pipe.fifo"
                os.mkfifo(fifo)
                try:
                    for link_name in ("sub/a_fifo_link", "sub/z_fifo_link"):
                        special_link = root / link_name
                        special_link.symlink_to("pipe.fifo")
                        try:
                            with self.assertRaises(Gap) as ctx:
                                inventory(root, language)
                            self.assertIn(f"Unsupported symlink: {link_name}", str(ctx.exception))
                            self.assertIn("special-file target", str(ctx.exception))
                        finally:
                            special_link.unlink()
                finally:
                    fifo.unlink()

    def test_configuration_skill_hook_and_ownership_protections_preserved(self):
        root = self.make_project("go", "ownership-protections")
        state = self.base / "ownership-state"
        policy_copy = root / "policy-template.json"
        save(policy_copy, {"schema_version": 2, "language": "go"})

        # 1. Relative .wbc.json symlink to an inventoried regular file is rejected across all operations.
        config = root / ".wbc.json"
        config.symlink_to("policy-template.json")
        with self.stub_provider("go"):
            for op in ("install", "doctor", "prepare", "check", "status"):
                res = operate(op, root, "go", state=state)
                self.assertEqual(res["exit_code"], 2, op)
                self.assertIn("Configuration symlinks are unsupported: .wbc.json", str(res["gaps"]))
        self.assertTrue(config.is_symlink())
        self.assertTrue(policy_copy.is_file())
        config.unlink()

        # 2. Unowned relative skill and hook symlinks to inventoried files are rejected and preserved on fresh install.
        readme = root / "README.md"
        readme.write_text("# Project instructions\n")
        skill = root / ".agents/skills/wbc/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.symlink_to("../../../README.md")
        with self.stub_provider("go"):
            res = operate("install", root, "go", state=state)
            self.assertEqual(res["exit_code"], 2)
            self.assertIn("Unowned project skill exists", str(res["gaps"]))
            self.assertTrue(skill.is_symlink())
            self.assertEqual(readme.read_text(), "# Project instructions\n")
            self.assertEqual(operate("uninstall", root, "go", state=state)["exit_code"], 0)
            self.assertTrue(skill.is_symlink())
        skill.unlink()

        user_hooks = root / "custom-hooks.json"
        user_hooks.write_text('{"hooks": {}}\n')
        hooks = root / ".codex/hooks.json"
        hooks.parent.mkdir(parents=True)
        hooks.symlink_to("../custom-hooks.json")
        with self.stub_provider("go"), patch(
            "wbc.codex_installation.native_interface", return_value={"version": "fixture"}
        ):
            res = operate("install", root, "go", state=state, host="codex")
            self.assertEqual(res["exit_code"], 2)
            self.assertIn("Unowned .codex/hooks.json exists", str(res["gaps"]))
            self.assertTrue(hooks.is_symlink())
            self.assertEqual(user_hooks.read_text(), '{"hooks": {}}\n')
            self.assertEqual(operate("uninstall", root, "go", state=state)["exit_code"], 0)
            self.assertTrue(hooks.is_symlink())
        hooks.unlink()

        # 3. Replacing installed policy, skill, hooks, or ownership witnesses with relative symlinks fails closed.
        clean_state = self.base / "clean-ownership-state"
        with self.stub_provider("go"), patch(
            "wbc.codex_installation.native_interface", return_value={"version": "fixture"}
        ):
            installed = operate("install", root, "go", state=clean_state, host="codex")
            self.assertEqual(installed["exit_code"], 0, installed["gaps"])

            # Replace skill with relative symlink to README.md.
            skill_bytes = skill.read_bytes()
            skill.unlink()
            skill.symlink_to("../../../README.md")
            for op in ("doctor", "install", "uninstall"):
                self.assertEqual(operate(op, root, "go", state=clean_state)["exit_code"], 2)
                self.assertTrue(skill.is_symlink())
                self.assertEqual(readme.read_text(), "# Project instructions\n")
            # Restore via hard link to witness, and re-add hooks removed before uninstall halted on skill.
            skill.unlink()
            skill_witness = next(skill.parent.glob(".wbc-install-*.tmp"))
            os.link(skill_witness, skill)
            self.assertEqual(skill.read_bytes(), skill_bytes)
            self.assertEqual(operate("install", root, "go", state=clean_state, host="codex")["exit_code"], 0)
            self.assertEqual(operate("doctor", root, "go", state=clean_state)["exit_code"], 0)

            # Replace hooks with relative symlink to custom-hooks.json.
            hooks.unlink()
            hooks.symlink_to("../custom-hooks.json")
            for op in ("doctor", "install", "uninstall"):
                self.assertEqual(operate(op, root, "go", state=clean_state)["exit_code"], 2)
                self.assertTrue(hooks.is_symlink())
                self.assertEqual(user_hooks.read_text(), '{"hooks": {}}\n')
            hooks.unlink()
            hook_witness = next(hooks.parent.glob(".wbc-install-*.tmp"))
            os.link(hook_witness, hooks)
            self.assertEqual(operate("doctor", root, "go", state=clean_state)["exit_code"], 0)

            # Replace root witness with relative symlink to policy-template.json.
            root_witness = next(root.glob(".wbc-install-*.tmp"))
            witness_backup = self.base / "witness-backup"
            os.link(root_witness, witness_backup)
            root_witness.unlink()
            root_witness.symlink_to("policy-template.json")
            for op in ("doctor", "install", "uninstall"):
                self.assertEqual(operate(op, root, "go", state=clean_state)["exit_code"], 2)
                self.assertTrue(root_witness.is_symlink())
                self.assertTrue(policy_copy.is_file())
            root_witness.unlink()
            os.link(witness_backup, root_witness)
            self.assertEqual(operate("install", root, "go", state=clean_state, host="codex")["exit_code"], 0)
            self.assertEqual(operate("doctor", root, "go", state=clean_state)["exit_code"], 0)
            self.assertEqual(operate("uninstall", root, "go", state=clean_state)["exit_code"], 0)

    def test_snapshot_mutation_during_checking_cannot_publish_pass(self):
        # Verify first, penultimate, and final checker stages in both Go and Rust,
        # including when a prior passing latest.json already exists.
        stages = {
            "go": ("format", "race", "audit"),
            "rust": ("format", "tests", "audit"),
        }
        for language, trigger_actions in stages.items():
            for trigger_action in trigger_actions:
                for tamper_kind in ("retarget_identical", "flatten_regular", "retarget_external"):
                    with self.subTest(language=language, trigger=trigger_action, tamper=tamper_kind):
                        root = self.make_project(
                            language, f"snap-tamper-{language}-{trigger_action}-{tamper_kind}"
                        )
                        state = self.base / f"snap-state-{language}-{trigger_action}-{tamper_kind}"
                        write_hermetic_typescript_tree(root)
                        tsc_target = root / "node_modules/typescript/bin/tsc"
                        shutil.copy2(tsc_target, root / "node_modules/typescript/bin/tsc_identical")
                        location = state_location(root, language, state)

                        with self.stub_provider(language):
                            clean = operate("check", root, language, phase="full", state=state)
                            self.assertEqual(clean["exit_code"], 0, clean["gaps"])
                            self.assertEqual(operate("status", root, language, state=state)["exit_code"], 0)

                        def tamper_during_action(action, work, *args):
                            if action == trigger_action:
                                snapshot = work.parent.parent / "snapshot"
                                snap_link = snapshot / "node_modules/.bin/tsc"
                                snap_target = snapshot / "node_modules/typescript/bin/tsc"
                                snap_link.unlink()
                                if tamper_kind == "retarget_identical":
                                    snap_link.symlink_to("../typescript/bin/tsc_identical")
                                elif tamper_kind == "flatten_regular":
                                    shutil.copy2(snap_target, snap_link)
                                else:
                                    snap_link.symlink_to("/bin/sh")
                            return {"status": "pass", "reason": "Protocol"}

                        with self.stub_provider(language, execute=tamper_during_action):
                            checked = operate("check", root, language, phase="full", state=state)
                            status = operate("status", root, language, state=state)

                        self.assertEqual(checked["exit_code"], 2, checked)
                        self.assertEqual(checked["verdict"], "incomplete")
                        self.assertFalse(checked["assessment_complete"])
                        self.assertEqual(checked["freshness"], "unavailable")
                        self.assertEqual(checked["findings"], [])

                        latest = read(location / "latest.json")["record"]
                        self.assertEqual(latest["exit_code"], 2)
                        self.assertEqual(latest["verdict"], "incomplete")
                        self.assertFalse(latest["assessment_complete"])
                        self.assertEqual(latest["freshness"], "unavailable")
                        self.assertEqual(latest["findings"], [])

                        self.assertEqual(status["exit_code"], 2)
                        self.assertEqual(status["verdict"], "incomplete")

    def test_interrupted_check_with_modified_snapshot_clears_prior_findings(self):
        root = self.make_project("go", "interrupt-snapshot-tamper")
        state = self.base / "interrupt-snapshot-state"
        write_hermetic_typescript_tree(root)
        tsc_target = root / "node_modules/typescript/bin/tsc"
        shutil.copy2(tsc_target, root / "node_modules/typescript/bin/tsc_identical")
        location = state_location(root, "go", state)

        def fail_then_tamper_and_interrupt(action, work, *args):
            if action == "format":
                return {"status": "violation", "reason": "Confirmed protocol failure"}
            snapshot = work.parent.parent / "snapshot"
            snap_link = snapshot / "node_modules/.bin/tsc"
            snap_link.unlink()
            snap_link.symlink_to("../typescript/bin/tsc_identical")
            raise KeyboardInterrupt

        with self.stub_provider("go", execute=fail_then_tamper_and_interrupt):
            checked = operate("check", root, "go", phase="full", state=state)
            status = operate("status", root, "go", state=state)

        self.assertEqual(checked["exit_code"], 2)
        self.assertEqual(checked["verdict"], "incomplete")
        self.assertEqual(checked["freshness"], "unavailable")
        self.assertEqual(checked["findings"], [])
        latest = read(location / "latest.json")["record"]
        self.assertEqual(latest["findings"], [])
        self.assertEqual(latest["freshness"], "unavailable")
        self.assertEqual(status["exit_code"], 2)

    def test_symlink_traversing_empty_intermediate_directories(self):
        for language in ("go", "rust"):
            with self.subTest(language=language):
                root = self.make_project(language, f"empty-dir-traversal-{language}")
                state = self.base / f"empty-dir-state-{language}"
                (root / "tools/empty/nested").mkdir(parents=True)
                entry = root / "tools/entry"
                entry.write_text("#!/bin/sh\nexit 0\n")
                entry.chmod(0o755)
                (root / "alias").symlink_to("tools/empty/../entry")
                (root / "deep_alias").symlink_to("tools/empty/nested/../../entry")

                inv = inventory(root, language)
                self.assertEqual(inv["alias"]["target"], "tools/entry")
                self.assertEqual(inv["deep_alias"]["target"], "tools/entry")

                with self.stub_provider(language):
                    self.assertEqual(operate("prepare", root, language, state=state)["exit_code"], 0)
                    installed = operate("install", root, language, state=state)
                    self.assertEqual(installed["exit_code"], 0, installed["gaps"])
                    # Add a custom check that executes ./alias inside the isolated work copy.
                    policy = read(root / ".wbc.json")
                    rule_id = "BUILD-01" if language == "go" else "DEP-01"
                    policy["checks"] = [
                        {
                            "id": "run-alias",
                            "argv": ["./alias"],
                            "phase": "full",
                            "rule_ids": [rule_id],
                            "source_failure_codes": [1],
                        }
                    ]
                    (root / ".wbc.json").write_text(json.dumps(policy, indent=2) + "\n")

                    self.assertEqual(operate("doctor", root, language, state=state)["exit_code"], 0)
                    early = operate("check", root, language, phase="early", state=state)
                    self.assertEqual(early["exit_code"], 0, early["gaps"])
                    full = operate("check", root, language, phase="full", state=state)
                    self.assertEqual(full["exit_code"], 0, full["gaps"] or full["findings"])
                    self.assertEqual(operate("status", root, language, state=state)["exit_code"], 0)

                    snapshot = Path(full["snapshot"])
                    self.assertTrue((snapshot / "tools/empty/nested").is_dir())
                    self.assertEqual((snapshot / "alias").resolve(), (snapshot / "tools/entry").resolve())
                    self.assertEqual((snapshot / "deep_alias").resolve(), (snapshot / "tools/entry").resolve())

                    # Removing the empty traversed directory from the retained snapshot makes the link dangling.
                    shutil.rmtree(snapshot / "tools/empty")
                    self.assertEqual(operate("status", root, language, state=state)["exit_code"], 2)

    def test_filesystem_case_and_unicode_normalization_aliases(self):
        root = self.make_project("go", "fs-aliases")
        state = self.base / "fs-aliases-state"

        # 1. Case-folding probe (e.g. macOS case-insensitive APFS).
        (root / "Tools/Empty").mkdir(parents=True)
        tool = root / "Tools/Tool"
        tool.write_text("#!/bin/sh\nexit 0\n")
        tool.chmod(0o755)
        case_insensitive = (root / "tools/tool").exists() and os.path.samefile(tool, root / "tools/tool")
        (root / "alias_case").symlink_to("tools/empty/../tool")
        if case_insensitive:
            # Also verify hard-linked siblings in the same directory disambiguate by folded name.
            hard_a = root / "Tools/Hard_A"
            hard_b = root / "Tools/Hard_B"
            hard_a.write_text("shared inode\n")
            os.link(hard_a, hard_b)
            (root / "alias_hard").symlink_to("tools/hard_b")

            inv = inventory(root, "go")
            self.assertEqual(inv["alias_case"]["link"], "tools/empty/../tool")
            self.assertEqual(inv["alias_case"]["target"], "Tools/Tool")
            self.assertEqual(inv["alias_hard"]["target"], "Tools/Hard_B")

            with self.stub_provider("go"):
                self.assertEqual(operate("install", root, "go", state=state)["exit_code"], 0)
                self.assertEqual(operate("doctor", root, "go", state=state)["exit_code"], 0)
                self.assertEqual(operate("prepare", root, "go", state=state)["exit_code"], 0)
                checked = operate("check", root, "go", phase="full", state=state)
                self.assertEqual(checked["exit_code"], 0, checked["gaps"])
                self.assertEqual(operate("status", root, "go", state=state)["exit_code"], 0)
                self.assertEqual(operate("uninstall", root, "go", state=state)["exit_code"], 0)

            # Case-different self-cycle and bidirectional case aliases of excluded directories (.git/.Git, target/Target).
            self_cycle = root / "SelfCycle"
            self_cycle.symlink_to("selfcycle")
            try:
                with self.assertRaises(Gap) as ctx:
                    inventory(root, "go")
                self.assertIn("cyclic symlink", str(ctx.exception))
            finally:
                self_cycle.unlink()

            for disk_git, link_git in ((".git", ".GIT/HEAD"), (".Git", ".git/HEAD")):
                with self.subTest(disk_git=disk_git, link_git=link_git):
                    (root / disk_git).mkdir()
                    (root / disk_git / "HEAD").write_text("ref: refs/heads/main\n")
                    try:
                        # Excluded directory must never enter inventory even when capitalized on disk.
                        self.assertFalse(any(k.lower().startswith(".git/") for k in inventory(root, "go")))
                        git_alias = root / "git_alias"
                        git_alias.symlink_to(link_git)
                        try:
                            with self.assertRaises(Gap) as ctx:
                                inventory(root, "go")
                            self.assertIn("excluded target", str(ctx.exception))
                        finally:
                            git_alias.unlink()
                    finally:
                        shutil.rmtree(root / disk_git)

            rust_root = self.make_project("rust", "rust-case-excluded")
            for disk_target, link_target in (("target", "Target/entry"), ("Target", "target/entry")):
                with self.subTest(disk_target=disk_target, link_target=link_target):
                    (rust_root / disk_target).mkdir()
                    (rust_root / disk_target / "entry").write_text("artifact\n")
                    try:
                        # Capitalized Target on case-insensitive disk must be omitted from Rust inventory and snapshots.
                        self.assertFalse(any(k.lower().startswith("target/") for k in inventory(rust_root, "rust")))
                        with self.stub_provider("rust"):
                            r_checked = operate(
                                "check", rust_root, "rust", phase="full", state=self.base / f"rs-{disk_target}"
                            )
                        self.assertEqual(r_checked["exit_code"], 0, r_checked["gaps"])
                        self.assertFalse((Path(r_checked["snapshot"]) / disk_target).exists())

                        target_alias = rust_root / "target_alias"
                        target_alias.symlink_to(link_target)
                        try:
                            with self.assertRaises(Gap) as ctx:
                                inventory(rust_root, "rust")
                            self.assertIn("excluded target", str(ctx.exception))
                            with self.stub_provider("rust"):
                                rejected = operate(
                                    "check",
                                    rust_root,
                                    "rust",
                                    phase="full",
                                    state=self.base / f"rs-rej-{disk_target}",
                                )
                            self.assertEqual(rejected["exit_code"], 2)
                        finally:
                            target_alias.unlink()
                    finally:
                        shutil.rmtree(rust_root / disk_target)
            (root / "alias_hard").unlink()
        else:
            with self.assertRaises(Gap) as ctx:
                inventory(root, "go")
            self.assertIn("dangling target", str(ctx.exception))
        (root / "alias_case").unlink()
        shutil.rmtree(root / "Tools")

        # 2. Unicode NFC vs NFD equivalence probe (e.g. macOS APFS/HFS+).
        nfc_dir = unicodedata.normalize("NFC", "caf\u00e9")
        nfd_dir = unicodedata.normalize("NFD", "caf\u00e9")
        nfc_file = unicodedata.normalize("NFC", "r\u00e9sum\u00e9.txt")
        nfd_file = unicodedata.normalize("NFD", "r\u00e9sum\u00e9.txt")
        self.assertNotEqual(nfc_dir, nfd_dir)
        self.assertNotEqual(nfc_file, nfd_file)

        (root / nfc_dir).mkdir()
        disk_target = root / nfc_dir / nfc_file
        disk_target.write_text("unicode content\n")
        nfd_probe = root / nfd_dir / nfd_file
        norm_insensitive = nfd_probe.exists() and os.path.samefile(disk_target, nfd_probe)
        (root / "unicode_link").symlink_to(f"{nfd_dir}/{nfd_file}")
        if norm_insensitive:
            on_disk_dir = next(p.name for p in root.iterdir() if os.path.samefile(p, root / nfc_dir))
            on_disk_file = next(p.name for p in (root / on_disk_dir).iterdir())
            expected_rel = f"{on_disk_dir}/{on_disk_file}"
            inv = inventory(root, "go")
            self.assertEqual(inv["unicode_link"]["target"], expected_rel)
            with self.stub_provider("go"):
                u_state = self.base / "unicode-state"
                self.assertEqual(operate("install", root, "go", state=u_state)["exit_code"], 0)
                self.assertEqual(operate("check", root, "go", phase="full", state=u_state)["exit_code"], 0)
                self.assertEqual(operate("status", root, "go", state=u_state)["exit_code"], 0)
                self.assertEqual(operate("uninstall", root, "go", state=u_state)["exit_code"], 0)
        else:
            with self.assertRaises(Gap) as ctx:
                inventory(root, "go")
            self.assertIn("dangling target", str(ctx.exception))

    def test_offline_npm_installer_classification_is_hermetic(self):
        project = self.base / "npm-classification-project"
        project.mkdir()

        # 1. Cache miss (ENOTCACHED) skips with explicit cache unavailable reason, and passes --bin-links.
        seen_argv = []

        def fake_cache_miss(argv, **kwargs):
            seen_argv.append(list(argv))
            return subprocess.CompletedProcess(
                argv, 1, stdout="", stderr="npm error code ENOTCACHED\ncache mode is 'only-if-cached'\n"
            )

        with patch("shutil.which", return_value="/usr/local/bin/npm"), patch(
            "subprocess.run", side_effect=fake_cache_miss
        ):
            with self.assertRaises(unittest.SkipTest) as ctx:
                install_offline_npm_typescript(project)
        self.assertIn("Offline npm cache for typescript@5.9.3 is unavailable", str(ctx.exception))
        self.assertEqual(len(seen_argv), 1)
        self.assertIn("--bin-links", seen_argv[0])
        self.assertFalse((project / "package.json").exists())

        # 2. Exit 0 without .bin/tsc symlink reports bin-links disabled, never cache unavailable.
        def fake_no_bin_links(argv, **kwargs):
            (project / "node_modules/typescript/bin").mkdir(parents=True, exist_ok=True)
            (project / "node_modules/typescript/bin/tsc").write_text("#!/usr/bin/env node\n")
            return subprocess.CompletedProcess(argv, 0, stdout="added 1 package\n", stderr="")

        with patch("shutil.which", return_value="/usr/local/bin/npm"), patch(
            "subprocess.run", side_effect=fake_no_bin_links
        ):
            with self.assertRaises(unittest.SkipTest) as ctx:
                install_offline_npm_typescript(project)
        self.assertIn("bin-links", str(ctx.exception))
        self.assertNotIn("cache", str(ctx.exception).lower())
        self.assertFalse((project / "node_modules").exists())

        # 3. Non-cache npm error fails loudly instead of masking as cache unavailable.
        def fake_corrupt(argv, **kwargs):
            return subprocess.CompletedProcess(argv, 1, stdout="", stderr="npm error code EINTEGRITY\n")

        with patch("shutil.which", return_value="/usr/local/bin/npm"), patch(
            "subprocess.run", side_effect=fake_corrupt
        ):
            with self.assertRaisesRegex(RuntimeError, "EINTEGRITY"):
                install_offline_npm_typescript(project)

    def test_active_venv_case_aliases_and_declared_input_boundaries(self):
        root = self.make_project("go", "active-venv-boundaries")
        probe = root / "ProbeCase"
        probe.write_text("probe\n")
        case_insensitive = (root / "probecase").exists() and os.path.samefile(probe, root / "probecase")
        probe.unlink()

        disk_names = (".venv-wbc", ".VENV-WBC") if case_insensitive else (".venv-wbc",)
        for disk_name in disk_names:
            with self.subTest(disk_name=disk_name):
                venv = root / disk_name
                (venv / "bin").mkdir(parents=True)
                marker = venv / "marker.txt"
                marker.write_text("env data\n")
                (venv / "bin/python3").symlink_to(sys.executable)
                try:
                    with patch("wbc.common.sys.prefix", str(venv)), self.stub_provider("go"):
                        detected = project_environment(root)
                        self.assertIsNotNone(detected)
                        self.assertTrue(os.path.samefile(detected, venv))

                        # Active venv (even when created as .VENV-WBC on disk) must be completely omitted from inventory.
                        inv = inventory(root, "go")
                        self.assertFalse(any(k.lower().startswith(".venv-wbc/") for k in inv), inv)

                        alias_spellings = (".venv-wbc", ".VENV-WBC") if case_insensitive else (".venv-wbc",)
                        for spelling in alias_spellings:
                            # Symlinks into the active environment are rejected regardless of spelling.
                            env_link = root / "env_link"
                            env_link.symlink_to(f"{spelling}/marker.txt")
                            try:
                                with self.assertRaises(Gap) as ctx:
                                    inventory(root, "go")
                                self.assertIn("excluded target", str(ctx.exception))
                            finally:
                                env_link.unlink()

                            # Declared inputs, contracts, and ruleset scope inside active venv are rejected by identity.
                            for field in ("inputs", "contracts"):
                                save(root / ".wbc.json", {"schema_version": 2, field: [f"{spelling}/marker.txt"]})
                                res = operate("check", root, "go", phase="full", state=self.base / "env-pol-state")
                                self.assertEqual(res["exit_code"], 2)
                                self.assertIn(
                                    f"Declared {field} must stay outside the WBC environment", str(res["gaps"])
                                )

                            for scope_cfg, field in (
                                ({"resources": f"{spelling}/api", "router": "routes.go"}, "resources"),
                                ({"resources": "internal/api", "router": f"{spelling}/routes.go"}, "router"),
                            ):
                                save(
                                    root / ".wbc.json",
                                    {
                                        "schema_version": 2,
                                        "rulesets": [
                                            {
                                                "id": "repository-structure",
                                                "version": "1.0.0",
                                                "profile": "go-http-servemux",
                                                "scope": scope_cfg,
                                            }
                                        ],
                                    },
                                )
                                res = operate("prepare", root, "go", state=self.base / "env-scope-state")
                                self.assertEqual(res["exit_code"], 2)
                                self.assertIn(
                                    f"Ruleset scope {field} must stay outside the WBC environment", str(res["gaps"])
                                )
                        (root / ".wbc.json").unlink(missing_ok=True)
                finally:
                    shutil.rmtree(venv)

        # Declared inputs/contracts inside .git (and Rust target) are also rejected so uninventoried files cannot go stale.
        (root / ".git").mkdir()
        (root / ".git/HEAD").write_text("ref: refs/heads/main\n")
        git_spellings = (".git/HEAD", ".GIT/HEAD") if case_insensitive else (".git/HEAD",)
        with self.stub_provider("go"):
            for spelling in git_spellings:
                save(root / ".wbc.json", {"schema_version": 2, "inputs": [spelling]})
                res = operate("check", root, "go", phase="full", state=self.base / "git-input-state")
                self.assertEqual(res["exit_code"], 2)
                self.assertIn("Declared inputs must stay outside excluded directory .git", str(res["gaps"]))

    def test_rust_structure_rejects_excluded_target_scope_before_and_after_build(self):
        root = self.make_project("rust", "rust-target-scope")
        state = self.base / "rust-target-scope-state"
        probe = root / "ProbeCase"
        probe.write_text("probe\n")
        case_insensitive = (root / "probecase").exists() and os.path.samefile(probe, root / "probecase")
        probe.unlink()

        bad_scopes = ["target", "target/endpoints", ".git", ".git/endpoints"]
        if case_insensitive:
            bad_scopes.extend(["Target", "Target/endpoints", ".Git"])

        with self.stub_provider("rust"):
            # 1. Rejected BEFORE target/ or .git/ even exists on disk.
            for bad in bad_scopes:
                with self.subTest(phase="before_build", scope=bad):
                    save(
                        root / ".wbc.json",
                        {
                            "schema_version": 2,
                            "language": "rust",
                            "rulesets": [
                                {
                                    "id": "repository-structure",
                                    "version": "1.0.0",
                                    "profile": "rust-cargo-library",
                                    "scope": {"resources": bad},
                                }
                            ],
                        },
                    )
                    for op in ("prepare", "check"):
                        res = operate(op, root, "rust", state=state)
                        self.assertEqual(res["exit_code"], 2)
                        self.assertIn("must stay outside excluded directory", str(res["gaps"]))

            # 2. Rejected AFTER cargo build populates target/debug (and target/marker.txt rejected as input).
            (root / "target/debug").mkdir(parents=True)
            (root / "target/marker.txt").write_text("build output\n")
            for bad in bad_scopes:
                with self.subTest(phase="after_build", scope=bad):
                    save(
                        root / ".wbc.json",
                        {
                            "schema_version": 2,
                            "language": "rust",
                            "rulesets": [
                                {
                                    "id": "repository-structure",
                                    "version": "1.0.0",
                                    "profile": "rust-cargo-library",
                                    "scope": {"resources": bad},
                                }
                            ],
                        },
                    )
                    res = operate("check", root, "rust", phase="full", state=state)
                    self.assertEqual(res["exit_code"], 2)
                    self.assertIn("must stay outside excluded directory", str(res["gaps"]))

            target_inputs = ("target/marker.txt", "Target/marker.txt") if case_insensitive else ("target/marker.txt",)
            for bad_input in target_inputs:
                save(root / ".wbc.json", {"schema_version": 2, "language": "rust", "inputs": [bad_input]})
                res = operate("check", root, "rust", phase="full", state=state)
                self.assertEqual(res["exit_code"], 2)
                self.assertIn("Declared inputs must stay outside excluded directory target", str(res["gaps"]))

            # 3. Root directory enumeration excludes target (and .git) for rust-cargo-library, while src/endpoints works.
            self.assertNotIn(
                "target",
                structure_directories(root, {"profile": "rust-cargo-library", "scope": {"resources": "."}}),
            )
            save(
                root / ".wbc.json",
                {
                    "schema_version": 2,
                    "language": "rust",
                    "rulesets": [
                        {
                            "id": "repository-structure",
                            "version": "1.0.0",
                            "profile": "rust-cargo-library",
                            "scope": {"resources": "src/endpoints"},
                        }
                    ],
                },
            )
            ok = operate("prepare", root, "rust", state=state)
            self.assertEqual(ok["exit_code"], 0, ok["gaps"])

    def test_unicode_filenames_do_not_bypass_case_insensitive_excluded_scope(self):
        probe_dir = self.base / "unicode-only-probe"
        probe_dir.mkdir()
        anchor = probe_dir / "ProbeCase"
        anchor.write_text("probe\n")
        case_insensitive = (probe_dir / "probecase").exists() and os.path.samefile(anchor, probe_dir / "probecase")
        anchor.unlink()

        for tricky_name in ("kayıt", "İsim", "straße", "ﬁle"):
            (probe_dir / tricky_name).write_text("unicode data\n")
        # Even without manifest anchors, ASCII-only letter swapping keeps case-sensitivity detection accurate.
        self.assertEqual(_is_case_insensitive_dir(probe_dir), case_insensitive)

        if not case_insensitive:
            return

        # Rust resources="Target/endpoints" (before target/ exists) with unrelated Unicode files present.
        rust_root = self.make_project("rust", "rust-kayıt-scope")
        rust_state = self.base / "rust-kayıt-state"
        for tricky_name in ("kayıt", "straße"):
            (rust_root / tricky_name).write_text("unrelated\n")
        save(
            rust_root / ".wbc.json",
            {
                "schema_version": 2,
                "language": "rust",
                "rulesets": [
                    {
                        "id": "repository-structure",
                        "version": "1.0.0",
                        "profile": "rust-cargo-library",
                        "scope": {"resources": "Target/endpoints"},
                    }
                ],
            },
        )
        real_listdir = os.listdir

        def kayıt_first(path):
            items = real_listdir(path)
            return sorted(items, key=lambda s: (0 if s == "kayıt" else 1, s))

        with self.stub_provider("rust"), patch("wbc.common.os.listdir", side_effect=kayıt_first):
            for op in ("prepare", "check"):
                res = operate(op, rust_root, "rust", state=rust_state)
                self.assertEqual(res["exit_code"], 2, (op, res))
                self.assertIn("must stay outside excluded directory target", str(res["gaps"]))

        # Go resources=".Git/endpoints" (before .git/ exists) with unrelated Unicode files present.
        go_root = self.make_project("go", "go-kayıt-scope")
        go_state = self.base / "go-kayıt-state"
        (go_root / "kayıt").write_text("unrelated\n")
        save(
            go_root / ".wbc.json",
            {
                "schema_version": 2,
                "language": "go",
                "rulesets": [
                    {
                        "id": "repository-structure",
                        "version": "1.0.0",
                        "profile": "go-http-servemux",
                        "scope": {"resources": ".Git/endpoints", "router": "routes.go"},
                    }
                ],
            },
        )
        with self.stub_provider("go"), patch("wbc.common.os.listdir", side_effect=kayıt_first):
            for op in ("prepare", "check"):
                res = operate(op, go_root, "go", state=go_state)
                self.assertEqual(res["exit_code"], 2, (op, res))
                self.assertIn("must stay outside excluded directory .git", str(res["gaps"]))

    def _configure_structure_project(self, language, name, *, container=None):
        parent = container if container is not None else self.base
        root = parent / name
        root.mkdir(parents=True, exist_ok=True)
        if language == "go":
            (root / "go.mod").write_text("module example.test/symlinks\n\ngo 1.22\n")
            (root / "main.go").write_text("package main\n\nfunc main() {}\n")
            (root / "router").mkdir(exist_ok=True)
            (root / "router/routes.go").write_text("package router\n")
            (root / "internal/httpapi/invoices").mkdir(parents=True, exist_ok=True)
            (root / "internal/httpapi/invoices/api.go").write_text("package invoices\n")
            (root / "internal/httpapi/invoices/api_test.go").write_text("package invoices\n")
            selection = {
                "id": "repository-structure",
                "version": "1.0.0",
                "profile": "go-http-servemux",
                "scope": {"resources": "internal/httpapi", "router": "router/routes.go"},
            }
        else:
            (root / "src").mkdir(parents=True, exist_ok=True)
            (root / "Cargo.toml").write_text(
                '[package]\nname = "symlinks"\nversion = "0.1.0"\nedition = "2021"\n'
            )
            (root / "src/lib.rs").write_text("pub fn ok() -> bool {\n    true\n}\n")
            selection = {
                "id": "repository-structure",
                "version": "1.0.0",
                "profile": "rust-cargo-library",
                "scope": {"resources": "src/endpoints"},
            }
        save(root / ".wbc.json", {"schema_version": 2, "language": language, "rulesets": [selection]})
        return root

    def test_structure_guidance_workspace_isolation_compatibility_and_cleanup(self):
        # Verify isolation from project root, no creation of uninitialized state trees,
        # preference for same-device writable directories (including read-only state across volumes),
        # immunity to in-project TMPDIR pollution, and deterministic cleanup.
        for language in ("rust", "go"):
            with self.subTest(language=language):
                vol_dir = self.base / f"{language}-volume"
                vol_dir.mkdir()
                root = self._configure_structure_project(language, "project", container=vol_dir)
                uncreated_state = vol_dir / "uncreated-state"
                copy_target = f"wbc.providers.{language}.structure.copy_inputs"

                seen = []

                def record_copy(src, dst, files, lang):
                    dst_path = Path(dst).resolve()
                    seen.append((dst_path, dst_path.parent.is_dir()))
                    return copy_inputs(src, dst, files, lang)

                with self.stub_provider(language), patch(
                    "wbc.providers.go.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ), patch(
                    "wbc.providers.rust.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ), patch(copy_target, side_effect=record_copy):
                    # 1. Uninitialized state remains uncreated; isolated workspace is outside root and cleaned up.
                    prepared = operate("prepare", root, language, state=uncreated_state)
                    self.assertEqual(prepared["exit_code"], 0, prepared["gaps"])
                    self.assertEqual(len(seen), 1)
                    work_path, existed_during = seen.pop()
                    self.assertTrue(existed_during)
                    self.assertFalse(work_path.is_relative_to(root), work_path)
                    self.assertFalse(work_path.parent.exists(), work_path.parent)
                    self.assertFalse(uncreated_state.exists())

                    # 2. In-project TMPDIR (both root itself and a subdirectory) never pollutes the project tree.
                    in_project_tmp = root / ".in-project-tmp"
                    in_project_tmp.mkdir()
                    baseline_inv = inventory(root, language)
                    for bad_tmp in (root, in_project_tmp):
                        with patch.dict(os.environ, {"TMPDIR": str(bad_tmp)}), patch.object(
                            tempfile, "tempdir", str(bad_tmp)
                        ):
                            res_tmp = operate("prepare", root, language, state=uncreated_state)
                        self.assertEqual(res_tmp["exit_code"], 0, res_tmp["gaps"])
                        self.assertEqual(len(seen), 1)
                        work_path, _ = seen.pop()
                        self.assertFalse(work_path.is_relative_to(root), work_path)
                        self.assertFalse(work_path.parent.exists(), work_path.parent)
                        self.assertEqual(inventory(root, language), baseline_inv)
                        self.assertEqual(list(in_project_tmp.iterdir()), [])
                    in_project_tmp.rmdir()

                    # 3. Cross-volume device simulation: when system temp directories reside on another st_dev,
                    # guidance prefers an existing writable directory on root's st_dev—both with uninitialized
                    # state and with read-only existing state.
                    foreign_tmp = self.base / f"{language}-foreign-tmp"
                    foreign_tmp.mkdir()
                    ro_cross_state = vol_dir / "ro-cross-state"
                    ro_cross_state.mkdir()
                    ro_cross_state.chmod(0o555)
                    real_stat = Path.stat
                    real_lstat = Path.lstat

                    def wrap_dev(stat_result, dev):
                        vals = list(stat_result)
                        vals[stat.ST_DEV] = dev
                        return os.stat_result(vals)

                    def simulated_stat(path_obj, *, follow_symlinks=True):
                        raw = real_stat(path_obj, follow_symlinks=follow_symlinks)
                        resolved = Path(os.path.abspath(path_obj))
                        if resolved == vol_dir or resolved.is_relative_to(vol_dir):
                            return wrap_dev(raw, 424242)
                        return wrap_dev(raw, 101010)

                    def simulated_lstat(path_obj):
                        raw = real_lstat(path_obj)
                        resolved = Path(os.path.abspath(path_obj))
                        if resolved == vol_dir or resolved.is_relative_to(vol_dir):
                            return wrap_dev(raw, 424242)
                        return wrap_dev(raw, 101010)

                    try:
                        with patch.dict(os.environ, {"TMPDIR": str(foreign_tmp)}), patch.object(
                            tempfile, "tempdir", str(foreign_tmp)
                        ), patch.object(Path, "stat", simulated_stat), patch.object(
                            Path, "lstat", simulated_lstat
                        ):
                            for target_state in (uncreated_state, ro_cross_state):
                                res_cross = operate("prepare", root, language, state=target_state)
                                self.assertEqual(res_cross["exit_code"], 0, res_cross["gaps"])
                                work_path, _ = seen.pop()
                                self.assertTrue(work_path.is_relative_to(vol_dir), work_path)
                                self.assertFalse(work_path.is_relative_to(root), work_path)
                                self.assertFalse(work_path.parent.exists(), work_path.parent)
                            self.assertFalse(uncreated_state.exists())
                    finally:
                        ro_cross_state.chmod(0o755)
                    self.assertEqual(list(vol_dir.glob("wbc-*-guidance-*")), [])

    def test_concurrent_prepare_coordinates_ephemeral_state_cleanup(self):
        # 1. Deterministic interleavings on guidance_workspace:
        #    (a) A enters, B enters, A exits first, B exits second -> clean removal;
        #    (b) A enters, B enters, B exits first, A exits second -> clean removal.
        for order in ("a_first", "b_first"):
            with self.subTest(interleaving=order):
                shared_state = self.base / f"shared-order-{order}"
                loc = shared_state / "nested" / "hash"
                with guidance_workspace("wbc-cargo-guidance-", loc) as ws_a:
                    self.assertTrue(ws_a.is_dir())
                    ctx_b = guidance_workspace("wbc-cargo-guidance-", loc)
                    ws_b = ctx_b.__enter__()
                    self.assertTrue(ws_b.is_dir())
                    self.assertNotEqual(ws_a, ws_b)
                    if order == "b_first":
                        ctx_b.__exit__(None, None, None)
                        self.assertFalse(ws_b.exists())
                        self.assertTrue(ws_a.is_dir())
                if order == "a_first":
                    self.assertFalse(ws_a.exists())
                    self.assertTrue(ws_b.is_dir())
                    ctx_b.__exit__(None, None, None)
                self.assertFalse(ws_b.exists())
                self.assertFalse(shared_state.exists())

        # 2. Parallel unsynchronized prepare runs across Go and Rust, including distinct per-worker TMPDIRs
        # and case/Unicode-equivalent state path spellings.
        for language in ("go", "rust"):
            with self.subTest(language=language):
                root = self._configure_structure_project(language, f"parallel-prep-{language}")
                existing_base = self.base / f"existing-alias-\u00e9-{language}"
                existing_base.mkdir()
                nfd_alias = self.base / unicodedata.normalize("NFD", existing_base.name)
                alias_states = [existing_base]
                if nfd_alias.exists() and os.path.samefile(existing_base, nfd_alias):
                    alias_states.append(nfd_alias)
                upper_alias = self.base / existing_base.name.upper()
                if upper_alias.exists() and os.path.samefile(existing_base, upper_alias):
                    alias_states.append(upper_alias)

                worker_tmps = [self.base / f"worker-tmp-{language}-{i}" for i in range(6)]
                for wtmp in worker_tmps:
                    wtmp.mkdir()

                with self.stub_provider(language), patch(
                    "wbc.providers.go.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ), patch(
                    "wbc.providers.rust.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ):
                    for state_candidates, expect_absent in (
                        ([self.base / f"parallel-uncreated-{language}"], True),
                        (alias_states, False),
                    ):
                        barrier = threading.Barrier(6)

                        def worker(idx):
                            chosen_state = state_candidates[idx % len(state_candidates)]
                            barrier.wait(timeout=10)
                            with guidance_workspace(f"wbc-{language}-guidance-", chosen_state / "loc", root=root) as ws:
                                self.assertTrue(ws.is_dir())
                                self.assertTrue((ws / "..").resolve().is_dir())
                            return operate("prepare", root, language, state=chosen_state)

                        with ThreadPoolExecutor(max_workers=6) as pool:
                            futures = [pool.submit(worker, idx) for idx in range(6)]
                            results = [f.result(timeout=20) for f in futures]

                        for res in results:
                            self.assertEqual(res["exit_code"], 0, res["gaps"])
                        if expect_absent:
                            self.assertFalse(state_candidates[0].exists())
                        else:
                            self.assertEqual(list(existing_base.glob("wbc-*-guidance-*")), [])
                    for wtmp in worker_tmps:
                        with patch.dict(os.environ, {"TMPDIR": str(wtmp)}):
                            with guidance_workspace(f"wbc-{language}-guidance-", None, root=root) as ws:
                                self.assertTrue(ws.is_relative_to(wtmp), ws)
                        self.assertEqual(list(wtmp.iterdir()), [])

    def test_readonly_existing_state_prepare_falls_back_cleanly(self):
        for language in ("go", "rust"):
            with self.subTest(language=language):
                root = self._configure_structure_project(language, f"ro-state-prep-{language}")
                ro_state = self.base / f"readonly-{language}"
                ro_state.mkdir()
                loc = state_location(root, language, ro_state)

                with self.stub_provider(language), patch(
                    "wbc.providers.go.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ), patch(
                    "wbc.providers.rust.structure.evaluate", return_value={"status": "unknown", "reason": "stub"}
                ):
                    # 1. Read-only state when project location does not exist yet -> prepare succeeds via fallback.
                    ro_state.chmod(0o555)
                    try:
                        res_uninitialized = operate("prepare", root, language, state=ro_state)
                        self.assertEqual(res_uninitialized["exit_code"], 0, res_uninitialized["gaps"])
                        self.assertFalse(loc.exists())
                    finally:
                        ro_state.chmod(0o755)

                    # 2. Populate check history in state/<hash>, then make both state and state/<hash> read-only.
                    operate("check", root, language, phase="early", state=ro_state)
                    self.assertTrue((loc / "latest.json").is_file())

                    loc.chmod(0o555)
                    ro_state.chmod(0o555)
                    try:
                        res_existing_ro = operate("prepare", root, language, state=ro_state)
                        self.assertEqual(res_existing_ro["exit_code"], 0, res_existing_ro["gaps"])

                        # Also cover state directory without search permission (0o444 / 0o000).
                        ro_state.chmod(0o000)
                        res_inaccessible = operate("prepare", root, language, state=ro_state)
                        self.assertEqual(res_inaccessible["exit_code"], 0, res_inaccessible["gaps"])
                        ro_state.chmod(0o555)

                        # Copy inventory verification remains enforced even on the fallback workspace.
                        target_module = f"wbc.providers.{language}.structure.copy_inputs"

                        def mutate_during_fallback(src, dst, files, lang):
                            altered = dict(files)
                            first = next(iter(altered))
                            altered[first] = {**altered[first], "sha256": "0" * 64}
                            return copy_inputs(src, dst, altered, lang)

                        with patch(target_module, side_effect=mutate_during_fallback):
                            bad_copy = operate("prepare", root, language, state=ro_state)
                        self.assertEqual(bad_copy["exit_code"], 2)
                        self.assertIn("Inputs changed while copying", str(bad_copy["gaps"]))
                    finally:
                        ro_state.chmod(0o755)
                        loc.chmod(0o755)

                    # 3. Restoring write permissions uses state_location again cleanly.
                    seen = []
                    target_module = f"wbc.providers.{language}.structure.copy_inputs"

                    def record_dst(src, dst, files, lang):
                        seen.append(Path(dst).resolve())
                        return copy_inputs(src, dst, files, lang)

                    with patch(target_module, side_effect=record_dst):
                        res_restored = operate("prepare", root, language, state=ro_state)
                    self.assertEqual(res_restored["exit_code"], 0, res_restored["gaps"])
                    self.assertTrue(seen and seen[0].is_relative_to(loc), seen)


@unittest.skipUnless(os.environ.get("WBC_NATIVE_TESTS") == "1", "Set WBC_NATIVE_TESTS=1 for real tool checks")
class NativeToolchainHermeticLauncherTests(unittest.TestCase):
    """Real Go and Rust toolchains with hermetic relative .bin launchers (no Node/npm cache required)."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-native-hermetic-link-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()

    def test_native_go_with_hermetic_launchers_and_empty_traversed_dir(self):
        _require_real_go()
        root = self.base / "go-hermetic"
        state = self.base / "go-state"
        (root / "tools/empty").mkdir(parents=True)
        entry = root / "tools/entry"
        entry.write_text("#!/bin/sh\nexit 0\n")
        entry.chmod(0o755)
        (root / "alias").symlink_to("tools/empty/../entry")
        write_hermetic_typescript_tree(root)
        (root / "go.mod").write_text("module example.com/hermeticlinks\n\ngo 1.22\n")
        (root / "main.go").write_text(
            "package main\n\n"
            "// Ready reports readiness.\n"
            "func Ready() bool { return true }\n\n"
            "func main() {}\n"
        )
        (root / "main_test.go").write_text(
            "package main\n\n"
            "import (\n"
            "\t\"os/exec\"\n"
            "\t\"strings\"\n"
            "\t\"testing\"\n"
            ")\n\n"
            "func TestHermeticLinks(t *testing.T) {\n"
            "\tif !Ready() {\n"
            "\t\tt.Fatal(\"not ready\")\n"
            "\t}\n"
            "\tif out, err := exec.Command(\"./alias\").CombinedOutput(); err != nil {\n"
            "\t\tt.Fatalf(\"alias failed: %v: %s\", err, string(out))\n"
            "\t}\n"
            "\tout, err := exec.Command(\"./node_modules/.bin/tsc\", \"--version\").CombinedOutput()\n"
            "\tif err != nil || !strings.Contains(string(out), \"Version 5.9.3\") {\n"
            "\t\tt.Fatalf(\"tsc failed: %v: %s\", err, string(out))\n"
            "\t}\n"
            "}\n"
        )
        subprocess.run(["gofmt", "-w", str(root)], check=True)
        with patch.dict(os.environ, {"CGO_ENABLED": "1"}):
            self.assertEqual(operate("install", root, "go", state=state)["exit_code"], 0)
            self.assertEqual(operate("doctor", root, "go", state=state)["exit_code"], 0)
            self.assertEqual(operate("check", root, "go", phase="full", state=state)["exit_code"], 0)
            self.assertEqual(operate("status", root, "go", state=state)["exit_code"], 0)
            self.assertEqual(operate("uninstall", root, "go", state=state)["exit_code"], 0)

    def test_native_rust_with_hermetic_launchers_and_empty_traversed_dir(self):
        _require_real_rust()
        root = self.base / "rust-hermetic"
        state = self.base / "rust-state"
        (root / "src").mkdir(parents=True)
        (root / "tools/empty").mkdir(parents=True)
        entry = root / "tools/entry"
        entry.write_text("#!/bin/sh\nexit 0\n")
        entry.chmod(0o755)
        (root / "alias").symlink_to("tools/empty/../entry")
        write_hermetic_typescript_tree(root)
        (root / "Cargo.toml").write_text(
            '[package]\nname = "hermeticlinks"\nversion = "0.1.0"\nedition = "2021"\n'
        )
        (root / "src/lib.rs").write_text(
            "//! Crate verifying isolated relative links.\n\n"
            "/// Reports readiness.\n"
            "pub fn ready() -> bool {\n"
            "    true\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    use std::process::Command;\n\n"
            "    #[test]\n"
            "    fn runs_relative_links() {\n"
            "        assert!(ready());\n"
            "        assert!(Command::new(\"./alias\").status().expect(\"alias\").success());\n"
            "        let out = Command::new(\"./node_modules/.bin/tsc\")\n"
            "            .arg(\"--version\")\n"
            "            .output()\n"
            "            .expect(\"tsc\");\n"
            "        assert!(out.status.success());\n"
            "        assert!(String::from_utf8_lossy(&out.stdout).contains(\"Version 5.9.3\"));\n"
            "    }\n"
            "}\n"
        )
        subprocess.run(["cargo", "fmt", "--manifest-path", str(root / "Cargo.toml")], check=True)
        subprocess.run(["cargo", "generate-lockfile", "--manifest-path", str(root / "Cargo.toml")], check=True)
        self.assertEqual(operate("install", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("doctor", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("check", root, "rust", phase="full", state=state)["exit_code"], 0)
        self.assertEqual(operate("status", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("uninstall", root, "rust", state=state)["exit_code"], 0)


@unittest.skipUnless(os.environ.get("WBC_NATIVE_TESTS") == "1", "Set WBC_NATIVE_TESTS=1 for real tool checks")
class RealToolchainNpmSymlinkTests(unittest.TestCase):
    """Real Go, Rust, Node.js, and offline-cached npm TypeScript 5.9.3 checks (skips if npm cache is missing)."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-real-npm-symlink-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()

    def install_typescript(self, root):
        install_offline_npm_typescript(root)
        # Confirm real Node/npm TypeScript 5.9.3 package (never a synthetic Python stub).
        pkg = read(root / "node_modules/typescript/package.json")
        self.assertEqual((pkg.get("name"), pkg.get("version")), ("typescript", "5.9.3"))
        self.assertTrue((root / "node_modules/typescript/bin/tsc").read_text().startswith("#!/usr/bin/env node"))

    def test_real_go_module_with_npm_bin_symlinks(self):
        _require_real_go()
        root = self.base / "go-service"
        state = self.base / "go-state"
        root.mkdir()
        if shutil.which("git"):
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / ".gitignore").write_text("/node_modules/\n")
        (root / "go.mod").write_text("module example.com/wbclinks\n\ngo 1.22\n")
        (root / "main.go").write_text(
            "package main\n\n"
            "// Greeting returns the static greeting.\n"
            "func Greeting() string { return \"ok\" }\n\n"
            "func main() {}\n"
        )
        (root / "main_test.go").write_text(
            "package main\n\n"
            "import (\n"
            "\t\"os/exec\"\n"
            "\t\"strings\"\n"
            "\t\"testing\"\n"
            ")\n\n"
            "func TestTypeScriptLaunchers(t *testing.T) {\n"
            "\tif Greeting() != \"ok\" {\n"
            "\t\tt.Fatal(\"unexpected greeting\")\n"
            "\t}\n"
            "\tout, err := exec.Command(\"./node_modules/.bin/tsc\", \"--version\").CombinedOutput()\n"
            "\tif err != nil {\n"
            "\t\tt.Fatalf(\"tsc failed: %v: %s\", err, string(out))\n"
            "\t}\n"
            "\tif !strings.Contains(string(out), \"Version 5.9.3\") {\n"
            "\t\tt.Fatalf(\"unexpected tsc output: %s\", string(out))\n"
            "\t}\n"
            "\tsrv := exec.Command(\"./node_modules/.bin/tsserver\")\n"
            "\tsrv.Stdin = strings.NewReader(\"{\\\"seq\\\":1,\\\"type\\\":\\\"request\\\",\\\"command\\\":\\\"status\\\"}\\n{\\\"seq\\\":2,\\\"type\\\":\\\"request\\\",\\\"command\\\":\\\"exit\\\"}\\n\")\n"
            "\tsrvOut, err := srv.CombinedOutput()\n"
            "\tif err != nil {\n"
            "\t\tt.Fatalf(\"tsserver failed: %v: %s\", err, string(srvOut))\n"
            "\t}\n"
            "\tif !strings.Contains(string(srvOut), \"\\\"version\\\":\\\"5.9.3\\\"\") && !strings.Contains(string(srvOut), \"\\\"version\\\": \\\"5.9.3\\\"\") {\n"
            "\t\tt.Fatalf(\"unexpected tsserver output: %s\", string(srvOut))\n"
            "\t}\n"
            "}\n"
        )
        subprocess.run(["gofmt", "-w", str(root)], check=True)

        with patch.dict(os.environ, {"CGO_ENABLED": "1"}):
            # Setup WBC first, then run npm ci, then verify full lifecycle + reinstall.
            self.assertEqual(operate("install", root, "go", state=state)["exit_code"], 0)
            self.assertEqual(operate("doctor", root, "go", state=state)["exit_code"], 0)

            self.install_typescript(root)
            if shutil.which("git"):
                self.assertEqual(
                    subprocess.run(
                        ["git", "check-ignore", "node_modules/.bin/tsc", "node_modules/.bin/tsserver"],
                        cwd=root,
                        capture_output=True,
                    ).returncode,
                    0,
                )

            for op in ("install", "doctor", "prepare"):
                res = operate(op, root, "go", state=state)
                self.assertEqual(res["exit_code"], 0, res["gaps"])
            early = operate("check", root, "go", phase="early", state=state)
            self.assertEqual(early["exit_code"], 0, early["gaps"] or early["findings"])
            full = operate("check", root, "go", phase="full", state=state)
            self.assertEqual(full["exit_code"], 0, full["gaps"] or full["findings"])
            status = operate("status", root, "go", state=state)
            self.assertEqual(status["exit_code"], 0, status["gaps"])

            # Verify tsc --version and tsserver status in retained snapshot and tests/work copy.
            snapshot = Path(full["snapshot"])
            tests_work = Path(full["evidence_path"]) / "tests/work"
            for copy_dir in (snapshot, tests_work):
                version_out, srv_status = query_tsc_and_tsserver(copy_dir)
                self.assertEqual(version_out, "Version 5.9.3")
                self.assertTrue(srv_status["success"])
                self.assertEqual(srv_status["body"]["version"], "5.9.3")

            # Unconditionally verify dependency removal + real offline npm reinstall reuse.
            shutil.rmtree(root / "node_modules")
            self.assertEqual(operate("status", root, "go", state=state)["exit_code"], 2)
            self.install_typescript(root)
            self.assertEqual(operate("status", root, "go", state=state)["exit_code"], 0)

            fresh_state = self.base / "go-state-after-npm"
            (root / ".wbc.json").unlink()
            for witness in root.glob(".wbc-install-*.tmp"):
                witness.unlink()
            shutil.rmtree(root / ".agents")
            self.assertEqual(operate("install", root, "go", state=fresh_state)["exit_code"], 0)
            self.assertEqual(operate("doctor", root, "go", state=fresh_state)["exit_code"], 0)
            self.assertEqual(operate("uninstall", root, "go", state=fresh_state)["exit_code"], 0)

    def test_real_rust_crate_with_npm_bin_symlinks(self):
        _require_real_rust()
        root = self.base / "rust-crate"
        state = self.base / "rust-state"
        (root / "src").mkdir(parents=True)
        if shutil.which("git"):
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / ".gitignore").write_text("/node_modules/\n/target/\n")
        (root / "Cargo.toml").write_text(
            '[package]\nname = "wbclinks"\nversion = "0.1.0"\nedition = "2021"\n'
        )
        (root / "src/lib.rs").write_text(
            "//! Crate verifying isolated npm launcher links.\n\n"
            "/// Returns true when the crate is active.\n"
            "pub fn active() -> bool {\n"
            "    true\n"
            "}\n\n"
            "#[cfg(test)]\n"
            "mod tests {\n"
            "    use super::*;\n"
            "    use std::io::Write;\n"
            "    use std::process::{Command, Stdio};\n\n"
            "    #[test]\n"
            "    fn launches_tsc_and_tsserver() {\n"
            "        assert!(active());\n"
            "        let tsc = Command::new(\"./node_modules/.bin/tsc\")\n"
            "            .arg(\"--version\")\n"
            "            .output()\n"
            "            .expect(\"spawn tsc\");\n"
            "        assert!(tsc.status.success());\n"
            "        let text = String::from_utf8_lossy(&tsc.stdout);\n"
            "        assert!(text.contains(\"Version 5.9.3\"), \"got {text}\");\n\n"
            "        let mut child = Command::new(\"./node_modules/.bin/tsserver\")\n"
            "            .stdin(Stdio::piped())\n"
            "            .stdout(Stdio::piped())\n"
            "            .spawn()\n"
            "            .expect(\"spawn tsserver\");\n"
            "        child\n"
            "            .stdin\n"
            "            .as_mut()\n"
            "            .expect(\"stdin\")\n"
            "            .write_all(\n"
            "                b\"{\\\"seq\\\":1,\\\"type\\\":\\\"request\\\",\\\"command\\\":\\\"status\\\"}\\n\\\n"
            "                  {\\\"seq\\\":2,\\\"type\\\":\\\"request\\\",\\\"command\\\":\\\"exit\\\"}\\n\",\n"
            "            )\n"
            "            .expect(\"write request\");\n"
            "        let out = child.wait_with_output().expect(\"wait tsserver\");\n"
            "        assert!(out.status.success());\n"
            "        let srv_out = String::from_utf8_lossy(&out.stdout);\n"
            "        assert!(srv_out.contains(\"5.9.3\"), \"got {srv_out}\");\n"
            "    }\n"
            "}\n"
        )
        subprocess.run(["cargo", "fmt", "--manifest-path", str(root / "Cargo.toml")], check=True)
        # Generate Cargo.lock first so locked offline checks have a deterministic manifest.
        subprocess.run(["cargo", "generate-lockfile", "--manifest-path", str(root / "Cargo.toml")], check=True)

        # 1. Install WBC FIRST, then install npm dependencies, run early/full checks and status.
        self.assertEqual(operate("install", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("doctor", root, "rust", state=state)["exit_code"], 0)

        self.install_typescript(root)
        self.assertEqual(operate("install", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("doctor", root, "rust", state=state)["exit_code"], 0)
        self.assertEqual(operate("prepare", root, "rust", state=state)["exit_code"], 0)
        early = operate("check", root, "rust", phase="early", state=state)
        self.assertEqual(early["exit_code"], 0, early["gaps"] or early["findings"])
        full = operate("check", root, "rust", phase="full", state=state)
        self.assertEqual(full["exit_code"], 0, full["gaps"] or full["findings"])
        status = operate("status", root, "rust", state=state)
        self.assertEqual(status["exit_code"], 0, status["gaps"])

        snapshot = Path(full["snapshot"])
        tests_work = Path(full["evidence_path"]) / "tests/work"
        for copy_dir in (snapshot, tests_work):
            version_out, srv_status = query_tsc_and_tsserver(copy_dir)
            self.assertEqual(version_out, "Version 5.9.3")
            self.assertTrue(srv_status["success"])
            self.assertEqual(srv_status["body"]["version"], "5.9.3")

        shutil.rmtree(root / "node_modules")
        self.assertEqual(operate("status", root, "rust", state=state)["exit_code"], 2)
        self.install_typescript(root)
        self.assertEqual(operate("status", root, "rust", state=state)["exit_code"], 0)

        self.assertEqual(operate("uninstall", root, "rust", state=state)["exit_code"], 0)

        # 2. Install WBC AFTER npm dependencies already exist.
        after_state = self.base / "rust-state-after-npm"
        self.assertEqual(operate("install", root, "rust", state=after_state)["exit_code"], 0)
        self.assertEqual(operate("doctor", root, "rust", state=after_state)["exit_code"], 0)
        self.assertEqual(operate("uninstall", root, "rust", state=after_state)["exit_code"], 0)


if __name__ == "__main__":
    unittest.main()
