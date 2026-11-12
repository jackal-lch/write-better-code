"""Bounded review material and per-rule evidence validation. Never repair source."""
from copy import deepcopy
import json
from pathlib import Path

from .common import digest, file_hash, require


def text_file(path, name, limit=2 * 1024 * 1024):
    require(path.stat().st_size <= limit, f"Review text exceeds material limit: {name}")
    raw = path.read_bytes()
    require(b"\x00" not in raw, f"Review text is unavailable for binary input: {name}")
    text = raw.decode("utf-8")
    lines = text.splitlines()
    return {"path": name, "sha256": file_hash(path), "line_count": len(lines), "text": text,
            "numbered_text": "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1))}


def material(check, policy, pack, review_id, request_bytes):
    from .core import obligations, receipts_in
    sources, evidence, delivered_bytes = [], [], 0
    snapshot = Path(check["snapshot"])
    # No text truncation or rule selection can manufacture complete coverage.
    for name in sorted(check["binding"]["source"]):
        parts = Path(name).parts
        require(not any(p in (".env", "auth.json", ".git-credentials") or p.startswith(".env.") or p.endswith((".pem", ".key")) for p in parts),
                f"Credential-like input cannot be sent to a reviewer: {name}")
        delivered_bytes += (snapshot / name).stat().st_size
        require(delivered_bytes <= request_bytes, "Full review material exceeds review.request_bytes; no source was omitted")
        sources.append(text_file(snapshot / name, name, request_bytes))
    for index, receipt in enumerate(receipts_in({"checks": check["checks"], "scope": check.get("scope_receipts", [])})):
        for path in receipt["artifacts"]:
            delivered_bytes += Path(path).stat().st_size
            require(delivered_bytes <= request_bytes, "Full check evidence exceeds review.request_bytes; no receipt was omitted")
            entry = text_file(Path(path), f"@checks/{index}/{Path(path).name}", request_bytes)
            evidence.append(entry)
    request = {"schema_version": 1, "review_id": review_id, "binding_hash": digest(check["binding"]),
               "language": check["language"], "scope": ".", "pack": {"id": pack["id"], "version": pack["version"]},
               "obligations": obligations(pack, policy), "facts": policy.get("facts", {}),
               "contracts": policy.get("contracts", []), "declared_inputs": policy.get("inputs", []),
               "change": {"basis": "full_current_root", "source_manifest": check["binding"]["source"],
                          "limits": "No historical baseline is supplied. Assess the complete current root; historical compatibility needs evidence."},
               "source_files": sources, "evidence_files": evidence,
               "checks": check["checks"], "tools": check["binding"]["tools"],
               "custom_tools": check["binding"]["custom_tools"],
               "environment_bindings": check["binding"]["environment"],
               "configuration": policy, "language_scope": check.get("language_scope"),
               "limits": check.get("limits", [])}
    from .reviewer import prompt
    require(len(prompt(request).encode()) <= request_bytes, "Full review material exceeds review.request_bytes; no files or obligations were omitted")
    return request


def unknown_row(rule, reason):
    return {"id": rule["id"], "status": "excluded" if rule["exception"] else "unknown",
            "reason": "Explicit scoped project exception" if rule["exception"] else reason,
            "evidence": [], "missing_evidence": [] if rule["exception"] else [reason]}


def expand_wire(report, request):
    """Expand only v2 citation references. Never infer or repair semantic claims."""
    if not isinstance(report, dict) or type(report.get("schema_version")) is not int or report["schema_version"] != 2:
        return None
    canonical = deepcopy(report)
    canonical["schema_version"] = 1
    texts = {f["path"]: f for f in request["source_files"] + request["evidence_files"]}
    if not isinstance(canonical.get("rules"), list):
        return canonical  # The canonical validator owns row and identity failures.
    for row in canonical["rules"]:
        if not isinstance(row, dict) or not isinstance(row.get("evidence"), list):
            continue
        for index, citation in enumerate(row["evidence"]):
            try:
                require(isinstance(citation, dict) and set(citation) == {"path", "line", "end_line"},
                        "Invalid v2 citation structure")
                require(isinstance(citation["path"], str) and citation["path"] in texts,
                        "Citation path was not delivered")
                entry = texts[citation["path"]]
                first, last = citation["line"], citation["end_line"]
                require(type(first) is int and type(last) is int and 1 <= first <= last <= entry["line_count"],
                        "Citation range is outside delivered evidence")
                row["evidence"][index] = {**citation, "sha256": entry["sha256"],
                    "quote": "\n".join(entry["text"].splitlines()[first - 1:last])}
            except (ValueError, KeyError, TypeError) as error:
                # Leave an invalid citation, rather than repairing it or dropping
                # the whole report. Valid sibling findings must remain visible.
                row["evidence"][index] = {"invalid_wire_citation": str(error)}
    return canonical


def validate(report, request):
    """Keep valid sibling findings when another row is missing or invalid."""
    definitions = {r["id"]: r for r in request["obligations"]}
    texts = {f["path"]: f for f in request["source_files"] + request["evidence_files"]}
    problems, rows = [], []
    if (not isinstance(report, dict) or set(report) != {"schema_version", "review_id", "binding_hash", "rules"}
            or report.get("schema_version") != 1 or report.get("review_id") != request["review_id"]
            or report.get("binding_hash") != request["binding_hash"] or not isinstance(report.get("rules"), list)):
        return [unknown_row(r, "Reviewer report identity or structure is invalid") for r in definitions.values()], ["Reviewer report identity or structure is invalid"]
    groups = {}
    for row in report["rules"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] not in definitions:
            problems.append("Reviewer returned an unknown or malformed rule row")
            continue
        groups.setdefault(row["id"], []).append(row)
    for rid, rule in definitions.items():
        try:
            require(len(groups.get(rid, [])) == 1, "Required assessment row is missing or duplicated")
            row = groups[rid][0]
            require(set(row) == {"id", "status", "reason", "assessment", "evidence", "missing_evidence", "trigger", "consequence"}, "Rule row has invalid fields")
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
                    require(any(c.get("path") in {f["path"] for f in request["source_files"]} for c in row["evidence"] if isinstance(c, dict)), "A semantic verdict needs source evidence")
                if status == "not_applicable":
                    # Whole-root universal duties cannot be waived by the reviewer.
                    universal = {"ARC-01", "ARC-03", "API-01", "DEP-01", "TEST-01", "TEST-02", "DOC-01", "PERF-01"}
                    require(rid not in universal, "This baseline duty cannot be excluded as not_applicable")
                if status == "violation":
                    require(all(isinstance(row[k], str) and row[k].strip() for k in ("trigger", "consequence")), "Violation needs a trigger and consequence")
            for citation in row["evidence"]:
                require(isinstance(citation, dict) and set(citation) == {"path", "line", "end_line", "sha256", "quote"}, "Invalid citation structure")
                entry = texts.get(citation["path"])
                require(entry is not None, "Citation path was not delivered")
                first, last = citation["line"], citation["end_line"]
                require(type(first) is int and type(last) is int and 1 <= first <= last <= entry["line_count"], "Citation range is outside delivered evidence")
                require(citation["sha256"] == entry["sha256"], "Citation hash differs from delivered evidence")
                require(citation["quote"] == "\n".join(entry["text"].splitlines()[first - 1:last]), "Citation quote differs from delivered lines")
            rows.append(row)
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            reason = f"{rid}: {error}"
            problems.append(reason)
            rows.append(unknown_row(rule, reason))
    return rows, problems
