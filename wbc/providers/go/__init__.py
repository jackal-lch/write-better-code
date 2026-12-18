"""Go module semantics and scope receipts, adapted from WBG's go_check."""
import json
from pathlib import Path
import re

from ...common import copy_inputs, execution_reason, executable, file_hash, keys, output, probe, require, run, strings, supported

NAME = "go"
ACTIONS = ("format", "vet", "tests", "race", "audit")
MAPPING = {"format": ["FMT-01"], "vet": [],
           "tests": ["DEP-01", "TEST-01", "TEST-02", "DOC-01"], "race": ["CONC-01"],
           "audit": [], "targets": ["BUILD-01"]}
VET_RULES = {"lostcancel": ["CTX-01"], "copylocks": ["CONC-01"], "errorsas": ["ERR-02"]}
SETUP_ERROR = r"no required module provides|missing go.sum|cannot find module|cannot find package|could not import|C compiler|No such file|permission denied"
ENVIRONMENT = ("PATH", "GOOS", "GOARCH", "GOROOT", "GOPATH", "GOPROXY", "GOSUMDB",
               "GOPRIVATE", "GONOPROXY", "GONOSUMDB", "GOEXPERIMENT", "CGO_ENABLED",
               "CC", "CXX", "CGO_CFLAGS", "CGO_CPPFLAGS", "CGO_CXXFLAGS", "CGO_LDFLAGS",
               "GODEBUG", "GOCACHE", "GOMODCACHE", "PKG_CONFIG")


def actions(phase, options=None):
    if phase == "early":
        return ACTIONS[:2]
    return (*ACTIONS, "targets") if (options or {}).get("targets") else ACTIONS


def validate(root, files, options):
    keys(options, ["tags", "test_timeout", "targets"])
    require(strings(options.get("tags", [])), "Go tags must be a list of names")
    require(isinstance(options.get("test_timeout", "90s"), str) and
            re.fullmatch(r"[1-9][0-9]*(ms|s|m)", options.get("test_timeout", "90s")), "Invalid Go test timeout")
    targets = options.get("targets", [])
    require(strings(targets) and len(targets) == len(set(targets)) and
            all(re.fullmatch(r"[a-z0-9]+(?:/[a-z0-9]+)?", target) for target in targets),
            "Go targets must be a list of unique OS or OS/ARCH names")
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


def vet_output(receipt, root):
    """Read analyzer findings even on exit zero; retain incomplete sibling evidence."""
    diagnostics, gaps = [], []
    raw = Path(receipt["stdout"]).read_text(errors="replace").strip()
    stderr = Path(receipt["stderr"]).read_text(errors="replace")
    decoder = json.JSONDecoder()
    try:
        require(raw, "Go vet returned no analyzer-result document")
        while raw:
            document, end = decoder.raw_decode(raw)
            require(isinstance(document, dict), "Invalid Go vet result object")
            for package, analyzers in document.items():
                require(isinstance(package, str) and isinstance(analyzers, dict), "Invalid Go vet package result")
                for code, rows in analyzers.items():
                    require(isinstance(rows, list), "Incomplete Go vet analyzer result")
                    for row in rows:
                        require(isinstance(row, dict) and isinstance(row.get("posn"), str)
                                and isinstance(row.get("message"), str) and row["message"].strip(),
                                "Incomplete Go vet diagnostic")
                        position = row["posn"].rsplit(":", 2)
                        require(len(position) == 3 and position[0] and
                                all(p.isdecimal() and int(p) > 0 for p in position[1:]),
                                "Invalid Go vet diagnostic position")
                        path = Path(position[0])
                        name = str(path.relative_to(root)) if path.is_absolute() and path.is_relative_to(root) else str(path)
                        diagnostics.append({"code": code, "level": "error", "message": row["message"],
                                            "locations": [":".join([name, *position[1:]])],
                                            "rule_ids": VET_RULES.get(code, [])})
            raw = raw[end:].strip()
    except ValueError as error:
        gaps.append("Go vet analysis is incomplete: " + str(error))
    if receipt["status"] != "completed":
        return "unknown", diagnostics, execution_reason(receipt)
    if receipt["exit_code"] != 0:
        # Compiler/setup errors stay outside the JSON stream on the observed toolchain.
        for location, message in re.findall(r"(?m)(?:^|\s)([^\s:]+\.go:\d+:\d+):([^\n]+)", stderr):
            if not re.search(SETUP_ERROR, message, re.I):
                diagnostics.append({"code": None, "level": "error", "message": message.strip(),
                                    "locations": [location.removeprefix("./")], "rule_ids": []})
        gaps.append("Go vet did not complete all analysis: " + execution_reason(receipt))
    elif stderr.strip():
        gaps.append("Unexpected stderr from Go vet JSON mode; inspect retained output")
    gap = "; ".join(gaps) or None
    return "violation" if diagnostics else "unknown" if gap else "pass", diagnostics, gap


def build_flags(options):
    return ["-mod=readonly"] + (["-tags=" + ",".join(options["tags"])] if options.get("tags") else [])


def _execute_audit(root, files, env, tools, options, folder, timeout):
    if not tools.get("go", {}).get("available"):
        return {"status": "unknown", "reason": "Unavailable Go tools: go"}
    go = tools["go"]["path"]
    flags = build_flags(options)
    fields = "Dir,ImportPath,Name,Export,GoFiles,CgoFiles,TestGoFiles,XTestGoFiles,ForTest,DepOnly,Match"
    selection = run([go, "list", *flags, "-test", "-export", "-json=" + fields, "-deps", "./..."],
                    root, env, folder / "selection", timeout, output_limit=32 * 1024 * 1024)
    if selection["status"] != "completed" or selection["exit_code"] != 0:
        return {"status": "unknown",
                "reason": "Cannot resolve active Go build for audit: " + execution_reason(selection),
                "selection_receipt": selection}
    checksum = selection["artifacts"].get(selection["stdout"])
    if not checksum:
        return {"status": "unknown", "reason": "Go audit inventory has no receipt digest",
                "selection_receipt": selection}
    checker = Path(__file__).with_name("audit.go")
    host = {**env, "GOOS": "", "GOARCH": "", "CGO_ENABLED": "0", "GO111MODULE": "off"}
    goarch = tools.get("environment", {}).get("GOARCH", "")
    receipt = run([go, "run", str(checker), goarch, selection["stdout"], checksum],
                  root, host, folder / "command", timeout)
    diagnostics, gaps = [], []
    if receipt["status"] != "completed":
        return {"status": "unknown", "reason": execution_reason(receipt),
                "receipt": receipt, "selection_receipt": selection}
    if receipt["exit_code"] != 0:
        return {"status": "unknown", "reason": "Go audit failed: " + execution_reason(receipt),
                "receipt": receipt, "selection_receipt": selection}
    try:
        payload = json.loads(Path(receipt["stdout"]).read_text(errors="replace"))
        require(isinstance(payload, dict) and isinstance(payload.get("diagnostics"), list)
                and isinstance(payload.get("gaps"), list), "Invalid Go audit JSON payload")
        diagnostics = payload["diagnostics"]
        gaps = payload["gaps"]
    except (ValueError, OSError) as error:
        gaps.append(f"Go audit output is invalid: {error}")
    scope_gap = "; ".join(gaps) or None
    status = "violation" if diagnostics else "unknown" if scope_gap else "pass"
    reason = ("Static audit reported deterministic findings" if status == "violation" else
              scope_gap if status == "unknown" else "Static audit passed for the recorded scope")
    return {"status": status, "reason": reason, "receipt": receipt, "selection_receipt": selection,
            "diagnostics": diagnostics, "scope_gap": scope_gap,
            "input_scope": {"selected_go_files": sorted(n for n in files if n.endswith(".go")),
                            "limits": "Deterministic checks cover WBC-DET-1 and WBC-DET-2 only; semantic duties remain."}}


def _execute_targets(root, files, env, tools, options, folder, timeout):
    missing = [n for n in ("go", "compile", "link", "asm") if not tools.get(n, {}).get("available")]
    if missing:
        return {"status": "unknown", "reason": "Unavailable Go tools: " + ", ".join(missing)}
    go = tools["go"]["path"]
    flags = build_flags(options)
    host_goos = tools.get("environment", {}).get("GOOS", "")
    host_goarch = tools.get("environment", {}).get("GOARCH", "")
    targets = list(options.get("targets", []))
    diagnostics, gaps, target_receipts, artifacts = [], [], [], {}
    for index, target in enumerate(targets):
        if "/" in target:
            goos, goarch = target.split("/", 1)
        else:
            goos, goarch = target, ""
        target_env = {**env, "GOOS": goos}
        if goarch:
            target_env["GOARCH"] = goarch
        if goos != host_goos or (goarch and goarch != host_goarch):
            target_env["CGO_ENABLED"] = "0"
        target_work = folder / f"target-{index}-work"
        copy_inputs(root, target_work, files, "go")
        receipt = run([go, "build", *flags, "./..."], target_work, target_env, folder / f"target-{index}", timeout)
        target_receipts.append({"target": target, "goos": goos, "goarch": goarch or host_goarch, **receipt})
        artifacts.update(receipt.get("artifacts", {}))
        if receipt["status"] != "completed":
            gaps.append(f"Target {target} build incomplete: {execution_reason(receipt)}")
        elif receipt["exit_code"] != 0:
            text = output(receipt)
            matches = re.findall(r"(?m)(?:^|\s)([^\s:]+\.go:\d+(?::\d+)?):([^\n]+)", text)
            non_setup = [(loc.removeprefix("./"), msg.strip()) for loc, msg in matches
                         if not re.search(SETUP_ERROR, msg, re.I)]
            if re.search(SETUP_ERROR, text, re.I) and not non_setup:
                gaps.append(f"Target {target} build setup failed: {execution_reason(receipt)}")
            else:
                locs = sorted(set(loc for loc, _ in non_setup))
                detail = ("; ".join(f"{loc}: {msg}" for loc, msg in non_setup[:5])
                          or (text.strip().splitlines()[-1] if text.strip() else execution_reason(receipt)))
                diagnostics.append({
                    "code": "WBC-DET-3",
                    "level": "error",
                    "message": f"Target {target} build failed: {detail}",
                    "locations": locs,
                    "rule_ids": ["BUILD-01"],
                })
    scope_gap = "; ".join(gaps) or None
    status = "violation" if diagnostics else "unknown" if scope_gap else "pass"
    reason = ("Cross-OS target build failed" if status == "violation" else
              scope_gap if status == "unknown" else
              f"Cross-OS target builds passed for {', '.join(targets)}")
    return {"status": status, "reason": reason, "target_receipts": target_receipts,
            "diagnostics": diagnostics, "scope_gap": scope_gap,
            "input_scope": {"targets": targets, "artifacts": artifacts,
                            "limits": "Cross-OS target builds verify compilation only, not target-OS test execution."}}


def execute(action, root, files, env, tools, options, folder, timeout):
    if action == "audit":
        return _execute_audit(root, files, env, tools, options, folder, timeout)
    if action == "targets":
        return _execute_targets(root, files, env, tools, options, folder, timeout)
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
    flags = build_flags(options)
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
        argv = [go, "vet", "-json", *flags, "./..."] if action == "vet" else [
            go, "test", *flags, "-count=1", "-timeout=" + options.get("test_timeout", "90s"),
            *(["-race"] if action == "race" else []), "./..."]
    receipt = run(argv, root, env, folder / "command", timeout)
    text = output(receipt)
    status = "unknown"
    vet_diagnostics, scope_gap = [], None
    if action == "vet":
        status, vet_diagnostics, scope_gap = vet_output(receipt, root)
    elif receipt["status"] == "completed":
        if receipt["exit_code"] == 0:
            status = "pass" if action != "format" or not text.strip() else "violation"
        elif re.search(r"(?m)^--- FAIL:|^WARNING: DATA RACE|^panic:", text):
            status = "violation"
        else:
            diagnostics = re.findall(r"(?m)(?:^|\s)[^\s:]+\.go:\d+:\d+:([^\n]+)", text)
            if any(not re.search(SETUP_ERROR, line, re.I) for line in diagnostics):
                status = "violation"
    if action != "format" and (not selection or selection["status"] != "completed" or
                                selection["exit_code"] != 0 or not packages):
        if status == "pass":
            status = "unknown"
        if action == "vet":
            scope_gap = "; ".join(filter(None, [scope_gap,
                "Package input selection is missing or empty: " + execution_reason(selection)]))
    if status == "unknown":
        reason = scope_gap or (execution_reason(receipt) if receipt["exit_code"] != 0 or receipt["status"] != "completed"
                               else "Package input selection is missing or empty: " + execution_reason(selection))
    elif status == "pass":
        reason = "Check passed for the recorded scope"
    else:
        reason = "Formatter reports nonformatted source" if action == "format" else "Checker reported a source failure"
    return {"status": status, "reason": reason,
            "receipt": receipt, "selection_receipt": selection,
            **({"diagnostics": vet_diagnostics, "scope_gap": scope_gap} if action == "vet" else {}),
            "input_scope": {"selected_files": sorted(selected),
                            "unselected_go_files": sorted(n for n in files if n.endswith(".go") and n not in selected),
                            "packages": packages if action != "format" else [],
                            "limits": "Selection is not analyzer, branch, test, or alternate-build coverage. Unselected files remain obligations."}}
