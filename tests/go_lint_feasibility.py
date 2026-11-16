"""Offline Go vet output experiment. Does not edit WBC or call a model."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

CASES = {
    'lostcancel_bad': ('violation', 'A created context loses its cancellation owner.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) { ctx, _ := context.WithCancel(parent); _ = ctx }\n'}),
    'lostcancel_defer': ('allowed', 'The creator defers cancellation.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) { ctx, cancel := context.WithCancel(parent); defer cancel(); _ = ctx }\n'}),
    'lostcancel_transfer': ('allowed', 'The returned cancel function transfers ownership to the caller.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) (context.Context, context.CancelFunc) { return context.WithCancel(parent) }\n'}),
    'copylocks_used': ('violation', 'A used mutex is copied after unlocking.', {'case.go': 'package probe\nimport "sync"\nfunc Copy() sync.Mutex { var mu sync.Mutex; mu.Lock(); mu.Unlock(); return mu }\n'}),
    'copylocks_pointer': ('allowed', 'A pointer preserves the mutex identity.', {'case.go': 'package probe\nimport "sync"\nfunc Lock(mu *sync.Mutex) { mu.Lock(); defer mu.Unlock() }\n'}),
    'copylocks_fresh': ('allowed', 'An unused zero mutex is copied before its first use.', {'case.go': 'package probe\nimport "sync"\nfunc Fresh() sync.Mutex { var mu sync.Mutex; return mu }\n'}),
    'errorsas_bad': ('violation', 'The target is neither an error type nor an interface.', {'case.go': 'package probe\nimport "errors"\nfunc Match(err error) bool { var target int; return errors.As(err, &target) }\n'}),
    'errorsas_good': ('allowed', 'The target points to a value that implements error.', {'case.go': 'package probe\nimport ("errors"; "os")\nfunc Match(err error) bool { var target *os.PathError; return errors.As(err, &target) }\n'}),
    'unrelated_printf': ('violation', 'An unrelated format diagnostic must remain visible.', {'case.go': 'package probe\nimport "fmt"\nfunc Print() { fmt.Printf("%d", "text") }\n'}),
    'compiler_error': ('compile_failure', 'An unresolved symbol is not an analyzer-specific rule finding.', {'case.go': 'package probe\nfunc Value() int { return notDefined }\n'}),
    'missing_dependency': ('unknown', 'A missing module is setup evidence, not a source-rule verdict.', {'case.go': 'package probe\nimport _ "example.invalid/unavailable"\n'}),
    'tag_scope': ('violation_when_enabled', 'The invalid errors.As target is only in the extra build scope.', {'case.go': 'package probe\nfunc Value() int { return 42 }\n', 'extra.go': '//go:build extra\n\npackage probe\nimport "errors"\nfunc Match(err error) bool { var target int; return errors.As(err, &target) }\n'}),
    'multiple_packages': ('violation', 'Two packages produce different analyzer IDs.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) { ctx, _ := context.WithCancel(parent); _ = ctx }\n', 'child/child.go': 'package child\nimport "errors"\nfunc Match(err error) bool { var target int; return errors.As(err, &target) }\n'}),
    'test_file': ('violation', 'A test file contains a used-lock copy.', {'case.go': 'package probe\nfunc Value() int { return 42 }\n', 'case_test.go': 'package probe\nimport "sync"\nfunc copyUsed() sync.Mutex { var mu sync.Mutex; mu.Lock(); mu.Unlock(); return mu }\n'}),
    'mixed_compiler': ('mixed', 'Retain analyzer findings when another package fails compilation.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) { ctx, _ := context.WithCancel(parent); _ = ctx }\n', 'child/child.go': 'package child\nfunc Value() int { return notDefined }\n'}),
    'mixed_setup': ('unknown', 'Missing dependency scope must not become a pass.', {'case.go': 'package probe\nimport "context"\nfunc Work(parent context.Context) { ctx, _ := context.WithCancel(parent); _ = ctx }\n', 'child/child.go': 'package child\nimport _ "example.invalid/unavailable"\n'}),
}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


def run(argv, cwd, folder, env):
    folder.mkdir(parents=True)
    start = time.monotonic()
    try:
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, timeout=60)
        stdout, stderr, code = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, code = error.stdout or b'', error.stderr or b'', None
    (folder/'stdout.txt').write_bytes(stdout)
    (folder/'stderr.txt').write_bytes(stderr)
    row = {'argv': argv, 'cwd': str(cwd), 'exit_code': code, 'elapsed_seconds': time.monotonic()-start,
           'stdout': str(folder/'stdout.txt'), 'stderr': str(folder/'stderr.txt')}
    save(folder/'receipt.json', row)
    return row


def make_project(root, case):
    root.mkdir(parents=True)
    (root/'go.mod').write_text('module example.test/probe\n\ngo 1.22\n')
    for name, text in CASES[case][2].items():
        path=root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    subprocess.run(['gofmt', '-w', *[str(root/n) for n in CASES[case][2]]], check=True, capture_output=True, timeout=30)
    return root


def fingerprint(root):
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}


RULES = {'lostcancel': ['CTX-01'], 'copylocks': ['CONC-01'], 'errorsas': ['ERR-02']}


def parse(text):
    decoder = json.JSONDecoder()
    diagnostics = []
    documents = 0
    rest = text.strip()
    while rest:
        document, end = decoder.raw_decode(rest)
        if not isinstance(document, dict):
            raise ValueError('Expected an analyzer-result object')
        for package, analyzers in document.items():
            if not isinstance(package, str) or not isinstance(analyzers, dict):
                raise ValueError('Invalid package result')
            for code, rows in analyzers.items():
                if not isinstance(code, str) or not isinstance(rows, list):
                    raise ValueError('Unsupported analyzer result')
                for row in rows:
                    if (not isinstance(row, dict) or not isinstance(row.get('posn'), str)
                            or not isinstance(row.get('message'), str)):
                        raise ValueError('Incomplete analyzer diagnostic')
                    diagnostics.append({'code': code, 'level': 'error', 'message': row['message'],
                                        'locations': [row['posn']], 'rule_ids': RULES.get(code, [])})
        documents += 1
        rest = rest[end:].strip()
    if not documents:
        raise ValueError('No complete analyzer-result document')
    return diagnostics


def observation(text, exit_code):
    # Parse available diagnostics even when another package makes the command fail.
    try:
        diagnostics = parse(text) if text.strip() or exit_code == 0 else []
    except ValueError as error:
        return {'status': 'unknown', 'diagnostics': [], 'reason': str(error),
                'requires_nonzero_fallback': exit_code != 0}
    if exit_code != 0:
        return {'status': 'nonzero_fallback', 'diagnostics': diagnostics}
    return {'status': 'violation' if diagnostics else 'pass', 'diagnostics': diagnostics}


def evaluate(root, repo):
    sys.path.insert(0, str(repo))
    from wbc.core import add_findings, read_pack
    rows = json.loads((root/'direct_results.json').read_text())
    if (root/'followup-results.json').exists():
        rows += json.loads((root/'followup-results.json').read_text())
    output = []
    for row in rows:
        if row['profile'] != 'json':
            continue
        text = Path(row['stdout']).read_text()
        value = observation(text, row['exit_code'])
        output.append({'case': row['case'], 'exit_code': row['exit_code'], **value})
    lookup = {r['case']:r for r in output}
    expected = {'lostcancel_bad':'violation','copylocks_used':'violation','errorsas_bad':'violation',
                'lostcancel_defer':'pass','lostcancel_transfer':'pass','copylocks_pointer':'pass',
                'copylocks_fresh':'violation','errorsas_good':'pass','unrelated_printf':'violation',
                'compiler_error':'nonzero_fallback','missing_dependency':'nonzero_fallback',
                'tag_scope':'pass','tag_enabled':'violation','multiple_packages':'violation','test_file':'violation','mixed_compiler':'nonzero_fallback','mixed_setup':'nonzero_fallback'}
    assert {name: row['status'] for name,row in lookup.items()} == expected
    for name, code, rid in [('lostcancel_bad','lostcancel','CTX-01'),('copylocks_used','copylocks','CONC-01'),('errorsas_bad','errorsas','ERR-02')]:
        assert {d['code'] for d in lookup[name]['diagnostics']} == {code}
        assert all(d['rule_ids']==[rid] for d in lookup[name]['diagnostics'])
        source = json.loads((root/'wbc-results'/(name+'.json')).read_text())
        check = next(c for c in source['checks'] if c['id']=='vet')
        # The prototype changes an in-memory copy only. It neither saves WBC state nor calls review.
        check = {**copy.deepcopy(check), 'diagnostics': lookup[name]['diagnostics'], 'rule_ids': []}
        result = {'language':'go', 'checks':[check], 'findings':[], 'gaps':[]}
        add_findings(result,read_pack('go'))
        assert result['findings'] and all(f['rule_ids']==[rid] and f['diagnostic_code']==code for f in result['findings'])
    assert all(not d['rule_ids'] for d in lookup['unrelated_printf']['diagnostics'])
    assert {d['code'] for d in lookup['multiple_packages']['diagnostics']} == {'lostcancel','errorsas'}
    assert {d['code'] for d in lookup['mixed_compiler']['diagnostics']} == {'lostcancel'}
    assert not lookup['mixed_setup']['diagnostics']
    native = Path(next(r['stdout'] for r in rows if r['case']=='lostcancel_bad' and r['profile']=='json')).read_text()
    mutations = {'empty':'','truncated':native[:-8], 'trailing_garbage':native+'garbage',
                 'wrong_shape':'[]','analyzer_error':'{"p":{"lostcancel":{"error":"failed"}}}',
                 'missing_position':'{"p":{"lostcancel":[{"message":"missing position"}]}}',
                 'unknown_analyzer':'{"p":{"futurecheck":[{"posn":"case.go:1:1","message":"future finding"}]}}',
                 'empty_result':'{}','multiple_clean_documents':'{}\n{}'}
    synthetic = {name:observation(text,0) for name,text in mutations.items()}
    for name in ('empty','truncated','trailing_garbage','wrong_shape','analyzer_error','missing_position'):
        assert synthetic[name]['status']=='unknown'
    assert synthetic['unknown_analyzer']['status']=='violation' and not synthetic['unknown_analyzer']['diagnostics'][0]['rule_ids']
    assert synthetic['empty_result']['status']==synthetic['multiple_clean_documents']['status']=='pass'
    record={'native_results':output,'synthetic_stream_controls':synthetic,
            'core_projection':'Existing add_findings handled all three mapped diagnostic shapes without modification.',
            'limits':'Prototype only. Nonzero exits still need the existing classifier; package selection and other scope checks remain required.'}
    (root/'output-probe-results.json').write_text(json.dumps(record,indent=2)+'\n')
    print('17 native JSON results and 9 synthetic stream controls passed; unchanged core projected the three exact rule mappings.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args=parser.parse_args()
    repo, evidence=args.repo.resolve(), args.evidence.resolve()
    if evidence.is_relative_to(repo) or repo.is_relative_to(evidence):
        parser.error('Evidence and repository trees must be separate.')
    evidence.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(repo))
    from wbc.core import operate, runtime_identity, load_policy
    from wbc.review_protocol import material
    before=runtime_identity()
    profiles={'plain':[], 'json':['-json']}
    plan={'scope':'Go vet lostcancel, copylocks, errorsas attribution; no runtime edits, new analyzers, or model calls.',
          'hypotheses':['JSON provides exact analyzer IDs and source positions.', 'Do not assume JSON and plain modes share exit semantics.',
                        'Existing diagnostics/check/review paths may be sufficient; prefer no new abstraction.',
                        'Preserve legitimate cases, compiler failures, setup gaps, and build scope.'],
          'cases':{name:{'oracle':v[0], 'basis':v[1], 'files':v[2]} for name,v in CASES.items()},
          'profiles':profiles,'bounds':{'vet_calls':34,'wbc_check_calls':5,'model_calls':0,'direct_timeout_seconds':60},
          'runtime_before':before,
          'decision_gate':'Only recommend JSON mode if diagnostics, incomplete output, and tool exit can be distinguished safely without a second process or analyzer framework.'}
    save(evidence/'plan.json', plan)
    (evidence/'experiment.py').write_bytes(Path(__file__).read_bytes())
    env={**os.environ,'GOENV':'off','GOTOOLCHAIN':'local','GOWORK':'off','GOFLAGS':'','GOPROXY':'off','GOSUMDB':'off'}
    save(evidence/'tool_versions.json',{'go':subprocess.check_output(['go','version'],text=True).strip(),
        'python':sys.version,'environment':{k:env[k] for k in ('GOENV','GOTOOLCHAIN','GOWORK','GOFLAGS','GOPROXY','GOSUMDB')}})
    for name,argv in [('vet-help',['go','help','vet']),('analyzer-help',['go','tool','vet','help'])]:
        run(argv,repo,evidence/name,env)
    results=[]
    for name in CASES:
        root=make_project(evidence/'projects'/name,name)
        original=fingerprint(root)
        for profile,flags in profiles.items():
            row=run(['go','vet','-mod=readonly',*flags,'./...'],root,evidence/'direct'/name/profile,env)
            results.append({'case':name,'profile':profile,**row})
        assert fingerprint(root)==original, 'Vet modified candidate files'
        print(name, [(r['profile'],r['exit_code']) for r in results[-2:]],flush=True)
    for profile,flags in profiles.items():
        root=evidence/'projects/tag_scope'
        row=run(['go','vet','-mod=readonly','-tags=extra',*flags,'./...'],root,evidence/'direct/tag_enabled'/profile,env)
        results.append({'case':'tag_enabled','profile':profile,**row})
    save(evidence/'direct_results.json',results)
    wbc=[]
    for name,phase in [('lostcancel_bad','early'),('copylocks_used','early'),('errorsas_bad','early'),('missing_dependency','early'),('errorsas_good','full')]:
        root=make_project(evidence/'wbc-projects'/name,name)
        original=fingerprint(root)
        result=operate('check',root,'go',phase=phase,state=evidence/'wbc-state')
        save(evidence/'wbc-results'/(name+'.json'),result)
        assert fingerprint(root)==original, 'WBC modified candidate files'
        row={'case':name,'exit_code':result['exit_code'],'full_policy_exit':result['full_policy_acceptance']['exit_code'],
             'findings':result['findings'],'checks':[{'id':c['id'],'status':c['status'],'rule_ids':c['rule_ids']} for c in result['checks']]}
        if phase=='full' and result['exit_code']==0:
            policy,pack=load_policy(root,'go')
            request=material(result,policy,pack,'offline-go-material',2*1024*1024)
            save(evidence/'review-material.json',request)
            assert len(request['obligations'])==30 and request['checks']==result['checks'] and request['evidence_files']
            row['material']={'rules':len(request['obligations']),'checks':len(request['checks']),'evidence_files':len(request['evidence_files'])}
        wbc.append(row)
        print('wbc',name,result['exit_code'],row.get('material'),flush=True)
    assert runtime_identity()==before, 'WBC runtime changed during the experiment'
    summary={'direct_runs':len(results),'matrix':[{'case':r['case'],'profile':r['profile'],'exit_code':r['exit_code']} for r in results],
             'wbc_runs':wbc,'runtime_unchanged':True,'model_calls':0,'timeouts':[r['case'] for r in results if r['exit_code'] is None]}
    save(evidence/'summary.json',summary)
    evaluate(evidence, repo)
    print('Evidence:',evidence,flush=True)
    return int(bool(summary['timeouts']))


if __name__=='__main__':
    raise SystemExit(main())
