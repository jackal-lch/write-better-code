"""Update this pip installation from the official hosted development branch."""
import argparse
import fcntl
from importlib import metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys


SOURCE = "ssh://git@github.com/jackal-lch/write-better-code.git"
REF = "refs/heads/main"


def installation():
    """Reject environments whose package ownership we cannot preserve."""
    if sys.prefix == sys.base_prefix:
        raise ValueError("Use a dedicated pip virtual environment; system Python updates are unsupported.")
    dist = metadata.distribution("write-better-code")
    if (dist.read_text("INSTALLER") or "").strip() != "pip":
        raise ValueError("This installation is not owned by pip. Update it with its package manager.")
    direct = json.loads(dist.read_text("direct_url.json") or "{}")
    if direct.get("dir_info", {}).get("editable"):
        raise ValueError("This is an editable installation. Update its source checkout instead.")
    package = Path(dist.locate_file("wbc")).resolve()
    if not package.is_relative_to(Path(sys.prefix).resolve()) or Path(__file__).resolve().parent != package:
        raise ValueError("Run the installed wbc command from its dedicated environment.")
    return direct.get("vcs_info", {}).get("commit_id") if direct.get("url") == SOURCE else None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Update WBC from the official GitHub main branch (development channel).")
    parser.add_argument("--check", action="store_true", help="Show the hosted commit without installing it")
    args = parser.parse_args(argv)
    try:
        current = installation()
        # Use the user's normal SSH credentials. Never prompt for or store secrets.
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="ssh -o BatchMode=yes")
        found = subprocess.run(["git", "ls-remote", "--exit-code", SOURCE, REF],
                               env=env, capture_output=True, text=True, timeout=60)
        rows = found.stdout.splitlines()
        if found.returncode or len(rows) != 1:
            raise ValueError("Cannot read GitHub main. Check network access and GitHub SSH access to this private repository.")
        fields = rows[0].split()
        if len(fields) != 2 or fields[1] != REF or not re.fullmatch(r"[0-9a-f]{40}", fields[0]):
            raise ValueError("GitHub returned an invalid commit reference.")
        commit = fields[0]
        print(f"Source: {SOURCE} ({REF})", flush=True)
        print(f"Hosted commit: {commit}", flush=True)
        print(f"Installed commit: {current or 'unknown (local or wheel installation)'}", flush=True)
        if current == commit:
            print("WBC already uses this hosted commit.")
            return 0
        if args.check:
            print("No package changes made. Run wbc update to install this hosted revision.")
            return 0
        print("Updating WBC. Finish other WBC checks and reviews before updating.", flush=True)
        with (Path(sys.prefix) / ".wbc-update.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("Another WBC update is running in this environment.") from None
            result = subprocess.run(
                [sys.executable, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
                 "install", "--no-input", "--force-reinstall", "--no-deps",
                 f"write-better-code @ git+{SOURCE}@{commit}"], env=env, timeout=600)
            if result.returncode:
                raise ValueError("pip could not complete the update. Read its output and retry; rollback is not guaranteed.")
            verified = subprocess.run([sys.executable, "-I", "-c",
                "import json,sys,wbc; from importlib.metadata import distribution; "
                "d=json.loads(distribution('write-better-code').read_text('direct_url.json')); "
                "sys.exit(0 if d.get('vcs_info',{}).get('commit_id')==sys.argv[1] else 2)",
                commit], capture_output=True, text=True, timeout=30)
            if verified.returncode:
                raise ValueError("Installed package verification failed. Check this environment before using WBC.")
        print(f"Installed hosted commit {commit}. Project settings and evidence were preserved.")
        print("Run doctor for each configured project. Changed runtime bytes make old evidence stale.")
        return 0
    except (ValueError, OSError, metadata.PackageNotFoundError, subprocess.TimeoutExpired) as exc:
        print(f"Update incomplete: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Update interrupted. Check the installation before retrying.", file=sys.stderr)
        return 2
