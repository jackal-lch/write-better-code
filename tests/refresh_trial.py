"""Rehearse old-to-new installed integration refresh outside the product tree."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old-cli', type=Path, required=True)
    parser.add_argument('--new-cli', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    base = args.evidence.resolve()
    repository = Path(__file__).resolve().parents[1]
    if base.is_relative_to(repository):
        parser.error('Evidence must be outside the repository')
    base.mkdir(parents=True, exist_ok=False)
    rows = []
    for language in ('go', 'rust'):
        root = base / language
        root.mkdir()
        state = base / (language + '-state')
        if language == 'go':
            (root / 'go.mod').write_text('module example.test/refresh\n\ngo 1.22\n')
            (root / 'value.go').write_text('package refresh\n\nfunc Value() int { return 7 }\n')
        else:
            (root / 'Cargo.toml').write_text('[package]\nname="refresh"\nversion="0.1.0"\nedition="2021"\n')
            (root / 'src').mkdir()
            (root / 'src/lib.rs').write_text('pub fn value() -> u32 {\n    7\n}\n')
        policy = root / '.wbc.json'
        policy.write_text(json.dumps({'schema_version': 1, 'language': language, 'facts': {'workload': 'Trial declaration'}}) + '\n')

        def call(cli, operation, label, expected=0, extra=()):
            command = [str(cli.resolve()), operation, '--project', str(root), '--language', language,
                       '--state', str(state), '--json', *extra]
            result = subprocess.run(command, capture_output=True, text=True, timeout=120)
            (base / (language + '-' + label + '.json')).write_text(result.stdout)
            (base / (language + '-' + label + '.stderr')).write_text(result.stderr)
            assert result.returncode == expected, (label, result.returncode, result.stdout, result.stderr)
            return json.loads(result.stdout)

        old = call(args.old_cli, 'install', 'old-install', extra=('--host', 'codex'))
        location = Path(old['installation']['ownership_record']).parent
        usage = location / 'usage-preservation-marker.txt'
        usage.write_text('Retain existing evidence and usage; no allowance reset.\n')
        host_config = root / '.codex/config.toml'
        host_config.write_text('# Preserve unrelated native configuration. No trust granted.\n')
        protected = {p: p.read_bytes() for p in (policy, usage, host_config)}
        skill = root / '.agents/skills/wbc/SKILL.md'
        hooks = root / '.codex/hooks.json'
        original = {p: p.read_bytes() for p in (skill, hooks)}
        doctor = call(args.new_cli, 'doctor', 'update-required', expected=2)
        assert doctor['agent_skill']['sync_status'] == 'update_available'
        assert doctor['host']['sync_status'] == 'update_available'
        assert original == {p: p.read_bytes() for p in original}
        result = call(args.new_cli, 'install', 'refresh')
        assert result['agent_skill']['sync_status'] == result['host']['sync_status'] == 'updated'
        assert protected == {p: p.read_bytes() for p in protected}
        identities = (skill.stat().st_ino, hooks.stat().st_ino)
        repeated = call(args.new_cli, 'install', 'repeat')
        assert repeated['agent_skill']['sync_status'] == repeated['host']['sync_status'] == 'current'
        assert identities == (skill.stat().st_ino, hooks.stat().st_ino)
        call(args.new_cli, 'doctor', 'current')
        checks = call(args.new_cli, 'check', 'full-check')
        assert checks['full_policy_acceptance']['exit_code'] == 2
        rows.append({'language': language, 'refreshed': True, 'repeat_kept_identity': True,
                     'protected_files_unchanged': True, 'real_checks': [c['id'] for c in checks['checks']],
                     'skill_sha256': hashlib.sha256(skill.read_bytes()).hexdigest(),
                     'hooks_sha256': hashlib.sha256(hooks.read_bytes()).hexdigest()})
        call(args.new_cli, 'uninstall', 'remove')
        assert not skill.exists() and not hooks.exists()
        assert protected == {p: p.read_bytes() for p in protected}
    report = {'results': rows, 'paid_calls': 0, 'native_host_trials': False,
              'old_cli': str(args.old_cli.resolve()), 'new_cli': str(args.new_cli.resolve())}
    (base / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
