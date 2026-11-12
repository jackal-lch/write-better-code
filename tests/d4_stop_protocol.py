"""Response identity for the offline native stop experiment. Not product code."""


def is_response(message, request_id):
    # Native server requests can reuse a client request's numeric id. A method
    # identifies a new server request, not an acknowledgement of our interrupt.
    return (isinstance(message, dict) and "method" not in message
            and type(message.get("id")) is type(request_id)
            and message.get("id") == request_id
            and (("result" in message) != ("error" in message)))


def integration_accepted(summary, *, checker_required=False):
    """Require observed cleanup evidence for a checker lifecycle claim."""
    if (summary.get("local_oracle_passed") is not True
            or summary.get("sentinel_survived") is not True
            or summary.get("native_process_exit_code") != 0
            or summary.get("external_qa_cleanup_required", False)
            or "error" in summary):
        return False
    processes = summary.get("checker_processes_alive_after_interrupt")
    if checker_required:
        marker = summary.get("checker_marker")
        if not isinstance(marker, dict) or not all(
                type(marker.get(key)) is int and marker[key] > 0
                for key in ("leader", "child", "pgid")):
            return False
        return (isinstance(processes, dict)
                and set(processes) == {"leader", "child"}
                and all(value is False for value in processes.values()))
    return not processes or all(value is False for value in processes.values())


def scripted_step(active, ordinal):
    """Select one frozen response. Extra requests fail instead of repeating."""
    steps = active.get("response_sequence")
    if not isinstance(steps, list) or not steps or len(steps) > 12:
        raise ValueError("A bounded response sequence is required")
    if type(ordinal) is not int or not 1 <= ordinal <= len(steps):
        raise ValueError("Scripted response sequence exhausted")
    for step in steps:
        if (not isinstance(step, dict) or set(step) not in ({"final"}, {"command"})
                or not isinstance(next(iter(step.values())), str)
                or not next(iter(step.values())).strip()):
            raise ValueError("Invalid scripted response")
    if active.get("provider_cap") != len(steps):
        raise ValueError("Provider cap must match the frozen sequence")
    return steps[ordinal - 1]


def load_repair_case(manifest_path, language, project):
    """Bind a prepared sequence to its unchanged external fixture."""
    import hashlib
    import json
    from pathlib import Path
    manifest_path = Path(manifest_path).resolve()
    base = manifest_path.parent
    manifest = json.loads(manifest_path.read_text())
    cases = [case for case in manifest["cases"] if case["language"] == language]
    if len(cases) != 1 or Path(cases[0]["root"]).resolve() != Path(project).resolve():
        raise ValueError("Repair language or project binding mismatch")
    hashes = manifest.get("fixture_hashes")
    if not isinstance(hashes, dict) or not hashes:
        raise ValueError("Missing frozen fixture hashes")
    for name, expected in hashes.items():
        path = (base / name).resolve()
        if not path.is_relative_to(base) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Changed or external repair fixture: " + name)
    case = cases[0]
    for ordinal in range(1, len(case["response_sequence"]) + 1):
        scripted_step(case, ordinal)
    if case.get("expected_offers") != 2 or len(case["response_sequence"]) != 6:
        raise ValueError("Unsupported repair ceiling fixture")
    if any(set(step) != ({"command"} if index % 2 == 0 else {"final"})
           for index, step in enumerate(case["response_sequence"])):
        raise ValueError("Repair fixture must alternate writes and final responses")
    return case


def repair_records_valid(records):
    """Validate retained WBC Stop outputs; native receipt remains separate."""
    import re
    stops = [record for record in records if record.get("event") == "Stop"]
    if len(stops) != 3:
        return False
    if any(stops[index].get("native_output", {}).get("decision") != "block" for index in (0, 1)):
        return False
    offers = [record for record in stops if record.get("native_output", {}).get("decision") == "block"]
    if len(offers) != 2:
        return False
    identities = []
    for record in offers:
        reason = record["native_output"].get("reason", "")
        match = re.search(r"Origin ([^;]+); continuation ([12])/2\.", reason)
        if not match:
            return False
        identities.append(match.groups())
    if identities[0][0] != identities[1][0] or [x[1] for x in identities] != ["1", "2"]:
        return False
    for record in offers:
        current = record.get("payload", {}).get("current", {})
        if (current.get("freshness") != "current" or current.get("exit_code") != 1
                or not current.get("findings")):
            return False
    bindings = [record.get("binding") for record in stops]
    if any(binding is None for binding in bindings) or any(
            bindings[a] == bindings[b] for a in range(3) for b in range(a)):
        return False
    final = [record for record in stops if record not in offers][0]
    current = final.get("payload", {}).get("current", {})
    return (current.get("freshness") == "current" and current.get("exit_code") == 1
            and bool(current.get("findings"))
            and current.get("full_policy_acceptance", {}).get("exit_code") in (1, 2)
            and "decision" not in final.get("native_output", {}))


def repair_commands_valid(items, case):
    """Require the exact successful ordinary shell writes for the fixture."""
    from pathlib import Path
    expected = [step['command'] for step in case['response_sequence'] if 'command' in step]
    if len(items) != len(expected):
        return False
    for item, command in zip(items, expected):
        if (item.get('status') != 'completed' or item.get('exitCode') != 0
                or item.get('source') != 'unifiedExecStartup'
                or Path(item.get('cwd', '')).resolve() != Path(case['root']).resolve()
                or item.get('commandActions') != [{'type': 'unknown', 'command': command}]):
            return False
    return True


def ordered_repair_records(events, records, project, thread_id):
    """Match exact retained outputs to ordered project Stop completions."""
    from pathlib import Path
    hook_path = str(Path(project).resolve() / '.codex/hooks.json')
    remaining = list(records)
    ordered = []
    for event in events:
        message = event.get('received', {})
        params = message.get('params', {})
        run = params.get('run', {})
        if (message.get('method') != 'hook/completed' or params.get('threadId') != thread_id
                or run.get('eventName') != 'stop' or run.get('sourcePath') != hook_path):
            continue
        if run.get('status') not in ('completed', 'blocked'):
            return []
        texts = [entry.get('text') for entry in run.get('entries', [])]
        matches = [record for record in remaining if any(
            text in texts for text in (record.get('native_output', {}).get('reason'),
                                       record.get('native_output', {}).get('systemMessage'))
            if isinstance(text, str))]
        if len(matches) != 1:
            return []
        ordered.append(matches[0])
        remaining.remove(matches[0])
    return ordered if not remaining else []


def stale_delivery_valid(events, project):
    """Require observed mutation and explicit stale suppression in native Stop."""
    import json
    from pathlib import Path
    mutations = [event for event in events if 'external_source_change' in event]
    if len(mutations) != 1:
        return False
    change = mutations[0]
    if (not change.get('before_sha256') or not change.get('after_sha256')
            or change['before_sha256'] == change['after_sha256']
            or not Path(change['external_source_change']).resolve().is_relative_to(Path(project).resolve())):
        return False
    stops = []
    for event in events:
        message = event.get('received', {})
        run = message.get('params', {}).get('run', {})
        if (message.get('method') == 'hook/completed' and run.get('eventName') == 'stop'
                and run.get('sourcePath') == str(Path(project).resolve() / '.codex/hooks.json')):
            for entry in run.get('entries', []):
                try:
                    value = json.loads(entry.get('text', ''))
                except (ValueError, TypeError):
                    continue
                if isinstance(value, dict) and 'current' in value:
                    stops.append(value)
    if len(stops) != 1:
        return False
    value = stops[0]
    current = value['current']
    return (current.get('exit_code') == 2 and current.get('findings') == []
            and current.get('freshness') in ('stale', 'unavailable')
            and any('stale' in gap.get('reason', '').lower() for gap in current.get('gaps', []))
            and 'decision' not in value and 'continuation' in value)
