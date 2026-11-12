"""External native qualification runner. Registration submits no model turn."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time
import tomllib
import urllib.parse
from d4_preparation import digest, observe
from d4_trial_control import TrialControl, guarded_turn_start, retain_watchdog


def verify_native_executable(identity):
    path = Path(identity['path'])
    if (not path.is_absolute() or path.is_symlink() or not path.is_file()
            or not os.access(path, os.X_OK)
            or hashlib.sha256(path.read_bytes()).hexdigest() != identity['sha256']):
        raise ValueError('Pinned native executable is missing, changed, or unsupported')
    return str(path)


def provider_command(provider, native_executable):
    command = [verify_native_executable(native_executable), 'app-server', '--stdio', '-c', 'model_provider=' + json.dumps(provider)]
    if provider == 'wbc_qualification':
        fields = {'name': 'WBC bounded native qualification', 'requires_openai_auth': True,
                  'request_max_retries': 0, 'stream_max_retries': 0,
                  'supports_websockets': False, 'wire_api': 'responses'}
        for key, value in fields.items():
            command += ['-c', 'model_providers.wbc_qualification.' + key + '=' + json.dumps(value)]
    return command


class NativeClient:
    def __init__(self, evidence, native_executable, provider="openai"):
        self.events, self.sequence, self.watchdog = [], 0, None
        self.evidence = evidence
        command = provider_command(provider, native_executable)
        self.stderr = (evidence / 'native-stderr.txt').open('x')
        # Use the user's existing native authentication. Never copy credentials.
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=self.stderr, text=True, start_new_session=True)
        self.messages = queue.Queue()
        def read():
            for line in self.process.stdout:
                try:
                    self.messages.put(json.loads(line))
                except ValueError:
                    self.messages.put({'invalid_native_output': True})
        self.reader = threading.Thread(target=read, daemon=True)
        self.reader.start()

    def send(self, message):
        self.events.append({'sent': message, 'monotonic': time.monotonic()})
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()

    def next(self, deadline):
        while time.monotonic() < deadline:
            if self.watchdog:
                self.watchdog.tick(time.monotonic())
            try:
                message = self.messages.get(timeout=.02)
            except queue.Empty:
                if self.process.poll() is not None:
                    raise RuntimeError('Owned native client exited')
                continue
            self.events.append({'received': message, 'monotonic': time.monotonic()})
            if self.watchdog:
                self.watchdog.receive(message)
                params = message.get('params', {})
                if (message.get('method') in ('turn/started', 'turn/completed')
                        and params.get('threadId') == self.watchdog.thread
                        and self.watchdog.turn is None):
                    self.watchdog.arm_turn(params['turn']['id'])

                if (message.get('method') == 'turn/completed'
                        and params.get('threadId') == self.watchdog.thread
                        and params.get('turn', {}).get('id') == self.watchdog.turn):
                    self.watchdog.tick(time.monotonic(), native_status=params['turn']['status'])
            return message
        raise TimeoutError('Native observation deadline reached')

    def call(self, method, params):
        self.sequence += 1
        identity = 'campaign-client-' + str(self.sequence)
        self.send({'id': identity, 'method': method, 'params': params})
        deadline = time.monotonic() + 30
        while True:
            message = self.next(deadline)
            if message.get('id') == identity and 'method' not in message:
                if 'error' in message:
                    raise RuntimeError(str(message['error']))
                if method == 'turn/start' and self.watchdog:
                    self.watchdog.arm_turn(message['result']['turn']['id'])
                return message['result']

    def close(self):
        self.process.stdin.close()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            # Own process only. Leave the global native daemon untouched.
            self.process.terminate()
            self.process.wait(timeout=5)
        self.reader.join(timeout=1)
        self.process.stdout.close()
        self.stderr.close()
        (self.evidence / 'native-rpc.json').write_text(json.dumps(self.events, indent=2) + '\n')


def verify_native(native, plan, session=None):
    if (native.get('model') != plan['model'] or native.get('modelProvider') != plan.get('native_provider', 'openai')
            or native.get('reasoningEffort') != plan['reasoning']
            or native['thread'].get('cliVersion') != plan['native_version']
            or Path(native['thread']['cwd']).resolve() != Path(plan['root']).resolve()
            or (session is not None and native['thread']['id'] != session)):
        raise ValueError('Native model, reasoning, provider, project, or thread mismatch')


def verify_frozen_files(files):
    if not isinstance(files, dict) or not files:
        raise ValueError('Missing frozen trial files')
    for name, expected in files.items():
        path = Path(name)
        if not path.is_absolute() or path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Frozen trial file changed: ' + name)


def verify_setup(plan):
    verify_frozen_files(plan['frozen_files'])
    root = Path(plan['root']).resolve()
    for name, expected in plan['fixture_hashes'].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Frozen fixture changed: ' + name)
    expected = plan['installed_file_hashes']
    if not expected:
        raise ValueError('Missing installed artifact identity')
    code = ("import pathlib,wbc,hashlib,json;root=pathlib.Path(wbc.__file__).parent.parent;"
            "print(json.dumps({n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in "
            + repr(list(expected)) + "}))")
    result = subprocess.run([plan['active_installation']['python'], '-I', '-c', code],
        capture_output=True, text=True, check=True, timeout=15)
    if json.loads(result.stdout) != expected:
        raise ValueError('Installed artifact differs from frozen wheel identity')
    code = ('import json;from pathlib import Path;from wbc.common import inventory;'
            + 'print(json.dumps(inventory(Path(' + repr(str(root)) + '),'
            + repr(plan.get('language', 'rust')) + ')))')
    result = subprocess.run([plan['active_installation']['python'], '-I', '-c', code],
        capture_output=True, text=True, check=True, timeout=15)
    if json.loads(result.stdout) != plan['fixture_inventory']:
        raise ValueError('Complete candidate inventory differs from frozen fixture')



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--readiness', type=Path)
    parser.add_argument('--authorization', type=Path)
    parser.add_argument('--prompt', type=Path)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    verify_native_executable(plan['native_executable'])
    repository = Path(__file__).resolve().parents[1]
    if (repository / 'pyproject.toml').exists() and args.evidence.resolve().is_relative_to(repository):
        raise ValueError('Trial evidence must be external')
    args.evidence.mkdir(parents=True, exist_ok=False)
    if args.execute:
        verify_setup(plan)
    provider = plan.get('native_provider', 'openai')
    if args.execute and provider == 'openai':
        raise ValueError('Built-in provider retry behavior is unqualified; execution denied')
    if provider not in ('openai', 'wbc_qualification'):
        if plan.get('offline_validation') is not True or provider != 'offline_probe':
            raise ValueError('Only explicit offline validation may use a custom provider')
        config = tomllib.loads((Path(os.environ['CODEX_HOME']) / 'config.toml').read_text())
        transport = config['model_providers'][provider]
        if (urllib.parse.urlparse(transport['base_url']).hostname != '127.0.0.1'
                or transport.get('requires_openai_auth') is not False
                or transport.get('request_max_retries') != 0 or transport.get('stream_max_retries') != 0):
            raise ValueError('Offline validation requires unauthenticated loopback with no retries')
    client = NativeClient(args.evidence, plan['native_executable'], provider)
    try:
        client.call('initialize', {'clientInfo': {'name': 'wbc_external_trial', 'version': '1'},
                                  'capabilities': {'experimentalApi': True}})
        client.send({'method': 'initialized', 'params': {}})
        params = {'cwd': plan['root'], 'model': plan['model'], 'modelProvider': provider,
                  'approvalPolicy': 'never', 'sandbox': 'workspace-write',
                  'config': {'model_reasoning_effort': plan['reasoning']}}
        if not args.execute:
            native = client.call('thread/start', params)
            verify_native(native, plan)
            client.call('thread/name/set', {'threadId': native['thread']['id'],
                                           'name': 'WBC pending qualification setup'})
            (args.evidence / 'registration.json').write_text(json.dumps(native, indent=2) + '\n')
            history = Path(native['thread']['path'])
            rows = [json.loads(line) for line in history.read_text().splitlines()]
            metadata = [row for row in rows if row.get('type') == 'session_meta']
            (args.evidence / 'pre-turn-metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
            return
        if not (args.readiness and args.authorization and args.prompt):
            raise ValueError('Execution requires readiness, authorization, and frozen prompt')
        ready, auth = json.loads(args.readiness.read_text()), json.loads(args.authorization.read_text())
        native = client.call('thread/resume', {**params, 'threadId': ready['session_id']})
        verify_native(native, plan, ready['session_id'])
        verify_setup(plan)
        started = time.monotonic()
        client.watchdog = TrialControl(ready['session_id'], None, plan['limits'], started,
            lambda: observe(Path(plan['receipts_path']), plan, ready), client.send,
            lambda value: retain_watchdog(Path(plan['watchdog_path']), digest(plan), value), pending_turn=True)
        result = guarded_turn_start(client, Path(plan['receipts_path']), plan, ready, auth, args.prompt)
        (args.evidence / 'admission.json').write_text(json.dumps(result, indent=2) + '\n')
        if not result['admitted']:
            raise ValueError('Native turn admission denied')
        client.watchdog.arm_turn(result['native_result']['turn']['id'])
        while client.watchdog.native_status is None:
            client.next(started + plan['limits']['round_seconds'] + 15)
        (args.evidence / 'watchdog-final.json').write_text(json.dumps(client.watchdog.snapshot(), indent=2) + '\n')
    except Exception as error:
        if client.watchdog:
            client.watchdog.request_stop('Runner exception: ' + str(error))
            deadline = time.monotonic() + 15
            while (client.watchdog.native_status is None or not client.watchdog.acknowledged) and time.monotonic() < deadline:
                try:
                    client.next(deadline)
                except Exception:
                    break
            (args.evidence / 'exception-stop.json').write_text(json.dumps(client.watchdog.snapshot(), indent=2) + '\n')
        raise
    finally:
        client.close()


if __name__ == '__main__':
    main()
