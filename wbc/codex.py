"""Codex command-hook protocol. All checks and verdicts belong to the shared core.

This module can be called by absolute path from an installed hook. It does not
start Codex, read transcripts, approve trust, review semantics, or edit source.
"""
if __package__ in (None, ""):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "wbc"

import argparse
import _thread
import json
from pathlib import Path
import signal
import sys
import threading
import time
import uuid

from .common import Gap, digest, read, require, save
from .core import ITERATION_REVIEW, context, operate, state_location, verdict
from .installation import locked
from .rulesets.identity import RuleIdentity

EVENTS = {"SessionStart", "UserPromptSubmit", "PostToolUse", "Stop", "Interrupt"}
CONTEXT_LIMIT = 192 * 1024
CHECK_SECONDS = 480
FEEDBACK = (ITERATION_REVIEW + " The coding agent owns repair and evidence-backed rebuttal. Use current rule, "
            "location, trigger, consequence, and evidence. Verify changed source afresh. "
            "Unknowns are gaps, not repair instructions. For independent review, "
            "call wbc review only on explicit request. Never ask for a token budget or a reviewer setup. "
            "A hook's zero transport exit is not a WBC pass. Read full results when linked. "
            "No more than two actionable repair continuations belong to one originating turn.")


def incomplete(reason):
    return {**verdict([], False), "findings": [], "gaps": [{"reason": reason}],
            "freshness": "unavailable", "semantic_status": "not_run",
            "full_policy_acceptance": verdict([], False)}


def identity(value, field):
    require(isinstance(value, str) and 0 < len(value) <= 512, "Missing or invalid Codex " + field)
    return digest(value)


def summary(result):
    fields = ("operation", "requested_scope", "exit_code", "verdict", "assessment_complete",
              "full_policy_acceptance", "freshness", "semantic_status", "findings", "gaps",
              "review_issues", "usage", "evidence_path", "review_evidence_path", "language_scope", "optional_duties")
    compact = {k: result[k] for k in fields if k in result}
    duties = [{**RuleIdentity.obligation(row)._asdict(), "status": row["deterministic_status"],
               "reason": row["reason"], **({"observation": row["observation"]} if "observation" in row else {})}
              for row in result.get("obligations", []) if "deterministic_status" in row]
    if duties:
        compact["optional_duties"] = duties
    return compact


def retain_status(location, binding, value, event):
    record = {"binding": binding, "result": summary(value), "event": event,
              "delivery": {"status": "payload_prepared", "model_receipt": "not_observed"}}
    # Interrupt and main error paths can overlap other event writers.
    with locked(location / "status-lock"):
        save(location / "status.json", {"sha256": digest(record), "record": record})


def status_observation(location, binding):
    """Expose native gaps directly through ordinary status, even after host exit 0."""
    path = location / "codex/status.json"
    if not path.exists():
        setup = location / "codex-installation.json"
        if setup.exists():
            try:
                if read(setup).get("status") != "removed":
                    return incomplete("No native hook observation is retained; configured hooks and trust do not prove activation or model receipt")
            except (OSError, ValueError, AttributeError):
                return incomplete("Native installation observation is unreadable; use explicit CLI")
        return None
    try:
        envelope = read(path)
        record = envelope["record"]
        require(envelope["sha256"] == digest(record), "Invalid native observation record")
        if record["binding"] is None:
            value = incomplete("Native observation is unbound; no current findings are authorized")
            value["gaps"] += record["result"].get("gaps", [])
            return value
        require(record["binding"] == binding, "Native observation is interrupted, unbound, or stale; use explicit checks")
        return {**record["result"], "event": record["event"], "delivery": record["delivery"]}
    except (Gap, OSError, ValueError, KeyError, TypeError) as error:
        return incomplete(str(error))


def checked(root, language, state, phase, cancelled, interrupt=None):
    """Interrupt only this hook's shared-core work. Core cleans its owned groups."""
    stop = threading.Event()
    deadline = time.monotonic() + CHECK_SECONDS
    def watch():
        while not stop.wait(0.05):
            if cancelled() or time.monotonic() >= deadline:
                (interrupt or _thread.interrupt_main)()
                return
    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    try:
        if cancelled():
            return incomplete("Native check cancelled before dispatch")
        result = operate("check", root, language, state=state, phase=phase)
    finally:
        stop.set()
        watcher.join()
    if cancelled() or time.monotonic() >= deadline:
        return incomplete("Native check interrupted, superseded, or exceeded its 480-second deadline; late findings suppressed")
    return result


def context_value(value):
    """Keep full guidance and feedback; leave raw provenance in the delivery record."""
    delivered = dict(value)
    guidance = value.get("guidance")
    if isinstance(guidance, dict):
        delivered["guidance"] = {k: v for k, v in guidance.items() if k != "binding"}
        if "binding" in guidance:
            delivered["guidance"]["binding_hash"] = digest(guidance["binding"])
    current = value.get("current")
    if isinstance(current, dict):
        delivered["current"] = summary(current)
        for key in ("schema_version", "project", "language", "pack", "limits", "facts",
                    "required_facts", "contracts", "declared_inputs", "configuration"):
            if key in current:
                delivered["current"][key] = current[key]
        if "binding" in current:
            delivered["current"]["binding_hash"] = digest(current["binding"])
        if isinstance(current.get("native_integration"), dict):
            delivered["current"]["native_integration"] = summary(current["native_integration"])
    return delivered


def context_output(event, value, path):
    text = json.dumps(context_value(value), ensure_ascii=True, sort_keys=True)
    if len(text.encode()) > CONTEXT_LIMIT:
        text = json.dumps({"result": incomplete("Native context exceeds 192 KiB; read the full delivery record before editing"),
                           "delivery_record": str(path), "feedback_instructions": FEEDBACK})
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}


def stop_message(value):
    text = json.dumps(value, sort_keys=True)
    if len(text) > 12000:
        current = value["current"]
        text = json.dumps({"delivery_record": value["delivery_record"],
                           "full_policy_acceptance": current["full_policy_acceptance"],
                           "reason": "Stop feedback exceeds the preview limit. Read the full delivery record.",
                           "preview": text[:4000]})
    return {"systemMessage": text}


def validate_session(session):
    require(isinstance(session, dict) and isinstance(session.get("turns"), dict)
            and isinstance(session.get("chains"), dict), "Invalid Codex lifecycle record; use explicit CLI")
    for chain in session["chains"].values():
        require(type(chain.get("count")) is int and 0 <= chain["count"] <= 2
                and isinstance(chain.get("offered"), list), "Invalid Codex continuation allowance; use explicit CLI")
    for entry in session["turns"].values():
        require(entry.get("origin") in session["chains"] and type(entry.get("dirty")) is bool
                and isinstance(entry.get("stops"), list), "Invalid Codex turn record; use explicit CLI")


def handle(payload, project, language, state=None, *, parent_lease=None):
    root = Path(project).resolve()
    event = payload.get("hook_event_name")
    require(event in EVENTS, "Unsupported Codex event; use the explicit WBC CLI")
    cwd = Path(payload.get("cwd", "")).resolve()
    require(cwd == root or cwd.is_relative_to(root), "Codex cwd is outside the installed language root")
    # Inherited parent hooks must not act on a neighboring nested project.
    for directory in (cwd, *cwd.parents):
        if directory == root:
            break
        require(not any((directory / name).exists() for name in (".wbc.json", "go.mod", "Cargo.toml")),
                "Nested language/project root is outside this Codex installation")
    require(not payload.get("agent_id"), "Subagent lifecycle is unsupported; use the explicit CLI")
    sid = identity(payload.get("session_id"), "session_id")
    turn = None if event == "SessionStart" else identity(payload.get("turn_id"), "turn_id")
    location = state_location(root, language, state) / "codex"
    session_dir = location / "sessions" / sid
    session_dir.mkdir(parents=True, exist_ok=True)
    active_path = session_dir / "active.json"
    def interrupted(t):
        return (session_dir / (t + ".interrupted")).exists()
    # Interrupt must never wait for a running check's lock. No PID from an input
    # or retained record is signalled. The owning hook observes this tombstone.
    if event == "Interrupt":
        (session_dir / (turn + ".interrupted")).touch(exist_ok=True)
        value = incomplete("Native turn interrupted; cancellation requested for WBC-owned work; late delivery is suppressed")
        save(session_dir / (turn + "-interrupt.json"), value)
        retain_status(location, None, value, event)
        return {"systemMessage": json.dumps({"WBC": value, "turn": turn})}
    if event == "UserPromptSubmit":
        with locked(session_dir / "control"):
            # Duplicate deliveries keep the generation, so they cannot reset limits.
            active = read(active_path) if active_path.exists() else {}
            if active.get("turn") != turn:
                save(active_path, {"turn": turn, "generation": uuid.uuid4().hex})
    with locked(location):
        session_path = session_dir / "state.json"
        session = read(session_path) if session_path.exists() else {"seen": None, "turns": {}, "chains": {}}
        validate_session(session)
        session.setdefault("issued", {})
        require(isinstance(session["issued"], dict) and all(origin in session["chains"]
                for origin in session["issued"].values()), "Invalid Codex issued-continuation record")
        active = read(active_path) if active_path.exists() else {}
        generation = active.get("generation")
        def cancelled():
            current = read(active_path) if active_path.exists() else {}
            return bool((parent_lease is not None and parent_lease.lost.is_set())
                        or (turn and (interrupted(turn) or current.get("turn") != turn
                                     or current.get("generation") != generation)))
        # Never read prompt/tool text, transcript files, or last assistant text as
        # evidence. Only an exact WBC-issued continuation prompt carries a chain.
        if turn and cancelled():
            return {"systemMessage": "WBC: interrupted or superseded turn; no current findings delivered. Use wbc status."}
        try:
            binding = context(root, language)[-1]
            key = digest(binding)
        except (Gap, OSError, ValueError, KeyError, TypeError) as error:
            binding, key = None, None
            result = incomplete(str(error))
        record_path = session_dir / (uuid.uuid4().hex + ".json")
        value = {"feedback_instructions": FEEDBACK, "delivery_record": str(record_path),
                 "delivery": {"status": "payload_prepared", "model_receipt": "not_observed"}}
        output = {}
        if event == "SessionStart":
            require(payload.get("source") in ("startup", "resume", "clear", "fork", "compact"),
                    "Unsupported Codex session source")
            value["guidance"] = operate("prepare", root, language, state=state)
            value["current"] = operate("status", root, language, state=state)
            value["lifecycle_limit"] = "Compaction delivery is implemented for source=compact, but native receipt is not qualified. Use wbc prepare and status after compaction."
            if session["seen"] is None:
                session["seen"] = key
            output = context_output(event, value, record_path)
        else:
            turns = session["turns"]
            if event == "UserPromptSubmit" and turn not in turns:
                require(isinstance(payload.get("prompt"), str), "Missing Codex prompt field")
                origin = session["issued"].get(digest(payload["prompt"]), turn)
                session["chains"].setdefault(origin, {"count": 0, "offered": []})
                turns[turn] = {"origin": origin, "dirty": key != session["seen"],
                               "early": None, "full": None, "stops": []}
            require(turn in turns, "Missing UserPromptSubmit lifecycle; automatic continuation is unsupported. Use explicit WBC CLI")
            entry = turns[turn]
            chain = session["chains"][entry["origin"]]
            if event == "UserPromptSubmit":
                if session["seen"] is None:
                    value["guidance"] = operate("prepare", root, language, state=state)
                    entry["dirty"] = False
                value["current"] = operate("status", root, language, state=state)
                value["automatic_checks"] = "not_run"
                output = context_output(event, value, record_path)
            else:
                changed = key is not None and key != session["seen"]
                entry["dirty"] = entry["dirty"] or changed
                phase = "early" if event == "PostToolUse" else "full"
                if key is not None and entry["dirty"] and entry[phase] != key:
                    # A full matching core result also satisfies early scheduling.
                    cached = operate("status", root, language, state=state)
                    if cached.get("binding") == binding and cached.get("evidence_scope") == "full":
                        result = cached
                        value["automatic_checks"] = "coalesced_full_evidence"
                    else:
                        result = checked(root, language, state, phase, cancelled,
                                         parent_lease.interrupt if parent_lease is not None else None)
                        value["automatic_checks"] = phase
                    entry[phase] = key
                elif key is not None:
                    result = operate("status", root, language, state=state)
                    value["automatic_checks"] = "not_run_unchanged_binding"
                if cancelled():
                    result = incomplete("Native turn interrupted or superseded; late output suppressed")
                elif binding is not None and context(root, language)[-1] != binding:
                    result = incomplete("Inputs changed before native delivery; stale findings suppressed")
                value["current"] = summary(result)
                if event == "PostToolUse":
                    if changed or key is None:
                        output = context_output(event, value, record_path)
                else:
                    require(type(payload.get("stop_hook_active")) is bool, "Missing Codex stop_hook_active")
                    stop_key = digest({"binding": key, "result": summary(result)})
                    # Current findings, never the numeric exit alone, admit repair.
                    actionable = (not cancelled() and key is not None and entry["dirty"]
                                  and result.get("freshness") == "current" and bool(result.get("findings"))
                                  and not (payload["stop_hook_active"] and chain["count"] == 0))
                    if actionable and stop_key not in entry["stops"] and key not in chain["offered"] and chain["count"] < 2:
                        chain["count"] += 1
                        chain["offered"].append(key)
                        reason = (f"WBC repair {uuid.uuid4().hex}. Origin {entry['origin']}; continuation {chain['count']}/2. "
                                  + FEEDBACK + " Current supported findings: "
                                  + json.dumps(summary(result), sort_keys=True)[:6000]
                                  + ". Read the full delivery record: " + str(record_path))
                        session["issued"][digest(reason)] = entry["origin"]
                        output = {"decision": "block", "reason": reason}
                    else:
                        value["continuation"] = "not_requested: unchanged finding, no actionable finding, incomplete evidence, or two-continuation limit"
                        # Stop has no additionalContext channel. Expose the actual
                        # gaps directly without spending a turn to acknowledge them.
                        output = stop_message(value)
                    entry["stops"].append(stop_key)
        # Recheck at the delivery boundary for every context path, including
        # start/resume and prompt delivery. Earlier checks cannot cover later edits.
        reason = None
        try:
            if binding is not None and context(root, language)[-1] != binding:
                reason = "Inputs changed at native delivery; stale context and findings suppressed"
        except (Gap, OSError, ValueError, KeyError, TypeError) as error:
            reason = str(error)
        if turn and cancelled():
            reason = "Native turn interrupted or superseded at delivery; late output suppressed"
        if reason:
            value.pop("guidance", None)
            value["current"] = incomplete(reason)
            output = (context_output(event, value, record_path) if event != "Stop"
                      else stop_message(value))
        if key is not None:
            session["seen"] = key
        save(session_path, session)
        save(record_path, {"event": event, "turn": turn, "binding": binding,
                           "payload": value, "native_output": output})
        save(location / "latest.json", {"record": str(record_path), "payload": value})
        retain_status(location, binding if not (turn and cancelled()) else None,
                      value.get("current", value.get("guidance", incomplete("No native result"))), event)
        return output


def main(argv=None):
    parser = argparse.ArgumentParser(description="WBC Codex command hook; not a coding-agent launcher")
    parser.add_argument("--project", required=True)
    parser.add_argument("--language", required=True, choices=("go", "rust"))
    parser.add_argument("--state")
    parser.add_argument("--parent-fd", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    from .codex_worker import ParentLease, dispatch
    lease = ParentLease(args.parent_fd) if args.parent_fd is not None else None
    def interrupted(signum, frame):
        if lease is not None:
            lease.interrupt()
            return
        raise KeyboardInterrupt
    previous = signal.signal(signal.SIGTERM, interrupted)
    try:
        if lease is not None:
            lease.start()
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        require(len(raw) <= 1024 * 1024, "Codex event exceeds 1 MiB")
        payload = json.loads(raw)
        require(isinstance(payload, dict), "Codex event must be an object")
        if lease is None and payload.get("hook_event_name") in ("PostToolUse", "Stop"):
            arguments = ["--project", args.project, "--language", args.language]
            if args.state is not None:
                arguments += ["--state", args.state]
            output = dispatch(arguments, raw)
        else:
            output = handle(payload, args.project, args.language, args.state, parent_lease=lease)
    except (Gap, OSError, ValueError, KeyError, TypeError, KeyboardInterrupt) as error:
        value = incomplete(str(error) or "WBC hook interrupted; run wbc status for current evidence")
        output = {"systemMessage": json.dumps({"WBC": value})}
        try:
            retain_status(state_location(Path(args.project).resolve(), args.language, args.state) / "codex",
                          None, value, "unavailable")
        except (Gap, OSError, ValueError, KeyboardInterrupt):
            pass
    finally:
        if lease is not None:
            lease.close()
        signal.signal(signal.SIGTERM, previous)
    if lease is not None and lease.lost.is_set():
        # The native receiver has gone away. Retain incomplete evidence, but do
        # not publish a late result to a disconnected pipe.
        return 0
    print(json.dumps(output, sort_keys=True))
    # Codex exit 2 means block/continue, not the shared incomplete verdict. Never
    # translate core exit 2 into an acknowledgment-only model continuation.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
