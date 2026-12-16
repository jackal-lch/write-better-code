"""Validation, input identities, and bounded subprocess execution."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time


class Gap(ValueError):
    """The requested evidence cannot be established."""


class UnsupportedScope(Gap):
    """The language root cannot establish a supported binding."""


def supported(condition, reason):
    if not condition:
        raise UnsupportedScope(reason)


def require(condition, reason):
    if not condition:
        raise Gap(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_hash(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    path = Path(path)
    # Concurrent checks and reviews can publish the same latest pointer.
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".wbc-", suffix=".tmp")
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def keys(value, allowed):
    require(isinstance(value, dict), "Configuration must be an object")
    require(not set(value) - set(allowed), f"Unsupported configuration fields: {sorted(set(value) - set(allowed))}")


def strings(value):
    return isinstance(value, list) and all(isinstance(x, str) and x and not x.startswith("-") for x in value)


def project_environment(root):
    path = root / ".venv-wbc"
    if (sys.prefix != sys.base_prefix and not path.is_symlink() and path.is_dir()
            and Path(sys.prefix).resolve() == path.resolve()):
        return path
    return None


def inventory(root, language):
    require(root.is_dir(), f"Project directory is missing: {root}")
    files = {}
    def fail(error):
        raise error
    for directory, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        base = Path(directory)
        if base == root:
            omitted = {".git"} | ({"target"} if language == "rust" else set())
            if environment := project_environment(root):
                omitted.add(environment.name)
            dirs[:] = [name for name in dirs if name not in omitted]
            names = [name for name in names if name not in omitted]
        for name in dirs + names:
            path = base / name
            require(not path.is_symlink(), f"Unsupported symlink: {path.relative_to(root)}")
        for name in names:
            path = base / name
            mode = path.stat().st_mode
            require(stat.S_ISREG(mode), f"Unsupported special input: {path.relative_to(root)}")
            files[path.relative_to(root).as_posix()] = {"sha256": file_hash(path), "mode": stat.S_IMODE(mode)}
    return files


def copy_inputs(root, target, files, language):
    target.mkdir(parents=True)
    for name in files:
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, destination)
    require(inventory(target, language) == files, "Inputs changed while copying")


def executable(name, env):
    path = shutil.which(name, path=env.get("PATH"))
    if not path:
        return {"available": False, "reason": f"Executable unavailable: {name}"}
    resolved = Path(path).resolve()
    return {"available": True, "path": str(resolved), "sha256": file_hash(resolved)}


CANCEL_GRACE_SECONDS = 2.0
FORCE_REAP_SECONDS = 1.0


def _group_alive(process):
    # Reap the leader before probing. A zombie leader cannot do more work.
    process.poll()
    try:
        os.killpg(process.pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        # A denied probe cannot establish that owned children have stopped.
        return True


def _cleanup_process(process, status, grace_seconds, deadline, command_deadline, outputs, output_limit):
    """Signal the leader, drain briefly, then clean up only its owned group."""
    begin = time.monotonic()
    finish = begin + grace_seconds
    cutoff = "grace_limit"
    if deadline is not None and deadline <= finish:
        finish, cutoff = max(begin, deadline), "outer_deadline"
    if status == "completed" and command_deadline < finish:
        finish, cutoff = max(begin, command_deadline), "command_deadline"
    result = {"signal": None, "signal_target": "leader", "grace_limit_seconds": grace_seconds,
              "effective_grace_seconds": round(max(0, finish - begin), 6),
              "forced_group_cleanup": False, "force_reap_limit_seconds": FORCE_REAP_SECONDS, "errors": []}
    try:
        if status != "completed" and process.poll() is None:
            try:
                process.send_signal(signal.SIGINT)
                result["signal"] = "SIGINT"
            except (ProcessLookupError, PermissionError) as error:
                result["interrupt_error"] = str(error)
        while _group_alive(process):
            if sum(path.stat().st_size for path in outputs) > output_limit:
                result["cutoff"] = "output_limit"
                break
            remaining = finish - time.monotonic()
            if remaining <= 0:
                result["cutoff"] = cutoff
                break
            time.sleep(min(0.02, remaining))
        else:
            result["cutoff"] = "group_exited"
    except KeyboardInterrupt:
        # Interruptions end the grace period. They never restart the clock.
        result["cutoff"] = "interrupted" if status == "completed" else "repeated_interrupt"
    except OSError as error:
        result["cutoff"] = "cleanup_error"
        result["errors"].append(str(error))
    finally:
        result["grace_elapsed_seconds"] = round(time.monotonic() - begin, 6)
        if _group_alive(process):
            try:
                os.killpg(process.pid, signal.SIGKILL)
                result["forced_group_cleanup"] = True
            except ProcessLookupError:
                pass
            except PermissionError as error:
                result["errors"].append(str(error))
                if process.poll() is None:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        pass
                    except PermissionError as fallback_error:
                        result["errors"].append(str(fallback_error))
        try:
            process.wait(timeout=FORCE_REAP_SECONDS)
            result["leader_reaped"] = True
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            result["leader_reaped"] = False
            result["errors"].append("Owned leader could not be reaped within the forced-cleanup bound")
    result["complete"] = result["leader_reaped"] and not result["errors"]
    return result


def run(argv, cwd, env, folder, timeout=120, output_limit=4 * 1024 * 1024, *,
        stdin_path=None, cancel=None, guard=None, capture_interrupt=False, deadline=None,
        cancel_grace_seconds=CANCEL_GRACE_SECONDS):
    """Retain output and keep the execution verdict separate from bounded cleanup."""
    require(type(cancel_grace_seconds) in (int, float) and math.isfinite(cancel_grace_seconds)
            and 0 <= cancel_grace_seconds <= 5, "Invalid cancellation grace period")
    folder.mkdir(parents=True, exist_ok=True)
    result = {"argv": argv, "cwd": str(cwd), "timeout_seconds": timeout,
              "output_limit_bytes": output_limit, "status": "unavailable", "exit_code": None, "started": False,
              "cancel_grace_seconds": cancel_grace_seconds}
    start = time.monotonic()
    stdout, stderr = folder / "stdout.txt", folder / "stderr.txt"
    from contextlib import ExitStack
    with ExitStack() as stack:
        out = stack.enter_context(stdout.open("wb"))
        err = stack.enter_context(stderr.open("wb"))
        stdin = stack.enter_context(Path(stdin_path).open("rb")) if stdin_path else subprocess.DEVNULL
        try:
            if cancel is not None and cancel.is_set():
                raise OSError("Review cancelled before process launch")
            if deadline is not None and time.monotonic() >= deadline:
                raise OSError("Review deadline expired before process launch")
            process = subprocess.Popen(argv, cwd=cwd, env=env, stdin=stdin,
                                       stdout=out, stderr=err, start_new_session=True)
            result["started"] = True
            result["pid"] = process.pid
            try:
                while True:
                    if cancel is not None and cancel.is_set():
                        result["status"] = "cancelled"
                        break
                    if guard is not None and not guard():
                        result["status"] = "stale"
                        break
                    if deadline is not None and time.monotonic() >= deadline:
                        result["status"] = "deadline"
                        break
                    if time.monotonic() - start >= timeout:
                        result["status"] = "timeout"
                        break
                    if stdout.stat().st_size + stderr.stat().st_size > output_limit:
                        result["status"] = "output_limit"
                        break
                    if process.poll() is not None:
                        result["status"] = "completed"
                        break
                    time.sleep(0.03)
            except KeyboardInterrupt:
                result["status"] = "interrupted"
                if not capture_interrupt:
                    raise
            finally:
                result["cleanup"] = _cleanup_process(process, result["status"], cancel_grace_seconds, deadline,
                                                     start + timeout, (stdout, stderr), output_limit)
            result["exit_code"] = process.returncode
            if result["status"] == "completed":
                # A leader that exits before its children cannot extend verification.
                expired = {"outer_deadline": "deadline", "command_deadline": "timeout", "output_limit": "output_limit",
                           "interrupted": "interrupted", "repeated_interrupt": "interrupted"}
                result["status"] = expired.get(result["cleanup"]["cutoff"], "completed")
                if not result["cleanup"]["complete"]:
                    result["status"] = "cleanup_error"
        except OSError as error:
            result["reason"] = str(error)
    if stdout.stat().st_size + stderr.stat().st_size > output_limit:
        result["output_limit_exceeded"] = True
        if result["status"] == "completed":
            result["status"] = "output_limit"
    result.update(duration_seconds=round(time.monotonic() - start, 3),
                  stdout=str(stdout), stderr=str(stderr))
    result["artifacts"] = {str(p): file_hash(p) for p in (stdout, stderr)}
    return result


def output(receipt):
    return "\n".join(Path(receipt[k]).read_bytes()[:4 * 1024 * 1024].decode(errors="replace")
                     for k in ("stdout", "stderr"))


def probe(argv, root, env):
    """Small identity probes. No source checks run here."""
    try:
        result = subprocess.run(argv, cwd=root, env=env, capture_output=True, timeout=10)
        require(result.returncode == 0, f"Identity probe failed: {argv[0]}")
        return result.stdout.decode().strip()
    except (OSError, subprocess.SubprocessError) as error:
        raise Gap(f"Identity probe unavailable: {error}") from error


def execution_reason(receipt):
    """Return the actual operational limit or checker diagnostic with bounded text."""
    if receipt["status"] == "timeout":
        return f"Command exceeded {receipt['timeout_seconds']} seconds"
    if receipt["status"] == "output_limit":
        return f"Command exceeded {receipt['output_limit_bytes']} output bytes"
    if receipt["status"] != "completed":
        return receipt.get("reason", "Command execution is unavailable")
    stderr = Path(receipt["stderr"]).read_bytes()[:1500].decode(errors="replace").strip()
    stdout = Path(receipt["stdout"]).read_bytes()[-1500:].decode(errors="replace").strip()
    return f"Command exited {receipt['exit_code']}: " + (stderr or stdout or "No diagnostic output")
