> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Lessons from current agent guidance and guardrail projects

Date: 2026-11-11

Status: Reference assessment. No feature, scheduling default, or core design is
approved. These findings extend the [industry method review](INDUSTRY-METHOD-REVIEW.md).

## Result

Do not dismiss prompts as weak merely because hooks exist. Small, well-delivered
guidance can change behavior without an extra reviewer call. Do not assume that a
skill description makes the model invoke it. Also do not confuse a procedure,
structural validator, model verdict, or enforced tool decision with verified code.

The references support three distinct questions:

1. Can concise guidance prevent unnecessary work before a defect is written?
2. Can inexpensive tool feedback repair mechanical problems during normal work?
3. Does a separate semantic review add enough confirmed value to justify its cost?

WBC should answer these separately before selecting review timing. Adding all three
at once would hide which part helps. None of these references establishes one
universal method across Codex, Claude Code, Pi, and future agents.

## Source and evidence boundaries

The following source commits were fetched and retained with SHA-256 receipts.
Inventories were not truncated. Source inspection and direct script probes do not
qualify a real host installation or autonomous repair.

| Reference | Inspected source commit | Primary mechanism |
| --- | --- | --- |
| Upstream pstack, version 0.15.36 | `cursor/plugins@63912a91d52c43946f974f2aaf661334a6116a82` | Explicit skill entry, task playbooks, scripts, and evidence-oriented review |
| Ponytail | `DietrichGebert/ponytail@96608e078b2d5ea607c5c3b8b5a54d1c1fba6846` | Compact guidance, lifecycle injection, and mode tracking |
| Karpathy-inspired guidelines | `multica-ai/andrej-karpathy-skills@2c606141936f1eeef17fa3043a72095b4765b9c2` | Instruction file, skill, and editor rules |
| Matt Pocock Skills | `mattpocock/skills@4ae2317ddb22b046e26455e4f9c9b3aaaf62212d` | Explicit procedures, composable references, and fresh review contexts |
| Probity | `nizos/probity@eeac4214246a4e4875c7803058b4d00ee6642c3e` | Runtime action rules with deterministic and model-based decisions |

Raw sources, receipts, probe script, fixture, and results live outside the product:
`/Users/jackal-work/Developer/.wbc-evaluations/modern-methods-20261111`.
Thirty-three retained source files were inspected to varying depth. No paid model
calls or native installations were made in this review.

## Ponytail: guidance delivery can be the useful harness

Its [hook configuration](https://github.com/DietrichGebert/ponytail/blob/96608e078b2d5ea607c5c3b8b5a54d1c1fba6846/hooks/claude-codex-hooks.json)
registers SessionStart, SubagentStart, and UserPromptSubmit. The inspected
[instruction builder](https://github.com/DietrichGebert/ponytail/blob/96608e078b2d5ea607c5c3b8b5a54d1c1fba6846/hooks/ponytail-instructions.js)
reads the skill body and selects mode-specific content. These hooks load or update
guidance. They do not independently judge each edit's semantic correctness.

The [skill](https://github.com/DietrichGebert/ponytail/blob/96608e078b2d5ea607c5c3b8b5a54d1c1fba6846/skills/ponytail/SKILL.md)
orders decisions around complete scope and reuse while preserving safety duties.
It is not a license to optimize line count at the expense of required behavior.

**Direct probe.** Calling the unmodified builder generated 2,916 bytes for lite,
2,861 for full, and 2,930 for ultra. All three retained the selected security and
testing clauses. This is payload and content evidence, not token accounting,
native activation, or model comprehension. No activation hook was run.

**Independent published evaluation.**
[JetBrains](https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/)
reports a 10.3% lower typical task cost over 80 paired tasks, with no quality
difference they could detect. Its ten skill-only self-activation sessions had
zero activations. It evaluated v4.8.4 on Sonnet 5, not the current source pin.
Treatment used generated rules in a documented emulation of hook delivery, with
differences including prompt placement and no subagent reinjection. It is not
native qualification of the current plugin. Reduced code size was not statistically
significant at the usual 5% level. These are evaluator-reported results, not WBC gains.

**Current author's benchmark.** The
[Ponytail 5 report](https://github.com/DietrichGebert/ponytail/blob/96608e078b2d5ea607c5c3b8b5a54d1c1fba6846/benchmarks/results/2026-10-07-agentic.md)
uses 39 tasks and five runs per arm. It reports reduced cost and code size, but
disables Bash in every arm and evaluates written artifacts afterwards. Only 18
tasks have hidden executable correctness checks. It is not a trial of unrestricted
debugging, background review, or an autonomous repair loop. Do not combine its
headline with the older independent evaluation as if they measured one treatment.

For WBC, test reliable delivery of existing language rules before assuming every
improvement needs a second model. Do not add a second overlapping style guide or
inherit Ponytail's measured savings. WBG's earlier compact-guide trial already
found no added behavior or source-size benefit on its small task; see
`write-better-go/docs/PONYTAIL-ADOPTION.md` in the sibling source tree.

## Karpathy Guidelines: a small decision vocabulary, not runtime enforcement

This is a [third-party Karpathy-inspired pack](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/README.md),
not an official Karpathy-authored enforcement system. Its
[CLAUDE.md](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/CLAUDE.md)
centers assumptions, simplicity, narrow changes, and verifiable completion. The
inspected repository contains guidance and plugin/rule packaging, not a checker or
hook implementation that forces those judgments. The reviewed material did not
provide a controlled quality/cost result.

The useful candidate is concise, concrete decision wording in WBC's authoritative
rules. Broad slogans such as minimal code or fewer abstractions cannot override
language or project obligations. Test reasonable designs as well as known mistakes.
Do not treat subjective simplification preferences as deterministic failures.

## Matt Pocock Skills: separate what was built from how it was built

The current [code-review skill](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/code-review/SKILL.md)
reviews standards and specification separately in fresh contexts. It pins a diff
reference, identifies the spec, labels code-smell heuristics as judgment calls,
respects documented project standards, and caps each review report. Missing spec
is reported rather than invented. The procedure uses two reviewers; the inspected
material does not establish that doubling reviewers has a net benefit.

The [grill-with-docs skill](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/grill-with-docs/SKILL.md)
is explicitly invoked and delegates to grilling and domain-modeling. It is not a
self-contained enforcement script. The current
[TDD guidance](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/tdd/SKILL.md)
focuses tests on public seams and independent expected behavior, and rejects
tautological or implementation-coupled checks.

For WBC, keep engineering-rule and project-contract findings distinct so one does
not mask the other. This can be tested within one reviewer; it does not require a
multi-agent panel. Classify uncertainty and heuristics explicitly. Existing source
checks need exact scope before they can discharge a mechanical duty; they cannot
waive a whole semantic rule just because a tool is available.

Planning interviews, glossary ownership, mandatory seam approval, ticket creation,
and test generation are not WBC responsibilities. These skills remain useful
references without importing their development process.

## Upstream pstack: verify the finding, not just the procedure

The inspected [upstream entry](https://github.com/cursor/plugins/blob/63912a91d52c43946f974f2aaf661334a6116a82/pstack/skills/poteto-mode/SKILL.md)
uses explicit invocation and task-dependent playbooks. It is not the same package
as the separately maintained pstack-claude port discussed earlier. The upstream
`pstack/` tree had no hook-named paths, and the inspected manifest did not declare
hooks. Do not transfer the port's startup-hook claims to this pin.

[Interrogate](https://github.com/cursor/plugins/blob/63912a91d52c43946f974f2aaf661334a6116a82/pstack/skills/interrogate/SKILL.md)
asks reviewers to reproduce failures, then reruns the commands before retaining
findings. It allows no verified findings. This addresses speculative review noise.
Its fan-out mechanism is a cost choice, not proof that more reviewers are required.

**Direct probe.** The unmodified
[plan checker](https://github.com/cursor/plugins/blob/63912a91d52c43946f974f2aaf661334a6116a82/pstack/skills/poteto-mode/scripts/check-plan.mjs)
accepted a correctly structured plan with zero checked boxes and nonexistent named
evidence files. It reported zero problems. This matches a structure checker; it
does not establish execution or completion. The fixture and output are retained.

The [eval playbook](https://github.com/cursor/plugins/blob/63912a91d52c43946f974f2aaf661334a6116a82/pstack/skills/poteto-mode/playbooks/eval.md)
also separates candidate prompts from judging and checks transcripts rather than
self-reported procedure use. These are useful evaluation practices, not measured
quality or cost improvements in the inspected material.

For WBC, validate a model's runnable counterexample when practical and retain the
exact source state. A non-reproduced semantic concern remains a concern, not a
confirmed runtime defect. Do not discard architecture or other declared obligations
simply because they cannot be settled by executing one command.

## Probity: bounded context does not make per-write judgment cheap or certain

Its [enforceTdd rule](https://github.com/nizos/probity/blob/eeac4214246a4e4875c7803058b4d00ee6642c3e/src/rules/enforce-tdd.ts)
can run a model validator on each matching write. It explicitly permits transient
multi-write inconsistency and re-evaluates old denials. It defaults to ten recent
history events and clips long event text/output. Current file content, pending
action content, and event inputs are not all covered by that clipping. These are
not hard prompt-token or spending limits. Its optional single-new-test fast path
defaults off. The rule warns callers to scope matching files because AI calls cost
time and usage.

The [engine](https://github.com/nizos/probity/blob/eeac4214246a4e4875c7803058b4d00ee6642c3e/src/engine.ts)
can block on invalid results or exceptions. That supplies action control, not
evidence that the model's TDD decision is correct. The inspected live integration
test source requires authentication and can skip; it was not executed here.

For WBC, investigate narrow applicability and explicit evidence-gap handling.
Do not infer pass or defect from omitted history. Preserve separate code findings,
tool failures, and unknown evidence. The prior deterministic command-history trial
still does not calibrate this AI validator.

## Policy conflicts must not become hidden WBC requirements

These references disagree. Matt's current TDD skill puts refactoring in review;
Probity can require refactoring inside the TDD cycle. Karpathy-inspired guidance
discourages adjacent cleanup; review smell guidance can suggest extra restructuring.
Some pstack checks prescribe substantial parallel verification.

These are product policies, not interchangeable harness mechanisms. WBC's existing
rules, project contracts, and explicit exceptions remain authoritative. Copying
all the advice would produce contradictions and unnecessary work.

## Updated method comparison

Add a guidance-only treatment to the earlier proposed comparison. Otherwise the
trial cannot tell whether a result came from better guidance or extra checks.

| Treatment | Question |
| --- | --- |
| Ordinary agent, no WBC | What does the host/model already achieve? |
| Same agent with WBC guidance only | Does reliable concise guidance add value? |
| Guidance plus deterministic feedback | Do actual tool results add value beyond guidance? |
| Same plus checkpoint semantic review | Does a paid reviewer add enough useful repair? |
| Same plus background semantic review | Does earlier semantic timing help at equal limits? |

Audit that guidance reaches each treatment and does not contaminate controls.
Use organic task prompts and fixed independent behavior oracles. Separate measured
rule violations from stylistic preferences. Report host, model, source version,
and effort. Do not pool results to imply all hosts or models respond alike.

Count total coding, reviewer, repair, repeated-context, and stale-call usage.
Measure correct final behavior and useful repairs, not fewer lines, fewer calls,
more reported findings, or more visible compliance alone. Fixed limits must not
convert unfinished or unknown evidence into a pass.

A small pilot can eliminate mechanisms that plainly add cost or noise. It cannot
prove universal benefit. Scope and the core-design hold remain unchanged.
