"""One callable evidence and verdict path for the CLI and future host adapters."""
from importlib.resources import files as resources
import os
from pathlib import Path
import re
import uuid

from .common import (Gap, UnsupportedScope, copy_inputs, execution_reason, digest, executable, file_hash, inventory, keys,
                     output, read, require, run, save, strings)
from .providers import PROVIDERS

SCHEMA_VERSION = 1


def verdict(statuses, valid=True):
    """Apply the architecture table once, within the caller's requested scope."""
    if not valid:
        return {"verdict": "incomplete", "exit_code": 2, "assessment_complete": False}
    complete = all(s in ("pass", "excluded", "violation") for s in statuses)
    if "violation" in statuses:
        return {"verdict": "failed", "exit_code": 1, "assessment_complete": complete}
    if not complete:
        return {"verdict": "incomplete", "exit_code": 2, "assessment_complete": False}
    return {"verdict": "passed", "exit_code": 0, "assessment_complete": True}


def load_policy(root, language):
    path = root / ".wbc.json"
    raw = read(path) if path.exists() else {"schema_version": 1}
    keys(raw, ["schema_version", "language", "contracts", "inputs", "facts", "exceptions", "go", "rust",
               "timeout_seconds", "environment_inputs", "checks", "review"])
    require(raw.get("schema_version") == 1, "Unsupported .wbc.json schema_version")
    require(raw.get("language", language) == language, "Selected language differs from .wbc.json")
    other = "rust" if language == "go" else "go"
    require(other not in raw, f"Unexpected {other} configuration in {language} scope")
    for name in ("contracts", "inputs", "environment_inputs"):
        require(strings(raw.get(name, [])), f"Invalid {name}")
    for name in ("contracts", "inputs"):
        for value in raw.get(name, []):
            path = root / value
            require(not Path(value).is_absolute() and path.resolve().is_relative_to(root) and path.is_file(),
                    f"Declared {name} must be existing project files: {value}")
    timeout = raw.get("timeout_seconds", 120)
    require(type(timeout) in (int, float) and 0 < timeout <= 3600, "Invalid timeout_seconds")
    require(isinstance(raw.get("facts", {}), dict), "facts must be an object")
    require(isinstance(raw.get("exceptions", {}), dict), "exceptions must be an object")
    pack = read_pack(language)
    definitions = {r["id"]: r for r in pack["rules"]}
    for rid, exception in raw.get("exceptions", {}).items():
        require(rid in definitions, f"Unknown exception rule: {rid}")
        keys(exception, ["scope", "reason", "exclude"])
        require(exception.get("scope") == ".", "D1 exceptions must explicitly select the whole language root with scope '.'")
        require(isinstance(exception.get("reason"), str) and exception["reason"].strip(), "Exception needs a reason")
        require(exception.get("exclude") is True, "D1 exceptions support explicit rule exclusion only")
    checks = raw.get("checks", [])
    require(isinstance(checks, list), "checks must be a list")
    names = set(PROVIDERS[language].ACTIONS)
    for check in checks:
        keys(check, ["id", "argv", "phase", "rule_ids", "source_failure_codes"])
        name = check.get("id")
        require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name) and name not in names,
                "Custom check needs a unique id")
        names.add(name)
        require(isinstance(check.get("argv"), list) and check["argv"] and
                all(isinstance(a, str) and a for a in check["argv"]) and not check["argv"][0].startswith("-"), "Custom check needs argv")
        require(check.get("phase") in ("early", "full"), "Custom check needs early/full phase")
        require(strings(check.get("rule_ids")) and check["rule_ids"] and not set(check["rule_ids"]) - definitions.keys(), "Custom check needs baseline rule_ids")
        codes = check.get("source_failure_codes", [])
        require(isinstance(codes, list) and all(type(c) is int and 0 < c <= 125 for c in codes), "Invalid source_failure_codes")
    if "review" in raw:
        from .reviewer import configuration
        configuration(raw["review"])
    return raw, pack


def read_pack(language):
    import json
    return json.loads(resources(f"wbc.providers.{language}").joinpath("baseline.json").read_text())


def runtime_identity():
    root = Path(__file__).parent
    return {p.relative_to(root).as_posix(): file_hash(p) for p in root.rglob("*")
            if p.suffix in (".py", ".json")}


def context(project, language):
    root = Path(project).resolve()
    require(language in PROVIDERS, "Select go or rust")
    provider = PROVIDERS[language]
    files = inventory(root, language)
    policy, pack = load_policy(root, language)
    options = policy.get(language, {})
    provider.validate(root, files, options)
    env = provider.environment(os.environ, options)
    tools = provider.identities(root, env, options)
    if language == "rust" and tools.get("toolchain"):
        env["RUSTUP_TOOLCHAIN"] = tools["toolchain"]
        # Cargo subcommands must resolve to the same bound toolchain, not a PATH substitute.
        if tools["cargo"].get("available"):
            env["PATH"] = str(Path(tools["cargo"]["path"]).parent) + os.pathsep + env.get("PATH", "")
    custom_tools = {c["id"]: executable(str(root / c["argv"][0]) if "/" in c["argv"][0] and not Path(c["argv"][0]).is_absolute()
                                       else c["argv"][0], env) for c in policy.get("checks", [])}
    binding = {"project": str(root), "language": language, "source": files, "policy": digest(policy),
               "pack": digest(pack), "runtime": runtime_identity(), "tools": tools, "custom_tools": custom_tools,
               "environment": {k: digest(os.environ.get(k)) for k in sorted(set(provider.ENVIRONMENT) | set(policy.get("environment_inputs", [])))}}
    return root, provider, policy, pack, env, binding


def state_location(root, language, state):
    state = Path(state or Path.home() / ".local/state/wbc").expanduser().resolve()
    require(not state.is_relative_to(root) and not root.is_relative_to(state), "Evidence and project trees must be disjoint")
    return state / digest({"project": str(root), "language": language})


def base_result(operation, root, language, pack):
    return {"schema_version": SCHEMA_VERSION, "operation": operation, "project": str(root), "language": language,
            "pack": {"id": pack["id"], "version": pack["version"]}, "freshness": "current",
            "checks": [], "findings": [], "gaps": [], "semantic_status": "not_run",
            "delivery": {"status": "not_observed", "reason": "CLI output does not prove model receipt"},
            "usage": {"status": "not_applicable", "paid_calls": 0, "complete_total": None},
            "limits": ["Codex 0.167.2 delivery is qualified only for the separate Go and Rust roots in the D4 matrix.",
                       "Codex 0.169.0 deterministic lifecycle is verified for separate Go and Rust roots; real-model receipt and interpretation were not retested.",
                       "Uninterrupted compaction, other Codex versions, and remote/subagent lifecycle are not qualified.",
                       "Mixed-language aggregate acceptance is unsupported."]}


def obligations(pack, policy):
    rows = []
    for rule in pack["rules"]:
        exception = policy.get("exceptions", {}).get(rule["id"])
        rows.append({**rule, "pack_id": pack["id"], "pack_version": pack["version"], "scope": ".",
                     "semantic_status": "excluded" if exception else "not_run", "exception": exception,
                     "reason": "Explicit scoped project exception" if exception else
                     "Current semantic evidence is missing. Tools cover only mechanical subduties."})
    return rows


def resolve_result(result, policy, pack, provider, phase, valid=True):
    result["obligations"] = obligations(pack, policy)
    checks = result["checks"]
    statuses = [c["status"] for c in checks]
    statuses += ["unknown" for c in checks if c.get("scope_gap")]
    assessments = {r["id"]: r for r in result.get("semantic_assessments", [])}
    semantic_statuses = []
    for rule in result["obligations"]:
        row = assessments.get(rule["id"])
        if row is not None:
            rule["semantic_status"] = row["status"]
            rule["reason"] = row["reason"]
        semantic_statuses.append("pass" if rule["semantic_status"] in ("pass", "not_applicable", "excluded") else
                                 "violation" if rule["semantic_status"] == "violation" else "unknown")
    full_statuses = statuses + semantic_statuses
    if result.get("review_issues") or result.get("usage", {}).get("status") == "partial":
        full_statuses.append("unknown")
    if assessments:
        result["semantic_status"] = "violation" if "violation" in semantic_statuses else "unknown" if "unknown" in semantic_statuses else "pass"
        for row in assessments.values():
            if row["status"] == "violation":
                result["findings"].append({"kind": "semantic_violation", "pack_id": pack["id"], "pack_version": pack["version"],
                    "rule_ids": [row["id"]], "scope": ".", "locations": [f"{c['path']}:{c['line']}" for c in row["evidence"]],
                    "trigger": row["trigger"], "consequence": row["consequence"], "reason": row["reason"], "evidence": row["evidence"]})
            elif row["status"] == "unknown":
                result["gaps"].append({"rule_ids": [row["id"]], "reason": row["reason"], "missing_evidence": row["missing_evidence"]})
    expected = set(provider.ACTIONS) | {c["id"] for c in policy.get("checks", [])}
    if expected - {c["id"] for c in checks}:
        full_statuses.append("unknown")
        result["gaps"].append({"reason": "Full deterministic checks are missing", "checks": sorted(expected - {c["id"] for c in checks})})
    result["full_policy_acceptance"] = verdict(full_statuses, valid)
    if any(r["semantic_status"] == "not_run" for r in result["obligations"]):
        result["gaps"].append({"reason": "Semantic review has not run", "rule_ids": [r["id"] for r in result["obligations"] if r["semantic_status"] == "not_run"]})
    requested = full_statuses if result["operation"] in ("status", "review") else statuses
    if result["operation"] == "prepare":
        requested = ["pass"]
    result.update(verdict(requested, valid))
    result["requested_scope"] = "guidance" if result["operation"] == "prepare" else "full_policy" if result["operation"] in ("status", "review") else f"deterministic_{phase}"
    return result


def receipts_in(value):
    if isinstance(value, dict):
        if "artifacts" in value:
            yield value
        for key, child in value.items():
            if key != "artifacts":
                yield from receipts_in(child)
    elif isinstance(value, list):
        for child in value:
            yield from receipts_in(child)


def check_artifacts(record):
    for receipt in receipts_in(record):
        for path, expected in receipt["artifacts"].items():
            require(Path(path).is_file() and file_hash(path) == expected, "Evidence artifact is missing or changed: " + path)


def add_findings(result, pack):
    for check in result["checks"]:
        if check["status"] == "violation":
            receipt = check.get("receipt", {})
            text = output(receipt) if receipt else ""
            locations = re.findall(r"(?:\./)?[^\s:]+\.(?:go|rs):\d+(?::\d+)?", text)
            if check["id"] == "format" and result["language"] == "go":
                locations += [line.strip() for line in text.splitlines() if line.strip().endswith(".go")]
            work = receipt.get("cwd", "")
            locations = [str(Path(location).relative_to(work)) if work and Path(location).is_absolute() and Path(location).is_relative_to(work)
                         else location.removeprefix("./") for location in locations]
            finding = {"kind": "checker_source_failure", "check_id": check["id"],
                "pack_id": pack["id"], "pack_version": pack["version"], "rule_ids": check["rule_ids"], "scope": ".",
                "locations": sorted(set(locations)), "trigger": check["reason"],
                "consequence": "The requested deterministic scope failed. The coding agent owns repair or evidence-backed rebuttal.",
                "evidence": receipt.get("artifacts", {}), "limits": "This is a mechanical subduty result, not a full semantic rule assessment."}
            errors = [d for d in check.get("diagnostics", []) if d["level"] == "error"]
            if errors:
                for diagnostic in errors:
                    result["findings"].append({**finding, "diagnostic_code": diagnostic["code"],
                        "rule_ids": diagnostic["rule_ids"], "locations": diagnostic["locations"],
                        "trigger": diagnostic["message"] or check["reason"]})
            else:
                result["findings"].append(finding)
            if check.get("scope_gap"):
                result["gaps"].append({"check_id": check["id"], "rule_ids": check["rule_ids"], "reason": check["scope_gap"]})
        elif check["status"] == "unknown":
            result["gaps"].append({"check_id": check["id"], "rule_ids": check["rule_ids"], "reason": check["reason"]})


def operate(operation, project, language, *, phase="full", state=None, cancel=None, host=None):
    """Public callable surface. Returned exit_code is authoritative."""
    if operation in ("install", "doctor", "uninstall"):
        from .installation import operate_installation
        return operate_installation(operation, project, language, state, host=host)
    if operation == "review":
        from .review import review
        return review(project, language, state=state, cancel=cancel)
    result = None
    try:
        root, provider, policy, pack, env, binding = context(project, language)
        location = state_location(root, language, state)
        result = base_result(operation, root, language, pack)
        result.update(binding=binding, facts=policy.get("facts", {}),
                      required_facts=["Supported toolchain and targets", "Dependency and release policy",
                                      "Declared workload and relevant external build inputs"] + (["async_execution", "MSRV and feature matrix"] if language == "rust" else ["Build tags and cgo requirements"]),
                      contracts=policy.get("contracts", []), declared_inputs=policy.get("inputs", []),
                      configuration=policy)
        if language == "rust" and "async_execution" not in policy.get("facts", {}):
            result["gaps"].append({"rule_ids": ["ASYNC-01"], "reason": "Project fact async_execution is unknown; no exclusion is inferred"})
        if operation == "prepare":
            result["feedback_instructions"] = "Return rule, current location, trigger, consequence, and evidence. Keep unknown reasons visible. The coding agent owns repair. Prepared guidance is not model receipt."
            return resolve_result(result, policy, pack, provider, phase)
        if operation == "status":
            from .codex import status_observation
            native = status_observation(location, binding)
            if native is not None:
                result["native_integration"] = native
            pointer = location / "latest.json"
            require(pointer.is_file(), "No retained check evidence for this project and language")
            envelope = read(pointer)
            record = envelope["record"]
            require(envelope["sha256"] == digest(record) and record["schema_version"] == SCHEMA_VERSION,
                    "Invalid retained evidence record")
            require(record.get("freshness") == "current", "Retained run did not establish current evidence")
            require(record["binding"] == binding, "Source, policy, tools, configuration, environment, or runtime changed; evidence is stale")
            require(inventory(Path(record["snapshot"]), language) == binding["source"], "Retained snapshot is missing or changed")
            check_artifacts(record)
            result.update(language_scope=record.get("language_scope"), scope_receipts=record.get("scope_receipts", []),
                          checks=record["checks"], evidence_scope=record["evidence_scope"],
                          evidence_path=record["evidence_path"], snapshot=record["snapshot"])
            from .review import attach_current
            attach_current(result, location, binding)
            add_findings(result, pack)
            return resolve_result(result, policy, pack, provider, record["evidence_scope"])
        require(operation == "check" and phase in ("early", "full"), "Unsupported operation or check phase")
        folder = location / "runs" / uuid.uuid4().hex
        folder.mkdir(parents=True)
        result.update(evidence_path=str(folder), evidence_scope=phase)
        snapshot = folder / "snapshot"
        copy_inputs(root, snapshot, binding["source"], language)
        result["snapshot"] = str(snapshot)
        scope_env = {**env}
        if language == "rust":
            scope_env["CARGO_TARGET_DIR"] = str(folder / "scope-target")
        # Scope resolution also runs on a copy. The frozen snapshot stays intact.
        scope_root = folder / "scope-work"
        copy_inputs(snapshot, scope_root, binding["source"], language)
        try:
            scope, receipts = provider.scope(scope_root, scope_env, binding["tools"], policy.get(language, {}),
                                              folder / "scope", policy.get("timeout_seconds", 120))
            result["language_scope"] = scope
            result["scope_receipts"] = receipts
            scope_gap = None
        except UnsupportedScope:
            raise
        except (Gap, OSError, ValueError) as error:
            scope_gap = str(error)
            result["language_scope"] = {"status": "unknown", "reason": scope_gap}
            # Preserve receipts even when discovery failed.
            result["scope_artifacts"] = {"artifacts": {str(p): file_hash(p) for p in (folder / "scope").rglob("*.txt")}}
        actions = provider.ACTIONS if phase == "full" else provider.ACTIONS[:2]
        for action in actions:
            work = folder / action / "work"
            copy_inputs(snapshot, work, binding["source"], language)
            check_env = {**env}
            if language == "rust":
                check_env["CARGO_TARGET_DIR"] = str(folder / action / "target")
            row = provider.execute(action, work, binding["source"], check_env, binding["tools"],
                                   policy.get(language, {}), folder / action, policy.get("timeout_seconds", 120))
            after = inventory(work, language)
            generated_lock = language == "rust" and "Cargo.lock" not in binding["source"] and "Cargo.lock" in after
            if generated_lock:
                row["generated_lockfile"] = {"path": str(work / "Cargo.lock"), "sha256": after.pop("Cargo.lock")["sha256"],
                                          "reason": "Cargo resolved a lockfile on the isolated copy; candidate was not changed",
                                          "artifacts": {str(work / "Cargo.lock"): file_hash(work / "Cargo.lock")}}
            if after != binding["source"]:
                row.update(status="unknown", reason="Checker changed declared inputs; its result is invalid")
            if scope_gap:
                row["scope_gap"] = "; ".join(filter(None, [row.get("scope_gap"), scope_gap]))
                if row["status"] == "pass":
                    row.update(status="unknown", reason=scope_gap)
            row.update(id=action, rule_ids=provider.MAPPING[action])
            result["checks"].append(row)
        for spec in policy.get("checks", []):
            if phase == "early" and spec["phase"] != "early":
                continue
            work = folder / spec["id"] / "work"
            copy_inputs(snapshot, work, binding["source"], language)
            argv = list(spec["argv"])
            if "/" in argv[0] and not Path(argv[0]).is_absolute():
                argv[0] = str(work / argv[0])
            receipt = run(argv, work, env, folder / spec["id"] / "command", policy.get("timeout_seconds", 120))
            status = "unknown"
            if receipt["status"] == "completed":
                status = "pass" if receipt["exit_code"] == 0 else "violation" if receipt["exit_code"] in spec.get("source_failure_codes", []) else "unknown"
            if inventory(work, language) != binding["source"]:
                status = "unknown"
            result["checks"].append({"id": spec["id"], "status": status, "rule_ids": spec["rule_ids"],
                                     "reason": "Declared project check passed" if status == "pass" else execution_reason(receipt), "receipt": receipt})
        add_findings(result, pack)
        current = context(project, language)[-1]
        valid = current == binding
        if not valid:
            result.update(freshness="stale", findings=[])
            result["gaps"].append({"reason": "Inputs changed during checking; retained results are historical"})
        resolve_result(result, policy, pack, provider, phase, valid)
        # Retain a separate immutable run record. Publish only after all checks settle.
        save(folder / "result.json", {"sha256": digest(result), "record": result})
        save(location / "latest.json", {"sha256": digest(result), "record": result})
        return result
    except KeyboardInterrupt:
        if result is not None and operation == "check" and result.get("snapshot"):
            try:
                valid = context(project, language)[-1] == binding
                result["checks"].append({"id": "interrupted", "status": "unknown", "rule_ids": [],
                                          "reason": "Check interrupted; remaining evidence is missing"})
                result["findings"] = []
                add_findings(result, pack)
                if not valid:
                    result.update(freshness="stale", findings=[])
                    result["gaps"].append({"reason": "Inputs changed before interrupted results could be validated"})
                resolve_result(result, policy, pack, provider, phase, valid)
                save(folder / "result.json", {"sha256": digest(result), "record": result})
                save(location / "latest.json", {"sha256": digest(result), "record": result})
                return result
            except (Gap, OSError, ValueError, KeyboardInterrupt):
                pass
        return {"schema_version": SCHEMA_VERSION, "operation": operation, "project": str(project),
                "language": language, **verdict([], False), "freshness": "unavailable", "checks": [],
                "findings": [], "gaps": [{"reason": "Interrupted before current evidence could be validated"}],
                "semantic_status": "not_run", "full_policy_acceptance": verdict([], False)}
    except (Gap, OSError, ValueError, KeyError, TypeError) as error:
        # Invalid bindings outrank all historical findings.
        if result is None:
            result = {"schema_version": SCHEMA_VERSION, "operation": operation, "project": str(Path(project).resolve()),
                      "language": language, "checks": [], "gaps": [], "semantic_status": "not_run"}
        result.update(verdict([], False), freshness="stale" if "evidence is stale" in str(error) else "unavailable", findings=[],
                      full_policy_acceptance=verdict([], False))
        result["gaps"].append({"reason": str(error)})
        return result
