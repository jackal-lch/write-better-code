"""Check repository Markdown links and GitHub-style heading anchors offline."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


def anchors(text):
    counts = {}
    result = set()
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if fenced or not re.match(r"^#{1,6} ", line):
            continue
        heading = re.sub(r"\s+#+\s*$", "", line.lstrip("# "))
        slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(slug + (f"-{count}" if count else ""))
    return result


def main():
    root = Path(__file__).resolve().parents[1]
    errors = []
    count = 0
    documents = [root / name for name in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "AGENTS.md")]
    documents += sorted((root / "docs").rglob("*.md"))
    documents += sorted((root / "tests").rglob("*.md"))
    documents += sorted((root / "wbc/skills").rglob("*.md"))
    documents += sorted((root / "wbc-stack").rglob("*.md"))
    for source in documents:
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", source.read_text()):
            target = target.strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            path = source.parent / unquote(parsed.path) if parsed.path else source
            if not path.is_file():
                errors.append(f"{source.relative_to(root)}: missing {target}")
            elif parsed.fragment and unquote(parsed.fragment) not in anchors(path.read_text()):
                errors.append(f"{source.relative_to(root)}: missing anchor {target}")
            count += 1
    for error in errors:
        print(error)
    print(f"Checked {count} local links and anchors; {len(errors)} errors.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
