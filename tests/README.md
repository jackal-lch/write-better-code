# Verification map

Run the controls from the repository root. See [CONTRIBUTING.md](../CONTRIBUTING.md)
for setup and commands. This directory contains durable controls, not retained
trial output. Fixtures and evidence are generated outside the product tree.

## Regression suites

| Files | Protects |
| --- | --- |
| `test_core.py`, `test_qualification.py` | Complete baselines, scoped exceptions, verdict precedence, freshness, and result presentation |
| `test_native.py` | Real Go/Rust checks, failures, build scopes, and unavailable tools; opt in with `WBC_NATIVE_TESTS=1` |
| `test_review.py`, `test_review_receipts.py` | Explicit review, schema/citation validation, admission, usage, and stale results |
| `test_process_cleanup.py` | Cancellation and cleanup of owned processes |
| `test_installation.py`, `test_project_skill.py` | Installation, removal, user edits, publication witnesses, and cross-state ownership |
| `test_codex.py`, `test_codex_worker.py` | Native protocol, continuation limits, delivery projection, parent lifetime, and cleanup |
| `test_d4_*.py` | Qualification-helper admission, binding, receipt, provider, and failure-oracle controls |

Protocol fixtures do not establish semantic accuracy or actual model receipt.
The `test_d4_*` names retain their milestone provenance. Their shared helpers are
still used by qualification regressions and reproduce historical controls; they
are not disposable campaign output.

## Executable verification helpers

| Entry point | Purpose |
| --- | --- |
| `check_docs.py` | Check local Markdown links and heading anchors offline |
| `package_smoke.py` | Build sdist and wheel; verify isolated installation, real tools, and synthetic review/native controls |
| `d5_installed_regressions.py` | Run the durable suite against an installed smoke wheel |
| `d6_adoption.py` | Rehearse reversible Go/Rust adoption with a supplied smoke installation and reference packs |
| `review_calibration.py` | Opt-in live semantic calibration; requires explicit bounds and usable usage evidence |
| `d4_native_stop_probe.py`, `d4_native_checker_probe.py` | Actual native scripted lifecycle controls with explicit fixture transport |

Other `d4_*.py` files supply shared transport, setup, binding, receipt, and bounded
trial-control functions. They are external QA helpers, not packaged product
runtime. Inspect their arguments and the qualified contracts before running a
native or paid control. Do not resume a stopped campaign or reset its allowance.
