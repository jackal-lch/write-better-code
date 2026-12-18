# Verification map

Run controls from the repository root; keep generated fixtures and trial
evidence outside this tree. See [CONTRIBUTING.md](../CONTRIBUTING.md#setup) for
standard `unittest` commands (`test_*.py` docstrings describe each suite).

Protocol tests use synthetic transports and do not prove semantic accuracy or
native model receipt. `test_d4_*` and `d4_*.py` are shared qualification
regressions and helpers, not packaged runtime.

## Executable verification helpers

- `check_docs.py`: offline local Markdown link and anchor check (also enforced in `test_repo_guards.py`).
- `package_smoke.py`: builds wheel from sdist, verifies `wbc-stack` exclusion, isolated install, real tools, and synthetic review/native controls.
- `d5_installed_regressions.py`: runs native-enabled `tests/` against an installed smoke wheel.
- [go_structure_trial.py](go_structure_trial.py) / [rust_structure_trial.py](rust_structure_trial.py): real Go ServeMux and Rust Cargo structure profile matrices.
- `d6_adoption.py`, `go_lint_feasibility.py`, `lint_feasibility.py`, `real_case_assessment.py`, `review_calibration.py`, `d4_native_*.py`: opt-in offline or bounded qualification helpers; inspect `--help` before running.

## Installed integration refresh trial

Exercise an existing repo upgrade across two separate CLI environments:

```sh
python3 tests/refresh_trial.py --old-cli /absolute/old-env/bin/wbc --new-cli /absolute/new-env/bin/wbc --evidence /absolute/new-refresh-evidence
```

No host session or model calls run; user policy, unrelated hooks, and state are preserved.

## Reviewer transport probe

Opt-in live transport probe (requires explicit `--model`, `--evidence`, and `--allow-live-probe`):

```sh
python3 tests/review_transport_probe.py --project /absolute/project --language go --state /absolute/state --evidence /absolute/new-probe-dir --model MODEL --allow-live-probe
```
