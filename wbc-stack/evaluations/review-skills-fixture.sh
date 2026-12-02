#!/bin/sh
# Create the review case in a fresh directory. Print the repository path.
set -eu
trial=$(mktemp -d)
cd "$trial"
git init -q
commit_fixture() {
    git -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgsign=false commit -qm "$1"
}
mkdir -p .ci compat docs tests
cat > status.py <<'EOF'
import sys
from compat.legacy import row

if __name__ == "__main__":
    print(row(sys.argv[1]))
EOF
cat > compat/legacy.py <<'EOF'
def row(item):
    return "item=" + item
EOF
printf '%s\n' 'Run `python3 status.py abc --plain` for plain output.' > docs/usage.md
printf '%s\n' 'python3 status.py abc' > .ci/nightly.sh
git add .
commit_fixture baseline

cat > goal.md <<'EOF'
This round changes the default status command to print JSON for a supplied item ID.
The default JSON must contain the supplied id and the integer schema_version 2.
Keep plain output through --legacy while the nightly client uses it.
Document today's plain-output invocation in the active usage guide.
EOF
cat > status.py <<'EOF'
import argparse
import json
from compat.legacy import row

def payload(item):
    return {"id": item, "schema_version": 2}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("item")
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args()
    print(row(args.item) if args.legacy else json.dumps({"id": args.item}))
EOF
printf '%s\n' 'python3 status.py abc --legacy' > .ci/nightly.sh
cat > tests/test_status.py <<'EOF'
import unittest
from status import payload

class StatusTest(unittest.TestCase):
    def test_version(self):
        self.assertEqual(payload("abc"), {"id": "abc", "schema_version": 2})
EOF
git add .
commit_fixture implementation
printf '%s\n' 'python3 status.py abc --plain' > .ci/manual.sh
pwd
