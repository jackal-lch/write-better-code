> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Operating method decision

Date: 2026-11-11

Status: Current method. The user directed finalization after reviewing the completed
pilot and the proposed adjustment. This document is the single method decision.
It supersedes earlier automatic-semantic-default recommendations. Core boundary
design can proceed. Product behavior and installation remain unimplemented in WBC.

## Purpose and scope

Help the user's existing coding agent follow declared engineering rules. The agent
owns implementation and repair. WBC provides guidance, current checks, semantic
review when requested, and actionable evidence. Go and Rust are the first packs.

Preserve all 30 Go and 21 Rust baseline obligations. Scheduling a semantic review
explicitly does not disable those obligations. A tool-only result cannot establish
full baseline conformance when required semantic evidence is missing.

## Selected timing

| Point | Default action | Model use |
| --- | --- | --- |
| Start or resume | Deliver authoritative rules, scope, and the feedback contract | No reviewer call |
| Actual relevant input change | Coalesce identical bindings; return cheap deterministic diagnostics | No reviewer call |
| Source-changing turn about to settle | Run the configured broader deterministic checks | No reviewer call |
| Explicit agent or human review request | Check current prerequisites, then use one fresh read-only reviewer | Bounded paid review |
| New supported finding | Return evidence to the same agent for repair or rebuttal | At most two repair continuations per originating turn |
| Unknown, unavailable evidence, or limit | Report the precise gap and current incomplete status | No forced acknowledgment-only continuation |

Automatic semantic review is opt-in. It needs an explicit project policy, declared
scope, usable evidence, and a bounded allowance. Do not enable it merely because a
host has a Stop hook. Background semantic timing is not part of the default.

An unchanged discussion does not trigger automatic checks or paid review. An
explicit request may review unchanged source. Observe actual files, including
shell writes, untracked files, deletions, and relevant policy/configuration inputs.
Do not block individual writes because a multi-file change is temporarily broken.

## Execution and delivery

Use scripts and existing language tools behind one callable CLI. Native hooks or
equivalent extension events provide timing and model-visible delivery. Prompts
express semantic duties. A skill or instruction file can make the callable path
known; its presence alone does not prove receipt or compliance.

The host adapter calls the same operations available to the user and agent. It
must not create a second checker or acceptance implementation. A host without
qualified lifecycle delivery gets explicit CLI use. That fallback is not automatic
host support. WBC never launches or owns the coding-agent process.

Short feedback includes the rule, current location, trigger, consequence, and
supporting evidence. An unknown includes its missing evidence and reason, not only
its rule ID. Keep raw evidence separately. A path or terminal warning alone does
not prove that the coding agent received a finding.

The coding agent can repair, give checkable rebuttal evidence, or report a gap.
WBC does not patch application code, rewrite the agent's plan, weaken tests, or
waive findings on the author's assertion. Reassess disputed findings against
current evidence. Unresolved disputes stay visible.

## Deterministic and semantic duties

Choose commands from language rules and declared project requirements. Separate
cheap diagnostics from broader build, analysis, test, and race checks. Preserve
language-specific toolchain, module/workspace, feature, target, and generated-file
scope. Do not invent a release policy, workload, benchmark target, or build matrix.

Keep actual command argv, toolchain identity, selected scope, configuration, exit
status, output, and evidence limits. A wrapper name or a transcript assertion is
insufficient provenance. Reuse only complete evidence with the same relevant
bindings. WBC consumes project checks; it does not generate a test framework.

Use deterministic tools for decidable parts of a rule. For example, Rust's existing
missing-docs lint can detect absent documentation. It cannot establish whether the
text correctly describes ownership or error behavior. A mechanical subcheck does
not replace the rest of a semantic obligation.

An explicit semantic review receives the authoritative obligations, project
contracts, exact change, necessary current source, and actual check evidence.
It uses one fresh read-only context. It does not inherit the coding conversation
as fact. Missing context remains unknown. Every required assessment remains
accounted for; no rule is removed to reduce a prompt or obtain a pass.

## Evidence and limits

Bind evidence to source, policy, tools, configuration, declared inputs, and scope.
Check those bindings before reuse, review dispatch, result delivery, and acceptance.
A new source state invalidates the old current verdict. Retain old artifacts as
history, not current repair instructions. A completed repair needs fresh evidence.

Keep separate results for deterministic execution, semantic assessment, delivery,
usage, and full policy acceptance. Passing tools is not full semantic acceptance.
A valid report format is not a correct judgment. Prepared guidance is not receipt.
A host exiting zero is not a harness pass.

Commands return a direct structured result and an appropriate exit status for the
requested verification scope. Unknown, failed, missing, stale, unsupported,
interrupted, or exhausted evidence cannot be presented as a pass. Full acceptance
still requires every applicable obligation and any explicit scoped exceptions.
Mixed outcomes follow the single [exit-code precedence table](CORE-BOUNDARIES.md#exit-code-precedence).
Confirmed current failures remain actionable when other assessments are unknown.
Incomplete coverage and unknown usage stay explicit; an exit code never authorizes
extra paid work on its own.

Set deadlines, call allowances, and usage reservations before paid work. Stop later
paid calls when usage is unknown or allowance is exhausted. Preserve available
receipts and report a nullable complete total. Cached input remains inside input
totals. These are observed-usage controls, not provider spending guarantees.

Explain the actual limiting condition, such as a run reservation or review deadline.
Do not turn it into a source defect or spend another model turn merely to repeat it.
Cancel only WBC-owned checks/reviewers and suppress late results. Local hooks are
not a protected merge or release gate.

## Basis and known limits

The [completed retry](FIXED-PILOT-RETRY.md) compared four methods on the same Go and
Rust tasks. All 48 sampled external outcomes passed. The semantic pair used 2.07
times the reported tokens and 2.78 times the episode time of guidance and tools.
It produced one confirmed documentation repair and no observed runtime repair.
Both full semantic outcomes remained incomplete. Cheap existing-tool probes could
expose the documentation presence gap and missing Go check provenance.

This supports a small routine guidance/checking loop and does not justify an
automatic semantic default. It does not prove general quality or savings. The
explicit-review cadence was not a separate matched arm. Native Codex controls
have bounded evidence; WBC installation, compaction, complete pack acceptance,
and Claude Code/Pi automatic support remain unqualified.

## Next implementation boundary

Use [the minimal core boundary design](CORE-BOUNDARIES.md) for the first extraction.
Use [the product development plan](../DEVELOPMENT-PLAN.md) for delivery milestones.
That plan sequences the work without changing this method or the product boundary.
Keep the existing products unchanged until an explicit migration. Do not import
all historical commands, experimental modules, or trial infrastructure into WBC.
No launcher, workflow manager, mandatory TDD, general write interception, reviewer
swarm, application QA platform, or merge/release service is added by this decision.
