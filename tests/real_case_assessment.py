"""Opt-in historical defect controls. No model calls or product runtime changes."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wbc.common import run

GO_FIX = '53dda83ebe99c23d0e66c2472abdbf178097c3b8'
RUST_FIX = '4639d67b0f117a94cf0add01e4c68e674691b49c'
GO_TEST = '''package uuid

import (
    "testing"
    "time"
)

func TestWBCV6ReferenceDecode(t *testing.T) {
    // RFC 9562 Appendix A.5 supplies an independent encoded value and time.
    u := MustParse("1ec9414c-232a-6b00-b3c8-9f6bdeced846")
    if got := u.Time(); got != Time(138648505420000000) {
        t.Fatalf("reference timestamp = %d, want 138648505420000000", got)
    }
}

func TestWBCV6ReferenceEncode(t *testing.T) {
    oldNow, oldLast, oldSeq, oldNode := timeNow, lasttime, clockSeq, nodeID
    t.Cleanup(func() { timeNow, lasttime, clockSeq, nodeID = oldNow, oldLast, oldSeq, oldNode })
    timeNow = func() time.Time { return time.Unix(1645557742, 0) }
    lasttime = 0
    SetClockSequence(0x33c8)
    SetNodeID([]byte{0x9f, 0x6b, 0xde, 0xce, 0xd8, 0x46})
    u, err := NewV6()
    if err != nil { t.Fatal(err) }
    if got := u.String(); got != "1ec9414c-232a-6b00-b3c8-9f6bdeced846" {
        t.Fatalf("reference encoding = %s", got)
    }
}
'''
RUST_TEST = '''use uuid::{ContextV7, Timestamp, Uuid};

#[test]
fn wbc_order_after_earlier_second() {
    // Exercise the public monotonicity guarantee with an out-of-order clock.
    let context = ContextV7::new();
    let a = Uuid::new_v7(Timestamp::from_unix(&context, 100, 0));
    let b = Uuid::new_v7(Timestamp::from_unix(&context, 99, 2_000_000));
    let c = Uuid::new_v7(Timestamp::from_unix(&context, 100, 1_000_000));
    assert!(a < b, "first transition must increase");
    assert!(b < c, "return from earlier second must increase");
}
'''


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


def git(source, *args):
    return subprocess.check_output(['git', '-C', str(source), *args], timeout=60)


def snapshot(source, revision, target):
    target.mkdir(parents=True)
    data = git(source, 'archive', revision)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(target, filter='data')


def fingerprint(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file() and not {'target', 'cargo-targets'}.intersection(p.parts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--go-source', required=True, type=Path)
    parser.add_argument('--rust-source', required=True, type=Path)
    parser.add_argument('--evidence', required=True, type=Path)
    args = parser.parse_args()
    root = args.evidence.resolve()
    repo = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(repo):
        parser.error('Use a new evidence directory outside the WBC checkout.')
    root.mkdir(parents=True)
    sources = {'go': args.go_source.resolve(), 'rust': args.rust_source.resolve()}
    fixes = {'go': GO_FIX, 'rust': RUST_FIX}
    revisions = {lang: {'fixed': fix, 'before': git(sources[lang], 'rev-parse', fix+'^').decode().strip()}
                 for lang, fix in fixes.items()}
    save(root/'plan.json', {
        'scope': 'Existing TEST-01/02 assessment; no new rule or skill.',
        'model_calls': 0, 'deadline_seconds': 180,
        'build_isolation': 'Each source snapshot has a distinct Cargo target directory.',
        'revisions': revisions,
        'hypotheses': ['Historical tests pass before the fix.',
                       'Independent behavior checks fail before and pass after the fix.',
                       'A stale test selector can return success without running its intended tests.'],
        'limits': ['Historical test authorship is not established as AI-generated.',
                   'No blinded review or intervention-effect measurement.',
                   'Rust runs library tests with v7, not every feature or platform.',
                   'Rust dependency setup may access crates.io; retain the resulting lock file.'],
        'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'references': ['https://github.com/google/uuid/pull/161',
                       'https://www.rfc-editor.org/rfc/rfc9562.html#appendix-A.5',
                       'https://github.com/uuid-rs/uuid/pull/915']})
    env = {**os.environ, 'GOWORK': 'off', 'GOTOOLCHAIN': 'local', 'GOPROXY': 'off',
           'CARGO_TARGET_DIR': str(root/'cargo-targets')}
    rows = {}

    def execute(label, argv, work, expected, assertion=None):
        folder = root/'runs'/label
        save(root/'inputs'/f'{label}.json', fingerprint(work))
        scoped_env = {**env, 'CARGO_TARGET_DIR': str(root/'cargo-targets'/work.name)}
        receipt = run(argv, work, scoped_env, folder, 180, capture_interrupt=True)
        output = Path(receipt['stdout']).read_text()
        ok = receipt['exit_code'] == expected
        if assertion:
            ok = ok and assertion in output
        row = {'receipt': receipt, 'expected_exit': expected, 'assertion_marker': assertion,
               'matches_expected': ok}
        rows[label] = row
        save(root/'results.json', rows)
        print(label, 'exit', receipt['exit_code'], 'matches', ok, flush=True)
        return output

    for lang in ('go', 'rust'):
        for version, revision in revisions[lang].items():
            snapshot(sources[lang], revision, root/'projects'/f'{lang}-{version}')
    for version in ('before', 'fixed'):
        work = root/'projects'/f'go-{version}'
        execute(f'go-{version}-historical', ['go', 'test', '-count=1', './...'], work, 0)
        (work/'wbc_reference_test.go').write_text(GO_TEST)
        subprocess.run(['gofmt', '-w', str(work/'wbc_reference_test.go')], check=True, timeout=30)
        execute(f'go-{version}-reference', ['go', 'test', '-count=1', '-run', '^TestWBCV6Reference', './...'],
                work, 1 if version == 'before' else 0, '--- FAIL:' if version == 'before' else None)
    for missing_file in ('time.go', 'version6.go'):
        work = root/'projects'/('go-partial-'+missing_file)
        shutil.copytree(root/'projects/go-fixed', work)
        (work/missing_file).write_bytes(git(sources['go'], 'show', revisions['go']['before']+':'+missing_file))
        execute('go-partial-'+missing_file, ['go', 'test', '-count=1', '-run', '^TestWBCV6Reference', './...'],
                work, 1, '--- FAIL:')

    work = root/'projects/go-fixed'
    selector = '^TestWBCV6Reference'
    expected = {'TestWBCV6ReferenceDecode', 'TestWBCV6ReferenceEncode'}
    guide = {'command': ['go', 'test', '-count=1', '-json', '-run', selector, './...'],
             'expected_tests': sorted(expected), 'basis': 'RFC 9562 Appendix A.5',
             'maintenance': 'When selectors or contracts change, rerun and check exact test completion.'}
    save(root/'verification-recipe.json', guide)
    for state in ('current', 'stale', 'maintained'):
        if state == 'stale':
            path = work/'wbc_reference_test.go'
            path.write_text(path.read_text().replace('TestWBCV6Reference', 'TestV6Contract'))
        if state == 'maintained':
            guide['command'][5] = '^TestV6Contract'
            guide['expected_tests'] = sorted(x.replace('WBCV6Reference', 'V6Contract') for x in expected)
            save(root/'verification-recipe-maintained.json', guide)
        output = execute('guide-'+state, guide['command'], work, 0)
        events = [json.loads(line) for line in output.splitlines() if line.strip()]
        passed = {event['Test'] for event in events if event.get('Action') == 'pass' and 'Test' in event}
        guarded = rows['guide-'+state]['matches_expected'] and set(guide['expected_tests']) <= passed
        save(root/f'guide-{state}.json', {'passed_tests': sorted(passed), 'expected_tests': guide['expected_tests'],
                                         'guarded_pass': guarded, 'expected_guarded_pass': state != 'stale'})
        assert guarded == (state != 'stale'), 'Unexpected guide guard result'

    for version in ('before', 'fixed'):
        work = root/'projects'/f'rust-{version}'
        if version == 'fixed' and (root/'projects/rust-before/Cargo.lock').exists():
            shutil.copyfile(root/'projects/rust-before/Cargo.lock', work/'Cargo.lock')
        execute(f'rust-{version}-historical', ['cargo', 'test', '--lib', '--features', 'v7'], work, 0)
        (work/'tests/wbc_order.rs').write_text(RUST_TEST)
        execute(f'rust-{version}-reference', ['cargo', 'test', '--locked', '--features', 'v7', '--test', 'wbc_order'],
                work, 101 if version == 'before' else 0, 'test result: FAILED' if version == 'before' else None)
    save(root/'summary.json', {'runs': len(rows), 'all_expected': all(r['matches_expected'] for r in rows.values()),
                              'model_calls': 0, 'results': rows})
    save(root/'manifest.json', fingerprint(root))
    return 0 if all(r['matches_expected'] for r in rows.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
