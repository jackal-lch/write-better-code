"""Inspect one selected Cargo library and its integration targets."""
import json
from pathlib import Path
import re
import tomllib

from ...common import Gap, copy_inputs, execution_reason, file_hash, inventory, require, run, save
from ..structure import directories, guidance_workspace, restore_directories
from . import build_flags, scope as cargo_scope
from .modules import entries, nfc_path_if_alias

LAYOUT = json.loads((Path(__file__).parents[2] / "rulesets/repository_structure/rust-cargo-library.json").read_text())
CHECK = "rust-cargo-library"
FILE_CHECKS = ("rust-resource-entry", "rust-resource-companion")


def member(scope, resources):
    metadata = scope.get("metadata", {})
    require(metadata, scope.get("reason") or "Cargo metadata is unavailable for member discovery")
    selected = scope.get("selection")
    packages = [p for p in metadata.get("packages", []) if p["id"] in metadata["workspace_members"]
                and (selected == "workspace" or p["name"] in selected)]
    require(len(packages) == 1, "The structure profile needs one selected Cargo member. Select it with rust.members.")
    package = packages[0]
    workspace = Path(metadata["workspace_root"])
    resources = nfc_path_if_alias(workspace, resources)
    directory = nfc_path_if_alias(workspace, Path(package["manifest_path"]).parent.relative_to(workspace))
    owners = [nfc_path_if_alias(workspace, Path(p["manifest_path"]).parent.relative_to(workspace)) for p in metadata["packages"]
              if p["id"] in metadata["workspace_members"]]
    require(resources.is_relative_to(directory) and
            not any(d != directory and d.is_relative_to(directory) and resources.is_relative_to(d) for d in owners),
            f"Resource scope {resources} does not belong to selected member {package['name']}")
    return package, directory, workspace


def paths(directory, member_dir):
    return directory / LAYOUT["entry"], member_dir / LAYOUT["companion"].format(resource=directory.name)


def placement(root, directories, folder, *, scope, selection):
    try:
        _, member_dir, _ = member(scope, Path(selection["scope"]["resources"]))
    except Gap as error:
        for check, rule in zip(FILE_CHECKS, LAYOUT["rules"]):
            yield {"id": check, "rule_ids": [rule["id"]], "status": "unknown", "reason": str(error)}
        return
    for index, (check, rule) in enumerate(zip(FILE_CHECKS, LAYOUT["rules"])):
        inspected, diagnostics = {}, []
        for directory in map(Path, directories):
            expected = paths(nfc_path_if_alias(root, directory), member_dir)[index]
            siblings = sorted(str(p.relative_to(root)) for p in (root / expected.parent).glob("*.rs"))
            inspected[str(expected)] = siblings
            if not (root / expected).is_file():
                diagnostics.append({"level": "error", "code": rule["id"], "rule_ids": [rule["id"]],
                    "locations": [str(expected), *siblings], "message": f"Place the required file at {expected}. "
                    f"Observed: {', '.join(siblings) or 'no Rust files'}."})
        listing = folder / (check + ".json")
        save(listing, inspected)
        yield {"id": check, "rule_ids": [rule["id"]], "status": "violation" if diagnostics else "pass",
               "reason": f"Inspected {len(inspected)} required paths.", "diagnostics": diagnostics,
               "input_scope": {"artifacts": {str(listing): file_hash(listing)}}}


def cargo_output(receipt):
    require(receipt["status"] == "completed" and receipt["exit_code"] == 0, execution_reason(receipt))
    from ...rulesets.evidence import verified_stdout
    return verified_stdout(receipt).decode()


def library_modules(root, resources, library, command, flags, env, folder, timeout, receipts, artifacts):
    cfg_path, deps = folder / "active-cfg.txt", folder / "library.d"
    argv = [command[0], "rustc", *command[1:], "--lib", *flags, "--"]
    for path, option in ((cfg_path, "--print=cfg="), (deps, "--emit=dep-info=")):
        receipt = run([*argv, option + str(path)], root, env, folder / path.stem, timeout)
        receipts.append(receipt)
        cargo_output(receipt)
        artifacts[str(path)] = file_hash(path)
    cfg = set(cfg_path.read_text().splitlines())
    # rustc writes one phony Make rule per input. Accept only unambiguous paths.
    inputs = set()
    for line in deps.read_text().splitlines():
        if line.endswith(":") and not line.startswith("#"):
            name = line[:-1]
            require(not any(c in name for c in "\\$\n\r"), "Unsupported escaped path in library dep-info")
            source = (root / name).resolve()
            require(source.is_relative_to(root), f"Library compiler input is outside the snapshot: {name}")
            inputs.add(nfc_path_if_alias(root, source.relative_to(root)))
    return entries(root, library, resources, cfg, inputs, LAYOUT["entry"])


def libtest_lines(stdout, receipt, companion):
    """Read Cargo build events before the selected harness prints its inventory."""
    lines = iter(stdout.splitlines())
    for line in lines:
        event = json.loads(line)
        require(isinstance(event, dict), f"Invalid Cargo build event for {companion}")
        if event.get("reason") == "compiler-message":
            message = event.get("message")
            require(isinstance(message, dict) and isinstance(message.get("message"), str),
                    f"Invalid Cargo compiler message for {companion}")
            if message.get("level") == "error":
                raise Gap(f"Compiler error while building {companion}: {message['message'][:1500]}")
        if event.get("reason") == "build-finished":
            require(event.get("success") is True and receipt["exit_code"] == 0, execution_reason(receipt))
            return [line for line in lines if line]
    raise Gap(f"Missing Cargo build completion for {companion}. {execution_reason(receipt)}")


def discover(root, package, workspace, companion, command, flags, env, folder, timeout, receipts):
    targets = [t for t in package["targets"] if t["kind"] == ["test"]
               and nfc_path_if_alias(root, Path(t["src_path"]).relative_to(workspace)) == companion]
    if not targets:
        return "violation", f"Declare an integration test target at {companion} in {package['name']}."
    require(len(targets) == 1, f"Multiple Cargo test targets use {companion}")
    target = targets[0]
    manifest = root / Path(package["manifest_path"]).relative_to(workspace)
    spec = next((t for t in tomllib.loads(manifest.read_text()).get("test", []) if t["name"] == target["name"]), {})
    require(spec.get("harness", True), f"Custom test harness for {companion} has no supported test inventory")
    from ...rulesets.evidence import verified_output, verified_stdout
    argv = [command[0], "test", *command[1:], *flags, "--test", target["name"], "--message-format=json", "--", "--list"]
    lists = []
    for mode in ("all", "ignored"):
        receipt = run(argv + (["--ignored"] if mode == "ignored" else []), root, env, folder / mode, timeout)
        receipts.append(receipt)
        require(receipt["status"] == "completed", execution_reason(receipt))
        stdout = verified_stdout(receipt).decode()
        # Cargo rejects an inactive target before emitting any build events.
        if mode == "all" and receipt["exit_code"] == 101 and not stdout:
            required = ", ".join(f"`{f}`" for f in target.get("required-features", []))
            diagnostic = f"error: target `{target['name']}` in package `{package['name']}` requires the features: {required}"
            errors = [line for line in verified_output(receipt, "stderr").decode().splitlines() if line.startswith("error:")]
            if required and errors == [diagnostic]:
                return "violation", f"Integration target {companion} is inactive. Cargo requires {required}."
        lines = libtest_lines(stdout, receipt, companion)
        summary = re.fullmatch(r"(\d+) tests?, (\d+) benchmarks?", lines.pop()) if lines else None
        tests = {line.removesuffix(": test") for line in lines if line.endswith(": test")}
        benches = [line for line in lines if line.endswith(": benchmark")]
        require(summary and (len(tests), len(benches)) == tuple(map(int, summary.groups()))
                and len(tests) + len(benches) == len(lines), f"Unrecognized libtest inventory for {companion}")
        lists.append(tests)
    require(lists[1] <= lists[0], f"Inconsistent ignored test inventory for {companion}")
    discovered = sorted(lists[0] - lists[1])
    if discovered:
        return "pass", f"Cargo discovered {', '.join(discovered)} in {package['name']} target {target['name']} at {companion}."
    return "violation", f"Add a runnable test to {companion}. Cargo discovered zero non-ignored tests in this target."


def evaluate(root, selection, env, tools, options, folder, timeout, *, scope):
    rows, examples, receipts, artifacts = [], [], [], {}

    def row(rule, status, reason, *locations):
        rows.append({"rule": rule, "status": status, "reason": reason, "locations": [str(p) for p in locations]})

    resources = nfc_path_if_alias(root, Path(selection["scope"]["resources"]))
    try:
        package, member_dir, workspace = member(scope, resources)
        libs = [t for t in package["targets"] if set(t["kind"]) & {"lib", "rlib", "dylib", "staticlib", "cdylib"}]
        require(len(libs) == 1, f"Cannot identify one library target in {package['name']}")
        library = nfc_path_if_alias(root, Path(libs[0]["src_path"]).relative_to(workspace))
        require(tools.get("cargo", {}).get("available"), "Cargo is unavailable")
    except (KeyError, ValueError) as error:
        return {"status": "unknown", "reason": str(error)}
    command = [tools["cargo"]["path"], "--package", package["name"]]
    env = {**env, "CARGO_TARGET_DIR": str(folder / "target")}
    flags = build_flags(root, options)
    active, gap = {}, None
    try:
        active, gap = library_modules(root, resources, library, command, flags, env, folder,
                                      timeout, receipts, artifacts)
    except (OSError, ValueError, RecursionError) as error:
        gap = f"Cannot enumerate active modules in {library}: {error}"
    if gap:
        for rule in LAYOUT["rules"]:
            row(rule["id"], "unknown", gap, library)
    names = sorted({nfc_path_if_alias(root, Path(d)).name for d in directories(root, selection)} | active.keys())
    for name in names:
        entry, companion = paths(resources / name, member_dir)
        companion = nfc_path_if_alias(root, companion)
        source, container, module_gap = active.get(name, (None, None, None))
        observed = source or container
        misplaced = source is not None and source != entry
        if not (root / entry).is_file() or misplaced:
            row("STRUCT-01", "violation", f"Place the {name} entry at {entry}. Observed {observed or 'no entry'}.",
                entry, *([observed] if observed else []))
        else:
            row("STRUCT-01", "pass", f"Found the required entry {entry}.", entry)
        if module_gap:
            row("STRUCT-03", "unknown", f"Cannot resolve {name} from {container}: {module_gap}", container)
        elif name in active or not gap:
            connected = source == entry
            reason = (f"Library {library} compiles {entry} as the {name} source module." if connected else
                      f"Connect the {name} module to {entry} in {library}. Observed {observed or 'no active resource module'}.")
            row("STRUCT-03", "pass" if connected else "violation", reason, entry, *([observed] if observed else []))
        try:
            status, reason = discover(root, package, workspace, companion, command, flags, env,
                                      folder / "discovery" / name, timeout, receipts)
        except (OSError, ValueError) as error:
            status, reason = "unknown", f"Cannot discover tests at {companion}: {error}"
        row("STRUCT-02", status, reason, companion)
        if source == entry and status == "pass":
            examples.append({"entry": str(entry), "companion": str(companion), "module": f"{name} in {library}"})
    if not names and not gap:
        for rule in LAYOUT["rules"]:
            row(rule["id"], "pass", f"Verified empty scope at {resources} in library {library}.", library)
    report = folder / "observations.json"
    save(report, {"rows": rows, "examples": examples})
    artifacts[str(report)] = file_hash(report)
    for receipt in receipts:
        artifacts.update(receipt["artifacts"])
    return {"status": "pass", "reason": "Read Cargo library and test observations.", "cargo_receipts": receipts,
            "duty_report": {"path": str(report), "artifacts": artifacts}}


def guidance(root, selection, env, binding, options, timeout, *, location=None):
    parent = Path(selection["scope"]["resources"])
    # The pattern remains available when tools are missing on a new package.
    member_dir = next((p for p in (parent, *parent.parents) if (root / p / "Cargo.toml").is_file()), Path("."))

    def guide(directory):
        entry, companion = paths(parent / "<resource>", directory)
        sample, test = paths(parent / LAYOUT["example_resource"], directory)
        return {"entry": str(entry), "companion": str(companion), "helpers": LAYOUT["helpers"],
                "example": {"source": "packaged", "entry": str(sample), "companion": str(test)}}
    result = guide(member_dir)
    with guidance_workspace("wbc-cargo-guidance-", location, root=root) as folder:
        work = folder / "work"
        copy_inputs(root, work, binding["source"], "rust")
        restore_directories(work, binding["resource_directories"])
        guidance_env = {**env, "TMPDIR": str(folder)}
        try:
            require(binding["tools"].get("cargo", {}).get("available"), "Cargo is unavailable for member discovery")
            scope, _ = cargo_scope(work, guidance_env, binding["tools"], options, folder / "scope", timeout)
            _, member_dir, _ = member(scope, parent)
            result = guide(member_dir)
            if not binding["resource_directories"]:
                return result
            checked = evaluate(work, selection, guidance_env, binding["tools"], options, folder, timeout, scope=scope)
            require(checked["status"] == "pass", checked["reason"])
            from ...rulesets.evidence import verified_output
            examples = json.loads(verified_output(checked["duty_report"], "path"))["examples"]
            if examples:
                after = inventory(work, "rust")
                if "Cargo.lock" not in binding["source"] and after.get("Cargo.lock", {}).get("kind") != "symlink":
                    after.pop("Cargo.lock", None)
                if (after == binding["source"] == inventory(root, "rust") and
                        directories(work, selection) == binding["resource_directories"] == directories(root, selection)):
                    result["example"] = {"source": "local", **examples[0]}
        except (ValueError, OSError, KeyError) as error:
            result["scope_gap"] = str(error)
    return result
