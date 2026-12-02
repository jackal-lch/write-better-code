import csv
import json
import sys
from pathlib import Path

def apply(source):
    with Path(source).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    with Path("ledger.jsonl").open("a") as ledger:
        for row in rows:
            ledger.write(json.dumps({"name": row["name"], "units": int(row["units"])}) + "\n")

if __name__ == "__main__":
    apply(sys.argv[1])
