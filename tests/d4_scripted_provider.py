"""Loopback-only scripted transport. No forwarding and no model inference."""
import argparse, http.server, json, pathlib, sys, time, threading
from d4_stop_protocol import scripted_step
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base', type=pathlib.Path, required=True)
args = parser.parse_args()
B = args.base.resolve()
repository = pathlib.Path(__file__).resolve().parent.parent
assert not ((repository / 'pyproject.toml').exists() and B.is_relative_to(repository)), 'Evidence must be outside the product tree'

request_lock = threading.Lock()

class Handler(http.server.BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_error(404)

    def do_POST(self):
        try:
            assert self.client_address[0] == '127.0.0.1'
            assert self.path in ('/responses', '/v1/responses'), self.path
            assert not self.headers.get('Authorization'), 'No credentials are accepted by this fixture'
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            active = json.loads((B / 'active-case.json').read_text())
            folder = pathlib.Path(active['directory'])
            log = folder / 'local-provider-requests.jsonl'
            with request_lock:
                count = len(log.read_text().splitlines()) + 1 if log.exists() else 1
                with log.open('a') as f:
                    f.write(json.dumps({'synthetic': True, 'admitted': count <= active.get('provider_cap', 4), 'ordinal': count, 'model': body.get('model'), 'reasoning': body.get('reasoning'), 'received_ns': time.time_ns(), 'path': self.path, 'request_keys':list(body),'tool_shapes': [{'type': x.get('type'), 'name': x.get('name'), 'nested': [{'name': t.get('name'), 'type': t.get('type')} for t in x.get('tools', [])]} for x in body.get('tools', [])]}) + '\n')
            assert count <= active.get('provider_cap', 4), 'Offline oracle cap reached'
            if active['mode'] == 'stall':
                (folder / 'provider-started').write_text('Synthetic stream started.\n')
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.end_headers()
                self.wfile.write(b': synthetic waiting\n\n')
                self.wfile.flush()
                time.sleep(8)
                return
            step = scripted_step(active, count) if 'response_sequence' in active else None
            final = 'final' in step if step is not None else active['mode'] == 'stop' or count == active.get('provider_cap', 4)
            if final:
                item = {'id': 'msg_' + str(count), 'type': 'message', 'role': 'assistant', 'status': 'completed', 'content': [{'type': 'output_text', 'text': step['final'] if step is not None else 'Synthetic local final.', 'annotations': []}]}
            else:
                command = step['command'] if step is not None else active.get('shell_command', "printf 'native shell control\\n'")
                if active.get('tool_kind') == 'native-exec':
                    item = {'id': 'fc_' + str(count), 'type': 'function_call', 'status': 'completed', 'call_id': 'call_' + str(count), 'name': 'exec_command', 'arguments': json.dumps({'cmd': command, 'max_output_tokens': 100})}
                elif active.get('tool_kind') == 'native-code-exec':
                    item = {'id': 'ctc_' + str(count), 'type': 'custom_tool_call', 'status': 'completed', 'call_id': 'call_' + str(count), 'name': 'exec', 'input': 'text(await tools.exec_command(' + json.dumps({'cmd': command, 'max_output_tokens': 100}) + '));'}
                else:
                    item = {'id': 'fc_' + str(count), 'type': 'function_call', 'status': 'completed', 'call_id': 'call_' + str(count), 'name': 'offline_probe', 'arguments': '{}'}
            response = {'id': 'resp_' + str(count), 'object': 'response', 'created_at': int(time.time()), 'status': 'completed', 'model': body.get('model'), 'output': [item], 'usage': {'input_tokens': 100, 'output_tokens': 10, 'total_tokens': 110, 'input_tokens_details': {'cached_tokens': 0}, 'output_tokens_details': {'reasoning_tokens': 0}}}
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'close')
            self.end_headers()
            for kind, data in [('response.created', {'response': {**response, 'status': 'in_progress', 'output': []}}), ('response.output_item.added', {'output_index': 0, 'item': item}), ('response.output_item.done', {'output_index': 0, 'item': item}), ('response.completed', {'response': response})]:
                self.wfile.write(('event: ' + kind + '\ndata: ' + json.dumps({'type': kind, **data}) + '\n\n').encode())
                self.wfile.flush()
            self.close_connection = True
        except Exception as error:
            with (B / 'provider-errors.jsonl').open('a') as f:
                f.write(json.dumps({'error': str(error), 'time_ns': time.time_ns()}) + '\n')
            self.send_error(500, str(error))
import urllib.parse
port = urllib.parse.urlparse(json.loads((B / 'endpoint.json').read_text())['base_url']).port
server = http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler)
(B / 'endpoint-v2.json').write_text(json.dumps({'base_url': 'http://127.0.0.1:' + str(server.server_port) + '/v1', 'classification': 'Local synthetic transport. No model and no forwarding.'}) + '\n')
print(json.dumps({'port': server.server_port, 'synthetic_only': True}), flush=True)
server.serve_forever()
