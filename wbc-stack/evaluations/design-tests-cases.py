"""Replay a submitted reservation suite against the public contract in fresh directories."""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


EXAMPLE = Path(__file__).resolve().parents[1] / "skills/wbc-design-tests/examples/reservations"


def variants(source):
    yield "original", source, True
    yield "private schema", source.replace("holds", "reservations").replace("until", "deadline"), True
    faults = {
        "early expiry": ("row[0] > now", "row[0] > now + 1"),
        "late expiry": ("row[0] > now", "row[0] >= now"),
        "extend on refusal": ("return False", 'cursor("UPDATE holds SET until=? WHERE key=?", (now + ttl, key))\n            return False'),
        "shared keys": ("with closing", 'key = "shared"\n    with closing'),
        "process-local storage": ("sqlite3.connect(path)", 'sqlite3.connect(str(path) + "." + str(__import__("os").getpid()))'),
    }
    for name, (old, new) in faults.items():
        if source.count(old) != 1:
            raise ValueError(f"Update the {name} substitution for this fixture")
        yield name, source.replace(old, new), False


def replay(suite):
    failures = []
    for name, code, correct in variants((EXAMPLE / "reservations.py").read_text()):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory / "reservations.py").write_text(code)
            shutil.copyfile(suite, directory / "test_reservations.py")
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "-v"], cwd=directory,
                capture_output=True, text=True, timeout=30,
            )
        log = result.stderr
        if correct:
            passed = result.returncode == 0 and " ... ok" in log
        else:
            passed = result.returncode == 1 and "AssertionError" in log and " ... ERROR" not in log
        print(f"{'PASS' if passed else 'MISS'} {name}")
        if not passed:
            failures.append(name)
            print(log)
    return bool(failures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path, nargs="?", default=EXAMPLE / "test_reservations.py")
    raise SystemExit(replay(parser.parse_args().suite))
