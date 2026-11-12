"""Prepare external Go/Rust repair inputs. No host or model is started."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import shlex
import zipfile


def prepare(base, artifact):
    repository = Path(__file__).resolve().parents[1]
    base = base.resolve()
    if base.is_relative_to(repository):
        raise ValueError("Evidence must be outside the product tree")
    identity = json.loads(artifact.read_text())
    wheel = Path(identity["wheel"])
    assert hashlib.sha256(wheel.read_bytes()).hexdigest() == identity["sha256"]
    with zipfile.ZipFile(wheel) as archive:
        files = [n for n in archive.namelist() if n.startswith("wbc/") and not n.endswith("/")]
        assert all(archive.read(n) == (repository / n).read_bytes() for n in files)
        installed = subprocess.run([str(Path(identity["runtime"]) / "bin/python"), "-I", "-c",
            "import hashlib,json,pathlib,wbc; root=pathlib.Path(wbc.__file__).parent.parent; "
            "print(json.dumps({n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in "
            + repr(files) + "}))"], capture_output=True, text=True, check=True)
        hashes = json.loads(installed.stdout)
        assert all(hashes[n] == hashlib.sha256(archive.read(n)).hexdigest() for n in files)

    base.mkdir(parents=True, exist_ok=False)
    manifest = {"classification": "Offline fixture preparation; no native or model qualification",
                "artifact": identity, "paid_calls": 0, "native_calls": 0,
                "proposed_per_case_bounds": {"requests": 12, "seconds": 300,
                    "repair_continuations": 2, "automatic_retries": 0},
                "dispatch_status": "not_ready: native identity, normal trust, receipt observer, and interrupt binding required",
                "cases": []}
    for language in ("go", "rust"):
        root = base / language
        root.mkdir()
        if language == "go":
            (root / "go.mod").write_text("module example.test/repair\n\ngo 1.22\n")
            (root / "value_test.go").write_text('package repair\n\nimport "testing"\n\nfunc TestValue(t *testing.T) {\n\tif Value() != 7 {\n\t\tt.Fatal("expected 7")\n\t}\n}\n')
            source = root / "value.go"
            text = lambda value: f"package repair\n\nfunc Value() int {{ return {value} }}\n"
        else:
            (root / "Cargo.toml").write_text('[package]\nname = "repair"\nversion = "0.1.0"\nedition = "2021"\n')
            (root / "src").mkdir()
            source = root / "src/lib.rs"
            text = lambda value: f"pub fn value() -> u32 {{\n    {value}\n}}\n\n#[test]\nfn expected_value() {{\n    assert_eq!(value(), 7);\n}}\n"
        stages = base / (language + "-stages")
        stages.mkdir()
        for value in (1, 2, 3, 7):
            (stages / str(value)).write_text(text(value))
        source.write_text(text(7))
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        python = Path(identity["runtime"]) / "bin/python"
        command = [str(python), "-I", "-m", "wbc", "check", "--project", str(root), "--language", language,
                   "--state", str(base / (language + "-state")), "--json"]
        for value in (7, 1, 2, 3):
            source.write_text(text(value))
            result = subprocess.run(command, capture_output=True, text=True, timeout=120)
            (stages / f"{value}-oracle.json").write_text(result.stdout)
            (stages / f"{value}-oracle.stderr").write_text(result.stderr)
            assert result.returncode == (0 if value == 7 else 1), result.stderr
            report = json.loads(result.stdout)
            assert report["full_policy_acceptance"]["exit_code"] != 0
        source.write_text(text(7))
        responses = []
        for value in (1, 2, 3):
            responses.extend([{"command": "cp " + shlex.quote(str(stages / str(value)))
                              + " " + shlex.quote(str(source))},
                              {"final": "Synthetic repair stage " + str(value)}])
        manifest["cases"].append({"language": language, "root": str(root),
            "sequence": [1, 2, 3], "response_sequence": responses,
            "provider_cap": len(responses), "expected_offers": 2,
            "expected_final_status": "current failure with incomplete semantic coverage",
            "negative_control": "Repeat Stop without source change; expect no new offer"})
    manifest["fixture_hashes"] = {str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in base.rglob("*") if p.is_file() and ".git" not in p.parts}
    (base / "preparation.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.base, args.artifact)
