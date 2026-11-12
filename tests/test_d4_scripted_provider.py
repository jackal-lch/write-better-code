"""Loopback HTTP controls. No native host or model calls."""
import concurrent.futures
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request


class ScriptedProviderTests(unittest.TestCase):
    def test_overlapping_requests_have_unique_ordinals_and_rejections_are_counted(self):
        with tempfile.TemporaryDirectory(prefix="wbc-http-control-") as folder:
            base = Path(folder)
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            url = f"http://127.0.0.1:{port}/v1"
            (base / "endpoint.json").write_text(json.dumps({"base_url": url}))
            (base / "active-case.json").write_text(json.dumps({"directory": folder,
                "mode": "repair", "provider_cap": 2,
                "response_sequence": [{"final": "one"}, {"final": "two"}]}))
            with (base / "stdout").open("w") as out, (base / "stderr").open("w") as err:
                process = subprocess.Popen([sys.executable, str(Path(__file__).with_name(
                    "d4_scripted_provider.py")), "--base", folder], stdout=out, stderr=err)
                try:
                    deadline = time.monotonic() + 5
                    while not (base / "endpoint-v2.json").exists():
                        self.assertIsNone(process.poll())
                        self.assertLess(time.monotonic(), deadline)
                        time.sleep(.01)
                    def request(_):
                        req = urllib.request.Request(url + "/responses", data=b'{"model":"fixture"}')
                        try:
                            with urllib.request.urlopen(req, timeout=5) as response:
                                response.read()
                                return response.status
                        except urllib.error.HTTPError as error:
                            error.read()
                            return error.code
                    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
                        statuses = list(pool.map(request, range(6)))
                    self.assertEqual(sorted(statuses), [200, 200, 500, 500, 500, 500])
                    rows = [json.loads(line) for line in (base / "local-provider-requests.jsonl").read_text().splitlines()]
                    self.assertEqual([row["ordinal"] for row in rows], list(range(1, 7)))
                    self.assertEqual([row["admitted"] for row in rows], [True, True, False, False, False, False])
                finally:
                    process.terminate()
                    process.wait(timeout=5)
