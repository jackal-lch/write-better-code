"""Go module semantics and scope receipts, adapted from WBG's go_check."""
import json
from pathlib import Path
import re

from ...common import execution_reason, executable, keys, output, probe, require, run, strings, supported

ACTIONS = ("format", "vet", "tests", "race")
MAPPING = {"format": ["FMT-01"], "vet": ["FMT-01"],
           "tests": ["DEP-01", "TEST-01", "TEST-02", "DOC-01"], "race": ["CONC-01"]}
ENVIRONMENT = ("PATH", "GOOS", "GOARCH", "GOROOT", "GOPATH", "GOPROXY", "GOSUMDB",
               "GOPRIVATE", "GONOPROXY", "GONOSUMDB", "GOEXPERIMENT", "CGO_ENABLED",
               "CC", "CXX", "CGO_CFLAGS", "CGO_CPPFLAGS", "CGO_CXXFLAGS", "CGO_LDFLAGS",
               "GODEBUG", "GOCACHE", "GOMODCACHE", "PKG_CONFIG")


def validate(root, files, options):
    keys(options, ["tags", "test_timeout"])
    require(strings(options.get("tags", [])), "Go tags must be a list of names")
    require(isinstance(options.get("test_timeout", "90s"), str) and
            re.fullmatch(r"[1-9][0-9]*(ms|s|m)", options.get("test_timeout", "90s")), "Invalid Go test timeout")
    require("go.mod" in files, "Select a Go module root with go.mod")
    require(not any(Path(n).name == "go.work" for n in files),
            "Go workspaces need explicit module roots outside workspace mode; D1 does not support go.work")
    require(not any(Path(n).name == "go.mod" and n != "go.mod" for n in files), "Nested Go modules are unsupported; select one module root")
    require(not (root / "vendor").exists(), "Vendored Go builds are unsupported in D1")
    # Parse replace directives through the language tool, on the isolated copy later.


def environment(base, options):
    return {**base, "GOENV": "off", "GOTOOLCHAIN": "local", "GOWORK": "off", "GOFLAGS": ""}


def identities(root, env, options):
    tools = {n: executable(n, env) for n in ("go",)}
    if tools["go"]["available"]:
        go = tools["go"]["path"]
        facts = json.loads(probe([go, "env", "-json", "GOROOT", "GOVERSION", "GOOS", "GOARCH",
                                  "CGO_ENABLED", "GOEXPERIMENT", "GOTOOLDIR"], root, env))
        tools["environment"] = facts
        tools["gofmt"] = executable(str(Path(facts["GOROOT"]) / "bin/gofmt"), env)
        for name in ("compile", "link", "vet", "asm", "cgo"):
            tools[name] = executable(str(Path(facts["GOTOOLDIR"]) / name), env)
        if facts["CGO_ENABLED"] == "1":
            tools["cc"] = executable(env.get("CC", "cc"), env)
    return tools


def scope(root, env, tools, options, folder, timeout):
    if not tools["go"]["available"]:
        return {}, []
    go = tools["go"]["path"]
    receipt = run([go, "mod", "edit", "-json"], root, env, folder / "module", timeout)
    receipts = [receipt]
    require(receipt["status"] == "completed" and receipt["exit_code"] == 0,
            "Cannot resolve Go module policy: " + execution_reason(receipt))
    module = json.loads(Path(receipt["stdout"]).read_text())
    supported(not any(not row["New"].get("Version") for row in module.get("Replace") or []),
            "Local Go replacements are unsupported; external build inputs need a declared scope")
    return {"module": module, "selection": "./...", "tags": options.get("tags", [])}, receipts


def execute(action, root, files, env, tools, options, folder, timeout):
    required = ["go", "gofmt"] if action == "format" else ["go", "compile", "link", "asm"]
    if action == "vet":
        required.append("vet")
    if action == "race" and tools.get("environment", {}).get("CGO_ENABLED") != "1":
        return {"status": "unknown", "reason": "Go race checking requires CGO_ENABLED=1"}
    if action == "race":
        required += ["cgo", "cc"]
    missing = [n for n in required if not tools.get(n, {}).get("available")]
    if missing:
        return {"status": "unknown", "reason": "Unavailable Go tools: " + ", ".join(missing)}
    flags = ["-mod=readonly"] + (["-tags=" + ",".join(options["tags"])] if options.get("tags") else [])
    selection = None
    if action == "format":
        selected = sorted(n for n in files if n.endswith(".go"))
        # Use relative names with ./ so a filename cannot become an option.
        argv = [tools["gofmt"]["path"], "-l", *["./" + n for n in selected]]
        if not selected:
            return {"status": "unknown", "reason": "No Go formatter inputs"}
    else:
        go = tools["go"]["path"]
        selection = run([go, "list", *flags, *(["-race"] if action == "race" else []),
                         "-json", "./..."], root, env, folder / "selection", timeout)
        packages, selected = [], set()
        if selection["status"] == "completed" and selection["exit_code"] == 0:
            raw = Path(selection["stdout"]).read_text()
            decoder = json.JSONDecoder()
            while raw.strip():
                raw = raw.lstrip()
                package, end = decoder.raw_decode(raw)
                raw = raw[end:]
                fields = {}
                for field in ("GoFiles", "CgoFiles", "TestGoFiles", "XTestGoFiles", "CFiles", "CXXFiles",
                              "HFiles", "SFiles", "SysoFiles", "EmbedFiles", "TestEmbedFiles", "XTestEmbedFiles"):
                    paths = [(Path(package["Dir"]) / name).relative_to(root).as_posix() for name in package.get(field, [])]
                    fields[field] = paths
                    selected.update(paths)
                packages.append({"import_path": package["ImportPath"], "files": fields})
        argv = [go, "vet", *flags, "./..."] if action == "vet" else [
            go, "test", *flags, "-count=1", "-timeout=" + options.get("test_timeout", "90s"),
            *(["-race"] if action == "race" else []), "./..."]
    receipt = run(argv, root, env, folder / "command", timeout)
    text = output(receipt)
    status = "unknown"
    if receipt["status"] == "completed":
        if receipt["exit_code"] == 0:
            status = "pass" if action != "format" or not text.strip() else "violation"
        elif re.search(r"(?m)^--- FAIL:|^WARNING: DATA RACE|^panic:", text):
            status = "violation"
        else:
            diagnostics = re.findall(r"(?m)(?:^|\s)[^\s:]+\.go:\d+:\d+:([^\n]+)", text)
            setup = r"no required module provides|missing go.sum|cannot find module|cannot find package|could not import|C compiler|No such file|permission denied"
            if any(not re.search(setup, line, re.I) for line in diagnostics):
                status = "violation"
    if action != "format" and (not selection or selection["status"] != "completed" or
                                selection["exit_code"] != 0 or not packages):
        if status == "pass":
            status = "unknown"
    return {"status": status, "reason": "Formatter reports nonformatted source" if action == "format" and status == "violation"
            else ("Checker reported a source failure" if status == "violation" else
                  "Check passed for the recorded scope" if status == "pass" else execution_reason(receipt) if receipt["exit_code"] != 0 or receipt["status"] != "completed" else
                  "Package input selection is missing or empty: " + execution_reason(selection)),
            "receipt": receipt, "selection_receipt": selection,
            "input_scope": {"selected_files": sorted(selected),
                            "unselected_go_files": sorted(n for n in files if n.endswith(".go") and n not in selected),
                            "packages": packages if action != "format" else [],
                            "limits": "Selection is not analyzer, branch, test, or alternate-build coverage. Unselected files remain obligations."}}
