"""External diagnostic receipt hook. No host launch or model dispatch."""
import argparse
import json
from pathlib import Path
import sys
from wbc.review_receipts import capture, digest


def collect(payload, plan, ready):
    if ready.get('plan_sha256') != digest(plan):
        raise ValueError('Readiness plan digest mismatch')
    if payload.get('hook_event_name') not in ('PreModelRequest', 'PostModelRequest'):
        raise ValueError('Only diagnostic model-request events are supported')
    if not ready.get('session_id') or payload.get('session_id') != ready['session_id']:
        raise ValueError('Native session mismatch')
    if payload.get('model') != plan['model']:
        raise ValueError('Native model mismatch')
    if (not isinstance(payload.get('cwd'), str) or not payload['cwd']
            or Path(payload['cwd']).resolve() != Path(plan['root']).resolve()):
        raise ValueError('Native project mismatch')
    receipts = Path(plan['receipts_path']).resolve()
    if receipts.is_relative_to(Path(plan['root']).resolve()):
        raise ValueError('Diagnostic evidence must be outside the candidate project')
    return capture(payload, receipts, plan['round_id'],
                   plan['frozen_control_sha256'], plan['model'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--readiness', type=Path, required=True)
    args = parser.parse_args()
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise ValueError('Oversized diagnostic input')
    collect(json.loads(raw), json.loads(args.plan.read_text()), json.loads(args.readiness.read_text()))
    print('{}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print('Diagnostic receipt failed: ' + str(error), file=sys.stderr)
        # Diagnostic hook failure does not prove that native dispatch stopped.
        raise SystemExit(1)
