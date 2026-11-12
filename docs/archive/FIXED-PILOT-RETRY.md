> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Fixed pilot retry

Date: 2026-11-11

Recorded status at trial close: All eight fixed comparisons completed. All trial
token receipts reconciled. Both semantic candidates remained incomplete. Core
design was on hold. The adjustment below was a recommendation at that point.

Subsequent decision: the user directed finalization. The current
[operating method](METHOD-DECISION.md) adopts the explicit-review default, and
[core boundary design](CORE-BOUNDARIES.md) has begun. The trial results and limits
below are unchanged. They do not qualify a WBC product release.

## Fixed boundary

The [first fixed pilot](FIXED-PILOT.md) stopped after two cells. Its incomplete
reviewer cost remains unknown. This retry does not replace those records or count
the missing receipt as zero.

All executable work remains outside the product repositories:

`/Users/jackal-work/Developer/.wbc-evaluations/fixed-pilot-r2-20261111`

WBC, WBG, and WBR runtime code was not changed. The trial uses a research copy of
the existing reviewer adapter. This is not a WBC runtime, installer, core contract,
or launch workflow.

The two tasks, seed source, contracts, rule packs, external oracles, coding prompt, and
cell order are byte-identical to the first pilot. The inputs retain all 30 Go and
21 Rust rules. The same model, gpt-6.1-sol at medium effort, serves coding and
review. Codex is 0.167.1. Go is 1.27.3. Rust is 1.99.1. Python is 3.12.16.

The four arms are ordinary agent; guidance; guidance plus early format feedback
and checkpoint tools; and the same with checkpoint semantic review. Each language
has one run per arm. Coding sessions run serially. External tests run after the
final snapshot in a separate copy and never return results to the coding agent.

## Changes qualified before the retry

Twelve local recovery controls and seven driver controls passed. They check:

- Unknown, missing, duplicate, and inconsistent usage receipts remain incomplete.
- Cached input is counted once. Admission reads the nested counters.
- A completed attempt receipt survives a timeout before final output.
- An in-flight cancellation with no token receipt remains unknown.
- The timeout controller signals the recorded native child, then reaps its owned
  process group within a fixed grace period.
- A direct status result reports incomplete and exits 2 when the host exits zero
  but required verification is missing.
- Deterministic evidence is not promoted to a semantic or whole-project pass.
- The complete original review duties remain in the prompt. All per-rule schema
  fields remain present for both language packs.

These are synthetic transport, process, and accounting controls. They are not
semantic accuracy measurements. Four further hook controls passed with real Go
commands: unchanged reads skip checks; changed source runs checks; old semantic
state is removed when source changes; and a new tool failure cannot retain an old
pass. The two oracle suites again accepted references and rejected their selected
bad controls. All six calibration outcomes matched expectations.

The reviewer has diagnostic-only PreModelRequest and PostModelRequest hooks. They
return no model guidance or decisions. Native tools stay disabled. Review uses a
fresh ephemeral context in a per-call empty workspace. It receives no coding
conversation. Both authored hook configurations use normal native trust; no trust
bypass was used.

The native hook contract allows token usage to be absent after cancellation.
Instrumentation preserves available receipts; it cannot promise to recover a
provider count that was not emitted. See the
[official OpenAI hook documentation](https://learn.chatgpt.com/docs/hooks).

## Revised allowances

The reviewer deadline is 240 seconds instead of 100. The cell deadline is 900
seconds so that the planned bounded repair cycle can fit. The prompt requests
concise, source-specific assessment text. It removes no rule, obligation, citation,
assessment field, or unknown state. It does not impose a response-length cutoff
that could truncate required duties.

The other bounds remain: eight coding sessions; at most six reviewer calls; at
most three reviewer calls and two continuations per semantic cell; 45-second check
deadlines; 1,600,000 observed tokens in total; a 200,000-token reservation before a
cell; and a 100,000-token reviewer reservation inside a 300,000-token cell allowance.

A cleanly terminated review deadline with complete usage is a measured incomplete
method outcome. Unknown usage, malformed receipts, infrastructure or hook failure,
changed frozen inputs, or exhaustion stops later dispatch. There is no automatic
campaign restart. These are observed-token admission controls, not provider
spending guarantees. Earlier unknown costs remain separate.

The manifest bound 87 files before the first coding call. No task was added to
rescue a preferred method. Changing response guidance and the deadline together
cannot identify which change affects latency or completion.

## Complete comparison

All eight runs completed. Each candidate passed all six named external behavior
tests and its final configured language checks: 48 external test outcomes and
28 final tool-command outcomes in total. Go ran format, vet, tests, and race.
Rust ran format, strict Clippy, and tests. This establishes only those sampled
behaviors and the executed host configuration, not universal correctness.

| Method | Go reported tokens | Rust reported tokens | Two-task total | Two-task episode time | External tests |
| --- | ---: | ---: | ---: | ---: | --- |
| Ordinary agent | 112,813 | 73,987 | 186,800 | 163.375 s | 12/12 passed |
| Complete guidance | 148,304 | 83,567 | 231,871 | 186.137 s | 12/12 passed |
| Guidance and tools | 124,458 | 83,562 | 208,020 | 178.748 s | 12/12 passed |
| Guidance, tools, and checkpoint semantic review | 199,322 | 231,379 | 430,701 | 497.085 s | 12/12 passed |

The complete retry used 1,057,392 reported tokens. This includes coding, repair,
rebuttal/status responses, and two reviewer calls. The reviewers used 52,658 tokens.
Their calls alone do not represent the semantic arm's whole-episode cost.
Cached input is already included in input totals. Native coding usage matched its
request receipts where enabled. Both reviewer streams matched their diagnostic
receipts. No trial cost is treated as zero because a receipt is missing.

For these two tasks, the semantic arm used 2.07 times the reported tokens and
2.78 times the episode time of guidance and tools. These are descriptive sums,
not causal estimates or a general performance claim. Each cell ran once. Model
variation, shared caches, serial order, and the small task set limit comparison.
No monetary saving or provider billing amount was computed. Earlier campaigns'
unknown totals remain unknown and are excluded from this retry's complete total.

## Semantic outcomes and independent adjudication

The Rust reviewer completed in 106.862 seconds with 24,638 reported tokens. It
returned all 21 rows: 18 pass, one DOC-01 violation, and two unknowns. The Go
reviewer completed in 147.730 seconds with 28,020 tokens. It returned all 30 rows:
28 pass, no violation, and two unknowns. Both reports passed the existing protocol
and source-citation validator. That validation does not prove judgment accuracy.

The Rust DOC-01 finding was supported. Before feedback, public API documentation
and a runnable example were absent. The same coding agent received the concrete
finding, added purpose/ownership/time/error documentation and a runnable example,
and ran fresh checks. Independent final checks passed, including the new doctest.
The added descriptions match the supplied expiry, redelivery, failure, and token
contracts on inspection. This is one confirmed documentation repair. It is not a
confirmed runtime defect repair or a semantic accuracy rate.

The external behavior tests passed on both semantic snapshots *before* review
feedback as well as on their final snapshots. No extra runtime correctness gain
or false runtime correction was observed in these fixed cases. No whole-policy
compliance comparison was made across the other arms.

The Rust repair did not get a fresh full semantic review. At the next admission
point, recorded coding and reviewer usage was 204,684 tokens. The fixed 100,000-token
reservation would exceed the 300,000-token cell allowance. The controller correctly
declined another review. The final episode total, including its status response,
was 231,379 tokens. Full semantic verification therefore remains incomplete.

The raw status tag `review_admission_allowed` is ambiguous: it records the global
allowance result while the cell reservation failed. The source-bound admission
audit identifies the actual failed condition. The incomplete verdict and refusal
to dispatch are correct. This diagnostic-label defect must not become a new model
finding or a reason to change the candidate code.

Rust's remaining unknown rows concerned the explicit dependency/toolchain profile
and workload/resource justification. The agent documented source-based resource
bounds and did not invent capacity limits, dependencies, or a new target policy.
No fresh review reassessed those rows, so they are not silently closed.

The Go unknown rows were FMT-01 and VULN-01. The reviewer lacked the definition or
resolved provenance of the formatter/vet wrapper and the requested vulnerability
evidence. Bound tool records existed in the controller but were not fully passed
to that reviewer. The task did not change dependencies or request a release. The
vulnerability row also needs careful conditional applicability; it is not grounds
to invent a new security workflow for this task. No Go code defect was reported.

Both semantic runs emitted explicit incomplete results. The status helper returned
exit code 2 for the actual Rust incomplete record, even though native Codex exited
zero. The coding agent also reported the review limit. Completed coding, passing
tools, complete cost accounting, and full semantic acceptance remain distinct.

## Small post-trial tool probes

These probes ran after all coding episodes. They used separate source copies and
no model calls. They are not extra task cells, do not change the frozen results,
and are not included in the comparison's token or episode-time totals.

Rust's existing `cargo rustdoc --locked --offline --lib -- -D missing_docs` rejected
the exact source before the DOC-01 feedback in 0.092 seconds. It accepted the repaired
source in 0.253 seconds. It also found missing public documentation in the other
three Rust final snapshots. These are presence diagnostics, not complete DOC-01
judgments or a new cross-arm quality score.

A synthetic counterexample replaced all useful Rustdoc text with `Documentation.`.
The same lint still passed. Thus the lint can cheaply catch absence, but cannot
verify behavior descriptions, error semantics, ownership, or example adequacy.
Do not replace the full semantic obligation with that tool's green result.
The measured probe does not prove what a revised coding workflow would cost.

The existing Go adapter also emitted actual formatter/vet commands, selected files,
and executing toolchain/environment records through `WBG_CHECK_SCOPE`. The two
probes completed in 0.092 and 0.264 seconds. This confirms that the missing provenance
can be obtained through an existing capability. No new retrieval service or core
subsystem is needed for this gap. No reviewer rerun consumed those records, so the
original unknown verdicts remain unchanged.

## Method recommendation for review

Do not adopt full-pack semantic review after every source-changing turn as the
default from this evidence. It completed reports, but did not produce a full
semantic pass under the fixed budget. Its only confirmed repair was documentation,
and a cheap existing tool can detect that repair's initial presence gap. The
pilot gives no observed runtime correctness gain to offset its extra cost here.
This is not evidence that semantic review has no value on other tasks.

Keep the smallest in-scope operating method:

1. Native start/resume events deliver authoritative language guidance. Availability
   is not compliance. Preserve all baseline obligations and explicit scope.
2. On actual relevant changes, return cheap deterministic diagnostics. At completion,
   run the configured broader checks on current bound inputs. Include actual command,
   toolchain, scope, and output evidence, not only a wrapper name or a claimed pass.
3. Use scripts/tools behind a callable CLI for execution and explicit status. Native
   hooks supply timing and delivery. They are not a protected security or merge gate.
4. Keep semantic review available at an explicit agent/human checkpoint. Make automatic
   semantic continuation an opt-in policy, not an assumed best default. Supply the full
   relevant obligations, contracts, current source/change, and actual check evidence.
5. Return new actionable, source-grounded findings to the same agent for bounded repair
   or evidence-backed rebuttal. Report unknowns and limits with their reasons. Do not
   spend repeated model continuations merely to acknowledge an unknown or a budget cap.
6. A deterministic pass remains scoped. A project that requires semantic acceptance
   still needs its declared semantic evidence. Optional scheduling cannot waive a rule,
   promote unknown to pass, or relabel an unresolved full review as complete.

This recommendation selects mechanisms for WBC's declared guidance and evidence
function. The sample does not prove that guidance and tools make agents generally
more correct than an ordinary agent. It supports their feasibility and exposes
limits of an automatic semantic default. The explicit-review cadence was not a
separate matched arm, so no savings claim is made for that proposed adjustment.

The accepted direction previously proposed automatic semantic completion review.
The adjustment above is evidence-backed advice for the user to evaluate; it is
not silently applied as an accepted product requirement. No background timing
comparison was added, because this trial did not establish enough default semantic
benefit to justify that extra comparison. No task or reviewer panel was added.
Core design, extraction, installation, and wider host support remain on hold.

## Evidence and verification

The external root retains `protocol.json`, `same-inputs-proof.json`, the 87-file
`frozen-manifest.json`, tool identities, and both normal native trust snapshots.
It retains each native prompt/command/event stream, source snapshot, real check
output, external oracle result, review request/report, diagnostic receipt, and
explicit status record under `cases/`.

`audit.json` reconciles all eight outcomes and pre-feedback semantic snapshots.
`cost-breakdown.json` keeps input, cached-input, output, and total counters.
`admission-audit.json` records the local reservation failure. The post-trial probe
files retain the existing-tool controls and their stated limits. The local test
scripts and result files remain separate from native and semantic evidence.

Frozen inputs, supplied contracts/tests/manifests, source snapshots, selected tool
versions, and documentation links were checked. Trial auth references were removed.
No product runtime code or historical failed result was overwritten. This is a
completed small experiment, not a WBC release qualification.
