"""Explicit review orchestration on the D1 evidence and verdict path."""
from copy import deepcopy
from pathlib import Path
import time
import uuid

from .common import Gap, digest, file_hash, inventory, read, require, save
from . import review_protocol as protocol, review_usage as allowances, reviewer


def current_record(path, binding):
    from .core import check_artifacts
    envelope = read(path)
    record = envelope["record"]
    require(envelope["sha256"] == digest(record) and record["schema_version"] == 1, "Retained evidence record is invalid")
    require(record["binding"] == binding and record["freshness"] == "current", "Retained evidence is stale")
    require(inventory(Path(record["snapshot"]), binding["language"]) == binding["source"], "Retained snapshot is missing or changed")
    check_artifacts(record)
    return record


def attach_current(result, location, binding):
    """Attach only matching semantic evidence. A new source never inherits it."""
    pointer = location / "latest-review.json"
    if not pointer.exists():
        return
    envelope = read(pointer)
    record = envelope["record"]
    require(envelope["sha256"] == digest(record), "Retained semantic record is invalid")
    result["usage"] = allowances.summary(location)
    if record["binding"] != binding or record["freshness"] != "current":
        result["gaps"].append({"reason": "Prior semantic evidence is stale; a fresh explicit review is required"})
        return
    record = current_record(pointer, binding)
    if record.get("reviewer_identity") and record["reviewer_identity"] != reviewer.identity():
        result["review_issues"] = ["Reviewer tool identity changed; semantic evidence is stale"]
        return
    for key in ("semantic_assessments", "review_issues", "report_valid", "review_id", "reviewer_identity", "review_receipt"):
        if key in record:
            result[key] = deepcopy(record[key])
    if record.get("diagnostic_profile"):
        require(all(Path(p).is_file() and file_hash(p) == sha for p, sha in record["diagnostic_profile"]["identity"].items()),
                "Reviewer diagnostic profile changed; semantic evidence is stale")
    result["review_evidence_path"] = record["evidence_path"]


def review(project, language, *, state=None, cancel=None):
    from .core import (add_findings, base_result, check_artifacts, context, operate,
                       resolve_result, state_location, verdict)
    start = time.monotonic()
    result, folder, binding, reserved, settled = None, None, None, False, False
    review_id = uuid.uuid4().hex
    prior_rows, prior_artifacts = [], {}
    try:
        root, provider, policy, pack, env, binding = context(project, language)
        location = state_location(root, language, state)
        options = policy.get("review")
        # Reuse only complete matching full deterministic evidence, never semantic cache.
        try:
            check = current_record(location / "latest.json", binding)
            expected = set(provider.ACTIONS) | {c["id"] for c in policy.get("checks", [])}
            require(check["evidence_scope"] == "full" and expected <= {c["id"] for c in check["checks"]}
                    and check["assessment_complete"], "Full deterministic evidence is incomplete")
        except (OSError, ValueError, KeyError, TypeError):
            check = operate("check", project, language, state=state)
        result = base_result("review", root, language, pack)
        for key in ("binding", "snapshot", "checks", "language_scope", "scope_receipts", "scope_artifacts", "evidence_scope"):
            if key in check:
                result[key] = deepcopy(check[key])
        result["configuration"] = policy
        result["review_id"] = review_id
        result["review_issues"] = []
        result["report_valid"] = False
        result["usage"] = allowances.summary(location)
        folder = location / "reviews" / review_id
        folder.mkdir(parents=True)
        result["evidence_path"] = str(folder)
        require(check.get("binding") == binding and check.get("freshness") == "current", "Current prerequisite binding could not be established")
        if (location / "latest-review.json").exists():
            prior = base_result("review", root, language, pack)
            attach_current(prior, location, binding)
            prior_rows = prior.get("semantic_assessments", [])
            if prior_rows:
                from .core import receipts_in
                prior_record = current_record(location / "latest-review.json", binding)
                for receipt in receipts_in(prior_record):
                    prior_artifacts.update(receipt["artifacts"])
        require(options is not None, "Explicit review needs project review configuration and allowances")
        require(all(c["status"] == "pass" and not c.get("scope_gap") for c in check["checks"])
                and check["assessment_complete"], "Full deterministic prerequisites have not passed; reviewer was not started")
        require(cancel is None or not cancel.is_set(), "Review cancelled before admission")
        require(time.monotonic() - start < options["deadline_seconds"], "Review deadline expired before admission")
        tool = reviewer.identity()
        result["reviewer_identity"] = tool
        require(tool["available"], tool.get("reason", "Reviewer tool is unavailable"))
        diagnostics = reviewer.prepare_diagnostics(location / "reviewer-home")
        result["diagnostic_profile"] = diagnostics
        request = protocol.material(check, policy, pack, review_id, options["request_bytes"])
        save(folder / "request.json", request)
        result["material"] = {"artifacts": {str(folder / "request.json"): file_hash(folder / "request.json")}}
        require(context(project, language)[-1] == binding, "Inputs changed before reviewer dispatch")
        check_artifacts(check)
        require(inventory(Path(check["snapshot"]), language) == binding["source"], "Prerequisite snapshot changed before dispatch")
        require(reviewer.identity() == tool, "Reviewer tool changed before dispatch")
        remaining = options["deadline_seconds"] - (time.monotonic() - start)
        require(remaining > 0, "Review deadline expired before dispatch")
        require(cancel is None or not cancel.is_set(), "Review cancelled before reservation")
        require(all(file_hash(p) == sha for p, sha in diagnostics["identity"].items()), "Diagnostic profile changed before dispatch")
        result["admission"] = allowances.reserve(location, options, review_id, digest(binding))
        reserved = True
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
                                   deadline=start + options["deadline_seconds"], diagnostics=diagnostics)
        result["review_receipt"] = receipt
        if receipt.get("started") is False:
            result["usage"] = allowances.release_unstarted(location, review_id)
            settled = True
            raise Gap("Reviewer process could not be started: " + receipt.get("reason", "OS spawn failed"))
        report, usage, issues = reviewer.parse_events(receipt)
        result["call_usage"] = usage
        result["usage"] = allowances.settle(location, review_id, usage, receipt["artifacts"])
        settled = True
        result["review_issues"] += issues
        if receipt["status"] != "completed" or receipt["exit_code"] != 0:
            result["review_issues"].append(f"Reviewer execution {receipt['status']} (exit {receipt['exit_code']})")
        if usage["known_tokens"]["total_tokens"] > options["reservation_tokens"]:
            result["review_issues"].append("Observed call usage exceeded its local token reservation; later calls are blocked")
        if result["usage"]["known_tokens"]["total_tokens"] > options["token_budget"]:
            result["review_issues"].append("Observed review token allowance was exceeded")
        report_artifacts = {}
        if report is not None and receipt.get("response_schema_version") == 2:
            save(folder / "wire-report.json", report)
            report_artifacts[str(folder / "wire-report.json")] = file_hash(folder / "wire-report.json")
            report = protocol.expand_wire(report, request)
        rows, problems = protocol.validate(report, request)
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
    finally:
        if reserved and not settled:
            partial = {"status": "partial", "known_tokens": {k: 0 for k in ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")}, "complete_total": None}
            artifacts = {}
            receipt = result.get("review_receipt")
            if receipt is not None:
                artifacts = receipt.get("artifacts", {})
                try:
                    _, partial, _ = reviewer.parse_events(receipt)
                except (OSError, ValueError, KeyError, TypeError):
                    pass
            try:
                result["usage"] = allowances.settle(location, review_id, partial, artifacts)
            except (OSError, ValueError, KeyError, TypeError):
                result["usage"] = {"status": "partial", "complete_total": None, "reason": "Review reservation is unsettled"}
    # Missing, invalid, or failed new assessments cannot erase a matching confirmed finding.
    if result is not None:
        from .core import obligations
        rows = {r["id"]: r for r in result.get("semantic_assessments", [])}
        for rule in obligations(pack, policy):
            rows.setdefault(rule["id"], protocol.unknown_row(rule, "Fresh semantic evidence is unavailable"))
        for old in prior_rows:
            if old["status"] == "violation" and rows[old["id"]]["status"] == "unknown":
                rows[old["id"]] = old
                result["retained_semantic_artifacts"] = {"artifacts": prior_artifacts}
                result["review_issues"].append(f"Retained current unresolved finding: {old['id']}")
        result["semantic_assessments"] = list(rows.values())
        try:
            valid = context(project, language)[-1] == binding and result["freshness"] == "current"
            if result.get("reviewer_identity"):
                valid = valid and reviewer.identity() == result["reviewer_identity"]
            if result.get("snapshot"):
                require(inventory(Path(result["snapshot"]), language) == binding["source"], "Retained source changed before delivery")
            if result.get("diagnostic_profile"):
                require(all(file_hash(p) == sha for p, sha in result["diagnostic_profile"]["identity"].items()),
                        "Diagnostic profile changed before delivery")
            check_artifacts(result)
        except (ValueError, OSError, KeyError, TypeError):
            valid = False
        result["gaps"] = [{"reason": issue} for issue in result["review_issues"]]
        result["findings"] = []
        add_findings(result, pack)
        resolve_result(result, policy, pack, provider, "full", valid)
        if not valid:
            result.update(freshness="stale", findings=[], semantic_status="unknown")
            for row in result["semantic_assessments"]:
                if row["status"] != "excluded":
                    row.update(status="unknown", reason="Assessment is historical; current binding is unavailable", evidence=[])
            for rule in result["obligations"]:
                if rule["semantic_status"] != "excluded":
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
