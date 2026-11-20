"""Exercise the public Cargo profile on disposable external projects."""
import hashlib
import json
from pathlib import Path
import subprocess

from baseline_duties import BASELINE_IDS


def trial(cli, base, root=None):
    base = Path(base).resolve()
    base.mkdir(parents=True, exist_ok=True)
    state = base / "state" if root is None else Path(root).resolve().parent / "state"
    if root is None:
        root = base / "project"
        subprocess.run(["cargo", "new", "--lib", "--vcs", "none", str(root)], check=True)
        subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=root, check=True)
    root = root.resolve()
    config = root / ".wbc.json"
    selection = {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
                 "scope": {"resources": "src/endpoints"}}
    policy = {"schema_version": 2, "language": "rust", "rust": {"members": ["project"]},
              "facts": {"async_execution": False}, "rulesets": [selection]}
    if not config.exists():
        config.write_text(json.dumps(policy, indent=2) + "\n")
    original = config.read_bytes()
    assert json.loads(original) == policy
    matrix = {}

    def call(label, expected, op="check", *options):
        proc = subprocess.run([*cli, op, "--project", str(root), "--language", "rust",
                               "--state", str(state), "--json", *options], cwd=base, capture_output=True)
        (base / (label + ".json")).write_bytes(proc.stdout)
        result = json.loads(proc.stdout)
        assert proc.returncode == result["exit_code"] == expected, (label, proc.returncode, result.get("gaps"))
        rows = [r for r in result.get("obligations", []) if r["pack_id"] == selection["id"]]
        matrix[label] = {"exit": expected, "full_policy": result["full_policy_acceptance"]["exit_code"],
                         "duties": [r["deterministic_status"] for r in rows],
                         "freshness": result.get("freshness"), "evidence": result.get("evidence_path")}
        (base / "matrix.json").write_text(json.dumps(matrix, indent=2) + "\n")
        return result

    def write(path, content):
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)
        return file

    def check(label, expected, duties):
        result = call(label, expected)
        assert matrix[label]["duties"] == duties.split(), (label, matrix[label], result["gaps"])
        return result

    def cargo(*args):
        return subprocess.check_output(["cargo", *args], cwd=root, text=True)

    def items(result, rule):
        return next(r["observation"]["items"] for r in result["obligations"] if r["id"] == rule)

    first = call("first-prepare", 0, "prepare")
    assert [r["id"] for r in first["obligations"][:-3]] == BASELINE_IDS["rust"]
    guide = first["structure_guidance"]
    assert guide["example"]["source"] == "packaged" and guide["entry"] == "src/endpoints/<resource>/api.rs"
    assert guide["companion"] == "tests/<resource>_api.rs"
    human = subprocess.check_output([*cli, "prepare", "--project", str(root), "--language", "rust",
                                     "--state", str(state)], cwd=base, text=True)
    (base / "first-prepare.txt").write_text(human)
    assert guide["entry"] in human and guide["companion"] in human
    for op in ("install", "doctor"):
        result = call(op, 0, op)
        assert result["readiness"]["tools_and_configuration"] == "ready" and config.read_bytes() == original
    (base / "policy-sha256.txt").write_text(hashlib.sha256(original).hexdigest() + "\n")
    call("first-early", 0, "check", "--phase", "early")
    empty = check("verified-empty", 0, "pass pass pass")
    assert all("Verified empty scope" in r["reason"] for r in empty["obligations"][-3:])
    status = call("empty-status", 2, "status")
    assert len(next(g for g in status["gaps"] if g["reason"] == "Semantic review has not run")["rule_ids"]) == 21

    write("src/lib.rs", "pub mod endpoints;\n")
    modules = write("src/endpoints/mod.rs", "pub mod credits;\npub mod invoices;\n")
    both = modules.read_text()
    for name in ("credits", "invoices"):
        write(f"src/endpoints/{name}/mod.rs", "pub mod api;\n")
        write(f"src/endpoints/{name}/api.rs", 'pub fn name() -> &\'static str {\n    "' + name + '"\n}\n')
        write(f"tests/{name}_api.rs", f'#[test]\nfn resource() {{\n    assert_eq!(project::endpoints::{name}::api::name(), "{name}");\n}}\n')
    write("src/endpoints/invoices/mod.rs", "pub mod api;\npub mod helpers;\n")
    write("src/endpoints/invoices/helpers.rs", "pub const LIMIT: usize = 5;\n")
    # Keep discovery independent of the location and presence of the credits module.
    test = write("tests/credits_api.rs", '#[test]\nfn resource() {\n    assert_eq!(project::endpoints::invoices::api::name(), "invoices");\n}\n')
    test_body = test.read_text()
    cargo("fmt", "--all")
    good = check("two-resources-helper", 0, "pass pass pass")
    assert len(items(good, "STRUCT-03")) == 2
    assert call("local-prepare", 0, "prepare")["structure_guidance"]["example"]["source"] == "local"

    entry = root / "src/endpoints/credits/api.rs"
    misplaced = entry.with_name("handlers.rs")
    decl = entry.with_name("mod.rs")
    entry.rename(misplaced)
    decl.write_text('#[path = "handlers.rs"]\npub mod api;\n')
    early = call("early-misplaced", 1, "check", "--phase", "early")
    retained = call("early-misplaced-status", 1, "status")
    assert early["evidence_path"] == retained["evidence_path"]
    for result in (early, retained):
        entry_duty, companion_duty, connection_duty = result["obligations"][-3:]
        assert entry_duty["deterministic_status"] == "violation"
        assert str(entry.relative_to(root)) in entry_duty["observation"]["locations"]
        findings = [f for f in result["findings"] if f["check_id"] == entry_duty["observation"]["check_id"]]
        assert len(findings) == 1 and findings[0]["trigger"] == entry_duty["reason"]
        assert findings[0]["locations"] == entry_duty["observation"]["locations"]
        assert companion_duty["deterministic_status"] == connection_duty["deterministic_status"] == "unknown"
    failed = check("misplaced", 1, "violation pass violation")
    for rule in ("STRUCT-01", "STRUCT-03"):
        observations = items(failed, rule)
        assert {o["status"] for o in observations} == {"pass", "violation"}
        assert str(misplaced.relative_to(root)) in next(o["locations"] for o in observations if o["status"] == "violation")
    entry.write_text("pub const ORPHAN: bool = true;\n")
    check("path-override-with-orphan", 1, "violation pass violation")
    misplaced.replace(entry)
    decl.write_text("pub mod api;\n")
    assert call("repair-stale", 2, "status")["freshness"] == "stale"
    repaired = check("repaired", 0, "pass pass pass")
    assert repaired["freshness"] == "current" and repaired["evidence_path"] != failed["evidence_path"]
    assert call("repaired-status", 2, "status")["full_policy_acceptance"]["exit_code"] == 2

    modules.write_text("pub mod invoices;\n")
    check("orphan", 1, "pass pass violation")
    outside = root / "src/elsewhere/credits"
    outside.parent.mkdir()
    entry.parent.rename(outside)
    modules.write_text('#[path = "../elsewhere/credits/mod.rs"]\n' + both)
    off_tree = check("outside-tree", 1, "violation pass violation")
    assert any("src/elsewhere/credits/api.rs" in o["locations"] for o in items(off_tree, "STRUCT-03"))
    outside.rename(entry.parent)
    modules.write_text('#[cfg(feature = "credits")]\n' + both)
    manifest = root / "Cargo.toml"
    manifest.write_text(manifest.read_text() + '\n[features]\ncredits = []\n')
    check("feature-off", 1, "pass pass violation")
    config.write_text(json.dumps({**policy, "rust": {**policy["rust"], "features": ["credits"]}}))
    assert call("feature-stale", 2, "status")["freshness"] == "stale"
    check("feature-on", 0, "pass pass pass")
    config.write_bytes(original)
    modules.write_text(both)

    test.write_text("")
    check("zero-tests", 1, "pass violation pass")
    test.write_text("#[ignore]\n" + test_body)
    check("ignored-only", 1, "pass violation pass")
    test.write_text("")
    manifest.write_text(manifest.read_text() + '\n[workspace]\nmembers = ["other"]\n')
    write("other/Cargo.toml", '[package]\nname="other"\nversion="0.1.0"\nedition="2021"\n')
    write("other/src/lib.rs", "")
    write("other/tests/credits_api.rs", "#[test]\nfn resource() {}\n")
    cargo("fmt", "--all")
    cargo("generate-lockfile", "--offline")
    listed = cargo("test", "--offline", "-p", "other", "--test", "credits_api", "--", "--list")
    (base / "other-member-list.txt").write_text(listed)
    assert "resource: test" in listed
    check("same-name-other-member", 1, "pass violation pass")
    test.write_text(test_body)
    modules.write_text(both + "macro_rules! nothing { () => {} }\nnothing!();\n")
    cargo("fmt", "--all")
    uncovered = check("unresolved-item-macro", 2, "unknown unknown unknown")
    assert "nothing!" in items(uncovered, "STRUCT-03")[0]["reason"]
    modules.write_text("pub use crate::other_endpoints::*;\n" + both)
    write("src/lib.rs", "pub mod endpoints;\npub mod other_endpoints {\n    pub mod hidden {}\n}\n")
    reexport = check("unresolved-reexport", 2, "unknown unknown unknown")
    assert any("re-export" in item["reason"] for item in items(reexport, "STRUCT-03"))
    modules.write_text(both)
    write("src/lib.rs", "pub mod endpoints;\n")
    check("final-clean", 0, "pass pass pass")

    nested = {**selection, "scope": {"resources": "other/src/endpoints"}}
    config.write_text(json.dumps({**policy, "rulesets": [nested]}))
    wrong_owner = call("wrong-member-scope", 2)
    assert any("does not belong to selected member" in g["reason"] for g in wrong_owner["gaps"])
    config.write_text(json.dumps({**policy, "rust": {"members": ["other"]}, "rulesets": [nested]}))
    guide = call("nested-first", 0, "prepare")["structure_guidance"]
    assert guide["companion"] == "other/tests/<resource>_api.rs"
    write("other/src/lib.rs", "pub mod endpoints {\n    pub mod credits {\n        pub mod api;\n    }\n}\n")
    write("other/src/endpoints/credits/api.rs", "pub const VALUE: usize = 1;\n")
    check("nested-member", 0, "pass pass pass")
    example = call("nested-local", 0, "prepare")["structure_guidance"]["example"]
    assert example["source"] == "local" and example["companion"] == "other/tests/credits_api.rs"
    config.write_bytes(original)
    paired_sources(cli, base / "source-roles")


def paired_sources(cli, base, preflight=None):
    """Use identical entry and test bytes in the module and text cases."""
    base = Path(base).resolve()
    matrix = {}
    for label, library in (("module", "pub mod endpoints { pub mod credits { pub mod api; } }"),
                           ("text", 'pub const CONTENT: &str = include_str!("endpoints/credits/api.rs");')):
        root = base / label
        entry = root / "src/endpoints/credits/api.rs"
        entry.parent.mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "Cargo.toml").write_text('[package]\nname="layout_probe"\nversion="0.1.0"\nedition="2021"\n')
        lib = root / "src/lib.rs"
        lib.write_bytes((preflight / label / "src/lib.rs").read_bytes() if preflight else (library + "\n").encode())
        entry.write_text("pub const VALUE: usize = 1;\n")
        (root / "tests/credits_api.rs").write_text("#[test]\nfn resource() {}\n")
        (root / ".wbc.json").write_text(json.dumps({"schema_version": 2, "language": "rust", "rulesets": [
            {"id": "repository-structure", "version": "1.0.0", "profile": "rust-cargo-library",
             "scope": {"resources": "src/endpoints"}}]}))
        subprocess.run(["cargo", "fmt"], cwd=root, check=True)
        proc = subprocess.run([*cli, "check", "--project", str(root), "--language", "rust",
                               "--state", str(base / "state"), "--json"], cwd=base, capture_output=True)
        (base / (label + ".json")).write_bytes(proc.stdout)
        result = json.loads(proc.stdout)
        expected = 0 if label == "module" else 1
        duties = [r["deterministic_status"] for r in result["obligations"][-3:]]
        assert proc.returncode == expected and duties == ["pass", "pass", "pass" if label == "module" else "violation"]
        deps = Path(result["evidence_path"]) / "rust-cargo-library/library.d"
        assert "src/endpoints/credits/api.rs:" in deps.read_text().splitlines()
        matrix[label] = {"exit": expected, "duties": duties, "dep_info": str(deps), "evidence": result["evidence_path"]}
    (base / "matrix.json").write_text(json.dumps(matrix, indent=2) + "\n")


if __name__ == "__main__":
    import sys
    trial([str(Path(sys.argv[1]).resolve())], Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None)
