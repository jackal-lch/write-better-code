"""Bounded offline Rust lint experiment. Never changes WBC or calls a model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

CASES = {
    'unchecked_narrowing': ('violation', 'A count must not lose high bits.', '/// Convert a count.\npub fn convert(value: u64) -> u8 { value as u8 }\n'),
    'checked_conversion': ('allowed', 'Out-of-range input returns an error.', '/// Convert a count or return a range error.\npub fn convert(value: u64) -> Result<u8, std::num::TryFromIntError> { u8::try_from(value) }\n'),
    'intentional_low_byte': ('allowed', 'The protocol explicitly requires the low byte.', '/// Return the low byte, deliberately discarding upper bits.\npub fn convert(value: u64) -> u8 { value as u8 }\n'),
    'scoped_low_byte': ('allowed', 'The same contract has a narrowly scoped lint exception.', '#[allow(clippy::cast_possible_truncation)]\n/// Return the low byte, deliberately discarding upper bits.\npub fn convert(value: u64) -> u8 { value as u8 }\n'),
    'masked_low_byte': ('allowed', 'Masking establishes the valid conversion range.', '/// Return the low byte.\npub fn convert(value: u64) -> u8 { (value & 255) as u8 }\n'),
    'missing_public_docs': ('violation', 'An exported library operation needs a contract.', 'pub fn value() -> u8 { 42 }\n'),
    'private_helper': ('allowed', 'A trivial private helper does not need narration.', 'fn helper() -> u8 { 42 }\n/// Return the answer.\npub fn value() -> u8 { helper() }\n'),
    'incorrect_docs': ('violation', 'The documented result contradicts the implementation.', '/// Always return 42.\npub fn value() -> u8 { 0 }\n'),
    'test_helper': ('allowed', 'A test-only helper is not a public library contract.', '/// Return the answer.\npub fn value() -> u8 { 42 }\n#[cfg(test)]\nmod tests {\n    pub fn helper() -> u8 { 42 }\n    #[test]\n    fn check_value() { assert_eq!(super::value(), helper()); }\n}\n'),
    'generated_scoped': ('allowed', 'An explicit module exception covers generated API documentation.', '#[allow(missing_docs)]\npub mod generated { include!("generated.rs"); }\n'),
    'suppressed_defect': ('violation', 'An allow attribute does not justify loss of required data.', '#[allow(clippy::cast_possible_truncation)]\n/// Convert a count without losing data.\npub fn convert(value: u64) -> u8 { value as u8 }\n'),
    'feature_scoped': ('violation_when_enabled', 'Undocumented API is behind an explicitly selected feature.', '#[cfg(feature = "extra")]\npub fn extra_value() -> u8 { 42 }\n/// Return the answer.\npub fn value() -> u8 { 42 }\n'),
    'unrelated_lint': ('violation', 'A redundant boolean comparison has an unrelated lint ID.', '/// Return whether the flag is true.\npub fn value(flag: bool) -> bool { flag == true }\n'),
    'compiler_error': ('compile_failure', 'A compiler error is not a conversion lint.', '/// Return a value.\npub fn value() -> u8 { not_defined }\n'),
}
MANIFEST = '[package]\nname = "lint-probe"\nversion = "0.1.0"\nedition = "2021"\n\n[features]\nextra = []\n'
LINTS = '\n[lints.rust]\nmissing_docs = "warn"\n\n[lints.clippy]\ncast_possible_truncation = "warn"\n'


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


def diagnostics(raw):
    found = []
    for line in raw.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get('reason') != 'compiler-message':
            continue
        message = row['message']
        spans = [{k: s[k] for k in ('file_name', 'line_start', 'column_start', 'is_primary')} for s in message.get('spans', [])]
        found.append({'code': (message.get('code') or {}).get('code'), 'level': message['level'], 'message': message['message'], 'spans': spans})
    return found



def attribution_probe(rows):
    """Test a small mapping over native results without changing product code."""
    rules = {'missing_docs': 'DOC-01', 'clippy::cast_possible_truncation': 'TYPE-02'}
    output = []
    for row in rows:
        mapped = [{**d, 'rule_ids': [rules[d['code']]] if d['code'] in rules else []}
                  for d in row['diagnostics']]
        assert len(mapped) == len(row['diagnostics'])
        assert all({k: v for k, v in d.items() if k != 'rule_ids'} == original
                   for d, original in zip(mapped, row['diagnostics']))
        output.append({'case': row['case'], 'profile': row['profile'],
                       'exit_code': row['exit_code'], 'diagnostics': mapped})
    lookup = {(r['case'], r['profile']): r for r in output}
    for name, rid in [('missing_public_docs', 'DOC-01'), ('unchecked_narrowing', 'TYPE-02')]:
        assert {tuple(d['rule_ids']) for d in lookup[name, 'selected']['diagnostics']} == {(rid,)}
    for name in ('unrelated_lint', 'compiler_error'):
        row = lookup[name, 'selected']
        assert row['exit_code'] != 0 and row['diagnostics']
        assert not any(d['rule_ids'] for d in row['diagnostics'])
    return output


def run(argv, cwd, folder, env=None):
    folder.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    try:
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=90)
        stdout, stderr, code = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout or b''
        stderr = error.stderr or b''
        stdout = stdout.decode(errors='replace') if isinstance(stdout, bytes) else stdout
        stderr = stderr.decode(errors='replace') if isinstance(stderr, bytes) else stderr
        code = None
    (folder / 'stdout.txt').write_text(stdout)
    (folder / 'stderr.txt').write_text(stderr)
    record = {'argv': argv, 'cwd': str(cwd), 'exit_code': code, 'elapsed_seconds': time.monotonic() - started,
              'diagnostics': diagnostics(stdout)}
    write_json(folder / 'receipt.json', record)
    return record


def project(root, name, manifest_lints=False):
    root.mkdir(parents=True)
    (root / 'src').mkdir()
    (root / 'Cargo.toml').write_text(MANIFEST + (LINTS if manifest_lints else ''))
    (root / 'src/lib.rs').write_text('//! Offline lint experiment.\n' + CASES[name][2])
    if name == 'generated_scoped':
        (root / 'src/generated.rs').write_text('pub fn generated_value() -> u8 { 42 }\n')
    fmt = subprocess.run(['cargo', 'fmt', '--all'], cwd=root, capture_output=True, text=True, timeout=30)
    if fmt.returncode:
        raise RuntimeError(fmt.stderr)
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    repo, evidence = args.repo.resolve(), args.evidence.resolve()
    if evidence.is_relative_to(repo) or repo.is_relative_to(evidence):
        parser.error('Evidence and repository trees must be separate.')
    evidence.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(repo))
    from wbc.core import operate, load_policy, runtime_identity
    from wbc.review_protocol import material
    runtime_before = runtime_identity()
    plan = {'scope': 'Rust TYPE-02 and DOC-01; offline native tools; unchanged WBC; no model calls',
            'hypotheses': ['Existing lints detect missing public docs and unchecked narrowing.',
                           'Blanket enabling must preserve valid baseline exceptions to qualify as a default.',
                           'Cargo manifest settings may avoid any new WBC configuration.',
                           'Cargo JSON plus existing reviewer material may avoid a new evidence pipeline.'],
            'cases': {name: {'oracle': v[0], 'basis': v[1], 'source': v[2]} for name, v in CASES.items()},
            'profiles': {'current': ['-D', 'warnings'], 'selected': ['-D', 'warnings', '-W', 'clippy::cast_possible_truncation', '-W', 'missing_docs']},
            'bounds': {'direct_clippy_calls': 30, 'wbc_check_calls': 5, 'model_calls': 0, 'command_timeout_seconds': 90},
            'runtime_before': runtime_before,
            'decision': 'Reject a blanket default if valid unannotated baseline code fails; prefer existing settings and minimal diagnostic attribution.'}
    write_json(evidence / 'plan.json', plan)
    write_json(evidence / 'tool_versions.json', {name: subprocess.check_output(argv, text=True).strip() for name, argv in
        [('cargo', ['cargo', '--version']), ('rustc', ['rustc', '--version']), ('clippy', ['cargo', 'clippy', '--version'])]})
    (evidence / 'experiment.py').write_bytes(Path(__file__).read_bytes())
    results = []
    for name in CASES:
        root = project(evidence / 'projects' / name, name)
        for profile, flags in plan['profiles'].items():
            env = {**os.environ, 'CARGO_TARGET_DIR': str(evidence / 'targets' / name / profile), 'CARGO_TERM_COLOR': 'never'}
            argv = ['cargo', 'clippy', '--workspace', '--all-targets', '--offline', '--message-format=json', '--', *flags]
            row = run(argv, root, evidence / 'direct' / name / profile, env)
            results.append({'case': name, 'profile': profile, **row})
        print(name, [(r['profile'], r['exit_code'], sorted({d['code'] or '<none>' for d in r['diagnostics']})) for r in results[-2:]], flush=True)
    for profile, flags in plan['profiles'].items():
        root = evidence / 'projects/feature_scoped'
        env = {**os.environ, 'CARGO_TARGET_DIR': str(evidence / 'targets/feature_enabled' / profile), 'CARGO_TERM_COLOR': 'never'}
        row = run(['cargo', 'clippy', '--workspace', '--all-targets', '--offline', '--features', 'extra', '--message-format=json', '--', *flags], root, evidence / 'direct/feature_enabled' / profile, env)
        results.append({'case': 'feature_enabled', 'profile': profile, **row})
    write_json(evidence / 'direct_results.json', results)
    write_json(evidence / 'attribution_results.json', attribution_probe(results))
    wbc_results = []
    for name, enable, phase in [('missing_public_docs', False, 'early'), ('missing_public_docs', True, 'early'),
                                ('intentional_low_byte', True, 'early'), ('checked_conversion', True, 'full'),
                                ('incorrect_docs', True, 'full')]:
        label = name + ('-configured' if enable else '-default')
        root = project(evidence / 'wbc-projects' / label, name, enable)
        before = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
        result = operate('check', root, 'rust', phase=phase, state=evidence / 'wbc-state')
        write_json(evidence / 'wbc-results' / (label + '.json'), result)
        after = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
        assert before == after, 'WBC changed the candidate'
        row = {'case': label, 'exit_code': result['exit_code'], 'full_policy_exit': result['full_policy_acceptance']['exit_code'],
               'checks': [{'id': c['id'], 'status': c['status'], 'rule_ids': c['rule_ids']} for c in result['checks']],
               'findings': result['findings'], 'candidate_unchanged': True}
        if phase == 'full' and result['exit_code'] == 0:
            policy, pack = load_policy(root, 'rust')
            request = material(result, policy, pack, 'offline-material-probe', 2 * 1024 * 1024)
            write_json(evidence / 'material' / (label + '.json'), request)
            row['material'] = {'rules': len(request['obligations']), 'checks': len(request['checks']),
                               'evidence_files': len(request['evidence_files']), 'bytes': len(json.dumps(request).encode())}
            assert len(request['obligations']) == 21 and request['checks'] == result['checks'] and request['evidence_files']
        wbc_results.append(row)
        print('wbc', label, row['exit_code'], row.get('material'), flush=True)
    runtime_after = runtime_identity()
    assert runtime_before == runtime_after, 'WBC runtime changed during experiment'
    summary = {'direct_runs': len(results), 'wbc_runs': wbc_results, 'runtime_unchanged': True, 'model_calls': 0,
               'timed_out': [r['case'] for r in results if r['exit_code'] is None],
               'matrix': [{'case': r['case'], 'profile': r['profile'], 'exit_code': r['exit_code'],
                           'codes': sorted({d['code'] or '<none>' for d in r['diagnostics']})} for r in results]}
    write_json(evidence / 'summary.json', summary)
    print('Evidence:', evidence, flush=True)
    return int(bool(summary['timed_out']))


if __name__ == '__main__':
    raise SystemExit(main())
