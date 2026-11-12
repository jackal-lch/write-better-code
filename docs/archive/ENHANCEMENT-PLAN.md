> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Write Better Code enhancement proposal

Date: 2026-11-11

Status: Initial proposal. This records the discussion before implementation.
Architecture and migration details remain subject to source comparison and trials.

## Method first

The [method decision](METHOD-DECISION.md) records the finalized direction after
the user instructed work to proceed on 2026-11-11. The
[minimal core boundaries](CORE-BOUNDARIES.md) now guide the first extraction.
The [prior operating plan](PLAN-FOR-REVIEW.md) is history.
The [feasibility record](FINAL-FEASIBILITY.md) separates tested native
transport and component behavior from unqualified installation, schedules, and
quality/cost claims. Runtime extraction and product qualification remain pending.
Earlier research recommendations
and the architecture/migration sections below remain provisional discussion notes.

## Fixed scope

WBC helps the user's existing coding agent follow predefined engineering rules
through guidance, deterministic checks, semantic review, actionable feedback,
and fresh verification. Language packs make this loop reusable across languages.
Go and Rust are the first planned packs.

Improve the reliability and efficiency of this loop. Preserve the agent's ownership
of implementation and repair. This boundary controls the interpretation of all
research, proposals, and open decisions in this repository.

Do not turn WBC into a project launcher, task or workflow orchestrator, planning
system, test generator, general application QA platform, write-control system,
or merge/release service. Mandatory TDD, phase gating, and general pre-write
interception are outside the agreed scope. Project-specific checks remain inputs
to the existing verification loop; they do not make WBC own those external systems.

Before a change or experiment, identify the existing WBC requirement, the concrete
gap, and the smallest in-scope mechanism that can address it. Prefer existing
configuration and adapters. Evaluate detection, repair, evidence, and cost within
that scope. If no existing requirement needs the mechanism, leave it out.

Evidence is necessary for adopting an in-scope improvement. Evidence alone cannot
authorize a new product responsibility. Scope expansion requires an explicit user
request. Routine implementation decisions within this boundary do not require
another approval.

## Evaluation status

Other projects are references for hypotheses, not a workflow to copy.
Evaluate a mechanism's detection, repair, coverage, cost, and failure behavior
before making it part of WBC. A fixture success alone does not qualify adoption.

The [first mechanism evaluation](MECHANISM-EVALUATION.md) records real tool checks,
bounded semantic controls, and interception counterexamples. Its conclusions are
research results. They do not add mandatory TDD, phase gating, pre-write controls,
or a new product runtime to this proposal.

## Result sought

Create one framework that helps an existing coding agent follow engineering rules
across programming languages. Install language packs for the required languages.
Start with Go and Rust. Share the verification lifecycle without erasing language
differences or weakening existing obligations.

This is feasible in principle. Shared behavior must be extracted and verified.
A rename alone does not establish a reusable framework.

## Product boundary

The product supplies guidance, checks output, and returns actionable findings to
the same coding agent. The agent owns implementation, priorities, its todo list,
and repair. The product does not launch projects or replace the agent.

The central loop is:

1. Load rules and project contracts.
2. Deliver applicable guidance.
3. Detect relevant changes.
4. Run deterministic checks and semantic review under explicit conditions.
5. Return current findings with evidence and limits.
6. Let the coding agent assess and repair the findings.
7. Verify the changed source with fresh evidence.

## Core questions

The framework must define:

- Which rules and project contracts apply to a change?
- Which deterministic tools supply evidence for each obligation?
- What must semantic review assess, and what context does it need?
- When should guidance, checks, review, and acceptance run?
- How does the agent receive rules and findings?
- Which files, configurations, and execution paths does evidence cover?
- Which changes invalidate earlier evidence?
- How are setup gaps, failures, unknowns, and confirmed defects distinguished?
- How is a finding resolved after repair?
- How are cost, latency, and reviewer limits controlled?

Receiving guidance does not prove comprehension. Passing a tool does not prove all
rules were followed. A semantic verdict does not prove universal correctness.

## Guidance and enforcement

Guidance and feedback help the agent comply. They do not force compliance.
The current WBG background workflow lets coding continue and has optional rule
guidance. Preserve that distinction in product claims.

Acceptance control validates configured evidence. A configured acceptance point can
reject missing or invalid evidence. A protected merge or release boundary also
needs a control that the coding agent cannot bypass. Local editable hooks do not
provide that boundary. Protected merge and release services remain outside WBC's
scope. This distinction explains the limit of local verification; it is not a
proposal or roadmap commitment to implement those services.

Semantic review produces fallible, source-cited judgments. It must distinguish
violations from unknown assessments. A citation validates a location, not the
truth of the reasoning. Independent behavior tests can confirm concrete cases.

## Proposed architecture

| Part | Responsibility |
| --- | --- |
| Shared core | Scheduling, coalescing, cancellation, evidence freshness, finding states, budgets, reports, and lifecycle validation |
| Language pack | Engineering rules, toolchain selection, deterministic checks, source scope, semantic context, and calibration cases |
| Agent host adapter | Guidance installation, host events, background delivery, and session lifecycle |
| Project configuration | Product contracts, extra checks, build matrices, external inputs, and explicit scoped exceptions |

Keep language packs separate from host adapters. Adding a language should not
require a new host implementation. Adding a host should not rewrite language rules.

### Language pack contract

Define a small explicit contract before extracting the runtime. It should cover:

- Pack identity, version, and core compatibility.
- Rule IDs, obligations, applicability, and evidence requirements.
- Project discovery and supported source boundaries.
- Toolchain and configuration identity.
- Checker commands, input scope, result normalization, and execution evidence.
- Semantic context construction and rule assessment requirements.
- Guidance content and finding locations.
- Unsupported layouts and explicit failure behavior.
- Positive cases, known violations, and expected evidence limits.

The exact schema and extension mechanism are open decisions. Do not choose dynamic
plugins, registries, or a package distribution format before the two initial packs
show what they need.

A pack is more than a prompt and a command list. Go modules, build tags, race
checks, and toolchain selection affect coverage. Rust workspaces, features,
targets, and toolchain constraints also affect coverage. Each pack must retain
these semantics rather than hide them behind a generic success flag.

### Mixed-language projects

Assign explicit responsibility to each pack. A successful Go check and a
successful Rust check do not prove that their shared interface works.
Cross-language interfaces need project-level integration checks and semantic
obligations. Define how these obligations are owned and reported before claiming
mixed-language acceptance.

## Intervention points

| Event | Proposed action |
| --- | --- |
| Session start or resume | Provide applicable guidance and report setup gaps |
| Relevant source edit | Coalesce work and run deterministic checks |
| Semantic review conditions met | Run bounded review with declared context and budgets |
| Repair edit | Recheck current source and update findings |
| Explicit acceptance request | Run the required acceptance scope and retain unresolved obligations |

WBG currently starts background semantic review after deterministic checks pass.
Preserve that behavior during extraction. A later scheduling change needs its own
design and evidence. It should not be bundled into a structural migration.

Host delivery limits remain explicit. Background completion, native delivery,
agent receipt, and agent repair are separate events. A direct hook replay does
not prove that a real host delivered the finding.

## Evidence invariants

- Bind results to the source, policy, tools, configuration, and declared inputs.
- Invalidate results when relevant bound inputs change.
- Do not publish stale work as a current result.
- Resolve a finding only with suitable current evidence.
- Keep unknown, failed, missing, and unsupported states distinct from a pass.
- State actual coverage. A scoped pass is not whole-project acceptance.
- Preserve applicable baseline obligations and explicit exception records.
- Keep proposed checks separate from checks that actually ran.
- Record observed usage and limits without implying a hard spending cap.
- Do not let a coding agent weaken an evaluator-owned policy to obtain a pass.

## Migration proposal

1. Compare the production paths in WBG and WBR. Separate shared mechanisms from
   language behavior, legacy paths, and optional research.
2. Define the smallest core, language pack, and host contracts supported by both.
3. Extract shared mechanisms without changing existing product behavior.
4. Preserve `wbg` and `wbr` entry points during migration. Define their future
   relationship to the new CLI before removing or redirecting them.
5. Validate Go and Rust packs separately, then validate a mixed-language project.
6. Introduce the unified installation interface after behavior is verified.

Do not migrate every experimental module into the shared core by default.
Do not broaden support claims to other languages before implementing their packs.
The unified CLI name and installation syntax are not decided yet.

## Verification required

Each migrated pack needs separate evidence for:

- Core and adapter regression behavior.
- Installed-package execution with real language tools.
- Known deterministic violations and supported clean cases.
- Semantic violations and legitimate designs, with independent adjudication.
- Native host activation and model-visible guidance and finding delivery.
- Agent-owned repair followed by fresh verification.
- Evidence invalidation after relevant input changes.
- Unsupported scope, unavailable tools, reviewer failure, and budget exhaustion.
- Mixed-language responsibility and integration checks where supported.

Preserve the Go baseline's 30 obligations and the Rust baseline obligations during
migration. Passing synthetic reviewer tests does not establish semantic accuracy.
Historical trials do not qualify a new core, pack version, or host workflow.

## Evidence available at discussion time

The discussion reviewed WBG's `README.md`, `Go-AI-Engineering-Plan.md`, `TOOLSET.md`,
`pyproject.toml`, and `docs/VERIFICATION.md`. It did not include a complete WBR
source comparison or an implementation trial of this architecture.

WBG records native deterministic finding delivery and agent repair. Its current
asynchronous semantic native delivery must not be treated as qualified by that
deterministic trial. Earlier full-source trials apply to their original snapshots
and workflows. No general improvement rate, semantic accuracy rate, or cost saving
is established for Write Better Code.

These statements summarize the reviewed records. They are not new verification.

## Open decisions

- Which production modules are actually identical or compatible across WBG and WBR?
- What is the smallest stable pack contract?
- How are packs installed, pinned, upgraded, and checked for core compatibility?
- How are project roots and overlapping pack scopes resolved?
- Who owns cross-language obligations and their acceptance evidence?
- How are rules named and versioned without losing existing finding identity?
- Which existing configurations and state formats need migration support?
- Which host integrations and acceptance modes belong in the first release?

The operating method is now finalized. Use METHOD-DECISION.md and
CORE-BOUNDARIES.md for the current work. The architectural and migration notes
above remain historical proposals where they differ from those documents.
