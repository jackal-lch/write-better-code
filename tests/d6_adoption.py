"""Rehearse opt-in adoption with an installed wheel. No paid calls or real adoption."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke', required=True, type=Path)
    parser.add_argument('--evidence', required=True, type=Path)
    parser.add_argument('--go-baseline', required=True, type=Path)
    parser.add_argument('--rust-baseline', required=True, type=Path)
    args = parser.parse_args()
    repository = Path(__file__).resolve().parents[1]
    root = args.evidence.resolve()
    assert not root.is_relative_to(repository)
    root.mkdir(parents=True, exist_ok=False)
    smoke = args.smoke.resolve()
    summary = json.loads((smoke / 'summary.json').read_text())
    assert digest(Path(summary['wheel']).read_bytes()) == summary['sha256']
    python = smoke / 'venv/bin/python'
    cli = smoke / 'venv/bin/wbc'
    env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
    results = {}
    for language, count in (('go', 30), ('rust', 21)):
        project = root / language
        project.mkdir()
        (project / 'README.md').write_text('Contract: Value returns 42. No network, concurrency, or external inputs.\n')
        legacy = project / ('.wbg.json' if language == 'go' else '.wbr.json')
        legacy.write_text(json.dumps({'rehearsal': True, 'integration': 'explicit CLI; no active hook'}))
        unrelated = project / 'owner-notes.txt'
        unrelated.write_text('Preserve owner configuration.\n')
        preserved = {str(p): digest(p.read_bytes()) for p in (legacy, unrelated)}
        if language == 'go':
            (project / 'go.mod').write_text('module example.test/adoption\n\ngo 1.22\n')
            source = project / 'value.go'
            source.write_text('package adoption\n\n// Value returns the contract value.\nfunc Value() int { return 42 }\n')
            (project / 'value_test.go').write_text('package adoption\n\nimport "testing"\n\nfunc TestValue(t *testing.T) {\n\tif Value() != 42 {\n\t\tt.Fatal("contract")\n\t}\n}\n')
        else:
            (project / 'src').mkdir()
            (project / 'Cargo.toml').write_text('[package]\nname = "adoption"\nversion = "0.1.0"\nedition = "2021"\n')
            source = project / 'src/lib.rs'
            source.write_text('/// Returns the contract value.\npub fn value() -> u32 {\n    42\n}\n\n#[test]\nfn contract() {\n    assert_eq!(value(), 42);\n}\n')
        policy = {'schema_version': 1, 'language': language, 'contracts': ['README.md'],
                  'inputs': ['owner-notes.txt'], 'facts': {'async_execution': False}}
        config = project / '.wbc.json'
        config.write_text(json.dumps(policy, indent=2) + '\n')
        original_config = config.read_bytes()
        arguments = ['--project', str(project), '--language', language,
                     '--state', str(root / 'state'), '--json']
        history = []
        def run(operation, expected=0, extra=(), protocol=False):
            prefix = [str(cli)]
            call_env = dict(env)
            if protocol:
                # Synthetic transport only. No real native trust or model claim.
                call_env['PATH'] = str(smoke / 'protocol-bin') + os.pathsep + env['PATH']
                prefix = [str(python), '-I', '-c', 'from wbc import reviewer; reviewer.require_trust=lambda *a: None; from wbc.cli import main; raise SystemExit(main())']
            argv = prefix + [operation, *arguments, *extra]
            completed = subprocess.run(argv, cwd=root, env=call_env, capture_output=True, text=True)
            label = f'{len(history):02d}-{operation}'
            (project.parent / f'{language}-{label}.json').write_text(completed.stdout)
            (project.parent / f'{language}-{label}.stderr').write_text(completed.stderr)
            assert completed.returncode == expected, (argv, completed.returncode, completed.stderr, completed.stdout)
            value = json.loads(completed.stdout)
            history.append({'argv': argv, 'exit_code': completed.returncode, 'result': f'{language}-{label}.json',
                            'sha256': digest(completed.stdout.encode()), 'protocol_fixture': protocol})
            return value
        before = run('prepare')
        old_path = getattr(args, language + '_baseline').resolve()
        old_bytes = old_path.read_bytes()
        pack = json.loads(old_bytes)
        assert old_bytes == (repository / f'wbc/providers/{language}/baseline.json').read_bytes()
        assert len(before['obligations']) == count
        # Complete original definitions survive resolution. No exception is dropped.
        for rule, resolved in zip(pack['rules'], before['obligations']):
            assert all(resolved[k] == v for k, v in rule.items())
            assert resolved['exception'] is None
        run('install')
        assert config.read_bytes() == original_config
        run('doctor')
        after = run('prepare')
        for field in ('obligations', 'facts', 'contracts', 'declared_inputs'):
            assert before[field] == after[field], field
        assert before['binding']['tools'] == after['binding']['tools']
        run('check', extra=('--phase', 'early'))
        full = run('check', extra=('--phase', 'full'))
        assert all(c['status'] == 'pass' for c in full['checks'])
        run('review', 2)  # Missing review policy is an honest incomplete result.
        assert run('status')['full_policy_acceptance']['exit_code'] == 2
        policy['review'] = {'model': 'protocol-fixture', 'max_calls': 1, 'token_budget': 1000,
                            'reservation_tokens': 1000, 'timeout_seconds': 10,
                            'deadline_seconds': 120, 'request_bytes': 524288}
        config.write_text(json.dumps(policy, indent=2) + '\n')
        reviewed = run('review', protocol=True)
        assert reviewed['report_valid'] and len(reviewed['semantic_assessments']) == count
        good_source = source.read_text()
        source.write_text(good_source.replace('return 42', 'return 41') if language == 'go'
                          else good_source.replace('    42', '    41'))
        stale = run('status', 2)
        assert not stale['findings']
        failed = run('check', 1, extra=('--phase', 'full'))
        assert failed['findings']
        # The implementation agent applies the contract repair, not WBC runtime.
        source.write_text(good_source)
        repaired = run('check', extra=('--phase', 'full'))
        assert all(c['status'] == 'pass' for c in repaired['checks'])
        assert run('status')['full_policy_acceptance']['exit_code'] == 2
        run('uninstall')  # Pre-existing policy stays, including owner edits.
        assert config.exists()
        assert all(digest(Path(p).read_bytes()) == h for p, h in preserved.items())
        results[language] = {'kind': 'adoption_rehearsal', 'real_project_opt_in': False,
            'legacy_baseline': str(old_path), 'legacy_baseline_sha256': digest(old_bytes),
            'baseline_rules': count, 'complete_definitions_equal': True, 'scoped_exceptions': [],
            'facts': policy['facts'], 'contracts': {'README.md': digest((project / 'README.md').read_bytes())},
            'inputs': {'owner-notes.txt': preserved[str(unrelated)]},
            'build_selection': full['language_scope'], 'tools': full['binding']['tools'],
            'unresolved_differences': ['Legacy integration is represented by inert fixture metadata, not an executed legacy engine.',
                'WBC explicit semantic cadence differs from legacy workflows; no scheduling equivalence claimed.',
                'Synthetic review validates transport only. Fresh semantic acceptance remains incomplete after repair.'],
            'repair': 'Agent restored the declared value after real test/race or test failure.',
            'preserved_files': preserved, 'history': history, 'paid_calls': 0}
    record = {'wheel_sha256': summary['sha256'], 'runner_sha256': digest(Path(__file__).read_bytes()), 'results': results}
    (root / 'adoption.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'evidence': str(root / 'adoption.json'), 'languages': list(results), 'paid_calls': 0}))


if __name__ == '__main__':
    main()
