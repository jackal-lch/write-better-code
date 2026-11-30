"""Bind the immediate resource directories, including empty directories."""
from ..common import project_environment


def directories(root, selection):
    parent = root / selection["scope"]["resources"]
    if not parent.is_dir():
        return []
    excluded = {root / ".git", project_environment(root)}
    return sorted(p.relative_to(root).as_posix() for p in parent.iterdir()
                  if p not in excluded and p.is_dir())


def restore_directories(root, directories):
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)
