"""Diagnostic-only durable request receipts. Safe to invoke as an isolated script."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import uuid

LIMIT = 64 * 1024
FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def capture(payload, folder, review_id, binding_hash, expected_model):
    """Persist before acknowledging the event. Never write model guidance."""
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not isinstance(payload, dict):
        raise ValueError("Invalid native diagnostic payload")
    # Do not retain transcript paths, arbitrary error text, prompts, or credentials.
    event = {k: payload[k] for k in ("hook_event_name", "session_id", "turn_id", "model", "agent_id", "agent_type", "status", "token_usage") if k in payload}
    with (folder / "sequence.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        files = list(folder.glob("*.json")) + list(folder.glob("*.pending"))
        if len(files) >= 256:
            raise ValueError("Request receipt count exceeds 256")
        record = {"schema_version": 1, "review_id": review_id, "binding_hash": binding_hash,
                  "expected_model": expected_model, "event_id": uuid.uuid4().hex,
                  "sequence": len(files) + 1, "recorded_ns": time.time_ns(), "event": event}
        path = folder / f"{record['sequence']:06d}-{record['event_id']}.json"
        pending = path.with_suffix(".pending")
        fd = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as stream:
            json.dump({"sha256": digest(record), "record": record}, stream, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        pending.replace(path)
        descriptor = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    return path


def measure(folder, review_id, binding_hash, model, session_ids):
    """Require ordered pairs for every request, including retries in a turn."""
    folder = Path(folder)
    known = dict.fromkeys(FIELDS, 0)
    issues, opened, completed_turns, seen, artifacts = [], {}, set(), set(), {}
    posts = pres = 0
    identity_mismatch = False
    paths = sorted(folder.glob("*.json"))
    if not paths:
        issues.append("No durable request receipts were recorded")
    if list(folder.glob("*.pending")):
        issues.append("An incomplete request receipt remains")
    total_bytes = 0
    for index, path in enumerate(paths, 1):
        try:
            if not path.is_file() or path.is_symlink():
                raise ValueError("Unsupported request receipt file")
            total_bytes += path.stat().st_size
            if index > 256 or total_bytes > 1024 * 1024 or path.stat().st_size > LIMIT:
                raise ValueError("Request receipt bounds were exceeded")
            raw = path.read_bytes()
            artifacts[str(path)] = hashlib.sha256(raw).hexdigest()
            envelope = json.loads(raw)
            record = envelope["record"]
            if (envelope["sha256"] != digest(record) or record["schema_version"] != 1 or
                    record["review_id"] != review_id or record["binding_hash"] != binding_hash or
                    record["expected_model"] != model or record["sequence"] != index or
                    record["event_id"] in seen):
                identity_mismatch = True
                raise ValueError("Request receipt identity, sequence, or hash is invalid")
            seen.add(record["event_id"])
            event = record["event"]
            if (not isinstance(event.get("session_id"), str) or not isinstance(event.get("turn_id"), str)
                    or not event["turn_id"] or event["session_id"] not in session_ids or event.get("model") != model
                    or event.get("agent_id") is not None):
                identity_mismatch = True
                raise ValueError("Native request session, turn, or model does not match this reviewer")
            key = (event["session_id"], event["turn_id"])
            kind = event["hook_event_name"]
            if kind == "PreModelRequest":
                pres += 1
                if key in opened or key in completed_turns:
                    raise ValueError("Duplicate or out-of-order request start")
                opened[key] = event
            elif kind == "PostModelRequest":
                posts += 1
                if key not in opened:
                    raise ValueError("Missing request start or duplicate request completion")
                del opened[key]
                if event.get("status") not in ("completed", "failed", "cancelled"):
                    raise ValueError("Unknown request outcome")
                if event["status"] in ("completed", "cancelled"):
                    completed_turns.add(key)
                usage = event.get("token_usage")
                if (not isinstance(usage, dict) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in FIELDS)
                        or usage["cached_input_tokens"] > usage["input_tokens"]
                        or usage["total_tokens"] != usage["input_tokens"] + usage["output_tokens"]):
                    raise ValueError("Native request usage is missing or invalid")
                for field in FIELDS:
                    known[field] += usage[field]
            else:
                raise ValueError("Unexpected diagnostic event")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            issues.append(f"{path.name}: {error}")
    if opened or pres != posts:
        issues.append("Started requests do not match completed request receipts")
    return {"complete": bool(paths) and pres > 0 and not issues, "known_tokens": known,
             "pre_requests": pres, "post_requests": posts, "issues": issues, "artifacts": artifacts,
             "identity_mismatch": identity_mismatch}


def reconcile(receipt, native, review_id, binding_hash, model, *, raw):
    """A completed request receipt can survive an outer failure. Semantics stay separate."""
    sessions = []
    terminal, malformed = False, False
    for line in raw.splitlines():
        try:
            event = json.loads(line)
            if event.get("type") == "thread.started":
                sessions.append(event["thread_id"])
            terminal = terminal or event.get("type") == "turn.completed"
        except (ValueError, KeyError, AttributeError):
            malformed = True
    request = measure(receipt.get("request_receipts", "/wbc/no-request-receipts"), review_id, binding_hash, model, sessions)
    issues = list(request["issues"])
    if len(sessions) != 1 or malformed:
        issues.append("Native session stream is missing, duplicated, or malformed")
    native_known = native["known_tokens"]
    if terminal and not native.get("stream_complete", False):
        issues.append("Native completion usage is missing or invalid")
    if terminal and request["known_tokens"] != native_known:
        issues.append("Native stream and request usage counters disagree")
    complete = request["complete"] and len(sessions) == 1 and not malformed and not issues
    known = request["known_tokens"] if request["complete"] or not native.get("stream_complete", False) else native_known
    if not request["pre_requests"]:
        known = native_known
    usage = {"status": "complete" if complete else "partial", "known_tokens": known,
             "native_known_tokens": native_known, "request_known_tokens": request["known_tokens"],
             "complete_total": known["total_tokens"] if complete else None,
             "pre_requests": request["pre_requests"], "post_requests": request["post_requests"]}
    return usage, issues, request["artifacts"], request["identity_mismatch"]


def main():
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("Native diagnostic payload exceeds 64 KiB")
        capture(json.loads(raw), os.environ["WBC_REVIEW_RECEIPTS"], os.environ["WBC_REVIEW_ID"],
                os.environ["WBC_REVIEW_BINDING"], os.environ["WBC_REVIEW_MODEL"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"WBC request receipt could not be persisted: {error}", file=sys.stderr)
        print("{}")
        return 1
    print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
