"""One callable evidence and verdict path for the CLI and future host adapters."""
import os
from pathlib import Path
import re
import uuid

from .common import (Gap, UnsupportedScope, copy_inputs, excluded_subtree, execution_reason, digest, executable,
                     file_hash, inventory, keys, output, read, require, run, save, strings)
from .providers import PROVIDERS
from .rulesets import evaluation_gaps, profile_definitions, read_pack, resolve, rule_definitions, ruleset_exceptions, selected_profiles
from .providers.structure import directories, restore_directories
from .rulesets import STRUCTURE_PROVIDERS, structure_selection
from .rulesets.evidence import apply_duty_evidence
from .rulesets.identity import RuleIdentity
from .rulesets.redlines import semantic_redlines

SCHEMA_VERSION = 1

ITERATION_REVIEW = (
    "After every coding iteration that changes code or tests, the coding agent must perform a semantic review "
    "before continuing or reporting completion. Apply the prepared WBC obligations and explicit red-line checks "
    "(WBC-SEM-1 single choke point and synchronous critical state, WBC-SEM-2 reject invalid test substitutes, "
    "WBC-SEM-3 cross-resource state visibility ordering) to the changed behavior. "
    "Trace the public entry point, ownership, and a failure or cleanup path. Record the verdict and code or "
    "test evidence in the session. Review the changed revision again after a repair. "
    "Report this assessment separately from the independent WBC review verdict. "
    "Neither review requires project reviewer settings or a usage allowance."
)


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


def load_policy(root, language, missing_policy=None):
    path = root / ".wbc.json"
    require(not path.is_symlink(), "Configuration symlinks are unsupported: .wbc.json")
    raw = read(path) if path.exists() else (missing_policy if missing_policy is not None else {"schema_version": 1})
    require(isinstance(raw, dict), "Configuration must be an object")
    version = raw.get("schema_version")
    require(type(version) is int, ".wbc.json schema_version must be an integer")
    require(version in (1, 2), "Unsupported .wbc.json schema_version")
    fields = ["schema_version", "language", "contracts", "inputs", "facts", "exceptions", "go", "rust",
              "timeout_seconds", "environment_inputs", "checks", "review"]
    if version == 2:
        fields.extend(("rulesets", "ruleset_exceptions"))
    keys(raw, fields)
    require(raw.get("language", language) == language, "Selected language differs from .wbc.json")
    other = "rust" if language == "go" else "go"
    require(other not in raw, f"Unexpected {other} configuration in {language} scope")
    for name in ("contracts", "inputs", "environment_inputs"):
        require(strings(raw.get(name, [])), f"Invalid {name}")
    for name in ("contracts", "inputs"):
        for value in raw.get(name, []):
            path = root / value
            reason = f"Declared {name} must be existing project files: {value}"
            require(not Path(value).is_absolute(), reason)
            resolved = path.resolve()
            require(resolved.is_relative_to(root) and path.is_file(), reason)
            if excluded := excluded_subtree(root, language, path):
                if excluded == "environment":
                    raise Gap(f"Declared {name} must stay outside the WBC environment: {value}")
                raise Gap(f"Declared {name} must stay outside excluded directory {excluded}: {value}")
    timeout = raw.get("timeout_seconds", 120)
    require(type(timeout) in (int, float) and 0 < timeout <= 3600, "Invalid timeout_seconds")
    require(isinstance(raw.get("facts", {}), dict), "facts must be an object")
    require(isinstance(raw.get("exceptions", {}), dict), "exceptions must be an object")
    pack, profiles = resolve(root, language, raw.get("rulesets", []))
    if "rulesets" in raw:
        raw["rulesets"] = profiles
    if "ruleset_exceptions" in raw:
        ruleset_exceptions(raw)
    definitions = {r["id"]: r for r in pack["rules"]}
    for rid, exception in raw.get("exceptions", {}).items():
        require(rid in definitions, f"Unknown exception rule: {rid}")
        keys(exception, ["scope", "reason", "exclude"])
        require(exception.get("scope") == ".", "D1 exceptions must explicitly select the whole language root with scope '.'")
        require(isinstance(exception.get("reason"), str) and exception["reason"].strip(), "Exception needs a reason")
        require(exception.get("exclude") is True, "D1 exceptions support explicit rule exclusion only")
    checks = raw.get("checks", [])
    require(isinstance(checks, list), "checks must be a list")
    names = provider_checks(PROVIDERS[language], raw)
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


def provider_checks(provider, policy):
    options = policy.get(getattr(provider, "NAME", ""), {})
    names = set(provider.actions("full", options)) if hasattr(provider, "actions") else set(provider.ACTIONS)
    if selected := structure_selection(policy):
        profile = STRUCTURE_PROVIDERS[selected["profile"]]
        names.update((profile.CHECK, *profile.FILE_CHECKS))
    return names


def expected_checks(provider, policy):
    return provider_checks(provider, policy) | {c["id"] for c in policy.get("checks", [])}


def runtime_identity():
    root = Path(__file__).parent
    return {p.relative_to(root).as_posix(): file_hash(p) for p in root.rglob("*")
            if p.suffix in (".py", ".json", ".go")}


def context(project, language, missing_policy=None):
    root = Path(project).resolve()
    require(language in PROVIDERS, "Select go or rust")
    provider = PROVIDERS[language]
    files = inventory(root, language)
    policy, pack = load_policy(root, language, missing_policy)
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
    definitions = list(profile_definitions(policy))
    if definitions:
        binding["profile_rules"] = digest(definitions)
    if selected := structure_selection(policy):
        binding["resource_directories"] = directories(root, selected)
    for selection, profile in selected_profiles(policy):
        if profile.evaluator:
            require(profile.evaluator.check_id in provider_checks(provider, policy),
                    f"Profile evaluator requires a provider check: {profile.evaluator.check_id}")
            reader = profile.evaluator.observations
            binding.setdefault("profile_evaluators", {})[selection["id"]] = {
                "check_id": profile.evaluator.check_id, "reader": f"{reader.__module__}.{reader.__qualname__}"}
    return root, provider, policy, pack, env, binding


def state_location(root, language, state):
    state = Path(state or Path.home() / ".local/state/wbc").expanduser().resolve()
    require(not state.is_relative_to(root) and not root.is_relative_to(state), "Evidence and project trees must be disjoint")
    return state / digest({"project": str(root), "language": language})


def verify_snapshot(record, binding):
    snapshot = Path(record["snapshot"])
    require(inventory(snapshot, binding["language"]) == binding["source"], "Retained snapshot is missing or changed")
    if selection := structure_selection(record.get("configuration", {})):
        require(directories(snapshot, selection) == binding["resource_directories"],
                "Retained resource directories changed")


def pack_identity(pack):
    return {"id": pack["id"], "version": pack["version"]}


def result_version(binding):
    return 2 if "profile_rules" in binding else SCHEMA_VERSION


def base_result(operation, root, language, pack, *, schema_version=SCHEMA_VERSION):
    identity = {"pack": pack_identity(pack)} if pack is not None else {}
    return {"schema_version": schema_version, "operation": operation, "project": str(root), "language": language,
            **identity, "freshness": "current",
            "checks": [], "findings": [], "gaps": [], "semantic_status": "not_run",
            "delivery": {"status": "not_observed", "reason": "CLI output does not prove model receipt"},
            "usage": {"status": "not_applicable", "complete_total": None},
            "limits": ["Codex 0.167.2 delivery is qualified only for the separate Go and Rust roots in the D4 matrix.",
                       "Codex 0.169.0 deterministic lifecycle is verified for separate Go and Rust roots; real-model receipt and interpretation were not retested.",
                       "Uninterrupted compaction, other Codex versions, and remote/subagent lifecycle are not qualified.",
                       "Mixed-language aggregate acceptance is unsupported."]}


def obligations(pack, policy):
    exceptions = {RuleIdentity.baseline(pack, rid): value for rid, value in policy.get("exceptions", {}).items()}
    optional = ruleset_exceptions(policy)
    rows = []
    for identity, rule in rule_definitions(pack, policy):
        exception = optional.get(identity) or exceptions.get(identity)
        status = "excluded" if exception else "not_run"
        reason = ("Explicit scoped project exception" if exception else
                  "Current semantic evidence is missing. Tools cover only mechanical subduties.")
        if rule.get("duty") == "deterministic":
            status, reason = "not_required", "This duty requires deterministic evidence."
        row = {**rule, **identity.origin(), "semantic_status": status, "exception": exception, "reason": reason}
        if identity in optional and rule.get("duty") == "deterministic":
            row.update(deterministic_status="excluded", reason=exception["reason"])
        rows.append(row)
    return rows


def review_duties(pack, policy):
    return [row for row in obligations(pack, policy) if row.get("duty") != "deterministic"]


def resolve_result(result, policy, pack, provider, phase, valid=True):
    result["obligations"] = obligations(pack, policy)
    checks = result["checks"]
    statuses = [c.get("policy_status", c["status"]) for c in checks]
    statuses += ["unknown" for c in checks if c.get("scope_gap") and c.get("policy_status") != "excluded"]
    deferred = []
    if policy.get("rulesets"):
        statuses.extend(apply_duty_evidence(result, policy, valid, deferred))
    assessments = {RuleIdentity.assessment(r, pack, result["schema_version"]): r
                   for r in result.get("semantic_assessments", [])}
    if assessments:
        semantic_ids = {RuleIdentity.obligation(r) for r in result["obligations"] if r["semantic_status"] != "not_required"}
        require(len(assessments) == len(result["semantic_assessments"]) and assessments.keys() == semantic_ids,
                "Assessments do not match the selected semantic duties")
    semantic_statuses = []
    for rule in result["obligations"]:
        if rule["semantic_status"] == "not_required":
            continue
        row = assessments.get(RuleIdentity.obligation(rule))
        if row is not None:
            rule["semantic_status"] = row["status"]
            rule["reason"] = row["reason"]
        semantic_statuses.append("pass" if rule["semantic_status"] in ("pass", "not_applicable", "excluded") else
                                 "violation" if rule["semantic_status"] == "violation" else "unknown")
    if assessments:
        result["semantic_status"] = "violation" if "violation" in semantic_statuses else "unknown" if "unknown" in semantic_statuses else "pass"
        for identity, row in assessments.items():
            if row["status"] == "violation":
                result["findings"].append({"kind": "semantic_violation", **identity.origin(),
                    "rule_ids": [identity.rule_id], "locations": [f"{c['path']}:{c['line']}" for c in row["evidence"]],
                    "trigger": row["trigger"], "consequence": row["consequence"], "reason": row["reason"], "evidence": row["evidence"]})
            elif row["status"] == "unknown":
                result["gaps"].append({**rule_attribution(pack, [identity], result["schema_version"]),
                                       "reason": row["reason"], "missing_evidence": row["missing_evidence"]})
    expected = expected_checks(provider, policy)
    deterministic_full = statuses + deferred
    if missing_checks := expected - {c["id"] for c in checks}:
        deterministic_full.append("unknown")
        result["gaps"].append({"reason": "Full deterministic checks are missing", "checks": sorted(missing_checks)})
    full_statuses = deterministic_full + semantic_statuses
    if result.get("review_issues"):
        full_statuses.append("unknown")
    result["full_policy_acceptance"] = verdict(full_statuses, valid)
    independent = result["operation"] == "review" or (
        result["operation"] == "status" and ("review_id" in result or bool(result.get("review_issues"))))
    if independent:
        missing = {}
        for rule in result["obligations"]:
            if rule["semantic_status"] == "not_run":
                ref = RuleIdentity.obligation(rule)
                missing.setdefault((ref.pack_id, ref.pack_version, ref.scope), []).append(ref)
        for group in missing.values():
            result["gaps"].append({"reason": "Semantic review has not run", **rule_attribution(pack, group, result["schema_version"])})
    if independent:
        requested, scope = full_statuses, "full_policy"
    elif result["operation"] == "status":
        requested, scope = deterministic_full, "deterministic_full"
    elif result["operation"] == "prepare":
        requested, scope = ["pass"], "guidance"
    else:
        requested, scope = statuses, f"deterministic_{phase}"
    result.update(verdict(requested, valid))
    result["requested_scope"] = scope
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


def rule_attribution(pack, mapping, schema_version):
    """Keep the legacy check shape for baseline IDs. One check has one origin."""
    refs = [item if isinstance(item, RuleIdentity) else RuleIdentity.baseline(pack, item) for item in mapping]
    baseline_origin = {"pack_id": pack["id"], "pack_version": pack["version"], "scope": "."}
    origin = refs[0].origin() if refs else baseline_origin
    require(all(ref.origin() == origin for ref in refs), "A rule group cannot mix packs, versions, or scopes")
    require(schema_version == 2 or origin == baseline_origin, "Rule origin differs from the baseline result")
    attribution = {"rule_ids": [ref.rule_id for ref in refs]}
    if schema_version == 2:
        attribution.update(origin)
    return attribution


def applicable_check(check, excluded_ids):
    """Project an observed check onto the duties still enforced at its origin."""
    if not excluded_ids:
        return check
    ids = [rid for rid in check["rule_ids"] if rid not in excluded_ids]
    errors = [d for d in check.get("diagnostics", []) if d["level"] == "error"]
    applicable_errors = []
    for error in errors:
        remaining = [rid for rid in error["rule_ids"] if rid not in excluded_ids]
        # A diagnostic without an attributed rule cannot be waived by a rule exception.
        if remaining or not error["rule_ids"]:
            applicable_errors.append({**error, "rule_ids": remaining})
    status, reason = check["status"], check["reason"]
    if check["rule_ids"] and not ids and not applicable_errors:
        status, reason = "excluded", "All duties attributed to this check have explicit optional exceptions"
    elif status == "violation" and errors and not applicable_errors:
        status, reason = "unknown", "The reported errors concern excluded duties. Evidence for the remaining duties is incomplete"
    elif status == "violation" and not errors and ids != check["rule_ids"]:
        status, reason = "unknown", "The check does not identify which of its excluded or remaining duties failed"
    return {**check, "rule_ids": ids, "diagnostics": applicable_errors, "status": status, "reason": reason}


def add_findings(result, pack):
    policy = result.get("configuration", {})
    selected = dict(rule_definitions(pack, policy)) if result.get("schema_version") == 2 else None
    exceptions = ruleset_exceptions(policy)
    for observed in result["checks"]:
        observed.pop("policy_status", None)
        observed.pop("policy_reason", None)
        check = observed
        origin = {}
        if selected is not None:
            require(all(key in check for key in ("pack_id", "pack_version", "scope")),
                    f"Missing rule origin for check {check['id']}")
            origin = {key: check[key] for key in ("pack_id", "pack_version", "scope")}
            for row in [check, *check.get("diagnostics", [])]:
                for rid in row["rule_ids"]:
                    require(RuleIdentity(rule_id=rid, **origin) in selected,
                            f"Check {check['id']} refers to an unselected rule: {origin} {rid}")
            excluded_ids = {ref.rule_id for ref in exceptions if ref.origin() == origin}
            check = applicable_check(observed, excluded_ids)
            if check["status"] != observed["status"]:
                observed.update(policy_status=check["status"], policy_reason=check["reason"])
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
                "pack_id": pack["id"], "pack_version": pack["version"], "rule_ids": check["rule_ids"], "scope": ".", **origin,
                "locations": sorted(set(locations)), "trigger": check["reason"],
                "consequence": "The requested deterministic scope failed. The coding agent owns repair or evidence-backed rebuttal.",
                "evidence": receipt.get("artifacts", check.get("input_scope", {}).get("artifacts", {})), "limits": "This is a mechanical subduty result, not a full semantic rule assessment."}
            errors = [d for d in check.get("diagnostics", []) if d["level"] == "error"]
            if errors:
                for diagnostic in errors:
                    result["findings"].append({**finding, "diagnostic_code": diagnostic["code"],
                        "rule_ids": diagnostic["rule_ids"], "locations": diagnostic["locations"],
                        "trigger": diagnostic["message"] or check["reason"]})
            else:
                result["findings"].append(finding)
            if check.get("scope_gap"):
                result["gaps"].append({"check_id": check["id"], **origin, "rule_ids": check["rule_ids"], "reason": check["scope_gap"]})
        elif check["status"] == "unknown":
            result["gaps"].append({"check_id": check["id"], **origin, "rule_ids": check["rule_ids"], "reason": check["reason"]})


def _inputs_or_snapshot_changed(result, project, language, binding):
    try:
        if context(project, language)[-1] != binding:
            return True
        verify_snapshot(result, binding)
        return False
    except (Gap, OSError, ValueError, KeyError, TypeError):
        return True


def _finalize_check(result, policy, pack, provider, phase, project, language, binding, folder, location,
                    *, interrupted=False, failure=None):
    if interrupted:
        result["checks"].append({"id": "interrupted", "status": "unknown",
                                 **rule_attribution(pack, [], result["schema_version"]),
                                 "reason": "Check interrupted; remaining evidence is missing"})
    result["findings"] = []
    if failure is None:
        add_findings(result, pack)
    valid = failure is None
    if failure is not None:
        result["freshness"] = "stale" if "evidence is stale" in str(failure) else "unavailable"
    else:
        try:
            current = context(project, language)[-1]
            if current != binding:
                valid = False
                result["freshness"] = "stale"
                result["gaps"].append({"reason": ("Inputs changed before interrupted results could be validated"
                                                  if interrupted else
                                                  "Inputs changed during checking; retained results are historical")})
        except (Gap, OSError, ValueError, KeyError, TypeError) as error:
            valid = False
            result["freshness"] = "unavailable"
            result["gaps"].append({"reason": str(error)})
        try:
            verify_snapshot(result, binding)
        except (Gap, OSError, ValueError) as error:
            valid = False
            if result["freshness"] == "current":
                result["freshness"] = "unavailable"
            result["gaps"].append({"reason": str(error)})
    if not valid:
        result["findings"] = []
    resolve_result(result, policy, pack, provider, phase, valid)
    if failure is not None:
        result["gaps"].append({"reason": str(failure)})
    save(folder / "result.json", {"sha256": digest(result), "record": result})
    save(location / "latest.json", {"sha256": digest(result), "record": result})
    return result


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
        result = base_result(operation, root, language, pack, schema_version=result_version(binding))
        result["gaps"].extend(evaluation_gaps(policy))
        result.update(binding=binding, facts=policy.get("facts", {}),
                      required_facts=["Supported toolchain and targets", "Dependency and release policy",
                                      "Declared workload and relevant external build inputs"] + (["async_execution", "MSRV and feature matrix"] if language == "rust" else ["Build tags and cgo requirements"]),
                      contracts=policy.get("contracts", []), declared_inputs=policy.get("inputs", []),
                      configuration=policy)
        if language == "rust" and "async_execution" not in policy.get("facts", {}):
            result["gaps"].append({**rule_attribution(pack, ["ASYNC-01"], result["schema_version"]),
                                   "reason": "Project fact async_execution is unknown; no exclusion is inferred"})
        selection = structure_selection(policy)
        structure = STRUCTURE_PROVIDERS[selection["profile"]] if selection else None
        if operation == "prepare":
            if selection:
                result["structure_guidance"] = structure.guidance(root, selection, env, binding, policy.get(language, {}),
                                                                 policy.get("timeout_seconds", 120), location=location)
                if gap := result["structure_guidance"].get("scope_gap"):
                    result["gaps"].append({"ruleset": selection, "reason": gap})
            result["redline_obligations"] = semantic_redlines(language)
            result["feedback_instructions"] = (
                ITERATION_REVIEW + " Return rule, current location, trigger, consequence, and evidence. "
                "Keep unknown reasons visible. The coding agent owns repair. Prepared guidance is not model receipt."
            )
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
            require(envelope["sha256"] == digest(record) and record["schema_version"] == result_version(record["binding"]),
                    "Invalid retained evidence record")
            require(record.get("freshness") == "current", "Retained run did not establish current evidence")
            require(record["binding"] == binding, "Source, policy, tools, configuration, environment, or runtime changed; evidence is stale")
            verify_snapshot(record, binding)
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
        if selection:
            restore_directories(snapshot, binding["resource_directories"])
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
        options = policy.get(language, {})
        actions = (provider.actions(phase, options) if hasattr(provider, "actions")
                   else (provider.ACTIONS if phase == "full" else provider.ACTIONS[:2]))
        for action in actions:
            work = folder / action / "work"
            copy_inputs(snapshot, work, binding["source"], language)
            check_env = {**env}
            if language == "rust":
                check_env["CARGO_TARGET_DIR"] = str(folder / action / "target")
            row = provider.execute(action, work, binding["source"], check_env, binding["tools"],
                                   policy.get(language, {}), folder / action, policy.get("timeout_seconds", 120))
            after = inventory(work, language)
            generated_lock = (language == "rust" and "Cargo.lock" not in binding["source"]
                              and "Cargo.lock" in after and after["Cargo.lock"].get("kind") != "symlink")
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
            row.update(id=action, **rule_attribution(pack, provider.MAPPING[action], result["schema_version"]))
            result["checks"].append(row)
        if selection:
            refs = {ref.rule_id: ref for ref, _ in profile_definitions(policy) if ref.pack_id == selection["id"]}
            for row in structure.placement(snapshot, binding["resource_directories"], folder, scope=result["language_scope"], selection=selection):
                row.update(rule_attribution(pack, [refs[r] for r in row["rule_ids"]], result["schema_version"]))
                result["checks"].append(row)
            if phase == "full":
                work = folder / structure.CHECK / "work"
                copy_inputs(snapshot, work, binding["source"], language)
                restore_directories(work, binding["resource_directories"])
                row = ({"status": "unknown", "reason": scope_gap} if scope_gap else
                       structure.evaluate(work, selection, env, binding["tools"], policy.get(language, {}),
                                         folder / structure.CHECK, policy.get("timeout_seconds", 120), scope=scope))
                after = inventory(work, language)
                if (language == "rust" and "Cargo.lock" not in binding["source"]
                        and after.get("Cargo.lock", {}).get("kind") != "symlink" and after.pop("Cargo.lock", None)):
                    row["generated_lockfile"] = {"artifacts": {str(work / "Cargo.lock"): file_hash(work / "Cargo.lock")}}
                if after != binding["source"] or directories(work, selection) != binding["resource_directories"]:
                    row.update(status="unknown", reason="Structure inspection changed declared inputs")
                row.update(id=structure.CHECK, **rule_attribution(pack, list(refs.values()), result["schema_version"]))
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
                reason = "Check changed declared inputs in its work copy; run it without modifying inputs"
            else:
                reason = "Declared project check passed" if status == "pass" else execution_reason(receipt)
            result["checks"].append({"id": spec["id"], "status": status, **rule_attribution(pack, spec["rule_ids"], result["schema_version"]),
                                     "reason": reason, "receipt": receipt})
        # Retain a separate immutable run record. Publish only after all checks settle.
        return _finalize_check(result, policy, pack, provider, phase, project, language, binding, folder, location)
    except KeyboardInterrupt:
        if result is not None and operation == "check" and result.get("snapshot"):
            try:
                return _finalize_check(result, policy, pack, provider, phase, project, language, binding,
                                       folder, location, interrupted=True)
            except (Gap, OSError, ValueError, KeyboardInterrupt):
                pass
        return {"schema_version": SCHEMA_VERSION, "operation": operation, "project": str(project),
                "language": language, **verdict([], False), "freshness": "unavailable", "checks": [],
                "findings": [], "gaps": [{"reason": "Interrupted before current evidence could be validated"}],
                "semantic_status": "not_run", "full_policy_acceptance": verdict([], False)}
    except (Gap, OSError, ValueError, KeyError, TypeError) as error:
        # Invalid bindings outrank all historical findings.
        if (result is not None and operation == "check" and result.get("snapshot")
                and ((location / "latest.json").exists()
                     or _inputs_or_snapshot_changed(result, project, language, binding))):
            try:
                return _finalize_check(result, policy, pack, provider, phase, project, language, binding,
                                       folder, location, failure=error)
            except (Gap, OSError, ValueError, KeyError, TypeError):
                pass
        if result is None:
            result = {"schema_version": SCHEMA_VERSION, "operation": operation, "project": str(Path(project).resolve()),
                      "language": language, "checks": [], "gaps": [], "semantic_status": "not_run"}
        result.update(verdict([], False), freshness="stale" if "evidence is stale" in str(error) else "unavailable", findings=[],
                      full_policy_acceptance=verdict([], False))
        result["gaps"].append({"reason": str(error)})
        return result
