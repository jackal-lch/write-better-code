"""Actual reviewer host with loopback-only synthetic Responses streams. No model."""
import argparse
import http.server
import json
import os
from pathlib import Path
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wbc import reviewer
from wbc.common import digest, file_hash, run, save

NOTICE = '`[features].multi_agent` is deprecated. It still controls the V1 fallback. `[agents].enabled = false` disables subagent tools even when the model selects a subagent version, unless `[features].multi_agent_v2` is enabled.'
CASES = ('complete', 'commentary-final', 'commentary-next-request', 'commentary-stall',
         'final-stall', 'truncated', 'missing-usage', 'retry-http', 'retry-truncated')


def adjudicate(receipt, folder):
    kept, removed = [], []
    for line in Path(receipt['stdout']).read_bytes().splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            kept.append(line)
            continue
        item = event.get('item', {})
        if event.get('type') == 'item.completed' and item.get('type') == 'error' and item.get('message') == NOTICE:
            removed.append(event)
        else:
            kept.append(line)
    path = folder/'known-notices-removed.jsonl'
    path.write_bytes(b'\n'.join(kept) + b'\n')
    save(folder/'notice-adjudication.json', {'removed': removed, 'raw_sha256': file_hash(receipt['stdout'])})
    return {**receipt, 'stdout': str(path), 'artifacts': {**receipt['artifacts'], str(path): file_hash(path)}}


def probe(root, home, tool, mode):
    folder = root/mode
    folder.mkdir()
    receipts = folder/'request-receipts'
    receipts.mkdir()
    workspace = folder/'workspace'
    workspace.mkdir()
    requests, errors = [], []
    stopped = threading.Event()
    lock = threading.Lock()

    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *_):
            pass

        def do_GET(self):
            self.send_error(404)

        def do_POST(self):
            try:
                if self.client_address[0] != '127.0.0.1' or self.path not in ('/responses', '/v1/responses'):
                    raise ValueError('Unexpected destination')
                if self.headers.get('Authorization'):
                    raise ValueError('Credentials are forbidden in the loopback fixture')
                length = int(self.headers['Content-Length'])
                if length > 2 * 1024 * 1024:
                    raise ValueError('Request exceeds fixture bound')
                body = json.loads(self.rfile.read(length))
                with lock:
                    count = len(requests) + 1
                    requests.append({'ordinal': count, 'model': body.get('model'), 'path': self.path,
                                     'authorization_present': False, 'synthetic': True})
                    save(folder/'provider-requests.json', requests)
                if count > (2 if mode in ('commentary-next-request', 'retry-http', 'retry-truncated') else 1):
                    raise ValueError('Fixture request cap exceeded')
                if mode == 'retry-http' and count == 1:
                    self.send_error(503, 'Synthetic retry control')
                    self.close_connection = True
                    return
                def message(suffix, text, channel):
                    return {'id': 'msg_'+str(count)+suffix, 'type': 'message', 'role': 'assistant',
                            'status': 'completed', 'channel': channel,
                            'content': [{'type': 'output_text', 'text': text, 'annotations': []}]}
                ack = message('a', 'I will assess the supplied evidence.', 'commentary')
                final = message('f', '{"ok":true}', 'final')
                if mode == 'commentary-final':
                    items = [ack, final]
                elif mode in ('commentary-stall', 'truncated') or (mode in ('commentary-next-request', 'retry-truncated') and count == 1):
                    items = [ack]
                else:
                    items = [final]
                response = {'id': 'resp_'+str(count), 'object': 'response', 'created_at': int(time.time()),
                            'status': 'completed', 'model': body.get('model'), 'output': items}
                if mode != 'missing-usage':
                    response['usage'] = {'input_tokens': 100, 'output_tokens': 10, 'total_tokens': 110,
                                         'input_tokens_details': {'cached_tokens': 0},
                                         'output_tokens_details': {'reasoning_tokens': 0}}
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Cache-Control', 'no-cache')
                self.send_header('Connection', 'close')
                self.end_headers()
                def emit(kind, data):
                    self.wfile.write(('event: '+kind+'\ndata: '+json.dumps({'type': kind, **data})+'\n\n').encode())
                    self.wfile.flush()
                emit('response.created', {'response': {**response, 'status': 'in_progress', 'output': []}})
                for index, item in enumerate(items):
                    emit('response.output_item.added', {'output_index': index, 'item': item})
                    emit('response.output_item.done', {'output_index': index, 'item': item})
                if mode in ('commentary-stall', 'final-stall'):
                    save(folder/'provider-stalled.json', {'after_items': len(items), 'terminal_event_sent': False})
                    stopped.wait(20)
                elif mode != 'truncated' and not (mode == 'retry-truncated' and count == 1):
                    emit('response.completed', {'response': response})
                    save(folder/f'provider-completed-{count}.json', {'usage_supplied': mode != 'missing-usage',
                                                                  'usage': response.get('usage')})
                self.close_connection = True
            except (OSError, ValueError, KeyError) as error:
                errors.append(type(error).__name__+': '+str(error))
                save(folder/'provider-errors.json', errors)
                self.close_connection = True

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    endpoint = 'http://127.0.0.1:'+str(server.server_port)+'/v1'
    schema = folder/'schema.json'
    save(schema, {'type': 'object', 'properties': {'ok': {'type': 'boolean'}},
                  'required': ['ok'], 'additionalProperties': False})
    prompt = folder/'prompt.txt'
    prompt.write_text('Synthetic protocol control. Return {"ok":true}. No tools.\n')
    binding = digest({'case': mode, 'endpoint': endpoint})
    env = {k: v for k, v in os.environ.items() if k in ('PATH', 'HOME', 'TMPDIR', 'LANG', 'LC_ALL', 'SYSTEMROOT')}
    env.update(CODEX_HOME=str(home), WBC_REVIEW_RECEIPTS=str(receipts), WBC_REVIEW_ID=mode,
               WBC_REVIEW_BINDING=binding, WBC_REVIEW_MODEL='gpt-6.1-sol')
    argv = reviewer.command(tool, {'model': 'gpt-6.1-sol', 'reasoning': 'medium'}, schema, workspace)[:-1]
    argv += ['-c', 'model_provider="offline_receipt_probe"']
    fields = {'name': 'Local synthetic receipt probe', 'base_url': endpoint, 'wire_api': 'responses',
              'requires_openai_auth': False, 'supports_websockets': False,
              'request_max_retries': 1 if mode == 'retry-http' else 0,
              'stream_max_retries': 1 if mode == 'retry-truncated' else 0, 'stream_idle_timeout_ms': 30000}
    for key, value in fields.items():
        argv += ['-c', 'model_providers.offline_receipt_probe.'+key+'='+json.dumps(value)]
    argv += ['-']
    save(folder/'dispatch.json', {'argv': argv, 'endpoint': endpoint, 'credentials_supplied': False,
                                 'synthetic_only': True, 'provider_fields': fields})
    try:
        receipt = run(argv, workspace, env, folder/'execution', 12, stdin_path=prompt, capture_interrupt=True)
    finally:
        stopped.set()
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    receipt.update(request_receipts=str(receipts), diagnostic_binding={'review_id': mode, 'binding_hash': binding, 'model': 'gpt-6.1-sol'})
    save(folder/'raw-receipt.json', receipt)
    raw_report, raw_usage, raw_issues = reviewer.parse_events(receipt)
    report, usage, issues = reviewer.parse_events(adjudicate(receipt, folder))
    result = {'synthetic_only': True, 'requests': len(requests), 'execution_status': receipt['status'],
              'exit_code': receipt['exit_code'], 'raw_report': raw_report, 'raw_usage': raw_usage,
              'raw_issues': raw_issues, 'adjudicated_report': report, 'adjudicated_usage': usage,
              'adjudicated_issues': issues, 'provider_errors': errors, 'cleanup': receipt.get('cleanup')}
    save(folder/'result.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--review-home', type=Path, required=True)
    parser.add_argument('--cases', nargs='+', choices=CASES, default=list(CASES))
    args = parser.parse_args()
    root, home = args.evidence.resolve(), args.review_home.resolve()
    repo = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(repo):
        parser.error('Use a new external evidence directory.')
    if (home/'auth.json').exists() or (home/'auth.json').is_symlink():
        parser.error('The diagnostic home must contain no authentication file or reference.')
    diagnostics = reviewer.prepare_diagnostics(home)
    root.mkdir(parents=True)
    tool = reviewer.identity()
    save(root/'plan.json', {'cases': args.cases, 'paid_calls': 0, 'synthetic_only': True,
                           'timeout_seconds': 12, 'native_executable': tool, 'profile': diagnostics,
                           'runner_sha256': file_hash(__file__),
                           'limits': 'Scripted loopback responses cannot identify the cause of a live provider stall.'})
    results = {}
    for mode in args.cases:
        results[mode] = probe(root, home, tool, mode)
        save(root/'summary.json', results)
        row = results[mode]
        print(mode, 'execution', row['execution_status'], 'requests', row['requests'],
              'usage', row['adjudicated_usage']['status'], row['adjudicated_usage']['complete_total'],
              'report', row['adjudicated_report'], flush=True)
    assert all(file_hash(p) == h for p, h in diagnostics['identity'].items()), 'Diagnostic profile changed'
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
