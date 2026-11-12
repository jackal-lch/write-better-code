"""Persistent observed-usage admission. No spending guarantee or automatic reset."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path

from .common import Gap, digest, file_hash, read, require, save


@contextmanager
def locked(location):
    location.mkdir(parents=True, exist_ok=True)
    with (location / "review-usage.lock").open("a") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise Gap("Local review reservation is busy; no additional call was admitted") from error
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def load(location):
    path = location / "review-usage.json"
    if not path.exists():
        return {"schema_version": 1, "attempts": [], "in_flight": None}
    envelope = read(path)
    data = envelope["record"]
    require(envelope["sha256"] == digest(data) and data["schema_version"] == 1, "Review usage ledger is invalid")
    require(isinstance(data["attempts"], list), "Review usage attempts are invalid")
    for attempt in data["attempts"]:
        require(attempt["usage"]["known_tokens"]["total_tokens"] <= attempt["reserved_tokens"],
                "Prior review exceeded its local token reservation; later paid calls are blocked")
        require(attempt["usage"]["status"] == "complete", "Prior reviewer usage is unknown; later paid calls are blocked")
        for path, expected in attempt["artifacts"].items():
            require(Path(path).is_file() and file_hash(path) == expected, "Prior usage receipt is missing or changed; later paid calls are blocked")
    return data


def store(location, data):
    save(location / "review-usage.json", {"sha256": digest(data), "record": data})
    with (location / "review-usage.json").open("rb") as stream:
        os.fsync(stream.fileno())
    descriptor = os.open(location, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def reserve(location, options, review_id, binding_hash):
    with locked(location):
        data = load(location)
        require(data["in_flight"] is None, "A prior review reservation is unsettled; usage is unknown")
        require(len(data["attempts"]) < options["max_calls"], "Review call allowance is exhausted")
        known = sum(a["usage"]["known_tokens"]["total_tokens"] for a in data["attempts"])
        require(known < options["token_budget"], "Observed review token allowance is exhausted")
        require(known + options["reservation_tokens"] <= options["token_budget"],
                "Local review token reservation does not fit the remaining allowance")
        data["in_flight"] = {"review_id": review_id, "binding_hash": binding_hash,
                             "reserved_tokens": options["reservation_tokens"], "options": options}
        store(location, data)
        return {"calls_before": len(data["attempts"]), "known_tokens_before": known,
                "reserved_tokens": options["reservation_tokens"], "max_calls": options["max_calls"],
                "token_budget": options["token_budget"]}


def settle(location, review_id, usage, artifacts):
    with locked(location):
        # An unknown attempt is written here and blocks every later reserve.
        path = location / "review-usage.json"
        envelope = read(path)
        data = envelope["record"]
        require(envelope["sha256"] == digest(data) and data["in_flight"]["review_id"] == review_id,
                "Review reservation changed before settlement")
        data["attempts"].append({**data["in_flight"], "usage": usage, "artifacts": artifacts})
        data["in_flight"] = None
        store(location, data)
        totals = {k: sum(a["usage"]["known_tokens"][k] for a in data["attempts"]) for k in usage["known_tokens"]}
        return {"status": "complete" if all(a["usage"]["status"] == "complete" for a in data["attempts"]) else "partial",
                "paid_calls": len(data["attempts"]), "known_tokens": totals,
                "complete_total": totals["total_tokens"] if all(a["usage"]["status"] == "complete" for a in data["attempts"]) else None}


def summary(location):
    path = location / "review-usage.json"
    if not path.exists():
        return {"status": "not_started", "paid_calls": 0, "complete_total": None}
    envelope = read(path)
    data = envelope["record"]
    require(envelope["sha256"] == digest(data), "Review usage ledger is invalid")
    for attempt in data["attempts"]:
        for artifact, expected in attempt["artifacts"].items():
            require(Path(artifact).is_file() and file_hash(artifact) == expected, "Usage receipt is missing or changed")
    fields = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")
    totals = {k: sum(a["usage"]["known_tokens"][k] for a in data["attempts"]) for k in fields}
    complete = not data["in_flight"] and all(a["usage"]["status"] == "complete" for a in data["attempts"])
    return {"status": "complete" if complete else "partial", "paid_calls": len(data["attempts"]),
            "unsettled_calls": int(data["in_flight"] is not None), "known_tokens": totals,
            "complete_total": totals["total_tokens"] if complete else None}


def release_unstarted(location, review_id):
    """A failed OS spawn proves no reviewer process started. Retain its run receipt."""
    with locked(location):
        envelope = read(location / "review-usage.json")
        data = envelope["record"]
        require(envelope["sha256"] == digest(data) and data["in_flight"]["review_id"] == review_id,
                "Review reservation changed before release")
        data["in_flight"] = None
        store(location, data)
    value = summary(location)
    if not value["paid_calls"]:
        value.update(status="not_started", complete_total=None)
    return value
