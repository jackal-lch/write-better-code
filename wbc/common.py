"""Validation, input identities, and bounded subprocess execution."""
import errno
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unicodedata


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
    if sys.prefix == sys.base_prefix:
        return None
    root = Path(root)
    candidate = root / ".venv-wbc"
    try:
        info = candidate.lstat()
        prefix_info = Path(sys.prefix).stat()
    except OSError:
        return None
    if not stat.S_ISDIR(info.st_mode) or not os.path.samestat(info, prefix_info):
        return None
    try:
        for entry in os.listdir(root):
            if unicodedata.normalize("NFD", entry).casefold() == ".venv-wbc":
                entry_path = root / entry
                try:
                    entry_info = entry_path.lstat()
                except OSError:
                    continue
                if stat.S_ISDIR(entry_info.st_mode) and os.path.samestat(entry_info, prefix_info):
                    return entry_path
    except OSError:
        return None
    return None


_ASCII_SWAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
)


def _swap_ascii_case(text):
    return text.translate(_ASCII_SWAP)


def _is_case_insensitive_dir(directory):
    directory = Path(directory)
    try:
        dir_info = directory.lstat()
        entries = set(os.listdir(directory))
    except OSError:
        return False
    preferred = (".wbc.json", "Cargo.toml", "go.mod", "Cargo.lock", "go.sum", "src", "main.go")
    ordered = [name for name in preferred if name in entries]
    ordered.extend(name for name in sorted(entries) if name not in preferred)
    for name in ordered:
        swapped = _swap_ascii_case(name)
        if swapped == name or swapped in entries:
            continue
        try:
            return os.path.samestat((directory / name).lstat(), (directory / swapped).lstat())
        except OSError:
            return False
    for probe in (directory, *directory.parents):
        if not probe.name:
            break
        try:
            probe_info = probe.lstat()
            parent_info = probe.parent.lstat()
        except OSError:
            return False
        if probe_info.st_dev != dir_info.st_dev or parent_info.st_dev != dir_info.st_dev:
            break
        swapped = _swap_ascii_case(probe.name)
        if swapped == probe.name:
            continue
        try:
            parent_entries = set(os.listdir(probe.parent))
        except OSError:
            return False
        if swapped in parent_entries:
            continue
        try:
            return os.path.samestat(probe_info, (probe.parent / swapped).lstat())
        except OSError:
            return False
    return False


def excluded_subtree(root, language, candidate):
    """Return 'environment', '.git', or 'target' when candidate lies in an omitted root subtree."""
    root = Path(root).resolve()
    candidate = Path(candidate)
    try:
        root_info = root.lstat()
    except OSError:
        return None
    probes = [candidate]
    try:
        resolved = candidate.resolve()
        if resolved != candidate:
            probes.append(resolved)
    except (OSError, RuntimeError):
        pass

    environment = project_environment(root)
    env_info = None
    if environment is not None:
        try:
            env_info = environment.lstat()
        except OSError:
            env_info = None

    excluded_names = (".git", "target") if language == "rust" else (".git",)
    existing_excluded = []
    for name in excluded_names:
        try:
            existing_excluded.append((name, (root / name).lstat()))
        except OSError:
            continue

    for probe in probes:
        for current in (probe, *probe.parents):
            try:
                info = current.lstat()
            except OSError:
                continue
            if os.path.samestat(info, root_info):
                break
            if env_info is not None and os.path.samestat(info, env_info):
                return "environment"
            try:
                parent_info = current.parent.lstat()
            except OSError:
                continue
            if os.path.samestat(parent_info, root_info):
                folded_top = unicodedata.normalize("NFD", current.name).casefold()
                for name, ex_info in existing_excluded:
                    if folded_top == name and os.path.samestat(info, ex_info):
                        return name

    for probe in probes:
        check = probe if probe.is_absolute() else (root / probe)
        if not check.is_relative_to(root) or check == root:
            continue
        top_name = check.relative_to(root).parts[0]
        folded_top = unicodedata.normalize("NFD", top_name).casefold()
        if env_info is not None and (top_name == ".venv-wbc"
                                     or (folded_top == ".venv-wbc" and _is_case_insensitive_dir(root))):
            return "environment"
        for name in excluded_names:
            if top_name == name:
                return name
            if folded_top == name and not (root / top_name).exists() and _is_case_insensitive_dir(root):
                return name
    return None


def _check_symlink_loop(path, rel, link_text):
    try:
        path.stat()
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise Gap(f"Unsupported symlink: {rel} (cyclic symlink: {link_text})") from error


def _canonical_child_name(parent, entries, segment):
    try:
        info = (parent / segment).lstat()
    except (OSError, ValueError):
        return None, None
    if segment in entries:
        return segment, info
    matches = []
    for candidate in entries:
        try:
            candidate_info = (parent / candidate).lstat()
        except OSError:
            continue
        if os.path.samestat(candidate_info, info):
            matches.append(candidate)
    if len(matches) == 1:
        return matches[0], info
    if len(matches) > 1:
        folded = unicodedata.normalize("NFD", segment).casefold()
        narrowed = [c for c in matches if unicodedata.normalize("NFD", c).casefold() == folded]
        if len(narrowed) == 1:
            return narrowed[0], info
    return None, None


def _resolve_symlink(root, rel, path, omitted, regular_files, dir_entries):
    is_config_link = rel == ".wbc.json" or (
        PurePosixPath(rel).parent == PurePosixPath(".")
        and unicodedata.normalize("NFD", rel).casefold() == ".wbc.json"
        and (root / ".wbc.json").is_symlink()
    )
    require(not is_config_link, "Configuration symlinks are unsupported: .wbc.json")
    name = PurePosixPath(rel).name
    require(not (name.startswith(".wbc-install-") and name.endswith(".tmp")),
            f"Unsupported symlink: {rel} (installation witness path)")
    try:
        link_text = os.readlink(path)
        link_text.encode("utf-8")
    except (OSError, UnicodeEncodeError) as error:
        raise Gap(f"Unsupported symlink: {rel} (unreadable link target)") from error
    require(link_text != "", f"Unsupported symlink: {rel} (empty link target)")
    require(not link_text.startswith("/"),
            f"Unsupported symlink: {rel} (absolute target: {link_text})")
    require(not link_text.endswith("/"),
            f"Unsupported symlink: {rel} (directory target: {link_text})")
    parts = list(PurePosixPath(rel).parent.parts)
    segments = [segment for segment in link_text.split("/") if segment != ""]
    require(bool(segments), f"Unsupported symlink: {rel} (invalid target: {link_text})")
    target_info = None
    for index, segment in enumerate(segments):
        is_last = index == len(segments) - 1
        if segment == ".":
            if is_last:
                target_info = root.joinpath(*parts).lstat() if parts else root.lstat()
            continue
        if segment == "..":
            require(bool(parts), f"Unsupported symlink: {rel} (external target: {link_text})")
            parts.pop()
            if is_last:
                target_info = root.joinpath(*parts).lstat() if parts else root.lstat()
            continue
        parent_rel = "/".join(parts)
        parent_path = root.joinpath(*parts) if parts else root
        entries = dir_entries.get(parent_rel)
        if entries is None:
            try:
                entries = set(os.listdir(parent_path))
            except OSError as error:
                raise Gap(f"Unsupported symlink: {rel} (dangling target: {link_text})") from error
        actual_name, info = _canonical_child_name(parent_path, entries, segment)
        if actual_name is None:
            raise Gap(f"Unsupported symlink: {rel} (dangling target: {link_text})")
        parts.append(actual_name)
        current_rel = "/".join(parts)
        require(parts[0] not in omitted,
                f"Unsupported symlink: {rel} (excluded target: {current_rel})")
        if not is_last:
            if stat.S_ISLNK(info.st_mode):
                _check_symlink_loop(path, rel, link_text)
                raise Gap(f"Unsupported symlink: {rel} (chained symlink: {link_text})")
            require(stat.S_ISDIR(info.st_mode),
                    f"Unsupported symlink: {rel} (non-directory parent in target: {link_text})")
        else:
            target_info = info
    require(bool(parts), f"Unsupported symlink: {rel} (directory target: {link_text})")
    target_rel = "/".join(parts)
    require(parts[0] not in omitted,
            f"Unsupported symlink: {rel} (excluded target: {target_rel})")
    require(target_rel != rel, f"Unsupported symlink: {rel} (cyclic symlink: {link_text})")
    if target_info is None:
        try:
            target_info = root.joinpath(*parts).lstat()
        except OSError as error:
            raise Gap(f"Unsupported symlink: {rel} (dangling target: {link_text})") from error
    if stat.S_ISLNK(target_info.st_mode):
        _check_symlink_loop(path, rel, link_text)
        raise Gap(f"Unsupported symlink: {rel} (chained symlink: {link_text})")
    require(not stat.S_ISDIR(target_info.st_mode),
            f"Unsupported symlink: {rel} (directory target: {target_rel})")
    require(stat.S_ISREG(target_info.st_mode),
            f"Unsupported symlink: {rel} (special-file target: {target_rel})")
    target_entry = regular_files.get(target_rel)
    require(target_entry is not None,
            f"Unsupported symlink: {rel} (uninventoried target: {target_rel})")
    return {
        "kind": "symlink",
        "link": link_text,
        "target": target_rel,
        "sha256": target_entry["sha256"],
        "mode": target_entry["mode"],
    }


def _root_omitted(root, language, entries):
    candidates = {".git"} | ({"target"} if language == "rust" else set())
    if project_environment(root) is not None:
        candidates.add(".venv-wbc")
    candidate_stats = []
    for candidate in candidates:
        try:
            folded = unicodedata.normalize("NFD", candidate).casefold()
            candidate_stats.append((folded, (root / candidate).lstat()))
        except OSError:
            continue
    omitted = set(candidates)
    for name in entries:
        if name in omitted or not candidate_stats:
            continue
        folded_name = unicodedata.normalize("NFD", name).casefold()
        matching = [info for folded, info in candidate_stats if folded == folded_name]
        if not matching:
            continue
        try:
            entry_info = (root / name).lstat()
        except OSError:
            continue
        if any(os.path.samestat(entry_info, info) for info in matching):
            omitted.add(name)
    return omitted


def inventory(root, language):
    root = Path(root)
    require(root.is_dir(), f"Project directory is missing: {root}")
    omitted = {".git"} | ({"target"} if language == "rust" else set())
    files, symlinks, specials, dir_entries = {}, [], [], {}
    def fail(error):
        raise error
    for directory, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        base = Path(directory)
        base_rel = "" if base == root else base.relative_to(root).as_posix()
        dir_entries[base_rel] = set(dirs) | set(names)
        if base == root:
            omitted = _root_omitted(root, language, dir_entries[""])
            dirs[:] = [name for name in dirs if name not in omitted]
            names = [name for name in names if name not in omitted]
        dirs.sort()
        names.sort()
        real_dirs = []
        for name in dirs:
            path = base / name
            rel = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                symlinks.append((rel, path))
            else:
                real_dirs.append(name)
        dirs[:] = real_dirs
        for name in names:
            path = base / name
            rel = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                symlinks.append((rel, path))
            elif stat.S_ISREG(info.st_mode):
                files[rel] = {"sha256": file_hash(path), "mode": stat.S_IMODE(info.st_mode)}
            else:
                specials.append(rel)
    resolved_links = {}
    for rel, path in sorted(symlinks, key=lambda item: item[0]):
        resolved_links[rel] = _resolve_symlink(root, rel, path, omitted, files, dir_entries)
    if specials:
        raise Gap(f"Unsupported special input: {sorted(specials)[0]}")
    files.update(resolved_links)
    return files


def _traversed_directories(root, rel, link_text, dir_cache):
    parts = list(PurePosixPath(rel).parent.parts)
    segments = [segment for segment in link_text.split("/") if segment != ""]
    traversed = []
    for index, segment in enumerate(segments):
        is_last = index == len(segments) - 1
        if segment == ".":
            continue
        if segment == "..":
            require(bool(parts), "Inputs changed while copying")
            parts.pop()
            continue
        if not is_last:
            parent_path = root.joinpath(*parts) if parts else root
            entries = dir_cache.get(parent_path)
            if entries is None:
                try:
                    entries = set(os.listdir(parent_path))
                except OSError as error:
                    raise Gap("Inputs changed while copying") from error
                dir_cache[parent_path] = entries
            actual_name, info = _canonical_child_name(parent_path, entries, segment)
            require(actual_name is not None and not stat.S_ISLNK(info.st_mode) and stat.S_ISDIR(info.st_mode),
                    "Inputs changed while copying")
            parts.append(actual_name)
            traversed.append("/".join(parts))
    return traversed


def copy_inputs(root, target, files, language):
    root, target = Path(root), Path(target)
    target.mkdir(parents=True)
    dir_cache = {}
    for name, entry in files.items():
        source = root / name
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            info = source.lstat()
        except OSError as error:
            raise Gap("Inputs changed while copying") from error
        if entry.get("kind") == "symlink":
            require(stat.S_ISLNK(info.st_mode), "Inputs changed while copying")
            try:
                live_link = os.readlink(source)
            except OSError as error:
                raise Gap("Inputs changed while copying") from error
            require(live_link == entry["link"], "Inputs changed while copying")
            for directory in _traversed_directories(root, name, live_link, dir_cache):
                (target / directory).mkdir(parents=True, exist_ok=True)
            os.symlink(live_link, destination)
        else:
            require(stat.S_ISREG(info.st_mode), "Inputs changed while copying")
            shutil.copy2(source, destination, follow_symlinks=False)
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
