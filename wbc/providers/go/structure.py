"""Prepare and check the selected Go resource scope on isolated inputs."""
import json
from pathlib import Path

from ...common import copy_inputs, execution_reason, file_hash, inventory, run, save
from ..structure import directories, guidance_workspace, restore_directories
from . import build_flags, scope

DESCRIPTOR = Path(__file__).parents[2] / "rulesets/repository_structure/go-http-servemux.json"
LAYOUT = json.loads(DESCRIPTOR.read_text())
CHECK = "go-servemux"
FILE_CHECKS = ("go-resource-entry", "go-resource-companion")


def paths(directory):
    return [Path(directory) / LAYOUT[key] for key in ("entry", "companion")]


def placement(root, directories, folder, *, scope=None, selection=None):
    observed_files = {d: sorted(p.relative_to(root).as_posix() for p in (root / d).iterdir() if p.is_file())
                      for d in directories}
    manifest = folder / "resource-files.json"
    save(manifest, observed_files)
    evidence = {"artifacts": {str(manifest): file_hash(manifest)}}
    for index, rule in enumerate(LAYOUT["rules"][:2]):
        diagnostics = []
        for directory in directories:
            expected = paths(directory)[index]
            if (root / expected).is_file():
                continue
            siblings = [name for name in observed_files[directory] if name.endswith(".go")]
            observed = ", ".join(siblings) or "no Go files"
            diagnostics.append({"level": "error", "code": rule["id"], "rule_ids": [rule["id"]],
                "locations": [str(expected), *siblings],
                "message": f"Missing {expected}. Observed {observed}. Place the required {('handler', 'test')[index]} in {expected}."})
        yield {"id": FILE_CHECKS[index], "status": "violation" if diagnostics else "pass",
               "reason": f"Inspected {len(directories)} resource directories for {LAYOUT[('entry', 'companion')[index]]}.",
               "input_scope": evidence, "diagnostics": diagnostics, "rule_ids": [rule["id"]]}


def unselected_resources(root, selection, receipt):
    from ...rulesets.evidence import verified_stdout
    pending = {root / d for d in directories(root, selection)
               if any((root / p).is_file() for p in paths(d))}
    if not pending:
        return []
    data = verified_stdout(receipt).decode()
    decoder = json.JSONDecoder()
    pos = 0
    while pos < len(data):
        if data[pos].isspace():
            pos += 1
            continue
        package, pos = decoder.raw_decode(data, pos)
        if "./..." in package.get("Match", []):
            pending.discard(Path(package["Dir"]))
    return sorted(p.relative_to(root) for p in pending)


def evaluate(root, selection, env, tools, options, folder, timeout, *, scope=None):
    go = tools.get("go", {})
    if not go.get("available"):
        return {"status": "unknown", "reason": "Go is unavailable for router and test discovery"}
    fields = "Dir,ImportPath,Name,Export,GoFiles,CgoFiles,TestGoFiles,XTestGoFiles,ForTest,DepOnly,Match"
    listing = [go["path"], "list", *build_flags(options), "-test", "-export", "-json=" + fields]
    selected = run([*listing, "-deps", "./..."], root, env, folder / "selection", timeout, output_limit=32 * 1024 * 1024)
    if selected["status"] != "completed" or selected["exit_code"] != 0:
        return {"status": "unknown", "reason": "Cannot resolve active Go build: " + execution_reason(selected),
                "selection_receipt": selected}
    checksum = selected["artifacts"].get(selected["stdout"])
    if not checksum:
        return {"status": "unknown", "reason": "Go package inventory has no receipt digest", "selection_receipt": selected}
    checker = Path(__file__).with_name("servemux.go")
    # Run the inspector for the host. Its inputs describe the selected target.
    host = {**env, "GOOS": "", "GOARCH": "", "CGO_ENABLED": "0", "GO111MODULE": "off"}
    argv = [go["path"], "run", str(checker), str(DESCRIPTOR), selection["scope"]["resources"],
            selection["scope"]["router"], tools["environment"]["GOARCH"], selected["stdout"], checksum]
    try:
        missing = unselected_resources(root, selection, selected)
    except (ValueError, OSError, KeyError) as error:
        return {"status": "unknown", "reason": f"Cannot read Go package selection: {error}", "selection_receipt": selected}
    resource_receipts = []
    for index, directory in enumerate(missing):
        receipt = run([*listing, "./" + directory.as_posix()], root, env, folder / f"resource-{index}", timeout)
        resource_receipts.append(receipt)
        if receipt["status"] == "completed" and receipt["exit_code"] == 0 and receipt["stdout"] in receipt["artifacts"]:
            argv.extend([receipt["stdout"], receipt["artifacts"][receipt["stdout"]]])
    receipt = run(argv, root, host, folder / "inspection", timeout)
    passed = receipt["status"] == "completed" and receipt["exit_code"] == 0
    return {"status": "pass" if passed else "unknown",
            "reason": "Read Go build, route and test observations." if passed else execution_reason(receipt),
            "selection_receipt": selected, "resource_receipts": resource_receipts, "receipt": receipt}


def guidance(root, selection, env, binding, options, timeout, *, location=None):
    parent = Path(selection["scope"]["resources"])
    router = selection["scope"]["router"]
    resource = LAYOUT["example_resource"]
    entry, companion = paths(parent / resource)
    example = {"source": "packaged", "entry": str(entry), "companion": str(companion),
               "registration": LAYOUT["registration"].format(resource=resource, method=LAYOUT["method"])}
    result = {"entry": str(paths(parent / "<resource>")[0]), "companion": str(paths(parent / "<resource>")[1]),
              "helpers": LAYOUT["helpers"], "router": router, "example": example}
    dirs = binding["resource_directories"]
    if not (root / router).is_file() or not any(all((root / p).is_file() for p in paths(d)) for d in dirs):
        return result
    with guidance_workspace("wbc-go-guidance-", location, root=root) as folder:
        work = folder / "work"
        copy_inputs(root, work, binding["source"], "go")
        restore_directories(work, dirs)
        guidance_env = {**env, "TMPDIR": str(folder)}
        try:
            scope(work, guidance_env, binding["tools"], options, folder / "scope", timeout)
            checked = evaluate(work, selection, guidance_env, binding["tools"], options, folder, timeout)
            if checked["status"] == "pass":
                from ...rulesets.evidence import verified_stdout
                data = json.loads(verified_stdout(checked["receipt"]))
                if (data.get("examples") and inventory(work, "go") == binding["source"]
                        and inventory(root, "go") == binding["source"] and directories(root, selection) == dirs):
                    result["example"] = {"source": "local", **data["examples"][0]}
        except (OSError, ValueError, KeyError):
            pass  # Guidance still has the packaged example.
    return result
