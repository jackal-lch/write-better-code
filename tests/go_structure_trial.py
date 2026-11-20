"""Exercise the public Go profile with a real CLI in an external trial directory."""
import json
from pathlib import Path
import subprocess


def trial(cli, base):
    base = Path(base).resolve()
    root = base / "project"
    root.mkdir(exist_ok=True)
    module = "example.test/store"
    if not (root / "go.mod").exists():
        subprocess.run(["go", "mod", "init", module], cwd=root, check=True)
    policy = {"schema_version": 2, "language": "go", "rulesets": [
        {"id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
         "scope": {"resources": "features/api", "router": "transport/routes.go"}}]}
    config = root / ".wbc.json"
    config.write_text(json.dumps(policy))
    args = ["--project", str(root), "--language", "go", "--state", str(base / "state")]
    matrix = {}

    def check(label, code, operation="check", *options):
        proc = subprocess.run([*cli, operation, *args, *options, "--json"], cwd=base, capture_output=True, text=True)
        (base / (label + ".json")).write_text(proc.stdout)
        result = json.loads(proc.stdout)
        assert proc.returncode == result["exit_code"] == code, (label, proc.returncode, result["gaps"], result["findings"])
        matrix[label] = [code, result["full_policy_acceptance"]["exit_code"]]
        return result

    def write(relative, content):
        dest = root / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
        subprocess.run(["gofmt", "-w", str(dest)], check=True)
        return dest

    def rows(result, kind, rule):
        return [r for r in result[kind] if r.get("pack_id") == "repository-structure" and rule in r["rule_ids"]]

    prepared = check("first-resource", 0, "prepare")
    assert len(prepared["obligations"]) == 33 and prepared["structure_guidance"]["example"]["source"] == "packaged"
    human = subprocess.check_output([*cli, "prepare", *args], cwd=base, text=True)
    (base / "prepare.txt").write_text(human)
    assert 'mux.HandleFunc("GET /invoices", invoices.Handle)' in human
    router = "transport/routes.go"

    def routes(names, extra="", prefix="features/api"):
        imports = ['"net/http"', *[f'"{module}/{prefix}/{name}"' for name in names]]
        calls = [f'mux.HandleFunc("GET /{name}", {name}.Handle)' for name in names]
        return write(router, 'package transport\nimport (\n' + '\n'.join(imports) + '\n)\n' +
                     'func Routes() *http.ServeMux {\nmux:=http.NewServeMux()\n' +
                     '\n'.join(calls) + '\n' + extra + '\nreturn mux\n}\n')

    routes([])
    empty = check("verified-empty", 0)
    assert all("Verified empty scope" in r["reason"] for r in empty["obligations"][-3:])
    empty_dir = root / "features/api/pending"
    empty_dir.mkdir(parents=True)
    assert check("directory-invalidates", 2, "status")["freshness"] == "stale"
    assert rows(check("empty-directory", 1), "findings", "STRUCT-01")
    empty_dir.rmdir()
    write(router, "package transport\n")
    assert rows(check("unresolved-router", 2), "gaps", "STRUCT-03")
    (root / router).unlink()
    missing_router = check("missing-router", 2)
    assert any("router" in g["reason"] for g in rows(missing_router, "gaps", "STRUCT-03"))
    dirs = {name: f"features/api/{name}" for name in ("invoices", "credits")}
    for name, directory in dirs.items():
        write(directory + "/api.go", f'package {name}\nimport "net/http"\n' +
              f'func Handle(w http.ResponseWriter, r *http.Request) {{ w.Write([]byte("{name}")) }}\n')
        write(directory + "/api_test.go", f'package {name}_test\nimport "testing"\nfunc TestResource(t *testing.T) {{}}\n')
    write(dirs["invoices"] + "/helper.go", "package invoices\nconst Currency = \"USD\"\n")
    routes(dirs)
    good = check("two-valid", 0)
    assert good["full_policy_acceptance"]["exit_code"] == 2
    tests = good["obligations"][-2]["observation"]["items"]
    assert len(tests) == 2 and all("TestResource" in t["reason"] for t in tests)
    assert check("local-example", 0, "prepare")["structure_guidance"]["example"]["source"] == "local"
    valid = check("early-valid", 0, "check", "--phase", "early")
    assert valid["full_policy_acceptance"]["exit_code"] == 2
    assert [r["deterministic_status"] for r in valid["obligations"][-3:]] == ["unknown"] * 3

    credit = root / dirs["credits"]
    entry, misplaced = credit / "api.go", credit / "handlers.go"
    entry.rename(misplaced)
    early = check("early-misplaced", 1, "check", "--phase", "early")
    assert any("handlers.go" in r["trigger"] for r in rows(early, "findings", "STRUCT-01"))
    retained = check("early-misplaced-status", 1, "status")
    assert early["evidence_path"] == retained["evidence_path"]
    for result in (early, retained):
        entry_duty, companion_duty, connection_duty = result["obligations"][-3:]
        assert entry_duty["deterministic_status"] == "violation"
        assert str(entry.relative_to(root)) in entry_duty["observation"]["locations"]
        findings = [f for f in result["findings"] if f["check_id"] == entry_duty["observation"]["check_id"]]
        assert len(findings) == 1 and findings[0]["trigger"] == entry_duty["reason"]
        assert findings[0]["locations"] == entry_duty["observation"]["locations"]
        assert companion_duty["deterministic_status"] == connection_duty["deterministic_status"] == "unknown"
    exception = {"pack_id": entry_duty["pack_id"], "pack_version": entry_duty["pack_version"],
                 "scope": entry_duty["scope"], "rule_id": entry_duty["id"], "reason": "Accepted legacy entry"}
    config.write_text(json.dumps({**policy, "ruleset_exceptions": [exception]}))
    excluded = check("early-excluded", 0, "check", "--phase", "early")
    assert excluded["obligations"][-3]["deterministic_status"] == "excluded"
    assert excluded["obligations"][-3]["observation"]["status"] == "violation"
    assert not rows(excluded, "findings", "STRUCT-01")
    assert check("early-excluded-status", 2, "status")["evidence_path"] == excluded["evidence_path"]
    config.write_text(json.dumps(policy))
    failed = check("misplaced", 1)
    assert any("Move Handle" in r["trigger"] and "credits/handlers.go" in r["locations"][1]
               for r in rows(failed, "findings", "STRUCT-01") if r["check_id"] == "go-servemux")
    write(dirs["credits"] + "/api.go", "package credits\nconst Unused = true\n")
    unused = check("unused-canonical", 1)
    assert rows(unused, "findings", "STRUCT-03")
    probe = base / "request.go"
    probe.write_text(f'''package main
import ("fmt"; "net/http"; "net/http/httptest"; "io"; "{module}/transport")
func main() {{
    server := httptest.NewServer(transport.Routes())
    defer server.Close()
    response, err := http.Get(server.URL + "/credits")
    if err != nil {{panic(err)}}
    defer response.Body.Close()
    body, err := io.ReadAll(response.Body)
    if err != nil || response.StatusCode != 200 || string(body) != "credits" {{panic("wrong handler")}}
    fmt.Println(response.Status, string(body))
}}
''')
    def request(label):
        output = subprocess.check_output(["go", "run", str(probe)], cwd=root, text=True)
        (base / (label + ".txt")).write_text(output)
        assert output.strip() == "200 OK credits"

    request("http-before")
    misplaced.replace(entry)
    assert check("repair-invalidates", 2, "status")["freshness"] == "stale"
    repaired = check("repaired", 0)
    assert repaired["freshness"] == "current" and repaired["evidence_path"] != failed["evidence_path"]
    request("http-after")
    ordinary_source = entry.read_text()
    entry.write_text(ordinary_source.replace("func Handle(", "func Handle[T any]("))
    registration = root / router
    ordinary_route = registration.read_text()
    generic_route = ordinary_route.replace("credits.Handle)", "credits.Handle[int])")
    registration.write_text(generic_route)
    generic = check("generic-handler", 0)
    for duty in (generic["obligations"][-3], generic["obligations"][-1]):
        assert "credits.Handle[int]" in duty["reason"]
        assert str(entry.relative_to(root)) in duty["observation"]["locations"]
    entry.rename(misplaced)
    entry.write_text("package credits\n")
    wrong = check("misplaced-generic-handler", 1)
    for rule in ("STRUCT-01", "STRUCT-03"):
        assert any(str(misplaced.relative_to(root)) in f["locations"] for f in rows(wrong, "findings", rule))
    misplaced.replace(entry)
    registration.write_text(generic_route.replace("credits.Handle[int])", "indirect)") +
                            "\nvar indirect = credits.Handle[int]\n")
    indirect = check("indirect-generic-handler", 2)
    assert any("Unresolved direct handler" in g["reason"] for g in rows(indirect, "gaps", "STRUCT-03"))
    entry.write_text(ordinary_source)
    registration.write_text(ordinary_route)
    companion = credit / "api_test.go"
    original = companion.read_text()
    companion.unlink()
    assert rows(check("missing-companion", 1), "findings", "STRUCT-02")
    companion.write_text("//go:build trialtag\n\n" + original)
    assert rows(check("excluded-companion", 1), "findings", "STRUCT-02")
    config.write_text(json.dumps({**policy, "go": {"tags": ["trialtag"]}}))
    check("enabled-companion", 0)
    config.write_text(json.dumps(policy))
    write(dirs["credits"] + "/elsewhere_test.go", original)
    companion.write_text("package credits_test\n")
    assert rows(check("wrong-test-file", 1), "findings", "STRUCT-02")
    (credit / "elsewhere_test.go").unlink()
    companion.write_text(original)
    r = routes(dirs)
    r.write_text(r.read_text().replace("invoices.Handle", "placeholder").replace("credits.Handle", "invoices.Handle")
                 .replace("placeholder", "credits.Handle"))
    swapped = check("swapped-handlers", 1)
    assert len(rows(swapped, "findings", "STRUCT-03")) == 2
    routes(["invoices"])
    assert rows(check("orphan-resource", 1), "findings", "STRUCT-03")
    outside = root / "other/credits"
    outside.parent.mkdir()
    credit.rename(outside)
    r = routes(["credits"], prefix="other")
    outside_result = check("outside-handler", 1)
    assert any("other/credits/api.go" in f["locations"] for f in rows(outside_result, "findings", "STRUCT-03"))
    outside.rename(credit)
    r = routes(dirs, "registerMore(mux)")
    r.write_text(r.read_text() + "\nfunc registerMore(mux *http.ServeMux) {}\n")
    indirect = check("direct-plus-helper", 2)
    assert rows(indirect, "gaps", "STRUCT-03") and not indirect["assessment_complete"]
    assert any(o["status"] == "pass" for o in indirect["obligations"][-1]["observation"]["items"])
    entry.rename(misplaced)
    mixed = check("violation-plus-helper", 1)
    for result in (mixed, check("retained-mixed", 1, "status")):
        assert rows(result, "gaps", "STRUCT-03") and rows(result, "findings", "STRUCT-03")
        assert not result["assessment_complete"]
    misplaced.rename(entry)
    routes(dirs)
    config.write_text(json.dumps({**policy, "ruleset_exceptions": [
        {"pack_id": "repository-structure", "pack_version": "1.0.0", "rule_id": "STRUCT-02",
         "scope": "features/api", "reason": "Trial exception for discovery"}]}))
    companion.unlink()
    excluded = check("qualified-exception", 0)
    assert excluded["obligations"][-2]["deterministic_status"] == "excluded"
    config.write_text(json.dumps(policy))
    companion.write_text(original)
    r.write_text(r.read_text().replace("http.NewServeMux()", "http.DoesNotExist()"))
    broken = check("unresolved-build", 1)
    assert rows(broken, "gaps", "STRUCT-03")
    routes(dirs)
    check("final-clean", 0)
    (base / "matrix.json").write_text(json.dumps(matrix, indent=2))


if __name__ == "__main__":
    import sys
    trial([str(Path(sys.argv[1]).resolve())], sys.argv[2])
