"""Run durable controls against a smoke wheel in its isolated external environment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    args.smoke = args.smoke.resolve()
    repository = Path(__file__).resolve().parents[1]
    destination = args.evidence.resolve()
    if destination.is_relative_to(repository):
        parser.error("Evidence must stay outside the product tree")
    destination.mkdir(parents=True, exist_ok=False)
    summary = json.loads((args.smoke / "summary.json").read_text())
    wheel = Path(summary["wheel"])
    assert sha256(wheel.read_bytes()) == summary["sha256"]
    package = Path(summary["module"]).parent
    manifest = {}
    with zipfile.ZipFile(wheel) as archive:
        for name in archive.namelist():
            if name.startswith("wbc/") and not name.endswith("/"):
                data = archive.read(name)
                assert data == (repository / name).read_bytes(), name
                assert data == (package.parent / name).read_bytes(), name
                manifest[name] = sha256(data)
    for tree in (repository / "wbc", package):
        expected = {p.relative_to(tree.parent).as_posix() for p in tree.rglob("*")
                    if p.is_file() and "__pycache__" not in p.relative_to(tree).parts and p.name != ".DS_Store"}
        assert set(manifest) == expected, (tree, set(manifest) ^ expected)
    controls = destination / "tests"
    shutil.copytree(repository / "tests", controls, ignore=shutil.ignore_patterns("__pycache__"))
    python = args.smoke / "venv/bin/python"
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    env["WBC_NATIVE_TESTS"] = "1"
    argv = [str(python), "-I", "-m", "unittest", "discover", "-s", str(controls), "-v"]
    with (destination / "regressions.log").open("w") as log:
        result = subprocess.run(argv, cwd=destination, env=env, stdout=log, stderr=subprocess.STDOUT)
    record = {"wheel": str(wheel), "wheel_sha256": summary["sha256"],
              "packaged_files": manifest, "installed_package": str(package),
              "command": argv, "cwd": str(destination), "exit_code": result.returncode,
              "controls": {path.name: sha256(path.read_bytes()) for path in controls.glob("*.py")},
              "log_sha256": sha256((destination / "regressions.log").read_bytes())}
    (destination / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
