"""Version admission is separate from installation trust and model receipt."""
import subprocess
import unittest
from unittest.mock import patch

from wbc.codex_installation import native_interface
from wbc.common import Gap


class CodexVersionTests(unittest.TestCase):
    def inspect(self, version, code=0):
        with patch('wbc.codex_installation.executable', return_value={'available': True, 'path': '/fixture/codex'}), patch('wbc.codex_installation.subprocess.run', return_value=subprocess.CompletedProcess([], code, version, '')):
            return native_interface()

    def test_inspected_versions_preserve_installation_qualification_boundary(self):
        for version in ('0.167.2', '0.169.0'):
            result = self.inspect('codex-cli ' + version + '\n')
            self.assertEqual(result['schema_inspection'], version)
            self.assertEqual(result['native_delivery'], 'not_qualified')

    def test_other_versions_and_failed_version_queries_stay_blocked(self):
        for value in ('codex-cli 0.168.0', 'codex-cli 0.169.0-alpha.1', 'codex-cli 0.170.0', 'codex-cli 0.169.0 extra', ''):
            with self.subTest(value=value), self.assertRaises(Gap):
                self.inspect(value)
        with self.assertRaises(Gap):
            self.inspect('codex-cli 0.169.0', code=1)
