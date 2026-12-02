import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reservations import claim


class Contract(unittest.TestCase):
    def test_timeline(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "db"
            self.assertTrue(claim(database, "alpha", 100, 10))
            self.assertFalse(claim(database, "alpha", 109, 20))
            self.assertTrue(claim(database, "alpha", 110, 10))

    def test_independent_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "db"
            self.assertTrue(claim(database, "a", 10, 5))
            self.assertTrue(claim(database, "b", 10, 5))

    def test_other_caller(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "db"
            self.assertTrue(claim(database, "a", 10, 5))
            second_caller = (
                "import sys\n"
                "from reservations import claim\n"
                "print(claim(sys.argv[1], 'a', 11, 5))"
            )
            result = subprocess.check_output(
                [sys.executable, "-c", second_caller, str(database)],
                cwd=Path(__file__).resolve().parent,
                text=True,
            )
            self.assertEqual(result.strip(), "False")
