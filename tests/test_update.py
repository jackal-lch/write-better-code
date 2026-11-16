"""Package update boundaries. No remote writes or live package replacement."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import sys
import tempfile
import subprocess
import unittest
from unittest.mock import Mock, patch

from wbc import cli, update


class UpdateTests(unittest.TestCase):
    def invoke(self, args, responses, current=None):
        with patch.object(update, 'installation', return_value=current), patch.object(update.subprocess, 'run', side_effect=responses) as run, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = cli.main(['update', *args])
        return code, run

    def remote(self, sha='a' * 40):
        return subprocess.CompletedProcess([], 0, sha + '\trefs/heads/main\n', '')

    def test_check_has_no_install_or_project_requirement(self):
        code, run = self.invoke(['--check'], [self.remote()])
        self.assertEqual(code, 0)
        self.assertEqual(run.call_count, 1)

    def test_current_commit_is_noop(self):
        code, run = self.invoke([], [self.remote()], 'a' * 40)
        self.assertEqual((code, run.call_count), (0, 1))

    def test_bad_remote_never_installs(self):
        for response in (subprocess.CompletedProcess([], 128, '', 'auth failed'), self.remote('bad'), subprocess.TimeoutExpired('git', 60)):
            with self.subTest(response=response):
                code, run = self.invoke([], [response])
                self.assertEqual((code, run.call_count), (2, 1))

    def test_update_pins_commit_and_verifies_in_new_process(self):
        with tempfile.TemporaryDirectory() as root, patch.object(update.sys, 'prefix', root):
            code, run = self.invoke([], [self.remote(), subprocess.CompletedProcess([], 0), subprocess.CompletedProcess([], 0)])
        self.assertEqual(code, 0)
        args = run.call_args_list[1].args[0]
        self.assertIn('--force-reinstall', args)
        self.assertIn('--no-deps', args)
        self.assertEqual(args[-1], 'write-better-code @ git+' + update.SOURCE + '@' + 'a' * 40)
        self.assertEqual(run.call_args_list[2].args[0][:3], [update.sys.executable, '-I', '-c'])

    def test_failed_install_or_verification_is_incomplete(self):
        for results in ([self.remote(), subprocess.CompletedProcess([], 1)], [self.remote(), subprocess.CompletedProcess([], 0), subprocess.CompletedProcess([], 2)]):
            with tempfile.TemporaryDirectory() as root, patch.object(update.sys, 'prefix', root):
                code, _ = self.invoke([], results)
            self.assertEqual(code, 2)

    def test_reject_system_editable_foreign_manager_and_source_import(self):
        with patch.object(update.sys, 'prefix', update.sys.base_prefix):
            with self.assertRaisesRegex(ValueError, 'dedicated'):
                update.installation()
        for installer, direct, message in [('uv', '{}', 'package manager'), ('pip', '{"dir_info":{"editable":true}}', 'editable'), ('pip', '{}', 'installed wbc')]:
            dist = Mock()
            dist.read_text.side_effect = lambda name: installer if name == 'INSTALLER' else direct
            dist.locate_file.return_value = '/outside/wbc'
            with patch.object(update.sys, 'prefix', '/dedicated'), patch.object(update.metadata, 'distribution', return_value=dist):
                with self.assertRaisesRegex(ValueError, message):
                    update.installation()

    def test_project_options_not_accepted_for_update(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            cli.main(['update', '--project', '/tmp/project'])
        self.assertEqual(result.exception.code, 2)


@unittest.skipUnless(os.environ.get('WBC_NATIVE_TESTS') == '1', 'Set WBC_NATIVE_TESTS=1 for real package updates')
class InstalledUpdateTests(unittest.TestCase):
    def test_real_pip_update_and_failed_build_preserve_project(self):
        root = Path(tempfile.mkdtemp(prefix='wbc-installed-update-'))
        if os.environ.get('WBC_KEEP_TRIALS') != '1':
            self.addCleanup(shutil.rmtree, root)
        else:
            print(f'Retained update evidence: {root}')
        repo = root / 'remote'
        repo.mkdir()
        (repo / 'pyproject.toml').write_text(
            '[build-system]\nrequires=["setuptools>=77.0.3"]\nbuild-backend="setuptools.build_meta"\n'
            '[project]\nname="write-better-code"\nversion="0.1.0"\n'
            '[tool.setuptools.packages.find]\ninclude=["wbc*"]\n'
            '[tool.setuptools.package-data]\n"wbc"=["skills/wbc/SKILL.md"]\n'
            '"wbc.providers.go"=["baseline.json"]\n"wbc.providers.rust"=["baseline.json"]\n')
        import wbc
        shutil.copytree(Path(wbc.__file__).parent, repo / 'wbc', ignore=shutil.ignore_patterns('__pycache__'))
        project = root / 'project'
        project.mkdir()
        (project / '.wbc.json').write_text('preserve policy')
        (project / 'evidence.json').write_text('preserve evidence')
        before = {p.name: p.read_bytes() for p in project.iterdir()}

        def run(args, expected=0):
            result = subprocess.run(list(map(str, args)), cwd=project, capture_output=True, text=True, timeout=180)
            with (root / 'commands.log').open('a') as log:
                log.write(repr(args) + '\n' + result.stdout + result.stderr + f'\nexit={result.returncode}\n')
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
            return result.stdout.strip()

        run(['git', 'init', '-b', 'main', repo])
        run(['git', '-C', repo, 'config', 'user.name', 'WBC update test'])
        run(['git', '-C', repo, 'config', 'user.email', 'test@example.invalid'])
        run(['git', '-C', repo, 'add', '.'])
        run(['git', '-C', repo, 'commit', '-m', 'before'])
        run([sys.executable, '-m', 'venv', root / 'env'])
        python = root / 'env/bin/python'
        first = run(['git', '-C', repo, 'rev-parse', 'HEAD'])
        run([python, '-I', '-m', 'pip', 'install', '--no-deps', 'git+' + repo.as_uri() + '@' + first])
        init = repo / 'wbc/__init__.py'
        init.write_text(init.read_text() + '\nUPDATE_TEST_MARKER = "new bytes, same version"\n')
        run(['git', '-C', repo, 'add', '.'])
        run(['git', '-C', repo, 'commit', '-m', 'after'])
        second = run(['git', '-C', repo, 'rev-parse', 'HEAD'])
        command = [python, '-I', '-c', 'from wbc import update; import sys; update.SOURCE=sys.argv[1]; raise SystemExit(update.main(sys.argv[2:]))', repo.as_uri()]
        check = run([*command, '--check'])
        self.assertIn(second, check)
        self.assertIn('No package changes', check)
        run(command)
        self.assertEqual(run([python, '-I', '-c', 'import wbc; print(wbc.UPDATE_TEST_MARKER)']), 'new bytes, same version')
        self.assertIn('already uses', run(command))
        (repo / 'pyproject.toml').write_text('broken toml')
        run(['git', '-C', repo, 'add', '.'])
        run(['git', '-C', repo, 'commit', '-m', 'broken build'])
        run(command, expected=2)
        self.assertEqual(run([python, '-I', '-c', 'import wbc; print(wbc.UPDATE_TEST_MARKER)']), 'new bytes, same version')
        self.assertEqual(before, {p.name: p.read_bytes() for p in project.iterdir()})
