# Write Better Code

WBC helps an existing coding agent follow language-specific engineering rules
through guidance, deterministic checks, explicit semantic review, and current
evidence. The coding agent owns implementation and repair.

## Current CLI slice

WBC provides `prepare`, early/full `check`, explicit `review`, and `status` for
Go or Rust roots. It requires Python 3.12+ and the selected language tools.

```sh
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
commands and native host integration remain later milestones. The opt-in live
calibration script is separate and must not bypass unknown usage or prior limits.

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
