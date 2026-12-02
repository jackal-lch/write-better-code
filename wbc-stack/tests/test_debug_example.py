"""Check that the published example detects the bug and verifies the repair."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "skills/wbc-debug/examples"


class DebugExampleTests(unittest.TestCase):
    def test_published_replay(self):
        document = (EXAMPLE / "queue.md").read_text()
        before, after = re.findall(r"```sh\n(.*?)\n```", document, re.DOTALL)
        # The first replay must expose the defect. Only then apply the worked fix.
        script = before + '\n[ "$?" -eq 1 ] || exit 2\n' + after
        with tempfile.TemporaryDirectory() as temp:
            run = subprocess.run(
                ["sh", "-c", script], cwd=EXAMPLE, env={**os.environ, "TMPDIR": temp},
                capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(
            [line for line in run.stdout.splitlines() if line.startswith("night=")],
            ["night=8 day=3 new=8", "night=0 day=3 new=8"],
        )


if __name__ == "__main__":
    unittest.main()
