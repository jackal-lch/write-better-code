# A paused queue still displays 8

The operator reports, “I paused the night queue, but when I open it again it says 8.” The fixture contract gives a paused queue zero capacity. An unset queue has capacity eight. A configured queue keeps its saved limit.

Run from this example directory with Python 3 and a POSIX shell. Use a temporary copy of the [starting CLI](queues.py). Each CLI invocation opens the store again. The shell function compares the actual display against the contract and returns a nonzero status on a mismatch.

```sh
work=$(mktemp -d)
cp queues.py "$work/queues.py"
cd "$work"
replay() {
    python3 queues.py pause night &&
    python3 queues.py set day 3 &&
    python3 -c 'import json; print(json.load(open("queues.json")))' &&
    night=$(python3 queues.py show night) &&
    day=$(python3 queues.py show day) &&
    new=$(python3 queues.py show new) &&
    printf 'night=%s day=%s new=%s\n' "$night" "$day" "$new" &&
    test "$night/$day/$new" = '0/3/8'
}
replay
```

The store contains zero for night and three for day. The display prints `night=8 day=3 new=8`. The comparison exits 1. Saving and reopening worked. In the show branch, `settings.get(name) or 8` selects the default for a stored zero. Restrict the default to an absent key and repeat the same check in the same shell.

```sh
python3 - <<'PY'
from pathlib import Path
path = Path("queues.py")
old = "settings.get(name) or 8"
source = path.read_text()
assert source.count(old) == 1
path.write_text(source.replace(old, "settings.get(name, 8)"))
PY
replay
```

| Action and condition | Expected | Before | After | Evidence |
| --- | ---: | ---: | ---: | --- |
| Reopen paused night queue | 0 | 8 | 0 | Stored zero and output from `show night` |
| Reopen configured day queue | 3 | 3 | 3 | Stored three and output from `show day` |
| Show unset queue | 8 | 8 | 8 | No stored entry and output from `show new` |

The second comparison exits 0. The fix restores the paused display and preserves the default. This run covers the local CLI and its JSON store.
