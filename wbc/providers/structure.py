"""Bind the immediate resource directories, including empty directories."""


def directories(root, selection):
    parent = root / selection["scope"]["resources"]
    if not parent.is_dir():
        return []
    return sorted(p.relative_to(root).as_posix() for p in parent.iterdir()
                  if p.is_dir() and p != root / ".git")


def restore_directories(root, directories):
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)
