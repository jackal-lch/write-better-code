"""Owned Codex setup and refresh. Never edit unowned hooks or native trust."""
import json
import os
import hashlib
from pathlib import Path
import shlex
import sys
import subprocess
import uuid

from .common import digest, executable, require
from .installation import (cleanup_temporary, journal, matches, publication_identity,
                           publish, refresh_owned, save_journal, sync_directory)

EVENTS = ("SessionStart", "UserPromptSubmit", "PostToolUse", "Stop", "Interrupt")
SUPPORTED_VERSIONS = ("0.167.2", "0.169.0")


def native_interface():
    tool = executable("codex", os.environ)
    require(tool["available"], "Codex is unavailable; use the CLI-only installation")
    try:
        result = subprocess.run([tool["path"], "--version"], capture_output=True, text=True, timeout=5)
    except subprocess.TimeoutExpired as error:
        raise ValueError("Codex version inspection timed out; use explicit WBC CLI") from error
    version = result.stdout.strip()
    require(result.returncode == 0 and version in tuple("codex-cli " + value for value in SUPPORTED_VERSIONS),
            f"Unverified Codex lifecycle interface: {version or 'unavailable'}. Supported interfaces: {', '.join(SUPPORTED_VERSIONS)}; use explicit WBC CLI")
    return {"tool": tool, "version": version, "schema_inspection": version.removeprefix("codex-cli "), "native_delivery": "not_qualified"}


def hook_configuration(root, language, state):
    command = shlex.join([sys.executable, "-I", str(Path(__file__).with_name("codex.py")),
                          "--project", str(root), "--language", language,
                          "--state", str(Path(state or Path.home() / ".local/state/wbc").expanduser().resolve())])
    hooks = {}
    for event in EVENTS:
        handler = {"type": "command", "command": command,
                   "timeout": 3 if event == "Interrupt" else 600,
                   "statusMessage": "WBC: " + event}
        if event in ("SessionStart", "UserPromptSubmit", "PostToolUse"):
            handler["additionalContextLimit"] = 0
        hooks[event] = [{"hooks": [handler]}]
    return {"description": "WBC scoped deterministic feedback. Review with /hooks.", "hooks": hooks}


def native_installation(operation, root, language, state, location):
    """Caller holds the existing installation lock. A failed addition is recoverable."""
    path = root / ".codex/hooks.json"
    parent = path.parent
    record_path = location / "codex-installation.json"
    record = journal(record_path, root, language)
    if operation == "uninstall" and (not record or record["status"] == "removed"):
        return {"mode": "cli_only", "status": "not_configured"}
    result = {"mode": "codex", "qualification": "not_qualified", "model_receipt": "not_observed",
              "trust": "Review the project and exact hooks through Codex /hooks. WBC never approves trust.",
              "configuration": str(path), "ownership_record": str(record_path),
              "fallback": "Use wbc prepare, check --phase early/full, status, and explicit review."}
    require(not parent.is_symlink() and (not parent.exists() or parent.is_dir()),
            "Codex configuration directory is a symlink or not a directory; preserved")
    if operation == "uninstall":
        record, _ = refresh_owned(operation, path, None, record_path, record)
        if path.exists() or path.is_symlink():
            publication_identity(path, parent, record)
            require(matches(path, record["sha256"], record["mode"]),
                    "Codex hook file changed; preserved. Resolve it manually before uninstall")
            path.unlink()
            sync_directory(parent)
        cleanup_temporary(parent, record)
        # Leave the directory. It may contain other config, or have been replaced.
        record["status"] = "removed"
        save_journal(record_path, record)
        return {**result, "status": "removed", "evidence_retained": True}
    result["interface"] = native_interface()
    data = (json.dumps(hook_configuration(root, language, state), indent=2) + "\n").encode()
    expected = hashlib.sha256(data).hexdigest()
    sync_status = "current"
    if record and record["status"] != "removed":
        record, sync_status = refresh_owned(operation, path, data, record_path, record)
        if sync_status == "update_available":
            return {**result, "status": "update_available", "sync_status": sync_status,
                    "reason": "Codex hook template or runtime path changed; repeat install with the original bindings, then review /hooks"}
        require(record["sha256"] == expected,
                "Pending Codex setup uses a different template; finish with that package or uninstall")
        if path.exists() or path.is_symlink():
            record["publication"] = publication_identity(path, parent, record)
            require(matches(path, record["sha256"], record["mode"]), "Codex hook file changed; preserved")
            if operation == "install":
                record["status"] = "installed"
                save_journal(record_path, record)
        else:
            require(operation == "install" and record["status"] == "pending",
                    "Installed Codex hooks are missing; uninstall before reinstalling")
            cleanup_temporary(parent, record)
    elif operation == "install":
        require(not path.exists() and not path.is_symlink(),
                "Unowned .codex/hooks.json exists; preserved. Automatic merging is unsupported. Use the CLI fallback or resolve the hook path manually")
        parent.mkdir(exist_ok=True)
        sync_directory(root)
        record = {"schema_version": 1, "project": str(root), "language": language,
                  "status": "pending", "created": True, "sha256": expected, "mode": 0o600,
                  "temporary": f".wbc-install-{uuid.uuid4().hex}.tmp"}
        save_journal(record_path, record)
    else:
        require(False, "No completed Codex installation; run install --host codex")
    if operation == "install" and not path.exists():
        publish(path, data, parent / record["temporary"])
        record["publication"] = publication_identity(path, parent, record)
        record["status"] = "installed"
        save_journal(record_path, record)
    require(record["status"] == "installed", "Codex installation is pending; repeat install --host codex")
    return {**result, "status": "configured_unqualified", "sync_status": sync_status,
            "definition_hash": digest(hook_configuration(root, language, state))}
