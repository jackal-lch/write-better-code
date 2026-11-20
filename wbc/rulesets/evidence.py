"""Read explicit duty observations from a registered check's retained receipt."""
import hashlib
from pathlib import Path

from ..common import require
from . import STRUCTURE_PROVIDERS, Observation, scoped_rules, selected_profiles, structure_selection
from .identity import RuleIdentity


def verified_output(receipt, field):
    path = receipt.get(field)
    require(isinstance(path, str) and path, "Check receipt has no output path")
    artifacts = receipt.get("artifacts")
    require(isinstance(artifacts, dict) and path in artifacts, f"Check output is absent from receipt artifacts: {path}")
    data = Path(path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == artifacts[path], f"Check output differs from its recorded SHA-256: {path}")
    return data


def verified_stdout(receipt):
    return verified_output(receipt, "stdout")


def read_observations(evaluator, selection, check, duties):
    if check is None:
        return {}, "Required check has not run"
    receipt = check.get("receipt", {})
    if (check["status"] not in ("pass", "violation") or check.get("scope_gap")
            or (not evaluator.report_artifact and receipt.get("status") != "completed")):
        return {}, "Check evidence is incomplete: " + (check.get("scope_gap") or check["reason"])
    try:
        stdout = verified_output(check["duty_report"], "path") if evaluator.report_artifact else verified_stdout(receipt)
        observations = evaluator.observations(selection, stdout)
        require(isinstance(observations, dict), "Evaluator must return observations keyed by duty")
        for identity, observation in observations.items():
            require(identity in duties, f"Evaluator reported an unselected duty: {identity}")
            items = observation if isinstance(observation, list) else [observation]
            require(bool(items), f"Empty observations for {identity}")
            for item in items:
                require(isinstance(item, Observation) and item.status in ("pass", "violation", "unknown")
                        and isinstance(item.reason, str) and item.reason.strip()
                        and isinstance(item.locations, tuple) and all(isinstance(p, str) for p in item.locations),
                        f"Invalid observation for {identity}")
        return observations, "Check receipt has no observation for this duty"
    except (ValueError, OSError, KeyError, TypeError) as error:
        return {}, f"Cannot read duty observations: {error}"


def early_placement(checks, selection, identity):
    for name in STRUCTURE_PROVIDERS[selection["profile"]].FILE_CHECKS:
        check = checks.get(name)
        if not check or identity.rule_id not in check["rule_ids"]:
            continue
        if any(check.get(k) != v for k, v in identity.origin().items()):
            continue
        if check["status"] == "violation":
            errors = [Observation("violation", d["message"], tuple(d["locations"]))
                      for d in check.get("diagnostics", []) if d["level"] == "error" and identity.rule_id in d["rule_ids"]]
            if errors:
                return name, errors
        return name, [Observation("unknown", check["reason"] + " Full language evidence is pending.")]
    return None, None


def apply_duty_evidence(result, policy, valid, deferred):
    """Use the same qualified evidence for check, review and retained status."""
    statuses = []
    checks = {check["id"]: check for check in result["checks"]}
    obligations = {RuleIdentity.obligation(row): row for row in result["obligations"]}
    for selection, profile in selected_profiles(policy):
        evaluator = profile.evaluator
        if profile.missing_evaluator():
            statuses.append("unknown")
            continue
        duties = {ref: rule for ref, rule in scoped_rules(selection, profile) if rule["duty"] == "deterministic"}
        if not duties:
            continue
        check = checks.get(evaluator.check_id)
        observations, missing = (read_observations(evaluator, selection, check, duties) if valid else
                                 ({}, "Current evidence binding is unavailable"))
        early = selection == structure_selection(policy) and result.get("evidence_scope") == "early" and check is None
        for identity in duties:
            row = obligations[identity]
            seen = observations.get(identity)
            check_id = evaluator.check_id
            if early and valid:
                placement_id, seen = early_placement(checks, selection, identity)
                check_id = placement_id or check_id
            items = seen if isinstance(seen, list) else [seen or Observation("unknown", missing)]
            status = next((s for s in ("violation", "unknown") if any(o.status == s for o in items)), "pass")
            reason = " ".join(o.reason for o in items)
            if seen is not None:
                row["observation"] = {"check_id": check_id, "status": status, "reason": reason,
                                      "locations": list(dict.fromkeys(p for o in items for p in o.locations))}
                if isinstance(seen, list):
                    row["observation"]["items"] = [o._asdict() for o in items]
            if row["exception"]:
                row.update(deterministic_status="excluded", reason=row["exception"]["reason"])
                statuses.append("excluded")
                continue
            row.update(deterministic_status=status, reason=reason)
            attribution = {**identity.origin(), "rule_ids": [identity.rule_id], "check_id": check_id}
            for item in items:
                if early:
                    deferred.append(item.status)
                else:
                    statuses.append(item.status)
                if item.status == "unknown":
                    result["gaps"].append({**attribution, "reason": item.reason})
                elif item.status == "violation" and not early:  # Placement checks already supply their findings.
                    result["findings"].append({**attribution, "kind": "checker_source_failure",
                        "locations": list(item.locations), "trigger": item.reason,
                        "consequence": "The selected deterministic duty failed.",
                        "evidence": (check.get("duty_report") or check["receipt"])["artifacts"]})
    return statuses
