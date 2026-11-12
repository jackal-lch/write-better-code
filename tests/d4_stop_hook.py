"""Fixture-only native stop probe. Never install this as a product hook.

The local scripted provider supplies synthetic counters. This helper starts no
host and makes no network call. Exact hook trust still uses the native UI.
"""
import argparse
import json
from pathlib import Path
import sys
import time


def decision(event, mode, attempts, limit):
    """Use supported synchronous fields. Keep an explicit negative control."""
    if event == "PreCompact":
        return {"continue": False, "stopReason": "Offline probe: compaction is outside this control"}
    if event == "UserPromptSubmit" and attempts >= limit:
        return {"decision": "block", "reason": "Offline probe request bound reached"}
    if event == "PostToolUse" and mode == "post-tool" and attempts >= limit:
        return {"continue": False, "stopReason": "Offline probe request bound reached"}
    if event == "PreToolUse" and mode == "unsupported-pre-tool" and attempts >= limit:
        # Deliberate negative control. The documented host rejects this field.
        return {"continue": False, "stopReason": "Unsupported negative control"}
    if event == "Stop" and mode == "stop":
        result = {"decision": "block", "reason": "Synthetic local continuation probe"}
        if attempts >= limit:
            result.update({"continue": False, "stopReason": "Offline probe request bound reached"})
        return result
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    args = parser.parse_args()
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise ValueError("Oversized hook input")
    payload = json.loads(raw)
    active = json.loads((args.base / "active-case.json").read_text())
    folder = Path(active["directory"])
    event = payload["hook_event_name"]
    if payload.get("session_id") != active["session_id"]:
        raise ValueError("Offline probe session mismatch")
    if event in ("PreModelRequest", "PostModelRequest"):
        from wbc.review_receipts import capture
        capture(payload, folder / "receipts", active["case_id"], "offline-synthetic", active["model"])
        output = {}
    else:
        from wbc.review_receipts import digest
        rows = [json.loads(p.read_text()) for p in sorted((folder / "receipts").glob("*.json"))]
        if any(r["sha256"] != digest(r["record"]) for r in rows):
            raise ValueError("Changed diagnostic receipt")
        attempts = sum(r["record"]["event"]["hook_event_name"] == "PreModelRequest" for r in rows)
        output = decision(event, active["mode"], attempts, active["limit"])
    (folder / "hook-events").mkdir(exist_ok=True)
    with (folder / "hook-events" / (str(time.time_ns()) + "-" + event + ".json")).open("x") as stream:
        json.dump({"classification": "offline native host with scripted provider; not paid model evidence",
                   "event": event, "session_id": payload.get("session_id"),
                   "turn_id": payload.get("turn_id"), "output": output}, stream)
    print(json.dumps(output))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        # The host may ignore failure on a diagnostic event. No enforcement claim.
        print(json.dumps({"continue": False, "stopReason": "Offline probe invalid: " + str(error)}))
        raise SystemExit(1)
