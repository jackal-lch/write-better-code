"""Artifact checks for the system design skill's document workflow."""
import hashlib
import json
from pathlib import Path
import re

import yaml


class ReviewLoader(yaml.SafeLoader):
    """Reject ambiguous fields in decision and authority records."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError("duplicate YAML key in review data")
        return result


def text(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing text for {key}")
    return value.strip()


def read_yaml(path):
    data = yaml.load(path.read_text(), Loader=ReviewLoader)
    if not isinstance(data, dict) or data.get("schema_version") != 2:
        raise ValueError(f"{path}: document gate requires schema_version 2")
    return data


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(document):
    data = document.read_bytes()
    sections = {}
    for passage in re.split(r"\n[ \t]*\n", data.decode().replace("\r\n", "\n")):
        content = passage.strip()
        if content:
            sections[str(len(sections) + 1)] = {"passage": content, "decisions": []}
    if not sections:
        raise ValueError("empty design document")
    return {"schema_version": 2, "document_sha256": digest(data),
            "sections": sections, "decisions": {}}


def source(entry, directory):
    locator = text(entry, "locator")
    excerpt = text(entry, "quote")
    path = directory / text(entry, "snapshot")
    if excerpt not in path.read_text():
        raise ValueError(f"source passage missing: {locator}")
    return f"{locator} | {excerpt}"


def decision_frame(manifest, key, directory):
    entry = manifest["decisions"][key]
    if "frame" not in entry or "frame_receipt" not in entry:
        raise ValueError(f"{key}: add frame and frame_receipt paths and run frame before prepare")
    frame = read_yaml(directory / text(entry, "frame"))
    if {"catalog_decision", "options", "recommendation", "recommended_check"} & frame.keys():
        raise ValueError("put catalog choices and recommendations in the later assessment")
    fields = ("need", "normal_case", "failure_case", "existing", "gap", "simplest_design")
    lines = [f"{field}: {text(frame, field)}" for field in fields]
    if frame.get("baseline_status") not in {"sufficient", "insufficient", "unknown", "new"}:
        raise ValueError("classify the existing design in baseline_status")
    lines.append(f"Baseline: {frame['baseline_status']}")
    criteria = frame.get("criteria")
    if not isinstance(criteria, dict) or not criteria:
        raise ValueError("define criteria before comparing options")
    for name, criterion in criteria.items():
        if not isinstance(name, str) or not name.strip() or criterion.get("kind") not in {"required", "preference"}:
            raise ValueError("each criterion needs a name and a required or preference kind")
        lines.append(f"{criterion['kind']} {name}: {text(criterion, 'test')}")
        if "expected_value" in criterion:
            lines.append(f"  Expected value: {text(criterion, 'expected_value')}")
    project = frame["project"]
    lines.append(f"Project: {source(project, directory)} | {text(project, 'supports')}")
    passages = [number for number, section in manifest["sections"].items() if key in section["decisions"]]
    context = [manifest["document_sha256"], key, passages, frame,
               digest((directory / text(project, "snapshot")).read_bytes())]
    fingerprint = digest(json.dumps(context, sort_keys=True).encode())
    return frame, lines, fingerprint


def frame_decision(document, index, key):
    manifest = coverage(document, index)
    _, lines, fingerprint = decision_frame(manifest, key, index.parent)
    receipt = index.parent / text(manifest["decisions"][key], "frame_receipt")
    with receipt.open("x") as output:
        yaml.safe_dump({"schema_version": 2, "frame_sha256": fingerprint}, output)
    return lines


def compare_options(record, options, topic, catalog, evidence):
    lines = []
    candidates = {}
    covered = set()
    combinations = set()
    if topic != "external":
        row, candidates = catalog[topic]
        lines.append(f"Comparison: {row['comparison']} | {row['scope']}")
        if row["comparison"] == "composable" and set(options) != {"keep-current"}:
            lines.append(f"Interaction: {text(record, 'interaction')}")
    for name, option in options.items():
        members = option.get("uses", [])
        if "uses" in option:
            if (topic == "external" or row["comparison"] != "composable"
                    or name in candidates or name == "keep-current" or not isinstance(members, list)
                    or len(members) < 2 or len(set(members)) != len(members)
                    or not set(members) <= candidates.keys()):
                raise ValueError(f"{name}: uses must combine distinct catalog tactics under a new plan name")
            combination = frozenset(members)
            if combination in combinations:
                raise ValueError(f"{name}: repeated combination")
            combinations.add(combination)
            covered.update(members)
            lines.append(f"Plan {name} uses: {', '.join(members)}")
        elif name == "keep-current":
            lines.append("Baseline option: retain the observed implementation")
        elif name in candidates:
            covered.add(name)
        else:
            basis = text(option, "external_basis")
            if basis == "project" or basis not in evidence:
                raise ValueError(f"{name}: external_basis must name technical evidence")
        lines.append(f"Option {name}: {text(option, 'fit')} | {text(option, 'cost')}")
    screened = record.get("screened_out", {})
    if not isinstance(screened, dict) or not screened.keys() <= candidates.keys() - covered:
        raise ValueError("screened_out can only explain unused catalog options")
    for name in screened:
        lines.append(f"Screened out {name}: {text(screened, name)}")
    return lines


def criterion_results(options, criteria, lines):
    ratings = {}
    for name, option in options.items():
        judgments = option.get("criteria")
        if not isinstance(judgments, dict) or judgments.keys() != criteria.keys():
            raise ValueError(f"{name}: assess every framed criterion")
        ratings[name] = {}
        for key, criterion in criteria.items():
            judgment = judgments[key]
            if not isinstance(judgment, dict):
                raise ValueError(f"{name}/{key}: supply a result and a concrete observation")
            result = text(judgment, "result")
            if result not in {"met", "missed", "unknown"}:
                raise ValueError(f"{name}/{key}: invalid result")
            observation = text(judgment, "observation")
            value = ""
            if "expected_value" in criterion and result != "unknown":
                observed = text(judgment, "observed_value")
                value = f" {observed}"
                matches = observed == text(criterion, "expected_value")
                if matches != (result == "met"):
                    raise ValueError(f"{name}/{key}: {observed!r} contradicts {result} "
                                     f"for expected value {criterion['expected_value']!r}")
            elif "observed_value" in judgment:
                raise ValueError(f"{name}/{key}: observed_value requires a framed value and known result")
            ratings[name][key] = result
            lines.append(f"{name}/{key}: {result}{value} | {observation}")
    return ratings


def compare_viable_options(record, choice, decisive, criteria, ratings, evidence, route):
    tradeoffs = record.get("tradeoffs", {})
    required = [key for key, criterion in criteria.items() if criterion["kind"] == "required"]
    tied = set()
    for name, results in ratings.items():
        if name == choice or any(results[k] == "missed" for k in required):
            continue
        if results[decisive] == ratings[choice][decisive]:
            tied.add(name)
        elif (results[decisive] == "met" and ratings[choice][decisive] == "missed"
              and all(results[k] == "met" for k in required)):
            raise ValueError(f"{decisive} favors {name} over {choice}; identify the actual deciding criterion")
    if not isinstance(tradeoffs, dict) or not tradeoffs.keys() <= ratings.keys() - {choice}:
        raise ValueError("key tradeoffs by the compared rival option")
    missing = tied - tradeoffs.keys()
    if missing:
        raise ValueError(f"record a comparative tradeoff for each viable rival tied on {decisive}: "
                         + ", ".join(sorted(missing)))
    lines = []
    for rival, item in tradeoffs.items():
        basis = text(item, "basis")
        if basis != "project" and basis not in evidence:
            raise ValueError(f"{rival}: tradeoff basis must identify checked evidence")
        priority = text(item, "priority")
        if priority not in {"supported", "unresolved"}:
            raise ValueError(f"{rival}: classify the deciding priority as supported or unresolved")
        if priority == "unresolved" and route != "ask":
            raise ValueError(f"{rival}: an unresolved priority needs a conditional default and question")
        lines.append(f"{choice} versus {rival}: {text(item, 'difference')} | "
                     f"Who bears it: {text(item, 'bearer')} | "
                     f"Why it matters ({basis}, {priority}): {text(item, 'why')}")
    return lines


def assessment(path, catalog, frame):
    record = read_yaml(path)
    lines = []
    origin = text(record, "document_status")
    if origin not in {"open", "proposed", "accepted", "implicit", "new"}:
        raise ValueError("invalid status in source document")
    lines.append(f"Status in source document: {origin}")
    lines.append(f"Location: {text(record, 'location')}")
    topic = text(record, "catalog_decision")
    if topic == "external":
        lines.append(f"Catalog gap: {text(record, 'catalog_gap')}")
        # Bind external research to the catalog that was checked for coverage.
        lookup = catalog
    else:
        lookup = catalog[topic]
    options = record.get("options")
    retain_only = (frame["baseline_status"] == "sufficient" and isinstance(options, dict)
                   and set(options) == {"keep-current"})
    if not isinstance(options, dict) or (len(options) < 2 and not retain_only):
        raise ValueError("compare at least two distinct options")
    evidence = record.get("evidence")
    if not isinstance(evidence, dict) or "technical" not in evidence or "project" in evidence:
        raise ValueError("keep project evidence in the frame and technical evidence in the assessment")
    if frame["baseline_status"] in {"sufficient", "unknown"} and "keep-current" not in options:
        raise ValueError("compare keep-current when the existing design is sufficient or unproven")
    if frame["baseline_status"] == "new" and "keep-current" in options:
        raise ValueError("a new system cannot retain an existing implementation")
    simplest = text(record, "simplest_option")
    decisive = text(record, "decisive_criterion")
    if simplest not in options or decisive not in frame["criteria"]:
        raise ValueError("identify the compared simplest_option and a framed decisive_criterion")
    lines.extend([f"Simplest option: {simplest}", f"Catalog check: {text(record, 'catalog_check')}",
                  f"Criterion used for comparison: {decisive}"])
    lines.extend(compare_options(record, options, topic, catalog, evidence))
    criteria = frame["criteria"]
    ratings = criterion_results(options, criteria, lines)
    route = text(record, "route")
    if "recommended_check" in record:
        if route != "ask" or "recommendation" in record:
            raise ValueError("a recommended check keeps the decision open")
        choice = text(record, "recommended_check")
    else:
        choice = text(record, "recommendation")
        if choice not in options:
            raise ValueError("recommendation must name a compared option")
        if choice == "keep-current" and (frame["baseline_status"] == "insufficient"
                                         or (frame["baseline_status"] == "unknown" and route != "ask")):
            raise ValueError("the observed baseline does not support retaining it as settled")
        for name, criterion in criteria.items():
            result = ratings[choice][name]
            if criterion["kind"] == "required" and (result == "missed" or (result == "unknown" and route != "ask")):
                raise ValueError(f"{choice}: required criterion {name} is {result}")
        if ratings[choice][decisive] == "unknown" and route != "ask":
            raise ValueError(f"{choice}: decisive criterion {decisive} is unknown")
        lines.extend(compare_viable_options(record, choice, decisive, criteria, ratings, evidence, route))
        claims = record.get("claims")
        if not isinstance(claims, dict) or not claims:
            raise ValueError("name the claims covered by the recommendation")
        for key in claims:
            if not isinstance(key, str) or not key.strip():
                raise ValueError("use a nonempty claim ID")
            lines.append(f"Claim {key}: {text(claims, key)}")
    snapshot_hashes = []
    for kind, entry in sorted(evidence.items()):
        snapshot_hashes.append(digest((path.parent / text(entry, "snapshot")).read_bytes()))
        lines.append(f"{kind}: {source(entry, path.parent)} | {text(entry, 'supports')}")
    lines.extend([f"Recommendation: {choice}", f"Reason: {text(record, 'reason')}",
                  f"Would change if: {text(record, 'revisit')}"])
    if "recommendation" in record:
        lines.append(f"Downside: {text(options[choice], 'cost')}")
    if route == "ask":
        lines.append(f"Question: {text(record, 'question')}")
        lines.append(f"If the answer differs: {text(record, 'conditional_advice')}")
    elif route == "recommend" and record.get("question"):
        raise ValueError("a pending question requires route ask")
    elif route != "recommend":
        raise ValueError("route must be ask or recommend")
    payload = json.dumps([record, lookup, snapshot_hashes], sort_keys=True, ensure_ascii=False).encode()
    return record, lines, digest(payload)


def coverage(document, index):
    manifest = read_yaml(index)
    actual = inventory(document)
    sections = manifest["sections"]
    if (manifest.get("document_sha256") != actual["document_sha256"]
            or sections.keys() != actual["sections"].keys()):
        raise ValueError("document changed or inventory incomplete; repeat coverage review")
    entries = manifest["decisions"]
    referenced = set()
    for number, expected in actual["sections"].items():
        section = sections[number]
        if section.get("passage") != expected["passage"]:
            raise ValueError(f"section {number}: passage differs from document")
        ids = section.get("decisions")
        if not isinstance(ids, list):
            raise ValueError(f"section {number}: expected decision IDs")
        if ids:
            if section.get("no_decision"):
                raise ValueError(f"section {number}: conflicting dispositions")
            referenced.update(ids)
        else:
            text(section, "no_decision")
    if referenced != set(entries):
        raise ValueError("inventory references and decision records differ")
    return manifest


def checked_record(manifest, key, directory, catalog):
    entry = manifest["decisions"][key]
    path = directory / text(entry, "record")
    frame, framing, framed_hash = decision_frame(manifest, key, directory)
    receipt = directory / text(entry, "frame_receipt")
    if not receipt.is_file() or read_yaml(receipt).get("frame_sha256") != framed_hash:
        raise ValueError(f"{key}: missing or stale frame receipt. Run frame with a fresh receipt path")
    record, lines, fingerprint = assessment(path, catalog, frame)
    fingerprint = digest(json.dumps([framed_hash, fingerprint]).encode())
    return record, framing + lines, fingerprint


def prepare(document, index, key, catalog):
    manifest = coverage(document, index)
    _, lines, fingerprint = checked_record(manifest, key, index.parent, catalog)
    receipt = index.parent / text(manifest["decisions"][key], "receipt")
    with receipt.open("x") as output:
        yaml.safe_dump({"schema_version": 2, "assessment_sha256": fingerprint}, output)
    return lines


def gate(document, index, catalog, final):
    manifest = coverage(document, index)
    text(manifest, "coverage_review")
    sections = manifest["sections"]
    entries = manifest["decisions"]
    results = []
    paths = set()
    for key, entry in entries.items():
        path = (index.parent / text(entry, "record")).resolve()
        if path in paths:
            raise ValueError(f"{key}: decision record reused under another ID")
        paths.add(path)
        record, _, fingerprint = checked_record(manifest, key, index.parent, catalog)
        receipt = read_yaml(index.parent / text(entry, "receipt"))
        if receipt.get("assessment_sha256") != fingerprint:
            raise ValueError(f"{key}: missing or stale preparation")
        status = text(entry, "status")
        if status not in {"open", "proposed", "accepted"}:
            raise ValueError(f"{key}: invalid status")
        if status != "open" and any(t["priority"] == "unresolved"
                                    for t in record.get("tradeoffs", {}).values()):
            raise ValueError(f"{key}: keep the unresolved priority open")
        if status == "accepted":
            if record["route"] == "ask":
                raise ValueError(f"{key}: unresolved user question; reassess with the answer")
            authority = entry["authority"]
            if authority.get("basis") not in {"user", "delegated", "prior"}:
                raise ValueError(f"{key}: explicit authority basis required")
            if text(authority, "for_option") != record["recommendation"]:
                raise ValueError(f"{key}: authority does not match recommendation")
            citation = source(authority, index.parent)
            covers = authority.get("covers")
            if not isinstance(covers, dict) or covers.keys() != record["claims"].keys():
                raise ValueError(f"{key}: authority must cover each recommended claim")
            results.append(f"{key} authority ({authority['basis']}): {citation}")
            for claim, statement in record["claims"].items():
                results.append(f"  {claim}: {statement} | Authority scope: {text(covers, claim)}")
        if final and status != "accepted":
            raise ValueError(f"{key}: {status}, cannot finalize as decided")
        if final and record["document_status"] in {"open", "proposed"}:
            raise ValueError(f"{key}: the source document still presents an unsettled choice")
        results.append(f"{key}: {status}")
    scope = "Final decision gate" if final else "Draft review gate"
    return [f"{scope} passed for {len(sections)} passages and {len(entries)} decisions.", *results]
