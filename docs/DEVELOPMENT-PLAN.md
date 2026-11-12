# Product development plan

Date: 2026-11-12

Status: D1 and D2 are complete within their declared acceptance scope. D2 passed
local checks and four independently adjudicated live controls. Historical unknown
usage remains unknown. Installation commands, native host integration, and release
qualification remain unimplemented. See [D2 completion](#d2-completion-2026-11-12).

This plan covers the agreed product through its first verified release and initial
adoption. [PRD.md](PRD.md) defines behavior.
[ARCHITECTURE.md](ARCHITECTURE.md) defines responsibilities and result semantics.
This plan sequences delivery; it does not add product functions or impose workflow
phases on the user's coding agent.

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
| D3 | Self-contained package and reversible CLI installation | D1 and D2 | Planned |
| D4 | Codex native timing, delivery, and repair integration | D3 | Planned |
| D5 | Product qualification across the supported package, language, and host paths | D4 | Planned |
| D6 | Versioned release artifact and controlled initial adoption | D5 | Planned |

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
  shared [exit-code table](ARCHITECTURE.md#exit-code-precedence).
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

Regression definitions are [test_core.py](../tests/test_core.py),
[test_native.py](../tests/test_native.py), and
[package_smoke.py](../tests/package_smoke.py). Each test creates disposable projects
outside the repository. The retained final run log is
`/tmp/wbc-d1-regressions-final.log`. It lists each external native evidence directory.
The package summary is `/tmp/wbc-d1-package-final.json`; it records the wheel path,
SHA-256, and external logs and receipts. These are local temporary evidence, not
repository artifacts or a release distribution. No paid model trial ran.

The [D1 contract and support limits](ARCHITECTURE.md#d1-implemented-callable-contract)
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
usage, and separate full acceptance. There is no automatic review, installer,
native lifecycle integration, or application repair.

The [D2 contract](ARCHITECTURE.md#d2-explicit-review-contract) records admission,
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

Durable definitions are [test_review.py](../tests/test_review.py),
[test_native.py](../tests/test_native.py), and
[package_smoke.py](../tests/package_smoke.py). Local output is retained in
`/tmp/wbc-d2-regressions.log` and `/tmp/wbc-d2-package.json`. The logs name external
fixtures, snapshots, receipts, and the built wheel. No generated trial data is
stored in the product tree.

#### Bounded live control and remaining limit

[review_calibration.py](../tests/review_calibration.py) defines four small opt-in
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
[fixed retry](archive/FIXED-PILOT-RETRY.md#semantic-outcomes-and-independent-adjudication).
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

Implemented in [review_receipts.py](../wbc/review_receipts.py):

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
| New [receipt tests](../tests/test_review_receipts.py) | Normal completion, completed receipts before timeout/cancel, in-flight interruption, cleanup, missing/duplicate receipts, invalid identities/digests/counters, stream disagreement, and failed native-attempt pairing passed |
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
calls. The [architecture](ARCHITECTURE.md#bounded-cancellation-and-result-cutoff)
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

Definitions are [test_process_cleanup.py](../tests/test_process_cleanup.py) and the
late full-report control in [test_review.py](../tests/test_review.py), alongside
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

D1 and D2 are complete within their declared scope. D3 is the next planned
milestone. It has not started. This session closes D2 without adding installation,
native host delivery, or automatic review. Use the current completion record below;
the dated closure records preserve the earlier evidence and limits.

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
