"""Expected Go and Rust duties at the CLI and reviewer boundaries."""
from importlib.resources import files
import json


# Keep these IDs independent of the pack loader. A rename can preserve the count.
BASELINE_IDS = {
    "go": """ARC-01 ARC-02 ARC-03 TYPE-01 TYPE-02 OWN-01 API-01 API-02 ERR-01 ERR-02
             CONC-01 CONC-02 CONC-03 SAFE-01 SEC-01 DEP-01 OBS-01 TEST-01 TEST-02 DOC-01
             PERF-01 FMT-01 CTX-01 RES-01 DATA-01 DB-01 NET-01 FUZZ-01 VULN-01 BUILD-01""".split(),
    "rust": """ARC-01 ARC-02 ARC-03 TYPE-01 TYPE-02 OWN-01 API-01 API-02 ERR-01 ERR-02
               ASYNC-01 ASYNC-02 ASYNC-03 SAFE-01 SEC-01 DEP-01 OBS-01 TEST-01 TEST-02
               DOC-01 PERF-01""".split(),
}


def assert_baseline_duties(case, result, language, exceptions):
    pack_id = f"write-better-{language}-baseline"
    case.assertEqual(result["pack"], {"id": pack_id, "version": "1.1.0"})
    rows = result["obligations"]
    case.assertCountEqual([row["id"] for row in rows], BASELINE_IDS[language])
    pack = json.loads(files(f"wbc.providers.{language}").joinpath("baseline.json").read_text())
    definitions = {rule["id"]: rule for rule in pack["rules"]}
    for row in rows:
        for key, value in definitions[row["id"]].items():
            case.assertEqual(row[key], value)
        case.assertEqual((row["pack_id"], row["pack_version"], row["scope"]), (pack_id, "1.1.0", "."))
        exception = exceptions.get(row["id"])
        case.assertEqual(row["exception"], exception)
        case.assertEqual(row["semantic_status"], "excluded" if exception else "not_run")
