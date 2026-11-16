"""Go vet JSON, mixed findings, and incomplete evidence controls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from wbc.common import file_hash
from wbc.core import add_findings, base_result, read_pack, resolve_result
from wbc.providers import go


class GoDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wbc-go-diagnostics-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pack = read_pack("go")

    def document(self, code="lostcancel", package="example.test/probe"):
        return json.dumps({package: {code: [{"posn": str(self.root / "case.go") + ":3:4", "message": "native finding"}]}})

    def receipt(self, name, stdout, stderr="", code=0, status="completed"):
        out, err = self.root / (name + '.out'), self.root / (name + '.err')
        out.write_text(stdout)
        err.write_text(stderr)
        return {"stdout": str(out), "stderr": str(err), "status": status,
                "exit_code": code, "cwd": str(self.root), "timeout_seconds": 10,
                "artifacts": {str(p): file_hash(p) for p in (out, err)}}

    def execute(self, stdout, *, stderr="", code=0, status="completed", selection_code=0):
        package = {"Dir": str(self.root), "ImportPath": "example.test/probe", "GoFiles": ["case.go"]}
        selection = self.receipt("selection", json.dumps(package) if selection_code == 0 else "", code=selection_code)
        receipt = self.receipt("command", stdout, stderr, code, status)
        tools = {name: {"available": True, "path": name} for name in ('go', 'compile', 'link', 'asm', 'vet')}
        with patch('wbc.providers.go.run', side_effect=[selection, receipt]) as run:
            check = go.execute('vet', self.root, {'case.go': {}}, {}, tools, {}, self.root / 'run', 10)
        self.assertEqual(run.call_count, 2)  # One selection and one vet command.
        self.assertEqual(run.call_args_list[1].args[0], ['go', 'vet', '-json', '-mod=readonly', './...'])
        check.update(id='vet', rule_ids=go.MAPPING['vet'])
        result = base_result('check', self.root, 'go', self.pack)
        result['checks'] = [check]
        add_findings(result, self.pack)
        resolve_result(result, {}, self.pack, go, 'early')
        return result

    def test_exit_zero_findings_and_concatenated_packages(self):
        text = '\n'.join(self.document(code, 'p' + str(i)) for i, code in enumerate(('lostcancel', 'copylocks', 'errorsas', 'printf')))
        result = self.execute(text)
        self.assertEqual(result['exit_code'], 1)
        self.assertTrue(result['assessment_complete'])
        self.assertEqual([f['rule_ids'] for f in result['findings']], [['CTX-01'], ['CONC-01'], ['ERR-02'], []])
        self.assertTrue(all(f['locations'] == ['case.go:3:4'] for f in result['findings']))
        self.assertEqual([f['diagnostic_code'] for f in result['findings']], ['lostcancel', 'copylocks', 'errorsas', 'printf'])

    def test_clean_documents_are_scoped_pass_only(self):
        result = self.execute('{}\n{}')
        self.assertEqual(result['exit_code'], 0)
        self.assertFalse(result['findings'])
        self.assertEqual(result['full_policy_acceptance']['exit_code'], 2)

    def test_invalid_or_absent_output_is_incomplete(self):
        for text in ('', '{', '[]', '{} trailing', '{"p":{"lostcancel":{"error":"failed"}}}',
                     '{"p":{"lostcancel":[{"message":"no position"}]}}',
                     '{"p":{"lostcancel":[{"posn":"case.go:0:1","message":"invalid position"}]}}'):
            with self.subTest(text=text):
                result = self.execute(text)
                self.assertEqual(result['exit_code'], 2)
                self.assertFalse(result['findings'])
                self.assertTrue(result['gaps'])

    def test_valid_prefix_survives_truncated_sibling(self):
        result = self.execute(self.document() + '\n{"p":')
        self.assertEqual(result['exit_code'], 1)
        self.assertFalse(result['assessment_complete'])
        self.assertEqual(result['findings'][0]['rule_ids'], ['CTX-01'])
        self.assertTrue(any('incomplete' in g['reason'] for g in result['gaps']))

    def test_mixed_compiler_error_retains_both_findings(self):
        result = self.execute(self.document(), stderr='# p\nvet: child/bad.go:4:5: undefined: missing\n', code=1)
        self.assertEqual(result['exit_code'], 1)
        self.assertFalse(result['assessment_complete'])
        self.assertEqual([f['rule_ids'] for f in result['findings']], [['CTX-01'], []])
        self.assertIsNone(result['findings'][1]['diagnostic_code'])
        self.assertEqual(result['findings'][1]['locations'], ['child/bad.go:4:5'])
        self.assertTrue(result['gaps'])

    def test_setup_error_is_a_gap_not_a_source_finding(self):
        error = 'case.go:3:8: cannot find module providing package unavailable: import lookup disabled by -mod=readonly\n'
        missing = self.execute('', stderr=error, code=1, selection_code=1)
        self.assertEqual(missing['exit_code'], 2)
        self.assertFalse(missing['findings'])
        mixed = self.execute(self.document(), stderr=error, code=1, selection_code=1)
        self.assertEqual(mixed['exit_code'], 1)
        self.assertFalse(mixed['assessment_complete'])
        self.assertEqual(len(mixed['findings']), 1)
        self.assertTrue(any('Package input selection' in g['reason'] for g in mixed['gaps']))

    def test_timeout_and_unexpected_stderr_never_pass(self):
        stopped = self.execute(self.document(), status='timeout', code=None)
        self.assertEqual(stopped['exit_code'], 2)
        self.assertFalse(stopped['findings'])
        unreadable = self.execute('{}', stderr='unsupported diagnostic channel')
        self.assertEqual(unreadable['exit_code'], 2)
        failed_selection = self.execute('{}', selection_code=1)
        self.assertEqual(failed_selection['exit_code'], 2)
