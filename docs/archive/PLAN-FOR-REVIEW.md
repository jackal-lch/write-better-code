> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Prior operating plan

Status: Historical record. The current [method decision](METHOD-DECISION.md)
supersedes this proposal. Use [the core boundaries](CORE-BOUNDARIES.md) for the
first extraction. The text below retains the pre-finalization plan and its limits.

Date: 2026-11-11

Recorded status before finalization: Operating direction accepted by the user on 2026-11-11. Feasibility and
quality/cost qualifications remain open. Earlier timing recommendations are research
history. Core design and extraction remain on hold until the qualifications below.

Qualification update: [bounded normal Codex controls passed requalification](NATIVE-REQUALIFICATION.md),
including native graceful interruption, full small-pack delivery, and one resume.
The first [fixed quality/cost pilot](FIXED-PILOT.md) stopped on a reviewer timeout.
The [authorized retry](FIXED-PILOT-RETRY.md) completed all eight comparisons with
complete usage. No sampled runtime correctness difference appeared. The semantic
arm cost more and left both full reviews incomplete. Its report recommends making
automatic semantic review opt-in. That is a proposed adjustment for the user's
method decision, not a silently adopted requirement. Core design stays on hold.

## Accepted direction

Validate a small existing-session harness with two check cadences:

- Reliable rule guidance and inexpensive deterministic feedback during coding.
- Broader deterministic verification and one independent semantic review at a
  coherent, source-changing completion checkpoint, followed by bounded repair.

The native check/review/feedback/repair path has been exercised in a controlled
Codex fixture. Normal local hook activation now has bounded evidence. Its value
as a default schedule and product installation remain unqualified.
See [the feasibility record](FINAL-FEASIBILITY.md) for exact
limits, failures, and observed usage. This proposal does not claim a universal best
method or measured savings.

## Scope

Help the user's existing coding agent follow predefined engineering rules and
project contracts. The agent owns implementation, priorities, its todo list, and
repair. Go and Rust are the first language targets. Host support is qualified
separately. Preserve their baseline obligations rather than blend third-party
style advice into a new standard.

No project launcher, task planner, workflow manager, mandatory TDD, general write
interception, application QA platform, test generator, or merge/release service.
No default reviewer swarm, synthesizer model, five-stage EGM process, or open-ended
debate. Research references are not extra product requirements.

## Normal use

| Point | Behavior | Why it belongs |
| --- | --- | --- |
| Session start/resume | Deliver applicable authoritative rules and the feedback contract | Availability of a skill alone does not ensure the model reads it |
| Relevant changes during coding | Run only checks suitable for cheap early diagnostics; coalesce work | Catch mechanical errors without paying for a model per write |
| Source-changing turn about to settle | Verify the current scope, then run bounded semantic review if checks succeed | Use a more coherent source state and keep feedback in the active session |
| Human or agent explicitly requests review | Run the same review on the declared scope, even without a new edit | Supports early checkpoints and existing code without another workflow |
| Repair or evidence-backed rebuttal | Verify new evidence, or retain an unresolved dispute | A patch or assertion alone is not a resolution |

Pure discussion without relevant source/policy/input changes does not trigger
automatic paid review. Inspect actual files at the checkpoint, not only tool names
or transcript commands. Include shell writes, deletions, and untracked files.
Background semantic review is a comparison candidate, not the initial proposal.

## Trigger and execution method

Use native hooks or equivalent extension events for automatic invocation and
model-visible delivery. Use a CLI backed by scripts/tools as the common callable
execution path. Use prompts to express semantic criteria. These are different
roles, not competing implementations.

Use a completion checkpoint for bounded repair feedback, not a pre-write permission
gate. A temporary broken cross-file edit is not a reason to refuse the next write.
A host may display initial assistant text before its completion hook runs; WBC
cannot promise to prevent every premature completion statement.

The normal installation must use the host's regular trust controls. The automation
option used in the feasibility fixture is not the installation procedure. A host
without the required events gets explicit CLI review only. Do not call that
automatic support or introduce an outer launcher to disguise the limitation.

## Deterministic checks

Select commands from the language rules and declared project contracts. Examples
include formatting checks, build/type analysis, static analysis, tests, race checks,
and existing project behavior probes. They establish only their executed scope.

Separate inexpensive diagnostics from broad or expensive checks. Do not run a full
test/race matrix after every file write. The exact early-check set and time budget
must be measured on each language/project; no universal speed threshold is claimed.

Keep actual command status, output, configuration, scope, and input identity.
If the agent already ran the same checks through WBC, a checkpoint can reuse only
complete evidence whose bindings still match. Arbitrary command history is not
such evidence. This is exact current-evidence reuse, not changed-source caching.
Distinguish zero tests, failure, unavailable tools, unsupported scope, and successful
execution. Do not credit test adequacy from command success alone. Return mechanical
failures before spending on ordinary semantic review of that incomplete source.

WBC consumes project checks. It does not invent product requirements, weaken tests,
or generate an application-driving framework as part of installation.

## Semantic review

Use one fresh read-only reviewer context by default. It receives authoritative
rules, project contracts, the exact change, necessary current source, and actual
check evidence. It does not inherit the coding conversation's justifications as
facts. Fresh context must still receive the context needed for the assigned duty.

Review engineering obligations and contract compliance without letting one mask
the other. Do not import a third-party code-smell baseline or lifecycle preference
as a WBC rule. Missing context is unknown. Required rules cannot disappear to make
a smaller prompt, and a scoped pass is not whole-project acceptance.

Return a source-grounded trigger, consequence, and evidence for each finding.
Use counterexample execution when practical to confirm a runtime defect; do not
drop a declared architecture or other semantic obligation merely because one
executable probe cannot decide it.

One reviewer in a fresh context is already experimentally feasible. Extra reviewers,
different model families, or extra review stages need separate demonstrated value.

## Feedback and repair

Send the actionable content into the same coding agent's model context, not only
the terminal UI or a report path. Retain full raw evidence separately. Group repeat
findings and keep the short message useful without silently dropping obligations.

The agent has three legitimate responses:

1. Repair a supported finding and recheck the new source.
2. Supply checkable source or execution evidence that rebuts it.
3. Report missing context, an unavailable tool, or a decision the user must make.

Do not apply findings blindly. Also do not erase them merely because the author
says they were intentional. A rebuttal is evidence for reassessment, not an automatic
waiver. No automated negotiation subsystem is proposed. Unresolved disputes remain
visible if the current evidence or remaining budget cannot settle them.

Bind outcomes to the source, policy, tools, configuration, and declared inputs.
Discard superseded results from current feedback. A completed fix needs suitable
fresh verification. A valid old finding must not force repair of different code.

## Cost and interruption policy

- No model call per file edit. No automatic paid review for unchanged relevant inputs.
- One semantic reviewer per checkpoint; do not duplicate work in a panel by default.
- Start with at most two repair continuations per original user turn. This is a
  proposed safety bound, not a measured optimum. Continuations must not reset it.
- Set command/reviewer deadlines and a model-call/use allowance before running.
  Stop dispatching later calls when the allowance is exhausted or usage is unknown.
  Observed token limits are not guaranteed provider spending caps.
- Do not repeat unchanged findings endlessly or require repeated clean model rounds.
- Keep failures and incomplete outcomes visible. A limit, user interruption, or
  missing tool cannot become a pass or an instruction to make blind code changes.
- Measure coding-agent input/output, reviewer usage, repair/rebuttal work, stale
  calls, and user-visible wait. Cached input remains inside input totals.

The new native repair fixture used 85,813 reported tokens for a tiny function.
That makes economic validation a condition for an automatic semantic default,
not a claim to defer until after building the core.

## Evidence for each part

| Proposed piece | Evidence actually obtained | Remaining qualification |
| --- | --- | --- |
| Guidance delivery | Upstream hook/builder probes; native Codex SessionStart hook executed | Complete WBC rule receipt, resume, compaction, and normal installation |
| Early deterministic feedback | Real Go/Rust commands; native Codex PostToolUse formatting executed | Cadence/coalescing benefit and full language-specific coverage |
| Checkpoint checks and independent review | Real Go checks followed by two native-triggered fresh model reviews | Complete baseline packs and realistic larger scopes |
| Same-agent repair | Native Codex finding receipt, edit, fresh review, and external fail-to-pass | Normal-trust path and comparative uncoached task outcomes |
| Source-backed rebuttal | Native Codex rejected a deliberately false finding without changing correct code | General false-positive handling and controller reassessment |
| Freshness, unknowns, suppression, limits | Existing relevant regression suites and live missing-contract control; direct unchanged/limit replays | Native races, interruption, and error/limit notice delivery |
| Claude Code and Pi automation | Readiness/live failures retained | Not qualified; do not promise support yet |

Feasibility results are deliberately narrow. Native Codex trials used the documented
audited automation trust mode. They do not qualify a release, installer, all 30 Go
or 21 Rust obligations, or all three hosts. Unmeasured details remain proposed
parameters or explicit qualification work, not facts.

## Remaining work order

1. Keep the accepted operating direction and scope fixed. Do not design the core first.
2. Qualify normal native trust/delivery on Codex and the exact changed-turn/no-change
   behavior. Test shell edits, temporary multi-file breakage, stale results,
   interruption, limits, and failure notices.
3. The bounded four-arm pilot is complete. Use the retry record for its fixed
   model, tasks, rules, tools, external oracles, costs, and limits. Do not repeat
   or enlarge it automatically. The condition for an extra background timing
   comparison was not established.
4. Finalize the default using the completed evidence and the proposed adjustment:
   routine guidance and deterministic feedback, with explicit semantic checkpoints
   and optional automatic review. Preserve semantic acceptance obligations and
   incomplete results. This is not a general quality or savings claim.
5. Cut or revise a mechanism that adds cost without useful benefit. Do not keep
   enlarging the task set just to rescue a preferred result.
6. Only after that decision, design the smallest shared core and language/host
   contracts needed by the validated method. Qualify Go and Rust separately.
   Add Claude Code and Pi automatic support only after their native trials pass.

Acceptance of the direction does not qualify a release or an unbounded evaluation campaign.
Each pilot needs a frozen task set, allowances, and stop conditions before launch.
