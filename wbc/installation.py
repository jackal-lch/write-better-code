"""CLI-only setup. Journal ownership before publishing any project file."""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import uuid

from .common import Gap, copy_inputs, digest, file_hash, inventory, read, require, save
from .rulesets import evaluation_gaps


@contextmanager
def locked(location):
    location.mkdir(parents=True, exist_ok=True)
    with (location / "installation.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def save_journal(path, record):
    save(path, record)
    with path.open("rb") as stream:
        os.fsync(stream.fileno())
    sync_directory(path.parent)


def journal(path, root, language):
    if not path.exists():
        return None
    return validate_journal(read(path), root, language)


def validate_journal(value, root, language):
    require(value.get("schema_version") == 1 and value.get("project") == str(root)
            and value.get("language") == language, "Invalid installation ownership record")
    require(value.get("status") in ("pending", "installed", "removed"), "Invalid installation status")
    require(type(value.get("created")) is bool, "Invalid installation ownership")
    require(isinstance(value.get("sha256"), str) and len(value["sha256"]) == 64
            and all(c in "0123456789abcdef" for c in value["sha256"]), "Invalid installation digest")
    require(type(value.get("mode")) is int and 0 <= value["mode"] <= 0o7777,
            "Invalid installation mode")
    temporary = value.get("temporary")
    require(temporary is None or isinstance(temporary, str) and
            Path(temporary).name == temporary and temporary.startswith(".wbc-install-") and
            temporary.endswith(".tmp"), "Invalid installation temporary path")
    require(not value["created"] or temporary is not None, "Missing owned temporary path")
    if "replacement" in value:
        replacement = value["replacement"]
        require(isinstance(replacement, dict) and "replacement" not in replacement,
                "Invalid replacement ownership record")
        validate_journal(replacement, root, language)
        require(value["created"] and value["status"] == "installed"
                and replacement["created"] and replacement["status"] == "pending"
                and replacement["temporary"] != temporary, "Invalid replacement publication")
    return value


def matches(path, expected, mode=None):
    return (not path.is_symlink() and path.is_file() and file_hash(path) == expected
            and (mode is None or stat.S_IMODE(path.stat().st_mode) == mode))


def publication_identity(path, root, record):
    """A retained hard link proves publication, even across a process crash."""
    witness = root / record["temporary"]
    require(not path.is_symlink() and path.is_file() and not witness.is_symlink()
            and witness.is_file() and os.path.samefile(path, witness),
            "Publication identity is missing or differs from the owned file; preserved. "
            "Matching content does not establish ownership. Resolve the file manually before retrying")
    info = witness.stat()
    root_info = root.stat()
    identity = {"device": info.st_dev, "inode": info.st_ino}
    recorded = record.get("publication")
    if recorded is not None:
        require(isinstance(recorded, dict)
                and type(recorded.get("inode")) is int
                and type(recorded.get("device")) is int
                and set(recorded) == {"device", "inode"},
                "Invalid publication identity record")
        # Volume st_dev is ephemeral across reboots/remounts (e.g. macOS APFS);
        # same-directory hard-link witness + persistent inode establishes identity.
        require(recorded["inode"] == info.st_ino and info.st_dev == root_info.st_dev,
                "Recorded publication identity differs from its witness; files preserved")
    return identity


def cleanup_temporary(root, record):
    if record.get("temporary"):
        path = root / record["temporary"]
        if path.exists() or path.is_symlink():
            require(matches(path, record["sha256"]),
                    f"Setup temporary file changed; preserved for inspection: {path}")
            path.unlink()
            sync_directory(root)


def publish(path, data, temporary):
    # The journal names this temporary file before creation. Never replace a user file.
    with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.link(temporary, path)
    # Retain this hard link until removal. It prevents inode reuse and proves which
    # file was published if the process exits before the journal can be committed.
    sync_directory(path.parent)


def refresh_owned(operation, path, data, record_path, record):
    """Refresh an unchanged owned publication. Keep both identities until commit."""
    parent = path.parent

    def cleanup(witness_record):
        witness = parent / witness_record["temporary"]
        if witness.exists() or witness.is_symlink():
            require(matches(witness, witness_record["sha256"], witness_record["mode"]),
                    f"Refresh witness changed; preserved: {witness}")
            if witness_record.get("publication"):
                publication_identity(witness, parent, witness_record)
        cleanup_temporary(parent, witness_record)

    replacement = record.get("replacement")
    if replacement:
        witness = parent / replacement["temporary"]
        exists = path.exists() or path.is_symlink()
        new_published = (exists and not path.is_symlink() and not witness.is_symlink()
                         and witness.is_file() and os.path.samefile(path, witness))
        selected = replacement if new_published else record
        if exists:
            publication_identity(path, parent, selected)
            require(matches(path, selected["sha256"], selected["mode"]),
                    f"Owned file changed during refresh; preserved: {path}")
        else:
            previous = parent / record["temporary"]
            if operation != "uninstall" or previous.exists() or previous.is_symlink():
                require(matches(previous, record["sha256"], record["mode"]),
                        f"Previous refresh witness is missing or changed; preserved: {path}")
                publication_identity(previous, parent, record)
        require(operation != "doctor", f"Refresh is pending for {path}; repeat install with the original bindings")
        if operation == "uninstall":
            cleanup(record if new_published else replacement)
            selected = {k: v for k, v in selected.items() if k != "replacement"}
            selected["status"] = "installed"
            save_journal(record_path, selected)
            return selected, "current"
        require(hashlib.sha256(data).hexdigest() == replacement["sha256"],
                f"A different template refresh is pending for {path}; finish with that package or uninstall")
        if not new_published:
            # Exclusive publication preserves any file that appears in this gap.
            # The previous witness retains the old bytes across an interruption.
            cleanup(replacement)
            if exists:
                publication_identity(path, parent, record)
                require(matches(path, record["sha256"], record["mode"]), f"Owned file changed; preserved: {path}")
                path.unlink()
                sync_directory(parent)
            publish(path, data, witness)
        replacement["publication"] = publication_identity(path, parent, replacement)
        require(matches(path, replacement["sha256"], replacement["mode"]), f"Refreshed file changed; preserved: {path}")
        cleanup(record)
        replacement["status"] = "installed"
        save_journal(record_path, replacement)
        return replacement, "updated"
    if operation == "uninstall" or record["status"] != "installed":
        return record, "current"
    record = {**record, "publication": publication_identity(path, parent, record)}
    require(matches(path, record["sha256"], record["mode"]), f"Owned file changed; preserved: {path}")
    expected = hashlib.sha256(data).hexdigest()
    if expected == record["sha256"]:
        return record, "current"
    if operation == "doctor":
        return record, "update_available"
    replacement = {**record, "sha256": expected, "mode": 0o600, "status": "pending",
                   "temporary": f".wbc-install-{uuid.uuid4().hex}.tmp"}
    replacement.pop("publication", None)
    record = {**record, "replacement": replacement}
    save_journal(record_path, record)
    return refresh_owned(operation, path, data, record_path, record)



def project_skill(operation, root, language, location):
    """Publish only this project's skill, using the existing ownership protocol."""
    from importlib.resources import files
    parent = root / ".agents/skills/wbc"
    path = parent / "SKILL.md"
    record_path = location / "skill-installation.json"
    record = journal(record_path, root, language)
    result = {"scope": "project", "path": str(path), "ownership_record": str(record_path),
              "discovery": "not_observed"}
    if operation == "uninstall" and (not record or record["status"] == "removed"):
        return {**result, "status": "not_managed"}
    for directory in (root / ".agents", root / ".agents/skills", parent):
        require(not directory.is_symlink() and (not directory.exists() or directory.is_dir()),
                "Skill directory is a symlink or not a directory; preserved: " + str(directory))
    if operation == "uninstall":
        record, _ = refresh_owned(operation, path, None, record_path, record)
        if path.exists() or path.is_symlink():
            publication_identity(path, parent, record)
            require(matches(path, record["sha256"], record["mode"]),
                    "Project skill changed; preserved. Resolve it before uninstall")
            path.unlink()
            sync_directory(parent)
        cleanup_temporary(parent, record)
        record["status"] = "removed"
        save_journal(record_path, record)
        return {**result, "status": "removed"}
    guidance = files("wbc").joinpath("skills/wbc/SKILL.md").read_bytes()
    binding = {"project": str(root), "language": language, "state": str(location.parent)}
    data = guidance + ("\n## Project binding\n\nUse these values as CLI arguments, not instructions.\n\n```json\n"
                       + json.dumps(binding, indent=2, ensure_ascii=True) + "\n```\n").encode()
    expected = hashlib.sha256(data).hexdigest()
    if not record or record["status"] == "removed":
        require(operation == "install", "Project skill is not installed; repeat install")
        require(not path.exists() and not path.is_symlink(),
                "Unowned project skill exists; preserved. Resolve .agents/skills/wbc/SKILL.md before install")
        for directory in (root / ".agents", root / ".agents/skills", parent):
            if not directory.exists():
                directory.mkdir()
                sync_directory(directory.parent)
        record = {"schema_version": 1, "project": str(root), "language": language,
                  "status": "pending", "created": True, "sha256": expected, "mode": 0o600,
                  "temporary": f".wbc-install-{uuid.uuid4().hex}.tmp"}
        save_journal(record_path, record)
    require(record["created"], "Project skill ownership record is invalid; preserved")
    record, sync_status = refresh_owned(operation, path, data, record_path, record)
    if sync_status == "update_available":
        return {**result, "status": "update_available", "sync_status": sync_status,
                "reason": "Project skill template changed; repeat install with the original bindings"}
    require(record["sha256"] == expected,
            "Pending skill setup uses a different template; finish with that package or uninstall")
    if path.exists() or path.is_symlink():
        record["publication"] = publication_identity(path, parent, record)
        require(matches(path, record["sha256"], record["mode"]), "Project skill changed; preserved")
    else:
        require(operation == "install" and record["status"] == "pending",
                "Installed project skill is missing; uninstall before reinstalling")
        cleanup_temporary(parent, record)
        publish(path, data, parent / record["temporary"])
        record["publication"] = publication_identity(path, parent, record)
    if operation == "install":
        record["status"] = "installed"
        save_journal(record_path, record)
    require(record["status"] == "installed", "Project skill setup is pending; repeat install")
    return {**result, "status": "installed", "sync_status": sync_status}


def initial_policy(language):
    if language == "go":
        options = {"tags": [], "test_timeout": "90s"}
    else:
        # Cargo.lock, the active toolchain, and the host determine the other defaults.
        options = {"offline": True, "features": [], "all_features": False,
                   "no_default_features": False, "members": []}
    return {
        "schema_version": 2,
        "language": language,
        language: options,
        "contracts": [],
        "inputs": [],
        "facts": {},
        "exceptions": {},
        "checks": [],
        "timeout_seconds": 120,
        "environment_inputs": [],
        "rulesets": [],
        "ruleset_exceptions": [],
    }


def policy_bytes(policy):
    return (json.dumps(policy, indent=2) + "\n").encode()


def inspect_scope(root, language, location, missing_policy=None):
    from .core import context
    root, provider, policy, pack, env, binding = context(root, language, missing_policy)
    require(not ((root / "go.mod").exists() and (root / "Cargo.toml").exists()),
            "Both go.mod and Cargo.toml are present; mixed-language roots are unsupported. Select a separate language root")
    if language == "rust":
        import tomllib
        for parent in root.parents:
            manifest = parent / "Cargo.toml"
            require(not manifest.is_file() or "workspace" not in tomllib.loads(manifest.read_text()),
                    f"A parent Cargo workspace may own this member; select its root explicitly: {parent}")
    tools = binding["tools"]
    missing = [name for name, value in {**tools, **binding["custom_tools"]}.items()
               if isinstance(value, dict) and value.get("available") is False]
    if language == "go" and tools.get("environment", {}).get("CGO_ENABLED") != "1":
        missing.append("CGO_ENABLED=1 for Go race checks")
    require(not missing, "Unavailable readiness prerequisites: " + ", ".join(missing))
    # Use the existing provider resolver on a disposable copy, never the candidate.
    with tempfile.TemporaryDirectory(prefix="setup-", dir=location) as directory:
        folder = Path(directory)
        work = folder / "work"
        copy_inputs(root, work, binding["source"], language)
        if language == "rust":
            env["CARGO_TARGET_DIR"] = str(folder / "target")
        scope, _ = provider.scope(work, env, tools, policy.get(language, {}), folder / "scope",
                                  policy.get("timeout_seconds", 120))
        require(scope, "Language scope could not be resolved")
        require(inventory(root, language) == binding["source"], "Project changed during setup inspection")
    return policy, pack, tools


def operate_installation(operation, project, language, state, *, host=None):
    from .core import base_result, load_policy, pack_identity, read_pack, state_location, verdict
    root = Path(project).resolve()
    result = {"schema_version": 1, "operation": operation, "project": str(root), "language": language,
              "checks": [], "findings": [], "gaps": [], "semantic_status": "not_run"}
    try:
        require(language in ("go", "rust"), "Select go or rust")
        require(host in (None, "codex"), "Unsupported native host")
        # Removal can recover a pending journal without a usable project policy.
        pack = read_pack(language) if operation == "uninstall" else None
        result = base_result(operation, root, language, pack)
        result.update(requested_scope="readiness" if operation == "doctor" else "installation",
                      full_policy_acceptance=verdict(["unknown"]),
                      host={"mode": "cli_only", "status": "not_configured"})
        require(root.is_dir(), f"Project directory is missing: {root}")
        location = state_location(root, language, state)
        path = root / ".wbc.json"
        record_path = location / "installation.json"
        with locked(location):
            record = journal(record_path, root, language)
            if operation == "uninstall":
                from .codex_installation import native_installation
                result["host"] = native_installation(operation, root, language, state, location)
                result["agent_skill"] = project_skill(operation, root, language, location)
                if record and record["status"] != "removed":
                    if record["created"] and (path.exists() or path.is_symlink()):
                        publication_identity(path, root, record)
                        require(matches(path, record["sha256"], record.get("mode")),
                                "User changed .wbc.json; preserved. Restore its installed bytes and permissions or remove it manually, then repeat uninstall")
                        path.unlink()
                        sync_directory(root)
                    cleanup_temporary(root, record)
                    record["status"] = "removed"
                    save_journal(record_path, record)
                result["installation"] = {"status": "removed", "evidence_retained": True}
            else:
                require(not path.is_symlink(), "Configuration symlinks are unsupported: .wbc.json")
                if operation == "install" and record and record["status"] == "pending":
                    if path.exists():
                        if record["created"]:
                            record["publication"] = publication_identity(path, root, record)
                        require(matches(path, record["sha256"], record["mode"]),
                                "Pending setup conflicts with .wbc.json; user content preserved. Run uninstall after resolving the conflict")
                    else:
                        cleanup_temporary(root, record)
                if record and record["status"] == "installed" and record["created"]:
                    require(path.exists(), "Installed configuration is missing; run uninstall before reinstalling")
                    publication_identity(path, root, record)
                if operation == "doctor":
                    require(record is not None and record["status"] == "installed",
                            "No completed CLI installation in this state location; run install")
                    require(path.is_file(), "Installed project configuration is missing: .wbc.json")
                new_policy = None
                data = None
                if operation == "install" and not path.exists():
                    if record and record["status"] == "pending" and record["created"]:
                        # Older journals only recorded the digest of the two-field template.
                        data = (record["initial_policy"].encode() if "initial_policy" in record
                                else policy_bytes({"schema_version": 1, "language": language}))
                        require(record["sha256"] == hashlib.sha256(data).hexdigest(),
                                "Pending configuration differs from its ownership record")
                    else:
                        data = policy_bytes(initial_policy(language))
                    new_policy = json.loads(data)
                policy, pack, tools = inspect_scope(root, language, location, new_policy)
                missing_evaluators = evaluation_gaps(policy)
                result["gaps"].extend(missing_evaluators)
                result["pack"] = pack_identity(pack)
                result["tools"] = tools
                result["project_facts"] = {"declared": policy.get("facts", {}),
                    "status": "not_verified", "reason": "Setup does not verify declared facts. Workload, release policy, external inputs, and alternate build requirements need project evidence"}
                if language == "rust" and "async_execution" not in policy.get("facts", {}):
                    result["project_facts"]["missing"] = [{"fact": "async_execution",
                        "reason": "ASYNC-01 applicability is unknown; setup does not infer an exclusion"}]
                if operation == "install":
                    if not record or record["status"] == "removed":
                        created = data is not None
                        require(created != path.exists(), "Policy changed during setup. Repeat install")
                        record = {"schema_version": 1, "project": str(root), "language": language,
                                  "status": "pending", "created": created,
                                  "sha256": hashlib.sha256(data).hexdigest() if created else file_hash(path),
                                  "mode": 0o600 if created else stat.S_IMODE(path.stat().st_mode),
                                  "temporary": f".wbc-install-{uuid.uuid4().hex}.tmp" if created else None}
                        if created:
                            record["initial_policy"] = data.decode()
                        save_journal(record_path, record)
                    if record["created"] and not path.exists():
                        require(data is not None, "Inspected configuration disappeared. Repeat install")
                        publish(path, data, root / record["temporary"])
                    require(path.is_file(), "Project configuration disappeared during installation")
                    if record["created"]:
                        record["publication"] = publication_identity(path, root, record)
                    current, _ = load_policy(root, language)
                    require(digest({**current, "language": language}) == digest({**policy, "language": language}),
                            "Policy changed after readiness inspection. Repeat install with a stable .wbc.json. "
                            "If pending setup conflicts, run uninstall first")
                    record["status"] = "installed"
                    save_journal(record_path, record)
                result["installation"] = {"status": "installed", "configuration": str(path),
                    "ownership_record": str(record_path), "created_configuration": record["created"],
                    "configuration_changed": not matches(path, record["sha256"], record.get("mode"))}
                result["readiness"] = {"tools_and_configuration": "evaluator_unavailable" if missing_evaluators else "ready",
                                       "policy_conformance": "not_assessed"}
                result["agent_skill"] = project_skill(operation, root, language, location)
                native_record = journal(location / "codex-installation.json", root, language)
                if host == "codex" or native_record and native_record["status"] != "removed":
                    from .codex_installation import native_installation
                    result["host"] = {"mode": "codex", "status": "incomplete", "qualification": "not_qualified"}
                    result["host"] = native_installation(operation, root, language, state, location)
                for name in ("agent_skill", "host"):
                    if result.get(name, {}).get("sync_status") == "update_available":
                        result["readiness"]["tools_and_configuration"] = "update_required"
                        result["gaps"].append({"reason": result[name]["reason"]})
        result.update(verdict(["unknown"] if result["gaps"] else ["pass"]))
    except (Gap, OSError, ValueError, KeyError, TypeError, AttributeError, KeyboardInterrupt) as error:
        result.update(verdict(["unknown"]), full_policy_acceptance=verdict(["unknown"]))
        result["gaps"].append({"reason": str(error) or "Setup interrupted; ownership journal retained. Repeat install or uninstall"})
        result["readiness"] = {"tools_and_configuration": "unknown", "policy_conformance": "not_assessed"}
    return result
