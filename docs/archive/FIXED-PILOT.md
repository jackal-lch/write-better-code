> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Fixed quality and cost pilot

Date: 2026-11-11

Status: Stopped after two of eight planned runs. The semantic reviewer reached its
fixed deadline and left usage unknown. No matched comparison or default-method
selection is available. Core design and extraction remain on hold.

This is the historical first campaign. The separately authorized
[fixed retry](FIXED-PILOT-RETRY.md) completed all eight cells. Its results do not
erase this failure or recover this campaign's unknown cost.

## Qualification before launch

The [native requalification](NATIVE-REQUALIFICATION.md) passed the bounded normal
trust, interruption, guidance, resume, and runner controls needed for these short
sessions. Earlier failures retain their original result and unknown costs.

All trial scripts, inputs, raw events, and results are outside product trees:

`/Users/jackal-work/Developer/.wbc-evaluations/native-requalification-20261111/pilot`

No WBC runtime, installer, core, or language-pack implementation was added. Existing
WBG tools and its read-only reviewer adapter were used from recorded source hashes.

## Frozen conditions

The protocol, tasks, prompts, source/tool bindings, and executable trial scripts
were fixed before the first coding run. The manifest bound 79 files. Its hashes
still matched after the stop. Tool versions also matched after the stop.

The model was gpt-6.1-sol at medium effort for both coding and review. Codex was
0.167.1. Python was pinned to 3.12.16. Go was 1.27.3 and Rust was 1.99.1 on
Darwin arm64. Every automatic hook used normal persisted native trust.

Two independent implementation tasks were fixed:

- A Go ledger with atomic updates, rollback, overflow checks, idempotent request
  identity, independent snapshots, and concurrent access.
- A Rust lease queue with FIFO selection, expiry, redelivery, stale acknowledgment,
  input validation, token identity, and checked arithmetic.

These are external evaluation fixtures. They do not make WBC own ledger or queue
behavior. The task contracts and supplied tests stayed unchanged. Agents could
add their own tests. Every arm used the same prompt for its task.

Four arms were planned: ordinary agent; complete language guidance; guidance plus
early format diagnostics and checkpoint tools; the same with checkpoint semantic
review. Go retained all 30 rules. Rust retained all 21 rules. No rule was removed
to reduce a prompt or turn an unknown result into a pass.

The fixed serial order was Go ordinary, Rust semantic, Go guidance, Rust tools,
Go tools, Rust guidance, Go semantic, and Rust ordinary. Each task had one run per
arm. This was a descriptive pilot with no statistical superiority claim.

Allowances were fixed before launch:

- Eight coding sessions and at most six reviewer calls in total.
- At most three reviewer calls and two repair continuations per semantic cell.
- A 300-second cell deadline, 45-second check deadlines, and a 100-second reviewer
  deadline.
- A 1,600,000 observed-token allowance, with a 200,000-token reservation before
  each cell. A semantic call needed a further 100,000-token reservation and a
  300,000-token cell allowance.
- Unknown or inconsistent usage, hook/infrastructure failure, changed frozen
  inputs, or exhaustion stops later dispatch. Behavioral failure alone does not
  permit changing the task set.

These are post-call observed usage controls. They are not guaranteed provider
spending caps. Interrupted or timed-out requests can leave unknown cost.

## External checks and actual results

The external behavior tests ran only after each final snapshot, in another copy.
They did not return findings to the coding agent. Each language had six named
external tests. Before launch, each oracle accepted a reference and rejected the
incomplete seed and one known mutant. Those six calibration outcomes passed.
They do not establish exhaustive behavior coverage.

| Executed cell | External behavior | Final tool checks | Episode time | Known coding tokens | Reviewer cost |
| --- | --- | --- | --- | --- | --- |
| Go ordinary agent | 6/6 passed | Format, vet, tests, and race passed | 85.925 s | 112,133 | No reviewer |
| Rust guidance + tools + semantic | 6/6 passed | Format, strict Clippy, and tests passed | 178.996 s | 83,211 | Unknown; timed out |

The other six cells did not run. They are missing data, not zero-cost successes
or failures. The two executed cells use different languages and tasks. Comparing
their token totals cannot establish that one method is cheaper.

The known pilot subtotal is 195,344 tokens. The complete total is unknown. In the
raw result schema, `total_tokens` sums retained known counters. The incomplete
reviewer receipt has zero *known* counters; that is not a zero-cost call.
`audit.json` adds `cost_total_complete: false` and a null complete total so that
this limit is explicit. Cached input is already inside input totals.

The ordinary Go agent recovered from a sandbox cache-permission error by using a
temporary Go cache. That recovery is inside its measured time and usage. Shared
cache warmth and a single serial run prevent useful timing generalizations.

## What failed

The Rust agent implemented the task, added five local regression tests, and passed
its own checks. A cheap native format diagnostic arrived before the agent's format
command. The agent then formatted the source. This shows delivery, but does not
establish incremental benefit over the command it was already about to run.

At its completion checkpoint, the harness ran the three configured Rust checks.
All passed. The independent reviewer then received:

- The full 21-rule pack and the full project contract.
- Four current source/configuration files, totaling 9,451 source bytes.
- The exact change and actual passing check records.

The retained prompt was 44,003 bytes. The reviewer was a fresh context with no
native tools, hooks, project writes, or coding-conversation justifications.
It reached 100.019 seconds without returning a report. Its event file contains
only thread and turn start records. The controller terminated the owned process
group. No reviewer or trial-hook processes remained at the later process check.

No verdict, source-cited finding, confirmed repair, or semantic pass resulted.
The retained evidence cannot distinguish model reasoning/output latency from
provider delay. This single timeout does not establish that full-pack review is
always infeasible or that a larger context subsystem is needed.

Usage remained unknown. The hook stopped further model continuation instead of
requesting a blind repair. The pilot runner then stopped before cell three.
No later paid calls were dispatched. The deadline and rule pack were not changed
after observing the result.

## Feedback limit exposed

The hook retained `continue: false`, an incomplete `stopReason`, and a
`systemMessage`. The native process still exited zero. Its JSON stream ended with
the coding agent's earlier local-check summary and a completed coding usage record.
It did not expose a new model message containing the semantic failure. Native
stderr was empty.

Thus a zero host exit and a completed coding response cannot stand for complete
harness verification. This run proves that the controller retained the incomplete
state. It does not prove model-visible receipt of this real reviewer failure.
The earlier synthetic failure-notice control remains a separate result. A future
trial must make the incomplete harness result visible without relying only on a
host UI warning or paying for another model turn when usage is unknown.

## Assessment and next constraint

Normal local Codex integration is feasible for the tested controls. The current
full-pack semantic path did not complete inside this fixed allowance. The pilot
therefore does not validate automatic semantic review as a default. It also does
not establish that guidance or tools improve task quality; their matched cells
are missing. No complete baseline-compliance comparison was made across arms.

Keep the accepted scope and baseline obligations. Do not design the core from this
partial comparison. Do not add tasks or reviewers to rescue a preferred result.

Before another paid comparison, locally qualify reviewer timeout cleanup, request
usage retention, and externally visible incomplete results. Then freeze a revised
review response/deadline allowance and rerun the same task set. Any response-size
change must retain every rule and its required assessment. A protocol replay can
qualify transport or accounting, not semantic accuracy. No revised paid campaign
was launched as part of this stopped run.

## Evidence map

At the external trial root:

- `protocol.json`, `frozen-manifest.json`, `tool-binding.json`, and
  `native-trust-reviewed.toml` preserve the launch conditions.
- `oracle-calibration.json` and `input-change-controls.json` retain local controls.
- `cases/parcel-01/` and `cases/parcel-02/` retain native commands, prompts, events,
  hooks, check records, source snapshots, and external results.
- The Rust hook folder retains `request.json`, the reviewer prompt/schema/events,
  `review-execution.json`, `review-usage.json`, and the incomplete hook output.
- `results.json`, `completed-receipts.json`, `audit.json`, and `postmortem.json`
  retain the stopped outcome and its independent reconciliation.

Auth references were removed after the trial. Product source hashes and document
links were checked separately. Historical results were not overwritten.
