> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Mechanism evaluation plan

Date: 2026-11-11

Status: Protocol recorded before the trials. Results belong in a separate report.
References supply hypotheses. They do not authorize adopting another workflow.

## Decision rule

Prefer a mechanism that closes a demonstrated gap in the existing products.
Measure concrete detection and repair outcomes. Also retain false positives,
misses, unknowns, execution failures, elapsed time, and reported model usage.
Do not equate more hooks, steps, or reviewer calls with better code.

Use these dispositions: retain existing capability, candidate for more trials,
defer, or reject the tested implementation. A small fixture trial cannot establish
a general improvement rate or justify a mandatory workflow.

## Source audit

Inspect current Go and Rust production paths. Record source hashes because the
working trees can contain uncommitted changes. Separate existing capabilities
from proposed additions. Read upstream source for any mechanism tested directly.
Do not reuse the PDF's popularity figures or test counts as current evidence.

## A. Behavior contracts and evidence

Use small Go and Rust libraries with weak happy-path tests. Include a deadline
boundary and a rejected debit that must preserve the balance. Test each defect
and a conforming implementation. Run real language checks, then fixed external
behavior assertions. Retain both results and the exact tested source.

Success means the behavior assertions reject seeded violations and accept clean
controls. This shows added coverage for these cases, not automatic contract
discovery or better tests in general. The evaluator writes the assertions.

Probe zero-test runs separately. A successful command with no tests is not evidence
of tested behavior. Check existing freshness and unknown-result regression cases.

## B. Semantic feedback and repair

Use the existing read-only Go reviewer adapter for bounded model calls. It can
carry Rust source text for this mechanism trial; this does not qualify a Rust pack
or the full Go baseline. Supply the exact contract and real check records.
Review positive and negative controls in both languages with one focused rule.
Include one missing-contract control to test uncertainty handling.

If a cited finding is correct, give the original source and finding to a bounded
repair call. Do not supply the external oracle. Apply its returned source only
inside the fixture. Rerun the same external test and review the repaired source.
Retain failed repair attempts without coaching or changing the oracle.

This controlled handoff tests model judgment and repair usefulness. It does not
prove native hooks, asynchronous delivery, same-session receipt, or todo updates.
Those require a separate native host trial. Do not claim autonomous native repair
from a controller-delivered prompt or a model-generated source replacement.

Use at most eight model calls. Retain prompts, outputs, elapsed time, and available
usage. A dispatched failure counts. Missing usage remains unknown. Stop on a
systemic model or authentication failure; preserve partial results.

## C. Interception and workflow state

Inspect and directly exercise an upstream deterministic guard where practical.
Test missing command history, failed command history, and an intervening edit.
Distinguish command occurrence from successful execution and current evidence.

Use a clearly labeled local path-guard prototype to test a denied direct write,
an allowed write, alternate shell and Python writes, and false blocking of an
allowed command that names a protected path. Do not attribute this prototype's
results to an upstream product. Do not install it into a user's coding session.

Measure bypasses and false blocks before considering pre-write controls. Do not
add mandatory TDD, phase gating, a launcher, or merge automation in this evaluation.

## Artifacts and scope

Store scripts, fixtures, logs, and raw evidence outside all three product trees:
`/Users/jackal-work/Developer/.wbc-evaluations/mechanisms-20261111`.
Record commands and local source hashes. Keep only the protocol and report in WBC.
No runtime migration or new product mechanism is authorized by a successful trial.
