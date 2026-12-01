"""Inspect the design catalog and render a technology decision. Prepare and check document decision records."""
import argparse
import sys
from pathlib import Path

import yaml

import workflow


CATALOG = Path(__file__).resolve().parents[1] / "catalog"


def mapping(path):
    with path.open() as stream:
        value = yaml.load(stream, Loader=workflow.ReviewLoader)
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValueError(f"{path.name}: expected a version 1 mapping")
    return value


def required(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing text for {key}")
    return value.strip()


def sequence(value, field):
    if not isinstance(value, list) or not value:
        raise ValueError(f"expected a nonempty list for {field}")
    return value


def catalog(directory):
    patterns = mapping(directory / "patterns.yaml")["patterns"]
    references = mapping(directory / "sources.yaml")
    decisions = {}
    for path in sorted((directory / "decisions").glob("*.yaml")):
        row = mapping(path)
        if required(row, "id") != path.stem:
            raise ValueError(f"{path.name}: ID must match filename")
        required(row, "question")
        required(row, "scope")
        if required(row, "comparison") not in {"alternatives", "composable"}:
            raise ValueError(f"{path.name}: unknown comparison type")
        sequence(row["signals"], "signals")
        options = {}
        for option in sequence(row["options"], "options"):
            name = required(option, "pattern")
            if name in options:
                raise ValueError(f"{path.name}: duplicate option {name}")
            pattern = patterns[name]
            lines = [required(pattern, "approach"), required(option, "condition"),
                     required(pattern, "limit")]
            evidence = option["evidence"]
            ids = [evidence] if isinstance(evidence, str) else sequence(evidence, "evidence")
            for key in ids:
                subject, source_id, locator = references["evidence"][key]
                if subject != name or not locator:
                    raise ValueError(f"{key}: evidence mismatch for {name}")
                source = references["sources"][source_id]
                lines.append(f"{source['kind']} | {source['title']} | {locator} | {source['url']}")
            options[name] = lines
        decisions[path.stem] = (row, options)
    if not decisions:
        raise ValueError("empty decision catalog")
    return decisions


def area_index(directory, decisions):
    areas = mapping(directory / "areas.yaml")["areas"]
    assigned = set()
    for name, area in areas.items():
        required(area, "title")
        for topic in sequence(area["decisions"], name):
            if topic not in decisions or topic in assigned:
                raise ValueError(f"{name}: unknown or repeated decision {topic}")
            assigned.add(topic)
    missing = decisions.keys() - assigned
    if missing:
        raise ValueError(f"decisions without an area: {', '.join(sorted(missing))}")
    return areas


def render(record, decisions):
    status = required(record, "status")
    lines = [f"Status: {status}", f"Need: {required(record, 'need')}"]
    if "location" in record or status in {"proposed", "accepted"}:
        lines.append(f"Location: {required(record, 'location')}")
    if "document_status" in record:
        document_status = required(record, "document_status")
        if document_status not in {"proposed", "accepted", "open", "implicit"}:
            raise ValueError("invalid document_status")
        lines.append(f"Status in source document: {document_status}")
    if status == "open":
        lines.extend([f"Missing: {required(record, 'missing')}",
                      f"Resolve by: {required(record, 'next_check')}"])
        return lines
    if status not in {"proposed", "accepted", "selected"}:
        raise ValueError("status must be proposed, accepted, open, or legacy selected")
    if status == "accepted":
        lines.append(f"Accepted by: {required(record, 'accepted_by')}")
    selected = required(record, "choice")
    alternative = required(record, "alternative")
    if selected.casefold() == alternative.casefold():
        raise ValueError("choice and alternative are identical")
    topic = required(record, "catalog_decision")
    if topic != "external":
        options = decisions[topic][1]
        pattern = required(record, "catalog_option")
        if pattern not in options:
            raise ValueError(f"{pattern} is not an option for {topic}")
        lines.append(f"Catalog: {topic} / {pattern}")
    else:
        lines.append("Catalog: external research")
    for field in ("choice", "alternative", "reason", "downside", "revisit"):
        lines.append(f"{field.capitalize()}: {required(record, field)}")
    for item in sequence(record.get("evidence"), "evidence"):
        lines.append(f"Evidence: {required(item, 'locator')} | {required(item, 'supports')}")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("areas", help="show architecture areas and topic counts")
    actions.add_parser("list").add_argument("--area", help="list decisions for one area")
    actions.add_parser("check")
    actions.add_parser("show").add_argument("decision")
    actions.add_parser("render").add_argument("record", type=Path)
    actions.add_parser("inventory").add_argument("document", type=Path)
    for action in ("frame", "prepare"):
        step = actions.add_parser(action)
        step.add_argument("document", type=Path)
        step.add_argument("inventory", type=Path)
        step.add_argument("decision_id")
    gate = actions.add_parser("gate")
    gate.add_argument("document", type=Path)
    gate.add_argument("inventory", type=Path)
    gate.add_argument("--final", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "frame":
            print("\n".join(workflow.frame_decision(args.document, args.inventory, args.decision_id)))
            return 0
        if args.action == "inventory":
            print(yaml.safe_dump(workflow.inventory(args.document), sort_keys=False), end="")
            return 0
        decisions = catalog(args.catalog)
        if args.action == "prepare":
            print("\n".join(workflow.prepare(args.document, args.inventory, args.decision_id, decisions)))
        elif args.action == "gate":
            print("\n".join(workflow.gate(args.document, args.inventory, decisions, args.final)))
        elif args.action == "areas":
            for name, area in area_index(args.catalog, decisions).items():
                print(f"{name}: {area['title']} ({len(area['decisions'])} decisions)")
        elif args.action == "check":
            if (args.catalog / "areas.yaml").exists() or args.catalog == CATALOG:
                areas = area_index(args.catalog, decisions)
                print(f"Validated {len(areas)} architecture areas.")
            print(f"Validated {len(decisions)} decisions and their option references.")
        elif args.action == "list":
            names = decisions.keys()
            if args.area:
                names = area_index(args.catalog, decisions)[args.area]["decisions"]
            for name in names:
                row, _ = decisions[name]
                print(f"{name}: {row['question']} ({', '.join(row['signals'])})")
        elif args.action == "show":
            row, options = decisions[args.decision]
            print(row["question"])
            print(f"Comparison: {row['comparison']}\nScope: {row['scope']}")
            for name, (approach, condition, limit, *sources) in options.items():
                print(f"\n{name}\n  Approach: {approach}\n  Fits when: {condition}\n  Cost: {limit}")
                for source in sources:
                    print(f"  Source: {source}")
        else:
            lines = render(mapping(args.record), decisions)
            print("Legacy record display only. Document gate has not run.")
            print("\n".join(lines))
    except (OSError, ValueError, KeyError, AttributeError, TypeError, yaml.YAMLError) as exc:
        print(f"Decision check failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
