"""Bounded review material and per-rule evidence validation. Never repair source."""
from copy import deepcopy
import hashlib
import os
from pathlib import Path

from .common import digest, require
from .rulesets.identity import RuleIdentity
from .rulesets.redlines import semantic_redlines


def text_file(path, name, limit=2 * 1024 * 1024):
    require(path.stat().st_size <= limit, f"Review text exceeds material limit: {name}")
    raw = path.read_bytes()
    require(b"\x00" not in raw, f"Review text is unavailable for binary input: {name}")
    text = raw.decode("utf-8")
    lines = text.splitlines()
    return {"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "line_count": len(lines), "text": text,
            "numbered_text": "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1))}


def request_digest(request):
    return digest({k: v for k, v in request.items() if k != "request_hash"})


def citation_index(request):
    by_path = {}
    for origin, collection in (("source", "source_files"), ("command", "evidence_files")):
        for index, entry in enumerate(request[collection]):
            items = by_path.setdefault(entry["path"], {})
            items[f"{origin}:{index}"] = (origin, entry)
    return by_path


def resolve_citation(citation, by_path, *, canonical):
    """Resolve one frozen item for the range, text, digest, and evidence origin."""
    fields = {"path", "line", "end_line"}
    if canonical:
        fields.update(("sha256", "quote"))
    require(isinstance(citation, dict) and set(citation) in (fields, fields | {"material_id"}),
            "Invalid citation structure")
    path = citation["path"]
    require(isinstance(path, str) and path in by_path, "Citation path was not delivered")
    items = by_path[path]
    if "material_id" in citation:
        key = citation["material_id"]
        require(isinstance(key, str) and key in items and items[key][1].get("material_id") == key,
                f"Citation material_id was not delivered for {path}")
        origin, entry = items[key]
    else:
        require(len(items) == 1, f"Ambiguous citation path {path} needs its delivered material_id")
        (origin, entry), = items.values()
    first, last = citation["line"], citation["end_line"]
    require(type(first) is int and type(last) is int and 1 <= first <= last <= entry["line_count"],
            "Citation range is outside delivered evidence")
    quote = "\n".join(entry["text"].splitlines()[first - 1:last])
    if canonical:
        require(citation["sha256"] == entry["sha256"], "Citation hash differs from delivered evidence")
        require(citation["quote"] == quote, "Citation quote differs from delivered lines")
    return origin, {**citation, "sha256": entry["sha256"], "quote": quote}


def material(check, policy, pack, review_id, request_bytes):
    from .core import review_duties, receipts_in
    sources, evidence, delivered_bytes = [], [], 0
    snapshot = Path(check["snapshot"])
    # No text truncation or rule selection can manufacture complete coverage.
    for name in sorted(check["binding"]["source"]):
        expected = check["binding"]["source"][name]
        for checked in (name, *([expected["target"]] if "target" in expected else [])):
            parts = Path(checked).parts
            require(not any(p in (".env", "auth.json", ".git-credentials") or p.startswith(".env.") or p.endswith((".pem", ".key")) for p in parts),
                    f"Credential-like input cannot be sent to a reviewer: {name}")
        candidate = snapshot / name
        if expected.get("kind") == "symlink":
            require(candidate.is_symlink() and os.readlink(candidate) == expected["link"],
                    f"Review source changed: {name}")
        else:
            require(not candidate.is_symlink(), f"Review source changed: {name}")
        delivered_bytes += candidate.stat().st_size
        require(delivered_bytes <= request_bytes, "Full review material exceeds review.request_bytes; no source was omitted")
        entry = text_file(candidate, name, request_bytes)
        require(entry["sha256"] == expected["sha256"], f"Review source changed: {name}")
        sources.append(entry)
    for index, receipt in enumerate(receipts_in({"checks": check["checks"], "scope": check.get("scope_receipts", [])})):
        for path in receipt["artifacts"]:
            delivered_bytes += Path(path).stat().st_size
            require(delivered_bytes <= request_bytes, "Full check evidence exceeds review.request_bytes; no receipt was omitted")
            entry = text_file(Path(path), f"@checks/{index}/{Path(path).name}", request_bytes)
            require(entry["sha256"] == receipt["artifacts"][path], f"Review evidence changed: {path}")
            evidence.append(entry)
    request = {"schema_version": 1, "review_id": review_id, "binding_hash": digest(check["binding"]),
               "language": check["language"], "scope": ".", "pack": {"id": pack["id"], "version": pack["version"]},
               "obligations": review_duties(pack, policy),
               "redline_obligations": semantic_redlines(check["language"]),
               "facts": policy.get("facts", {}),
               "contracts": policy.get("contracts", []), "declared_inputs": policy.get("inputs", []),
               "change": {"basis": "full_current_root", "source_manifest": check["binding"]["source"],
                          "limits": "No historical baseline is supplied. Assess the complete current root; historical compatibility needs evidence."},
               "source_files": sources, "evidence_files": evidence,
               "checks": check["checks"], "tools": check["binding"]["tools"],
               "custom_tools": check["binding"]["custom_tools"],
               "environment_bindings": check["binding"]["environment"],
               "configuration": policy, "language_scope": check.get("language_scope"),
               "limits": check.get("limits", [])}
    for items in citation_index(request).values():
        if len(items) > 1:
            for key, (_, entry) in items.items():
                entry["material_id"] = key
    from .reviewer import prompt
    if any(RuleIdentity.obligation(rule) != RuleIdentity.baseline(pack, rule["id"]) for rule in request["obligations"]):
        request["schema_version"] = 2
        request["request_hash"] = request_digest(request)
    require(len(prompt(request).encode()) <= request_bytes, "Full review material exceeds review.request_bytes; no files or obligations were omitted")
    return request


def unknown_row(rule, reason, *, qualified=False):
    return {"id": rule["id"], **(RuleIdentity.obligation(rule).origin() if qualified else {}),
            "status": "excluded" if rule["exception"] else "unknown",
            "reason": "Explicit scoped project exception" if rule["exception"] else reason,
            "evidence": [], "missing_evidence": [] if rule["exception"] else [reason]}


def expand_wire(report, request):
    """Expand wire citation references against the frozen request material."""
    composed = request["schema_version"] == 2
    if (not isinstance(report, dict) or type(report.get("schema_version")) is not int
            or report["schema_version"] != (4 if composed else 2)):
        return None
    canonical = deepcopy(report)
    canonical["schema_version"] = 3 if composed else 1
    by_path = citation_index(request)
    if not isinstance(canonical.get("rules"), list):
        return canonical  # The canonical validator owns row and identity failures.
    for row in canonical["rules"]:
        if not isinstance(row, dict) or not isinstance(row.get("evidence"), list):
            continue
        for index, citation in enumerate(row["evidence"]):
            try:
                _, row["evidence"][index] = resolve_citation(citation, by_path, canonical=False)
            except (ValueError, KeyError, TypeError) as error:
                # Leave an invalid citation, rather than repairing it or dropping
                # the whole report. Valid sibling findings must remain visible.
                row["evidence"][index] = {"invalid_wire_citation": str(error)}
    return canonical


def validate(report, request):
    """Keep valid sibling findings when another row is missing or invalid."""
    definitions = {RuleIdentity.obligation(r): r for r in request["obligations"]}
    composed = request["schema_version"] == 2
    foreign = any(ref != RuleIdentity.baseline(request["pack"], ref.rule_id) for ref in definitions)
    header = {"schema_version": 3 if composed else 1, "review_id": request["review_id"],
              "binding_hash": request["binding_hash"]}
    if composed:
        header["request_hash"] = request_digest(request)
    by_path = citation_index(request)
    problems, rows = [], []
    if (len(definitions) != len(request["obligations"])
            or (not composed and foreign)
            or request.get("request_hash") != header.get("request_hash")
            or not isinstance(report, dict) or type(report.get("schema_version")) is not int
            or {k: v for k, v in report.items() if k != "rules"} != header or not isinstance(report.get("rules"), list)):
        reason = "Reviewer report identity or structure is invalid"
        return [unknown_row(r, reason, qualified=composed or foreign) for r in request["obligations"]], [reason]
    groups = {}
    identity_fields = ("id", "pack_id", "pack_version", "scope") if composed else ("id",)
    for row in report["rules"]:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in identity_fields):
            problems.append("Reviewer returned an unknown or malformed rule row")
            continue
        ref = RuleIdentity.obligation(row) if composed else RuleIdentity.baseline(request["pack"], row["id"])
        if ref not in definitions:
            problems.append(f"Reviewer returned an unrequested rule: {ref}")
            continue
        groups.setdefault(ref, []).append(row)
    for ref, rule in definitions.items():
        try:
            require(len(groups.get(ref, [])) == 1, "Required assessment row is missing or duplicated")
            row = groups[ref][0]
            require(set(row) == {*identity_fields, "status", "reason", "assessment", "evidence", "missing_evidence", "trigger", "consequence"}, "Rule row has invalid fields")
            require(all(isinstance(row[k], str) for k in ("trigger", "consequence")), "Invalid finding text")
            status = row["status"]
            require(status in ("pass", "violation", "unknown", "not_applicable", "excluded"), "Invalid rule status")
            require(isinstance(row["reason"], str) and row["reason"].strip(), "Rule reason is missing")
            require(isinstance(row["assessment"], dict) and set(row["assessment"]) == {"scope", "verification", "counterexample_search", "limits"}
                    and all(isinstance(v, str) and v.strip() for v in row["assessment"].values()), "Rule assessment is incomplete")
            require(isinstance(row["missing_evidence"], list) and all(isinstance(s, str) and s.strip() for s in row["missing_evidence"]), "Invalid missing_evidence")
            require(isinstance(row["evidence"], list), "Invalid citations")
            if rule["exception"]:
                require(status == "excluded", "Explicit project exclusion was not preserved")
            else:
                require(status != "excluded", "Reviewer cannot create project exclusions")
                if status == "unknown":
                    require(row["missing_evidence"], "Unknown assessment needs the actual missing evidence")
                else:
                    require(not row["missing_evidence"], "A complete assessment cannot retain required evidence gaps")
                    require(row["evidence"], "A complete assessment needs citations")
                if status == "not_applicable":
                    # Whole-root universal duties cannot be waived by the reviewer.
                    universal = {"ARC-01", "ARC-03", "API-01", "DEP-01", "TEST-01", "TEST-02", "DOC-01", "PERF-01"}
                    require(ref.pack_id != request["pack"]["id"] or ref.rule_id not in universal,
                            "This baseline duty cannot be excluded as not_applicable")
                if status == "violation":
                    require(all(isinstance(row[k], str) and row[k].strip() for k in ("trigger", "consequence")), "Violation needs a trigger and consequence")
            origins = set()
            for citation in row["evidence"]:
                if isinstance(citation, dict) and set(citation) == {"invalid_wire_citation"}:
                    raise ValueError(f"Invalid wire citation: {citation['invalid_wire_citation']}")
                origin, _ = resolve_citation(citation, by_path, canonical=True)
                origins.add(origin)
            if status in ("pass", "violation", "not_applicable"):
                require("source" in origins, "A semantic verdict needs source evidence")
            rows.append(row)
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            reason = f"{ref if composed else ref.rule_id}: {error}"
            problems.append(reason)
            rows.append(unknown_row(rule, reason, qualified=composed))
    return rows, problems
