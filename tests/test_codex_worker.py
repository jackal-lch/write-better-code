"""Hook-parent death and owned cleanup. No model or native session is started."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from wbc import codex_worker
from wbc.codex_worker import ParentLease, dispatch


def alive(pid):
    status = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)],
                            capture_output=True, text=True).stdout.strip()
    return bool(status) and not status.startswith("Z")


class CodexWorkerTests(unittest.TestCase):
    def test_normal_worker_returns_the_exact_hook_payload(self):
        with tempfile.TemporaryDirectory(prefix="wbc-worker-normal-") as folder:
            script = Path(folder) / "worker.py"
            script.write_text("import json,sys\nprint(json.dumps(json.loads(sys.stdin.buffer.read())))\n")
            value = {"hookSpecificOutput": {"additionalContext": "Complete evidence stays separate"}}
            self.assertEqual(dispatch([], json.dumps(value).encode(), worker=script), value)

    def test_native_and_parent_cancellation_share_one_interrupt(self):
        reader, writer = os.pipe()
        lease = ParentLease(reader)
        try:
            with patch("wbc.codex_worker._thread.interrupt_main") as interrupt:
                threads = [threading.Thread(target=lease.interrupt) for _ in range(4)]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join()
                interrupt.assert_called_once_with()
        finally:
            lease.close()
            os.close(writer)

    def test_killed_hook_parent_cancels_worker_and_only_its_checker_group(self):
        with tempfile.TemporaryDirectory(prefix="wbc-worker-killed-parent-") as folder:
            base = Path(folder)
            import_root = str(Path(codex_worker.__file__).resolve().parent.parent)
            worker = base / "worker.py"
            worker.write_text('''import argparse,json,pathlib,sys
sys.path.insert(0, REPOSITORY)
from wbc.codex_worker import ParentLease
from wbc.common import run
p=argparse.ArgumentParser();p.add_argument('--parent-fd',type=int);a=p.parse_args()
base=pathlib.Path(json.loads(sys.stdin.buffer.read())['base'])
lease=ParentLease(a.parent_fd);lease.start()
code="import json,os,pathlib,signal,subprocess,sys,time; child=subprocess.Popen([sys.executable,'-c','import signal,time;signal.signal(signal.SIGINT,signal.SIG_IGN);time.sleep(30)']); pathlib.Path(sys.argv[1]).write_text(json.dumps({'leader':os.getpid(),'child':child.pid,'pgid':os.getpgrp()}));time.sleep(30)"
try:
 result=run([sys.executable,'-c',code,str(base/'ready.json')],base,dict(__import__('os').environ),base/'command',30,capture_interrupt=True,cancel_grace_seconds=0.2)
 (base/'cleanup.json').write_text(json.dumps({'receipt':result,'parent_lost':lease.lost.is_set()}))
finally:lease.close()
if not lease.lost.is_set():print('{}')
'''.replace("REPOSITORY", repr(import_root)))
            runner = "from pathlib import Path;from wbc.codex_worker import dispatch;dispatch([],PAYLOAD,worker=Path(WORKER))"
            runner = runner.replace("PAYLOAD", repr(json.dumps({"base": str(base)}).encode()))
            runner = runner.replace("WORKER", repr(str(worker)))
            sentinel = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"])
            parent = subprocess.Popen([sys.executable, "-c", runner],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            marker = None
            try:
                deadline = time.monotonic() + 6
                while not (base / "ready.json").exists() and time.monotonic() < deadline:
                    self.assertIsNone(parent.poll())
                    time.sleep(0.02)
                self.assertTrue((base / "ready.json").exists())
                marker = json.loads((base / "ready.json").read_text())
                parent.kill()  # Reproduce a native host killing its hook process.
                parent.communicate(timeout=3)
                while not (base / "cleanup.json").exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue((base / "cleanup.json").exists(), "Orphan checker cleanup was not retained")
                result = json.loads((base / "cleanup.json").read_text())
                self.assertTrue(result["parent_lost"])
                self.assertEqual(result["receipt"]["status"], "interrupted")
                self.assertTrue(result["receipt"]["cleanup"]["complete"])
                self.assertTrue(result["receipt"]["cleanup"]["forced_group_cleanup"])
                self.assertFalse(alive(marker["leader"]))
                self.assertFalse(alive(marker["child"]))
                self.assertIsNone(sentinel.poll())
            finally:
                if parent.poll() is None:
                    parent.kill()
                    parent.communicate()
                if marker and (alive(marker["leader"]) or alive(marker["child"])):
                    if os.getpgid(marker["child"]) == marker["pgid"] == marker["leader"]:
                        os.killpg(marker["pgid"], signal.SIGKILL)
                sentinel.terminate()
                sentinel.wait(timeout=3)


if __name__ == "__main__":
    unittest.main()
