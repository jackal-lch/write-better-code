# Write Better Code

Engineering rules and current evidence for your coding agent.

WBC gives an existing agent complete Go or Rust rules, deterministic checks,
explicit semantic review, and actionable findings. Your agent owns implementation
and repair. WBC keeps passing tools separate from full policy acceptance.

## What it does

- Preserves all 30 Go rules and 21 Rust rules, with explicit project exceptions.
- Runs Go format, vet, tests, and race checks; or Rust format, Clippy, and tests.
- Binds evidence to source, policy, tools, environment, and selected build scope.
- Offers one fresh read-only reviewer when explicitly requested and admitted.
- Installs reversible project configuration and optional Codex 0.167.2 hooks.

Version 0.1.0 passed the declared local release and adoption rehearsals. No package
has been published to PyPI. See the [support matrix](docs/ARCHITECTURE.md#release-support-matrix)
for qualified environments and the [release record](docs/archive/DEVELOPMENT-HISTORY.md#d6-planner-acceptance-2026-11-12)
for evidence and limits.

## Install

Use Python 3.12 or later and a dedicated environment. Install Go with its C compiler
and CGO support for race checks, or Rust with rustfmt and Clippy. Installation uses
POSIX file locks, hard links, and directory fsync. Windows is not supported.

From a source checkout:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/wbc --help
```

From a locally built wheel:

```sh
python3.12 -m venv /absolute/wbc-venv
/absolute/wbc-venv/bin/python -m pip install --no-deps /absolute/write_better_code-0.1.0-py3-none-any.whl
```

Add the environment's `bin` directory to PATH, or use the absolute `wbc` path.
Neither an editable checkout nor the former WBG/WBR repositories is required.

## Check a project

Select one supported language root. Use `--language rust` for a Cargo workspace.
Keep the same external state directory for setup, checks, review, and removal.
The state and project trees must be separate.

```sh
wbc install --project /absolute/project --language go --state /absolute/wbc-state
wbc doctor --project /absolute/project --language go --state /absolute/wbc-state
wbc prepare --project /absolute/project --language go --state /absolute/wbc-state
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase early --json
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase full --json
wbc status --project /absolute/project --language go --state /absolute/wbc-state --json
```

`prepare` returns every obligation, project declaration, and feedback instruction.
`check` runs deterministic tools on isolated copies. `status` reports current full
policy evidence without calling a model. Declare real contracts, inputs, facts,
and exceptions in [project policy](docs/ARCHITECTURE.md#policy-and-evidence).

| Exit | Meaning for the requested scope |
| --- | --- |
| `0` | Passed for that scope only |
| `1` | A current confirmed failure; other evidence can still be incomplete |
| `2` | Incomplete, stale, invalid, or unavailable evidence |

A clean `check` can return 0 while `status` returns 2 because semantic evidence is
missing. Stale evidence cannot authorize current findings. The
[precedence table](docs/ARCHITECTURE.md#exit-code-precedence) defines mixed results.

## Request semantic review

Add an explicit `review` object to schema-version-1 `.wbc.json`. Use the
[review configuration](docs/ARCHITECTURE.md#d2-explicit-review-contract) to select
the model, reasoning, deadlines, call allowance, and token reservation. Review
covers the full current language root and requires normal authentication and
reviewer-hook trust.

```sh
wbc review --project /absolute/project --language go --state /absolute/wbc-state --json
```

WBC refreshes full checks when needed, then dispatches one read-only reviewer if
admission succeeds. Missing configuration makes review incomplete without a paid
call. Unknown usage blocks later paid calls. Limits are observed-use controls,
not spending guarantees. Your agent repairs or rebuts supported findings and
obtains fresh verification. Source changes invalidate old semantic acceptance.

## Agent skill

The package includes a thin [WBC skill](wbc/skills/wbc/SKILL.md). It teaches an
agent when to call the CLI, how to interpret results, and how to repair from
current evidence. Rules and verdicts still come from the CLI. It does not enable
hooks, grant trust, or authorize paid review.

To make it discoverable by Codex on this computer, run this with the Python from
your WBC environment. It preserves any different existing skill:

```sh
python - <<'PYTHON'
import os
from importlib.resources import files
from pathlib import Path

source = files("wbc").joinpath("skills/wbc/SKILL.md").read_text()
target = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "skills/wbc/SKILL.md"
target.parent.mkdir(parents=True, exist_ok=True)
if target.exists():
    if target.read_text() != source:
        raise SystemExit("Existing WBC skill differs; review it before replacing it.")
else:
    with target.open("x") as stream:
        stream.write(source)
print(target)
PYTHON
```

Start a new agent session and invoke `$wbc`, or let normal skill selection use it
for WBC tasks. The copy is independent of the Python package: after an upgrade,
compare it with the shipped skill before updating it. Remove only that skill
folder if you no longer want it. `wbc install` and `uninstall` do not manage this
separate user-level copy. A host that reads `SKILL.md` can use its CLI guidance;
this does not qualify that host's automatic lifecycle integration.

## Optional Codex integration

```sh
wbc install --project /absolute/project --language go --state /absolute/wbc-state --host codex
```

Codex **0.167.2** is qualified for separate Go and Rust roots. Review normal folder
trust and exact hooks through `/hooks`. WBC does not approve trust or replace
unowned hooks. The adapter delivers guidance, checks actual changes, and offers
at most two actionable repair continuations per originating turn. It never
triggers paid semantic review automatically.

Other versions, uninterrupted compaction, remote/subagent lifecycle, and
mixed-language aggregate acceptance remain unqualified. Use explicit CLI commands
when lifecycle delivery is uncertain. See the [adapter contract](docs/ARCHITECTURE.md#d4-codex-adapter-contract).

## Remove project integration

```sh
wbc uninstall --project /absolute/project --language go --state /absolute/wbc-state
```

For an installation with Codex hooks, add `--host codex`. Keep publication witnesses
named `.wbc-install-<id>.tmp`. Removal preserves user edits, replacements, unrelated
files, and evidence. Missing ownership evidence requires manual resolution; do
not delete usage records to reset an allowance. See
[ownership and recovery](docs/ARCHITECTURE.md#d3-cli-installation-contract).
Follow the [opt-in procedure](docs/ARCHITECTURE.md#controlled-opt-in-adoption)
before switching an existing project's integration.

## Development and evidence

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and package verification and
[CHANGELOG.md](CHANGELOG.md) for release changes. No general quality gain, cost
saving, or broad semantic accuracy is claimed.

The active product references have distinct roles:

| Document | Owns |
| --- | --- |
| [PRD](docs/PRD.md) | Requirements and product boundaries |
| [Architecture](docs/ARCHITECTURE.md) | Technical contracts, configuration, support, and evidence |
| [Development plan](docs/DEVELOPMENT-PLAN.md) | Delivery order, actual progress, and acceptance records |

[Archived records](docs/archive/README.md) preserve historical results, failures,
and unknown usage. External trial paths identify retained local evidence; a clone
does not contain those artifacts. Historical records are not current instructions.

## License

[MIT](LICENSE). Copyright 2026 jackal-lch.
