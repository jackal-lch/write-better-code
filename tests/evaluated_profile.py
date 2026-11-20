"""A test-only profile reads two package outcomes from the Go test receipt."""
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from wbc.common import file_hash
from wbc.providers import go
from wbc.rulesets import CATALOG, Evaluator, Observation, Profile, read_pack
from wbc.rulesets.identity import RuleIdentity

PACK = "fixture-layout"
VERSION = "1.1.0"
SCOPE = "internal/api"
MODULE = "example.test/fixture"
SELECTION = {"id": PACK, "version": VERSION, "profile": "fixture-go", "scope": {"resources": SCOPE}}
ENTRY = RuleIdentity(PACK, VERSION, "FMT-01", SCOPE)
ROUTES = RuleIdentity(PACK, VERSION, "LAYOUT-02", SCOPE)
CHECK_ID = "tests"
SEMANTIC_PACK = "fixture-semantic"
SEMANTIC_SELECTION = {"id": SEMANTIC_PACK, "version": VERSION, "profile": "fixture-go", "scope": {"resources": "."}}


def semantic_profile():
    rule = next(r for r in read_pack("go")["rules"] if r["id"] == "FMT-01")
    return Profile("go", {"resources": "directory"}, ({**rule, "title": "Fixture semantic duty", "duty": "semantic"},))


def observations(selection, stdout):
    rows = {}
    scope = Path(selection["scope"]["resources"]).as_posix()
    for line in stdout.decode("utf-8").splitlines():
        fields = line.split()
        for rule_id, role in ((ENTRY.rule_id, "entry"), (ROUTES.rule_id, "routes")):
            directory = (Path(scope) / role).as_posix()
            if len(fields) < 3 or fields[1] != f"{MODULE}/{directory}":
                continue
            identity = RuleIdentity(selection["id"], selection["version"], rule_id, scope)
            if fields[0] == "ok" and len(fields) == 3 and fields[2].endswith("s"):
                rows[identity] = Observation("pass", f"Go reported a test pass for {directory}", (directory,))
            elif fields[0] == "?" and fields[2:] == ["[no", "test", "files]"]:
                rows[identity] = Observation("violation", f"Go reported no test files for {directory}", (directory,))
    return rows


def profile():
    template = next(rule for rule in read_pack("go")["rules"] if rule["id"] == ENTRY.rule_id)
    rules = tuple({**template, "id": ref.rule_id, "duty": "deterministic", "title": f"Fixture package {role}",
                   "requirement": f"Go reports a test pass for the {role} fixture package."}
                  for ref, role in ((ENTRY, "entry"), (ROUTES, "routes")))
    return Profile("go", {"resources": "directory"}, rules, Evaluator(CHECK_ID, observations))


@contextmanager
def registered(descriptor, *, alter_receipt=None):
    """Supply a simulated Go receipt for offline protocol tests."""
    execute = go.execute
    def protocol_check(action, root, files, env, tools, options, folder, timeout):
        row = execute(action, root, files, env, tools, options, folder, timeout)
        if action == CHECK_ID:
            lines = []
            for role in ("entry", "routes"):
                directory = f"{SCOPE}/{role}"
                if (root / directory / "role_test.go").exists():
                    lines.append(f"ok  {MODULE}/{directory}  0.001s")
                elif (root / directory / "role.go").exists():
                    lines.append(f"?   {MODULE}/{directory}  [no test files]")
            stdout = folder / "tests.out"
            stdout.write_text("\n".join(lines) + "\n")
            stderr = folder / "tests.err"
            stderr.write_bytes(b"")
            row["receipt"] = {"status": "completed", "exit_code": 0, "stdout": str(stdout),
                              "stderr": str(stderr), "artifacts": {str(p): file_hash(p) for p in (stdout, stderr)}}
            if alter_receipt is not None:
                alter_receipt(row["receipt"])
        return row

    with patch.dict(CATALOG, {PACK: {VERSION: {"fixture-go": descriptor}}}), patch.object(go, "execute", protocol_check):
        yield


def roles(root, entry, routes):
    (root / "go.mod").write_text(f"module {MODULE}\n\ngo 1.22\n")
    for role, content in (("entry", entry), ("routes", routes)):
        directory = root / SCOPE / role
        directory.mkdir(parents=True, exist_ok=True)
        source, tests = directory / "role.go", directory / "role_test.go"
        if content is None:
            source.unlink(missing_ok=True)
        else:
            source.write_text(f"package {role}\n")
        if content == role:
            tests.write_text(f'package {role}\n\nimport "testing"\n\nfunc TestRole(t *testing.T) {{}}\n')
        else:
            tests.unlink(missing_ok=True)
