"""External trial watchdog. No host launch, prompt dispatch, or paid call."""
from d4_stop_protocol import is_response


class DispatchClaimExists(Exception):
    pass


class TrialControl:
    def __init__(self, thread, turn, limits, started, observe_usage, send_interrupt, retain_stop=None, *, pending_turn=False):
        if not thread or (not turn and not pending_turn) or limits['round_seconds'] <= 0:
            raise ValueError('Exact native identity and positive deadline required')
        self.thread, self.turn = thread, turn
        self.limits, self.started = limits, started
        self.observe_usage, self.send_interrupt = observe_usage, send_interrupt
        self.reasons = []
        self.interrupt_id = None
        self.interrupt_error = None
        self.acknowledged = False
        self.native_status = None
        self.usage = None
        self.stop_latched = False
        self.retain_stop = retain_stop

    def tick(self, now, *, native_status=None):
        if native_status is not None:
            self.native_status = native_status
        try:
            self.usage = self.observe_usage()
            reasons = list(self.usage['issues']) + list(self.usage['stop_conditions'])
            if self.usage['known_tokens']['total_tokens'] + self.limits['reservation_tokens'] > self.limits['total_tokens']:
                reasons.append('Next token reservation does not fit')
            if self.native_status is not None and self.usage['usage_status'] != 'complete':
                reasons.append('Native turn ended without complete usage; later paid work blocked')
        except Exception as error:
            reasons = ['Usage observation failed: ' + str(error)]
        if now - self.started >= self.limits['round_seconds']:
            reasons.append('Controller wall-clock deadline reached')
        self.reasons = list(dict.fromkeys(self.reasons + reasons))
        if self.reasons and not self.stop_latched:
            self.stop_latched = True
            if self.retain_stop is not None:
                try:
                    self.retain_stop(self.snapshot())
                except Exception as error:
                    self.reasons.append('Stop retention failed: ' + str(error))
        self._send_if_stopped()
        return self.snapshot()

    def _send_if_stopped(self):
        if self.stop_latched and self.native_status is None and self.turn and self.interrupt_id is None:
            self.interrupt_id = 'wbc-external-stop'
            try:
                self.send_interrupt({'id': self.interrupt_id, 'method': 'turn/interrupt',
                    'params': {'threadId': self.thread, 'turnId': self.turn}})
            except Exception as error:
                self.interrupt_error = str(error)

    def arm_turn(self, turn):
        if not turn or (self.turn is not None and self.turn != turn):
            raise ValueError('Native turn identity mismatch')
        self.turn = turn
        self._send_if_stopped()

    def request_stop(self, reason):
        self.reasons = list(dict.fromkeys(self.reasons + [reason]))
        self.tick(self.started)

    def receive(self, message):
        if self.interrupt_id is not None and is_response(message, self.interrupt_id):
            self.acknowledged = message.get('result') == {} and 'error' not in message
            if 'error' in message:
                self.interrupt_error = message['error']

    def snapshot(self):
        return {'stop_reasons': self.reasons, 'interrupt_requested': self.interrupt_id is not None,
                'interrupt_acknowledged': self.acknowledged, 'interrupt_error': self.interrupt_error,
                'native_status': self.native_status, 'usage': self.usage,
                'later_paid_work_blocked': self.stop_latched,
                'policy_acceptance': 'not_assessed'}


def retain_watchdog(path, binding, snapshot):
    """Retain a one-way stop record. Never overwrite an earlier observation."""
    import json
    from pathlib import Path
    from d4_preparation import digest
    record = {'binding': binding, 'watchdog': snapshot}
    path = Path(path)
    if snapshot.get('later_paid_work_blocked') is True or snapshot.get('stop_reasons'):
        path = path.with_name(path.name + '.stopped')
    with path.open('x') as stream:
        json.dump({'record': record, 'sha256': digest(record)}, stream, sort_keys=True)
        stream.write('\n')


def admit_dispatch(path, binding, gate_result, dispatch, *, allow_initial=False):
    """Use retained watchdog and existing admission; never infer authorization."""
    import json
    from pathlib import Path
    from d4_preparation import digest
    reasons = list(gate_result.get('reasons', []))
    if gate_result.get('admitted') is not True:
        reasons.append('Existing trial admission is denied')
    try:
        path = Path(path)
        if (path.with_name(path.name + '.stopped').exists()
                or path.with_name(path.name + '.stopped').is_symlink()):
            reasons.append('Append-only watchdog stop blocks dispatch')
        if path.is_symlink():
            raise ValueError('Symlink watchdog record')
        envelope = json.loads(path.read_text())
        record = envelope['record']
        if envelope['sha256'] != digest(record) or record['binding'] != binding:
            raise ValueError('Watchdog binding or digest mismatch')
        value = record['watchdog']
        if value.get('later_paid_work_blocked') is not False or value.get('stop_reasons') != []:
            reasons.append('Retained watchdog stop blocks dispatch')
        usage = value['usage']
        if usage.get('issues') or usage.get('stop_conditions') or usage.get('in_flight'):
            reasons.append('Failed, incomplete, or exhausted receipt evidence')
        initial = (allow_initial and usage.get('request_attempts') == 0
            and usage.get('requests') == [] and usage.get('in_flight') is None
            and usage.get('known_tokens', {}).get('total_tokens') == 0)
        if not initial and (usage.get('usage_status') != 'complete' or usage.get('complete_total') is None):
            reasons.append('Complete usage is unknown')
        if any(row.get('status') != 'completed' for row in usage.get('requests', [])):
            reasons.append('Failed/cancelled request blocks dispatch')
    except (OSError, ValueError, KeyError, TypeError) as error:
        reasons.append('Retained watchdog is unavailable or invalid: ' + str(error))
    if reasons:
        return {'admitted': False, 'reasons': reasons, 'dispatch_called': False}
    dispatch()
    return {'admitted': True, 'reasons': [], 'dispatch_called': True}


def guarded_dispatch(receipts, plan, ready, authorization, watchdog_path,
                     expected_requests, observed_turn_requests, dispatch):
    """Connect the actual external gate and stage reservations to dispatch."""
    from d4_preparation import gate, stage_headroom, digest
    admission = gate(receipts, plan, ready, authorization)
    headroom = stage_headroom(admission, plan['limits'], expected_requests, observed_turn_requests)
    reasons = list(admission['reasons']) + list(headroom['reasons'])
    combined = {'admitted': admission['admitted'] and headroom['planning_allows_stage'],
                'reasons': list(dict.fromkeys(reasons))}
    def claimed_dispatch():
        import json
        from pathlib import Path
        claim = Path(watchdog_path).with_name(Path(watchdog_path).name + '.dispatch-claim')
        try:
            stream = claim.open('x')
        except FileExistsError as error:
            raise DispatchClaimExists from error
        with stream:
            json.dump({'plan_sha256': digest(plan), 'session_id': ready.get('session_id'),
                       'status': 'pending_authoritative_completion'}, stream)
        dispatch()
    try:
        result = admit_dispatch(watchdog_path, digest(plan), combined, claimed_dispatch,
                                allow_initial=admission['diagnostics']['request_attempts'] == 0)
    except DispatchClaimExists:
        result = {'admitted': False, 'reasons': ['Dispatch claim already exists; no automatic retry'], 'dispatch_called': False}
    return {**result, 'gate': admission, 'stage_headroom': headroom}


def guarded_turn_start(client, receipts, plan, ready, authorization, prompt_path):
    """External native turn dispatch with one plan-bound watchdog namespace."""
    import hashlib
    import json
    from pathlib import Path
    prompt = Path(prompt_path).read_bytes()
    if hashlib.sha256(prompt).hexdigest() != plan['prompt_sha256']:
        return {'admitted': False, 'reasons': ['Frozen prompt hash mismatch'], 'dispatch_called': False}
    watchdog = Path(plan['watchdog_path'])
    response = {}
    params = {'threadId': ready.get('session_id'), 'model': plan['model'],
              'effort': plan['reasoning'], 'input': [{'type': 'text',
                  'text': prompt.decode('utf-8'), 'text_elements': []}]}
    def dispatch():
        request_path = watchdog.with_name(watchdog.name + '.turn-request.json')
        with request_path.open('x') as stream:
            json.dump({'method': 'turn/start', 'params': params}, stream, sort_keys=True)
            stream.write('\n')
        response['native_result'] = client.call('turn/start', params)
    result = guarded_dispatch(receipts, plan, ready, authorization, watchdog,
        plan['stage_expected_requests'], plan['prior_observed_turn_requests'], dispatch)
    return {**result, **response}
