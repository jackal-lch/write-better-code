"""External D4 trial preparation. This QA helper is not part of the product.

No command launches a host, submits a prompt, approves trust, or enforces spending.
Copy this file into a new versioned evidence directory before use.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

ATTESTATIONS = (
    "project_trust_observed", "exact_hooks_trusted",
    "effective_host_instructions_retained", "actual_model_context_access_confirmed",
    "operator_observer_ready", "current_identity_reconfirmed",
)


def read(path):
    return json.loads(path.read_text())


def readiness_issues(ready, plan):
    issues = []
    if not ready.get("session_id"):
        issues.append("Expected session identity is missing. Register readiness before dispatch.")
    for field in ("root", "model", "reasoning", "round_id"):
        if ready.get(field) != plan.get(field):
            issues.append("Readiness mismatch: " + field)
    for field in ATTESTATIONS:
        if ready.get(field) is not True:
            issues.append("Readiness observation is missing: " + field)
    if not ready.get("interrupt_binding"):
        issues.append("Observed native interrupt binding is missing")
    evidence = ready.get("evidence", {})
    try:
        path = Path(evidence["path"])
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != evidence["sha256"]:
            raise ValueError("changed evidence")
    except (OSError, KeyError, TypeError, ValueError):
        issues.append("Readiness evidence is missing or changed")
    return issues


def stage_headroom(gate_result, limits, expected_requests, observed_turn_requests):
    """Plan with observed turn growth. This does not qualify a live stop control."""
    if (type(expected_requests) is not int or expected_requests < 1
            or not isinstance(observed_turn_requests, list)
            or any(type(n) is not int or n < 1 for n in observed_turn_requests)):
        raise ValueError("Stage planning needs positive observed request counts")
    # V3's mutation turn used seven requests against six planned. Its next turn
    # used five against three planned and crossed a four-request remainder.
    # Keep at least two request reservations above the largest observed turn.
    reserved = max([expected_requests, *observed_turn_requests]) + 2
    usage = gate_result["diagnostics"]
    reasons = list(gate_result["reasons"])
    if gate_result.get("admitted") is not True and not reasons:
        reasons.append("The pre-dispatch gate is not admitted")
    if usage["request_attempts"] + reserved > limits["requests"]:
        reasons.append("Stage request headroom does not fit")
    if usage["known_tokens"]["total_tokens"] + reserved * limits["reservation_tokens"] > limits["total_tokens"]:
        reasons.append("Stage token reservations do not fit")
    return {"planning_allows_stage": not reasons, "reasons": reasons,
            "stage_request_reservations": reserved,
            "stage_token_reservations": reserved * limits["reservation_tokens"],
            "live_stop_control_qualified": False,
            "note": "Planning evidence only. Verify a timely native stop control separately."}


def observe(folder, plan, ready, now_ns=None):
    """Count diagnostic usage independently of readiness and paid authorization."""
    now_ns = time.time_ns() if now_ns is None else now_ns
    issues, stops, requests, seen = [], [], [], set()
    known = dict.fromkeys(FIELDS, 0)
    opened = None
    first_ns = previous_ns = None
    attempts = 0
    artifacts = {}
    if not ready.get("session_id"):
        issues.append("Expected session identity is missing. Register readiness before dispatch.")
    if list(folder.glob("*.pending")):
        issues.append("Unfinished receipt")
    for sequence, path in enumerate(sorted(folder.glob("*.json")), 1):
        try:
            if path.is_symlink() or path.stat().st_size > 65536 or sequence > 256:
                raise ValueError("Unsupported receipt file or count")
            raw = path.read_bytes()
            artifacts[str(path)] = hashlib.sha256(raw).hexdigest()
            envelope = json.loads(raw)
            row = envelope["record"]
            event = row["event"]
            if (envelope["sha256"] != digest(row) or row["schema_version"] != 1
                    or row["sequence"] != sequence or row["event_id"] in seen
                    or row["review_id"] != plan["round_id"]
                    or row["binding_hash"] != plan["frozen_control_sha256"]
                    or row["expected_model"] != plan["model"]):
                raise ValueError("Receipt binding, sequence, or digest mismatch")
            seen.add(row["event_id"])
            stamp = row["recorded_ns"]
            if type(stamp) is not int or stamp > now_ns or (previous_ns is not None and stamp < previous_ns):
                raise ValueError("Invalid receipt clock")
            previous_ns = stamp
            first_ns = stamp if first_ns is None else first_ns
            for field, expected in (("session_id", ready.get("session_id")), ("model", plan["model"])):
                if not expected or event.get(field) != expected:
                    raise ValueError("Receipt identity mismatch: " + field)
            if not event.get("turn_id") or event.get("agent_id") is not None:
                raise ValueError("Receipt turn or agent mismatch")
            if event["hook_event_name"] == "PreModelRequest":
                attempts += 1
                if opened is not None:
                    raise ValueError("Overlapping request or missing Post receipt")
                if known["total_tokens"] + plan["limits"]["reservation_tokens"] > plan["limits"]["total_tokens"]:
                    stops.append("Reservation does not fit before request")
                opened = {"turn_id": event["turn_id"], "pre_ns": stamp}
            elif event["hook_event_name"] == "PostModelRequest":
                if opened is None or event["turn_id"] != opened["turn_id"]:
                    raise ValueError("Missing or mismatched Pre receipt")
                if event.get("status") != "completed":
                    stops.append("Failed/cancelled request. No automatic retry.")
                usage = event.get("token_usage")
                valid_fields = {k: v for k, v in (usage.items() if isinstance(usage, dict) else ())
                                if k in FIELDS and type(v) is int and v >= 0}
                for field, value in valid_fields.items():
                    known[field] += value
                if (len(valid_fields) != len(FIELDS)
                        or usage["cached_input_tokens"] > usage["input_tokens"]
                        or usage["total_tokens"] != usage["input_tokens"] + usage["output_tokens"]):
                    raise ValueError("Missing or invalid request usage; known counters retained")
                duration = (stamp - opened["pre_ns"]) / 1e9
                requests.append({**opened, "status": event["status"], "usage": usage, "seconds": duration})
                opened = None
                if duration >= plan["limits"]["request_seconds"]:
                    stops.append("Request deadline reached")
                if usage["total_tokens"] >= plan["limits"]["request_tokens"]:
                    stops.append("Request token bound reached")
            else:
                raise ValueError("Unexpected diagnostic event")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            issues.append(path.name + ": " + str(error))
    if first_ns is not None and (now_ns - first_ns) / 1e9 >= plan["limits"]["round_seconds"]:
        stops.append("Round deadline reached")
    if opened is not None and (now_ns - opened["pre_ns"]) / 1e9 >= plan["limits"]["request_seconds"]:
        stops.append("In-flight request deadline reached")
    if attempts >= plan["limits"]["requests"] or known["total_tokens"] >= plan["limits"]["total_tokens"]:
        stops.append("Round request/token bound reached")
    complete = bool(requests) and opened is None and not issues
    return {"diagnostic_only": True, "request_attempts": attempts, "requests": requests,
            "known_tokens": known, "usage_status": "complete" if complete else "partial_or_not_started",
            "complete_total": known["total_tokens"] if complete else None,
            "issues": issues, "stop_conditions": stops, "in_flight": opened,
            "receipt_hashes": artifacts, "native_counters_reconciled": False,
            "semantic_acceptance": "not_assessed", "controlled_trial_acceptance": "not_established"}


def gate(folder, plan, ready, auth):
    result = observe(folder, plan, ready)
    issues = readiness_issues(ready, plan) + result["issues"] + result["stop_conditions"]
    if result["in_flight"] is not None:
        issues.append("Request is in flight")
    if result["known_tokens"]["total_tokens"] + plan["limits"]["reservation_tokens"] > plan["limits"]["total_tokens"]:
        issues.append("Next reservation does not fit")
    if (auth.get("approved") is not True or auth.get("round_id") != plan["round_id"]
            or auth.get("proposal_sha256") != digest(plan) or not auth.get("user_message_reference")):
        issues.append("Matching new campaign authorization is missing")
    for path in (folder.parent / "admissions-v2").glob("*.json"):
        if read(path).get("admitted") is not True:
            issues.append("Prior diagnostic admission was denied. Stop this round.")
            break
    campaign_path = plan.get("campaign_path")
    if campaign_path:
        campaign_path = Path(campaign_path)
        campaign = read(campaign_path)
        campaign_auth_path = campaign_path.parent / "authorization.json"
        campaign_auth = read(campaign_auth_path) if campaign_auth_path.exists() else {}
        if (campaign_auth.get("approved") is not True
                or campaign_auth.get("campaign_id") != campaign["campaign_id"]
                or campaign_auth.get("campaign_proposal_sha256") != hashlib.sha256(campaign_path.read_bytes()).hexdigest()
                or not campaign_auth.get("user_message_reference")):
            issues.append("Matching aggregate campaign authorization is missing")
        attempts = tokens = 0
        first_ns = None
        for language, expected_hash in campaign["subplans"].items():
            directory = campaign_path.parent / language
            subpath = directory / "proposal.json"
            if hashlib.sha256(subpath.read_bytes()).hexdigest() != expected_hash:
                issues.append("Campaign subplan changed: " + language)
            if not list((directory / "request-receipts").glob("*")):
                continue
            subready = directory / "native-readiness-v2.json"
            sub = observe(directory / "request-receipts", read(subpath), read(subready) if subready.exists() else {})
            attempts += sub["request_attempts"]
            tokens += sub["known_tokens"]["total_tokens"]
            issues.extend(sub["issues"] + sub["stop_conditions"])
            if directory != folder.parent and sub["in_flight"] is not None:
                issues.append("Another trial session has a request in flight")
            for request in sub["requests"]:
                first_ns = request["pre_ns"] if first_ns is None else min(first_ns, request["pre_ns"])
            if sub["in_flight"] is not None:
                stamp = sub["in_flight"]["pre_ns"]
                first_ns = stamp if first_ns is None else min(first_ns, stamp)
        if attempts >= campaign["limits"]["requests"]:
            issues.append("Aggregate request bound reached")
        if tokens + campaign["limits"]["reservation_tokens"] > campaign["limits"]["total_tokens"]:
            issues.append("Aggregate reservation does not fit")
        if first_ns is not None and (time.time_ns() - first_ns) / 1e9 >= campaign["limits"]["round_seconds"]:
            issues.append("Aggregate round deadline reached")
        if plan.get("requires_previous_host_exit") and ready.get("previous_host_exit_observed") is not True:
            issues.append("Previous native host exit has not been observed")
    return {"admitted": not issues, "reasons": issues, "diagnostics": result,
            "note": "Read-only pre-dispatch check. Diagnostic hooks cannot block provider requests."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("register", "observe", "check", "collect"))
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--session")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--watch", action="store_true")
    args = parser.parse_args()
    plan = read(args.base / "proposal.json")
    path = args.base / "native-readiness-v2.json"
    if args.command == "collect":
        from wbc.review_receipts import capture
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError("Receipt input exceeds 64 KiB. Stop the trial.")
        payload = json.loads(raw)
        if payload.get("hook_event_name") == "PreModelRequest":
            ready = read(path) if path.exists() else {}
            auth_path = args.base / "authorization.json"
            result = gate(args.base / "request-receipts", plan, ready,
                          read(auth_path) if auth_path.exists() else {})
            for field, expected in (("session_id", ready.get("session_id")), ("model", plan["model"])):
                if not expected or payload.get(field) != expected:
                    result["reasons"].append("Dispatch identity mismatch: " + field)
            if not payload.get("turn_id") or payload.get("agent_id") is not None:
                result["reasons"].append("Dispatch turn or agent mismatch")
            result["admitted"] = not result["reasons"]
            folder = args.base / "admissions-v2"
            folder.mkdir(exist_ok=True)
            with (folder / (str(time.time_ns()) + ".json")).open("x") as stream:
                json.dump(result, stream)
        capture(payload, args.base / "request-receipts", plan["round_id"],
                plan["frozen_control_sha256"], plan["model"])
        print("{}")
        return 0
    if args.command == "register":
        if not args.session or not args.evidence:
            parser.error("register requires --session and --evidence")
        evidence = read(args.evidence)
        if evidence.get("session_id") != args.session:
            parser.error("evidence session does not match --session")
        ready = {**evidence, "evidence": {"path": str(args.evidence.resolve()),
                 "sha256": hashlib.sha256(args.evidence.read_bytes()).hexdigest()}}
        issues = readiness_issues(ready, plan)
        if issues:
            print(json.dumps({"registered": False, "reasons": issues}, indent=2))
            return 2
        with path.open("x") as stream:
            json.dump(ready, stream, indent=2)
        print(json.dumps({"registered": True, "session_id": args.session, "path": str(path)}))
        return 0
    previous = None
    while True:
        ready = read(path) if path.exists() else {}
        auth_path = args.base / "authorization.json"
        auth = read(auth_path) if auth_path.exists() else {}
        result = gate(args.base / "request-receipts", plan, ready, auth)
        output = json.dumps(result, sort_keys=True)
        if output != previous:
            print(output, flush=True)
            previous = output
        if not args.watch:
            return 0 if result["admitted"] else 2
        time.sleep(0.25)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"admitted": False, "error": str(error), "action": "Stop. Preserve evidence."}))
        raise SystemExit(2)
