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

## Update an existing installation

Finish active WBC checks and reviews before replacing the package. Update the
source checkout to the desired revision. Use `git pull --ff-only` only after that
revision is available on your remote. Keep the same Python environment and
external evidence state used by the existing project integration.

Reinstall from that checkout with the environment's Python:

```sh
/absolute/wbc-venv/bin/python -m pip install --force-reinstall --no-deps /absolute/write-better-code
/absolute/wbc-venv/bin/python -m wbc --help
```

For a wheel installation, replace the checkout path with the new wheel path.
Local builds can share version `0.1.0`, so use `--force-reinstall`; the version
number alone does not identify the runtime. There is no published PyPI update.
An editable install already reads its source checkout; update that checkout and
refresh the editable installation if its packaging configuration changes.

This diagnostic update leaves the packaged project skill, hook definitions, and
installer unchanged. Existing project-local installations need no `uninstall` or
`install` when the environment path and project bindings stay the same. If an
upgrade changes the packaged skill or moves the runtime, follow the owned
[removal procedure](#remove-project-integration), then reinstall with the original
project, language, and state. Preserve project policy, ownership witnesses, and
usage records. Do not delete state to remove a stale verdict or reset an allowance.

Verify each opted-in project with its original bindings. Replace `go` with `rust`
for a Cargo root:

```sh
/absolute/wbc-venv/bin/python -m wbc doctor --project /absolute/project --language go --state /absolute/wbc-state
/absolute/wbc-venv/bin/python -m wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase full --json
/absolute/wbc-venv/bin/python -m wbc status --project /absolute/project --language go --state /absolute/wbc-state --json
```

Changed runtime bytes make prior evidence stale. Fresh deterministic checks do
not refresh semantic acceptance; request review explicitly when needed. A status
exit of 2 for missing semantic evidence is expected after a clean tool-only check.
A WBC upgrade does not qualify a new Codex version. Use explicit CLI operations
when native lifecycle support is unavailable; see the
[support matrix](docs/ARCHITECTURE.md#release-support-matrix).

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

## Project agent skill

`wbc install` publishes the packaged [WBC skill](wbc/skills/wbc/SKILL.md) only in
the selected project:

```text
project/
├── .wbc.json
└── .agents/skills/wbc/SKILL.md
```

Keep the `.wbc-install-*.tmp` ownership witnesses beside the installed files.
The skill includes the project's root, language, and external state. The agent
uses that binding when calling WBC. Treat generated bindings and ownership
witnesses as local installation files, not a portable template for another
checkout; install separately there. No global skill is installed. Other projects
remain unchanged. Start the agent
in this project; a compatible agent can discover the skill and use WBC itself.
You describe the development task rather than manually driving each CLI step.
For Codex, the skill is also available as `$wbc`. Skill discovery still depends on
the host and does not establish automatic lifecycle support for other agents.

`doctor` checks the owned project skill. `uninstall` removes it only when identity,
bytes, and permissions match. Existing unowned skills, edits, replacements, and
symlink directories are preserved and reported as incomplete. After a packaged
skill change, remove the old owned integration and reinstall. Legacy CLI-only
installations can add the skill by repeating `install` with the original state.
The installer leaves skill directories and unrelated files in place.

The skill delegates rules and verdicts to the CLI. It does not enable hooks,
grant trust, or authorize paid review.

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
