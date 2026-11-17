"""Reproduce two review findings with native tools. No model calls."""
import argparse
import os
from pathlib import Path
import subprocess

from real_case_assessment import GO_FIX, RUST_FIX, GO_TEST, RUST_TEST, snapshot, save, fingerprint
from wbc.common import run, file_hash

REPEAT = '''use uuid::{ContextV7, Timestamp, Uuid};
#[test]
fn repeated_clock_samples_increase() {
    let context = ContextV7::new();
    let mut previous = Uuid::new_v7(Timestamp::from_unix(&context, 100, 0));
    for _ in 0..4 {
        let current = Uuid::new_v7(Timestamp::from_unix(&context, 100, 0));
        assert!(previous < current, "identical clock samples must still increase");
        previous = current;
    }
}
'''
ISOLATION = '''package uuid
import "testing"
func TestAssessmentRestoresNodeLabel(t *testing.T) {
    old := ifname
    ifname = "assessment-original"
    t.Cleanup(func(){ ifname = old })
    t.Run("encoder", TestWBCV6ReferenceEncode)
    if ifname != "assessment-original" { t.Fatalf("node label leaked: %q", ifname) }
}
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--go-source', required=True, type=Path)
    parser.add_argument('--rust-source', required=True, type=Path)
    parser.add_argument('--rust-lock', required=True, type=Path)
    parser.add_argument('--evidence', required=True, type=Path)
    args = parser.parse_args()
    root = args.evidence.resolve()
    repo = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(repo):
        parser.error('Use a new evidence directory outside WBC.')
    lock = args.rust_lock.read_bytes()
    root.mkdir(parents=True)
    expected = {'reference-mutant': 0, 'repeat-current': 0, 'repeat-mutant': 101,
                'isolation-original': 1, 'isolation-restored': 0}
    save(root/'plan.json', {'expected_exits': expected, 'model_calls': 0,
                           'go_fix': GO_FIX, 'rust_fix': RUST_FIX,
                           'rust_lock_sha256': file_hash(args.rust_lock),
                           'runner_sha256': file_hash(__file__),
                           'helper_sha256': file_hash(Path(__file__).with_name('real_case_assessment.py')),
                           'limits': ['Authored counterexample and test-isolation probe.',
                                      'Not historical bug frequency or model accuracy.']})
    rows = {}
    for label in expected:
        rust = not label.startswith('isolation')
        work = root/'projects'/label
        snapshot(args.rust_source if rust else args.go_source, RUST_FIX if rust else GO_FIX, work)
        env = {**os.environ, 'GOWORK': 'off', 'GOTOOLCHAIN': 'local', 'GOPROXY': 'off',
               'CARGO_TARGET_DIR': str(root/'cargo-targets'/label)}
        if rust:
            (work/'Cargo.lock').write_bytes(lock)
            if label.endswith('mutant'):
                path = work/'src/timestamp.rs'
                text = path.read_text()
                old = 'counter = self.counter.get().increment(&self.precision, &timestamp);'
                if text.count(old) != 1:
                    raise ValueError('Pinned counter source does not match.')
                new = '''counter = if seconds == self.timestamp.get().seconds
                    && subsec_nanos == self.timestamp.get().subsec_nanos
                    && self.counter.get().value > 0 {
                    let mut prior = self.counter.get(); prior.value -= 1; prior
                } else { self.counter.get().increment(&self.precision, &timestamp) };'''
                path.write_text(text.replace(old, new))
            (work/'tests/assessment.rs').write_text(RUST_TEST if label.startswith('reference') else REPEAT)
            argv = ['cargo', 'test', '--offline', '--locked', '--features', 'v7', '--test', 'assessment']
        else:
            tests = GO_TEST
            if label.endswith('restored'):
                tests = tests.replace('oldNow, oldLast, oldSeq, oldNode := timeNow, lasttime, clockSeq, nodeID',
                                      'oldNow, oldLast, oldSeq, oldNode, oldName := timeNow, lasttime, clockSeq, nodeID, ifname')
                tests = tests.replace('timeNow, lasttime, clockSeq, nodeID = oldNow, oldLast, oldSeq, oldNode',
                                      'timeNow, lasttime, clockSeq, nodeID, ifname = oldNow, oldLast, oldSeq, oldNode, oldName')
            (work/'assessment_test.go').write_text(tests)
            (work/'isolation_test.go').write_text(ISOLATION)
            subprocess.run(['gofmt', '-w', str(work/'assessment_test.go'), str(work/'isolation_test.go')], check=True, timeout=30)
            argv = ['go', 'test', '-count=1', '-run', '^TestAssessmentRestoresNodeLabel$', './...']
        save(root/'inputs'/f'{label}.json', fingerprint(work))
        receipt = run(argv, work, env, root/'runs'/label, 180, capture_interrupt=True)
        output = Path(receipt['stdout']).read_text()
        marker = 'test result: FAILED' if rust else 'node label leaked'
        matched = receipt['exit_code'] == expected[label] and (expected[label] == 0 or marker in output)
        rows[label] = {'receipt': receipt, 'matches_expected': matched}
        save(root/'results.json', rows)
        print(label, 'exit', receipt['exit_code'], 'matches', matched, flush=True)
    passed = all(r['matches_expected'] for r in rows.values())
    save(root/'summary.json', {'all_expected': passed, 'runs': len(rows), 'model_calls': 0})
    save(root/'manifest.json', fingerprint(root))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
