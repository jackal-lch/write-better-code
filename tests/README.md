# Verification map

Run the controls from the repository root. See [CONTRIBUTING.md](../CONTRIBUTING.md)
for setup and commands. This directory contains durable controls, not retained
trial output. Fixtures and evidence are generated outside the product tree.

## Regression suites

| Files | Protects |
| --- | --- |
| `test_update.py` | Hosted commit pinning, package ownership, no-op checks, update failures, and opt-in real pip updates |
| `test_core.py`, `test_qualification.py` | Complete baselines, scoped exceptions, verdict precedence, freshness, and result presentation |
| `test_go_diagnostics.py` | Go vet JSON attribution, exit semantics, mixed findings, and incomplete analysis |
| `test_rust_diagnostics.py` | Exact Rust diagnostic attribution, unmapped failures, malformed output, and command fallback |
| `test_native.py` | Real Go/Rust checks, failures, build scopes, and unavailable tools; opt in with `WBC_NATIVE_TESTS=1` |
| `test_review.py`, `test_review_receipts.py` | Review without settings, repeated calls, advisory counters, schema and citation validation, and stale results |
| `test_process_cleanup.py` | Cancellation and cleanup of owned processes |
| `test_refresh.py` | Owned skill/hook refresh, interrupted recovery, publication collisions, and unchanged policy/state |
| `test_installation.py`, `test_project_skill.py` | Installation, removal, user edits, publication witnesses, and cross-state ownership |
| `test_codex_versions.py` | Exact inspected-version admission; unknown versions and prereleases stay blocked |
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
| `refresh_trial.py` | Rehearse two installed versions with real Go/Rust tools; verify skill/hook refresh and retained policy/state |
| `package_smoke.py` | Build the wheel from the sdist. Check document links in the extracted sdist and stack exclusion in both artifacts. Verify isolated installation, real tools, and synthetic review/native controls. |
| [go_structure_trial.py](go_structure_trial.py) | Run the Go CLI matrix with real ServeMux registrations, test discovery, exceptions and HTTP requests |
| [rust_structure_trial.py](rust_structure_trial.py) | Run the Rust CLI matrix with Cargo members, module and text inputs, feature selection and libtest discovery |
| `d5_installed_regressions.py` | Compare package files across the source, wheel and installation. Run the native-enabled suite against that wheel. |
| `d6_adoption.py` | Rehearse reversible Go/Rust adoption with a supplied smoke installation and reference packs |
| `go_lint_feasibility.py` | Offline Go vet plain/JSON, exit semantics, exact attribution, and mixed-output experiment; no model calls |
| `lint_feasibility.py` | Offline Rust lint selection and attribution experiment; compares real tools with unchanged WBC; no model calls |
| `real_case_assessment.py` | Reproduce pinned upstream assertion gaps and verification-selector drift; explicit external checkouts, no model calls |
| `review_calibration.py` | Opt-in live semantic calibration; requires explicit bounds and usable usage evidence |
| `d4_native_stop_probe.py`, `d4_native_checker_probe.py` | Actual native scripted lifecycle controls with explicit fixture transport |

Other `d4_*.py` files supply shared transport, setup, binding, receipt, and bounded
trial-control functions. They are external QA helpers, not packaged product
runtime. Inspect their arguments and the qualified contracts before running a
native or paid control. Do not resume a stopped campaign or reset its allowance.

## Offline lint experiment

The bounded [Rust experiment](lint_feasibility.py) retains its plan, fixtures,
commands, tool versions, outputs, and WBC results in a new external directory.
It makes no runtime edits and no model calls. Run it with Python 3.12 or later:

```sh
python3 tests/lint_feasibility.py --repo "$PWD" --evidence /absolute/new-lint-evidence
```

It runs 30 direct Clippy checks and five WBC checks. Source formatting and tool
scope probes also run. Each direct Clippy command has a 90-second deadline; WBC
uses its existing bounded command runner. Evidence directories cannot be reused.
The first run and its limits are recorded in the
[maintenance history](../docs/archive/MAINTENANCE-HISTORY.md#rust-lint-experiment).
This is an explicit feasibility control, not a default test-suite requirement or
a measurement of semantic-review accuracy.

The [Go experiment](go_lint_feasibility.py) uses the same explicit invocation form:

```sh
python3 tests/go_lint_feasibility.py --repo "$PWD" --evidence /absolute/new-go-lint-evidence
```

It runs 34 vet calls and five WBC checks, then nine synthetic stream controls.
Each direct vet call has a 60-second deadline. It does not enable new analyzers,
change product runtime, or call a model. JSON exit zero is not treated as proof of
no findings. Results and limits belong to the
[Go experiment record](../docs/archive/MAINTENANCE-HISTORY.md#go-vet-output-experiment).

## Installed integration refresh trial

Use an older installed CLI and a candidate CLI in separate environments. The older
skill template and hook runtime path must differ from the candidate. Run:

```sh
python3 tests/refresh_trial.py --old-cli /absolute/old-env/bin/wbc --new-cli /absolute/new-env/bin/wbc --evidence /absolute/new-refresh-evidence
```

The helper creates separate Go/Rust repos and state outside the product tree.
It verifies read-only update reporting, scoped refresh of existing hooks without
repeating `--host`, repeated-install identity,
real language checks, and owned removal. User policy, a retained-state marker,
and unrelated native configuration must remain unchanged. It queries the actual
Codex version for setup but starts no host session and makes no model calls.


## Historical test-quality controls

The [historical-case runner](real_case_assessment.py) uses local clones of
[google/uuid](https://github.com/google/uuid) and
[uuid-rs/uuid](https://github.com/uuid-rs/uuid). Both clones must contain the fixed
commits and parents pinned in the script. It reads Git objects without changing
the clones. It creates disposable source snapshots in a new external directory:

```sh
python3 tests/real_case_assessment.py --go-source /absolute/google-uuid --rust-source /absolute/rust-uuid --evidence /absolute/new-case-evidence
```

Python 3.12+, Go, and Rust/Cargo are required. Cargo may download dependencies;
the resulting lock file is retained and reused for the fixed snapshot. Each
native command has a 180-second deadline. Rust snapshots use separate build
directories. This is an opt-in experiment, not a default regression-suite step.
It makes no model calls and changes no product configuration or skills.

The 13 controls compare historical tests with independent contract checks, reject
partial Go fixes, and distinguish a stale selector's exit zero from completion of
the intended tests. The [development record](../docs/archive/MAINTENANCE-HISTORY.md#real-case-and-verification-guidance-assessment)
retains the initial build-isolation failure, corrected results, and limits.


For the assertion-drift follow-up, only the pinned Go clone is needed:

```sh
python3 tests/real_case_assessment.py --assertion-drift-only --go-source /absolute/google-uuid --evidence /absolute/new-assertion-evidence
```

This mode runs four native Go controls and four actual WBC CLI controls. It keeps
test names unchanged while weakening assertions, then checks evidence invalidation
and the distinction between deterministic success and full policy acceptance.
Only the test file changes during the WBC sequence; the known production defect
stays present. The project and WBC state remain external. No model call runs.
See the [assessment record](../docs/archive/MAINTENANCE-HISTORY.md#assertion-drift-and-wbc-acceptance-controls).


## Native controls for reviewer findings

The [review-finding runner](real_case_review_controls.py) reproduces a repeated-clock
assertion gap and a node-label cleanup gap in the pinned upstream cases. It has no
model calls. Supply the retained Cargo lock file from the historical-case run:

```sh
python3 tests/real_case_review_controls.py --go-source /absolute/google-uuid --rust-source /absolute/rust-uuid --rust-lock /absolute/retained/Cargo.lock --evidence /absolute/new-review-controls
```

The five native controls run offline with separate Cargo target directories and
180-second command deadlines. They distinguish assertion failures from setup
failures and preserve a plan, input hashes, receipts, and a manifest. These are
opt-in calibration controls, not additional WBC product checks. The
[blind-review record](../docs/archive/MAINTENANCE-HISTORY.md#real-case-blind-reviewer-trial)
separates completed judgments from the timeout and unrun repairs.


## Reviewer transport probe

The [transport probe](review_transport_probe.py) exercises actual Codex exec and
receipt hooks against a loopback-only scripted provider. It performs no model
inference, supplies no credentials, and cannot forward requests. Use an existing
isolated diagnostic home whose exact hooks already have normal native trust. The
home must contain no auth file or reference. Use the same Python executable that
registered its trusted hooks:

```sh
.venv/bin/python tests/review_transport_probe.py --review-home /absolute/trusted-review-home --evidence /absolute/new-transport-evidence
```

The default nine cases include complete responses, commentary, missing terminal
events, truncated streams, absent usage, and bounded HTTP/stream retries. Each
case has a 12-second outer deadline and at most two local HTTP attempts. Select
specific cases with `--cases` as shown by `--help`. The product parser reads the
unaltered stream; raw outputs and parser outcomes are retained without a research
notice filter. Synthetic token counters must not be added
to paid usage. The [assessment record](../docs/archive/MAINTENANCE-HISTORY.md#reviewer-transport-and-receipt-assessment)
separates measured host behavior from the unresolved live-stall cause.
