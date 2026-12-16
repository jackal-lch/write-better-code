"""Explicit review orchestration on the D1 evidence and verdict path."""
from copy import deepcopy
from pathlib import Path
import time
import uuid

from .common import Gap, digest, file_hash, inventory, read, require, save
from . import review_protocol as protocol, reviewer
from .rulesets import evaluation_gaps
from .rulesets.identity import RuleIdentity


def current_record(envelope, binding):
    from .core import check_artifacts, result_version, verify_snapshot
    record = envelope["record"]
    require(envelope["sha256"] == digest(record) and record["schema_version"] == result_version(record["binding"]),
            "Retained evidence record is invalid")
    require(record["binding"] == binding and record["freshness"] == "current", "Retained evidence is stale")
    verify_snapshot(record, binding)
    check_artifacts(record)
    return record


def verify_composed_record(record, envelope, binding):
    run = Path(record["evidence_path"])
    require(read(run / "result.json") == envelope, "Retained composed review differs from its published call")
    request = read(run / "request.json")
    require(request["review_id"] == record["review_id"] and request["binding_hash"] == digest(binding)
            and request["request_hash"] == record["request_hash"] == protocol.request_digest(request),
            "Retained composed request does not match this review and binding")
    current, prior_reports = [], {}
    for row in record["semantic_assessments"]:
        if "assessment" not in row and row["status"] in ("unknown", "excluded"):
            continue  # Synthesized gaps and policy exclusions need no model observation.
        if (row.get("review_id"), row.get("request_hash")) == (request["review_id"], request["request_hash"]):
            current.append(row)
            continue
        prior_id = row.get("review_id")
        require(row["status"] == "violation" and isinstance(prior_id, str) and Path(prior_id).name == prior_id,
                "Retained assessment does not match the composed request")
        if prior_id not in prior_reports:
            prior = run.parent / prior_id
            artifacts = record.get("retained_semantic_artifacts", {}).get("artifacts", {})
            require(all(str(prior / name) in artifacts for name in ("request.json", "report.json")),
                    "Retained violation is missing its original request or report")
            original = read(prior / "request.json")
            require(original["binding_hash"] == request["binding_hash"] and original["review_id"] == prior_id,
                    "Retained violation belongs to a different binding or review")
            rows, _ = protocol.validate(read(prior / "report.json"), original)
            prior_reports[prior_id] = {RuleIdentity.obligation(r): {**r, "request_hash": original["request_hash"],
                                        "review_id": prior_id} for r in rows if r["status"] == "violation"}
        require(row == prior_reports[prior_id].get(RuleIdentity.obligation(row)),
                "Retained violation differs from its original assessment")
    if current or record["report_valid"]:
        call = reviewer.call_binding(request, record["configuration"].get("review", {}).get("model"))
        receipt = record["review_receipt"]
        wire, _, _ = reviewer.parse_events(deepcopy(receipt), expected_binding=call)
        require(wire is not None,
                "Retained reviewer receipt does not match the composed request")
        canonical = protocol.expand_wire(wire, request) if "response_schema_version" in receipt else wire
        require(canonical == read(run / "report.json"), "Retained report differs from the reviewer response")
        rows, issues = protocol.validate(canonical, request)
        require(record["report_valid"] == (not issues), "Retained report validity differs from the reviewer response")
        validated = {RuleIdentity.obligation(row): row for row in rows if "assessment" in row}
        for row in current:
            assessment = {k: v for k, v in row.items() if k not in ("review_id", "request_hash")}
            require(assessment == validated.get(RuleIdentity.obligation(row)),
                    "Retained assessment differs from the validated reviewer response")


def attach_current(result, location, binding):
    """Attach only matching semantic evidence. A new source never inherits it."""
    pointer = location / "latest-review.json"
    if not pointer.exists():
        return
    envelope = read(pointer)
    record = envelope["record"]
    require(envelope["sha256"] == digest(record), "Retained semantic record is invalid")
    if record["binding"] != binding or record["freshness"] != "current":
        result["gaps"].append({"reason": "Prior semantic evidence is stale and applies only to the earlier binding"})
        return
    record = current_record(envelope, binding)
    if record.get("request_hash"):
        verify_composed_record(record, envelope, binding)
    if record.get("reviewer_identity") and record["reviewer_identity"] != reviewer.identity():
        result["review_issues"] = ["Reviewer tool identity changed; semantic evidence is stale"]
        return
    for key in ("semantic_assessments", "review_issues", "report_valid", "review_id", "request_hash", "reviewer_identity", "review_receipt",
                "usage", "call_usage"):
        if key in record:
            result[key] = deepcopy(record[key])
    result["review_evidence_path"] = record["evidence_path"]
    return record


def review(project, language, *, state=None, cancel=None):
    from .core import (add_findings, base_result, check_artifacts, context, expected_checks, operate,
                       resolve_result, result_version, state_location, verdict, verify_snapshot)
    start = time.monotonic()
    result, folder, binding = None, None, None
    review_id = uuid.uuid4().hex
    prior_rows, prior_artifacts = [], {}
    composed = False
    try:
        root, provider, policy, pack, env, binding = context(project, language)
        location = state_location(root, language, state)
        options = reviewer.configuration(policy.get("review", {}))
        # Reuse only complete matching full deterministic evidence, never semantic cache.
        try:
            check = current_record(read(location / "latest.json"), binding)
            expected = expected_checks(provider, policy)
            require(check["evidence_scope"] == "full" and expected <= {c["id"] for c in check["checks"]}
                    and check["assessment_complete"], "Full deterministic evidence is incomplete")
        except (OSError, ValueError, KeyError, TypeError):
            check = operate("check", project, language, state=state)
        result = base_result("review", root, language, pack, schema_version=result_version(binding))
        result["configuration"] = policy
        result["review_id"] = review_id
        result["review_issues"] = []
        result["report_valid"] = False
        if check.get("binding") != binding or check.get("freshness") != "current":
            # Rejected prerequisite rows cannot supply findings or enter a review receipt.
            result.update(verdict([], False), full_policy_acceptance=verdict([], False),
                          requested_scope="full_policy", freshness=check.get("freshness", "unavailable"))
            result["gaps"] = deepcopy(check.get("gaps", []))
            if result["freshness"] == "current":
                result["freshness"] = "stale"
                result["gaps"].append({"reason": "Prerequisite binding changed before review"})
            if not result["gaps"]:
                result["gaps"].append({"reason": "Current prerequisite binding could not be established"})
            return result
        for key in ("binding", "snapshot", "checks", "language_scope", "scope_receipts", "scope_artifacts", "evidence_scope"):
            if key in check:
                result[key] = deepcopy(check[key])
        folder = location / "reviews" / review_id
        folder.mkdir(parents=True)
        result["evidence_path"] = str(folder)
        if (location / "latest-review.json").exists():
            prior = base_result("review", root, language, pack)
            prior_record = attach_current(prior, location, binding)
            prior_rows = prior.get("semantic_assessments", [])
            if prior_rows:
                from .core import receipts_in
                for receipt in receipts_in(prior_record):
                    prior_artifacts.update(receipt["artifacts"])
        require(check["exit_code"] == 0 and check["assessment_complete"],
                "Full deterministic prerequisites have not passed; reviewer was not started")
        require(cancel is None or not cancel.is_set(), "Review cancelled before preparation")
        require(time.monotonic() - start < options["deadline_seconds"], "Review deadline expired before preparation")
        tool = reviewer.identity()
        result["reviewer_identity"] = tool
        require(tool["available"], tool.get("reason", "Reviewer tool is unavailable"))
        request = protocol.material(check, policy, pack, review_id, options["request_bytes"])
        expected_call = reviewer.call_binding(request, options["model"])
        composed = request["schema_version"] == 2
        if composed:
            result["request_hash"] = request["request_hash"]
        save(folder / "request.json", request)
        result["material"] = {"artifacts": {str(folder / "request.json"): file_hash(folder / "request.json")}}
        require(context(project, language)[-1] == binding, "Inputs changed before reviewer dispatch")
        check_artifacts(check)
        verify_snapshot(check, binding)
        require(reviewer.identity() == tool, "Reviewer tool changed before dispatch")
        remaining = options["deadline_seconds"] - (time.monotonic() - start)
        require(remaining > 0, "Review deadline expired before dispatch")
        require(cancel is None or not cancel.is_set(), "Review cancelled before dispatch")
        last_guard, stale = 0, False
        def guard():
            nonlocal last_guard, stale
            if time.monotonic() - last_guard > 0.25:
                last_guard = time.monotonic()
                try:
                    stale = stale or inventory(root, language) != binding["source"]
                except (OSError, ValueError):
                    stale = True
            return not stale
        receipt = reviewer.execute(request, options, tool, folder / "reviewer",
                                   min(remaining, options["timeout_seconds"]), cancel=cancel, guard=guard,
                                   deadline=start + options["deadline_seconds"])
        result["review_receipt"] = receipt
        if receipt.get("started") is False:
            raise Gap("Reviewer process could not be started: " + receipt.get("reason", "OS spawn failed"))
        result["usage"] = {"status": "partial", "complete_total": None}
        report, usage, issues = reviewer.parse_events(receipt, expected_binding=expected_call)
        result["call_usage"] = result["usage"] = usage
        result["review_issues"] += issues
        if receipt["status"] != "completed" or receipt["exit_code"] != 0:
            result["review_issues"].append(f"Reviewer execution {receipt['status']} (exit {receipt['exit_code']})")
        report_artifacts = {}
        if composed:
            require(protocol.request_digest(request) == expected_call["binding_hash"],
                    "Composed reviewer request changed after dispatch")
        if report is not None and "response_schema_version" in receipt:
            save(folder / "wire-report.json", report)
            report_artifacts[str(folder / "wire-report.json")] = file_hash(folder / "wire-report.json")
            report = (protocol.expand_wire(report, request)
                      if receipt["response_schema_version"] == (4 if composed else 2) else None)
        rows, problems = protocol.validate(report, request)
        if report is not None and composed:
            rows = [{**row, "review_id": review_id, "request_hash": request["request_hash"]} if "assessment" in row else row
                    for row in rows]
        result["semantic_assessments"] = rows
        result["review_issues"] += problems
        result["report_valid"] = report is not None and not problems
        if report is not None:
            save(folder / "report.json", report)
            report_artifacts[str(folder / "report.json")] = file_hash(folder / "report.json")
        if report_artifacts:
            result["report_artifact"] = {"artifacts": report_artifacts}
        if stale or receipt["status"] == "stale":
            result["freshness"] = "stale"
            result["review_issues"].append("Source changed during review; late assessments were discarded")
    except (Gap, OSError, ValueError, KeyError, TypeError, UnicodeError, KeyboardInterrupt) as error:
        if result is None:
            return {"schema_version": 1, "operation": "review", "project": str(Path(project).resolve()), "language": language,
                    **verdict([], False), "freshness": "unavailable", "checks": [], "findings": [],
                    "gaps": [{"reason": "Review interrupted" if isinstance(error, KeyboardInterrupt) else str(error)}],
                    "semantic_status": "not_run", "full_policy_acceptance": verdict([], False)}
        result["review_issues"].append("Review interrupted" if isinstance(error, KeyboardInterrupt) else str(error))
    # Missing, invalid, or failed new assessments cannot erase a matching confirmed finding.
    if result is not None:
        from .core import review_duties
        rows = {(RuleIdentity.obligation(r) if composed else RuleIdentity.baseline(pack, r["id"])): r
                for r in result.get("semantic_assessments", [])}
        incomplete = (not result["report_valid"] or result["review_issues"]
                      or any(r["status"] == "unknown" for r in rows.values()))
        for rule in review_duties(pack, policy):
            rows.setdefault(RuleIdentity.obligation(rule), protocol.unknown_row(rule, "Fresh semantic evidence is unavailable"))
        for old in prior_rows:
            identity = RuleIdentity.assessment(old, pack, result["schema_version"])
            if (old["status"] == "violation" and identity in rows and
                    (rows[identity]["status"] == "unknown" or
                     ("request_hash" in old and incomplete and rows[identity]["status"] != "violation"))):
                rows[identity] = old
                result["retained_semantic_artifacts"] = {"artifacts": prior_artifacts}
                result["review_issues"].append(f"Retained current unresolved finding: {identity if 'request_hash' in old else old['id']}")
        result["semantic_assessments"] = list(rows.values())
        if result["schema_version"] == 2:
            result["semantic_assessments"] = [{**row, **identity.origin()} for identity, row in rows.items()]
        try:
            valid = context(project, language)[-1] == binding and result["freshness"] == "current"
            if result.get("reviewer_identity"):
                valid = valid and reviewer.identity() == result["reviewer_identity"]
            if result.get("snapshot"):
                verify_snapshot(result, binding)
            check_artifacts(result)
        except (ValueError, OSError, KeyError, TypeError) as error:
            valid = False
            result["review_issues"].append(str(error))
        result["gaps"] = evaluation_gaps(policy) + [{"reason": issue} for issue in result["review_issues"]]
        result["findings"] = []
        add_findings(result, pack)
        resolve_result(result, policy, pack, provider, "full", valid)
        if not valid:
            result.update(freshness="stale", findings=[], semantic_status="unknown")
            for row in result["semantic_assessments"]:
                if row["status"] != "excluded":
                    row.update(status="unknown", reason="Assessment is historical; current binding is unavailable", evidence=[])
            for rule in result["obligations"]:
                if rule["semantic_status"] not in ("excluded", "not_required"):
                    rule.update(semantic_status="unknown", reason="Historical assessment is not current evidence")
            result["gaps"].append({"reason": "Review evidence changed or could not be validated before delivery"})
        if folder is not None:
            try:
                save(folder / "result.json", {"sha256": digest(result), "record": result})
                save(location / "latest-review.json", {"sha256": digest(result), "record": result})
            except OSError as error:
                result.update(verdict([], False), findings=[], full_policy_acceptance=verdict([], False))
                result["gaps"].append({"reason": f"Cannot retain review evidence: {error}"})
        return result
