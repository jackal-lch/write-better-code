"""Bind the immediate resource directories, including empty directories."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import tempfile

from ..common import excluded_subtree


def directories(root, selection):
    parent = root / selection["scope"]["resources"]
    if not parent.is_dir():
        return []
    language = "rust" if selection.get("profile") == "rust-cargo-library" else "go"
    return sorted(p.relative_to(root).as_posix() for p in parent.iterdir()
                  if not p.is_symlink() and p.is_dir() and not excluded_subtree(root, language, p))


def restore_directories(root, directories):
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)


def _outside_root(candidate, root_info):
    if root_info is None:
        return True
    try:
        probes = (Path(os.path.abspath(candidate)), candidate.resolve())
    except (OSError, RuntimeError):
        return False
    for probe in probes:
        for current in (probe, *probe.parents):
            try:
                if os.path.samestat(current.lstat(), root_info):
                    return False
            except OSError:
                continue
    return True


@contextmanager
def guidance_workspace(prefix, location=None, *, root=None):
    root_path = Path(root).resolve() if root is not None else None
    try:
        root_info = root_path.lstat() if root_path is not None else None
    except OSError:
        root_info = None
    state_dirs = [Path(location), Path(location).parent] if location is not None else []
    state_ancestors = list(Path(location).parents[1:]) if location is not None else []
    env_tmps = [Path(os.environ[k]) for k in ("TMPDIR", "TEMP", "TMP") if os.environ.get(k)]
    tmp_dirs = [*env_tmps, Path(tempfile.gettempdir()), Path("/var/tmp"), Path("/tmp")]
    root_parents = [root_path.parent] if root_path is not None else []
    schedules = (
        ((True, (*state_dirs, *tmp_dirs, *root_parents, *state_ancestors)),
         (False, (*state_dirs, *state_ancestors[:1], *tmp_dirs, *root_parents, *state_ancestors[1:])))
        if root_info is not None else
        ((False, (*state_dirs, *tmp_dirs, *state_ancestors)),)
    )
    work_dir = None
    for same_device, candidates in schedules:
        for candidate in candidates:
            try:
                info = candidate.stat()
            except OSError:
                continue
            if not os.path.isdir(candidate) or (same_device and info.st_dev != root_info.st_dev):
                continue
            if not _outside_root(candidate, root_info):
                continue
            try:
                work_dir = Path(tempfile.mkdtemp(prefix=prefix, dir=candidate)).resolve()
                break
            except OSError:
                continue
        if work_dir is not None:
            break
    if work_dir is None:
        raise OSError("No writable external temporary directory is available for structure guidance")
    try:
        yield work_dir
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
