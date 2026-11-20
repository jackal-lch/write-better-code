"""Cargo workspace semantics. No Go scope or host workflow is imported."""
import json
import os
from pathlib import Path
import re
import tomllib

from ...common import execution_reason, executable, keys, output, probe, require, run, strings, supported

ACTIONS = ("format", "clippy", "tests")
MAPPING = {"format": ["API-01"], "clippy": [],
           "tests": ["DEP-01", "TEST-01", "TEST-02", "DOC-01"]}
LINT_RULES = {"missing_docs": ["DOC-01"], "clippy::cast_possible_truncation": ["TYPE-02"]}
ENVIRONMENT = ("PATH", "RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTDOCFLAGS", "RUSTUP_TOOLCHAIN",
               "CARGO_HOME", "RUSTUP_HOME", "CC", "CXX", "AR", "PKG_CONFIG_PATH", "RUSTC_BOOTSTRAP")


def validate(root, files, options):
    keys(options, ["toolchain", "locked", "offline", "features", "all_features", "no_default_features", "target", "members"])
    require("Cargo.toml" in files, "Select a Cargo workspace or package root with Cargo.toml")
    for name in ("locked", "offline", "all_features", "no_default_features"):
        require(name not in options or type(options[name]) is bool, f"Rust {name} must be boolean")
    for name in ("features", "members"):
        require(strings(options.get(name, [])), f"Rust {name} must be a list of names")
    for name in ("toolchain", "target"):
        require(name not in options or isinstance(options[name], str) and options[name] and not options[name].startswith("-"), f"Invalid Rust {name}")
    require(not (options.get("all_features") and options.get("features")), "Choose all_features or explicit features")
    cargo_home = Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")).expanduser()
    for directory in (root, *root.parents, cargo_home):
        for name in (".cargo/config", ".cargo/config.toml") if directory != cargo_home else ("config", "config.toml"):
            require(not (directory / name).exists(), f"Cargo configuration is unsupported in D1: {directory / name}")
    for name in files:
        if Path(name).name != "Cargo.toml":
            continue
        manifest = tomllib.loads((root / name).read_text())
        def inspect(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key == "path" and isinstance(child, str):
                        resolved = (root / name).parent / child
                        require(resolved.resolve().is_relative_to(root), f"External Cargo path is unsupported: {name}: {child}")
                    inspect(child)
            elif isinstance(value, list):
                for child in value:
                    inspect(child)
        inspect(manifest)


def environment(base, options):
    # Arbitrary Cargo environment settings can change undisclosed build inputs.
    forbidden = [k for k in base if k.startswith("CARGO_") and k not in ("CARGO_HOME", "CARGO_TERM_COLOR")]
    forbidden += [k for k in ("RUSTC", "RUSTDOC", "RUSTFMT", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER") if base.get(k)]
    require(not forbidden, "Unsupported Rust environment overrides: " + ", ".join(sorted(forbidden)))
    return {**base, **({"RUSTUP_TOOLCHAIN": options["toolchain"]} if "toolchain" in options else {}),
            "CARGO_TERM_COLOR": "never"}


def identities(root, env, options):
    tools = {}
    rustup = executable("rustup", env)
    if rustup["available"]:
        selected = probe([rustup["path"], "show", "active-toolchain"], root, env).split()[0]
        tools["toolchain"] = selected
        for name in ("cargo", "rustc", "rustdoc", "cargo-fmt", "rustfmt", "cargo-clippy", "clippy-driver"):
            try:
                path = probe([rustup["path"], "which", "--toolchain", selected, name], root, env)
                tools[name] = executable(path, env)
            except ValueError as error:
                tools[name] = {"available": False, "reason": str(error)}
    else:
        for name in ("cargo", "rustc", "rustdoc", "cargo-fmt", "rustfmt", "cargo-clippy", "clippy-driver"):
            tools[name] = executable(name, env)
    for name in ("cargo", "rustc"):
        if tools[name]["available"]:
            tools[name]["version"] = probe([tools[name]["path"], "--version"], root, env)
    return tools


def flags(root, options):
    return (["--locked"] if options.get("locked", (root / "Cargo.lock").exists()) else []) + (["--offline"] if options.get("offline", True) else [])


def build_flags(root, options):
    argv = flags(root, options)
    for option in ("all_features", "no_default_features"):
        if options.get(option):
            argv += ["--" + option.replace("_", "-")]
    if options.get("features"):
        argv += ["--features", ",".join(options["features"])]
    if options.get("target"):
        argv += ["--target", options["target"]]
    return argv


def scope(root, env, tools, options, folder, timeout):
    if not tools["cargo"]["available"]:
        return {}, []
    receipt = run([tools["cargo"]["path"], "metadata", "--format-version", "1", "--no-deps", *flags(root, options)],
                  root, env, folder / "metadata", timeout)
    require(receipt["status"] == "completed" and receipt["exit_code"] == 0,
            "Cargo metadata unavailable: " + execution_reason(receipt))
    metadata = json.loads(Path(receipt["stdout"]).read_text())
    supported(Path(metadata["workspace_root"]).resolve() == root, "Select the Cargo workspace root, not an inherited member root")
    members = set(metadata["workspace_members"])
    packages = [p for p in metadata["packages"] if p["id"] in members]
    require(packages, "No Cargo workspace members")
    for package in packages:
        supported(Path(package["manifest_path"]).is_relative_to(root), "External Cargo workspace member is unsupported")
        supported(all(Path(t["src_path"]).is_relative_to(root) for t in package["targets"]), "External Cargo target source is unsupported")
    supported(not set(options.get("members", [])) - {p["name"] for p in packages}, "Unknown Cargo member selection")
    return {"metadata": metadata, "selection": options.get("members") or "workspace",
            "features": options.get("features", []), "all_features": options.get("all_features", False),
            "no_default_features": options.get("no_default_features", False), "target": options.get("target", "host"),
            "locked": "--locked" in flags(root, options), "offline": options.get("offline", True),
            "limits": "Only this feature/target selection is checked. Async, MSRV, release policy, and build-script external inputs need project evidence."}, [receipt]


def execute(action, root, files, env, tools, options, folder, timeout):
    names = {"format": ["cargo", "cargo-fmt", "rustfmt"],
             "clippy": ["cargo", "rustc", "cargo-clippy", "clippy-driver"],
             "tests": ["cargo", "rustc", "rustdoc"]}[action]
    missing = [n for n in names if not tools.get(n, {}).get("available")]
    if missing:
        return {"status": "unknown", "reason": "Unavailable Rust tools: " + ", ".join(missing)}
    argv = [tools["cargo"]["path"]]
    if action == "format":
        argv += ["fmt", "--all", "--", "--check"]
    else:
        argv += ["clippy" if action == "clippy" else "test"]
        if options.get("members"):
            for name in options["members"]:
                argv += ["--package", name]
        else:
            argv += ["--workspace"]
        if action == "clippy":
            argv += ["--all-targets"]
        argv += build_flags(root, options)
        argv += ["--message-format=json"]
        if action == "clippy":
            argv += ["--", "-D", "warnings"]
    receipt = run(argv, root, env, folder / "command", timeout)
    text = output(receipt)
    messages = []
    if action != "format":
        for line in Path(receipt["stdout"]).read_text(errors="replace").splitlines():
            try:
                row = json.loads(line)
                if isinstance(row, dict) and row.get("reason") == "compiler-message" and isinstance(row.get("message"), dict):
                    messages.append(row["message"])
            except ValueError:
                continue
    diagnostics = []
    for message in messages:
        code = message.get("code")
        code = code.get("code") if isinstance(code, dict) else None
        code = code if isinstance(code, str) else None
        spans = message.get("spans", [])
        locations = []
        for span in spans if isinstance(spans, list) else []:
            if (isinstance(span, dict) and span.get("is_primary") is True
                    and isinstance(span.get("file_name"), str)
                    and type(span.get("line_start")) is int and span["line_start"] > 0
                    and type(span.get("column_start")) is int and span["column_start"] > 0):
                locations.append(f"{span['file_name']}:{span['line_start']}:{span['column_start']}")
        diagnostics.append({"code": code, "level": message.get("level"),
                            "message": message.get("message", ""), "locations": locations,
                            "rule_ids": LINT_RULES.get(code, [])})
    status = "unknown"
    if receipt["status"] == "completed":
        if receipt["exit_code"] == 0:
            status = "pass"
        elif action == "format" and ("Diff in " in text or re.search(r"error:.*\n\s*--> .*\.rs:\d+", text)):
            status = "violation"
        elif action != "format":
            if any(d.get("level") == "error" and d.get("spans") for d in messages) or "test result: FAILED" in text or "doctest failed" in text:
                status = "violation"
    return {"status": status, "reason": "Checker reported a source failure" if status == "violation" else
            "Check passed for the recorded scope" if status == "pass" else execution_reason(receipt),
            "receipt": receipt, "diagnostics": diagnostics,
            "input_scope": {"manifest": "Cargo.toml", "selection": options,
            "limits": "Cargo metadata records targets and features. Tool success does not establish semantic duties or other build configurations."}}
