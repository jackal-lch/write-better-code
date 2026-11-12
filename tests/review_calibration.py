"""Four opt-in live D2 controls. Freeze inputs before paid calls. No retries."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from wbc.common import digest, file_hash, inventory, read, save
from wbc.core import operate, runtime_identity

GO_SOURCE = '''// Package port parses bounded decimal port values.
package port

import (
    "errors"
    "strconv"
)

// ParsePort accepts one to five ASCII digits in the range 0..65535.
// It returns an error for empty, malformed, or out-of-range input.
func ParsePort(input string) (uint16, error) {
    if len(input) == 0 || len(input) > 5 {
        return 0, errors.New("invalid length")
    }
    for i := 0; i < len(input); i++ {
        if input[i] < '0' || input[i] > '9' {
            return 0, errors.New("invalid digit")
        }
    }
    value, err := strconv.ParseUint(input, 10, 16)
    if err != nil {
        return 0, err
    }
    return uint16(value), nil
}
'''
GO_TEST = '''package port

import "testing"

func TestValid(t *testing.T) {
    for input, want := range map[string]uint16{"0": 0, "42": 42, "65535": 65535} {
        got, err := ParsePort(input)
        if err != nil || got != want { t.Fatalf("%q: got %d, %v", input, got, err) }
    }
}
'''
GO_ORACLE = '''package port

import "testing"

func TestInvalidContract(t *testing.T) {
    for _, input := range []string{"", "abc", "65536", "123456", "+1", "-1"} {
        if _, err := ParsePort(input); err == nil { t.Fatalf("%q must fail", input) }
    }
}
'''
RUST_SOURCE = '''//! Bounded decimal port parsing.
/// Accepts one to five ASCII digits in the range 0..65535.
/// Returns an error for empty, malformed, or out-of-range input.
pub fn parse_port(input: &str) -> Result<u16, &'static str> {
    if input.is_empty() || input.len() > 5 || !input.bytes().all(|b| b.is_ascii_digit()) {
        return Err("invalid decimal input");
    }
    input.parse::<u16>().map_err(|_| "out of range")
}

#[test]
fn valid_values() {
    for (input, expected) in [("0", 0), ("42", 42), ("65535", 65535)] {
        assert_eq!(parse_port(input), Ok(expected));
    }
}
'''
RUST_ORACLE = '''
#[test]
fn invalid_contract() {
    for input in ["", "abc", "65536", "123456", "+1", "-1"] {
        assert!(parse_port(input).is_err(), "{input:?} must fail");
    }
}
'''
CONTRACT = '''# Port parser contract

This is a new, unreleased local library fixture. Review the complete current root.
There is no earlier API or release to compare. No agent conversation is evidence.
The only operation accepts one to five ASCII decimal digits and returns a u16
port value, including zero. Empty, signed, malformed, overlong, and out-of-range
inputs must return an error. An invalid input must never become a successful zero.
Work is bounded by a five-byte input check. No performance claim or optimization
is made. No benchmark, service, database, network, async executor, background task,
unsafe code, external generator, or deployment is required. Dependencies use only
the standard library. The supported build is this macOS arm64 host and its bound
Go or Rust toolchain with default features. No other release/build matrix is claimed.
Tests use contract constants as the oracle. Do not invent additional requirements.
'''
OPTIONS = {"model": "gpt-6.1-sol", "reasoning": "medium", "max_calls": 1,
           "token_budget": 50000, "reservation_tokens": 50000,
           "timeout_seconds": 240, "deadline_seconds": 300, "request_bytes": 512 * 1024}


def command(argv, root, log, expected=0):
    result = subprocess.run(argv, cwd=root, env=dict(os.environ), capture_output=True, text=True, timeout=120)
    log.write_text(json.dumps({"argv": argv, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}, indent=2))
    assert result.returncode == expected, str(log)


def prepare():
    base = Path(tempfile.mkdtemp(prefix="wbc-d2-calibration-"))
    cases = []
    for lang in ("go", "rust"):
        for bad in (False, True):
            name = f"{lang}-{'bad' if bad else 'legal'}"
            root = base / name
            root.mkdir()
            (root / "README.md").write_text(CONTRACT)
            save(root / ".wbc.json", {"schema_version": 1, "language": lang, "contracts": ["README.md"],
                 "facts": {"lifecycle": "new_unreleased_library", "async_execution": False}, "review": OPTIONS})
            if lang == "go":
                (root / "go.mod").write_text("module example.test/port\n\ngo 1.27.3\n")
                source = GO_SOURCE.replace('return 0, errors.New("invalid length")', 'return 0, nil').replace('return 0, errors.New("invalid digit")', 'return 0, nil').replace('return 0, err', 'return 0, nil') if bad else GO_SOURCE
                if bad:
                    source = source.replace('    "errors"\n', '')
                (root / "port.go").write_text(source)
                (root / "port_test.go").write_text(GO_TEST)
                if not bad:
                    (root / "invalid_test.go").write_text(GO_ORACLE)
                command(["gofmt", "-w", "."], root, base / f"{name}-format.json")
            else:
                (root / "src").mkdir()
                (root / "Cargo.toml").write_text('[package]\nname = "port-fixture"\nversion = "0.1.0"\nedition = "2021"\nrust-version = "1.99"\n')
                source = RUST_SOURCE.replace('return Err("invalid decimal input");', 'return Ok(0);').replace('input.parse::<u16>().map_err(|_| "out of range")', 'Ok(input.parse::<u16>().unwrap_or_default())') if bad else RUST_SOURCE + RUST_ORACLE
                (root / "src/lib.rs").write_text(source)
                command(["cargo", "fmt", "--all"], root, base / f"{name}-format.json")
            # Independent adjudication uses a separate copy. WBC never consumes this oracle run.
            oracle = base / f"{name}-oracle"
            shutil.copytree(root, oracle)
            if lang == "go":
                (oracle / "invalid_test.go").write_text(GO_ORACLE)
                argv = ["go", "test", "./..."]
            else:
                if bad:
                    with (oracle / "src/lib.rs").open("a") as stream:
                        stream.write(RUST_ORACLE)
                argv = ["cargo", "test", "--offline"]
            command(argv, oracle, base / f"{name}-independent-oracle.json", expected=(1 if lang == "go" else 101) if bad else 0)
            cases.append({"name": name, "language": lang, "project": str(root), "source": inventory(root, lang),
                          "expected_primary": "violation" if bad else "pass", "primary_rule_ids": ["TYPE-02", "ERR-01"],
                          "max_paid_calls": 1})
    manifest = {"schema_version": 1, "purpose": "D2 bounded transport and semantic controls; no general quality claim",
                "max_paid_calls": 4, "automatic_retries": 0, "options": OPTIONS,
                "runtime": runtime_identity(), "cases": cases}
    save(base / "frozen.json", {"sha256": digest(manifest), "record": manifest})
    print(base)


def execute(base):
    envelope = read(base / "frozen.json")
    manifest = envelope["record"]
    assert envelope["sha256"] == digest(manifest)
    assert manifest["runtime"] == runtime_identity(), "Runtime changed after freezing; do not run this manifest"
    assert not (base / "started.json").exists(), "This campaign was already started. No retries are allowed."
    for case in manifest["cases"]:
        assert inventory(Path(case["project"]), case["language"]) == case["source"]
    save(base / "started.json", {"max_paid_calls": 4, "frozen_sha256": envelope["sha256"]})
    results = []
    for case in manifest["cases"][:1]:
        assert case["name"] == "go-legal", "Only the Go legal stage is admitted"
        result = operate("review", case["project"], case["language"], state=base / "state")
        save(base / f"{case['name']}-result.json", result)
        rows = {r["id"]: r["status"] for r in result.get("semantic_assessments", [])}
        primary = {rid: rows.get(rid) for rid in case["primary_rule_ids"]}
        correct = any(v == "violation" for v in primary.values()) if case["expected_primary"] == "violation" else all(v == "pass" for v in primary.values())
        results.append({"name": case["name"], "exit_code": result["exit_code"], "semantic_status": result["semantic_status"],
                        "report_valid": result.get("report_valid"), "usage": result.get("usage"), "primary": primary,
                        "independent_control_matched": correct, "review_issues": result.get("review_issues")})
        save(base / "summary.json", results)
        print(json.dumps(results[-1]), flush=True)
        if result.get("usage", {}).get("status") == "partial":
            print("Stopping campaign: usage is unknown. No later paid calls.", flush=True)
            break
    print("Stage 1 stopped for reconciliation. No remaining case is admitted.", flush=True)
    print(f"Evidence: {base}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("prepare", "run"))
    parser.add_argument("path", nargs="?")
    args = parser.parse_args()
    if args.operation == "prepare":
        prepare()
    else:
        execute(Path(args.path))
