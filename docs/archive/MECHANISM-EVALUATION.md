> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Mechanism evaluation

Date: 2026-11-11

Status: Completed bounded first-pass evaluation. This is research evidence, not
approval to add a workflow or a claim that WBC has a working runtime.
See [the recorded protocol](EVALUATION-PLAN.md).

The [fixed WBC scope](ENHANCEMENT-PLAN.md#fixed-scope) governs all dispositions below.
A candidate or deferred mechanism is not an approved feature or roadmap item.
Successful research cannot authorize scope expansion.

## Result

The highest-value direction is explicit behavior obligations backed by executed
evidence. The existing products already supply much of the required contract and
freshness machinery. Improve and reuse that machinery before adding a new system.

The semantic controls support further trials of targeted review and repair.
They do not establish native delivery or a general quality improvement.
Command-history guards and simple pre-write filters did not establish successful
verification or complete write control. Do not make them mandatory on this evidence.

| Mechanism | Observed result | Disposition |
| --- | --- | --- |
| Source-bound evidence and explicit unknowns | Relevant existing regression checks passed in both products | Retain existing capability; verify again after extraction |
| Executable behavior obligations | Four seeded defects passed normal checks but failed contract tests; four clean controls passed both | Candidate for project-level use through existing configuration |
| Zero-test reporting | Both native runners returned success with zero tests selected | Candidate for an explicit evidence descriptor; no blanket package failure rule |
| Targeted semantic review | Both deadline defects were found; both clean controls passed; missing contract produced unknown | Candidate for wider calibration |
| Finding-assisted repair | One model repair passed the unchanged oracle and a fresh semantic review | Candidate; controlled handoff only |
| Prior-command guard | Failed tests, an echoed command name, and a later shell write all allowed the gated action in tested histories | Reject command occurrence as proof of successful verification |
| Simple path interception | Alternate writes bypassed the direct guard; a broader guard still had a bypass and added a false block | Defer mandatory interception |
| General phase gating and protected merge | Not exercised | No adoption decision |

## Sources and reproducibility

Raw artifacts are outside the product repositories:
`/Users/jackal-work/Developer/.wbc-evaluations/mechanisms-20261111`.

The directory contains the runnable scripts, fixtures, source hashes, external
oracles, command logs, model prompts and events, outputs, usage, and verification
summary. `source-manifest.json` records local Go and Rust runtime, adapter, test,
rule, profile, and integration files. These are working-tree snapshots, not clean
release builds. The Go tree had existing changes before this evaluation.

Environment: macOS arm64, Python 3.12.16, Go 1.27.3, Rust/Cargo 1.99.1,
Codex CLI 0.167.1, and Node 26.13.0. The semantic model was `gpt-6.1-sol`, the
existing WBG reviewer default. This was not a model comparison.

The PDF supplied reference ideas. Its popularity figures, measurements, and prior
test claims were not imported as WBC evidence. Current primary sources inspected:

- [Probity requireCommand](https://github.com/nizos/probity/blob/eeac4214246a4e4875c7803058b4d00ee6642c3e/src/rules/require-command.ts), commit `eeac4214246a4e4875c7803058b4d00ee6642c3e`.
- [gstack skill reference](https://github.com/garrytan/gstack/blob/f0cd9f8c4b453c1eadd714e4149174ee01179eae/docs/skills.md), commit `f0cd9f8c4b453c1eadd714e4149174ee01179eae`.
- [pstack-claude verification skill](https://github.com/michael-denyer/pstack-claude/blob/bc09365fe61c725c486ba95157fc4048bf8a0b99/plugins/pstack/skills/create-verification-skill/SKILL.md), commit `bc09365fe61c725c486ba95157fc4048bf8a0b99`.

Only the selected Probity rule was executed. gstack and pstack-claude supplied
design references. This evaluation did not qualify their complete implementations,
model validators, live application drivers, or merge behavior.

## Existing capability audit

Both products have project contracts, custom checks, evidence requirements,
freshness bindings, and explicit non-passing states. WBG also has a Go package
input-scope record. It states that package selection does not prove test execution
or branch coverage. WBR has an adapter for staging external Rust contract tests
in a disposable check workspace. These capabilities reduce the need for new
product mechanisms.

Production cadence differs. WBG uses asynchronous edit checks and bounded semantic
review after successful checks. WBR's current design verifies at Stop. The Go
`edit_review.py` and `edit_semantics.py` modules have no Rust counterparts.
Do not hide this difference in a generic language-pack interface.

The audit compared eight shared module names and the two Go-only edit modules.
None of the shared files were byte-identical. Some differences are small, such as
the command prefix in `guidance.py`. Others affect behavior: Go readiness can
exclude the reviewer probe for checks-only work. Shared filenames are insufficient
grounds for extracting one implementation unchanged.

Focused regression runs passed:

| Suite | Go | Rust |
| --- | --- | --- |
| Toolset lifecycle and gate behavior | 31 | 28 |
| Runtime tool identity | 6 | 8 |
| Asynchronous semantic protocol | 9 | Not present |

All 82 selected tests passed without skips. These are existing suites, not a full
regression run. Synthetic review tests verify protocol handling, not model judgment.
They cover relevant invalidation, failure, unknown, scope, and feedback cases.

## A. Behavior contracts

Two functions were implemented in Go and Rust. Each had a seeded defect and a
conforming version. Weak tests covered successful or non-boundary calls.

- Deadline: access is allowed only when `now < expires`. The defect used `<=`.
- Debit: a rejected debit must preserve the balance. The defect returned a changed
  balance with a rejection result.

All four Go fixtures passed the real WBG format, vet, test, and race adapters.
All four Rust fixtures passed real format, strict all-target Clippy, and tests.
The Rust projects used locked, offline builds with no external dependencies.

Fixed external assertions rejected all four defects and accepted all four clean
controls. This demonstrates missing behavior coverage in these happy-path suites.
It does not show that contracts outperform well-designed existing tests: adding
the same assertions to the normal suite would close the same gap.

The evaluator authored both the seeds and the independent assertions. The oracles
were fixed before model review and withheld from the repair call. These are small
constructed cases, not an unbiased sample of real engineering tasks. There was
no automatic extraction of requirements or tests from prose.

Separate Go and Cargo selectors each ran zero tests and exited successfully.
Command success alone cannot establish behavior-test execution. This does not mean
every package without tests must fail. Distinguish check execution success from
whether a required behavior received evidence. Framework-specific test counts or
named behavior receipts are a candidate pack responsibility.

## B. Semantic feedback and repair

The existing WBG read-only reviewer adapter received exact fixture source, one
focused rule, an explicit contract, and actual normal-check records. Rust source
was sent through the same transport to test the mechanism. This does not qualify
the WBR adapter or establish full Go or Rust baseline conformance.

| Control | Expected | Observed |
| --- | --- | --- |
| Go deadline defect | violation | violation |
| Go deadline conforming | pass | pass |
| Rust deadline defect | violation | violation |
| Rust deadline conforming | pass | pass |
| Go deadline with no contract | unknown | unknown |
| Repaired Go deadline | pass | pass |

The missing-contract control used a rule that explicitly required unknown when the
contract was absent. It establishes adherence to that instruction in one case.
It does not establish general uncertainty calibration. Debit behavior was tested
deterministically, not semantically.

For one Go defect, a separate model call received the original source, contract,
and cited finding. It returned a complete source replacement. The controller
applied that source only inside the fixture. There was no coaching or retry.

The unchanged external assertion failed before repair and passed after repair.
Its SHA-256 was `2173ac7acf12d3b3004f49c2a5349383227a2f8480921c87006b349364a1ef1c`.
The repaired source also passed format, vet, tests, race, and fresh semantic review.
This supports one useful finding-assisted repair. It does not show that a coding
agent would miss the bug without feedback or that semantic review was necessary
once the deterministic oracle existed.

Seven model calls completed without retry. They reported 73,927 input tokens and
1,610 output tokens, for 75,537 total tokens. Reported cached input was zero.
The sum of model-call wall times was 86.550 seconds. This includes the repair call
but excludes deterministic command time and evaluation authoring. It is neither a
billing estimate nor a comparison against ordinary agent work.

This overhead is material for tiny functions. The trial supports targeted admission
and cost measurement, not reviewing every edit indiscriminately. The trial did not
compare alternative reviewers, scheduling policies, or prompt sizes.

No real host hook was installed or exercised. The controller supplied each prompt.
Native asynchronous delivery, same-session receipt, todo changes, and autonomous
repair remain unverified. A CLI model call is not evidence of these host behaviors.

## C. Interception

### Upstream command-history rule

Six direct calls exercised Probity's `requireCommand` rule. Node's native type
stripper compiled two upstream files without changing rule logic. No dependencies
or host hooks were installed. Canonical histories were controlled fixtures.

| History before a gated commit action | Result |
| --- | --- |
| No matching command | violation |
| `cargo test` with failure output | pass |
| `cargo test` with success output | pass |
| Matching command, then a canonical write event | violation |
| Matching command, then a shell write command | pass |
| Only `echo cargo test` | pass |

The rule documents command occurrence, not successful test execution. These results
are not a claim that Probity violates its own contract. They show why WBC must not
reuse command matching as acceptance evidence. The shell-write case also shows the
limits of invalidating only canonical write events. Other rules or adapters could
provide additional controls; they were not tested here.

### Local path-guard prototype

A separate prototype tested six operations under two guard policies. Four operations
attempted protected writes. Two were legitimate operations.

The direct-path guard denied the protected direct write and allowed both legitimate
operations. Three protected writes still succeeded through shell or Python.
Adding a command substring filter reduced those bypasses to one. It also blocked
a harmless command that mentioned the protected path while writing an allowed file.
The remaining bypass constructed the protected path from two string fragments.

These are actual filesystem writes in a disposable fixture, behind a small local
dispatcher. They are not native hook tests or measurements of gstack or Probity.
The tiny matrix establishes counterexamples, not general bypass or false-block rates.

Do not generalize that every pre-write control is ineffective. Narrow, typed
operations can still benefit from checks. Broad write restrictions need a defined
control boundary. A text filter over selected tools is insufficient.

## Design implications

Keep these as evaluation conclusions, not new runtime requirements:

1. Use existing project contracts, custom checks, and evidence requirements for
   in-scope behavior verification. This does not authorize a feature-map format,
   test generator, or workflow manager.
2. Evaluate traceability from an important behavior to its actual test or probe.
   Do not assume that a successful broad test command covers that behavior.
3. Preserve source and policy freshness. The existing implementation already has
   substantial relevant machinery; migration must not weaken it.
4. Continue semantic trials where deterministic evidence cannot cheaply decide
   the obligation. Measure confirmed defects, clean controls, repair success, and
   extra usage. Do not reward raw finding counts.
5. Mandatory TDD, phase gating, and general pre-write interception remain outside
   the agreed scope. A successful experiment alone cannot change that boundary.

## Remaining evaluation before adoption

- Use a preregistered set of real tasks and multiple runs. Include a no-feedback
  control and keep the model, task, tools, limits, and external oracle fixed.
- Exercise cross-file, ambiguous, and legitimate designs. Record misses and false
  positives using independent behavior checks or adjudication.
- Run a real native host trial for semantic finding delivery and agent-owned repair.
  Retain exact model-visible output and distinguish stale or delayed delivery.
- Check contract evidence through installed Go and Rust products, including an
  unsupported layout and a cross-language interface.
- Compare net repair benefit with added latency, token usage, and interruption.

The first pass justifies further targeted evaluation. It does not justify copying
another project's workflow, adding protected merge automation, or migrating the
production core yet.
