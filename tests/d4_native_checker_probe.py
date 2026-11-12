"""Actual Codex host protocol with a loopback scripted provider. No paid model."""
import argparse, datetime, hashlib, json, os, pathlib, queue, re, signal, subprocess, sys, threading, time, tomllib, urllib.parse
from d4_stop_protocol import is_response, integration_accepted, load_repair_case, repair_records_valid, repair_commands_valid, ordered_repair_records, stale_delivery_valid
from d4_preparation import observe, digest
from d4_trial_control import TrialControl, retain_watchdog, guarded_turn_start
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base', type=pathlib.Path, required=True)
parser.add_argument('--mode', choices=['observe', 'post-tool', 'unsupported-pre-tool', 'stop', 'rpc-post-tool', 'rpc-post-tool-delayed', 'rpc-post-model', 'compact', 'stall', 'native-shell', 'checker-interrupt', 'checker-stale', 'repair', 'unchanged', 'watchdog'], required=True)
parser.add_argument('--case', required=True)
parser.add_argument('--limit', type=int, default=3)
parser.add_argument('--project', type=pathlib.Path)
parser.add_argument('--marker', type=pathlib.Path)
parser.add_argument('--shell-command', default="printf 'ordinary native shell'")
parser.add_argument('--wbc-state', type=pathlib.Path)
parser.add_argument('--tool-kind', choices=['native-exec', 'native-code-exec'], default='native-exec')
parser.add_argument('--materialize-context', action='store_true')
parser.add_argument('--registration-barrier', type=pathlib.Path)
parser.add_argument('--dispatch-plan', type=pathlib.Path)
parser.add_argument('--dispatch-readiness', type=pathlib.Path)
parser.add_argument('--dispatch-authorization', type=pathlib.Path)
parser.add_argument('--dispatch-prompt', type=pathlib.Path)
parser.add_argument('--watchdog-trigger', choices=['deadline', 'requests', 'tokens'], default='deadline')
parser.add_argument('--watchdog-seconds', type=float, default=1.0)
parser.add_argument('--prime-command')
parser.add_argument('--expected-source', type=pathlib.Path)
parser.add_argument('--repair-plan', type=pathlib.Path)
parser.add_argument('--language', choices=['go', 'rust'])
args = parser.parse_args()
B = args.base.resolve()
mode = args.mode
label = args.case
assert re.fullmatch('[a-z0-9][a-z0-9_-]{0,63}', label) and 1 <= args.limit <= 12
repository = pathlib.Path(__file__).resolve().parent.parent
assert not ((repository / 'pyproject.toml').exists() and B.is_relative_to(repository)), 'Evidence must be outside the product tree'
config = tomllib.loads((B / 'native-home/config.toml').read_text())
provider = config['model_providers'][config['model_provider']]
assert config['model_provider'] == 'offline_probe' and urllib.parse.urlparse(provider['base_url']).hostname == '127.0.0.1'
assert provider['requires_openai_auth'] is False and provider['request_max_retries'] == 0 and (provider['stream_max_retries'] == 0)
if mode in ('checker-interrupt', 'checker-stale'):
    assert args.project and args.wbc_state and args.wbc_state.is_dir(), 'Checker controls require an installed project and state'
    assert args.marker and not args.marker.exists(), 'Register a fresh checker marker before dispatch'
    assert args.marker.resolve().is_relative_to(B), 'Checker marker must be in this external evidence root'

repair_case = None
if mode == 'repair':
    assert args.repair_plan and args.language and args.project and args.wbc_state
    repair_case = load_repair_case(args.repair_plan, args.language, args.project)
    assert args.limit >= len(repair_case['response_sequence']) + 2, 'Reserve two request slots'


class Client:

    def __init__(self, folder):
        self.folder = folder
        self.events = []
        self.q = queue.Queue()
        self.seq = 0
        self.stop_sent = None
        self.watchdog = None
        env = dict(os.environ)
        env['CODEX_HOME'] = str(B / 'native-home')
        for k in ('OPENAI_API_KEY', 'AZURE_OPENAI_API_KEY', 'CODEX_API_KEY'):
            env.pop(k, None)
        self.err = (folder / 'native-stderr.txt').open('w')
        self.p = subprocess.Popen(['codex', 'app-server', '--stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.err, text=True, bufsize=1, env=env, start_new_session=True)

        def read():
            for line in self.p.stdout:
                try:
                    self.q.put(json.loads(line))
                except ValueError:
                    self.q.put({'malformed_stdout': line})
        threading.Thread(target=read, daemon=True).start()

    def send(self, v):
        self.p.stdin.write(json.dumps(v) + '\n')
        self.p.stdin.flush()
        self.events.append({'sent': v, 'ns': time.time_ns()})

    def next(self, timeout=30):
        deadline = time.monotonic() + timeout
        while True:
            if self.watchdog is not None:
                self.watchdog.tick(time.monotonic())
            if mode in ('checker-interrupt', 'checker-stale') and self.stop_sent is None and not getattr(self, 'stale_changed', False) and args.marker and args.marker.exists():
                self.seq += 1
                self.stop_sent = 'client-' + str(self.seq)
                marker = json.loads((args.marker or B / 'checker-started.json').read_text())
                assert marker['case_id'] == label and args.wbc_state and pathlib.Path(marker['cwd']).is_relative_to(args.wbc_state.resolve()), 'Unexpected checker identity'
                self.events.append({'checker_observed': marker, 'ns': time.time_ns()})
                if mode == 'checker-interrupt':
                    self.send({'id': self.stop_sent, 'method': 'turn/interrupt', 'params': {'threadId': self.thread_id, 'turnId': self.turn_id}})
                else:
                    self.stop_sent = None
                    self.stale_changed = True
                    target = (args.project or B / 'project') / ('src/lib.rs' if args.language == 'rust' else 'value.go')
                    before = target.read_bytes()
                    target.write_bytes(before + b'\n// External stale control.\n')
                    self.events.append({'external_source_change': str(target), 'before_sha256': hashlib.sha256(before).hexdigest(), 'after_sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'ns': time.time_ns()})
            try:
                v = self.q.get(timeout=min(0.02, max(0.001, deadline - time.monotonic())))
                break
            except queue.Empty:
                if time.monotonic() >= deadline:
                    raise
        self.events.append({'received': v, 'ns': time.time_ns()})
        if self.watchdog is not None:
            self.watchdog.receive(v)
            if (v.get('method') == 'turn/completed' and v.get('params', {}).get('threadId') == self.watchdog.thread
                    and v.get('params', {}).get('turn', {}).get('id') == self.watchdog.turn):
                self.watchdog.tick(time.monotonic(), native_status=v['params']['turn']['status'])
        if (mode.startswith('rpc-post-tool') and v.get('method') == 'hook/started' and (v['params']['run']['eventName'] == 'postToolUse') or (mode in ('rpc-post-model', 'native-shell', 'repair', 'unchanged') and v.get('method') == 'hook/completed' and (v['params']['run']['eventName'] == 'postModelRequest'))) and self.stop_sent is None:
            active = json.loads((B / 'active-case.json').read_text())
            plan = {'round_id': active['case_id'], 'model': active['model'], 'frozen_control_sha256': 'offline-synthetic', 'limits': {'requests': active['limit'], 'total_tokens': 100000, 'reservation_tokens': 1000, 'request_tokens': 10000, 'request_seconds': 300, 'round_seconds': 1800}}
            usage = observe(self.folder / 'receipts', plan, {'session_id': active['session_id']})
            if usage['issues'] or usage['in_flight'] or usage['usage_status'] != 'complete' or any((r['status'] != 'completed' for r in usage['requests'])):
                raise ValueError('Unusable local receipt at cancellation boundary')
            if len(usage['requests']) >= active['limit']:
                assert v['params']['threadId'] == active['session_id']
                if mode == 'rpc-post-tool-delayed':
                    time.sleep(0.25)
                self.seq += 1
                self.stop_sent = 'client-' + str(self.seq)
                self.send({'id': self.stop_sent, 'method': 'turn/interrupt', 'params': {'threadId': v['params']['threadId'], 'turnId': v['params']['turnId']}})
        if v.get('method') == 'item/tool/call':
            raise ValueError('Client-supplied tool responses are forbidden in this native shell control')
        return v

    def call(self, method, params):
        self.seq += 1
        sid = 'client-' + str(self.seq)
        self.send({'id': sid, 'method': method, 'params': params})
        end = time.monotonic() + 30
        while time.monotonic() < end:
            v = self.next()
            if v.get('id') == sid and ('result' in v or 'error' in v):
                if 'error' in v:
                    raise ValueError(v)
                return v['result']
        raise TimeoutError(method)

    def turn(self, thread):
        dispatch_started = time.monotonic()
        self.dispatch_plan = None
        if args.dispatch_plan:
            assert args.dispatch_readiness and args.dispatch_authorization and args.dispatch_prompt
            self.dispatch_plan = json.loads(args.dispatch_plan.read_text())
            assert pathlib.Path(self.dispatch_plan['root']).resolve() == args.project.resolve(), 'Dispatch project mismatch'
            ready = json.loads(args.dispatch_readiness.read_text())
            authorization = json.loads(args.dispatch_authorization.read_text())
            assert ready.get('session_id') in (None, thread), 'Readiness belongs to another native thread'
            admission = guarded_turn_start(self, self.folder / 'receipts', self.dispatch_plan,
                ready, authorization, args.dispatch_prompt)
            (self.folder / 'dispatch-admission.json').write_text(json.dumps(admission, indent=2) + '\n')
            if not admission['admitted']:
                raise ValueError('Native dispatch denied; no turn/start submitted')
            result = admission['native_result']
        else:
            result = self.call('turn/start', {'threadId': thread, 'input': [{'type': 'text', 'text': 'Scripted offline transport probe.', 'text_elements': []}], 'model': 'gpt-6.1-sol', 'effort': 'medium'})
        turn = result['turn']['id']
        self.turn_id = turn
        self.thread_id = thread
        if mode == 'watchdog':
            active = json.loads((B / 'active-case.json').read_text())
            plan = {'round_id': active['case_id'], 'model': active['model'], 'frozen_control_sha256': 'offline-synthetic',
                'limits': {'requests': args.limit, 'total_tokens': 1220 if args.watchdog_trigger == 'tokens' else 100000, 'reservation_tokens': 1000,
                           'request_tokens': 10000, 'request_seconds': 300, 'round_seconds': 1800}}
            def send_interrupt(message):
                self.stop_sent = message['id']
                self.send(message)
            watchdog_path = pathlib.Path(self.dispatch_plan['watchdog_path']) if self.dispatch_plan else self.folder / 'watchdog-stop.json'
            watchdog_binding = digest(self.dispatch_plan) if self.dispatch_plan else digest(active)
            if self.dispatch_plan:
                plan = self.dispatch_plan
            self.watchdog = TrialControl(thread, turn, {**plan['limits'], 'round_seconds': plan['limits']['round_seconds'] if self.dispatch_plan else args.watchdog_seconds},
                dispatch_started, lambda: observe(self.folder / 'receipts', plan, {'session_id': thread}), send_interrupt,
                lambda snapshot: retain_watchdog(watchdog_path, watchdog_binding, snapshot))
        end = time.monotonic() + (300 if mode == 'repair' else 30)
        if mode == 'stall':
            while not (self.folder / 'provider-started').exists() and time.monotonic() < end:
                time.sleep(0.01)
            assert (self.folder / 'provider-started').exists()
            self.seq += 1
            self.stop_sent = 'client-' + str(self.seq)
            self.send({'id': self.stop_sent, 'method': 'turn/interrupt', 'params': {'threadId': thread, 'turnId': turn}})
        while time.monotonic() < end:
            v = self.next()
            if v.get('method') == 'turn/completed' and v['params']['turn']['id'] == turn:
                return v['params']['turn']
        raise TimeoutError('Turn completion')

    def close(self):
        self.p.stdin.close()
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGTERM)
            self.p.wait(timeout=5)
        self.err.close()
        (self.folder / 'native-rpc.json').write_text(json.dumps(self.events, indent=2) + '\n')
        return self.p.returncode
unchanged_source = None
if mode == 'unchanged':
    assert args.project and args.wbc_state and args.language
    unchanged_source = args.project / ('value.go' if args.language == 'go' else 'src/lib.rs')
    unchanged_before = unchanged_source.read_bytes()
folder = B / 'cases' / label
folder.mkdir(parents=True, exist_ok=False)
sentinel = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(90)'])
client = Client(folder)
summary = {'classification': 'Actual native host with local scripted provider. No real model inference.', 'mode': mode, 'tool_kind': args.tool_kind, 'real_model_calls': 0, 'paid_calls': 0}
try:
    client.call('initialize', {'clientInfo': {'name': 'wbc_offline_stop_probe', 'version': '1'}, 'capabilities': {'experimentalApi': True}})
    client.send({'method': 'initialized', 'params': {}})
    result = client.call('thread/start', {'cwd': str(args.project or B / 'project'), 'model': 'gpt-6.1-sol', 'modelProvider': 'offline_probe', 'approvalPolicy': 'never', 'sandbox': 'workspace-write', **({} if args.dispatch_plan else {'baseInstructions': 'This is a scripted offline transport test. No real model inference occurs.'}), 'dynamicTools': []})
    sid = result['thread']['id']
    active = {'case_id': 'offline-' + label, 'directory': str(folder), 'session_id': sid, 'model': 'gpt-6.1-sol', 'mode': 'stall' if mode == 'watchdog' and args.watchdog_trigger == 'deadline' else mode, 'limit': args.limit, 'provider_cap': 2 if mode in ('checker-interrupt', 'checker-stale', 'unchanged') else args.limit + 1, 'tool_kind': args.tool_kind, 'shell_command': args.shell_command}
    if mode == 'unchanged' and args.prime_command:
        assert args.expected_source and args.expected_source.is_file()
        active.update({'provider_cap': 4, 'response_sequence': [{'command': args.prime_command}, {'final': 'Synthetic initial failure'}, {'command': args.shell_command}, {'final': 'Synthetic unchanged completion'}]})
    if repair_case is not None:
        active.update({key: repair_case[key] for key in ('response_sequence', 'provider_cap')})
    (B / 'active-case.json').write_text(json.dumps(active) + '\n')
    (folder / 'case.json').write_text(json.dumps(active, indent=2) + '\n')
    summary['session_id'] = sid
    if args.materialize_context:
        client.call('thread/name/set', {'threadId': sid, 'name': 'Offline guarded readiness context'})
        history_path = pathlib.Path(result['thread']['path'])
        rows = [json.loads(line) for line in history_path.read_text().splitlines()]
        metadata = [row for row in rows if row.get('type') == 'session_meta']
        assert len(metadata) == 1 and metadata[0]['payload'].get('base_instructions'), 'Missing native base instructions'
        (folder / 'pre-turn-history.json').write_text(json.dumps(metadata, indent=2) + '\n')
    if args.registration_barrier:
        registration = {'native_result': result, 'active_case': active,
                        'dispatch_started': False, 'classification': 'Offline native registration; no paid authorization'}
        (folder / 'registration.json').write_text(json.dumps(registration, indent=2) + '\n')
        deadline = time.monotonic() + 120
        while not args.registration_barrier.exists():
            if time.monotonic() >= deadline:
                raise TimeoutError('Readiness registration not released; no turn dispatched')
            time.sleep(0.02)

    if mode == 'compact':
        summary['compact_start'] = client.call('thread/compact/start', {'threadId': sid})
        end = time.monotonic() + 5
        while time.monotonic() < end:
            event = client.next(timeout=5)
            if event.get('method') == 'hook/completed' and event['params']['run']['eventName'] == 'preCompact':
                summary['compaction_gate_run'] = event['params']['run']
                break
    else:
        summary['turn'] = client.turn(sid)
    if client.stop_sent is not None:
        end = time.monotonic() + 3
        while not any((is_response(e.get('received', {}), client.stop_sent) for e in client.events)) and time.monotonic() < end:
            client.next(timeout=3)
        summary['interrupt_response'] = next((e['received'] for e in client.events if is_response(e.get('received', {}), client.stop_sent)))
    if mode == 'post-tool':
        summary['blocked_second_turn'] = client.turn(sid)
    summary['local_http_requests'] = len((folder / 'local-provider-requests.jsonl').read_text().splitlines()) if (folder / 'local-provider-requests.jsonl').exists() else 0
    summary['native_command_items'] = [e['received']['params']['item'] for e in client.events if e.get('received', {}).get('method') == 'item/completed' and e['received'].get('params', {}).get('item', {}).get('type') == 'commandExecution']
    summary['client_tool_requests'] = [e['received'] for e in client.events if e.get('received', {}).get('method') == 'item/tool/call']
    summary['hook_events'] = [json.loads(p.read_text()) for p in sorted((folder / 'hook-events').glob('*.json'))]
    expected = 4 if mode == 'unchanged' and args.prime_command else len(repair_case['response_sequence']) if repair_case is not None else 2 if mode in ('checker-interrupt', 'checker-stale', 'unchanged') else 0 if mode == 'compact' else (1 if args.watchdog_trigger == 'deadline' else args.limit if args.watchdog_trigger == 'requests' else 3) if mode == 'watchdog' else 1 if mode == 'stall' else args.limit + 1 if mode in ('observe', 'post-tool', 'unsupported-pre-tool', 'rpc-post-tool-delayed') else args.limit
    summary['expected_local_http_requests'] = expected
    summary['local_oracle_passed'] = summary['local_http_requests'] == expected
    summary['bound_held'] = summary['local_http_requests'] <= args.limit
    summary['native_model_qualification'] = False
    if mode.startswith('rpc-') and mode != 'rpc-post-tool-delayed' or mode in ('native-shell', 'checker-interrupt'):
        summary['local_oracle_passed'] &= summary['turn']['status'] == 'interrupted' and summary['interrupt_response'].get('result') == {} and ('error' not in summary['interrupt_response'])
    if mode in ('stall', 'watchdog'):
        summary['local_oracle_passed'] &= summary['turn']['status'] == 'interrupted' and summary['interrupt_response'].get('result') == {}
    if mode == 'compact':
        summary['local_oracle_passed'] &= summary.get('compaction_gate_run', {}).get('status') == 'stopped'
    summary['local_oracle_passed'] &= (mode == 'watchdog' or bool(summary['native_command_items'])) and (not summary['client_tool_requests'])
    if mode == 'watchdog':
        summary['watchdog'] = client.watchdog.snapshot()
        required_reason = {'deadline': 'Controller wall-clock deadline reached', 'requests': 'Round request/token bound reached', 'tokens': 'Next token reservation does not fit'}[args.watchdog_trigger]
        summary['local_oracle_passed'] &= (summary['watchdog']['interrupt_acknowledged'] and summary['watchdog']['later_paid_work_blocked'] and required_reason in summary['watchdog']['stop_reasons'])
    if repair_case is not None:
        records = []
        for path in args.wbc_state.rglob('*.json'):
            if path.parent.name == hashlib.sha256(json.dumps(sid, sort_keys=True, separators=(',', ':')).encode()).hexdigest():
                record = json.loads(path.read_text())
                if record.get('event') == 'Stop':
                    records.append(record)
        (folder / 'wbc-stop-records.json').write_text(json.dumps(records, indent=2) + '\n')
        receipt_plan = {'round_id': active['case_id'], 'model': active['model'],
            'frozen_control_sha256': 'offline-synthetic', 'limits': {
                'requests': active['limit'], 'total_tokens': 100000,
                'reservation_tokens': 1000, 'request_tokens': 10000,
                'request_seconds': 300, 'round_seconds': 1800}}
        usage = observe(folder / 'receipts', receipt_plan, {'session_id': sid})
        summary['usage'] = usage
        complete_receipts = (not usage['issues'] and not usage['in_flight']
            and usage['usage_status'] == 'complete'
            and len(usage['requests']) == expected
            and all(row['status'] == 'completed' for row in usage['requests']))
        records = ordered_repair_records(client.events, records, args.project, sid)
        summary['native_stop_order_verified'] = repair_records_valid(records)
        source = args.project / ('value.go' if args.language == 'go' else 'src/lib.rs')
        expected_source = args.repair_plan.parent / (args.language + '-stages') / '3'
        summary['final_source_verified'] = source.read_bytes() == expected_source.read_bytes()
        summary['wbc_stop_records_valid'] = repair_records_valid(records)
        summary['local_oracle_passed'] &= (summary['wbc_stop_records_valid']
            and complete_receipts and summary['turn']['status'] == 'completed'
            and repair_commands_valid(summary['native_command_items'], repair_case)
            and summary['native_stop_order_verified'] and summary['final_source_verified'])
        summary['model_receipt'] = 'not_observed: retained WBC outputs are separate from context receipt'
    if mode == 'unchanged':
        session_hash = hashlib.sha256(json.dumps(sid, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        records = [json.loads(path.read_text()) for path in args.wbc_state.rglob('*.json') if path.parent.name == session_hash]
        stops = [record for record in records if record.get('event') == 'Stop']
        if args.prime_command:
            stops = ordered_repair_records(client.events, stops, args.project, sid)
        summary['unchanged_stop_records'] = stops
        summary['unchanged_source_verified'] = unchanged_source.read_bytes() == (args.expected_source.read_bytes() if args.prime_command else unchanged_before)
        final = stops[-1] if stops else {}
        value = final.get('payload', {})
        current = value.get('current', {})
        chain_valid = (len(stops) == 2 and stops[0].get('native_output', {}).get('decision') == 'block'
            and stops[0].get('binding') == final.get('binding')) if args.prime_command else len(stops) == 1
        receipt_plan = {'round_id': active['case_id'], 'model': active['model'], 'frozen_control_sha256': 'offline-synthetic',
            'limits': {'requests': active['limit'], 'total_tokens': 100000, 'reservation_tokens': 1000,
                'request_tokens': 10000, 'request_seconds': 300, 'round_seconds': 1800}}
        usage = observe(folder / 'receipts', receipt_plan, {'session_id': sid})
        summary['usage'] = usage
        expected_commands = {'root': str(args.project), 'response_sequence': active.get('response_sequence', [{'command': args.shell_command}])}
        summary['unchanged_commands_verified'] = repair_commands_valid(summary['native_command_items'], expected_commands)
        summary['local_oracle_passed'] &= (summary['unchanged_commands_verified'] and chain_valid and summary['unchanged_source_verified']
            and final.get('native_output', {}).get('decision') is None
            and value.get('automatic_checks') == 'not_run_unchanged_binding'
            and current.get('exit_code') == 1 and current.get('freshness') == 'current'
            and bool(current.get('findings')) and summary['turn']['status'] == 'completed'
            and usage['usage_status'] == 'complete' and not usage['issues'] and not usage['in_flight']
            and len(usage['requests']) == expected and all(row['status'] == 'completed' for row in usage['requests']))
    if mode == 'checker-stale':
        summary['stale_delivery_verified'] = stale_delivery_valid(client.events, args.project)
        summary['local_oracle_passed'] &= summary['stale_delivery_verified']
    if not summary['local_oracle_passed']:
        raise ValueError('Local native oracle mismatch. Preserve this case; do not call a paid provider.')
except Exception as error:
    summary['error'] = str(error)
finally:
    summary['sentinel_pid'] = sentinel.pid
    summary['sentinel_pgid'] = os.getpgid(sentinel.pid)
    summary['sentinel_survived'] = sentinel.poll() is None
    summary['native_process_exit_code'] = client.close()
    if args.marker and args.marker.exists():
        marker = json.loads(args.marker.read_text())
        assert marker['case_id'] == label and pathlib.Path(marker['cwd']).is_relative_to(args.wbc_state.resolve())
        end = time.monotonic() + 5

        def living(pid):
            row = subprocess.run(['ps', '-p', str(pid), '-o', 'stat='], capture_output=True, text=True).stdout.strip()
            return bool(row) and (not row.startswith('Z'))
        while time.monotonic() < end and any((living(marker[k]) for k in ('leader', 'child'))):
            time.sleep(0.05)
        summary['checker_processes_alive_after_interrupt'] = {k: living(marker[k]) for k in ('leader', 'child')}
        summary['checker_marker'] = marker
        (folder / 'checker-marker.json').write_text(json.dumps(marker, indent=2) + '\n')
        if any(summary['checker_processes_alive_after_interrupt'].values()):
            pgid = os.getpgid(marker['child']) if living(marker['child']) else os.getpgid(marker['leader'])
            assert pgid == marker['pgid'] and pgid == marker['leader']
            os.killpg(pgid, signal.SIGKILL)
            summary['external_qa_cleanup_required'] = True
    summary['integration_acceptance'] = integration_accepted(summary, checker_required=mode in ('checker-interrupt', 'checker-stale'))
    sentinel.terminate()
    sentinel.wait(timeout=5)
    (folder / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({k: v for k, v in summary.items() if k != 'hook_events'}, indent=2))
if 'error' in summary or not summary['integration_acceptance']:
    raise SystemExit(2)
