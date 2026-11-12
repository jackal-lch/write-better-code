# Write Better Code

WBC helps an existing coding agent follow language-specific engineering rules
through guidance, deterministic checks, explicit semantic review, and current
evidence. The coding agent owns implementation and repair.

## Local release 0.1.0

D1–D6 passed planner acceptance within their declared scopes. The local release
and Go/Rust adoption rehearsals are complete. No public package publication or
real-project integration change was performed. See the
[release acceptance](docs/DEVELOPMENT-PLAN.md#d6-planner-acceptance-2026-11-12)
and [support matrix](docs/ARCHITECTURE.md#release-support-matrix).

WBC provides `prepare`, early/full `check`, explicit `review`, `status`, and
reversible CLI installation for Go or Rust roots. It requires Python 3.12+ and the selected language tools.

```sh
python3 -m wbc install --project /absolute/project --language go
python3 -m wbc doctor --project /absolute/project --language go
python3 -m wbc prepare --project /absolute/project --language go
python3 -m wbc check --project /absolute/project --language go --phase full --json
python3 -m wbc status --project /absolute/project --language go --json
```

Use `--language rust` for Cargo. Keep `--state` outside the project tree.
Clean tools can return 0 while full policy remains incomplete. `status` returns 2
for missing semantic evidence, or 1 for a current confirmed failure.
See the [callable contract](docs/ARCHITECTURE.md#d1-implemented-callable-contract)
for configuration, supported layouts, evidence, and limits.

`review` needs explicit model and allowance configuration. It refreshes full
checks when needed and uses one fresh read-only reviewer. See the
[review contract](docs/ARCHITECTURE.md#d2-explicit-review-contract) for configuration,
usage blocking, and cancellation. D2 passed its declared local and narrow live
controls; see the [actual D2 results](docs/DEVELOPMENT-PLAN.md#d2-completion-2026-11-12).
Historical unknown usage remains unknown. These controls do not establish general
semantic accuracy or quality/cost gains.

Run protocol regressions with `python3 -m unittest discover -s tests -v`.
Run real language checks with
`WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v`.
Set `WBC_KEEP_TRIALS=1` to retain native fixtures and evidence outside this tree.
Run `python3 tests/package_smoke.py` to build and exercise an isolated wheel.
The regression and package smoke commands make no paid model calls. Installation
uses `.wbc.json` and external ownership state. See the
[installation contract](docs/ARCHITECTURE.md#d3-cli-installation-contract) for
removal, recovery, and user-edit protection. `uninstall` uses the same project,
language, and state arguments. Keep the `.wbc-install-<id>.tmp` ownership witness
created by installation. Missing identity evidence or a replaced configuration
requires manual resolution. Doctor readiness does not prove policy conformance.
The Codex adapter is qualified for Codex **0.167.2** within the declared D4 scope.
Go and Rust use separate supported roots. D5 product qualification passed within
its declared scope. D6 passed planner acceptance for the local release and adoption
rehearsals. The development plan records the evidence. Use
`wbc install --project /absolute/project --language go --host codex` to add
project hooks for the inspected Codex 0.167.2 interface. Review the project and
exact definitions through normal Codex trust and `/hooks`. WBC does not approve
trust. Existing unowned `.codex/hooks.json` files are preserved and require manual
resolution or CLI-only use. Keep each hook file's publication witness.
See the [adapter contract](docs/ARCHITECTURE.md#d4-codex-adapter-contract) and
[D4 evidence and limits](docs/DEVELOPMENT-PLAN.md#d4-implementation-and-qualification-2026-11-12).
Native timing, finding delivery, and same-agent repair have qualified evidence.
Uninterrupted compaction, other host versions, remote/subagent lifecycle, and
mixed-language aggregate acceptance remain unqualified. Use `prepare`, early/full
`check`, `status`, and explicit `review` when lifecycle delivery is unsupported or
uncertain. Full policy acceptance still needs current semantic evidence.
The opt-in live calibration script is separate and must not bypass unknown usage
or prior limits.


Install the delivered wheel in a dedicated environment. The release artifact and
checksum are indexed in the [D6 record](docs/DEVELOPMENT-PLAN.md#d6-implementation-2026-11-12).

```sh
python3.12 -m venv /absolute/wbc-venv
/absolute/wbc-venv/bin/python -m pip install --no-deps /absolute/write_better_code-0.1.0-py3-none-any.whl
/absolute/wbc-venv/bin/python -I -c 'import importlib.metadata, wbc; print(importlib.metadata.version("write-better-code"), wbc.__version__, wbc.__file__)'
```

Use `/absolute/wbc-venv/bin/wbc` for the commands below, or add that `bin` directory
to PATH. No editable checkout or sibling WBG/WBR package is required. Python 3.12+
is the package requirement. POSIX file locks, hard links, and directory fsync are
required for installation. The qualified environment and language tools are in
the [support matrix](docs/ARCHITECTURE.md#release-support-matrix).

```sh
wbc prepare --project /absolute/project --language go --state /absolute/wbc-state --json
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase early --json
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase full --json
wbc review --project /absolute/project --language go --state /absolute/wbc-state --json
wbc status --project /absolute/project --language go --state /absolute/wbc-state --json
wbc doctor --project /absolute/project --language go --state /absolute/wbc-state --json
wbc uninstall --project /absolute/project --language go --state /absolute/wbc-state --json
```

Review needs an explicit policy and normal reviewer-hook trust. Copy the
[review configuration](docs/ARCHITECTURE.md#d2-explicit-review-contract) into the
project's schema-version-1 `.wbc.json` under `review`. Its review scope is the
full current language root. Declare real contracts, inputs, facts, and exceptions
with the [policy fields](docs/ARCHITECTURE.md#policy-and-evidence).
Do not copy an example exception without a project reason. Missing facts stay
unknown. A missing review configuration returns incomplete without a paid call.
The agent reads findings, repairs code or supplies checkable rebuttal evidence,
and runs fresh full checks and requested review. Source edits invalidate old
semantic acceptance. `status` makes no model call. Exit 1 means a confirmed current
failure; exit 2 means incomplete with no confirmed current failure; exit 0 proves
only the requested scope. [The precedence table](docs/ARCHITECTURE.md#exit-code-precedence)
owns mixed results.

Keep the same external `--state` for setup, operation, and removal. Retain its
journals and project publication witnesses. Removal preserves edited or replaced
files and returns 2. Inspect the exact paths, restore an in-place edit only when
appropriate, or resolve the file manually. Do not remove evidence or usage to
reset an allowance. See [ownership and recovery](docs/ARCHITECTURE.md#d3-cli-installation-contract).
For an existing project, follow the [controlled transition](docs/ARCHITECTURE.md#controlled-opt-in-adoption)
before changing any integration. No real project is opted in by this release.

## Coding documents

These three documents are the active product references:

| Document | Owns |
| --- | --- |
| [PRD](docs/PRD.md) | Product purpose, requirements, behavior, scope, and constraints |
| [Architecture](docs/ARCHITECTURE.md) | Technical responsibilities, provider boundaries, evidence, and result contracts |
| [Development plan](docs/DEVELOPMENT-PLAN.md) | Delivery order, dependencies, completion criteria, and actual milestone status |

Use the development plan for current progress. Design text does not prove that a
capability is implemented or qualified.

## Historical evidence

[The archive](docs/archive/README.md) retains earlier proposals, decisions, research,
and trial reports. Read it when a task needs rationale or original evidence.
Archived recommendations do not add requirements or define the current work order.

Keep current product knowledge in the three coding documents. Update the document
that owns a change. Do not create a competing plan or decision file for each turn.
Agent-specific working instructions are in [AGENTS.md](AGENTS.md).
