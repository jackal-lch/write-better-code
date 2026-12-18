"""Thin presentation layer. Verdicts come only from the shared core."""
import argparse
import json
import sys

from .core import operate


def human(result):
    lines = [f"{result['operation']}: {result['verdict']} (exit {result['exit_code']})",
             f"Requested scope: {result.get('requested_scope', 'unavailable')}",
             f"Assessment complete: {result['assessment_complete']}",
             f"Full policy: {result['full_policy_acceptance']['verdict']}",
             f"Semantic status: {result['semantic_status']}"]
    if result["operation"] == "prepare":
        if guide := result.get("structure_guidance"):
            example = guide["example"]
            lines.extend([f"Resource entry: {guide['entry']}", f"Companion test: {guide['companion']}",
                          guide["helpers"], *([f"Router: {guide['router']}"] if "router" in guide else []),
                          f"Example ({example['source']}): {example['entry']} + {example['companion']}",
                          *([example["registration"]] if "registration" in example else []),
                          *([example["module"]] if "module" in example else [])])
        for rule in result.get("obligations", []):
            lines += [f"\n{rule['pack_id']}@{rule['pack_version']} {rule['id']}: {rule['title']}",
                      *[f"{k}: {rule[k]}" for k in ("requirement", "applicability", "exceptions", "evidence", "reason")],
                      f"Project exception: {rule['exception']}"]
        if redlines := result.get("redline_obligations"):
            lines.append("\nSemantic red-line obligations:")
            for item in redlines:
                related = ", ".join(item.get("related_baseline_rules", []))
                lines += [f"\n{item['id']}: {item['title']} (baseline: {related})",
                          f"requirement: {item['requirement']}",
                          f"applicability: {item['applicability']}",
                          f"evidence: {item['evidence']}"]
        lines += ["\nConfiguration: " + json.dumps(result.get("configuration", {}), sort_keys=True),
                  result.get("feedback_instructions", "")]
    for field in ("installation", "readiness", "project_facts", "agent_skill", "host", "native_integration"):
        if field in result:
            lines.append(field + ": " + json.dumps(result[field], sort_keys=True))
    if result.get("review_issues"):
        lines.append("Review issues: " + json.dumps(result["review_issues"]))
    if result.get("usage", {}).get("status") != "not_applicable":
        lines.append("Usage: " + json.dumps(result.get("usage", {}), sort_keys=True))
    for check in result.get("checks", []):
        lines.append(f"{check['id']}: {check['status']} — {check['reason']}")
        if "policy_status" in check:
            lines.append(f"Applied policy for {check['id']}: {check['policy_status']} — {check['policy_reason']}")
    for duty in result.get("obligations", []):
        if observation := duty.get("observation"):
            lines.append(f"{duty['pack_id']}@{duty['pack_version']} {duty['id']} (scope {duty['scope']}): "
                         f"{observation['status']} — {observation['reason']}")
    for entry in result.get("configuration", {}).get("ruleset_exceptions", []):
        lines.append(f"Excluded optional duty: {entry['pack_id']}@{entry['pack_version']} {entry['rule_id']} "
                     f"(scope {entry['scope']}) — {entry['reason']}")
    for finding in result.get("findings", []):
        lines.append("Finding: " + json.dumps(finding, sort_keys=True))
    for gap in result.get("gaps", []):
        lines.append("Gap: " + json.dumps(gap, sort_keys=True))
    for limit in result.get("limits", []):
        lines.append("Limit: " + limit)
    if result.get("evidence_path"):
        lines.append("Evidence: " + result["evidence_path"])
    return "\n".join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["update"]:
        from .update import main as update
        return update(argv[1:])
    parser = argparse.ArgumentParser(description="Engineering-rule guidance and current check evidence")
    parser.add_argument("operation", choices=("prepare", "check", "status", "review", "install", "doctor", "uninstall", "update"),
                        help="Use 'wbc update --help' for package updates without project arguments")
    parser.add_argument("--project", required=True)
    parser.add_argument("--language", required=True, choices=("go", "rust"))
    parser.add_argument("--phase", choices=("early", "full"), default="full")
    parser.add_argument("--state", help="External evidence directory; default ~/.local/state/wbc")
    parser.add_argument("--host", choices=("codex",), help="Add scoped Codex hooks; normal native trust is required")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.host and args.operation not in ("install", "doctor", "uninstall"):
        parser.error("--host applies only to install, doctor, or uninstall")
    import signal
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    previous = signal.signal(signal.SIGTERM, interrupted) if args.operation in ("review", "check", "install", "uninstall") else None
    try:
        result = operate(args.operation, args.project, args.language, phase=args.phase, state=args.state, host=args.host)
    finally:
        if previous is not None:
            signal.signal(signal.SIGTERM, previous)
    print(json.dumps(result, indent=2, sort_keys=True) if args.json else human(result))
    return result["exit_code"]
