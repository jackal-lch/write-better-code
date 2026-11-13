# Completed development history

This is the preserved D0–D6 development record and the initial publication-polish
checkpoint. It is historical evidence, not the current work plan. Earlier words
such as "pending" describe their original checkpoint. Results, failures, and
unknown usage are retained. Relative links were repaired for this location.

The original document SHA-256 before relocation was:
`e04af25d10e3f65295616ead7e639dba5d8bd783cab9c103a2434cca17dafdb4`.

Use the [current development plan](../DEVELOPMENT-PLAN.md) for present status.

---

# Product development plan

Date: 2026-11-13

Status: D1 through D6 are complete within their declared acceptance scope. D2
passed local checks and four independently adjudicated live controls. D3 passed
real-tool readiness and isolated wheel controls. A later P1 audit found a missing
cross-state ownership control; the repair record below supersedes the initial
ownership qualification. Historical unknown usage remains unknown. D4 has offline
implementation and qualified native integration within the recorded D4 scope.
D5 passed planner acceptance within its declared qualification scope.
D6 passed planner acceptance for the local release and adoption rehearsals. See
[D4 final acceptance](#d4-final-acceptance-2026-11-12),
[D2 completion](#d2-completion-2026-11-12), and
[D3 ownership repair](#d3-ownership-repair-2026-11-12). Final release acceptance is
recorded in [D6 planner acceptance](#d6-planner-acceptance-2026-11-12).

This plan covers the agreed product through its first verified release and initial
adoption. [PRD.md](../PRD.md) defines behavior.
[ARCHITECTURE.md](../ARCHITECTURE.md) defines responsibilities and result semantics.
This plan sequences delivery; it does not add product functions or impose workflow
phases on the user's coding agent.

## Standing paid-trial authorization: 2026-11-12

Completion note: The authorized first-release work is complete through D6.
The record below preserves the authorization used for that work. It does not
establish a new post-release trial plan or authorize public publication.

The user explicitly approved all paid trials needed to finish the product and
stated that this approval remains in effect until the product is done. This
includes D4 qualification, revised trial plans, and necessary follow-up trials.
Do not request paid-trial approval again or mark work blocked for missing renewed
approval within this scope. This instruction supersedes earlier requirements for
separate user approval of each new trial scope or bound.

For each new trial, the agent must choose and record concrete scope, request,
token, time, and continuation limits. Bind its authorization record to this
standing user instruction and the exact new plan before dispatch. A revised plan
does not require another user approval. Historical false authorization records
remain historical; create a new record rather than rewriting frozen evidence.

Authorization does not establish technical readiness or a passing result. Keep
normal native trust, evidence freshness, usage accounting, and stop controls.
Do not resume a stopped campaign, erase unknown usage, or reuse its allowance.
Necessary follow-up trials may use fresh scoped records under this authorization,
subject to the existing usage and admission contracts. Repair technical blockers
and continue authorized work. Report a real unresolved blocker precisely; do not
describe a technical admission failure as missing user permission.

## First-release outcome

An existing coding agent can use one WBC CLI with a built-in Go or Rust provider.
Each provider retains its complete baseline: 30 Go rules and 21 Rust rules.
The product provides guidance, current deterministic checks, explicit bounded
semantic review, and honest status. A scoped Codex integration adds native timing
and delivery. The coding agent owns repair and rebuttal.

The release is a self-contained Python 3.12+ package. Installation selects a built-in
language provider and can configure the qualified Codex integration. It does not
launch the coding agent. Other CLI agents can call the CLI; their automatic native
support is not implied. A language root must have explicit supported scope.

There is no launcher, planning system, reviewer swarm, mandatory TDD, general write
interception, application QA platform, registry service, or merge/release automation.
Mixed-language aggregate acceptance is not a first-release claim. A green Go check
and a green Rust check do not verify their shared interface.

## Delivery map

| Milestone | Deliverable | Dependency | Current state |
| --- | --- | --- | --- |
| D0 | Finalized method and initial core boundaries | Completed source comparison and bounded trials | Complete as documentation; not product qualification |
| D1 | Shared `prepare`, `check`, and `status`, with both language providers | D0 | Complete; see [verification](#d1-verification) |
| D2 | Explicit bounded `review` on the same evidence path | D1 | Complete within declared controls; see [completion](#d2-completion-2026-11-12) |
| D3 | Self-contained package and reversible CLI installation | D1 and D2 | Complete within declared scope |
| D4 | Codex native timing, delivery, and repair integration | D3 | Complete within the qualified scope; see [final acceptance](#d4-final-acceptance-2026-11-12) |
| D5 | Product qualification across the supported package, language, and host paths | D4 | Complete within declared scope; see [qualification audit](#d5-qualification-audit-2026-11-12) |
| D6 | Versioned release artifact and controlled initial adoption | D5 | Complete for local release and controlled adoption rehearsals; planner accepted |

Build packaging support during D1. D3 qualifies the installed artifact rather than
introducing packaging only after the runtime is written. Keep each milestone's
actual commands, results, and remaining limits linked here as work completes.
A planned test or an old trial does not mark a milestone complete.

## D1: First callable product slice

Create the package namespace, CLI entry point, shared evidence/result path, and
separate built-in Go and Rust providers. Implement `prepare`, early/full `check`,
and current `status` together. Settle one set of flags and version the result form
as part of this slice. Do not expose competing command spellings first.

Resolve complete baseline definitions, project contracts, required facts, and
explicit exceptions. Preserve rule identity by pack, version, rule, and scope.
Use language-specific source discovery, build scope, toolchains, and command
selection. Run configured checks on isolated copies and retain actual provenance.
Keep evidence outside the candidate tree.

Done when:

- Both providers work through the same CLI and core result path.
- All 30/21 obligations remain visible. Missing semantic work is not silently
  disabled, and tool success does not become full baseline acceptance.
- Real Go format/vet/test/race checks and Rust format/Clippy/test checks run on
  supported fixtures. Known failures are distinguishable from missing tools/setup.
- Source, policy, tool, configuration, or declared-input changes invalidate affected
  evidence. Shell writes, untracked files, and deletions are covered.
- Narrow check success and full policy status stay distinct. Human/JSON results
  and the mixed-result exit-code table agree, including failure plus unknown.
- A packaged smoke run loads both providers and their data without sibling WBG/WBR
  checkouts or editable-source imports.

### D1 verification

Verified on 2026-11-11 with Python 3.12.16, Go 1.27.3, rustc 1.99.1, and Cargo
1.99.1 on macOS arm64. This qualifies the D1 slice on these fixtures and tools.
It does not qualify semantic judgment, a native host, or the first product release.

Implemented:

- One package namespace and `wbc` CLI, plus the same callable core for future hosts.
  `prepare`, early/full `check`, and `status` use result schema version 1 and the
  shared [exit-code table](../ARCHITECTURE.md#exit-code-precedence).
- Independent Go and Rust providers. All 30 Go and 21 Rust definitions retain their
  original identity, version, and bytes. Every non-excluded rule shows missing
  semantic evidence. Explicit whole-root exceptions remain visible with reasons.
- Isolated command work copies, retained snapshots and output, language scope
  receipts, hashed bindings, and current-evidence validation. Tools cannot turn a
  narrow pass into full acceptance. Current failure plus unknown returns 1 with
  incomplete coverage. Stale findings return 2 and lose current authority.
- Build metadata and bundled data for a self-contained wheel. This is D1 packaging
  support, not the D3 installer or a release qualification.

Actual checks:

| Command or control | Observed result |
| --- | --- |
| `WBC_NATIVE_TESTS=1 WBC_KEEP_TRIALS=1 python3 -m unittest discover -s tests -v` | 24 tests passed, with no skipped tests: 17 protocol/evidence tests and 7 real-tool test methods |
| Real Go format/vet/test/race on clean fixtures | All four checks passed; full-policy status stayed incomplete |
| Real Rust format/Clippy/test on clean fixtures | All three checks passed, including unit tests and doctest invocation; full-policy status stayed incomplete |
| Format, compiler, and test failures in both languages | Confirmed current failures returned 1 with retained findings |
| Format failure plus an unavailable project checker | Both languages returned 1, retained the failure and unknown, and reported incomplete coverage |
| Missing dependencies, missing executables, and invalid configuration | Returned 2; no setup error became a source finding |
| Source writes, untracked additions, deletion, file-mode changes, policy/contracts/inputs, tool content, and environment changes | Invalidated matching current evidence |
| Changed retained output/snapshot, unreadable records, and source change during checks | Returned incomplete; historical findings were not presented as current |
| Interruption after a current failure | Protocol control returned 1 and kept the missing evidence explicit; no model or native-host interruption claim |
| Go tags and Rust workspace/member/feature selection | Real checks recorded the selected scope; unsupported external layouts returned incomplete |
| `python3 tests/package_smoke.py` | Built and installed the wheel in an external clean venv; loaded both exact rule packs; ran clean and failing checks through installed `wbc` for both languages |
| Installed import control | Module loaded from venv site-packages after the build source was removed; `wbg`, `wbr`, `adapters`, `rulepacks`, and `profiles` were unavailable |

Regression definitions are [test_core.py](../../tests/test_core.py),
[test_native.py](../../tests/test_native.py), and
[package_smoke.py](../../tests/package_smoke.py). Each test creates disposable projects
outside the repository. The retained final run log is
`/tmp/wbc-d1-regressions-final.log`. It lists each external native evidence directory.
The package summary is `/tmp/wbc-d1-package-final.json`; it records the wheel path,
SHA-256, and external logs and receipts. These are local temporary evidence, not
repository artifacts or a release distribution. No paid model trial ran.

The [D1 contract and support limits](../ARCHITECTURE.md#d1-implemented-callable-contract)
record exact flags, configuration, snapshots, tool identities, and unsupported
layouts. No hermetic build or broad language/environment support is claimed.
Go workspaces, vendor, nested modules, and local replacements remain unsupported.
Rust Cargo configuration, tool wrappers, inherited member roots, and external path
inputs remain unsupported. Other build matrices and undeclared external inputs
need evidence. At the D1 checkpoint, D2 semantic assessment and D3–D6 remained
planned. The current D2 state is recorded below.

## D2: Explicit semantic checkpoint

Implement `review` against current D1 evidence. Refresh prerequisite checks when
needed; reuse only matching complete receipts. Supply full assigned duties,
contracts, source/change, resolved checker provenance, and evidence limits.
Keep reviewer transport independent of the coding-agent host and language policy.

Use one fresh read-only reviewer and explicit pre-call deadlines, call limits,
and usage reservations. Preserve every required assessment. Return actionable
findings and unknown reasons. Retain partial usage; never manufacture a complete
zero total. Report the actual limiting condition, including a local reservation
failure when the global allowance remains available.

Done when:

- Known bad/clean cases exercise both language materials with independent
  adjudication. Protocol fixtures are labeled separately from real model calibration.
- Citations, required rows, applicability, and freshness are validated. Report
  validity alone does not claim judgment accuracy or full conformance.
- Timeout/cancellation cleanup, partial receipts, unknown usage, stale results,
  exhausted allowance, and unsupported setup produce honest current results.
- Missing usage stops later paid calls. Confirmed violations and unknowns follow
  the same precedence table as D1, without erasing either condition.
- Repair and rebuttal controls use fresh evidence. Unknowns and limits do not
  create acknowledgment-only model loops or blind application edits.

Freeze each necessary live control's input and allowance before execution. Do not
repeat the eight-cell quality pilot by default. Add a paid trial only for a concrete
remaining implementation question within the agreed method.

### D2 verification

Current acceptance is recorded in [D2 completion](#d2-completion-2026-11-12).
The dated implementation and trial notes below preserve earlier states. Their
incomplete status statements are historical and do not override that completion.

Implemented on 2026-11-11. The explicit `review` operation shares D1 context,
evidence validation, provider checks, and exit-code precedence. The callable path
and CLI retain full rule obligations, structured citations, semantic rows, unknowns,
usage, and separate full acceptance. At that D2 checkpoint, there was no automatic
review, installer, native lifecycle integration, or application repair.

The [D2 contract](../ARCHITECTURE.md#d2-explicit-review-contract) records admission,
request limits, full-root scope, the read-only Codex transport, per-rule validation,
current evidence, cancellation, and persistent observed-usage controls.
The D1 unsupported language scopes remain unchanged.

Initial local verification on 2026-11-11:

| Control | Observed result |
| --- | --- |
| `WBC_NATIVE_TESTS=1 WBC_KEEP_TRIALS=1 python3 -m unittest discover -s tests -v` | All 45 tests passed with no skipped tests: 37 protocol/evidence controls and 8 real-tool methods |
| Complete protocol reports for Go and Rust | All 30/21 obligations remain visible; explicit project exceptions remain intact |
| Known protocol violation plus unknown assessment or usage | Returned 1, retained the supported finding, and reported incomplete coverage |
| Missing/duplicate rows, wrong identities, fabricated exclusions, invalid paths/ranges/hashes/quotes | Invalid assessments became unknown; valid sibling findings remained actionable |
| Stale source, changed tool identity, and changed retained evidence | Suppressed stale current authority and returned incomplete |
| Missing or failed full prerequisites | Refreshed evidence when needed; blocked reviewer dispatch without treating setup as a source defect |
| Call/token allowances, local reservation failure, unsettled reservation, usage overrun | Blocked later calls with the actual limiting reason; source edits did not reset usage |
| Missing or partial usage | Retained known counters, kept complete total null, and blocked later paid calls |
| Explicit repeat, repair, and failed rebuttal | Repeat requested a fresh context; a new binding dropped old authority; unknown did not erase a matching confirmed finding |
| Actual subprocess timeout, cancellation event, and process-group cleanup | Stopped only WBC-owned processes; partial output did not become a report |
| CLI SIGTERM with real Go prerequisites and a synthetic Codex child | Returned structured incomplete status and unknown usage; stopped reviewer and descendant |
| `python3 tests/package_smoke.py` | Installed wheel ran both real provider check paths and synthetic explicit review/status controls without sibling imports |

Protocol fixtures deliberately produce synthetic assessments. They verify the
contract and failure handling, not semantic judgment accuracy. Native Go/Rust checks
verify deterministic execution. The SIGTERM and installed synthetic transport
controls are not native coding-agent host qualification.

Durable definitions are [test_review.py](../../tests/test_review.py),
[test_native.py](../../tests/test_native.py), and
[package_smoke.py](../../tests/package_smoke.py). Local output is retained in
`/tmp/wbc-d2-regressions.log` and `/tmp/wbc-d2-package.json`. The logs name external
fixtures, snapshots, receipts, and the built wheel. No generated trial data is
stored in the product tree.

#### Bounded live control and remaining limit

[review_calibration.py](../../tests/review_calibration.py) defines four small opt-in
controls: one legal parser and one known contract violation for each language.
Before any paid call, the campaign froze full inputs, runtime identity, expected
primary rules, independent oracle results, and allowances. Each root allowed one
call, 50,000 observed tokens/reserved tokens, a 120-second reviewer timeout, and a
180-second whole-review deadline. The campaign allowed at most four calls with no
automatic retries. It was not the archived quality pilot.

Separate disposable oracle copies confirmed the legal Go/Rust parsers reject
invalid input. They also confirmed both bad parsers return success for invalid
input. WBC did not consume those oracle runs as checker or semantic proof.

The first live control, `go-legal`, started one fresh Codex CLI 0.167.1 context with
`gpt-6.1-sol` and medium reasoning. It reached the 120-second limit without a final
assessment or complete usage receipt. The result was exit 2, semantic unknown,
partial usage, known counters zero, and complete total null. Zero known counters
do not mean zero provider usage or cost. WBC retained the attempt and blocked later
paid calls. The campaign stopped; the other three model controls did not run.
No retry or new allowance was used to bypass unknown usage. A later local
reservation control against the retained real ledger was denied with
`Prior reviewer usage is unknown; later paid calls are blocked`. It started zero
model calls. That admission result is `/tmp/wbc-d2-real-admission.json`.

The frozen manifest, independent oracle logs, first model stream, receipt, result,
and summary are under
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-d2-calibration-8lf56h03`.
The console log is `/tmp/wbc-d2-calibration.log`. Later local changes have protocol
and deterministic verification only. They do not inherit a successful live claim.

D2 runtime and failure controls are implemented. D2 is not fully qualified against
its original live semantic completion condition. There is no evidence yet that
this transport correctly judges these legal/bad cases with the full baseline.
Successful protocol output or independent oracle results cannot fill that gap.
Keep D3 and later work separate. No further call is admitted against this attempt
while its usage remains unknown. Do not restart the old large trial to hide this
limit. The offline comparison below defines a separate protocol, not a budget reset.

#### Offline comparison after the D2 timeout

The user kept D2 at **implemented; live semantic qualification incomplete** and
requested an offline comparison before another live allowance. No model call ran
for this audit. No historical result, runtime configuration, candidate, or usage
ledger was changed.

The comparator is the Go review recorded in the
[fixed retry](../archive/FIXED-PILOT-RETRY.md#semantic-outcomes-and-independent-adjudication).
Its exact retained directory is
`/Users/jackal-work/Developer/.wbc-evaluations/fixed-pilot-r2-20261111/cases/parcel-07/hooks/1794387645415237000`.
Its 147.730-second completion returned 28 pass rows and two unknown rows.
That was a completed transport/report, not full baseline acceptance.

| Compared item | Earlier completed Go review | D2 timed-out Go review |
| --- | --- | --- |
| Requested model / reasoning | `gpt-6.1-sol` / medium | Same requested settings; no final model receipt |
| Reviewer limit / observed duration | 240 s / 147.730 s | 120 s / 120.030 s; whole-review allowance 180 s |
| Delivered Go definitions | All 30 | Same IDs and exact complete definition fields |
| Saved prompt bytes | 49,148 | 61,304 |
| Source text bytes / files | 8,371 / 5; atomic ledger | 2,482 / 6; decimal port parser |
| Response guidance | Explicit short, source-specific assessment sentences; no duty removed | No equivalent concise-report instruction |
| Required citation fields | `path`, `line` | `path`, `line`, `end_line`, `sha256`, `quote` |
| Required row fields | Five; includes all four assessment fields | Eight; adds explicit missing evidence, trigger, and consequence |
| Request telemetry | One durable PreModelRequest and one PostModelRequest receipt | Hooks disabled; no request-level diagnostic receipt retained |
| Native JSONL | Final assessment and `turn.completed` usage | Only `thread.started` and `turn.started`; stderr empty |
| Complete observed usage | 21,624 input + 6,396 output = 28,020 tokens; cache zero; hooks and stream agree | Unknown; no emitted usage recovered; complete total stays null |

The rule text is identical, but these are different tasks, prompts, response
schemas, and collection paths. Assessment status handling also differs: the old
policy marked every duty applicable and required source-backed pass for absent
conditional features; D2 allows source-backed conditional `not_applicable` and
uses `excluded` only for explicit project exceptions. Every duty still needs a row.
Both use a fresh read-only context with native tools disabled. The old diagnostic
hooks returned no model guidance. The saved settings do not establish an identical
backend model revision or server load.

D2 carries more command/scope provenance and per-rule metadata despite the smaller
source fixture. The shorter deadline could have interrupted an active review.
The old 147.730-second duration supports that possibility; it does not establish
the cause of the D2 timeout. No final answer, model progress, or provider usage can
be inferred from two start events. Do not shorten obligations or weaken citations
to obtain a faster pass.

The offline audit verified the old evidence-manifest hashes and the D2 result and
artifact hashes. It compared the actual saved prompts, not prompts regenerated
from later source. Several WBC runtime files changed after the failed control;
the original freeze retained their hashes but not a copy of their source bytes.
Future live freezes must retain exact runtime source as well as hashes.

The receipt search covered the retained D2 campaign and the referenced temporary
runtime path. That runtime directory no longer exists. No `token_usage`,
`PostModelRequest`, or `turn.completed` receipt was found in the retained campaign.
This establishes **no recoverable receipt in the inspected evidence**, not that a
receipt was never generated. A receipt in deleted state or not exposed by the
provider cannot be confirmed or ruled out. No unrelated account logs or credentials
were searched.

Three offline parser replays confirmed:

- The old completed stream yields the independently reconciled 28,020-token total.
- The D2 stream retains unknown usage and a null complete total.
- Replaying the completed old stream with a timed-out outer execution retains its
  28,020 known counters, but the current parser still marks whole-call usage partial.
  It has no independent request-receipt channel to establish completeness after
  an outer timeout. This replay is a control, not recovered D2 usage.

Detailed comparison, source hashes, audit checks, replay results, and the bounded
next-live specification are in `/Users/jackal-work/Developer/.wbc-evaluations/d2-offline-audit-20261111-3ar0dbuu`.
The audit checked that every existing D2 campaign file remained byte-identical.
The old unknown attempt `50412df5f22942c9b66adefac90bc4a9` and its null total remain
unchanged. Historical unknown cost is not replaced with 28,020 or zero.

#### Defined next-live protocol; initial admission pending

This subsection records the protocol fixed at the offline-audit checkpoint.
Its admission statements describe that checkpoint. The follow-up below records
the later authorization of stage 1 only, its execution, and its stop.

The next protocol is fixed in the external `next-live-spec.json`. It is not an
executable frozen campaign and grants no automatic retry. Its readiness conditions
have not been met. This audit changes no CLI defaults or existing allowances.

Before dispatch:

- Make diagnostic-only per-request receipts durable outside ephemeral runtime
  state. Use normal native trust. Do not add coding-agent lifecycle hooks or bypass
  trust. Do not copy authentication or unrelated runtime databases into evidence.
- Verify offline that a completed request receipt survives an outer timeout and
  cleanup. Check missing, partial, duplicate, mismatched, cancelled, and stale
  receipts. Keep semantic acceptance separate from complete usage after failure.
- Reconcile every started request with its matching session/turn and usage. Preserve
  valid counters. Missing or inconsistent receipts still block later dispatch.
- Restore concise, source-specific report guidance without removing any rule,
  assessment, required citation, or unknown. Recheck material size offline.
- Freeze exact runtime bytes, prompt, schema, source/contracts, tool identities,
  receipt collector, normal-trust setup, and independent oracle results.
- Record a separate explicit new allowance. Do not reset, edit, reuse, or relabel
  the old blocked ledger, and do not clone a project merely to bypass admission.
  The new allowance cannot make the combined historical cost complete.

Fixed staged bounds:

| Stage | Cases | Maximum contexts | Observed-token allowance / reservation |
| --- | --- | --- | --- |
| 1 | Go legal parser, with all 30 duties | 1 | 50,000 / 50,000 |
| 2 | Go bad parser, Rust legal parser, Rust bad parser; all language duties | 3, one per case | 150,000 total; 50,000 per context |

Request `gpt-6.1-sol` at medium reasoning. Each context has a 240-second reviewer
limit and a 300-second whole-review deadline. These are test bounds, not latency
predictions. The complete new allowance is at most four fresh contexts and 200,000
observed tokens. Cached input stays inside input. There are no automatic retries
or hard provider-spending guarantees. Prior unknown cost remains separate and null.

Stop after stage 1 even if it completes. Inspect the actual report, citations,
independent primary-rule adjudication, and reconciled request/native usage before
admitting stage 2. A legal primary control needs supported TYPE-02 and ERR-01 pass
rows. A bad control needs a supported violation of either rule for the independently
confirmed invalid-input success. Other applicable unknowns remain unknown; passing
these primary controls does not imply whole-policy acceptance or general accuracy.

Any unknown or inconsistent usage, timeout/cancellation, invalid receipt, changed
frozen input, process leak, or allowance exhaustion stops later contexts. Do not
extend a deadline and continue a retry sequence. D2 remains implemented with live
semantic qualification incomplete until this bounded path has actual evidence.

#### Durable receipts and the single Go legal follow-up

The user authorized durable receipt work, offline verification, and then exactly
one Go legal control at 240 seconds and 50,000 observed tokens. The four-context
round limit was a ceiling, not permission to execute the other cases. D2 remains
**implemented; live semantic qualification incomplete**.

Implemented in [review_receipts.py](../../wbc/review_receipts.py):

- Diagnostic-only Pre/Post capture into an external per-call directory. Records
  are bound, locked, flushed, fsynced, and atomically published before acknowledgment.
  Temporary workspace and auth-reference cleanup cannot delete those receipts.
- Strict event identity, order, pairing, counters, and native-stream reconciliation.
  Known counters survive partial execution. Missing, duplicate, malformed, unpaired,
  or inconsistent evidence keeps the complete total null and blocks later calls.
- Independent request usage can remain complete after an outer timeout/cancellation
  when every request has a valid completed receipt. This never accepts late semantic
  output. Native and request counters remain separate and cached input is counted once.
- A minimal isolated reviewer profile. Only the two diagnostic hooks are enabled;
  normal native UI owns their trust. WBC does not write or copy active trusted hashes.
  No coding-agent lifecycle integration or public installation operation was added.
- Pre-dispatch prompt/schema/collector/profile snapshots and actual argv/options,
  plus durable reservation/settlement writes. Historical usage binds immutable run
  artifacts. Current profile identity remains part of semantic evidence validation.
- The qualification runner stops after the Go legal case on every outcome. There
  is no automatic continuation to the other three cases or automatic retry.

Offline verification passed before the paid control:

| Check | Actual result |
| --- | --- |
| `WBC_NATIVE_TESTS=1 WBC_KEEP_TRIALS=1 python3 -m unittest discover -s tests -v` | All 54 tests passed, with no skipped tests: 46 protocol/evidence methods and 8 real-tool methods |
| New [receipt tests](../../tests/test_review_receipts.py) | Normal completion, completed receipts before timeout/cancel, in-flight interruption, cleanup, missing/duplicate receipts, invalid identities/digests/counters, stream disagreement, and failed native-attempt pairing passed |
| Admission after unreconciled usage | Offline controls denied later reservations; no new model call was used to test denial |
| Real collector subprocess | Wrote durable filtered receipts; runtime removal left them intact; no credential/transcript content was retained |
| Real CLI SIGTERM control with synthetic Codex events | Preserved the Pre receipt, removed owned reviewer/child processes, and returned unknown usage |
| `python3 tests/package_smoke.py` | Installed wheel loaded the collector and both complete packs; real provider checks and synthetic review/receipt/status controls passed without sibling imports |
| Native `/hooks` UI | Both diagnostic hooks were inspected and trusted separately; the UI showed two active hooks and none needing review; no model request ran during setup |

The protocol transport tests use synthetic Codex events and mock native trust only
inside test processes. They do not bypass trust for a real model call. The canary
used the normally approved isolated profile. Native trust state was never created
by WBC code or copied from the old experiment. One initial UI launch failed because
stdin was not a terminal, and a second hit a native terminal-reader error. Opening
the normal UI with `--no-alt-screen --no-daemon` worked. These setup failures made
no model requests and are not extra review attempts.

Local logs are `/tmp/wbc-receipts-regressions.log` and
`/tmp/wbc-receipts-package.json`. Copies, exact runtime source bytes, fixtures,
independent Go oracle results, normal-UI trust evidence, and the frozen allowance
are retained under:

`/Users/jackal-work/Developer/.wbc-evaluations/d2-go-legal-receipts-20261111-aw7sa2kp`

The frozen protocol admitted only `go-legal`: one fresh context, no retry,
`gpt-6.1-sol` at medium reasoning, a 240-second reviewer timeout, a 300-second
whole-review deadline, and a 50,000-token reservation/observed allowance. It linked
the old unknown attempt without changing its ledger. The original source fixture
and all 30 Go duties were preserved. The independent Go oracle and full
format/vet/test/race prerequisites passed before review.

The one live attempt timed out after **240.029 seconds**. Its durable journal has
one valid PreModelRequest and no PostModelRequest. The native stream has only the
two start events. No final report or valid semantic row was received. The source,
runtime, and prior unknown ledger remained unchanged.

Reconciliation therefore returned exit 2, semantic unknown, incomplete coverage,
and partial usage with a null complete total. Zero known counters do not mean zero
cost. The Pre receipt survived workspace/auth-reference cleanup; the owned reviewer
process was reaped. A later local reservation control against this same ledger was
denied with `Prior reviewer usage is unknown; later paid calls are blocked`. That
control started no model request. The other three cases were not admitted or run.

`reconciliation.json`, `frozen.json`, `frozen-source-manifest.json`, the per-call
`dispatch.json`, native stream, request receipts, result, and artifact manifest
retain the evidence. The console log is `/tmp/wbc-receipts-canary.log`, also copied
into the external root. Both the earlier cost and this attempt's total remain
unknown. No combined complete historical total is claimed. The 50,000-token bound
is an observed-usage control, not a provider hard spending cap.

Receipt persistence and offline controls are implemented and verified. The actual
Pre path ran and persisted. A live completed Post receipt and semantic judgment
were not exercised by this timed-out control. Its cause is not established by the
duration alone. D2 status stays unchanged. Stop here; do not extend the deadline,
retry the canary, spend the remaining round ceiling, or start D3.

#### Bounded cancellation: offline implementation and verification

The user's offline termination-path audit found that the then-current
`wbc/common.py:run` immediately sent SIGKILL at timeout. A synthetic worker retained
only Pre under that runner. A separate SIGINT control retained a cancelled Post
with unknown usage. Its original record remains unchanged at
`/Users/jackal-work/Developer/.wbc-evaluations/d2-termination-audit-20261111-6dx0gf0q/audit.json`.
That result identified a cleanup gap. It did not explain the model's 240-second
latency or prove that cancellation would recover usage.

The shared runner now signals the owned leader with SIGINT and allows a two-second
bounded grace, capped by the remaining outer deadline. It then forcibly cleans up
the owned group and uses a bounded leader reap. Children can finish durable receipt
writes after a cooperative leader exits. Repeated interruption and excessive output
end grace promptly. Normal completion sends no interrupt. Remaining children cannot
extend the verification deadline.

The primary timeout/cancellation/stale/deadline verdict remains final. Late exit 0
or a valid full pass report cannot establish acceptance. Valid receipts may establish
usage independently. Unknown usage and incomplete cleanup still block later paid
calls. The [architecture](../ARCHITECTURE.md#bounded-cancellation-and-result-cutoff)
records the signal, cutoff, and cleanup limits. Public CLI operations and the shared
exit-code table remain unchanged.

Actual offline verification:

| Control | Observed result |
| --- | --- |
| Cooperative timeout | Received SIGINT, wrote a cancelled Post and late JSON, exited 0; command stayed timeout and semantic output was discarded |
| Cooperative cancellation with unavailable usage | Retained Post but complete total stayed null; a later local reservation was denied |
| Receipt-writing child after leader exit | Child remained able to finish its receipt; its late semantic output was not accepted |
| Unresponsive leader and child | Grace expired, owned group received SIGKILL, leader was reaped, and the child stopped; unrelated control process stayed alive |
| Outer deadline | Capped grace; an already expired deadline left zero grace |
| Output amplification during grace | Ended grace promptly without replacing the original cancellation reason |
| Normal completion / leftover child | No interrupt on clean completion; child drain could not extend the command deadline |
| Controller interruption during normal child drain | Forced cleanup and returned interrupted instead of success |
| Late full-rule pass through the core | A protocol-valid 30-row pass emitted during real cleanup returned incomplete; it did not erase a matching current finding |
| `WBC_NATIVE_TESTS=1 WBC_KEEP_TRIALS=1 python3 -m unittest discover -s tests -v` | All 65 tests passed, no skips: 57 protocol/process/evidence methods and 8 real-tool methods, including real Go/Rust checks |
| `python3 tests/package_smoke.py` | Installed wheel passed both provider checks and synthetic review/receipt/status controls without sibling imports |
| Prior ledgers | Both original unknown ledgers remained byte-identical and denied local reservation probes; no model call was used to verify denial |

Definitions are [test_process_cleanup.py](../../tests/test_process_cleanup.py) and the
late full-report control in [test_review.py](../../tests/test_review.py), alongside
existing receipt/native regressions. These controls use real local subprocesses
and synthetic model events. They are not live Codex/model cancellation or semantic
qualification. No model call, native trust change, deadline extension, or retry ran.

Final logs are `/tmp/wbc-grace-regressions-final.log` and
`/tmp/wbc-grace-package-final.json`. Source copies, durable process evidence,
cleanup metadata, receipt reconciliation, test logs, package identity, and original
ledger hash checks are under:

`/Users/jackal-work/Developer/.wbc-evaluations/d2-graceful-cancel-20261111-uu_3l4jn`

`final-verification.json` records the 65-test result and zero model calls.
`final-process-controls.json` and `final-controls/` retain raw local evidence.
Earlier 64-test output in this directory is an intermediate local checkpoint,
not the final source verification. Both historical unknown costs stay unknown.
D2 remains **implemented; live semantic qualification incomplete**. Paid calls
remain blocked. No new live call or later milestone is admitted by this fix.

## D3: Package and reversible installation

Complete `install`, `doctor`, and `uninstall` for the built-in language providers.
Use one project configuration path and external state location. Record owned files
and edits. Preserve unrelated project instructions, hooks, and user configuration.
CLI-only installation must work without a supported native host.

Done when:

- A built artifact installs in a clean environment and all implemented commands
  load bundled rules and adapters through their WBC namespaces.
- Install/reinstall/uninstall and interrupted/failed setup controls preserve user
  content and do not affect neighboring projects or existing WBG/WBR installations.
- `doctor` reports actual tool/configuration readiness without making a paid model
  call by default or claiming that setup proves conformance.
- A selected language root is unambiguous. Unsupported layouts and missing facts
  have concrete explanations instead of guessed policy or silent partial coverage.
- Credentials stay outside review material. Installation does not write native
  trust hashes or borrow authentication from a different host.

## D4: Codex integration

Extend the same installation path with the Codex adapter. Map native start/resume,
actual-change hints, completion, and interruption to the shared operations.
Deliver authoritative guidance and current findings into the same coding agent's
context. The adapter must not implement a separate checker or verdict calculator.

The routine completion path runs deterministic checks. Semantic review requires
an explicit request or an explicitly selected automatic policy. Bound actionable
repair continuations per originating turn. WBC owns only its checker/reviewer
processes, not the coding-agent session.

Done when:

- The installed artifact activates through normal native trust with no trust bypass.
- Native unchanged/edit/shell-write and temporary multi-file-breakage controls
  establish the declared cadence without general write blocking.
- The same agent receives a supported finding, repairs or rebuts it, and obtains
  fresh verification. Raw logs, model receipt, and repair are separate observations.
- Incomplete results are directly available even when the host exits zero or a UI
  warning is absent. Unknown reasons and budget limits remain visible.
- Native interruption, late/stale results, no-change suppression, and continuation
  limits preserve current evidence and stop only WBC-owned work.
- Compaction behavior is verified before claiming uninterrupted guidance through
  compaction. Any unsupported lifecycle path has an explicit fallback and limit.

## D5: Product qualification

Run the relevant shared/provider/host regressions against the built artifact.
Use real tool checks for each supported language scope and native host trials
for each advertised automatic path. Keep protocol tests, semantic calibration,
installed execution, and native activation results distinct.

Done when:

- Both language baselines and explicit exception records survive packaging and
  the extracted path. Required duties are neither lost nor silently relabeled.
- Supported clean, source-failure, incomplete, stale, mixed-result, and operational
  failure cases agree across CLI, JSON/human output, and the host adapter.
- Language-specific environment/build boundaries are tested or declared unsupported.
  Unknown project facts are valid outcomes; misleading support claims are not.
- Limits, installation rollback, artifact ownership, credential handling, and
  whole-episode usage reporting meet the documented contract.
- No unresolved defect contradicts an advertised behavior. Reports retain valid
  user-project unknowns rather than invent evidence to make a release test green.

Keep regression definitions in the repository. Keep generated runs, disposable
projects, model output, and trial evidence outside product trees. Tests should
challenge behavior and evidence invariants, not merely repeat implementation steps.

## D6: Release and initial adoption

Prepare a versioned local release artifact, installation/use instructions, supported
scope matrix, compatibility notes, and known limits. State which language/host
paths were actually qualified. Do not claim general quality gains or cost savings
from the earlier two-task pilot.

Document a controlled opt-in transition for an existing Go or Rust project.
Compare resolved obligations and project facts before switching its integration.
Create fresh WBC evidence. Old WBG/WBR reports are historical inputs, not automatic
proof of WBC acceptance. Existing `wbg` and `wbr` behavior remains available; this
plan does not require automatic redirects, a bulk migration tool, or removal.

Done when an installed release can complete the declared guidance/check/explicit
review/feedback/fresh-verification path on representative supported projects, with
reproducible evidence, reversible installation, and an honest support statement.
A valid incomplete user-project result is not itself a release failure.

## Later qualification tracks

The whole product can extend through the same boundaries without widening its job:

- Claude Code and Pi automatic adapters need their own readiness, native delivery,
  interruption, and repair evidence. CLI access does not qualify native activation.
- Another language needs a real rule/evidence basis, provider-specific tool/scope
  behavior, and positive/negative controls. Do not start a registry or new host
  implementation merely to add a language.
- Mixed-language acceptance needs explicit ownership and checks for its interface
  obligations. It is not achieved by aggregating independent language passes.

These are separate tracks, not hidden requirements for the first Go/Rust and Codex
release. Do not start them or another broad trial campaign to rescue a weak result.

## Current next action

The first-release plan is complete. No development milestone is active. Keep
maintenance, public publication, real-project opt-in, and later qualification
tracks separate from the completed release. Start them from an explicit task.
Dated records below retain their checkpoint results, including earlier incomplete
states. They do not override the current delivery map or final acceptance.

D1 through D6 are complete within their declared scope. The
[D5 qualification audit](#d5-qualification-audit-2026-11-12) records the artifact,
A–G matrix, fresh native controls, evidence reuse, limits, and planner acceptance.
The local 0.1.0 release and both adoption rehearsals passed planner acceptance.
See the [D6 record](#d6-implementation-2026-11-12). The first-release plan is complete
within its declared scope. Public publication and real-project integration changes
were not performed. They require explicit instructions.

Preserve earlier failed controls and unknown usage. V3 exceeded its request bound;
v8 exceeded its per-request token bound. Neither becomes a passing campaign.
Scripted native lifecycle evidence and real-model receipt/repair evidence support
different claims. Uninterrupted compaction remains unqualified. Full semantic
acceptance does not follow from product qualification. Earlier dated states do
not supersede the current milestone table or matrix.

### Earlier closure record (historical)

D1 is complete. D2 remains **implemented; live semantic qualification incomplete**.
On 2026-11-12, the user accepted closure of bounded cancellation and its offline
verification. That item is closed. No model call ran for that change. Both previous
unknown ledgers remain intact. The 240-second timeout cause and native usage
recovery remain unestablished.

### Single authorized transport control: 2026-11-12

The user authorized the proposed single transport control with “approve it and
run”. Before dispatch, the allowance fixed one fresh `gpt-6.1-sol` context at
medium reasoning, a 240-second request timeout, a 300-second outer deadline,
and a 15,000 observed-token reservation and allowance. No retry was authorized.
The token allowance was not a provider spending cap. The command reused the
existing read-only adapter settings and approved diagnostic profile. Its only
prompt requested `{"transport":"ready"}`. It received no language rule pack.

The request completed in **6.194 seconds**, with exit code zero and the exact
requested JSON. One Pre receipt and one completed Post receipt matched the native
stream. Both sources reported **8,862 input tokens, zero cached input tokens,
and 15 output tokens: 8,877 total**. The separate allowance has one settled attempt
and no in-flight reservation. An offline admission check rejected another
reservation because the one-call allowance was exhausted. No second call ran.

The external summary script used the wrong receipt field path after durable
settlement. The summary was rebuilt offline from the unchanged receipts. This
error did not lose receipts, change usage, or trigger another request. The result
records this recovery. Frozen inputs and both old ledger hashes still match.
The temporary workspace, auth reference, and owned process group are absent.
No product runtime code changed, so provider regressions were not rerun for this
transport-only experiment. Artifact hashes and document links were checked.

Evidence is outside the product tree:
`/Users/jackal-work/Developer/.wbc-evaluations/d2-minimal-transport-20261112-fy0ghzqv`.
It retains `authorization.json`, the exact prompt, schema, command, source snapshot,
native stream, Pre/Post receipts, settled ledger, `result.json`, recovery record,
and `artifact-manifest.json`.

This result establishes completion and usage reconciliation for this minimal
request. It does not explain the previous full-review timeouts or recover their
unknown usage. Their ledgers remain unchanged, and the historical complete total
remains unknown. It does not qualify full-rule review or D2 semantic judgment.
D2 remains **implemented; live semantic qualification incomplete**.

Stop after reconciliation. Further paid calls need separate authorization and a
fixed scope and budget. No remaining case allowance was consumed or reactivated.
D3, native integration, and automatic review stay on hold. Preserve all historical
evidence and keep transport completion, usage completeness, and semantic
acceptance distinct.

### Autonomous work and offline contract audit: 2026-11-12

The user requested one session to coordinate implementation and verification.
Work in bounded batches: inspect the current contract, make justified changes,
run relevant checks, obtain an independent review, and resolve supported findings.
The user does not need to relay messages between sessions. This is a development
practice, not a new WBC workflow manager or automatic semantic-review feature.
Stop for a decision only when the work needs missing authorization or changes the
agreed scope. D3 remains paused. A request for a new bounded live allowance is
pending; it does not authorize dispatch.

An independent read-only source review found no confirmed receipt, timeout, or
semantic-acceptance defect that requires a runtime change. It identified one
candidate experiment: ask the model for citation paths and line ranges, then let
the controller attach hashes and exact quotes from the frozen delivered source.
Use a distinct transport version if this is implemented. Keep canonical validation,
all 30/21 obligations, all four assessment fields, response identity checks,
unknowns, and violation triggers and consequences. Reject invalid paths and ranges;
never silently repair a supplied wrong hash or quote.

This candidate may reduce copying. It is not evidence of lower cost, faster review,
or a cause of the earlier timeout. No product contract changed during this audit.
The independent source review is not live semantic qualification. Paid calls remain
blocked until a separate allowance is explicitly authorized. Historical ledgers
remain unchanged.

Audit verification: all 65 tests passed with `WBC_NATIVE_TESTS=1`, including real
Go and Rust checks. All 18 local file links in this document resolve. No model
request ran. Package isolation was not rerun because no runtime or package code
changed.

### Session authorization and lower-reasoning control: 2026-11-12

The user authorized paid experiments for this session without repeated approval.
This supersedes the pending authorization above. Authorization does not clear
unknown usage, reset ledgers, or remove declared stop conditions. The admitted
round retained four calls at most, 240 seconds and 50,000 observed tokens per call,
and 200,000 observed tokens in total. These are observed allowances, not hard
provider spending caps. No automatic retry was admitted.

The trial changed reasoning from `medium` to `low`. It preserved the complete
rule sets, source contract, output schema, model, and read-only reviewer settings.
This was a candidate experiment, not a product default change. Frozen fixtures
and independent oracle results preceded dispatch. The trial used the actual
`operate("review")` path and resolved the existing native-approved diagnostic
profile through a symlink. No hook trust record was copied or fabricated.

Only Go legal ran. It timed out after **240.372 seconds**, including **0.362106
seconds** of graceful cleanup. One durable Pre receipt, no Post receipt, and no
final report remain. Usage is `partial`; `complete_total` is null. Zero known
counters mean no observed usage, not zero cost. The remaining three cases were
automatically stopped. An offline admission probe confirmed that the unknown
attempt blocks another reservation.

Independent review verified the execution path, admission conditions, outcome,
and 405 artifact hashes. Offline reconciliation reproduced the partial usage.
Both historical ledgers remain unchanged. The owned process group, temporary
workspace, and auth reference are absent. No runtime defect was established, so
no product code or defaults changed. This attempt does not establish semantic
accuracy, lower cost, or the cause of the timeout. It also shows that graceful
cancellation does not guarantee a Post receipt or usage recovery.

Evidence is outside the product tree:
`/Users/jackal-work/Developer/.wbc-evaluations/d2-low-reasoning-session-20261112`.
It retains authorization, the trial runner, frozen source and fixtures, oracle
results, product receipts, the new ledger, summary, and `reconciliation.json`.
No provider regression was rerun because runtime code did not change.

D2 remains **implemented; live semantic qualification incomplete**. D3 stays
paused. Further paid dispatch is blocked by unknown usage, not missing user
permission. Do not create another allowance to bypass that condition. Continue
only offline diagnosis under the current evidence and scope until the condition
can be resolved.

### D2 wire v2 implementation and qualification: 2026-11-12

The user directed continued work through D2 completion and retained session-wide
paid-trial authorization. This permits a separate human-directed qualification of
the revised implementation. It does not reset or settle any old ledger. The
product still blocks later calls in a ledger with unknown usage. The prior
offline-only stop above records the earlier state, not a new permission request.

Native response schema v2 moves citation hash and quote copying to the controller.
The reviewer still selects the evidence path and integer line range and supplies
every semantic field for all 30/21 duties. WBC expands exact references from frozen
material, rejects extra fields and invalid ranges, and applies the unchanged
canonical schema v1 validator. Both reports have retained hashes. Invalid rows
preserve supported sibling violations. This is a narrow output contract change;
it does not reduce semantic duties or establish a latency improvement.

All 72 tests passed with real Go/Rust checks. Added v2 controls cover strict
identities and versions, malformed paths and ranges, injected hash/quote fields,
check-only evidence, Unicode/CRLF lines, raw/canonical artifact mutation, fresh
repair, failed rebuttal, stale output, and a full pass arriving during timeout
cleanup. Independent source review found no acceptance defect after the requested
test additions. These are protocol and lifecycle tests, not live calibration.

The new live round admits four contexts at most, with 600 seconds per call, a
660-second outer deadline, a 50,000 observed-token reservation per call, and
200,000 observed tokens total. No automatic retry is allowed. A transparent native
CLI wrapper enables local request logging only; its bytes and the native binary
are frozen. Full rules, frozen projects, contracts, oracle results, model, medium
reasoning, diagnostic trust, and product admission remain explicit. All three
earlier unknown ledgers are preserved. Each stage is reconciled before another
dispatch. Unknown usage, an invalid report, control mismatch, or a limit stops the
round. The changed deadline and protocol prevent attributing any improvement to
one variable alone.

Evidence root:
`/Users/jackal-work/Developer/.wbc-evaluations/d2-wire-v2-qualification-20261112`.
Qualification completed. The acceptance and limits follow. D3 has not started.

### D2 completion: 2026-11-12

D2 is **complete within its declared acceptance scope**. The implementation,
failure controls, and narrow live semantic calibration now have separate evidence.
All 30 Go and 21 Rust obligations remain. No baseline was weakened to obtain a pass.

| Live control | Rows | Target TYPE-02 / ERR-01 | Exit | Seconds | Observed tokens |
| --- | --- | --- | --- | --- | --- |
| Go legal | 30 | pass / pass | 2 | 181.514 | 38,528 |
| Go bad | 30 | violation / violation | 1 | 164.473 | 37,650 |
| Rust legal | 21 | pass / pass | 0 | 110.780 | 30,425 |
| Rust bad | 21 | violation / violation | 1 | 135.880 | 31,155 |
| Total | 102 | Four target controls matched | — | — | 137,758 |

Each context has one Pre and one Post receipt. Native final counters and durable
receipts agree for input, cached input, output, and total usage. The round used
111,547 input and 26,211 output tokens, with zero cached input. All calls stayed
below their 50,000-token reservations and the 200,000-token round allowance. No
retry or extra model call ran. Each exhausted product allowance rejected an offline
reservation probe without changing its ledger.

Independent review inspected every returned row against frozen source, contracts,
checks, and separate oracle results. Both legal parsers satisfy the target duties;
both bad parsers report success for invalid input. Their findings and citations
are supported. Other judgments remained within the actual fixture scope. Go
`VULN-01` stays unknown because vulnerability-workflow evidence is absent. Go legal
therefore returns 2; narrow control success does not turn it into full acceptance.
Rust legal received complete acceptance only for its frozen declared scope.

Acceptance evidence:

- Four real legal/bad language controls passed independent semantic adjudication.
  Report validity alone was not the judgment oracle.
- All 72 tests passed with `WBC_NATIVE_TESTS=1`, including real Go/Rust checks.
  Strict v2 references, all rows, explicit exclusions, sibling violations, freshness,
  changed-source repair, failed rebuttal, cancellation, late pass suppression,
  unknown usage, exhausted allowances, and unsupported setup retain their controls.
- The final installed wheel passed both real providers and synthetic v2 review
  outside the source tree, without sibling imports. Evidence is under
  `/Users/jackal-work/Developer/.wbc-evaluations/wbc-package-smoke-gwf2t_en`;
  wheel SHA-256 is `98628302811ff02140156e52e4a428359df2952454e1800b8219b8e682135913`.
- Offline reconciliation reproduced all raw-to-canonical reports and assessments,
  checked runtime and fixture bindings, verified retained hashes, and confirmed
  cleanup of all owned process groups, workspaces, and auth references.
- `status` read all four live results in the frozen environment without a model
  call. It retained each exit code, all semantic rows, and complete usage. All 43
  local file links and anchors in the README and three active documents resolve.
- Independent contract and outcome review found no unmet existing D2 criterion.

The qualification root above retains `reconciliation.json` and
`independent-adjudication.json`, alongside frozen inputs, actual commands, reports,
receipts, ledgers, oracle results, and source copies. Historical attempts and all
three unknown ledgers remain unchanged. Their complete cost remains unknown;
137,758 is the completed new round's usage, not the historical project total.

Limits remain: this is targeted calibration of one small parser contract per
language. It does not measure general defect detection, quality gains, false-positive
rates, or cost savings. Both protocol and deadline changed, so this result does not
establish why the older calls timed out. D1 unsupported scopes remain unsupported.
Native coding-agent delivery and repair integration belong to D4. D3 and later
milestones have not started.


### D3 completion: 2026-11-12

This records the initial D3 completion claim and its actual test results. A later
P1 audit found that matching bytes and permissions did not prove publication.
The original controls missed an identical-content cross-state collision. The
[D3 ownership repair](#d3-ownership-repair-2026-11-12) below supersedes this
record's ownership qualification and completion claim. The CLI now exposes `install`, `doctor`, and
`uninstall` for the built-in Go and Rust providers through the shared core.
The [installation contract](../ARCHITECTURE.md#d3-cli-installation-contract) records
configuration, ownership, recovery, readiness, and support limits.

| Acceptance criterion | Actual verification |
| --- | --- |
| Self-contained artifact and bundled namespaces | Clean external venv ran all seven CLI operations for both providers. Exact bundled baseline bytes matched. Sibling package imports were unavailable. Real checks and synthetic v2 review passed. |
| Reversible setup and isolation | Regression controls passed fresh/repeat install, fresh/repeat removal, pre-existing configuration, later user edits and permissions, missing files, symlinks, publication collisions, failed setup, interrupted setup, abrupt process exit, pending recovery, project isolation, and WBG/WBR and unrelated-file preservation. Evidence and unknown usage bytes remained intact. |
| Actual readiness without paid review or conformance claims | Real Go/Rust tool identities and provider scope resolution passed. Missing tools returned 2. Doctor left pending setup unchanged. Setup reported no paid calls, unverified project facts, and incomplete full policy acceptance. |
| Explicit root and concrete gaps | Controls rejected mixed roots, nested Go modules, local Go replacements, a Cargo root under a parent workspace, unknown Cargo members, invalid policy, and state inside the project. Rust's missing async fact remains explicit. |
| Credentials and native trust remain separate | CLI-only setup writes only its project configuration and external ownership state. It does not read host authentication or configure native trust. Existing review authentication and trust regressions passed. No paid model call ran. |

Verification commands and results:

- `WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v`: **87 tests passed**,
  including real Go format/vet/test/race and Rust format/Clippy/test checks.
- `python3 tests/package_smoke.py`: **passed**. The wheel ran outside the source
  tree after its copied build source was removed. Both providers passed setup,
  repeat setup, doctor, removal, repeat removal, guidance, real checks, status,
  synthetic v2 review, a source failure, and user-edit preservation controls.
- `git diff --check`: passed. Local links and anchors in the README and all three
  active documents were checked after these edits.

External artifact evidence:
`/private/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-af_7wb5e`.
Wheel SHA-256:
`c153cd9776a3ef3545a78783224e1b72fe6dd1389be32f518c51a87538eb88c3`.
The directory retains build/install output, every installed command's output,
the wheel, isolated venv, projects, and external evidence. Regression output and
document link results are retained there as separate D3 observations.

Limits: installation currently requires POSIX locking, hard links, and directory
synchronization. Unsupported language scopes remain unsupported. Doctor verifies
setup prerequisites, not dependencies, project fact truth, deterministic results,
semantic judgments, or model receipt. Changed owned configuration and partial or
changed publication files are preserved for explicit manual resolution. Uninstall
retains evidence and ledgers. No historical unknown ledger was reset or settled.
No D4 hook, automatic review, agent launcher, repair workflow, or release automation
was added. D4, D5, and D6 remain planned.


### D3 ownership repair: 2026-11-12

The P1 cross-state ownership defect is fixed. D3 is complete within its declared
scope after this repair and its new controls. D4 has not started. The initial
87-test record and wheel hash above remain historical evidence; they did not
establish isolation for identical-content publication collisions.

The defect was in the ownership proof. A pending journal recorded intended
creation. Recovery and removal treated matching bytes and permissions as proof
of successful publication. A could therefore adopt or delete B's configuration
when B published through another state location before A's exclusive link.

Created configuration now retains its publication hard link as an identity
witness. The committed journal records device and inode. Recovery and removal
require the configuration and witness to be the same regular file. Removal also
requires unchanged content and permissions. Publication identity is checked even
when another installer wins before the existence guard. An interrupted successful
link can recover before journal commit because its witness survives. The retained
link also prevents inode reuse from transferring ownership to a replacement.
Missing witnesses and old records without publication proof return 2. They do not
acquire removal rights from matching content. Manual resolution is required.

Actual verification:

- All **93 tests passed** with `WBC_NATIVE_TESTS=1`, including real Go/Rust checks
  and **20 installation tests**. Six new controls cover another state winning
  inside publication, another state winning before the existence guard, unstaged
  pending recovery, identical-content replacement, legacy or lost witnesses, and
  interruption immediately after linking. Existing cancellation, baseline,
  user-edit, isolation, usage, and trust controls still pass.
- The rebuilt isolated wheel passed all seven commands for both providers, real
  clean/failing checks, exact baseline-byte checks, and synthetic v2 review.
  Added installed-module controls ran the identical-content cross-state collision
  with real provider scope resolution for both Go and Rust. A's recovery, doctor,
  and uninstall returned 2 and preserved B's inode and bytes. B could still verify
  and remove its own file. A could then clean its own staged file. No sibling
  imports were available.
- The README and active architecture now document the retained witness and the
  safe failure of old or missing ownership evidence. Local links and anchors were
  checked. `git diff --check` passed.

External evidence:
`/private/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-vzf54hyz`.
Wheel SHA-256:
`4f1f6858e26084cfb840fdc1f610dd45025abd709f7b18c97ca718f726382d3d`.
The directory retains the wheel, isolated environment, command output, both
installed collision controls, regression output, and document-link results.

The witness is an owned project file, not a second policy configuration. Removing
or replacing it makes ownership unknown and blocks automatic deletion. Atomic
replacement of configuration also requires manual resolution, even with identical
bytes. POSIX and existing language-scope limits remain. No paid model call ran.
No historical ledger, native trust record, or host authentication was changed.
No D4 operation was added or started.

### D4 implementation and qualification: 2026-11-12

D4 is complete within the qualified scope in the current matrix below. The
[final acceptance](#d4-final-acceptance-2026-11-12) closes the remaining evidence
gaps. Earlier dated incomplete states describe their checkpoints. D5 has passed planner
acceptance within its declared scope. The [adapter contract](../ARCHITECTURE.md#d4-codex-adapter-contract) defines
the interface and explicit CLI fallback.

The installed CLI is `codex-cli 0.167.2`. Its embedded command-hook input schemas
and generated app-server definitions were inspected without a model call.
The [official hook reference](https://learn.chatgpt.com/docs/hooks) describes
normal trust, context fields, Stop continuation prompts, interrupt limits, and
`SessionStart(source=compact)`. Pre/Post model-request hooks are diagnostic only.
They do not establish lifecycle activation or model delivery.

The adapter extends `install --host codex`; CLI-only setup stays the default.
It calls the existing shared `prepare`, `status`, and early/full `check` paths.
Core exit codes stay intact in feedback. Native transport exit 0 never establishes
a WBC pass. All 30 Go and 21 Rust obligations remain. No automatic semantic
review, coding-agent launcher, application repair, or trust approval was added.

The matrix below is current. Dated verification records below it retain their
original results. Protocol fixtures do not establish native model behavior.

| D4 acceptance path | Qualified evidence | Result and limit |
| --- | --- | --- |
| Normal trust activation | Native UI folder and exact hook review for Go final wheel and Rust v8-v10; hooks/list confirms activation | Qualified without trust bypass; installation alone is not activation |
| Start/resume guidance and model receipt | Final-artifact native startup provenance audit: 30 Go and 21 Rust complete duties plus feedback contract before first assistant item. Go revised-wheel resume/model receipt and Rust v8/v10 real-model receipt | Qualified. Startup provenance uses scripted transport; actual model receipt is separate evidence |
| Shell edits and early/full cadence | Go native shell observations; Rust scripted native writes and v8/v10 real-model writes; real language checks | Qualified for separate language roots; early diagnostics do not block writes |
| Same-agent repair and fresh verification | Go agent repaired actual test failure and obtained fresh full checks. Rust v10 read current WBC test failure, changed eight to seven, and obtained fresh full checks | Qualified. Agent owns repair; no automatic semantic pass |
| Unchanged-source and duplicate-finding suppression | Go/Rust same-session actual native scripted controls reuse current evidence without duplicate checks or offers | Qualified deterministic lifecycle control; no extra real-model repeat is required |
| Untracked files, deletion, temporary breakage | Go native addition/deletion and two-step rename; Rust v8 helper addition/deletion and current E0425 feedback during temporary rename | Qualified cadence observations. V8 campaign remains a token-bound failure; no final repair is inferred from it |
| Direct incomplete status | Final native stale controls return core 2; Rust v9 reports unavailable/stale evidence honestly; v10 exact shared-state status returns current 2 with semantic gaps | Qualified. Host transport 0 is not core success; deterministic success is not full acceptance |
| Interruption and owned cleanup | Actual native Go/Rust shell controls interrupt the real checker, stop owned leader/child, retain unrelated sentinel, and suppress late output; installed lifetime-pipe regressions | Qualified with scripted transport. Idle Esc is not active cancellation; arbitrary host/process death is unsupported |
| Stale/late suppression | Actual native Go/Rust source mutation during real checking produces stale core 2 and no findings/repair offer; active interruption suppresses late delivery | Qualified with scripted transport and delivery-boundary regressions |
| Continuation bounds | Go/Rust actual native scripted controls each offer two distinct actionable bindings, then stop; same-session duplicate controls do not reset allowance | Qualified deterministic ceiling. Other hooks and host decisions remain outside WBC ownership |
| Compaction or explicit fallback | V10 native agent explicitly runs prepare, early/full check, and exact shared-state status; requested review retains D2 controls | Explicit fallback qualified. Uninterrupted manual/automatic compaction delivery is not claimed |
| Separate Go and Rust paths | Complete 30/21 baselines, installed real tools, native lifecycle controls, and separate real-model receipt/repair observations | Qualified for declared roots. Mixed-language aggregate, remote, and subagent lifecycle remain unsupported |
| Trial admission and accounting | Pinned executable launch; frozen plans and standing-authorized new records; positive/negative native observer controls; v9/v10 complete reconciled bounded trials | Qualified controls within recorded limits. V3/v8 failed bounds stay failed; historical unknowns stay unknown; no hard spending guarantee |
| D4 boundary | Independent implementation/evidence review, 175 native-enabled tests, package smoke, and final startup audit | D4 complete within this matrix. D5 and D6 are complete within declared scope. Local release acceptance and full semantic acceptance are separate |

Actual offline verification:

- `WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v`: **119 passed**.
  This includes the original D1-D3 controls, **26 Codex protocol/installation
  controls**, and real Go format/vet/test/race and Rust format/Clippy/test checks.
  No model or reviewer call ran. Durable controls are in
  [test_codex.py](../../tests/test_codex.py).
- `python3 tests/package_smoke.py`: **passed**. The source build copy was removed
  before installed execution. Both exact baselines loaded without sibling imports.
  Both providers passed real checks, synthetic v2 review, D3 collision controls,
  scoped Codex setup/doctor/removal, installed early/full feedback, simulated
  repair with fresh checks, and installed native cross-state ownership collisions.
  Synthetic events and review reports are explicitly not native model evidence.
- The final wheel SHA-256 is
  `19ac784947bd184af92358104c0da5af02072b72381058c0cacaf7a435f1eaad`.
  Its full installed evidence root is
  `/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-wtaqqzk5`.
- Direct discovery used only app-server `initialize` and `hooks/list`. It started
  no thread or model turn. The empty-home, untrusted result is an observation of
  that setup only. It is not a global claim that hooks are unavailable.
- All **52** local document links and anchors resolve. `git diff --check` passes.
  Every packaged Python/data file matches the current source bytes. Both prepared
  native trial roots pass installed doctor and real checks. Their direct status
  explicitly reports missing native activation. Separate same-agent repair,
  continuation-limit, and unavailable-checker fixtures have expected real-tool
  oracle exits 1, 1, and 2 for both languages.

The external qualification root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-codex-20261112`.
It retains the wheel, copied regression output, official reference, local schemas,
native discovery output, real fixture oracles, frozen stage inputs, and a concrete
`trial.json`. `installed-trial.json` identifies the installed interpreter and two
prepared language roots. Raw transcripts and future model output belong there,
outside the product tree. QA request collectors are diagnostic fixture files,
separate from the unchanged installed WBC hook definitions.

The frozen trial uses `gpt-6.1-sol` with medium reasoning. It permits at most
24 native model-request attempts total, 12 per language, one active session,
300,000 observed tokens total, and 150,000 per language. Reserve 20,000 tokens
before another attempt. Each language has 900 seconds; the round has 1,800.
Count failed attempts, host retries, continuations, and compaction. No automatic
trial retry or semantic reviewer call is allowed. Missing usage, unsupported
delivery, wrong model, any bound, or a control mismatch stops the round. Request
hooks cannot block model requests; the operator must interrupt at a bound. These
are admission and observed-use limits, not a provider spending guarantee.

The operator must review the project and exact definitions through normal native
trust before activation. The prepared sequence covers unchanged start/resume,
shell and ordinary changes, temporary breakage, supported repair, incomplete
evidence, continuation bounds, interruption, stale output, and compaction. If the
bounded round cannot establish a required path, preserve that gap. Do not expand
the allowance, retry, or claim completion. The original proposal was not authorized
or started at the implementation checkpoint. The user explicitly authorized this
exact frozen trial in the subsequent D4 continuation request. The separate
`user-authorization.json` record binds that approval to the original plan and
installed-artifact record. Neither frozen file was changed. No old session
authorization, usage ledger, or historical unknown was reset or reused.

Authorized preflight: native dispatch has **not started**. The wheel and its retained
copy still match SHA-256 `19ac784947bd184af92358104c0da5af02072b72381058c0cacaf7a435f1eaad`.
All 18 packaged Python/data files match installed modules and current source.
All 539 selected frozen files match the retained manifest. These include the plan,
installed-artifact record, collector, fixture inputs, hook definitions, and local
interface definitions. The installed CLI remains `0.167.2`. The 26 Codex offline
tests passed again. Both installed doctors returned 0. Fresh full Go
format/vet/test/race and Rust format/Clippy/test checks passed. Both direct status
commands returned 2 with missing native activation and incomplete full policy
acceptance. No confirmed D4 defect or runtime change resulted.

The inspected interactive CLI processes had no working directory in either trial
fixture. Computer Use denied access to iTerm2. No session was launched, trusted,
prompted, or cancelled. Normal project and exact-hook trust, the effective session
model, live request accounting, model-visible history access, and an immediate
operator interruption path remain unconfirmed. The pre-dispatch safety condition
therefore prevents the first model request. The operator must establish the Go
session and these controls before the unchanged start/resume stage. This is a
native-action handoff, not a request to approve paid use again.

This continuation dispatched **0 native model-request attempts** and observed
**0 trial tokens**. Historical unknown usage remains unknown. The round clock has
not started. No paid round was stopped or retried. Every native acceptance gap in
the table above remains open; no stage was marked passed. D4 remains incomplete,
and D5 has not started. Preflight evidence is retained in
`authorization-preflight.json` and `authorization-check-summary.json` under the
existing external qualification root.

#### Native handoff inspection: 2026-11-12

The next continuation confirmed the access restriction. Computer Use lists iTerm2
but denies access to `com.googlecode.iterm2` for safety reasons. No alternative UI
path, trust bypass, session launch, prompt, or cancellation was attempted. The
available task connector can list/read tasks and send prompts. It does not expose
the complete native settings, hook-trust, and immediate interruption controls
needed for this frozen operator-controlled CLI trial. Sending a task prompt is
therefore not an admissible substitute.

Local help still reports `codex-cli 0.167.2`. It supports explicit root/model/config
options, inline scrollback, and `debug prompt-input`. The latter has no session-ID
option and does not prove an existing live session's prompt. Official documentation
provides `/status`, `/model`, `/debug-config`, `/hooks`, `/keymap`, and `/export`
inspection paths. Their operation in a trial session remains unobserved. Read-only
native state inspection found no thread rooted at either exact trial fixture.
The inspected interactive CLI processes also had no working directory in either
fixture. Task titles alone were not treated as session identity evidence.

The existing authorization matches the unchanged plan and installed-artifact
record hashes. All 539 previously selected frozen files match the manifest.
Both wheel copies match the authorized artifact hash. All 18 packaged files match
the installed files and current product source. No defect was confirmed. No
product code changed, and no full offline suite or real language checks were
repeated. The prior real Go/Rust preflight evidence remains historical evidence.

The external `handoff-20261112/` directory retains `verification.json`,
`OPERATOR-HANDOFF.md`, `observe-usage.py`, and `display-verification.json` under the
same qualification root. The handoff gives the exact Go fixture command and
frozen settings. Its installed lifecycle commands retain the frozen Python runtime.
It requests normal project and exact-hook review, copied native settings and
hook status without credentials or trust hashes, native history access, a visible
receipt display, and an available native interrupt binding. The operator was asked
to keep the session idle and return the records before any model action. No paid
approval was requested again.

Four offline collector cases retained synthetic Pre and completed/failed/cancelled
Post inputs, omitted synthetic prompt/error fields, and emitted no context.
Three separate display controls verified known counters, a missing-usage warning,
and a wrong-model warning. Their files use separate synthetic directories. The
read-only display scans the original live receipt location, never launches or
interrupts an agent, and does not certify usage completeness or enforce limits.
No live receipt directory existed at inspection. Ordered request identities,
complete usage, history delivery, effective reasoning, and active-turn interruption
still need actual native evidence. A chat export that omits delivered context is
not model-receipt proof. Any control observable only after dispatch stays provisional;
the first admitted request must establish it or the round stops immediately.

All six D4 acceptance rows remain incomplete: normal activation; native change
cadence; same-agent receipt and repair with fresh verification; native incomplete
result delivery; interruption/freshness/continuation controls; and compaction.
The missing pre-dispatch controls prevent admission. This continuation dispatched
0 native requests and observed 0 trial tokens. The clock remains unstarted. No
paid round was stopped or retried, no allowance changed, and no historical ledger
was reset or settled. D5 has not started.

#### Native startup and resume observations: 2026-11-12

The operator completed normal project and hook trust in the native UI. Local
inspection found all five lifecycle and both diagnostic trust entries enabled.
The operator showed `Interrupt Turn` bound to `Esc`, started the live receipt
display, and exported the idle conversation. Active-turn interruption remained
provisional. WBC did not launch or own the native session or write trust records.

The admitted Go session was `01a1cdf4-aea3-7670-a341-3bc82c3c5fbe`. The operator
submitted the frozen unchanged prompt, exited, resumed that same saved session,
and submitted the same prompt again. Native turn context confirms the exact Go
fixture, `gpt-6.1-sol`, and medium reasoning for both requests. Each request has
one completed Pre/Post pair. Native last-request and cumulative counters match
the diagnostic receipts.

| Control | Requests | Input tokens | Cached input tokens | Output tokens | Total tokens |
| --- | --- | --- | --- | --- | --- |
| Go startup | 1 | 40,399 | 13,184 | 101 | 40,500 |
| Go resume | 1 | 58,465 | 40,320 | 80 | 58,545 |
| Total | 2 | 98,864 | 53,504 | 181 | 99,045 |

Cached input stays inside input totals. Both model-visible histories contain WBC
developer context with the full Go pack and feedback duties. Both agent responses
identify `write-better-go-baseline` version `1.1.0` and missing semantic review.
Unchanged turns ran no automatic checks and requested no repair continuation.
Current status accurately reported stale preflight evidence: the native binding
differs from the retained full-check binding only in `environment.PATH`.
This is observed incomplete-result delivery, not a source defect or policy pass.

The round is **stopped before another dispatch**. Go has 50,955 observed tokens
remaining, less than the last unchanged request's 58,545. The next required stage
uses tools and can cause multiple requests. It cannot safely fit the frozen
language allowance. No configured token ceiling or deadline was exceeded. The
20,000-token reservation is an admission reservation, not a per-request maximum;
actual usage was counted in full. No allowance was expanded or transferred, and
no retry, reviewer call, Rust request, or D5 work ran.

D4 remains **incomplete**. Go startup/resume activation and guidance receipt now
have narrow native evidence. Native source-change cadence, same-agent repair,
active interruption, stale-check cancellation, continuation bounds, compaction,
and all Rust native paths remain unqualified. No runtime defect was established.
Continue offline diagnosis only under this round; another paid round requires
separate authorization with a revised concrete plan. Preserve this stopped round
and all historical unknown ledgers.

External evidence is under
`/Users/jackal-work/Developer/.wbc-evaluations/d4-codex-20261112/native-round`.
It retains `round-reconciliation.json`, selected native WBC context and responses,
receipt hashes, and the second admission. The first admission and reconciliation
remain under `handoff-20261112/` and `native-round/first-request/`. Product code
did not change. No runtime regressions were rerun for this evidence-only update.

#### Offline context diagnosis and reduction: 2026-11-12

The user requested continued work here after the native round stopped. This work
was offline. No additional native request or semantic review ran. The stopped
round still has two requests and 99,045 complete observed tokens. Its frozen wheel,
plan, request receipts, and historical unknown ledgers remain unchanged.

Inspection found repeated provenance in native context. Each startup/resume
payload included the same 6,401-byte binding twice, once in guidance and once in
current status. Each user-prompt payload repeated it again. Host instructions and
skill listings also contribute context; WBC does not change those host settings.
This is a concrete short-feedback gap under the PRD, not evidence that any baseline
obligation should be removed.

The adapter now projects context for presentation. Guidance retains all complete
30/21 obligations and exceptions, project declarations, limits, and feedback
duties. A binding digest replaces the inline inventory. Current status retains
findings, exact gap reasons, usage, verdicts, scope, and project declarations.
It does not repeat complete rule definitions. Linked delivery records still retain
the full core results, bindings, and obligations. Core checks, acceptance, receipt
status, and continuation limits are unchanged. The 192 KiB cap still reports an
explicit delivery gap rather than truncating obligations.

Offline replay used the four retained native event payloads:

| Payload | Previous bytes | Revised bytes | Reduction |
| --- | --- | --- | --- |
| Go startup | 47,684 | 34,917 | 26.77% |
| Go resume | 47,650 | 34,883 | 26.79% |
| Each user prompt | 9,029 | 2,490 | 72.42% |

These are serialized message bytes, not measured model tokens, latency, or cost
savings. Startup and resume still resend complete guidance. Existing conversation
history remains intact. The revised runtime has no live qualification result.

Actual verification:

- All **121 tests passed** with `WBC_NATIVE_TESTS=1`, including real Go/Rust tools
  and 28 Codex controls. New controls preserve exact rule/exception data, current
  findings, gaps, partial usage, binding references, and full retained results.
- The rebuilt isolated wheel passed both real providers, all seven commands,
  synthetic v2 review, ownership collision controls, and installed native payload
  projection with complete rule definitions and full external provenance.
- The new wheel SHA-256 is
  `d2ef35cd1b1d497491c1be839882935e7b3ae0f0a19ccd8c908dbff806c2dd86`.
  Its evidence root is
  `/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-0pt86uqi`.
  It was not substituted into the stopped native fixtures or their hook commands.

Diagnosis and regression evidence is under
`/Users/jackal-work/Developer/.wbc-evaluations/d4-codex-20261112/offline-context-diagnosis`.
It retains `payload-replay.json`, regression output, and package smoke output.
D4 remains incomplete. A future proposal must account for full input, including
cached input, host context, context growth, and multiple requests per tool/repair
stage. Scope it to a bounded native control with adequate reservations. Smaller
serialized payloads do not authorize a new call or establish general support.

#### Proposed focused Go repair control: 2026-11-12

Offline preparation is complete for a **proposed new round**. It has no paid
permission and no native dispatch. The stopped round remains stopped at two
requests and 99,045 tokens. Its allowance is not transferred or reactivated.
D4 remains incomplete. D5 has not started.

The concrete gap is native source-change delivery and same-agent repair under the
[adapter contract](../ARCHITECTURE.md#d4-codex-adapter-contract). The single Go fixture
has `Value` returning 42, a fixed test expecting 43, and an independent contract
requiring 43. The coding agent must make an ordinary native comment edit, receive
current supported full-check feedback, repair the implementation in the same
session, and obtain fresh full deterministic checks. The test and contract stay
fixed. No semantic reviewer, Rust control, compaction, separate interruption
campaign, or separate continuation-limit campaign is included.

External preparation and evidence are under
`/Users/jackal-work/Developer/.wbc-evaluations/d4-go-repair-proposed-20261112`.
This directory is separate from the stopped round. It retains the frozen wheel,
source-byte comparison, installed module identities, fixture, policy, lifecycle
hooks, diagnostic hooks, operator commands, exact paid prompt, receipt collector,
observed-use display, reconciliation procedure, and offline results. Generated
projects and model evidence stay outside the product tree.

Actual offline verification:

- The previously verified wheel matches all 18 current packaged source/data files.
  Its SHA-256 remains
  `d2ef35cd1b1d497491c1be839882935e7b3ae0f0a19ccd8c908dbff806c2dd86`.
  It was reused without a rebuild and installed in a separate external runtime.
  The earlier 121-test and isolated package evidence remains applicable to these
  unchanged product bytes. It was retained as reused evidence, not a new run.
- Normal scoped install and doctor passed. Installation used ownership journals
  and retained publication witnesses. Native trust was not written or bypassed.
  The QA-owned policy declares the fixed contract. A final real full Go check
  reports format/vet passes and supported test/race failures for 42 versus 43.
  Preflight checks use separate state and cannot stand in for native findings.
- An installed subprocess protocol replay delivered all 30 obligations and the
  contract declaration. A simulated edit caused full-check feedback. A simulated
  repair produced a different binding and fresh passing full checks. The fixed
  test remained unchanged. Full semantic acceptance remained incomplete. This
  replay is not model receipt or native repair evidence.
- All 28 Codex adapter tests passed again against the separately installed
  runtime. This is a targeted protocol/installation run, not a native host trial.
- External diagnostic controls paired multiple completed requests within one
  turn. They rejected wrong session identity and incomplete usage. Missing new
  approval/readiness produced a denied diagnostic admission. Further synthetic
  controls checked reservations, request/token bounds, failed-attempt stops, and
  matching/mismatched native counters. Diagnostic hooks cannot block provider
  requests or guarantee spending limits.

The proposed allowance keeps `gpt-6.1-sol` with medium reasoning: at most 12 native
request attempts, 1,200,000 observed tokens including cached input, a 100,000-token
reservation before each attempt, a 100,000-token observed request bound, 300 seconds
per request, and 1,200 seconds for the round. The round clock starts at the first
request and never resets. The planning basis is the measured 40,500–58,545 tokens
per request. Twelve requests at 58,545 tokens use 702,540 tokens; the remaining
497,460 allows for full host instructions, complete rules, tools, accumulated
context, and repair requests. Byte reductions supply no assumed token savings.
These are observed-use controls, not provider spending guarantees.

Keep one active session, no automatic trial retry, no semantic reviewer call, and
at most two WBC repair continuations per originating turn. Missing usage, wrong
model/reasoning, unexpected retry, unsupported delivery, a control mismatch, or
any request/token/time bound stops the round. Without a reliable observer and
immediate operator interrupt control, do not dispatch. Normal native project and
hook trust, the effective session ID/root/model/reasoning, actual model-context
access, and the new paid authorization must be reconfirmed before admission.
Operator setup is separate from paid prompt submission. WBC never launches or
owns the coding-agent session.

Passing this control would establish only its observed Go path. Semantic gaps,
other native lifecycle paths, Rust qualification, and D4 completion remain open.
No product runtime or baseline obligation changed during this preparation.

#### Focused Go native observation and authorization: 2026-11-12

The user approved the proposed focused Go round and its stated limits. Do not ask
for paid authorization again within that scope and allowance. The approval is
retained in the new round's `authorization.json`. It is not backdated. It does not
reactivate the old round, erase denied admissions, or authorize an automatic retry.

Inspection found that the operator's native session had already completed the
fixed prompt before this approval was recorded. WBC did not launch the session
or dispatch another prompt. The observed session is
`01a1ce54-307b-7fb1-868c-35ed6c1f9dc7`, rooted at the new Go fixture. Native metadata
and the actual turn context confirm CLI 0.167.2, `gpt-6.1-sol`, and medium reasoning.

Actual native evidence establishes this narrow behavior:

- An ordinary shell tool appended the requested comment. PostToolUse ran early
  checks without blocking the edit. The first Stop ran full checks and reported
  current supported test/race failures: `Value() = 42; want 43` at
  `value_test.go:7`. The race command failed the same test; no data race was shown.
- Native history contains the actual model-visible WBC repair prompt and the
  correlated agent response. The agent read the full delivery record, actual
  test/race outputs, and current implementation through an ordinary tool call.
- The same session and native turn changed only the return value from 42 to 43.
  WBC issued one repair offer. This host kept repair inside the same turn; no
  separate UserPromptSubmit or new native turn was observed for that offer.
- A later Stop ran new full checks on the repaired binding. Format, vet, tests,
  and race all passed. Result envelopes, command output hashes, changed bindings,
  source snapshots, and current fixture bytes were verified. Tests, contract,
  policy, hooks, ownership witness, wheel, and installed modules stayed unchanged.
  Full semantic acceptance remains incomplete for all 30 Go obligations. The
  agent's final text said 31; that assertion is incorrect and does not change the
  delivered pack or acceptance result.

All five ordered Pre/Post request pairs have complete usage. Per-request totals
are 31,513; 32,381; 34,491; 41,885; and 42,850 tokens. Totals are 181,992 input
(including 147,584 cached input) plus 1,128 output, or **183,120 tokens**. Each
request's counters and the cumulative total match actual native token-count
records and session metadata. No failed request or retry appears in these records.
The requests stayed below the stated observed request/token/time bounds. There
was one originating native turn. These observations establish no general token
savings or provider spending guarantee.

The controlled-round acceptance remains **incomplete**, separately from complete
usage and the observed repair path. All five diagnostic admissions recorded
`admitted: false`: no pre-dispatch readiness or approval files were present.
Their prior-known counters were zero because expected session identity was absent.
The post-hoc audit supplies the observed native identity for reconciliation; it
does not replace or revise those original admission records. Normal native trust
UI, live observer readiness, and an available operator interrupt control were not
observed. Hook execution alone does not establish normal trust without bypass.
Computer Use explicitly denied iTerm2 access during this audit; no bypass ran.

Every full-check subprocess receipt reports complete cleanup. Native turn
completion is observed; host-session exit is not. The installed fixture and hooks
remain intact to preserve evidence. No uninstall, fixture restore, ledger reset,
new model request, semantic review, or trial retry ran during this audit. An
ordinary direct status from the audit environment returned incomplete; it does
not replace the native final full-check evidence.

Evidence is under the new round's `native-observed-audit-v2/`. It retains selected
actual model context, feedback, responses and tool items, native identity and
counter provenance, full failure/pass results, source snapshots, receipt pairs,
original admission observations, and artifact hashes. The initial audit output
also remains retained; its counter comparison was corrected to compare the same
four fields because native receipts additionally report reasoning/cache-write
counters. No native receipt or frozen preparation artifact was changed.

No further paid request is needed to establish this focused observed path.
The admission/trust/observer gaps prevent a full controlled-round pass. D4 remains
incomplete. Other lifecycle paths, Rust native qualification, semantic evidence,
and release qualification remain open. D5 has not started. Product runtime bytes
are unchanged, so the existing full regressions and package evidence were reused;
no runtime regression rerun is claimed for this evidence-only update.

#### Operator transcript review: 2026-11-12

The user supplied the native terminal and live observer output. This evidence
confirms the session/root/model/medium reasoning already established by native
history. The terminal shows Workspace permissions with approval, the enabled
project configuration layer, and a launch command without bypass flags. It also
shows supported full-check feedback, the same-agent repair, and the final current
full-check result. The native session is idle at the transcript's end; host exit
is not established. The normal `/hooks` trust-review interaction and interrupt
binding are not shown.

The transcript resolves one earlier unknown: the observer was running. It was
not usable as a live usage control. Its expected session came from the absent
`native-readiness.json`, so the expected identity was null. Every actual receipt
was rejected by the combined session/model/turn/agent condition. The displayed
zero known tokens therefore does not mean zero usage, and this error is not
proof that the native model or session was wrong.

The chat handoff omitted a concrete readiness-registration step before the
monitor and paid prompt. That preparation gap caused the live display to reject
otherwise valid receipt identities. It must not be attributed to failed Go repair
or corrected by rewriting historical admissions. Future setup must register and
verify the expected identity before dispatch. No new round or retry is started
by this review.

Offline reproduction used the same frozen observer and original receipts.
Its default invocation reproduced all ten identity errors. Supplying the actual
session ID through a separately labeled post-hoc observation file produced five
complete pairs and 183,120 tokens with no receipt issues. This confirms the prior
native counter reconciliation; it does not establish pre-dispatch admission,
normal trust review, or live limit enforcement retroactively.

Sanitized findings and both observer outputs are retained under the new round's
`operator-transcript-review/`. Account and workspace identifiers from the pasted
terminal were not copied. Original frozen artifacts, receipts, denied admissions,
and stopped-round records remain unchanged. The observed Go repair path passes;
controlled-round acceptance, semantic acceptance, and D4 remain incomplete. D5
has not started. No product code changed and no paid request was sent.

#### Versioned external preparation and current matrix: 2026-11-12

The current D4 acceptance matrix above now includes the observed Go shell-edit,
model receipt, same-agent repair, and fresh full checks. Those paths are no longer
labeled wholly unobserved. Controlled-trial acceptance remains incomplete. All five
original diagnostic admissions remain denied. Missing expected identity explains
the unusable live observer; it does not establish a wrong native session or model.
The independent post-hoc reconciliation remains usage evidence only.

New offline preparation is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/d4-native-controls-v3-20261112`.
It adds a versioned standalone QA helper, new Go/Rust fixtures, real-tool oracles,
exact stage prompts, frozen control hashes, command forms, readiness and approval
templates, a bounded campaign proposal, and one `OPERATOR-HANDOFF.md`. No frozen
script or historical record was replaced. No historical readiness file was added.
The completed Go repair case is not repeated.

Durable preparation definitions are [d4_preparation.py](../../tests/d4_preparation.py)
and [test_d4_preparation.py](../../tests/test_d4_preparation.py). They are external QA
controls, not packaged WBC operations or a coding-agent launcher. Registration
requires an observed session ID and hash-bound operator evidence. It creates a
new readiness file exclusively. The pre-dispatch check reports missing expected
identity before any request. Each Pre diagnostic retains its admission separately
from receipt capture. A prior denied admission stops that round. The observer
keeps known partial counters, a null incomplete total, failed-attempt stops, and
specific identity errors. Per-language and aggregate bounds remain separate.
Diagnostic usage does not establish native counter reconciliation, semantic
acceptance, controlled-trial acceptance, or provider spending enforcement.

Actual verification:

- All **14 new offline QA tests passed**. They cover initial missing readiness,
  complete same-turn request pairs, partial counters, failed receipts, wrong
  session/model, pending/in-flight receipts, receipt tampering, changed readiness
  evidence, exclusive registration, denied-admission preservation, separate paid
  approval, reservations/deadlines, and aggregate bounds. The first local helper
  run exposed an import-path dependency. The standalone helper removed that
  dependency; the failed result and correction remain in external QA evidence.
- The new installed wheel matches all **18** current packaged source/data files.
  Its hash remains
  `d2ef35cd1b1d497491c1be839882935e7b3ae0f0a19ccd8c908dbff806c2dd86`.
  The existing **121-test**, isolated package, and **28 installed Codex-test**
  evidence is reused for unchanged product bytes. No new full-suite run is claimed.
- New scoped Go/Rust installs and doctor checks passed. Full Go format/vet/tests/
  race and Rust format/Clippy/tests passed. Separate fixed-test failure oracles
  returned 1. Unavailable-checker oracles returned 2. Separate 12-second QA checker
  oracles passed. All 30/21 obligations remain visible; full semantic acceptance
  stays incomplete. These are installed deterministic checks, not native trials.
- The actual new pre-dispatch command returned 2 with explicit missing identity,
  missing readiness observations, and missing new campaign authorization. No
  readiness or approval was fabricated. The frozen history hash inventory is
  checked separately from the new proposal.
- Retained synthetic observer cases cover complete, partial, mismatched, failed,
  and missing-readiness inputs. All expected results passed. All **3,540** selected
  historical files remain unchanged. All **60** local document links and anchors
  resolve. `git diff --check` passes. The new root's `verification.json` and
  `frozen-additions.json` retain the final checks and proposal hashes.

The proposed broader campaign is **not authorized or dispatched**. It keeps
`gpt-6.1-sol`, medium reasoning, one active operator-owned session, no automatic
retry or semantic reviewer, and at most two WBC continuations per origin. It
proposes 24 requests and 3,600,000 total observed tokens, with 12 requests and
1,800,000 tokens per language. Each request reserves 150,000 tokens and has a
150,000-token observed bound and 300-second limit. Each language has 1,800 seconds;
the campaign has 3,600 seconds. Count cached input once in total input. Count all
host requests, failures, tool follow-ups, continuations, and compaction. Planning
uses actual 31,513–58,545-token requests and the observed growth to 42,850 tokens.
No token saving is inferred from message bytes. Stop if a stage cannot fit the
remaining limits. This ceiling does not guarantee completion of every stage.
No prior allowance is transferred, reset, expanded, or reactivated.

Prepared stages cover normal trust activation, unchanged suppression, shell writes,
untracked addition/deletion, temporary two-file breakage, direct incomplete status
under the native environment, stale output, active interruption and process
ownership, the native continuation ceiling, and Rust repair. Manual compaction is
optional only within remaining admission. Otherwise use the documented explicit
CLI fallback; automatic compaction remains unqualified without actual evidence.

Read-only interface inspection found the completed operator task and its actual
turn history. The connector has history and prompt operations, but no immediate
interrupt or normal hook-trust control. Local CLI help still has no session-ID
option for `debug prompt-input`. Official hook and developer-command pages were
opened through the OpenAI Docs skill. No denied iTerm2 access was retried or
bypassed. The handoff limits user work to operator-owned native startup, trust and
settings review, native prompts, and immediate interruption. The assistant performs
ordinary shell preparation, readiness registration, monitoring, and reconciliation.
The old host's exit must be observed before a new trial session opens; idle or
`notLoaded` task status does not prove exit.

No product runtime, rule pack, exception, acceptance semantic, old ledger, frozen
hook, or original authorization changed. This continuation dispatched **zero**
native model requests and no reviewer calls. The new campaign needs one separate
approval for its exact proposal, followed by recorded native readiness. Existing
focused-Go approval remains intact. D4 is incomplete. D5 has not started.

#### D4 v3 campaign authorization and native readiness: 2026-11-12

The user approved the exact frozen broader campaign with: "approve and no need
ask again". Approval is recorded in the v3 root's `authorization.json` and both
language authorization files. The campaign proposal SHA-256 is
`828c716a8d675678c2d8d08b011ba612a87d4986c8452bee4941701c97ad1ae2`.
No further approval question is needed within that campaign's scope and limits.
The earlier proposed status and denied preflight remain historical records; no
frozen file was rewritten. The original round and focused-Go approval remain
unchanged. This approval does not remove readiness checks or frozen stop bounds.

Authorization preflight verified all 16 frozen additions, all 3,540 selected
historical files, and all 18 packaged/current/installed source files unchanged.
The available native task connector and read-only interactive process inventory
show no session at either new trial root. The connector still lacks immediate
interrupt and normal hook-trust review controls. No denied application access was
retried. Process cwd and `notLoaded` task status do not prove a previous host exit.

Both actual pre-dispatch checks now recognize the recorded approval. They return
2 for missing native readiness, including the expected session identity, normal
trust observations, observer readiness, interrupt binding, and previous host exit.
No readiness facts were fabricated. The assistant has completed the available
shell preparation. The operator must open the Go session without a model prompt,
complete the normal native review, and provide the observations together. The
assistant will then register identity and operate the observer and shell checks.
`AUTHORIZED-HANDOFF.md` under the v3 root gives this single native-action handoff.

This authorization continuation dispatched zero native requests and no reviewer
calls. Neither language clock nor the campaign clock has started. No retry,
allowance transfer, source restore, or historical admission change ran. Existing
runtime regressions and package evidence are reused for unchanged bytes. D4
remains incomplete. D5 has not started.

#### D4 v3 execution here and request-bound failure: 2026-11-12

The user then instructed: "proceed it here". The assistant used the supported
shell tool's interactive terminal for external QA operation. No iTerm2 access,
trust bypass, coding-agent launcher in WBC, or product workflow manager was added.
The previous task connector inspection was too narrow: that connector lacks the
needed controls, but the separate shell terminal can operate the native UI.

The new Go session is `01a1ce85-9884-74e3-b1c3-f54f583882c0`. Normal native folder
trust and exact-hook review showed the seven frozen lifecycle/diagnostic hooks.
Native trust activated them without bypass flags. `/status`, `/debug-config`, and
`/keymap` established the exact fixture root, CLI 0.167.2, `gpt-6.1-sol`, medium
reasoning, enabled project layer, and Esc interrupt binding. The idle setup host
exited normally with code 0. The same unpaid session was then resumed with trusted
hooks. This was not a model trial retry; no model request had yet occurred.
The recorded previous-host-exit fact applies only to that new setup host. Exit
of the historical focused Go host remains unknown and is not relabeled.

The actual new session's native history and base instructions were readable before
paid dispatch. Selected instructions and source hashes were retained outside the
product tree, without account identifiers or trust hashes. Native model receipt
remained a separate later observation. The observer first displayed the explicit
missing expected identity. Concrete readiness registration then created
`go/native-readiness-v2.json` for the actual session. Both the direct gate and
running observer reported `admitted: true`, with no issues, before dispatch.
The campaign and language authorizations remained bound to the frozen proposals.

Observed native behavior:

- The resumed SessionStart delivered all 30 complete Go obligations and the fixed
  contract. Actual model context and the correct agent response are retained.
  An unchanged prompt and Stop ran no checks and offered no continuation.
- Ordinary shell calls created and deleted an untracked Go source file. Each
  mutation triggered early checks. Read-only shell calls suppressed duplicate
  checks. The agent renamed the function call before its declaration in separate
  writes. The intermediate undefined function produced current vet feedback but
  did not block the second write. The final full format/vet/test/race checks passed.
- A later staged policy selected the deliberately unavailable QA checker. The
  agent copied the exact policy and added the requested source comment. Native
  Stop ran full checks and returned current incomplete status, the unavailable
  checker reason, and all 30 semantic gaps, without a forced continuation. The
  final Stop's UI output is observed; no later model receipt of that final result
  is claimed. Direct native CLI status was not run.
- The first unchanged stage used one request. The mutation stage used seven,
  against six planned. The incomplete stage used five, against three planned.
  The assistant started that last stage with only four requests left. This was an
  external planning error. Prior observed request growth did not justify that
  small headroom. The tool-mediated observer and interrupt loop was not reliable
  enough to hold the frozen request bound.

The round is **stopped with a control failure**. The observer snapshot showed
12 requests, with the twelfth in flight, and reported the Go request bound. The
next native input call sent Esc. By the time that input took effect, request 13
had completed. Its original diagnostic admission is denied and remains unchanged.
There is no native Interrupt delivery record, so this does not qualify active
interruption or checker cancellation. No request 14, trial retry, Rust request,
compaction, semantic review, allowance transfer, or D5 work ran. The native Go host
then exited normally with code 0. The owned observer was stopped separately.

All **13** request pairs have complete usage and independently match each native
request counter, cumulative native counters, and session metadata. Per-request
totals are 29,876; 30,770; 31,553; 31,670; 32,458; 33,616; 34,416; 34,815;
36,278; 36,528; 37,353; 38,180; and 38,440. Total usage is **445,953 tokens**:
444,875 input, including 417,536 cached input, plus 1,078 output. Cached input is
counted once in input. The CLI exit summary's 28,417 excludes its separately
shown cached input; it must not replace the full observed total. The largest
request was 38,440 tokens; maximum measured request duration was 10.246 seconds.
The first Pre to final Post interval was 294.581 seconds. Token/time bounds were
not exceeded. The Go request limit of 12 was exceeded by one. Complete usage and
successful first-stage admissions do not erase that violation or make the broader
controlled campaign pass.

Evidence is under the v3 root's `here-native/`. It retains sanitized terminal
setup and live operation, actual native identity/context/response/tool items,
request and native counter reconciliation, preserved admissions, real failure/pass
receipts and snapshots, `incident.json`, and the actual exit result.
`campaign-stopped.json` records the control mismatch. Original frozen scripts,
plans, hooks, authorizations, prior five denied admissions, and the original
stopped round are unchanged. Only the declared new Go source and staged policy
changed; its fixed test, contract, hooks, wheel, and installed modules did not.

A new durable QA regression retains a synthetic thirteenth request after a
12-request diagnostic bound. It verifies complete usage remains visible while
further admission is denied and controlled acceptance is not established. All
**15** preparation tests pass. No product runtime defect was established or fixed.
Unchanged product bytes reuse the earlier 121-test, isolated package, and 28-test
installed evidence. No new full runtime suite is claimed.

The later offline preparation revision adds stage headroom from actual turn
counts. It keeps two request reservations above the larger of the stage estimate
and prior observed turn counts, plus the full matching token reservations. Replay
of the retained eight-request checkpoint requires nine stage reservations and
rejects starting the incomplete stage with four requests left. The revision has
**18 passing preparation tests**. Its replay explicitly reports
`live_stop_control_qualified: false`. This guard corrects the demonstrated planning
decision; it does not establish a hard provider limit or timely interruption.
The frozen v2 helper and failed campaign remain unchanged. The new external copy
is `here-native/d4_preparation_v3.py`; no frozen hook points to it and it was not
used for a paid retry.

Normal trust, revised Go resume, unchanged suppression, untracked/deletion, and
multi-file cadence now have native observations. The current matrix above records
them separately from the failed campaign control. Native direct status, active
interruption, stale/late output, the two-continuation ceiling, compaction receipt,
and all Rust native paths remain open. Full semantic acceptance remains incomplete.
The next work is offline validation of a stop path and stage headroom that can
hold the native request bound. Do not reuse polling-only readiness as proof of
that ability. Preserve the campaign stop and approval; no paid retry or new
approval question is started here. D4 remains incomplete. D5 has not started.

#### Offline native stop controls: 2026-11-12

The user requested continued work after the v3 failure. This continuation stayed
offline. It did not resume any stopped campaign, transfer an allowance, call a
reviewer, or make a real-model request. The concrete gap was the slow
observer-to-Esc path that allowed request 13 after the Go limit of 12.

Official OpenAI documentation and the pinned local interface define request hooks
as diagnostic only. They also expose native `turn/interrupt` cancellation.
Synchronous lifecycle output has event-specific semantics; a stopped hook run is
not itself proof that the agent loop stopped. The investigation used those existing
mechanisms in external QA. No product launcher, workflow manager, general write
interception, provider proxy, or new WBC operation was added.

The external evidence root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-stop-control-offline-v1-20261112`.
A separate native profile points only to a loopback scripted Responses server
and sends no provider authentication. That server rejects credentials, never forwards a
request, and supplies fixed synthetic responses and counters. The model label is
`gpt-6.1-sol`, with medium reasoning; no model inference occurs. Both native HTTP
and stream retry settings are zero. Normal native UI review trusted the seven
fixture hooks. No trust bypass or iTerm2 access ran. Each native process owns one
fresh local test thread, then exits. These are actual native-host protocol controls
with synthetic transport, not real coding-agent or language qualification.

Durable definitions are [d4_stop_hook.py](../../tests/d4_stop_hook.py),
[d4_stop_protocol.py](../../tests/d4_stop_protocol.py),
[d4_native_stop_probe.py](../../tests/d4_native_stop_probe.py),
[d4_scripted_provider.py](../../tests/d4_scripted_provider.py), and
[test_d4_stop_hook.py](../../tests/test_d4_stop_hook.py). The standalone probes require
an explicit external evidence root. Normal unit-test discovery does not start a
host or server. None of these helpers is packaged as WBC behavior.

The candidate control consumes the native event stream directly. After a validated
PostModelRequest receipt reaches the fixture bound, it sends `turn/interrupt` for
the exact owned thread and turn. It verifies a successful RPC response and the
native interrupted completion. It does not wait for another assistant tool turn
or claim that a diagnostic hook can block a request. It reuses the preparation
observer's receipt validation. Usage, cancellation acknowledgement, native turn
status, and semantic acceptance remain distinct.

Actual offline controls:

| Control | Observed result | Limit |
| --- | --- | --- |
| Unguarded local loop | Four scripted requests against a nominal bound of three | Negative reference; no enforcement claim |
| Unsupported PreToolUse `continue: false` | Native hook failed with the unsupported-field reason; the tool ran and request four followed | Not a stop mechanism |
| PostToolUse `continue: false` | Native hook run was marked stopped after request three, but request four followed | The hook-run status cannot qualify the request bound |
| UserPromptSubmit block after exhausted local usage | A later user turn was blocked without another provider request | Does not repair the earlier tool-loop overrun |
| Stop continuation plus `continue: false` | Two synthetic continuations ran; the third Stop ended the loop at three requests | Exercises native Stop precedence, not WBC's semantic repair chain |
| Direct RPC at PostToolUse, bound three | Native turn interrupted at three requests, with a successful acknowledgement | Local scripted tool path only |
| Direct RPC, bound twelve | Five rapid-loop controls held at twelve; each native turn was interrupted and all request receipts were complete | Two controls used the PostToolUse boundary; three used the PostModelRequest boundary. No paid-provider guarantee |
| Deliberately delayed RPC | A 250 ms delay allowed request thirteen; the late interrupt returned no-active-turn error | Negative timing control. Preserve its failure |
| PreCompact stop | Native hook stopped compaction before any local provider request | Explicit stop/fallback only; no uninterrupted-guidance claim |
| In-flight stream cancellation | Native turn interrupted after one local HTTP request, but only its Pre receipt was retained | Complete usage stays null. Missing Post evidence is not a pass |

There are **13 local native cases** and **92 local scripted HTTP requests**.
These are not paid model attempts or billing tokens. Every complete synthetic
request pair independently matches the native per-request and cumulative counters.
The in-flight cancellation remains incomplete. The zero-request compaction case
also has no manufactured complete usage total. All native child processes exited
with code 0. The owned profile daemon and local servers were stopped separately.

Two reporting defects were retained and corrected with versioned additions. An
initial interrupt summary selected a server tool request that shared the client
request's numeric ID. The actual acknowledgement was present in the retained
native event stream. The revised reader uses distinct string IDs and rejects
messages with `method` when matching responses. A regression covers that collision.
An initial aggregate audit expected 104 local requests; the retained case counts
sum to 92. The corrected audit verifies those actual counts. Neither correction
changes a native event, receipt, earlier admission, or historical campaign result.

All **25 D4 QA tests pass**: 18 preparation controls and seven stop-protocol
controls. The native cases retain the failed hook-only and delayed paths as well
as the passing RPC paths. The first audit matched all 6,103 selected historical
files. Final verification matched **6,102** files. One Finder `.DS_Store` metadata
file in the old D4 root changed between checks; its origin is not established.
The difference is retained without restoring bytes or changing a historical
manifest. All trial records still match, including the v3 stop, denied thirteenth
admission, 13 actual request pairs, and 445,953 actual tokens.
Packaged source is unchanged; the existing runtime, package,
and real Go/Rust evidence remains applicable. No new full runtime-suite run is
claimed. All 30 Go and 21 Rust obligations remain unchanged.

This establishes an offline candidate for timely native cancellation. It does not
qualify real-model request control, actual WBC checker cancellation/ownership,
missing receipt recovery, Rust agent repair, or full product support. The current
matrix retains those gaps. The old v3 campaign remains stopped. D4 remains
incomplete. D5 has not started. The next qualification must bind this event-driven
control to an actual WBC checker lifecycle and use fresh, separately scoped trial
records; it must not reuse the old campaign's remaining allowance.


#### Ordinary native shell and checker cancellation: 2026-11-12

The user reviewed the synthetic-tool controls and requested ordinary native tools
and the full checker interruption chain. This work used the actual Codex 0.167.2
host with a loopback scripted provider. It made **zero paid or real-model calls**.
External QA owns all native session setup and RPC control. WBC starts only its
own Python hook worker and checker processes. The stopped original, focused Go,
and v3 rounds were not resumed. Their admissions, limits, and usage remain intact.

Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/d4-native-shell-checker-v1-20261112`.
The [ordinary-tool controller](../../tests/d4_native_checker_probe.py) rejects
client-supplied tool responses. The [loopback provider](../../tests/d4_scripted_provider.py)
emits the ordinary built-in `exec_command`. Native RPC records confirm
`commandExecution`, source `unifiedExecStartup`, the expected cwd, and exit zero.
This tests actual host/tool timing. The provider's fixed counters are protocol
fixtures, not billed model usage or semantic acceptance.

The first case, `native-exec-first`, exposed a product defect on wheel
`d2ef35cd1b1d497491c1be839882935e7b3ae0f0a19ccd8c908dbff806c2dd86`.
Native Interrupt completed and wrote a WBC tombstone. The host killed its Stop
hook parent, but the checker leader and its SIGINT-ignoring child stayed alive.
Only external QA then killed its verified owned group. The unrelated sentinel
survived. The original case summary's `local_oracle_passed: true` describes RPC
acknowledgement only. **Full integration failed.** The audit records this failure
separately without rewriting that summary or its logs.

[The hook worker](../../wbc/codex_worker.py) now uses a private parent-lifetime pipe.
Parent loss and the native tombstone use one interruption latch. The shared core
cleans only its own checker group. The worker retains incomplete evidence and
suppresses late delivery. It does not launch, own, or interrupt a coding-agent
session. [Three regressions](../../tests/test_codex_worker.py) cover normal output,
concurrent interruption sources, and abrupt parent death with a stubborn child
and an unrelated sentinel. The cancellation message says cancellation was
requested; the message alone does not certify cleanup.

The final wheel is
`9acccca844d345e0f1bc288d7c060386c82fbdb38318d2d4f005a454f7c47161`.
All 19 packaged files match current source. The preceding candidate wheel and
its `fixed-native-exec` case remain separate evidence. Normal native folder and
hook review activated the final installation. No trust database bypass was used.
The earlier real-model Go observations still apply to their recorded artifacts;
they do not silently qualify the new worker artifact.

| Final-artifact control | Actual observation | Acceptance limit |
| --- | --- | --- |
| `final-native-interrupt` | Ordinary native shell write triggered early checks. Stop ran real format, vet, tests, and race checks, then the slow declared checker. Native RPC interruption returned acknowledgement and interrupted completion. Both checker processes stopped; the sentinel survived; no external cleanup was needed. WBC retained cancellation and incomplete status. No late Stop completion/output or repair request was delivered | Offline native checker lifecycle passes for this fixture. Interrupted evidence and all semantic gaps remain incomplete |
| `ordinary-shell-bound12` | Eleven ordinary native shell commands completed. The validated twelfth Post receipt triggered direct RPC interruption. Exactly twelve local requests and complete paired receipts were retained | One ordinary-tool timing control. The retained 250 ms delayed failure still disproves a hard request or spending guarantee |
| `final-native-stale` | External QA changed source while the actual full checker ran. All five commands passed on their snapshot, but the core returned stale/incomplete exit 2. Native Stop suppressed stale findings and requested no continuation. The sentinel survived and no checker process remained | Snapshot command success does not establish current code or semantic acceptance |

Fresh verification passed **149 tests**, isolated wheel checks with real Go and
Rust tools, **31 installed Codex/worker tests**, and **69 document links and
anchors**. `git diff --check` passed. Both complete baselines
remain 30 Go and 21 Rust obligations. No rule, exception, finding, or unknown was
removed. `integration-audit.json` separates RPC success from full integration
acceptance. The historical hash audit matched **12,365 of 12,367** selected files.
The two differences are an old native daemon updater log and a removed temporary
lock. The log records a scheduled update followed by `daemon_not_running`. Neither
file was restored. All selected trial records and frozen scripts still match.
The local provider and this control's native daemon were stopped after the tests.
The original missing Post receipt remains unknown. The final direct CLI status also returned exit 2 under the isolated native
environment. No inference is made from message size to token savings.

D4 remains **incomplete**. D5 has not started. The next step is to prepare the
remaining native two-continuation and Rust controls offline, using this final
artifact and fresh scoped records. Any real-model campaign must freeze its exact
request, token, reservation, and time limits before dispatch. It must preserve
one active trial, no automatic retry, no semantic reviewer, and at most two WBC
repair continuations. This work does not create a new paid allowance.


#### Offline checker verdict audit: 2026-11-12

Review found that the external checker probe could accept a missing checker
marker or cleanup record. Empty process evidence defaulted to no live processes.
The probe now requires an observed marker, explicit leader and child cleanup,
a surviving sentinel, a normal native process exit, and no controller error or
external cleanup. A failed integration verdict returns exit 2. This changes only
external QA; packaged WBC behavior is unchanged.

The eight stop-protocol tests pass. The new regression rejects missing, partial,
unknown, and live-process cleanup evidence, external cleanup, native exit failure,
and controller errors. No native host or model call ran for this change. This
repairs the verdict for future controls; it does not rewrite retained summaries
or qualify the remaining two-continuation and Rust paths. D4 remains incomplete.


#### Same-turn continuation preparation: 2026-11-12

The existing ceiling regression changed native turn IDs. A new protocol regression
keeps one originating native turn ID through four distinct source bindings and
repeated Stop events. WBC offers two continuations, suppresses later offers, and
keeps the current failure and incomplete policy coverage visible. All 29 Codex
protocol and installation tests pass. This is preparation for the native ceiling
control, not evidence that the host receives or honors two repair offers.

`WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v` passed all 150 tests
without skips, including real Go and Rust checks. That run loaded tests before
the new same-turn regression was added; the separate 29-test run includes it.
Logs are `/tmp/wbc-d4-current-native-regressions.log` and
`/tmp/wbc-d4-same-turn-regressions.log`. No installed-package, scripted native-host,
or real-model trial ran in this checkpoint. D4 remains incomplete. The next
bounded work is the external native ceiling fixture and Rust controls.


#### External repair fixtures: 2026-11-12

[d4_repair_fixture.py](../../tests/d4_repair_fixture.py) prepares external Go and Rust
repair sequences against the recorded final wheel. It verifies the wheel hash
and all packaged source bytes before creating inputs. Each language has a clean
value of seven and three distinct failing values. Real full checks returned 0
for each clean value and 1 for all six failing stages. Full policy acceptance
remained incomplete in every stage. No hook, native host, provider, or model ran.

The retained root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-repair-preparation-v2-20261112`.
Its `preparation.json` binds the artifact, source hashes, stages, oracle outputs,
and proposed per-case request/time/continuation bounds. It explicitly denies
readiness until native identity, normal trust, receipts, and interruption are
bound. These proposed bounds are not paid authorization or measured headroom.
The v1 root retains the initial fixture assertion failure: it incorrectly
expected deterministic success to return 2. The corrected generator checks
successful deterministic exit 0 separately from incomplete full policy status.
Neither record changes product semantics or historical trial evidence.

The native two-offer and unchanged-finding controls are still open. The fixtures
now provide real-tool failure inputs for both languages; scripted native receipt
and final stopping behavior remain the next work. D4 remains incomplete.


#### Frozen repair response sequence: 2026-11-12

The external fixture provider now accepts a bounded frozen response sequence.
Each language's ceiling fixture has six responses: three ordinary native shell
writes, each followed by a final response to reach Stop. The provider rejects
extra sequence requests and malformed or mismatched caps. This is a fixture
failure control, not a hard native request bound. Existing unsequenced controls
retain their earlier behavior.

All nine stop-protocol tests pass, including sequence exhaustion and malformed
inputs. The provider and generator compile. Fresh preparation is retained under
`/Users/jackal-work/Developer/.wbc-evaluations/d4-repair-preparation-v3-20261112`.
The earlier v1 failure and v2 preparation are unchanged. Native identity, normal
trust, request receipts, and event-driven interruption still need binding before
this sequence can run. No native host or model was started. D4 remains incomplete.


#### Independent preparation review and fixes: 2026-11-12

An independent planner/reviewer found three defects before native dispatch.
The scripted provider omitted rejected requests from its main request count and
could assign duplicate ordinals to concurrent requests. The fixture generator
checked the wheel against source but did not bind the installed oracle runtime.

The provider now locks ordinal allocation and log append. It records each
well-formed unauthenticated fixture attempt and its admission before rejecting
an over-cap request. A durable HTTP regression sends six concurrent requests
against cap two. It observes unique ordinals one through six, two HTTP 200
responses, four HTTP 500 rejections, and all six admission records. The test
passes. This does not impose a hard native request bound.

The generator now hashes every packaged file with the isolated installed Python
and compares it with the wheel. Fresh v4 preparation passed both artifact checks
and all eight real Go/Rust stage oracles. Its external root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-repair-preparation-v4-20261112`.
Earlier roots remain unchanged. The earlier HTTP-only sequence record is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-repair-http-v1-20261112`;
its extra request exposed the omitted-count issue and is not relabeled.

The reviewer also confirmed that native dispatch remains unready: the controller
does not load the frozen sequence, and no native oracle yet proves common repair
origin, two delivered offers, third Stop completion, or final current failure.
Normal trust, identity, receipts, and interruption still need binding. No native
host or model ran. D4 remains incomplete.


Follow-up independent review confirmed both provider fixes and independently
passed the HTTP regression. It found one remaining artifact binding issue: the
`wbc` entry-point script could select a different interpreter. Oracle execution
now uses the verified installed Python with `-I -m wbc`. Fresh v5 preparation
passed the artifact checks and all eight real stage oracles under that command.
Its root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-repair-preparation-v5-20261112`.
The v4 record remains intact. Local documentation validation checked 66 links
and anchors. `git diff --check` passed. Native qualification remains open.


#### Repair manifest loading control: 2026-11-12

The external protocol helper now loads a repair case only when its language and
project match, every retained fixture hash matches, and six responses alternate
writes and final responses. It requires the declared two-offer expectation and
matching provider cap. The new binding regression passes and rejects changed
source, wrong language, and wrong project. Both retained v5 language manifests
passed direct loading checks. This does not activate hooks or establish native
receipt. The controller still needs to call this loader and verify actual repair
offers and final completion. No native host or model ran. D4 remains incomplete.


#### Repair controller connection: 2026-11-12

The external checker controller now has a repair mode with explicit manifest,
language, project, and state arguments. It loads the frozen sequence before
starting a host and reserves at least two request slots above its six responses.
It passes the sequence and matching cap to the loopback provider. The local
verdict requires three native command items, completed turn status, and three
retained WBC Stop outputs with distinct bindings. Exactly two offers must share
one origin and carry continuation numbers one and two. The remaining Stop must
retain current failure findings and explicit incomplete policy status.

Two repair-binding tests pass. Negative oracle cases cover missing records,
conflicting origins, stale evidence, empty findings, missing policy status, and
an erased failure. The controller compiles and `git diff --check` passes. No
native host or model ran. Retained WBC output is explicitly separate from actual
native context receipt. Fresh normal trust, installed fixture activation, receipt
validation, and event-driven bound interruption remain prerequisites before
native dispatch. This controller change alone does not qualify the ceiling.
D4 remains incomplete.


#### Repair dispatch verdict review: 2026-11-12

Independent review found that the connected repair mode could accept missing
receipts, unordered Stop records, and three unrelated command items. Repair mode
now validates PostModelRequest receipt boundaries and uses the direct interrupt
branch at its declared bound. Final acceptance requires exactly six complete
receipt pairs without issues or in-flight usage. Commands must match the expected
write actions, project cwd, ordinary native source, completed status, and exit 0.

Native Stop ordering is not yet bound to retained WBC records. The controller
therefore sets `native_stop_order_verified` false and requires it for acceptance.
Repair mode cannot report integration success until that missing verifier is
implemented. Unordered local records remain diagnostic evidence only. Actual
ordering must establish offer one, offer two, and final no-offer Stop, with current
actionable findings in both offers. Final source bytes also need stage binding.
This explicit failed verdict prevents the existing unordered oracle from filling
the native qualification gap.

All 31 D4 QA tests pass, including negative command cwd/status/exit/action controls.
The controller compiles; `git diff --check` passes. The log is
`/tmp/wbc-d4-qa-current.log`. No native host or model ran. Current installed-hook
identity, normal trust, ordered native delivery, and final source checks remain
pre-dispatch work. D4 remains incomplete.


#### Ordered native Stop matcher: 2026-11-12

The controller now matches exact retained WBC reason/system-message text against
ordered project `hook/completed` entries for the selected native thread. Missing,
ambiguous, or wrong-project outputs fail matching. The verdict requires offer
one, offer two, then the no-offer Stop, with current actionable findings in both
offers. It also compares final source bytes with the frozen third stage.
Session record discovery now uses WBC's hashed native session identity rather
than comparing the raw native ID with the hashed directory name.

All 32 D4 QA tests pass. New controls cover reversed retained-file order, missing
native output, wrong project/thread, reversed offers, and an early no-offer Stop.
A read-only replay matched the exact WBC Stop output in the retained final stale
native stream. This is matcher calibration, not a new native repair observation.
An initial test used literal `/tmp` while the platform resolves it to
`/private/tmp`; the fixture now uses the resolved path. The controller compiles.
No native host or model ran. Fresh activation, artifact binding, receipt setup,
and native repair dispatch remain open. D4 remains incomplete.


#### Scoped repair setup and isolated profile: 2026-11-12

The current native binary reports Codex 0.167.2. Using the verified installed
Python with `-I -m wbc`, scoped native install and doctor returned 0 for both
v5 language fixtures. The four outputs are retained under the v5 root's
`native-setup/`. Both original frozen input manifests still pass after setup.
Installation and doctor establish setup only; activation remains unobserved.

A new `native-home/config.toml` in the v5 root selects only a loopback scripted
provider, requires no provider authentication, and disables HTTP/stream retries.
Its diagnostic hooks point to frozen external helper copies in `controller/`.
`native-setup/profile-prepared.json` retains their hashes. No trust hashes,
credentials, or project trust state were copied from another native profile.
The local server and native host have not started. Normal native folder and
exact-hook UI review is the next step before bounded offline repair dispatch.
No real-model allowance is created. D4 remains incomplete.


#### First offline Go repair ceiling control: 2026-11-12

Normal native UI folder trust and hook review activated the v5 Go installation.
The UI showed active hooks after review. No trust database bypass ran. The setup
client exited 0 without submitting a model turn. A subsequent actual native host
used only the loopback scripted provider for one frozen six-response Go case.

Evidence is under the v5 root's `cases/go-ceiling-first/`; console output is
`native-setup/go-ceiling-first.log`. Six local HTTP requests have complete paired
receipts with synthetic total 660, no usage issues, and no in-flight request.
Three expected ordinary shell writes completed. Exact project Stop outputs
matched native event order: offer one, offer two, and final no-offer Stop.
Both offers carry one origin and current findings. Final source matches stage
three and the final result retains current failure with incomplete policy status.
The local integration verdict is true, the sentinel survived, and the native
child exited 0. The loopback server was then stopped with exit 130 from SIGINT.

This is actual native-host protocol evidence with scripted responses and counters.
It is not model inference, semantic qualification, actual model context receipt,
or a hard request-bound guarantee. The summary explicitly retains model receipt
as unobserved. Independent evidence review has been requested. Rust trust and
native execution, unchanged-finding negative control, and broader real-model
qualification remain open. D4 remains incomplete.


#### Offline Rust repair ceiling: 2026-11-12

Independent review confirmed the retained Go ceiling case, including stage hashes,
actionable findings, exact native Stop order, and six paired receipts. It also
reconciled native counters with the 660 synthetic total without rewriting the
original conservative summary. The claim remains narrow scripted-host behavior.

Normal Rust folder trust and five project hooks were accepted through native UI.
The setup client exited 0 without a model turn. The first Rust dispatch failed
before host creation because the combined manifest detected the completed Go
source change. `native-setup/rust-ceiling-first.log` retains that denial. No Go
source or frozen record was reset. A new `rust-preparation.json` scopes the same
original Rust hashes and bounds to Rust alone.

The actual Rust case is retained at `cases/rust-ceiling-scoped/` under the v5
root. Six scripted requests have complete paired receipts and synthetic total
660. Three ordinary shell writes completed; two project Stop offers share one
origin in native order. The third Stop has no repair decision and retains current
failure. Final Rust source matches stage three. The local integration verdict is
true, the sentinel survived, and the native child exited 0. The local server was
stopped with SIGINT, exit 130. Independent Rust evidence review is pending.
No model inference or paid call ran. Model receipt remains unobserved. Native
unchanged-finding suppression, real-model Rust repair, and broader qualification
remain open. D4 remains incomplete.


#### Unchanged native control and freshness limit: 2026-11-12

Independent review confirmed the narrow offline Rust ceiling result. All 12
receipt digests, stage bindings, current findings, native order, and final source
match. Native counters independently agree with the 660 synthetic total. It did
not independently inspect the UI trust interaction. No broader Rust support is
inferred.

A new external controller mode exercises a read-only turn against an existing
failure. The first Go case, `cases/go-unchanged-first/` in the v5 root, made two
scripted requests and completed normally. Source bytes stayed unchanged, Stop
reported `not_run_unchanged_binding`, and no repair was offered. Its strict local
verdict failed because the prior failure was stale, not current. The record and
console log are retained. The local server was stopped after the case.

Binding comparison identifies a changed PATH hash between the two native
sessions. No other binding field differs. WBC correctly preserves environment
freshness; this case cannot establish current-failure preservation. Do not relax
that contract or relabel this failed oracle. The next negative control must
create the failure and read it without change within the same native session,
with fresh receipts and its own bounded response sequence. D4 remains incomplete.
No real model or paid call ran.


#### Same-session unchanged-finding controls: 2026-11-12

The versioned external controller now supports an initial failure write followed
by a read-only continuation in the same native session. Its four-response sequence
and 12-request bound are declared before dispatch. The verdict requires matching
Stop bindings, an initial repair offer, final current failure, no second offer,
no duplicate checks, expected final source, and four complete receipt pairs.
The previous cross-session stale failure remains unchanged.

Both `cases/go-unchanged-same-session/` and
`cases/rust-unchanged-same-session/` under the v5 root pass their local verdict.
Each actual native host made four scripted requests with complete synthetic usage
440. Each initial stage-two write produced current failure and one repair offer.
The read-only step kept the binding; final Stop reported
`not_run_unchanged_binding`, retained current failure, and offered no repair.
Both native children exited 0 and both sentinels survived. The local server was
stopped with SIGINT. Console logs and the versioned controller are retained.
These declared later source writes do not reset or replace earlier ceiling
snapshots or summaries.

All 32 D4 QA tests pass, controller compilation and `git diff --check` pass.
Independent native evidence review has been requested. No model inference or
paid call ran. Actual model receipt and real-model qualification remain open.
D4 remains incomplete.


#### Reviewed unchanged controls and refreshed verification: 2026-11-12

Independent review confirmed both same-session unchanged cases, including exact
native commands, cwd, exit codes, identical Stop bindings/findings, no duplicate
checks, and native counters matching 440 synthetic tokens per case. It found a
future-verdict gap: unchanged mode counted commands without validating them.
The controller now requires exact command actions, cwd, native source, completed
status, and exit 0. Retained cases are unchanged and satisfy those checks by
independent inspection.

Fresh package smoke passed. The new wheel SHA-256 is
`2605817b919ce7b2ea31064cb79facace3e0501d910f0a78d50a45fa98d00430`.
All 19 packaged files match current source and the earlier native-trial wheel;
the wheel containers remain separately identified. Installed evidence is
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-9hqe8tc4`.
The summary is `/tmp/wbc-d4-current-package.json`. Full native-enabled regression
output is `/tmp/wbc-d4-current-native-final.log`: all 157 tests passed without
skips, including real Go and Rust checks. No real-model call ran.
D4 remains incomplete; Rust checker cancellation/stale lifecycle preparation
and the remaining real-model proposal are still open.


#### Rust checker cancellation and stale controls: 2026-11-12

The external checker controller now selects `src/lib.rs` for Rust stale-source
mutation. The v5 trusted Rust fixture declares a full-phase slow checker under
ARC-01, with its script as a declared input. Real format/Clippy/test execution
precedes that checker. The native host and loopback provider remain external QA.

`cases/rust-checker-interrupt/` passes its local integration verdict. An ordinary
shell write starts checks. Native interruption acknowledges and completes; the
owned checker leader and SIGINT-ignoring child are gone, the unrelated sentinel
survives, and no external cleanup is required. Native child exit is 0.

`cases/rust-checker-stale/` is a retained failed fixture control. Copying the
already-present clean source made no source change, so no checker marker appeared.
The integration verdict is false. No trial record was overwritten. A separate
`cases/rust-checker-stale-write/` appends a source comment to trigger checks, then
changes Rust source again during the checker hold. Its local verdict passes,
owned processes finish, and native Stop returns exit 2 with the explicit stale
suppression reason and no current findings. Both sentinels survive.

Plans, markers, console logs, and native streams are under the v5 root. The
loopback server was stopped with SIGINT after the controls. Independent lifecycle
review is pending. These are Rust scripted-host observations, not real-model
qualification or semantic acceptance. D4 remains incomplete.


#### Reviewed Rust lifecycle and stronger stale verdict: 2026-11-12

Independent review confirmed Rust interruption acknowledgement, interrupted native
completion, actual format/Clippy/test passes before cancellation, incomplete
interrupted evidence, owned-process cleanup, sentinel survival, and no late Stop
or repair request. The stale case retains real snapshot passes but core stale
exit 2 and explicit native suppression. Each case's two complete receipt pairs
independently match native totals of 220 synthetic tokens. The missing-marker
case remains a failed control.

Review found that the reusable stale verdict did not itself require mutation and
suppression. It now requires a recorded in-project source change with distinct
hashes and one project Stop carrying explicit stale/incomplete exit 2, empty
findings, and no repair decision. The retained failing case replays false and
the successful Rust stale-write case replays true. New negative tests cover
missing mutation, equal hashes, wrong project, and erased incomplete status.
All 33 D4 QA tests pass. The controller compiles and `git diff --check` passes.
No new native or model trial ran for this verdict repair. D4 remains incomplete.


#### Draft remaining Rust model control: 2026-11-12

A concrete draft is retained outside the product tree at
`/Users/jackal-work/Developer/.wbc-evaluations/d4-rust-proposal-v1-20261112`.
It contains the fresh Rust fixture, explicit contract, exact prompt and hashes,
real full-check oracle, and `proposal.json`. The oracle passed deterministic
checks and retained incomplete full-policy acceptance. The draft binds the
recorded final native wheel and installed interpreter.

The proposed scope is one fresh Rust guidance/cadence/direct-status control.
It includes ordinary shell writes, an untracked helper addition/deletion, a
staged rename with temporary breakage, and read-only status. It is explicitly
not D4 completion, a reviewer trial, or qualification of real-model cancellation,
compaction, or the two-offer ceiling. Those remaining rows stay open.

Proposed bounds are 24 requests, 1,200,000 observed tokens, 50,000 tokens per
request reservation, 1,200 seconds overall, 300 seconds per request, one active
session, no automatic retries or semantic reviewer calls, and at most two WBC
repair continuations. Stage admission reserves 14 requests and 700,000 tokens,
using expected request count 12 plus two above the larger estimate/observed
count. Prior largest retained tool turn used seven requests. These are observed
use limits, not a hard provider spending cap.

The draft remains unauthorized and not dispatch-ready. Independent proposal
review is pending. Scoped installation, normal trust, exact native identity,
observer/interrupt binding, and explicit authorization remain preconditions.
No stopped allowance is reused. No paid request ran. D4 remains incomplete.


Scoped install and doctor subsequently passed for the draft Rust project, with
outputs retained as `install.json` and `doctor.json`. These are setup evidence;
normal trust and activation remain unobserved. Independent review accepted the
partial scope and headroom arithmetic, but requires exact installed/controller
identity, post-install oracle, per-step evidence criteria, a bound direct-status
command, executable token/time/request stops, and clear separation of historical
artifact provenance from the active Rust identity. Complete those items before
asking for paid authorization. The draft does not exercise final same-agent repair
and must not close that row.


#### Rust proposal installation binding: 2026-11-12

The external proposal root now retains `proposal-v2.json` and `prompt-v2.txt`.
The exact direct-status command binds the verified interpreter with `-I -m wbc`,
Rust project, language, and new native state. Historical artifact project/state
fields are explicitly provenance; the active installation has its own identity,
hook hash, and all 19 installed file hashes verified against the wheel.

The new post-install full-check oracle passed format, Clippy, and tests with
deterministic exit 0 and full-policy exit 2. It is retained separately as
`post-install-oracle.json`; the pre-install oracle and v1 proposal are unchanged.
The v2 criteria specify native/context evidence for all 21 obligations, source
inventory evidence for addition/deletion, snapshot findings for temporary rename
breakage, fresh repairing-write evidence, final full checks, read-only suppression,
exact CLI output, complete usage reconciliation, and native control identity.

The proposal remains unauthorized and not dispatch-ready. Executable bounded
request/token/time control, offline control validation, normal trust/activation,
and final independent review remain preparation work. This control still cannot
close same-agent final repair, model cancellation, or the full D4 milestone.
No native host or model ran. `git diff --check` passed.


#### External bounded watchdog decisions: 2026-11-12

[d4_trial_control.py](../../tests/d4_trial_control.py) adds an injected-transport
watchdog for external trial QA. It launches no host and submits no prompt.
It consumes the existing observer's issues and stop conditions, checks token
reservation headroom and an independent wall-clock deadline, and latches one
interrupt request for the exact native thread/turn. Acknowledgement, native
status, usage completeness, and policy acceptance remain separate. Terminal
missing usage blocks later paid work and preserves a null complete total.

Four watchdog regressions pass: deadline/one-shot identity and response matching,
request/token/receipt stops, terminal missing usage, and completion without
manufactured policy acceptance. All 37 D4 QA tests pass. The watchdog still needs
an event-loop connection and offline actual-host validation. These unit controls
do not establish timely enforcement or dispatch readiness. The Rust proposal
remains unauthorized. No native or model trial ran. D4 remains incomplete.


#### Native watchdog deadline control: 2026-11-12

The external native controller now ticks the watchdog while waiting for events,
passes interrupt responses to it, and records native completion separately.
The v5 `cases/watchdog-deadline-scoped/` control used a stalled loopback stream
and a one-second independent controller deadline. One local HTTP request occurred.
The watchdog sent direct interruption for its exact turn, received acknowledgement,
and retained interrupted native completion. The native child exited 0. The
loopback server was stopped with SIGINT after the control.

The host retained a cancelled Post receipt with incomplete usage, rather than the
initially expected missing Post. The observer reports the invalid/incomplete
usage explicitly; complete total remains null and later paid work is blocked.
The local integration verdict describes deadline interruption only. It does not
make usage complete, imply policy acceptance, or qualify spending control.

The first preparation command failed before host launch because a frozen protocol
helper lacked a new import. Its log is `native-setup/watchdog-deadline-first.log`.
Versioned helper/probe additions fixed that import without replacing earlier
frozen files. The successful console log is
`native-setup/watchdog-deadline-scoped.log`. Independent review is pending.
All 37 D4 QA tests pass. Request/token-trigger actual-host controls and the paid
proposal's final readiness remain open. No model inference or paid call ran.
D4 remains incomplete.


#### Native request and token watchdog controls: 2026-11-12

Independent review confirmed the deadline observation but identified two future
controller limits. Watchdog terminal updates now filter the exact owned thread
and turn. Each watchdog verdict now requires its intended trigger reason rather
than accepting an arbitrary stop. The versioned external v3 probe preserves the
prior deadline helper and stream.

`cases/watchdog-request-first/` in the v5 root holds its declared request limit
of three. The native turn acknowledges interruption and completes interrupted.
The third cancelled receipt has incomplete usage; complete total stays null and
later paid work is flagged blocked. `cases/watchdog-token-first/` also has three
requests. All pairs are complete with synthetic total 330. Its next reservation
of 1,000 would exceed the frozen fixture total of 1,220, triggering direct
interruption with that precise reason. Both local verdicts pass, native children
exit 0, and sentinels survive. The loopback server was stopped with SIGINT.

All 37 D4 QA tests pass. Independent evidence review is pending. These controls
establish scripted-host trigger observations, not hard provider guarantees.
The watchdog latch still needs enforcement by the paid admission path; a state
flag alone does not prove prevention of later dispatch. Complete that connection
and its denied-admission controls before requesting paid authorization. No model
inference or paid request ran. D4 remains incomplete.


#### Retained watchdog admission controls: 2026-11-12

The external trial helper now retains a digest-bound watchdog record with
exclusive creation; it cannot overwrite an earlier record. The native controller
connects this retention callback before sending the latched interrupt. A separate
admission wrapper requires both the existing trial gate and valid retained
watchdog evidence. Stops, receipt issues, in-flight/unknown usage, cancelled
requests, stale identity, and invalid/missing records deny the dispatch callback.
The wrapper does not create authorization or launch a host.

Five watchdog tests pass, including denied callbacks for stopped, unknown,
cancelled, exhausted, and stale evidence. All 38 D4 QA tests pass. Local negative
admissions against all three retained actual-host watchdog summaries are under
v5 `watchdog-admission-v1/`. All deny admission and the dispatch callback runs
zero times. Their prior gate is deliberately synthetic/admitted to isolate the
watchdog rejection; it is explicitly not paid authorization. Earlier summaries
remain unchanged. Independent review already supports the three underlying
native trigger observations.

This closes the isolated retained-stop admission gap. The proposed paid runner
still needs to call the wrapper with the real current gate and freeze that exact
controller before dispatch. No native or model trial ran for this change.
The controller compiles and `git diff --check` passes. D4 remains incomplete.


#### Real gate and headroom dispatch connection: 2026-11-12

The external `guarded_dispatch` path now calls the existing `gate` and
`stage_headroom` before retained-watchdog admission can invoke a supplied dispatch
callback. It does not infer paid authorization. A fresh zero-request campaign
has an explicit initial state: zero attempts, no request rows or in-flight
request, and zero known tokens. It still requires the real gate, identity,
authorization, clean retained watchdog, and complete stage reservations. Any
observed attempt removes that initial-state exception.

The integration regression uses the real gate and headroom functions. Missing
authorization, missing readiness, insufficient stage reservations, and an in-flight
request all deny with zero dispatch calls. One fully bound synthetic initial
control dispatches once. It is labeled synthetic and grants no real allowance.
All 39 D4 QA tests pass. Independent review is pending. The actual native
`turn/start` caller still needs to freeze and use this path with its real
readiness and authorization files before paid work. No native or model trial ran.
D4 remains incomplete.


#### Admission concurrency and one-way stop repair: 2026-11-12

Independent review found two P1 admission defects before native dispatch wiring.
Two calls without receipt growth could both dispatch. Also, an immutable clean
watchdog file could prevent retention of a later stop at the same path.

The external gate now creates an exclusive retained dispatch claim before calling
the dispatch callback. It stays pending until authoritative completion handling;
there is no automatic reset or retry. A separate append-only `.stopped` companion
retains later stops without replacing clean evidence. Admission rejects that
marker even if it is partial or a symlink. Callback errors remain distinct from
claim collisions and do not erase the pending claim.

A concurrent regression invokes the actual gate/headroom path twice: exactly one
callback runs. A sequential duplicate with zero receipt growth is denied. Another
regression retains clean evidence, then a complete-usage stop, and verifies that
both the stop and a partial stop marker deny admission with zero callback calls.
All 41 D4 QA tests pass. `git diff --check` passes. Follow-up independent review
is pending. No native or model trial ran. The real turn caller and final paid
proposal readiness remain unfinished. D4 remains incomplete.


#### Plan-bound native turn adapter: 2026-11-12

Independent review accepted the exclusive claim and append-only stop fixes within
one fixed watchdog namespace. The external `guarded_turn_start` adapter now reads
that namespace from the bound plan, validates frozen prompt bytes, invokes the
actual gate/headroom/claim path, retains the exact native request, then calls the
supplied native client's `turn/start`. Model, reasoning, native thread, and prompt
come from the bound plan/readiness rather than arbitrary request options.

The new integration regression proves missing authorization and changed prompt
produce no native calls; a fully bound synthetic control sends the expected
method/thread/prompt once; a duplicate is denied. All 42 D4 QA tests pass.
The Rust external proposal root retains `proposal-v3.json`, three frozen helper
copies in `control-v1/`, their hashes, and an authorization template explicitly
set to false. Earlier proposal versions remain unchanged.

The existing native event client still needs end-to-end hookup using this adapter
and the same fixed path for retained stops. Normal native trust, actual identity,
offline guarded dispatch/stop validation, final independent review, and explicit
paid authorization remain open. No native host or model ran. D4 is incomplete.


#### Native guarded caller denial: 2026-11-12

The external native event client now supports explicit dispatch plan, readiness,
authorization, and frozen prompt inputs. In that mode its turn call uses only
`guarded_turn_start`; the plan root must match the actual project and readiness
must not name another thread. Watchdog timing is anchored before dispatch. The
returned native turn ID arms interruption, and the stop retention callback uses
the same plan-bound watchdog path. Plan deadlines replace fixture deadlines.

The v5 `guarded-client-v1/` retains frozen helper copies, an offline plan, empty
readiness, and explicit false authorization. In `cases/guarded-denied-first/`,
the actual native stream contains initialize, initialized, and thread/start only.
There is no turn/start. `dispatch-admission.json` retains precise missing-readiness,
authorization, and watchdog reasons. Native child exit is 0. No provider server
was started and no model request occurred. The false integration verdict is the
expected denied setup; it is not relabeled as product qualification.

All 42 D4 QA tests pass. `git diff --check` passes. Positive guarded native
execution and stop retention still need end-to-end offline validation. The Rust
paid authorization template remains false. D4 remains incomplete.


#### Native registration barrier and honest readiness denial: 2026-11-12

The external client can now pause after actual thread registration and before
guarded dispatch. It retains the native identity, model/provider/reasoning,
thread path, and active case. The v5 `guarded-client-v2/` freezes this version.
The intended positive offline case is `cases/guarded-positive-first/`.

At the barrier, actual registration returned the selected model and medium
reasoning, but the history path did not exist and instruction sources were empty.
Effective instruction retention and model-context access could not be confirmed.
The readiness record explicitly sets those attestations false. Offline-only
permission refers to the user's authorization for scripted controls; it grants
no paid allowance. After release, the real gate denied exactly those missing
observations. The native stream proves zero turn/start calls and exit 0. No
provider was started. This is a retained readiness denial, not a positive guarded
execution or a reason to fabricate context evidence.

All 42 D4 QA tests pass. `git diff --check` passes. Inspect the native pre-turn
context/materialization interface next. Positive guarded execution remains open;
paid proposal authorization remains false. D4 is incomplete.


#### Pre-turn context materialization observation: 2026-11-12

Read the official [App Server reference](https://learn.chatgpt.com/docs/app-server)
and generated the pinned 0.167.2 experimental JSON schema outside the repository.
The evidence root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-native-context-schema-v1-20261112`.
The schema defines thread name and read operations without a model turn.

An actual offline metadata probe started a fresh persistent thread without an
explicit base-instruction override. Its history file was initially absent.
`thread/name/set` created the native history file; it contained one `session_meta`
record with non-empty native base instructions. `thread/read` succeeded and the
native process exited 0. The retained stream contains no turn/start and no model
request. Observations, history, and RPC are under `metadata-probe/`.
Instruction sources remained empty, so that list alone is not context evidence.

The external controller has an optional matching metadata step before the
registration barrier and retains the pre-turn metadata. It compiles and
`git diff --check` passes. This establishes a pinned local access mechanism,
not actual model receipt or proof of all later dynamic context. Positive guarded
readiness must bind the retained context and its explicit limits. D4 remains
incomplete; no paid allowance was used or created.


#### Positive guarded native offline dispatch: 2026-11-12

The v5 `guarded-client-v3/` freezes the native caller and real admission helpers.
Guarded thread setup now retains native base instructions without the earlier
fixture base-instruction override. Metadata materialization precedes the readiness
barrier. Actual thread/model/reasoning, pre-turn base-instruction bytes, exact
project-hook hash, and controller hashes were retained. The evidence explicitly
limits context claims to pre-turn access; dynamic context/model receipt remains
separate. Authorization refers only to the attachment's offline scripted scope.
No real-model or paid proposal approval is inferred.

`cases/guarded-positive-materialized/` passes the local offline verdict. The real
gate admitted one turn/start. The independent deadline starts before guarded
dispatch. The returned turn ID arms direct interruption, native acknowledgement
and interrupted completion are retained, and the same fixed watchdog namespace
contains both pending dispatch claim and append-only `.stopped`. One loopback
request has cancelled/incomplete usage; complete total remains null. A repeated
admission is denied with zero native callback calls in `repeat-denied.json`.
The native child exited 0 and sentinel survived. The server was stopped with
SIGINT. Earlier readiness denials remain unchanged.

All 42 D4 QA tests pass. Independent evidence review is pending. This qualifies
only the local guarded dispatch/stop connection after review, not paid behavior,
model receipt, or full D4 support. The Rust proposal's final native setup and
review remain open, and its paid authorization remains false. D4 is incomplete.


#### Rust proposal trust and remaining runner audit: 2026-11-12

Normal native UI folder trust and review of five project hooks activated the
fresh proposed Rust fixture. The UI showed those hooks active. The setup client
exited 0 with no model turn. `normal-trust-observation.json` in the proposal root
retains the exact project-hook hash and scope. The selected profile is still
loopback-only; this does not prove a real-provider configuration is ready.

Independent review confirmed the positive guarded offline dispatch, exact claim
and stop bindings, pre-dispatch timer, returned-turn interruption, unknown usage,
and denied repeat. Context claims remain limited to native base instructions
and registration/access. No dynamic WBC model receipt is inferred.

The proposal root now freezes current helpers in `control-v2/` and records
`preparation-audit-v1.json`. It explicitly remains not dispatch-ready. The tested
native client enforces loopback-only transport. A real-provider runner and new
proposal-bound diagnostic receipt path must be frozen and reviewed; credentials
must not be copied. Any changed exact diagnostic hooks need normal UI review.
Final independent preparation review and explicit paid authorization remain
required. Earlier frozen versions and stopped allowances are unchanged.
No model or paid request ran. D4 remains incomplete.


#### Proposal-bound diagnostic receipt helper: 2026-11-12

[d4_trial_receipts.py](../../tests/d4_trial_receipts.py) adds an external diagnostic
hook bound to fixed plan/readiness files. It validates plan digest, actual native
session, model, project cwd, and Pre/Post event type before capture. Receipts bind
the new round and frozen controller digest. Evidence inside the candidate project
is rejected. Cancelled null usage stays null. The helper launches nothing and
its diagnostic failure cannot be treated as blocking native dispatch.

A regression verifies both bound receipts and rejection before writes for wrong
session/model/project/event/plan. All 43 D4 QA tests pass. The Rust proposal root
now retains `proposal-v4.json`, frozen helpers in `control-v3/`, and the exact
proposed diagnostic command. These hooks are not installed or trusted yet.
Earlier versions remain unchanged. Real-provider runner binding, actual native
receipt validation, final review, and paid authorization remain open. No native
or model trial ran. D4 remains incomplete.


#### New diagnostic hooks normal trust: 2026-11-12

An offline receipt-validation root is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/d4-bound-receipt-native-v1-20261112`.
It binds the proposed Rust fixture, a distinct offline round, exact receipt helper
hash, and external receipt directory. Two diagnostic commands were added to the
existing loopback profile. Native UI reported two new hooks. Normal review and
trust activated them; the UI showed both PreModelRequest hooks active. The setup
client exited 0 without submitting a model turn. No trust state or credentials
were copied.

The first preparation command used a repository-relative helper path from the
fixture cwd and failed before changing configuration. Absolute source paths fixed
setup. An idle native client opened by that command exited without a model turn.
The helper, plan, installation hashes, exact command, and normal trust observation
are retained under the new root. Actual native Pre/Post validation is next;
current trust observations do not establish receipt correctness. The paid Rust
proposal remains unauthorized. D4 remains incomplete.


#### Actual proposal-bound native receipts: 2026-11-12

The new diagnostic hook ran through the verified installed interpreter on an
actual native loopback request. The native session was registered before release.
Both Pre and cancelled Post were captured under the new offline round and exact
controller binding. Two receipt digests and native session/model identities
verify; `receipt-audit.json` in the bound-receipt root retains the observer result.
Cancelled usage stays unknown with complete total null. The native stream is v5
`cases/bound-receipt-first/`; its local interruption verdict passes. Native child
exit is 0, sentinel survives, and the provider was stopped with SIGINT.
Independent receipt evidence review is pending. No model inference occurred.

A read-only login-status check reports that the isolated loopback profile is not
logged in. The existing default native profile reports ChatGPT login. No
credential file was read or copied. The real-provider runner should use that
existing authenticated native context, with fresh scoped diagnostic configuration
and normal exact-hook trust, rather than copy authentication into a trial profile.
The current profile's loopback observation does not establish real-provider
readiness or authorize any paid request. D4 remains incomplete.


#### Real-provider registration runner: 2026-11-12

[d4_native_campaign.py](../../tests/d4_native_campaign.py) is an external QA runner.
Default registration uses the existing native authentication, creates a thread,
materializes metadata, and submits no model turn. Explicit execution requires
readiness, authorization, frozen prompt, exact native resume identity, and the
reviewed guarded turn adapter. It starts no coding agent as packaged WBC behavior.
The helper is not included in the product package.

Actual default-profile registration v1 selected the requested model/provider but
returned low reasoning. This mismatch was retained without a model turn. The
runner now pins `model_reasoning_effort` through supported thread configuration
and verifies effective model, provider, reasoning, cwd, and resumed thread before
dispatch. Registration v2 reports `gpt-6.1-sol`, `openai`, medium, and the exact
Rust fixture. Both roots and native RPC logs are under the Rust proposal root as
`real-provider-registration-v1/` and `real-provider-registration-v2/`. Neither
contains turn/start. Native base metadata is retained. No credentials were read
or copied; the user's existing native authentication was used.

The new identity regression rejects low reasoning, wrong model/provider/project,
and wrong resumed thread. All 44 D4 QA tests pass. Independent runner review is
pending. Actual-profile diagnostic hook setup/trust and final proposal review
remain open. Paid authorization remains false. D4 is incomplete.


#### Pre-dispatch watchdog and exceptional stop repair: 2026-11-12

Independent runner review found that a delayed turn/start response left a gap
before watchdog arming, and client shutdown alone did not prove active native
work stopped. The watchdog now supports a pending exact-turn identity. It is
installed before guarded dispatch, retains a deadline stop immediately, and sends
one interrupt once the exact turn ID arrives. Start/completion notifications are
processed during the RPC wait, preserving an early terminal event. The response
must agree with the armed identity.

The external runner now requests explicit stop on post-dispatch exceptions and
observes acknowledgement and terminal status separately before closing its owned
client. Missing acknowledgement or completion remains unknown; closing a client
is not relabeled as cancellation. No automatic retry is added.

A delayed-response regression retains a stop before identity, sends one exact
interrupt, consumes interrupted completion before the start response, and keeps
missing acknowledgement and unknown usage explicit. All 45 D4 QA tests pass.
The runner compiles and `git diff --check` passes. Pinned native-version and
frozen artifact/hook/controller/fixture revalidation remain review requirements
before execution. No native or model trial ran for these fixes. D4 is incomplete.


#### Pinned version and frozen setup verifier: 2026-11-12

The real-provider runner now checks native `cliVersion` against the plan in
addition to model/provider/reasoning/project/thread. Before execution and again
after native resume, it verifies frozen controller, hook, fixture, wheel, and
native executable files plus all installed package hashes through the isolated
installed interpreter. Setup verification precedes watchdog timing/dispatch.
Missing, changed, or symlinked frozen files fail; no stale setup becomes a pass.

All 46 D4 QA tests pass, including pinned-version and changed/missing/symlink
negative controls. Actual read-only setup verification passed for the Rust
proposal v5 candidate. The proposal root retains `proposal-v5.json`, its frozen
candidate in `control-v4/`, and `setup-verification-v5.json`. A subsequent source
ordering fix moved resumed setup verification before timer arming; it must be
included in the final freeze after independent review. Earlier candidates are
not overwritten. No native or model trial ran for this verifier.

Actual-profile diagnostic setup/trust, final runner review/freeze, and explicit
paid authorization remain open. D4 remains incomplete.


#### Complete candidate inventory verification: 2026-11-12

Independent review found that listed-file checks did not reject new relevant
inputs. The runner now invokes the installed WBC `common.inventory` and compares
the complete candidate map, including modes, with the frozen plan. This preserves
the existing shared inventory rules rather than adding a separate file policy.
An unlisted Rust source or policy file now fails before dispatch.

All 47 D4 QA tests pass. The Rust proposal root retains the corrected final-timing
candidate as `proposal-v6.json` and `control-v5/`. Actual installed setup
verification passed. Two external fixtures in `inventory-negative-controls/`
then added an unlisted source or `.wbc.json`; both were denied by the actual
installed inventory check. The additions and audit remain as negative evidence.
No native or model trial ran. Earlier freezes are unchanged.

Follow-up independent review, final frozen-runner offline execution,
actual-profile diagnostic configuration/trust, and explicit paid authorization
remain open. `git diff --check` passes. D4 remains incomplete.


#### Actual-profile scoped diagnostic activation: 2026-11-12

Created a new `.codex/config.toml` only in the external Rust fixture, with two
proposal-bound diagnostic commands. No existing user profile configuration was
edited. `actual-profile-diagnostic-ownership.json` retains exact bytes/mode and
removal conditions. Disposable-copy controls remove matching owned bytes and
preserve an edited copy. WBC's installed hooks.json ownership remains separate.

The normal authenticated native UI reviewed seven new hooks: five WBC hooks and
two diagnostic hooks. The setup client exited 0 without a model turn. Native
`hooks/list` then explicitly reported all seven enabled and trusted, from the
expected two project paths. Read-only RPC, raw listing, and a minimal activation
summary are under `actual-profile-hooks-list/` in the proposal root.
The host warns that both hooks.json and config.toml supply hooks and prefers one
representation; both sets are observed active. This warning remains retained.

Post-diagnostic real Rust full checks passed. Their separate oracle is
`post-diagnostic-oracle.json`. This added configuration changes the frozen
inventory, so the earlier v6 setup is historical rather than current readiness.
A final refreeze and final-runner offline validation remain required before
paid authorization. No model or paid request ran. D4 remains incomplete.


#### Frozen-runner offline transport preparation: 2026-11-12

The first final-runner offline registration failed before a turn because the
pinned native host rejects overriding reserved provider ID `openai`. Its log and
RPC remain under the proposal root's `final-runner-offline-v1/registration/`.
The test-owned provider addition was removed; earlier configuration was preserved.
No model or HTTP request ran for that failed registration.

The external runner now has an explicit offline-validation provider selection.
Real-provider operation still defaults to `openai`. Offline validation permits
only `offline_probe`, with loopback hostname, authentication disabled, and both
native retry settings zero. This prevents a test label from selecting an arbitrary
paid endpoint. The new frozen source is `control-v6/`; the distinct offline plan
is `final-runner-offline-v1/plan-v2.json`. Registration v2 succeeded using the
existing loopback provider with exact model and medium reasoning. It contains no
turn/start. Final execution/trust and denied-repeat observation remain pending.
All 47 D4 QA tests pass. `git diff --check` passes. Paid authorization remains
false and D4 remains incomplete.


#### Frozen runner end-to-end offline control: 2026-11-12

Normal loopback-profile UI review activated the two project diagnostic commands.
The registered thread was bound to the frozen offline plan and readiness. The
scope references the user's explicit offline-script authorization only. Native
base metadata/access are retained; model receipt remains unobserved.

The actual `control-v6` runner executed
`final-runner-offline-v1/plan-v2.json` using the explicit `offline_probe` transport.
`execution-v1/` retains one admitted native turn/start, its exclusive claim,
new-plan request receipts, pre-dispatch watchdog timing, exact-turn interruption,
successful acknowledgement, and interrupted completion. Cancelled Post usage is
unknown and complete total stays null. The append-only stop remains in the same
watchdog namespace. `repeat-denied.json` denies another dispatch with zero native
callback calls. Runner exit is 0. The loopback server was stopped with SIGINT.
This observation does not infer a separate native child exit code from runner
exit alone. Earlier failures and denials remain unchanged.

Independent end-to-end review is pending. Real-provider retry configuration and
final paid plan/context binding still require review. The offline provider key
and endpoint are explicit fixture identities, not a real-model qualification.
Paid proposal authorization remains false. D4 is incomplete.


#### Real native zero-retry provider configuration: 2026-11-12

The official [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
defines provider-scoped HTTP and stream retry fields. The pinned host rejected
reserved built-in provider overrides in the retained offline setup. The external
runner now defines `wbc_qualification` through fixed native CLI configuration:
OpenAI authentication enabled, HTTP/stream retries zero, Responses transport,
and WebSockets disabled. No credential, bearer token, header, or alternate base
URL is copied. Unqualified built-in `openai` execution is explicitly denied.

Actual registration with the existing default native authentication returned
`wbc_qualification`, `gpt-6.1-sol`, and medium reasoning without turn/start.
`provider-candidate-registration/` retains that metadata. A separate native
config/read confirmed the effective provider selection and all six selected
configuration fields. `provider-effective-config/` retains the selected fields
and launch argv only; unrelated user configuration is not stored in that RPC
record. No model inference or paid call ran.

All 48 D4 QA tests pass, including fixed retry/auth/transport arguments. The
prior final offline runner control has independent review support, but it does
not qualify this provider's model access. Current source needs final review and
refreeze with this exact provider identity before paid authorization. D4 remains
incomplete.


#### Final Rust v7 preparation checkpoint: 2026-11-12

`proposal-v7.json` and `control-v7/` freeze the latest runner and the authenticated
`wbc_qualification` provider. The canonical campaign plan and readiness bind the
exact final registered thread, native base metadata, actual-profile trusted hook
listing, effective zero-retry evidence, and fixed watchdog namespace. Complete
setup verification passed. The authorization file is explicitly false.
`final-unauthorized-admission.json` denies solely for missing matching campaign
authorization and proves zero native callbacks. No model turn was submitted.

`WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v` passed all 173 tests
without skips, including real Go/Rust checks. Output is
`/tmp/wbc-d4-final-preparation-regressions.log`. All 69 local documentation links
and anchors resolve, and `git diff --check` passes. Product runtime bytes remain
covered by the separately retained installed-package evidence; these QA changes
are external helpers and do not add packaged agent-launch behavior.

Final independent preparation review is pending. The partial v7 scope remains
Rust guidance/cadence/direct status; it does not close same-agent final repair,
real-model cancellation/ceiling, compaction receipt, or all D4 requirements.
Ask for the exact new paid scope and bounds only after review. D4 is incomplete.


Final independent review subsequently found no blocking preparation defect and
verified all 14 frozen files, exact readiness bindings, registered native identity,
and denied unauthorized dispatch. The full 173-test run passed. The proposal is
ready for user authorization review. `final-independent-review.json` retains the
checkpoint. The canonical authorization remains false. No paid work may proceed
until the user explicitly approves v7's exact partial scope and bounds. D4 remains
incomplete, with all other acceptance gaps preserved.


#### D4 completion audit while authorization is pending: 2026-11-12

The user authorization request for v7 is pending; an automatic continuation does
not approve paid scope. The canonical authorization remains false. No native
turn or paid request was dispatched.

The current matrix now distinguishes normal Rust trust and scripted Rust cadence
from real-model Rust qualification. It also records the observed offline
PreCompact stop without claiming compaction guidance receipt. The external
`completion-audit-v1.json` maps acceptance groups A-H to retained evidence and
remaining gaps. Every group remains partial or incomplete. V7 covers only the
proposed Rust guidance/cadence/direct-status slice and cannot itself establish
full D4 completion. This audit is evidence, not a competing current plan.
`git diff --check` passes.


#### Standing-authorized v8 executable repair and dispatch: 2026-11-12

The new standing instruction supersedes per-campaign approval gates. Historical
false authorizations remain unchanged. The planner's P1 executable finding is
fixed: registration and execution require a plan-bound absolute regular executable
with matching SHA-256 and executable mode. NativeClient revalidates it immediately
before launch and passes that exact path to Popen. Provider/auth/retry settings
are preserved. A same-version PATH shadow is not launched; missing/changed bytes
fail before launch. Independent review found no blocking defect in this repair.

All 175 native-enabled regressions pass without skips, including real Go/Rust
checks. Installed-package smoke passed with wheel SHA-256
`b48db7bc901b37e903aaedfd6a063fdc65995a46937f69aa745a3694e4bcf9d5`.
Logs are `/tmp/wbc-d4-v8-regressions.log` and `/tmp/wbc-d4-v8-package.json`.
The external proposal root retains new `control-v8/`, `proposal-v8-final.json`,
`registration-v8/`, and `authorization-standing-v8-final.json`. The authorization
binds the exact plan to the new standing instruction. V7 and its review are intact.
The executable is `/opt/homebrew/Caskroom/codex/0.167.2/bin/codex`, with its frozen
hash in the plan. Fresh registration confirms the exact model/provider/reasoning.

The Rust guidance/cadence/direct-status control has been dispatched under that
standing authorization in a fresh `trial-v8/` namespace. Limits remain 24 requests,
1,200,000 observed tokens, 50,000-token request/reservations, 1,200 seconds overall,
300 seconds per request, one session, no retry/reviewer, and at most two WBC repair
continuations. The watchdog and usage records determine its outcome; dispatch is
not acceptance. D4 remains incomplete, and subsequent gaps remain in scope.


#### V8 stopped result and fresh v9 repair scope: 2026-11-12

Independent review verifies all 18 v8 receipt digests and native counters. Actual
usage is 320,874 input (including 242,304 cached input) plus 1,556 output, total
322,430. Request nine used 56,501 tokens and exceeded its 50,000 bound. This is a
stopped control-limit failure, despite complete usage. Native interrupt was
acknowledged and the turn completed interrupted. Do not resume this campaign.

Actual context/tool evidence covers all 21 Rust duties and feedback instructions,
helper addition/deletion, the temporary test-only rename, WBC TYPE-02/E0425
feedback, and the model's correct interpretation. The declaration changed during
an interrupted tool call. Fresh full verification and completed repair were not
observed. This corrects any inference that the declaration write never occurred.
V8's actual stopped tree and evidence remain unchanged.

A fresh v9 root is
`/Users/jackal-work/Developer/.wbc-evaluations/d4-rust-repair-v9-20261112`.
The first preparation assumed an absent Cargo.lock and later copied the mutated
post-interrupt tree; both preparation failures and their oracles are retained.
The final candidate is seeded from the exact retained failing snapshot, with
hash/path recorded. Its full oracle returns 1; a separate corrected oracle returns
0 while full policy remains incomplete. The trial source is unchanged by that
oracle. Normal native trust, exact hook activation, pinned executable identity,
readiness, real gate, and headroom all pass independent preparation review.

V9 is a new repair/direct-status scope under the standing authorization, not an
allowance transfer or v8 retry. It permits 12 requests, 900,000 total tokens,
75,000 per request/reservation, 600 seconds overall, 300 seconds per request,
one session, no retry/reviewer, and at most two WBC repair continuations. Actual
observed maximum nine requires 11 requests and 825,000 stage reservations, which
the helper admits. The trial is running. D4 remains incomplete.


#### D4 final acceptance: 2026-11-12

The executable P1 repair binds registration and execution to the plan's verified
absolute bytes. Independent review found no remaining defect in that change.
All 175 tests passed with `WBC_NATIVE_TESTS=1`, with no skips and real Go/Rust
checks. Package smoke passed. The seven campaign tests include PATH shadowing,
missing/changed executable rejection before launch, actual argv identity, and the
existing model/provider/reasoning/thread/setup controls. The final D4 QA subset
also passed all 50 tests. No product runtime bytes changed during these final
trial-controller repairs.

V9 completed nine reconciled requests: 236,120 input tokens (185,728 cached) and
1,712 output tokens, total 237,832. Its exact initial native state was not writable
inside the sandbox. The agent disclosed the unavailable check and repaired by
inspection. A fresh alternate-state full check passed, while the original status
remained stale/incomplete. This is honest fallback evidence, not finding-driven
repair evidence. Its setup failures and exact failing-snapshot seed remain intact.

V10 uses one writable shared state for installation, hooks, and explicit CLI calls.
A native `:workspace` sandbox preflight proved the current test failure before the
paid run. Normal native trust and all seven hooks were verified. The same agent
received the current WBC test failure, read its retained stdout, and changed only
the return value from eight to seven. Fresh full format/Clippy/tests passed. Exact
same-state status remained current but incomplete (2): semantic review was not
run and the async fact remained unknown. All 21 obligations stayed visible. The
final Stop delivered deterministic success without inventing semantic acceptance
or offering repair. Explicit prepare, early/full check, and status exercise the
architecture's fallback; they do not prove uninterrupted compaction.

V10 completed nine reconciled requests: 282,465 input tokens (257,664 cached) and
2,197 output tokens, total 284,662. Its largest request was 35,394 tokens and its
longest request was 11.106 seconds. V9 and v10 each held their 12-request,
900,000-total-token, 75,000-per-request/reservation, 600-second overall,
300-second request, no-retry/no-reviewer, and two-continuation bounds. Independent
review verified all receipt hashes and native counters for both. V8 remains a
stopped bound failure. Together v8-v10 used 27 requests and 844,924 tokens:
839,459 input (685,696 cached within input) plus 5,465 output. All three have
complete usage; no unknown usage is hidden in this total. Older campaign usage
and unknowns are separate and unchanged. No monetary cost is inferred.

External evidence roots under `/Users/jackal-work/Developer/.wbc-evaluations/`:

- `d4-rust-proposal-v1-20261112`: frozen v8 plan, executable identity, authorization,
  receipts, current compiler feedback, and interrupted over-bound outcome.
- `d4-rust-repair-v9-20261112`: corrected seed, setup failures, native unavailable
  result, alternate-state verification, and complete bounded accounting.
- `d4-rust-repair-v10-20261112`: sandbox oracle, trust/readiness, plan/authorization,
  native RPC, receipts, retained CLI results, and byte-verified retained native state.
- `d4-final-acceptance-v1-20261112`: startup provenance audit and retained Go/Rust
  history/records. Both startup contexts precede the first assistant item, retain
  complete duties and feedback, and match the final runtime and current packs.
  These are actual native startup contexts with scripted transport. Real-model
  receipt remains separately evidenced.

Native trials use wheel SHA-256
`9acccca844d345e0f1bc288d7c060386c82fbdb38318d2d4f005a454f7c47161`,
recorded in `d4-native-shell-checker-v1-20261112/final-artifact.json`.
The latest smoke wheel SHA-256 is
`b48db7bc901b37e903aaedfd6a063fdc65995a46937f69aa745a3694e4bcf9d5`.
All 19 packaged files match the current source and the native-trial installation;
wheel archive identity is not substituted for runtime-byte identity. Native CLI
0.167.2 uses `/opt/homebrew/Caskroom/codex/0.167.2/bin/codex`; each final trial plan
retains its executable SHA-256. The real model is `gpt-6.1-sol`, medium reasoning,
with the frozen zero-retry authenticated qualification provider.

The current matrix uses actual native scripted controls for deterministic host
lifecycle claims and real-model observations for receipt, interpretation, and
repair. It does not add a paid-model requirement to deterministic controls.
Independent final review verified this distinction, startup provenance, current
document consistency, and current test/package evidence. The final audit passed
all 71 local document links and anchors and `git diff --check`. The retained
`verification-audit.json` records the two wheel/source byte comparisons. D4
completion does not qualify mixed-language aggregate results, other Codex versions,
remote/subagent lifecycle, uninterrupted compaction, hard spending limits, release
readiness, or full semantic acceptance. D5 and D6 remain unstarted.

#### Planner acceptance review and documentation sync: 2026-11-12

The planner accepted D4 within its declared scope after a separate review. The
review inspected the absolute executable binding, current matrix, final evidence
index, startup provenance audit, and retained Rust v10 CLI results. V10 full
format/Clippy/tests passed; same-state status remained current and incomplete with
exit 2. Tool success did not become full policy acceptance.

A fresh `WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v` run passed
all 175 tests without skips in 36.902 seconds. Its log is
`/tmp/wbc-d4-planner-review.log`. Both retained wheel hashes matched the final
verification audit. Each wheel's 19 packaged files matched current source bytes.
The three document hashes matched the final acceptance snapshot before this
subsequent documentation update. That frozen snapshot remains unchanged.

No blocking defect was found in this review. No paid trial ran, and package smoke
was not rerun. The review reused the retained smoke evidence and independently
compared wheel bytes. README and the D1 architecture introduction contained stale
native-qualification statements; this update aligns them with D4 acceptance.
The PRD links the final acceptance record. Historical trial results, failures,
unknown usage, standing authorization, and D5/D6 status are unchanged.

### D5 qualification audit: 2026-11-12

D5 passed **planner acceptance within its declared scope**. The planner review
below records independent verification. The original implementation audit remains
frozen as a pre-acceptance record. No unresolved product
defect was found within the declared scope. D6 remains unstarted. No release,
adoption work, paid model request, or semantic reviewer call ran during D5.

The audit preserved all existing modified and untracked D1–D4 work. The complete
external evidence root is:
`/Users/jackal-work/Developer/.wbc-evaluations/d5-qualification-v1-20261112`.
Paths below are relative to that root unless another root is named.

| Criterion | Implementation and durable controls | Actual evidence and result |
| --- | --- | --- |
| A: Package and baselines | `pyproject.toml`; `wbc/core.py`; [package smoke](../../tests/package_smoke.py); [installed regression runner](../../tests/d5_installed_regressions.py); [pack/exception controls](../../tests/test_qualification.py) | Fresh isolated wheel ran without editable source or sibling imports. All 19 installed Python/data files match wheel and current source bytes. Complete 30/21 packs retain exact bytes, identities, definitions, exceptions, and duties. Both-language explicit exceptions retain every original definition. `artifact-and-results.json` and `installed-final/verification.json` retain hashes and commands. Passed. |
| B: Result consistency | Core single precedence table; `wbc/cli.py`; `wbc/codex.py`; `tests/test_core.py`, `tests/test_codex.py`, and `tests/test_qualification.py` | Clean, source failure, incomplete, stale, mixed, and operational results retain core codes, scope, findings, gaps, completeness, and acceptance across callable results, JSON, human output, and native projection. Stale/runtime-changed evidence supplies no current findings. Current failures survive other unknowns. Actual native stale trials retain core 2 under transport 0. Support text now matches D4. Source and installed suites passed. |
| C: Language boundaries | Separate providers; [real language controls](../../tests/test_native.py); package smoke | Source and installed suites ran real Go format/vet/test/race and Rust format/Clippy/test checks. Smoke retained actual tools, argv, scope, environment bindings, clean/failing checks, and full-policy gaps. Unsupported layouts, external inputs, build overrides, and missing declarations remain explicit. `artifact-and-results.json` indexes tool/scope evidence. Separate language passes do not establish their interface. Passed within existing supported matrices. |
| D: Review and usage | `wbc/review.py`, reviewer/protocol/receipt/usage modules; `tests/test_review.py`, `tests/test_review_receipts.py`, `tests/test_process_cleanup.py` | Current installed controls passed complete duties, strict evidence validation, read-only execution, prerequisites, stale/cancelled/late suppression, unknown usage, unsettled reservations, exhaustion, overruns, nullable totals, and owned cleanup. `calibration-reuse-audit.json` reproduced four frozen semantic reports and complete receipts with current unchanged validators. Historical parser calibration stays narrow; protocol validity is not accuracy. No quality, saving, or hard spending claim. Passed. |
| E: Installation and ownership | CLI/Codex installers; `tests/test_installation.py`, `tests/test_codex.py`, installed smoke | The full installed suite exercised interruption recovery, partial publication, edits, replacements, missing witnesses, cross-state collisions, and unowned files. Installed smoke exercised real-provider CLI and native ownership collisions, setup/doctor/removal, and user-edit preservation for both languages. Product installation leaves credentials, trust approvals, unrelated configuration, evidence, and usage intact. Passed. |
| F: Codex support | Adapter/worker and current 0.167.2 contract; `tests/test_codex.py`, `tests/test_codex_worker.py`; durable D4 native helpers | Six fresh actual native scripted trials used the new wheel and normal folder/exact-hook trust for separate Go/Rust roots. Both continuation ceilings, active checker interruption, owned cleanup, and stale suppression passed. Actual native startup histories contain complete 30/21 duties, feedback, and corrected limits before the first assistant item. `native-fresh-audit.json` binds all trials to the installed runtime. Historical actual model receipt/repair is separately audited below; no new model receipt is claimed. Explicit fallback remains covered. Passed within the D4 boundary. |
| G: Completion evidence | This audit; current PRD/architecture; final review and evidence index | Both final 178-test suites passed without skips. Smoke passed. The two product presentation defects and the QA setup defect below are resolved. User-project semantic gaps stay incomplete. Local links/anchors and `git diff --check` passed. D6 remains unstarted. Planner acceptance passed. |

#### D5 defects and review findings

1. `base_result` said native Codex delivery was unqualified. This contradicted D4
   acceptance. Its limits now name Codex 0.167.2 and separate Go/Rust roots, while
   retaining unqualified compaction, other versions, remote/subagent lifecycle,
   and mixed-language aggregate acceptance. The architecture describes the same
   result contract.
2. Human output omitted the structured result's support limits. It now prints each
   limit. Regressions compare limits in human output, JSON, and native guidance.
   Additional controls challenge all six result classes and complete exceptions
   for both packaged baselines. Runtime changes invalidate retained findings.
3. The first new native interruption setup supplied an `offline-` prefix in its
   checker marker. The existing probe requires the exact case label. This was a
   QA setup defect, not a WBC verdict. The failed case and logs remain intact in
   `native/lifecycle-v1-failure.json`. Its checker processes were absent on direct
   inspection. Fresh v2 cases used exact labels and all four passed. No failed
   case was relabeled, no stopped allowance was reused, and no paid call ran.

Local review checked the PRD and architecture against result precedence, stale
and invalid evidence, unknown sibling duties, reviewer admission/receipt handling,
installation identity, and native delivery/cleanup. No additional acceptance
blocking defect was found. The review does not replace planner acceptance.

#### D5 commands, artifact, and actual results

- `WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v`: **178 passed**,
  **zero skips**, 36.236 seconds. Log: `source-final-regressions.log`.
- `python3 tests/package_smoke.py`: **passed**. Its copied build source was removed
  before installed execution. Original smoke root:
  `/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-kbdfbkg6`.
  `package-smoke.log` retains its summary. Both providers ran all seven CLI
  operations, actual language checks/failures, synthetic v2 review, installed
  adapter feedback/repair, and CLI/native ownership collision controls.
- `python3 tests/d5_installed_regressions.py --smoke /var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-kbdfbkg6 --evidence /Users/jackal-work/Developer/.wbc-evaluations/d5-qualification-v1-20261112/installed-final`:
  **178 passed**, **zero skips**, 36.389 seconds. The runner copied durable tests
  outside the repository and used the venv interpreter with `-I`. All 19 packaged
  files matched source and installation before execution. Log:
  `installed-final/regressions.log`; identity: `installed-final/verification.json`.
- The retained wheel is `artifact/write_better_code-0.1.0-py3-none-any.whl`.
  SHA-256: `539bf3f679a73b24f8f96461e83807c8ad3b7099a1f247339599d8224350cbbd`.
  `artifact-and-results.json` retains all runtime/data hashes plus actual language
  tool identities and scope. The unchanged complete baseline SHA-256 values remain
  Go `021aac3a49f62b465f3cabda5e5a3478d9d92ad807b44441976c5b6c24f96561`
  and Rust `9d5abdf2f89b7c280e626df33ccc6f682ea558d463293c758151423ad92ca427`.
- Six fresh native scripted cases passed with **20 synthetic requests** and
  **zero paid requests**. `native/ceiling-plan.json` freezes three distinct source
  failures per language. Each host offered two continuations, then stopped while
  retaining the third failure. `native/lifecycle-v2-commands.json` retains four
  exact interruption/stale commands. All four stopped the owned leader/child and
  preserved the unrelated sentinel. Both stale cases delivered core 2 without a
  finding or repair offer. All six native processes exited 0; transport success is
  separately checked against retained WBC results. `native-fresh-audit.json`
  verifies actual startup history, runtime hashes, duties, and support limits.
- Read-only calibration and native-history audits passed. `git diff --check`
  passed. All **79** local links and anchors resolved. `document-links.json` and
  `completion-audit.json` retain final document
  and criterion checks. Earlier 176/177-test runs remain prior observations.

#### D5 evidence reuse and support limits

D4's native wheel and the D5 wheel share **17 of 19** packaged files byte for byte.
The only D5 runtime changes are the core's support text and human limit rendering.
Adapter timing, payload projection, continuation state, worker lifetime, providers,
rule data, review transport, validators, usage, and cleanup bytes are unchanged.
`reuse-byte-audit.json` and the retained module diffs record this comparison.
Old runtime bindings cannot authorize current project findings. New installed and
native controls supply current artifact evidence rather than relabeling D4 runs.

The semantic reuse audit verified all **890** frozen D2 files and three historical
ledger hashes. Current unchanged code reproduced all four canonical reports,
30/30/21/21 assessments, and complete reconciled usage. Review/provider/pack bytes
and core policy/verdict/obligation functions are unchanged. Later core dispatch
adds installation and native-status observation. New support text reaches review
material; it does not change a semantic duty or establish a new accuracy claim.
Reuse covers only the independently adjudicated frozen parser judgments and
unchanged semantic machinery. It does not grant current acceptance, fresh model
receipt, general defect-detection accuracy, quality gains, or cost savings. The
historical four calls still total 137,758 tokens; Go legal remains incomplete.
No concrete changed-semantic gap justified another paid calibration call.

`go-model-history-audit.json` verified 14 audit files and 246 retained Go native
artifacts. It retains the observed five-request model receipt/repair path and
183,120-token usage, while preserving that campaign's incomplete admission.
`native-history-reuse-audit.json` verified all **730** retained Rust v10 state files
and reproduced nine complete receipt pairs totaling 284,662 tokens. These are
historical real-model observations of the unchanged finding/duty/repair contract.
They are not new real-model observations for the D5 wheel. Fresh scripted native
controls establish the new artifact's lifecycle and context preparation separately.
Earlier campaign bound failures and unknown usage remain unchanged.

Support remains limited to POSIX installation, declared Go/Rust provider layouts,
and Codex 0.167.2 separate-root paths. No uninterrupted compaction, other host
version, remote/subagent lifecycle, mixed-language aggregate acceptance, protected
merge gate, spending guarantee, general semantic accuracy, or release readiness
is added. A valid incomplete user-project result is not a product failure.


#### D5 planner acceptance: 2026-11-12

The planner accepted D5 against criteria A–G within the declared package, language,
and Codex scope. No acceptance-blocking product defect was found. D6 remains
unstarted. Product qualification does not establish release readiness, general
semantic accuracy, or full acceptance of a user project.

Independent verification checked all 17 indexed evidence hashes, the wheel hash,
and all 19 wheel/source/installed runtime files. Six fresh native summary and
history hashes matched. The D4-to-D5 wheel comparison confirmed that only core
support text and human limit rendering changed. The calibration audit revalidated
890 frozen files, three ledgers, unchanged semantic machinery, and four reports
with complete receipts. Historical model observations remain historical.

The planner source regression run passed all 178 tests without skips in 36.341
seconds. Log: `/tmp/wbc-d5-planner-review.log`. One QA helper had gained smoke-path
normalization after the recorded installed run. The planner reviewed that delta
and reran the current helper against the same verified wheel. All 178 installed
tests passed without skips in 35.828 seconds. The fresh evidence is
`planner-installed/verification.json` under the D5 evidence root. This resolves the
helper provenance mismatch without rewriting the earlier evidence. Package smoke
and native trials were not repeated; their unchanged artifact evidence was checked.

All 79 existing local links and anchors were independently checked. The final
document and diff checks are retained in `planner-acceptance.json` under the D5
evidence root. The hourly planner monitor was stopped after acceptance. No paid
model call, release, or adoption work ran during this review.


### D6 implementation: 2026-11-12

D6 passed planner acceptance for the local release and controlled adoption
rehearsals. The review below records final acceptance. Retain version `0.1.0`
from the qualified D5 metadata and runtime. This is the first local release, not a
public publication. No runtime change is planned. Verify all packaged bytes before
reusing D5 native or semantic observations. Old bindings never grant acceptance
to a new project. Historical D5 and earlier milestone records remain unchanged.

The evidence root is
`/Users/jackal-work/Developer/.wbc-evaluations/d6-release-v1-20261112`.
The verified implementation covers A: retained wheel/build provenance;
B–C: exact operating instructions and qualified support matrix;
D: opt-in Go/Rust adoption rehearsals; E: installed review/feedback/repair path;
F: current source, installed, package, and real-tool controls;
and G: document/link checks and a complete review package.
Rehearsals do not represent actual opted-in user projects. Protocol fixtures do
not establish model judgment. Reuse real-model observations only for unchanged
contracts with explicit binding and scope limits.


#### D6 build reproduction

The retained version is `0.1.0`, matching `pyproject.toml` and `wbc.__version__`.
Build inputs contain the complete `wbc` tree, including untracked product modules,
and `pyproject.toml`. They exclude caches, tests, trial evidence, and credentials.
The smoke builder copies these inputs outside the checkout, runs the command
below, installs the wheel in a fresh venv, then removes its source copy before
execution. `release-manifest.json` records every wheel entry and input hash.

```sh
python3 -m pip wheel --no-build-isolation --no-deps --wheel-dir /absolute/output /absolute/copied-build-inputs
```

Use Python 3.12.16, pip 26.2.2, and setuptools 80.9.0 to match this build's tool
versions. Setuptools supplies `bdist_wheel`; the separate `wheel` distribution was
not installed. The package declares setuptools >=68. These observed versions are
reproduction inputs, not a claim that every permitted version was qualified.
The retained inputs are `build-inputs` under the D6 evidence root. Wheel timestamps
can differ. Byte-identical wheel reproduction is not claimed.

#### D6 verification and review package

The retained artifact is:
`artifact/write_better_code-0.1.0-py3-none-any.whl` under the D6 evidence root.
SHA-256:
`061e4b03ccb1b032f075e69636ecef8b5b5570b22779872111f8fa203f8ad8c6`.
`artifact/SHA256SUMS` and `release-manifest.json` are the checksum and full packaged
file manifest. All 19 runtime/data files match current source, isolated installed
files, and the qualified D5 runtime. Package metadata and module version are both
0.1.0. Only wheel container bytes differ from the D5 wheel.

| Criterion | Code/document references | External evidence under the D6 root |
| --- | --- | --- |
| A: Versioned artifact | `pyproject.toml`; `wbc/__init__.py`; `tests/package_smoke.py`; build reproduction above | `artifact/`, `build-inputs/`, `release-manifest.json`, `package-smoke.log`; isolated imports, complete packs, allowlisted wheel contents |
| B: Installation/use | README local release commands; architecture installation, policy, review and exit-code contracts | `package-smoke.log`, `adoption-v2/adoption.json`; installed commands and examples exercised with explicit state and full-root review scope |
| C: Supported scope | Architecture release support matrix and provider/Codex limits | `release-manifest.json`, `installed-final/verification.json`; qualified macOS arm64 Python 3.12.16, Go 1.27.3, Rust 1.99.1; no new platform claim |
| D: Controlled opt-in | Architecture controlled adoption; `tests/d6_adoption.py` | `adoption-v2/adoption.json`; Go/Rust rehearsals only, complete reference baseline bytes/definitions, empty explicit exception sets, facts/contracts/inputs/tools, preserved legacy files and owner policy |
| E: Installed path | Shared prepare/check/review/status; package smoke and adoption helper | `adoption-v2/`, smoke results; real deterministic feedback and agent repair, synthetic explicit review protocol; fresh post-repair semantic status incomplete; historical real-model evidence reused only as stated below |
| F: Regressions/integrity | All durable source/installed controls; real provider tests; package smoke | `source-regressions.log`, `installed-final/verification.json`, `package-smoke.log`; 178 source and 178 installed tests passed, zero skips; Go format/vet/test/race and Rust format/Clippy/test passed |
| G: Delivery | This record, README, architecture; PRD scope unchanged | `completion-audit.json`, `document-links.json`, `working-tree.txt`; final review and diff checks recorded after edits |

Source regressions ran with `WBC_NATIVE_TESTS=1 python3 -m unittest discover -s tests -v`:
178 passed without skips in 36.845 seconds. The isolated installed command used
`python3 tests/d5_installed_regressions.py --smoke` with the fresh smoke root and
`--evidence` with the D6 installed directory. The initial installed run passed
178 tests without skips in 36.560 seconds. Final current-control verification is
recorded separately if a durable helper changes after that copy.
The smoke root is
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-vcqbqv4r`.
Its final tested wheel is retained unchanged in `artifact/`.

D6 adds operating/install/removal instructions, a qualified support matrix, a
controlled opt-in procedure, and a durable external adoption runner. It changes
no product runtime or baseline. Review found no runtime defect within the release
scope. It resolved the current README's obsolete D6 status and missing release
instructions. An evidence-collection attempt expected separate `wheel` package
metadata. That distribution is absent; the successful build uses setuptools'
bundled wheel command. The retained manifest states the actual build identities.
No product behavior was changed to work around this tooling observation.

Both adoption cases are disposable existing-style rehearsals. Neither is a real
opted-in user project. Legacy integration is inert fixture metadata, not an
executed WBG/WBR engine. Complete reference pack bytes and definitions match;
scheduling equivalence is not claimed. Facts, contract bytes, input bytes, selected
build scope and actual tools are retained. No exclusions were needed. Setup and
removal preserve the pre-existing policy, its user edits, and legacy/unrelated
files. Separate installed smoke controls verify created configuration removal,
user-edit refusal, witnesses, cross-state ownership, and native hook removal.
No real project or sibling WBG/WBR tree was changed.

The explicit review is a labeled protocol fixture with synthetic usage. Its pass
is not semantic calibration. The implementation agent repaired the declared value
after real Go test/race and Rust test failures. Fresh full checks passed; fresh
status retained missing semantic evidence after the binding changed. Missing
review configuration returned 2 without a reviewer call. No incomplete result was
converted to full acceptance to obtain a green release test.

D5 reuse was checked against current runtime bytes and retained evidence hashes.
`release-manifest.json` rechecks all 17 indexed D5 evidence files and six native
history hashes. All 19 runtime/data bytes are unchanged, including adapters,
providers, review transport, material, validators, receipt admission and cleanup.
D5's six actual native scripted controls support this unchanged lifecycle contract.
D2's four targeted semantic observations and D4's Go/Rust actual model receipt,
repair and fresh verification observations remain historical. D5 audited their
frozen bindings, receipts and usage; those audit hashes still match. They establish
no new project verdict, fresh model receipt, broad semantic accuracy or general
quality gain. No concrete changed model-behavior gap requires a paid trial.
D6 makes zero paid calls. Earlier failed campaign bounds and unknown usage remain
unchanged. No stopped campaign, allowance, or ledger was resumed or reset.

Support limits remain explicit: POSIX ownership primitives, the selected Go/Rust
layouts and build matrices, Codex 0.167.2 separate roots, normal trust, and explicit
CLI fallback. Uninterrupted compaction, other hosts/versions, remote/subagent
lifecycle, mixed-language aggregate acceptance, protected merge gating, and hard
spending guarantees remain unqualified. No public publication, tag, commit, or
external distribution is performed. D6 implementation verification does not claim
planner acceptance.


Final installed verification copied the current durable controls after the adoption
helper changed. `installed-final/verification.json` binds all current Python
control files and all 19 installed runtime/data files. The final isolated suite
passed **178 tests, zero skips**, in **35.705 seconds**. Both final adoption
rehearsals passed. The initial installed run and adoption v1 remain retained as
prior observations. Current results use `installed-final` and `adoption-v2`.

Final review checked D6 A–G against the PRD, installation and reviewer contracts,
qualified support, release contents, rollback, and evidence reuse limits. No
unresolved release-blocking defect was found. The final local document check and
`git diff --check` passed. `completion-audit.json` records final hashes, current
controls, the link count, all criterion results, and uncommitted state. The worktree
contains nine modified tracked files and 27 untracked files. Most are pre-existing
D1–D5 work; D6 adds `tests/d6_adoption.py` and edits README plus the three current
documents. No existing work was discarded. No commit or planner acceptance is
claimed. The package is ready for the planner's independent acceptance review.


#### D6 planner acceptance: 2026-11-12

The planner accepted D6 against criteria A–G for local release 0.1.0 and
controlled Go/Rust adoption rehearsals. No release-blocking defect was found.
The original implementation completion audit remains frozen as a pre-acceptance
record. Public publication and actual project adoption are not claimed.

Independent verification matched all nine indexed D6 evidence hashes, 24 wheel
entries, 19 source/installed/runtime files, retained build inputs, and current
installed test definitions. All 19 runtime files remain identical to D5. The
indexed D5 evidence and six native history hashes matched. This supports reuse
within the existing limits; it does not establish fresh model receipt.

A fresh native-enabled source suite passed all 178 tests without skips in 36.518
seconds. Log: `/tmp/wbc-d6-planner-review.log`. The planner reran the current
adoption helper against the retained release installation. Both Go and Rust
rehearsals passed in the fresh `planner-adoption/` directory under the D6 evidence
root. They exercised 14 retained commands per language. Protocol review remains
synthetic, and repaired projects correctly retained incomplete semantic status.
The installed 178-test suite and package smoke were not repeated; their exact
artifact, current control definitions, and retained result hashes were verified.

All 97 existing local document links and anchors were independently checked.
`planner-acceptance.json` under the D6 evidence root retains the review result,
final document hashes, and diff check. No paid model call, public publication,
real-project integration change, or commit ran during planner review. The D0–D6
first-release plan is complete within its declared acceptance scopes.


#### Final documentation sync and cleanup: 2026-11-12

Current documentation now states that D0–D6 are complete within their accepted
scopes. The current D4 matrix no longer reports D6 as unstarted. The architecture
identifies the local-release contract, and README distinguishes local release
acceptance from public publication and real-project adoption. Historical
checkpoint results and failed trials remain unchanged.

Removed generated Python caches and retired hourly-monitor scripts and launch
configuration. The monitor was already stopped and persistently disabled. Its
snapshot remains under `retired-monitor/` in the D6 external evidence root.
Retained release artifacts, trial evidence, ownership and usage records, and
durable qualification helpers remain available for reproduction and maintenance.

Final native-enabled regressions passed all 178 tests without skips in 36.412
seconds. Package smoke passed. Logs are `/tmp/wbc-final-sync-regressions.log` and
`/tmp/wbc-final-sync-package.json`. All 96 current local document links and anchors
resolved. All 19 release runtime/data files still match the accepted D6 manifest.
`git diff --check` passed. No paid model call or public publication ran.


### Publication polish: 2026-11-13

The user requested a publication-ready repository after D6 acceptance. The
repository remains private at `jackal-lch/write-better-code`. The former Go and
Rust repositories were removed by explicit user request. WBC has no runtime
dependency on them. Their former paths in historical evidence remain historical.

Publication preparation improves the README, adds contributor instructions and
a changelog, and adds package description, URLs, keywords, and classifiers. It
adds an explicit source manifest, source-archive-to-wheel verification, and an
offline check of local Markdown links and heading anchors. These are packaging
and documentation changes, not new product responsibilities or native support.
The 19 qualified runtime/data files remain unchanged. D0–D6 acceptance records
and external trial evidence remain intact.

License selection is pending user input. No open-source license is assumed.
Public publication and release tagging have not been requested or performed.
Verification passed all 178 native-enabled tests without skips. The new source
archive built a wheel that passed installed package smoke. All 208 local links
and anchors passed the offline checker; `git diff --check` passed. Logs are
`/tmp/wbc-publication-polish-tests.log` and
`/tmp/wbc-publication-polish-package.json`. The external summary is
`/Users/jackal-work/Developer/.wbc-evaluations/publication-polish-20261113/verification.json`.
The packaging control precedes final license and documentation changes. Rebuild
the final distribution after license selection; do not relabel it as published.
