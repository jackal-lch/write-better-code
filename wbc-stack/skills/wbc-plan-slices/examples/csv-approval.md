# Plan an approved CSV import

**Request.** Staff need to preview a CSV and approve exactly those bytes using a SHA-256 token. Keep the daily unattended import and the current ledger format. The owner will choose when to enable manual apply. What should land first?

**Observed baseline.** The daily job runs `python3 apply_csv.py rows.csv`. In the [existing writer](apply_csv.py), `apply(source)` opens the path and appends the parsed rows to the ledger. To replay from this example directory, use Python 3 and a POSIX shell. The subshell writes only to a new temporary directory.

```sh
(
  set -eu
  scratch=$(mktemp -d)
  cp apply_csv.py "$scratch/"
  cd "$scratch"
  printf 'name,units\npeach,2\n' > rows.csv
  python3 -c 'import hashlib, pathlib; print(hashlib.sha256(pathlib.Path("rows.csv").read_bytes()).hexdigest())'
  printf 'name,units\npear,9\n' > rows.csv
  python3 apply_csv.py rows.csv
  cat ledger.jsonl
)
```

The digest for the peach file is `563cfef6480a8212c6b81f662398c3cdbb97a52dbecfcd6a61b9d20c3e6b2d14`. The ledger contains `{"name": "pear", "units": 9}`. The daily importer has no approval contract. This observation shows what would happen if a new approval wrapper validated the file and then handed its path to the existing writer.

## Delivery plan

1. **Land read-only preview.** Staff can inspect a real input before any manual write becomes possible. Have the proposed `preview rows.csv` command display the peach row and the digest above. Start with a ledger containing a plum row. Compare its bytes before and after preview. Run the daily command on a separate fixture and confirm it still appends the peach row after plum. This step can ship on its own.
2. **Land manual apply behind the owner's enablement decision.** Parse and append from the same bytes that passed approval. A second open would let a replacement file supply unapproved rows. Exercise the proposed `apply rows.csv TOKEN` entry with the peach token. In a controlled test replace the path with pear immediately after digest verification. Require exactly the approved peach row to be appended, with plum preserved. Also supply an already changed file with the old token and require rejection with zero appends. Repeat the daily check. Enable manual apply after owner approval. To roll back, disable the manual entry and retain the ledger and daily job.

**Verification status.** The shell replay exercises today's importer. The preview, manual apply and compatibility checks above are acceptance criteria for the future implementation.
