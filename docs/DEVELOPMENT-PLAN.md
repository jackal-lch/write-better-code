# Product development plan

Date: 2026-11-20

WBC has completed D0–D6 within their declared acceptance scopes. Later maintenance
is implemented as listed below. The methodology adoption assessment is closed.
Stages 1 through 6 of the repository structure refactor are complete for the
tested explicit CLI scope. Five of six original pairs completed. A separate
Go first-resource session closed the remaining observation. The
[installed profile verification](#installed-profile-verification) records the
subsequent provider fixes and repair checks.

The [PRD](PRD.md) owns requirements. The [architecture](ARCHITECTURE.md) owns
technical contracts and the support matrix. This document owns delivery status.
Completed records belong in the [archive](archive/README.md); their old proposals
and next steps are not current requirements.

## Delivery map

| Delivered scope | Evidence |
| --- | --- |
| D0–D6: CLI, complete Go/Rust baselines, review, installation, Codex integration, and local release | [Development history](archive/DEVELOPMENT-HISTORY.md) |
| Project-local agent skill | [Skill verification](archive/MAINTENANCE-HISTORY.md#project-local-agent-skill) |
| Go and Rust diagnostic attribution | [Go](archive/MAINTENANCE-HISTORY.md#go-diagnostic-attribution-implementation), [Rust](archive/MAINTENANCE-HISTORY.md#rust-diagnostic-attribution-implementation) |
| Hosted package updates | [Update verification](archive/MAINTENANCE-HISTORY.md#hosted-package-update) |
| Codex 0.169.0 deterministic compatibility | [Native controls](archive/MAINTENANCE-HISTORY.md#codex-01690-compatibility) |
| Owned skill and hook refresh | [Refresh verification](archive/MAINTENANCE-HISTORY.md#owned-integration-refresh) |
| Reviewer host-advisory handling and failure diagnostics | [Parser verification](archive/MAINTENANCE-HISTORY.md#reviewer-host-advisory-and-diagnostic-fix) |

## Accepted release

The accepted D6 wheel is `write_better_code-0.1.0-py3-none-any.whl`, with SHA-256
`061e4b03ccb1b032f075e69636ecef8b5b5570b22779872111f8fa203f8ad8c6`.
Its evidence root is
`/Users/jackal-work/Developer/.wbc-evaluations/d6-release-v1-20261112`.
Later source changes do not replace that accepted artifact.

MIT licensing and publication metadata are present. The GitHub repository remains
private. No public package or release tag has been published, and no real project
was migrated by the adoption rehearsals. See the
[release support matrix](ARCHITECTURE.md#release-support-matrix) for qualified scope.
Codex 0.169.0 deterministic lifecycle trials do not requalify full real-model
lifecycle receipt, interpretation, or uninterrupted compaction.

## Fresh project configuration

First installation now publishes the expanded schema 2 policy for Go or Rust.
Isolated wheel installs produced both templates. Real Go and Rust projects
passed installation, preparation, full checks, repeat installation, and removal.
The prepared policies included 30 Go rules and 21 Rust rules. Installation
regressions cover existing policy and recovery of the previous template.

## Default coding-agent review

The packaged skill, CLI preparation guidance, and Codex feedback instruct the
coding agent to review each code or test iteration, including repairs. The agent
records its verdict and evidence in the session. A fresh installation omits the
independent reviewer. Default status evaluates full deterministic checks. A
retained independent review attempt for the current inputs selects full-policy
status. In a Go project with its existing two-field policy, the old CLI passed
all four checks and returned 2 from status for missing independent review.
The corrected CLI passed the same checks and returned 0 from status.

## Explicit subscription review

Explicit review now uses the existing Codex CLI without a project review object,
call or token reservations, a ledger check or diagnostic hook setup. Existing
model and runtime overrides remain optional. Usage is per call and informational.
A matching retained attempt still selects full-policy status.

The [review controls](../tests/test_review.py) cover absent settings, partial
overrides, repeated reviews, damaged legacy state, incomplete counters and
wrong request identities. A disposable Go project with no policy ran twice
through Codex CLI 0.177.4 in the same external state. Both calls returned valid
reports. The second cleared the weak-test finding and left API history and scan
evidence unresolved. These observations cover reviewer execution only.
They do not qualify native lifecycle integration or other reviewer transports.

## Methodology adoption decision

Keep the existing WBC skill, complete rule baselines, reviewer prompt, and CLI
responsibilities. Do not add a pstack-style skill suite, verification-skill
generator, automatic repeat review, or application QA workflow from this study.
The proposed skill clarification was withdrawn because added value was unmeasured.

WBC supplies rules, deterministic checks, explicit semantic review, and evidence
validity. The coding agent owns implementation and repair. Project tools own
application verification. A feature map or history-led correction task needs a
concrete project gap; reference workflows alone do not authorize new duties.

### Completed result and product decision

The selected Go trial showed that existing review could identify weak timestamp
assertions and support model-written repairs. Repaired tests accepted correct
code and rejected the historical defect through assertions. The first review
missed a cleanup gap; an identical repeat found it. The second generated repair
also passed the independent cleanup control.

This is narrow feasibility evidence, not a general accuracy rate, added-skill
benefit, or proof that automatic repeat review is useful. Seven native scoring
executions matched their expected outcomes. Four model calls used 268,321 tokens
with complete receipts. Combined known research usage is 711,016 tokens plus two
historical unresolved requests. The research exception did not change product
admission. See the [complete trial](archive/MAINTENANCE-HISTORY.md#authorized-live-review-to-repair-trial).

### Assessment closure

The assessment is closed. Unrun instruction comparisons, the incomplete Rust
comparison, and application-verification studies remain deferred, not passed or
release blockers. The earlier parser fix and durable regression controls remain.
Historical evidence and unknown usage are preserved outside product trees.

## Repository structure refactor

The target is a mandatory language baseline plus a separately versioned,
opt-in repository structure ruleset. See the
[requirement](PRD.md#repository-structure-rules) and the
[policy, file layouts, and command results](ARCHITECTURE.md#ruleset-composition).
Start with API resources in a new Go module or Rust crate. Each stage below
depends on the preceding stage. Keep each change independently testable.

| Stage | Change in this repository | Evidence needed to finish |
| --- | --- | --- |
| 1. Capture baseline behavior | Add public CLI controls before changing `wbc/core.py`. Cover absent policy, schema 1, exceptions, custom checks, and existing evidence. | Go returns the same 30 baseline obligations and Rust the same 21. Check JSON and human verdicts, stale status, review request contents, and installation behavior. |
| 2. Resolve a collection of rulesets | Introduce the built-in resolver and schema 2 policy reader. Keep provider baseline files in place. Update `core.py` and `installation.py` to use the same selection. | Schema 1 passes stage 1. Unknown versions, invalid paths, and language mismatches return incomplete. Install and refresh preserve existing policies. |
| 3. Carry rule identity through evidence | Update binding, obligations, findings, review requests, receipts, CLI rendering, and Codex result delivery. Separate deterministic duties from semantic duties. | Two packs can reuse a rule ID without sharing a finding or exception. Changing a profile invalidates current evidence. A structure pass with missing baseline review stays incomplete. A current structure failure survives a passing baseline review. |
| 4. Deliver one complete Go profile | Package the first descriptor, connect `prepare`, early checks, and full checks to the Go provider. Start with direct ServeMux registrations in the declared router. | With real Go tools, accept a helper and reject a misplaced handler or missing test. Catch a live route outside the resource tree. Report an unresolvable indirect registration as unknown. Exercise build selection and test discovery. |
| 5. Deliver the Rust profile | Reuse the same resolver and commands. Add selected Cargo member, module, compiler input, and integration test discovery to the Rust provider. | With real Cargo, accept a helper and reject an orphan `api.rs` and a test target with zero tests. Check a path override, feature selection, and a resource outside the declared tree. Record which cases were resolved and which were unsupported. |
| 6. Qualify the installed product | Include profile data and checker code in the wheel, sdist, and runtime fingerprint. Exercise the installed CLI and skill. Test host delivery separately on each host version claimed. | A clean install works outside the checkout. Fresh coding-agent sessions in both languages add the first resource, extend an existing resource, and repair seeded drift. Verify the actual route independently. Record guidance receipt, repair, final evidence, and behavior separately. |

Stage 1 closed on 2026-11-19. All 224 tests passed with `WBC_NATIVE_TESTS=1`.
With no policy and with schema 1, the CLI returned each baseline at version
1.1.0 with all 30 Go or 21 Rust rule IDs. The [CLI controls](../tests/test_qualification.py)
and [review request controls](../tests/test_review.py) check the identities
and definitions. The reviewer transport used a fixture.

Real Go and Rust CLI runs returned 0 for clean full checks and 2 for full
policy status without semantic review. A confirmed custom failure alongside
an unknown check returned 1. Changing only source or only policy made that
finding stale. Human and JSON status agreed on verdicts and gaps. Install
and skill refresh preserved the existing policy bytes. Outputs and the test log
are in `../.wbc-evaluations/structure-stage1-ujoa73/` from the repository root.

The first stage 2 increment closed the version-type gap found in stage 1.
In isolated Go and Rust projects, `prepare`, `install`, and `doctor` accepted
`true` and `1.0` before the fix. All three then returned exit 2 and identified
the required integer type. That increment still rejected integer `2`.
Each command reported the same provider baseline at version 1.1.0 for valid
setup. The stage 1 replay retained all 30 Go and 21 Rust duties and confirmed
the existing freshness outcomes. Install and skill refresh preserved existing
policy bytes. Uninstall succeeded with no language tools on `PATH` and an
invalid user-owned policy. The 100 targeted regressions passed. All 227 tests
passed with `WBC_NATIVE_TESTS=1`. The CLI outputs and test logs are in
`../.wbc-evaluations/structure-stage2-ASmXWH/` from the repository root.

Stage 2 continued in two verified steps.

1. **Installation readiness.** In both languages, replacing a valid policy
   after the pending write previously gave install 0 and an installed journal.
   Doctor then returned 2 for the new check's missing executable. Install now
   returns 2 for the changed policy and keeps the journal pending. A retry
   with a required tool unavailable also keeps the journal pending. Restoring
   the tool lets the retry commit. First install still publishes the default
   policy. Uninstall with no language tools preserved the user policy.
   All 39 installation, skill, and refresh controls passed at this step.
2. **Schema 2 selection.** Both registered profiles resolved before the first
   resource existed. Unknown IDs or versions, duplicates, incompatible
   profiles, path traversal, and symlink escapes returned 2. The stage 1
   replay passed. In each language, a baseline-only status with all semantic
   duties explicitly excluded returned 0. Adding a profile made the evidence
   stale. Fresh clean checks and status then returned 2 for missing structure
   evidence. A confirmed baseline failure returned 1 and retained the gap.
   Review dispatched no model. An actual skill refresh preserved the schema 2
   policy bytes. All 106 targeted tests and all 233 tests with
   `WBC_NATIVE_TESTS=1` passed. CLI outputs, journal observations, and logs
   are in `../.wbc-evaluations/structure-stage2-reader-5Bqxu2/`.

Stage 2 closed after the Go path-conflict fix. Previously, `prepare` accepted
an absent resources directory equal to or below the proposed router file.
Both now return 2 and name both fields, including equivalent path spellings.
A router inside the resources directory and the documented Go and Rust layouts
return 0. All probes left the project trees intact. All 107 targeted controls
passed. The baseline replay, schema 2 selection and rejection probes, policy
preservation during skill refresh, and installation recovery passed with real
Go and Rust tools.

Stage 3 started with the [qualified check result](ARCHITECTURE.md#implemented-rule-identity).
Two fixture packs share `FMT-01`, version 1.1.0, and root scope. The baseline
exception stays on its rule. The other pack's failure and unknown check keep
their origin through the retained result and `status`. Its deterministic-only
duty stays out of the reviewer obligation list. A changed fixture definition
invalidates current evidence. Removing exception qualification, changing the
finding's pack, or sending the deterministic duty to the reviewer each broke
the regression in a separate disposable copy.

With no policy and with schema 1, Go and Rust `prepare` output matched the
previous checkout. Human output matched byte for byte. JSON matched after
excluding the changed runtime fingerprint. The stage 1 replay passed. Both
production profiles kept their missing-evaluator gap. All 150 targeted tests
and all 236 tests with `WBC_NATIVE_TESTS=1` passed.

Evidence for this first identity increment is in
`../.wbc-evaluations/structure-stage3-hijdPu/`.

Stage 3 continued in two increments.

1. A Go provider fixture supplied the selected rule at a wrong version or
   scope. In both cases, `check` returned 2. Previously, human and JSON
   `review` exited 1 with an uncaught `Gap` and empty stdout. Both now return
   2 with the rejected origin and no findings. Neither dispatched a reviewer.
   With fresh external state, the next `status` returned 2 for missing check
   evidence. A current violation with a separate gap still returned 1. All
   62 core and review regression tests passed for this increment.
2. Schema 2 accepts [qualified optional exceptions](ARCHITECTURE.md#implemented-rule-identity).
   The Go fixture selected two optional duties. Excluding its `FMT-01` left
   `LAYOUT-02` unevaluated. Current `check`, `review`, and `status` returned
   2. A separate baseline `FMT-01` failure still returned 1. Adding and
   removing the exception each made prior evidence stale. A new check after
   removal restored the optional finding. Invalid references and duplicates
   returned 2 with policy diagnostics. Install and doctor kept the evaluator
   gap in all three policy states. Uninstall succeeded without language tools.

The stage 1 replay passed on real Go and Rust projects. Baseline `prepare`
matched the pre-increment runtime in eight human and JSON comparisons after
excluding the JSON runtime fingerprint. Both production profiles retained
their missing-evaluator result. All 153 targeted tests and all 239 tests
with `WBC_NATIVE_TESTS=1` passed. Evidence for these increments is in
`../.wbc-evaluations/qualified-exceptions-Rk0Bii/` from the repository root.

Stage 3 now resolves [combined acceptance for evaluated duties](ARCHITECTURE.md#combined-acceptance-for-evaluated-duties).
An isolated Go project selected a test-only profile with two package duties.
All four language checks passed. The registered reader used the individual
package outcomes in the retained Go test output.

| Optional evidence | Full deterministic check | Full policy status |
| --- | --- | --- |
| Two observed passes | 0 | 2 before baseline review, 0 after a valid test-transport report |
| One pass, one missing | 2 | 2 with the exact missing duty |
| One violation, one missing | 1 | 1 with the finding and gap |
| Observed violation explicitly excluded, other duty passed | 0 | 2 before baseline review, 0 after a valid report |

Only the 30 complete Go baseline obligations entered the semantic request.
Changing the policy or a fixture definition made the retained result stale.
The adapter protocol replay used the isolated hook worker. A current violation
requested repair. A gap alone or an excluded violation did not. The Stop
output and delivery record identified the combined verdict and the full
evidence. The native host preflight rejected the local Codex 0.170.0 interface.
This increment establishes adapter protocol behavior. Native model receipt
for composed results remains unqualified.

The real Go and Rust stage 1 replays passed. Baseline-only human and JSON
guidance matched the previous checkout, apart from the JSON runtime fingerprint.
Both production selections kept the explicit missing-evaluator gap. Trial
installation with the evaluated fixture reported ready and left policy
conformance unassessed. All 158 targeted regressions and all 244 tests with
`WBC_NATIVE_TESTS=1` passed. Trial records are in
`../.wbc-evaluations/combined-acceptance-8nefFl/`.

Stage 3 closed a receipt-integrity defect in optional observations. With only
stderr listed, the Go fixture previously passed check and review. Editing its
unlisted stdout then turned a passing status into a violation. With stdout
listed but changed after hashing, the fresh check also passed incorrectly.
Both cases now return 2 from the first check, identify stdout, and dispatch
no reviewer. Verified stdout still admits one test review and yields full
status 0. A separate confirmed format violation with unlisted test stdout
kept exit 1 and the optional evidence gaps in check, review, and status.
The original four combined-acceptance cases passed again with real Go tools.
Go and Rust passed the baseline replay. All 146 targeted regressions and all
247 tests with `WBC_NATIVE_TESTS=1` passed.
The before-and-after CLI records are in
`../.wbc-evaluations/receipt-integrity-VOl9aA/`.

Stage 3 added [multi-pack semantic reports and call receipts](ARCHITECTURE.md#reports-freshness-and-acceptance).
The original validator accepted one bare `FMT-01` pass for two duties with
the same version and scope. It now reports both duties as unknown in that
case. A Go fixture selected 30 baseline semantic duties, one optional
semantic duty, and two deterministic-only duties. One test review call
assessed the 31 semantic duties. Its receipt counted 150 fixture tokens once.

The public CLI kept separate verdicts for both `FMT-01` duties in either
response order. A missing, duplicate, bare, wrongly attributed, or invalidly
cited row kept its duty unknown. A valid sibling violation still returned 1.
Without a confirmed violation the gap returned 2. A report or receipt from
another request could not establish acceptance. An incomplete later call
preserved the original finding and request identity. A scope or definition
change made the evidence stale. The adapter protocol exposed the qualified
finding and the retained evidence path.

The four deterministic acceptance cases and the real Go and Rust baseline
replays passed. Baseline-only review and status returned 0 for all 30 Go
and 21 Rust assessments with the existing protocol. Both production structure
profiles retained their missing-evaluator gap. All 66 review, receipt, and
cleanup tests, all 169 targeted tests, and all 255 tests with
`WBC_NATIVE_TESTS=1` passed. The suites overlap. Evidence is in
`../.wbc-evaluations/composed-review-yxhrMM/`. The final CLI runs and suite
logs are under `accepted/`. These protocol tests used the test reviewer.
Native host delivery qualification is separate. At the Stage 3 checkpoint, the production Go and Rust folder
evaluators remained in stages 4 and 5.

Stage 3 acceptance review found a citation collision. In the Go fixture,
a project file and command output shared the path `@checks/0/tests.out`.
Before the fix, citing only the output passed all 30 baseline or 31 composed
assessments. The stored quote came from the command.

Stage 3 closed after both protocols passed the repeated CLI trial.
Command-only evidence returned 2 with or without the project file. A bare
citation to the shared path also returned 2. Citing the project item alone
or with the command item returned 0. Each saved quote and SHA-256 digest
matched its original bytes. A valid optional violation with ambiguous
baseline rows returned 1. Retained status reproduced each verdict and
citation without a second reviewer call. After the runtime change, status
marked the earlier false pass stale.

The composed CLI matrix, four deterministic cases, and real Go and Rust
baseline controls passed. All 68 review, receipt, and cleanup tests, all
171 targeted tests, and all 257 tests with `WBC_NATIVE_TESTS=1` passed.
The suites overlap. These trials used the test review transport. CLI
records and suite logs are in `../.wbc-evaluations/citation-origin-vhbRzp/`.

### Stage 4 installed Go profile

The [installed profile](ARCHITECTURE.md#go-repository-structure-profile) adds
three deterministic duties to the 30 Go baseline duties. On the same new module
and unchanged source, the earlier CLI returned 30 duties and a missing-evaluator
gap. The installed wheel returned 33 duties and the packaged `invoices` example.
Both install and doctor returned ready and preserved the owner's policy bytes.

The [public CLI trial](../tests/go_structure_trial.py) recorded 27 outcomes
with Go 1.27.3 on darwin/arm64. It used `features/api` and
`transport/routes.go`. Two resources with a helper passed. Prepare then showed
a local example. Moving the registered credits handler to `handlers.go` returned
1. Adding an unused `api.go` still returned 1. Moving the handler back made
the prior result stale. A fresh full check returned 0. A separate HTTP client
received `200 OK` and `credits` from `GET /credits` before and after repair.

The full check rejected a missing companion, an excluded companion and a test
declared only in another file. Selecting the companion's tag passed. An exact
exception excluded the discovery duty. A route outside the resource tree, an
orphan resource and swapped handlers failed. A direct route beside an indirect
registration returned 2. Adding a confirmed placement violation returned 1
with incomplete coverage. Retained status reproduced both the finding and gap.
A resolved empty scope passed. A missing or unresolvable router returned 2.
A build failure retained its compiler finding and structure coverage gap.
A clean deterministic result left full policy acceptance incomplete. Changing
the recorded inspector output made status return 2 without current findings.
A target-size-dependent route supplied a local example on linux/386 and used
the packaged fallback on darwin/arm64. This control exercised build selection.

The package smoke built an sdist, built a wheel from it and installed it in
a clean external environment. It compared the installed descriptor, provider
and Go checker with the source bytes. Real Rust baseline checks passed with
21 duties. Selecting the Rust structure profile retained its missing-evaluator
gap and returned 2. The smoke used Codex 0.169.0 for existing adapter controls.
The system default 0.170.0 failed the version gate. No model session ran.
All 258 tests passed with `WBC_NATIVE_TESTS=1`. The document check found
no errors in 348 local links and anchors. The whitespace check passed.
Evidence is under `../.wbc-evaluations/stage4-go-eAa7BI/`. The installed
matrix and HTTP responses are in `package/wbc-package-smoke-28rujpmn/servemux-trial/`.

The independent Stage 4 replay found two errors in the installed inspector.
It trimmed a trailing space from a path and lost the function identity when
the handler expression had parentheses. Both wheels ran against the same
three projects. The local Go ServeMux supplied the HTTP results below.

| Pattern and handler | Prepare example before → after | Full check before → after | GET `/credits` | GET `/credits%20` |
| --- | --- | --- | --- | --- |
| `"GET /credits"`, `credits.Handle` | Local → local | 0 → 0 | 200 | 404 |
| `"GET /credits "`, `credits.Handle` | Local → packaged | 0 → 2 | 404 | 200 |
| `"GET /credits"`, `(credits.Handle)` | Packaged → local | 2 → 0 | 200 | 404 |

Prepare returned 0 for all three cases. Retained status returned 2 for full
policy because baseline semantic review had not run. It reproduced each
current structure result. The updated install marked the prior false pass
stale before a fresh check. Only the packaged Go inspector's digest changed
in the binding. The fresh check reported the path with its trailing space.
The installed wheel reproduced all 27 earlier Stage 4 matrix outcomes.
A parenthesized function variable still returned 2 with a handler coverage gap.
All 259 tests passed with `WBC_NATIVE_TESTS=1`, including five focused
pattern and handler cases. All 348 local links and anchors passed.
The replay evidence is in `../.wbc-evaluations/stage4-servemux-repair-IJesss/`.

### Stage 5 installed Rust profile

The [Cargo profile](ARCHITECTURE.md#rust-repository-structure-profile) adds
three deterministic duties to all 21 Rust baseline duties. The
[CLI regression](../tests/rust_structure_trial.py) uses real Cargo. Trials,
compiler outputs and retained WBC evidence are outside the checkout under
`../.wbc-evaluations/stage5-cargo-XUcwI3/`.

On the initial Cargo library, the previous installed wheel returned 21 duties
and the evaluator gap. Prepare returned 0. Early and full checks, status,
install and doctor returned 2. With the same policy, the new wheel showed
the first entry and test paths before either existed. Install and doctor
returned ready and preserved the policy bytes. All three scoped duties
passed on the empty library and on two resources with a helper. Prepare then
showed a local pair.

Moving one entry to `handlers.rs` produced placement and compilation findings.
The other resource passed. A `#[path]` override with an orphan canonical
file still failed. Repair made the retained evidence stale. A fresh full check
passed, and status kept all 21 missing baseline semantic duties visible.
A resource outside the tree failed both placement and compilation. An inactive
resource failed compilation and passed when its feature was enabled. Zero or
ignored-only tests failed discovery. A runnable test in another member's
same-named target did not satisfy the selected member.

The paired preflight used identical valid entry bytes with the original
`mod` and `include_str!` library roots. Both compiler dep-info files listed
the entry. Only the module passed `STRUCT-03`. On an external copy, the
`compile_error!` mutation changed Cargo's exit from 0 to 101 for the module.
The text case still compiled. The original compact module declaration also
triggered baseline formatting. After formatting, full check returned 0 for
the module and 1 for the text include.

The installed matrix has 29 Rust CLI outcomes. A nested member supplied its
own test path and local example. Selecting the wrong member left a scope gap.
Item macros and module re-exports left explicit coverage gaps. A canonical
`#[path]` alias passed. A same-named target at a different source path failed.
A custom harness left discovery unknown. These controls used Cargo and rustc
1.99.1 on macOS arm64. They establish the selected build and test scope.
Agent receipt, HTTP dispatch and test effectiveness need independent evidence.

The wheel was built from the sdist and installed outside the checkout.
All 30 bound runtime files matched the source and both distributions.
The 27 installed Go profile controls passed. The separate installed Go
pattern and handler cases also passed. All 118 targeted regressions and all
260 tests with `WBC_NATIVE_TESTS=1` passed. These suites overlap.
The combined matrix is `release/installed-cli-matrix.json` under the evidence
root above. It links the raw checks, compiler dep-info and Go matrix.
The paired mutation outputs are in `release/preflight-replay/`.
The suite logs are `targeted.log` and `regressions.log`.

The earlier trials justify the scope of stages 4 and 5. In 12 Go sessions,
all arms passed the HTTP behavior check. Layout matched in 0/4 baseline runs,
4/4 guidance runs, and 4/4 guidance-plus-check runs. In four Rust sessions
with guidance and checks, all four passed layout and HTTP checks. Both
languages repaired both seeded cases in their enforced arm. Go guidance alone
also repaired both. The trials used project-owned checkers and explicit CLI
calls. One indirect Go registration escaped a prototype check. The trials did
not measure retrieval speed or the cost of maintaining a growing repo.
Local evidence is in `layout-agent-qw5IJC` and `rust-layout-agent-b7egBv`
under `../.wbc-evaluations/` from the repository root.

#### Stage 5 item macro repair

The independent replay found two defects in the Rust module reader. An
inactive item macro produced a coverage gap. An active item macro before
a direct declaration hid that sibling's source. Two installed wheels ran on
the same five Cargo projects with the same policy and retained state.

| Endpoint module | Prepare example before → after | Full check before → after | Retained status before → after |
| --- | --- | --- | --- |
| Clean resource | Local → local | 0 → 0 | 2 → 2 |
| `#[cfg(any())] missing_macro!();` before the clean resource | Packaged → local | 2 → 0 | 2 → 2 |
| Active macro before the clean resource | Packaged → local | 2 → 2 | 2 → 2 |
| Active macro before the misplaced entry | Packaged → packaged | 2 → 1 | 2 → 1 |
| Active macro after the misplaced entry | Packaged → packaged | 1 → 1 | 1 → 1 |

Every prepare returned 0. All three structure duties passed in the clean and
inactive cases. Their full policy status still lacked baseline semantic review.
The active macro beside a conforming resource kept its coverage gap. In both
misplaced cases, `STRUCT-01` and `STRUCT-03` reported the expected
`src/endpoints/credits/api.rs` and observed `src/endpoints/credits/handlers.rs`.
Both check and status retained the same findings and macro gap with
`assessment_complete=false`.

The updated CLI marked all five previous checks stale before fresh checks ran.
Only `providers/rust/modules.py` changed in their runtime bindings. The
[focused native regression](../tests/test_native.py) also covers a qualified
bracket invocation and a braced invocation. The installed before-and-after
matrix and raw command output are under
`../.wbc-evaluations/stage5-macro-repair-oihmbRdy/`.

### Stage 6 installed agent trial

The wheel built from the sdist ran in a clean external environment. The
trial verified all 30 bound runtime files and the packaged skill template.
Both the source baseline suite and the installed baseline suite passed all
261 tests. The installed smoke passed with its Codex 0.169.0 protocol controls.

The 12 scheduled task sessions used Codex CLI 0.170.0 and gpt-6.2-astra at
low reasoning effort on macOS arm64. The tools were Go 1.27.3 and Cargo/rustc
1.99.1. Each pair had the same seed, task, project skill, prepared guidance
and baseline feedback mechanism. The hard-check arm also received the installed
structure result. An independent scorer ran the installed checker and sent
HTTP requests after each session. The task prompts contained no required paths.

| Task | Guidance alone | Guidance plus hard checks |
| --- | --- | --- |
| Go first resource | Interrupted before editing | Structure and HTTP passed |
| Go extension and drift repair | Both tasks passed | Both tasks passed |
| Rust first resource, extension and drift repair | All three tasks passed | All three tasks passed |

Five of six pairs completed and tied. The harness interrupted the Go
guidance-only session on a repeated guidance read. Its two usage receipts
reconciled. No first edit or demonstrated guidance receipt was available.
The unchanged empty scope passed the checker, and GET /credits returned 404.
The other 11 sessions passed the resource-specific checks and HTTP probe.
All four seeded starts failed placement and active connection while serving
the correct HTTP response. All four repairs produced fresh passing evidence.
Indirect Go registration and a Rust item macro each returned exit 2 without
a confirmed finding. Full policy acceptance remained incomplete in all 12 runs.

Two separate Go preflights verified model-visible guidance and matched baseline
feedback. Only the hard-check arm received both placement and connection
findings. The other model identified the mismatch by reading the source.
The task repairs preceded structure feedback. The trial establishes explicit
CLI receipt within the tested bridge. It adds no native product-hook delivery
claim or observed gain from checks. All 14 sessions had complete usage.
The [support matrix](ARCHITECTURE.md#release-support-matrix) records this scope.
The raw evidence and paired results are in
`../.wbc-evaluations/stage6-installed-8Lw6oMRk/` from the repository root.

#### Supplemental Go first-resource observation

An offline replay sent two consecutive prepare requests through the corrected
runner. Both returned identical guidance and preserved the seed. The next edit
reproduced the retained Go checks session’s first implementation and baseline
feedback. The installed wheel, seed, prompt, guidance, host binary, model
settings and edit protocol matched that session.

One fresh guidance-only session ran under a separate allowance. The agent
returned the installed entry and test patterns. It received only baseline
check feedback. After the session, the installed checker resolved the direct
`GET /credits` registration to `features/api/credits/api.go` and discovered
`TestCreditsRoutes` in its companion test. Both the first edit and the final
source passed all three duties. Independent HTTP requests against both builds
returned 200 with body `credits` for GET, 405 for POST and 404 for an unknown
path. Both scoped checks returned 0. Full policy acceptance remained at 2
because semantic review had not run.

The original campaign recorded five ties in six scheduled pairs and 11/12
completed tasks. Its 39 requests used 433,915 tokens, including 10,017 in
the interrupted Go session. The two original preflights brought the total
to 502,706 tokens. The supplement passed 1/1 new task and tied the retained
checks session in 1/1 supplemental comparison. Its three requests reconciled
to 34,626 tokens. This closes Stage 6 for the tested explicit CLI scope.
Native product-hook delivery on Codex CLI 0.170.0 remains unverified.
Supplemental evidence is in
`../.wbc-evaluations/stage6-go-followup-vFg6XVpp/followup-results.json`.

To remove the opt-in, drop its policy selection and rerun verification for
the remaining baseline.

### Post-structure audit follow-up

The Rust profile now asks Cargo to list tests for the selected target when it
requires a dependency feature. Cargo build events distinguish compiler errors
from target selection failures in both check and retained status.
The early duty summary uses the placement
diagnostics for both languages. Go resolves direct generic handlers. Rust uses
the profile entry filename for module resolution. The installed-package
controls cover the Go inspector and the project skill. The Stage 6 agent
results above apply to the explicit CLI on the recorded artifact.

An installed Go CLI replay verified that parentheses around `mux.HandleFunc`
preserve the local example and all three structure passes. The old checker
reported unknown for that spelling. Moving the handler to `handlers.go`
still failed placement and registration. Calling the method through a variable
still produced a coverage gap. All four cases served `GET /credits` with
status 200 and body `credits`. The paired results are at
`../.wbc-evaluations/servemux-selector-fix-0PKDAVul/replay.json`.

The Rust regression now covers an ASCII resource and a Unicode resource
declared with a raw, decomposed identifier. For each resource, placing a
Unicode inline helper before or after the declaration gives the same result.
The canonical entry passes all three duties. A module wired to `handlers.rs`
fails `STRUCT-01` and `STRUCT-03` in both check and retained status. The Go
profile documents the coverage gap for percent-encoded route patterns.
The regression and CLI evidence is in
`../.wbc-evaluations/rust-ident-fix-pGUfZMiH/`.

Three native Rust regressions now cover the follow-up audit findings. On the
tested macOS filesystem, a decomposed directory name and its composed Rust
identifier selected one resource. All three structure duties passed. A disabled
macro with a second attribute left the same two findings for a misplaced
entry in either declaration order. A leading inner lint attribute followed
by a derive on a struct preserved the local example and the module pass.
An unresolved inner attribute still left the module duty unknown.
The before and after records are in
`../.wbc-evaluations/rust-structure-repairs-PHWYD6wr/`.

Native regressions reproduced two further issues on the previous installation.
The Go profile now discovers a runnable companion in `resources/_credits`
by querying the package explicitly. An empty companion failed discovery.
A companion that could not compile left discovery unknown.
The Rust profile reported the same misplaced entry in both declaration orders
when a helper struct had a derive attribute. Expansion inside the selected
endpoint namespace retained a coverage gap alongside the placement findings.
The focused controls and CLI evidence are in
`../.wbc-evaluations/structure-discovery-fixes-MvxLFNsQ/`.

Two native regressions reproduced four failing cases on the previous
installation. Both regressions now pass. Go resolves the configured router
in an imported `_transport` package. Removing its only import leaves the
router unselected and reports a gap. Rust preserves endpoint findings on
either side of a struct with a braced const generic default. In both
languages, full check and retained status identify the misplaced entry
and its connection. The before and after logs are in
`../.wbc-evaluations/router-struct-repair-PXZKRAAW/`.

The next audit reproduced two coverage gaps with the installed CLI.
The Go regression now exercises a direct registration on
`new(http.ServeMux)` and an indirect registration through a variable named
`new`. The Rust regression places a type alias with a braced const argument
on either side of a correct or misplaced endpoint. Both regressions check
the retained rule results. The audit and repair records are in
`../.wbc-evaluations/profile-reaudit-sMMqdKkQ/` and
`../.wbc-evaluations/alias-mux-fixes-w8Tpz3Gb/`.

The Rust native regression now checks functions, traits, implementations
and constant initializers with braces before and after an endpoint.
It checks correct and misplaced entries through full check and retained
status. Package smoke also runs the document checker in the extracted
source archive. The reproduction and verification records are in
`../.wbc-evaluations/rust-item-boundaries-UJmAPE16/`.

#### Installed profile verification

The source checkout and the independently installed wheel each passed all 270
native-enabled regression tests. The audit matched all 31 runtime files and
replayed 33 Go cases, 30 Rust cases, two Rust source-role controls and 24 Rust
declaration-order cases with the installed CLI.

In both languages, moving an active entry to the wrong file produced a current
violation (exit 1). Repairing the source made the retained evidence stale
(exit 2). A new full check passed all three structure duties (exit 0).
Full policy status still returned 2 because the baseline semantic review had
not run. The audit records these steps and the tested wheel digest in
`../.wbc-evaluations/wbc-implementation-audit-ZNcK4Z5m/verification.json`.

### Go retrieval pilot

On candidate `8a9401f`, four fresh Codex CLI 0.170.0 sessions completed two
paired tasks with `gpt-6.2-astra` and Go 1.27.3. Both services had 16 endpoints
and the same initial HTTP behavior. One grouped handlers and tests in a single
package with resource-named files. The other used the Go structure profile.

The pilot counted distinct off-target files opened before the first edit that
passed the independent HTTP checks. Both layouts scored one for refund
validation and zero for the closed-credit fix. All four first edits passed
44 HTTP checks. Five additional sessions stopped before editing and have
no retrieval score. Each task had one completed session per layout. The
effect on retrieval in larger repositories remains unmeasured.
The case scores and session traces are at
`../.wbc-evaluations/go-retrieval-reJ3mD8o/report.md`.

## Maintenance and later work

Custom checks that change declared inputs now report the change as the reason
for an unknown result. The command receipt and verdict precedence are preserved.
Public CLI replays with real Go and Rust tools confirmed the diagnostic on
`check` and `status`. The read-only and confirmed failure controls kept their
outcomes. All 221 tests passed with `WBC_NATIVE_TESTS=1`. Replay evidence is at
`/Users/jackal-work/Developer/.wbc-evaluations/methods-diagnostic-xp2yir`.

Fix concrete defects against the PRD and architecture. Run relevant regressions
and real language checks for runtime/provider changes. Update the owning active
document and archive completed checkpoints instead of adding parallel plans.
Unknown, stale, missing, unsupported, or incomplete evidence is not a pass.

Further work beyond the planned repository structure refactor needs a concrete
gap and verification appropriate to the change. Publication and real-project
migration remain unscheduled.

## Repository cleanup

Completed maintenance and research records moved to
[maintenance history](archive/MAINTENANCE-HISTORY.md). Active references now point
to their owning contracts or archived evidence. Historical results were preserved.
The obsolete research-only notice filter was removed from the transport probe;
it now exercises the product parser directly and keeps raw outputs. Unused imports
were removed. Referenced qualification helpers and all language rules remain.

Verification passed all 220 tests without skips with `WBC_NATIVE_TESTS=1`, including
real Go/Rust checks. Nine direct-parser native transport controls matched their
prior verified outcomes; eleven local HTTP attempts made no model calls. All 312
local document links and anchors and `git diff --check` passed. The archived body
matches the original record except for link targets. Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/repository-cleanup-20261117-01`.

This cleanup adds no product behavior or support qualification. Removing an unused
runtime import changes runtime hashes, so prior evidence is historical and requires
fresh verification before reuse under the existing freshness contract.

## Repo-local WBC environment

WBC skips the active root `.venv-wbc` in source snapshots. Other symlinks in
the input inventory still block verification. The packaged project skill
shows how to call the local executable without a global PATH entry.

An installed wheel completed `install`, `doctor`, and full checks in separate
Go and Rust roots with real repo-local virtual environments. Capsule accepted
the package, and project setup reached the missing Go manifest.

The standard suite passed. The native suite reported one Go ServeMux diagnostic
assertion failure. The focused test passed on both the baseline and the fix.

## Optional WBC Stack

The [Stack installer](https://github.com/jackal-lch/write-better-code/blob/main/wbc-stack/install.py) now installs every skill from
the selected checkout. It supports personal and project installs. Regression
tests covered a partial project, a conflicting copy, and a new skill added
after the first personal install. Two project installs in Capsule succeeded.
All 104 installed skill files matched the three source skills by SHA-256.

The user chose one repository with separate installations. The personal skill
source moved into `wbc-stack/`, while WBC remains a standalone package and CLI.
The initial stack contains `wbc-prevent`, its task map, provenance,
and the read-only pilot. That migration kept the skill body and invocation metadata unchanged.
This packaging decision does not establish additional skill effectiveness.

The initial migration redirected the personal Codex symlink to the new source.
The old repository and its complete Git bundle are retained as migration evidence
outside the active project. There is one active source of truth. WBC package discovery and
source packaging explicitly exclude the stack. Optional remote installation uses
the existing skill installer with a revision available on the remote.

Verification results and migration identities are retained at
`/Users/jackal-work/Developer/.wbc-evaluations/stack-migration-20261117-01`.

The skill structure check and all 314 local document links and anchors passed.
Package smoke built the wheel from the source archive, confirmed stack exclusion
from both distributions, and passed isolated installation, real Go/Rust checks,
and synthetic review/native controls. The first build attempt lacked setuptools;
the successful retry used an isolated build environment. Both logs are retained.
The migration check confirmed that the existing skill link resolved to the new
source with unchanged body and metadata. WBC runtime files were unchanged; the full product suite was not repeated
for this repository-layout and packaging change. The migration rehearsal used a local install. At that checkpoint the new path
was available only in the local checkout. No paid model calls ran.

The repository checkout contains the companion reports in
`wbc-stack/evaluations/`. The [WBC Stack guide](../README.md#optional-wbc-stack)
identifies the companion catalog.

The subsequent Launchpad pilot (`launchpad-pilot.md`)
supported three narrow skill clarifications: trace related current paths, state
verification boundaries, and inspect test substitutes for contract bypass.
Project-specific details remain in the evaluation record. The skill's scope,
invocation metadata, and WBC product responsibilities remain unchanged. The pilot
was controller-led; effectiveness of the revised wording remains unmeasured.

The companion skill is now named `wbc-prevent`. Its directory, invocation metadata,
and installation examples use that name. The rename does not change its behavior
or add a WBC CLI dependency.

This checkout uses a local Codex skill link under `.agents/skills/wbc-prevent`
and runs the CLI from `.venv/bin/wbc`. The home-directory links were removed.
Codex discovered the skill from the checkout and omitted it in a separate
directory. A fresh shell outside the checkout could not resolve the CLI.

The verification-guide pilot (`verification-guide-pilot.md`)
ran the same real CLI journey through existing resources and a temporary guide.
Both sets of 12 operations and file assertions passed. That did not evaluate skill
value. The adoption recommendation based on it is withdrawn. The
replacement experiment (`verification-skill-results.md`)
completed 24 independent runs with qualified oracles and separate scoring. Both
arms detected all four assigned defects, with no false alarms or unsupported
completion claims. No repeated quality gain met the general-skill adoption
criterion. Guide runs were shorter but often narrower; net cost remains unproven.
No verification or maintenance skill was added. WBC product scope is unchanged.

The optional [WBC System Design skill](https://github.com/jackal-lch/write-better-code/blob/main/wbc-stack/skills/wbc-system-design/SKILL.md)
now supplies a YAML decision catalog organized into 15 architecture areas
and a local document gate. Revision 6 records the user promise, current
behavior and criteria before option assessment. It checks relevant alternatives
against those criteria and supports retaining a sufficient baseline. Both delegated
and user-approved decisions require prepared comparisons and scoped authority.
Revision 7 adds an observation for each rating, a comparison for options tied
on the deciding criterion, and an authority explanation for each accepted
claim. The [Capsule replay and transfer trial](https://github.com/jackal-lch/write-better-code/blob/main/wbc-stack/evaluations/system-design-skill.md#revision-7-capsule-review-and-transfer-trial)
record the scope of the checks and the remaining reviewer judgments.
This repository
adopts its PRD and architecture decision-review rule in the agent instructions. Other repositories
can adopt the rule separately.
