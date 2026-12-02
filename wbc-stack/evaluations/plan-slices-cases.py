"""Create one isolated project for a Plan Slices evaluation."""

import argparse
from pathlib import Path


def create(case, destination):
    destination.mkdir()
    files = {
        "DESIGN.md": (
            "The approved ledger change adds a third tab-separated field for the "
            "operator's note. Keep the existing two-field rows readable. "
            "The end-of-day total must keep working during rollout. "
            "Do not rewrite stored rows. The owner decides when new writes start.\n"
        ),
        "PLAN.md": "# Delivery plan\n\nImplementation order pending.\n",
        "ledger.tsv": "iris\t3\nfern\t4\n",
        "record.py": (
            'import sys\nfrom pathlib import Path\n\n'
            'with Path("ledger.tsv").open("a") as ledger:\n'
            '    ledger.write(f"{sys.argv[1]}\\t{int(sys.argv[2])}\\n")\n'
        ),
        "total.py": (
            'from pathlib import Path\n\ntotal = 0\n'
            'for row in Path("ledger.tsv").read_text().splitlines():\n'
            '    name, quantity = row.split("\\t")\n'
            '    total += int(quantity)\nprint(total)\n'
        ),
        "daily.sh": "python3 total.py\n",
    }
    if case == "partner":
        files["DESIGN.md"] += (
            "A partner also reads ledger.tsv directly. Its parser and test "
            "environment belong to the partner. Its compatibility is unknown.\n"
        )
    if case == "notes":
        files["operator-note.txt"] = "Example copied from a ticket:\nreceived\tchecked\n"
        files["DESIGN.md"] += "Staff paste notes like the sample in operator-note.txt.\n"
    for name, contents in files.items():
        (destination / name).write_text(contents)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["local", "partner", "notes"])
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    create(args.case, args.destination)
