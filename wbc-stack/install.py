"""Install the complete WBC Stack from this checkout."""

import argparse
import filecmp
import os
from pathlib import Path
import shutil
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent / "skills"
IGNORE = shutil.ignore_patterns(".DS_Store", "__pycache__", "*.pyc", "*.pyo")


def entries(directory):
    names = os.listdir(directory)
    return set(names) - IGNORE(directory, names)


def matches(source, destination):
    names = entries(source)
    if not destination.is_dir() or names != entries(destination):
        return False
    for name in names:
        left, right = source / name, destination / name
        if left.is_symlink() or right.is_symlink():
            if not (left.is_symlink() and right.is_symlink()
                    and left.readlink() == right.readlink()):
                return False
        elif left.is_dir():
            if not matches(left, right):
                return False
        elif (not right.is_file()
              or (left.stat().st_mode ^ right.stat().st_mode) & 0o111
              or not filecmp.cmp(left, right, shallow=False)):
            return False
    return True


def install(destination):
    if destination.is_relative_to(SOURCE):
        raise ValueError(f"Choose a destination outside {SOURCE}")
    skills = sorted(p for p in SOURCE.iterdir() if p.is_dir() and not p.name.startswith(".")
                    and p.name != "__pycache__")
    if not skills:
        raise ValueError(f"No skills found in {SOURCE}")
    missing = []
    for skill in skills:
        if not (skill / "SKILL.md").is_file():
            raise ValueError(f"Missing SKILL.md in {skill}")
        target = destination / skill.name
        if not os.path.lexists(target):
            missing.append(skill)
        elif not matches(skill, target):
            raise ValueError(f"Existing skill differs: {target}. Review or move it and retry.")

    if missing:
        destination.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".wbc-stack-", dir=destination) as staging:
            for skill in missing:
                shutil.copytree(skill, Path(staging) / skill.name, symlinks=True, ignore=IGNORE)
            for skill in missing:
                target = destination / skill.name
                try:
                    (Path(staging) / skill.name).rename(target)
                except OSError:
                    if not matches(skill, target):
                        raise
    print(f"WBC Stack ready in {destination}: " + ", ".join(skill.name for skill in skills))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Install in this project's .agents/skills")
    args = parser.parse_args()
    if args.project is None:
        destination = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    else:
        if not args.project.is_dir():
            parser.error(f"Project directory does not exist: {args.project}")
        destination = args.project / ".agents" / "skills"
    try:
        install(destination.resolve())
    except (OSError, ValueError) as error:
        sys.exit(f"WBC Stack install failed: {error}")


if __name__ == "__main__":
    main()
