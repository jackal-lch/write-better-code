"""Create disposable paired projects for the WBC Refine Idea evaluation."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys

STACK = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    root = parser.parse_args().destination.resolve()
    root.mkdir(parents=True, exist_ok=False)
    cases = json.loads(Path(__file__).with_suffix(".json").read_text())
    randomizer = random.Random(312)
    jobs = []
    for case in [*cases, cases[0]]:
        for arm in randomizer.sample(["context", "full"], 2):
            trial = "run-" + str(randomizer.randrange(100000, 999999))
            project = root / trial
            project.mkdir()
            subprocess.run([sys.executable, str(STACK / "install.py"),
                            "--project", str(project)], check=True)
            if arm == "context":
                skill = project / ".agents/skills/wbc-refine-idea/SKILL.md"
                metadata, separator, _ = skill.read_text().partition("\n---\n")
                if not separator:
                    raise ValueError("Missing skill metadata")
                skill.write_text(metadata + separator + "\n# Refine a product idea\n\n"
                                 "Read the relevant project context, then answer the user.\n")
            (project / "README.md").write_text(case["facts"] + "\n")
            for args in [("init", "-q"), ("add", "."), ("commit", "-qm", "Fixture")]:
                subprocess.run(["git", "-c", "user.name=Trial", "-c",
                                "user.email=trial@example.invalid", "-c",
                                "commit.gpgsign=false", *args], cwd=project, check=True)
            jobs.append(dict(project=trial, arm=arm, case=case["case"], prompt=case["request"]))
    (root / "jobs.json").write_text(json.dumps(jobs, indent=2) + "\n")


if __name__ == "__main__":
    main()
