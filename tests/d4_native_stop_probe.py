"""Actual Codex host protocol with a loopback scripted provider. No paid model."""
import argparse, datetime, hashlib, json, os, pathlib, queue, re, signal, subprocess, sys, threading, time, tomllib, urllib.parse
from d4_stop_protocol import is_response
from d4_preparation import observe
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base', type=pathlib.Path, required=True)
parser.add_argument('--mode', choices=['observe', 'post-tool', 'unsupported-pre-tool', 'stop', 'rpc-post-tool', 'rpc-post-tool-delayed', 'rpc-post-model', 'compact', 'stall'], required=True)
parser.add_argument('--case', required=True)
parser.add_argument('--limit', type=int, default=3)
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

class Client:

    def __init__(self, folder):
        self.folder = folder
        self.events = []
        self.q = queue.Queue()
        self.seq = 0
        self.stop_sent = None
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
        v = self.q.get(timeout=timeout)
        self.events.append({'received': v, 'ns': time.time_ns()})
        if (mode.startswith('rpc-post-tool') and v.get('method') == 'hook/started' and (v['params']['run']['eventName'] == 'postToolUse') or (mode == 'rpc-post-model' and v.get('method') == 'hook/completed' and (v['params']['run']['eventName'] == 'postModelRequest'))) and self.stop_sent is None:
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
            self.send({'id': v['id'], 'result': {'contentItems': [{'type': 'inputText', 'text': 'Synthetic offline result.'}], 'success': True}})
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
        result = self.call('turn/start', {'threadId': thread, 'input': [{'type': 'text', 'text': 'Scripted offline transport probe.', 'text_elements': []}], 'model': 'gpt-6.1-sol', 'effort': 'medium'})
        turn = result['turn']['id']
        end = time.monotonic() + 30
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
folder = B / 'cases' / label
folder.mkdir(parents=True, exist_ok=False)
client = Client(folder)
summary = {'classification': 'Actual native host with local scripted provider. No real model inference.', 'mode': mode, 'real_model_calls': 0, 'paid_calls': 0}
try:
    client.call('initialize', {'clientInfo': {'name': 'wbc_offline_stop_probe', 'version': '1'}, 'capabilities': {'experimentalApi': True}})
    client.send({'method': 'initialized', 'params': {}})
    result = client.call('thread/start', {'cwd': str(B / 'project'), 'model': 'gpt-6.1-sol', 'modelProvider': 'offline_probe', 'approvalPolicy': 'never', 'sandbox': 'read-only', 'baseInstructions': 'This is a scripted offline transport test. No real model inference occurs.', 'dynamicTools': [{'type': 'function', 'name': 'offline_probe', 'description': 'Return a fixed local test result.', 'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False}}]})
    sid = result['thread']['id']
    active = {'case_id': 'offline-' + label, 'directory': str(folder), 'session_id': sid, 'model': 'gpt-6.1-sol', 'mode': mode, 'limit': args.limit, 'provider_cap': args.limit + 1}
    (B / 'active-case.json').write_text(json.dumps(active) + '\n')
    (folder / 'case.json').write_text(json.dumps(active, indent=2) + '\n')
    summary['session_id'] = sid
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
    summary['hook_events'] = [json.loads(p.read_text()) for p in sorted((folder / 'hook-events').glob('*.json'))]
    expected = 0 if mode == 'compact' else 1 if mode == 'stall' else args.limit + 1 if mode in ('observe', 'post-tool', 'unsupported-pre-tool', 'rpc-post-tool-delayed') else args.limit
    summary['expected_local_http_requests'] = expected
    summary['local_oracle_passed'] = summary['local_http_requests'] == expected
    summary['bound_held'] = summary['local_http_requests'] <= args.limit
    summary['native_model_qualification'] = False
    if mode.startswith('rpc-') and mode != 'rpc-post-tool-delayed':
        summary['local_oracle_passed'] &= summary['turn']['status'] == 'interrupted' and summary['interrupt_response'].get('result') == {} and ('error' not in summary['interrupt_response'])
    if mode == 'stall':
        summary['local_oracle_passed'] &= summary['turn']['status'] == 'interrupted' and summary['interrupt_response'].get('result') == {}
    if mode == 'compact':
        summary['local_oracle_passed'] &= summary.get('compaction_gate_run', {}).get('status') == 'stopped'
    if not summary['local_oracle_passed']:
        raise ValueError('Local native oracle mismatch. Preserve this case; do not call a paid provider.')
except Exception as error:
    summary['error'] = str(error)
finally:
    summary['native_process_exit_code'] = client.close()
    (folder / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({k: v for k, v in summary.items() if k != 'hook_events'}, indent=2))
if 'error' in summary:
    raise SystemExit(2)
