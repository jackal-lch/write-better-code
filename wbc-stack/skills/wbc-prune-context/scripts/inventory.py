#!/usr/bin/env python3
"""Inventory unstructured agent-facing instructions, rules, skills, and spec docs in any repo."""
import argparse
import json
from pathlib import Path
import sys


SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "target",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".tox",
    "vendor",
}

ROOT_INSTRUCTION_NAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "COPILOT.md",
    "CONVENTIONS.md",
    "CONTRIBUTING.md",
    "README.md",
    "CHANGELOG.md",
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
}

TEXT_SUFFIXES = {".md", ".mdx", ".mdc", ".txt", ".yaml", ".yml", ".rules"}


def classify_path(rel_posix: str, is_symlink: bool) -> str | None:
    parts = Path(rel_posix).parts
    if not parts:
        return None
    lower_parts = [p.lower() for p in parts]

    # Local agent/editor rule and skill trees
    if parts[0] in (".agents", ".claude", ".cursor", ".codex", ".windsurf"):
        return "local_agent_rules_and_skills"
    if rel_posix == ".github/copilot-instructions.md" or (
        len(parts) >= 2 and parts[0] == ".github" and parts[1] == "instructions"
    ):
        return "local_agent_rules_and_skills"

    # Root-level agent & contributor files
    if len(parts) == 1 and parts[0] in ROOT_INSTRUCTION_NAMES:
        return "root_instructions_and_guides"

    # Nested AGENTS.md / CLAUDE.md files inside subdirectories
    if parts[-1] in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules"):
        return "scoped_agent_instructions"

    # Historical archives & evaluations (kept separate so they are not blindly pruned)
    if any(p in ("archive", "archives", "evaluations", "evals") for p in lower_parts[:-1]):
        if Path(rel_posix).suffix.lower() in TEXT_SUFFIXES:
            return "historical_archives_and_evals"

    # Active specs / architecture / ADR / RFC docs
    if lower_parts[0] in ("docs", "doc", "adr", "adrs", "rfcs", "specs", "design"):
        if Path(rel_posix).suffix.lower() in TEXT_SUFFIXES:
            return "active_specs_and_docs"

    # Other markdown docs (e.g. tests/README.md, package guides, skill collections)
    if Path(rel_posix).suffix.lower() in (".md", ".mdc"):
        return "other_markdown_and_skills"

    return None


def scan_repo(repo_root: Path) -> dict:
    repo_root = repo_root.resolve()
    categories: dict[str, list[dict]] = {}
    symlinks: list[dict] = []

    def walk(directory: Path):
        try:
            entries = sorted(directory.iterdir(), key=lambda p: p.name)
        except OSError:
            return
        for entry in entries:
            name = entry.name
            if name in SKIP_DIRS or name.endswith(".egg-info"):
                continue
            rel = entry.relative_to(repo_root).as_posix()
            if entry.is_symlink():
                cat = classify_path(rel, is_symlink=True)
                if cat:
                    symlinks.append({
                        "path": rel,
                        "category": cat,
                        "target": str(entry.readlink()),
                    })
                continue
            if entry.is_dir():
                walk(entry)
                continue
            if not entry.is_file():
                continue
            cat = classify_path(rel, is_symlink=False)
            if not cat:
                continue
            raw = entry.read_bytes()
            lines = len(raw.decode("utf-8", errors="replace").splitlines())
            categories.setdefault(cat, []).append({
                "path": rel,
                "bytes": len(raw),
                "lines": lines,
            })

    walk(repo_root)

    summary = {}
    total_files = 0
    total_bytes = 0
    for cat in sorted(categories):
        rows = sorted(categories[cat], key=lambda r: (-r["bytes"], r["path"]))
        cat_bytes = sum(r["bytes"] for r in rows)
        total_files += len(rows)
        total_bytes += cat_bytes
        summary[cat] = {
            "files": len(rows),
            "bytes": cat_bytes,
            "entries": rows,
        }
    return {
        "repo": str(repo_root),
        "total_files": total_files,
        "total_bytes": total_bytes,
        "categories": summary,
        "symlinks": sorted(symlinks, key=lambda r: r["path"]),
    }


def render_human(report: dict) -> str:
    lines = [f"Repository: {report['repo']}"]
    for cat, data in report["categories"].items():
        lines.append(f"\n=== {cat} ({data['files']} files, {data['bytes']:,} bytes) ===")
        for row in data["entries"]:
            lines.append(f"  {row['bytes']:8,d} B  ({row['lines']:4d} L)  {row['path']}")
    if report["symlinks"]:
        lines.append(f"\n=== symlinks ({len(report['symlinks'])}) ===")
        for link in report["symlinks"]:
            lines.append(f"  {link['path']} -> {link['target']} [{link['category']}]")
    lines.append(f"\nTOTAL: {report['total_files']} files, {report['total_bytes']:,} bytes, {len(report['symlinks'])} symlinks")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."), help="Target repository root")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)
    if not args.repo.is_dir():
        parser.error(f"Repository directory does not exist: {args.repo}")
    report = scan_repo(args.repo)
    print(json.dumps(report, indent=2) if args.json else render_human(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
