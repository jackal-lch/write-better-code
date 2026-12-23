# WBC Stack

Optional development guidance and skills maintained in the WBC repository.
WBC remains a standalone product. Installing, updating, or removing WBC does
not install or manage Stack guidance. You can use the guidance and skills
without WBC.

Start with demonstrated task gaps; keep a skill only if actual use supports it.

## Copyable repository guidance

Use [AGENTS.example.md](AGENTS.example.md) as a source for your repository's
`AGENTS.md`. Copy the sections that fit the project into its existing
instructions. When adopting the check guidance, name the affected area and
link to the section that owns its commands and exceptions. If the project
keeps those commands in `AGENTS.md` itself, record them there directly.

Get the example from the WBC Stack source. Each repository owns its adopted
instructions and can review Stack updates before applying them.

## Choose what to try before designing a feature

Ask [WBC Refine Idea](skills/wbc-refine-idea/SKILL.md), “We know the problem.
Is this feature worth building, and what should we try first?” It reads the
project evidence, compares feasible directions and recommends a small trial.
The [evaluation](evaluations/refine-idea.md) records when the skill activates
and how its recommendations compare with a simple reminder to read the context.

## Product and architecture decisions

[WBC System Design](skills/wbc-system-design/SKILL.md) helps a user draft or
review a PRD or architecture document. For each choice, frame one product
promise, inspect the baseline and record observable criteria. Challenge the
simplest design against a credible alternative. Keep the current solution
when the evidence supports it. The document gate checks frames, inventories,
prepared assessments, and authority for accepted choices. Delegated decisions
follow the same checks. Questions include a recommendation and its reason.
The [area index](skills/wbc-system-design/catalog/areas.yaml) groups questions
across 15 architecture areas. After `decision.py frame`, use `decision.py areas`, then
`decision.py list --area <area>` and `decision.py show <topic>` using the
environment described in the skill. The [research guide](skills/wbc-system-design/references/architecture-research.md)
maps each area to published work. The gate checks each shortlisted option
against the same criteria. It accepts named combinations of complementary
tactics. Uncovered choices require external
evidence. The [worked example](skills/wbc-system-design/examples/worked.md)
compares plain files, embedded storage and hosted storage for an offline notebook. The
[skill evaluation](evaluations/system-design-skill.md) records the observed outcomes and limits.

For consistent use in another project, install this skill and adopt the
design-document section of [the example instructions](AGENTS.example.md).
Installation alone leaves invocation to the host. The WBC repository explicitly
adopts the rule for work on this checkout.

## Plan delivery after design approval

Ask [WBC Plan Slices](skills/wbc-plan-slices/SKILL.md), “The design is agreed.
What should I ship first, and how can I verify each step?” It reads the current
callers and data, then writes an ordered plan with a check for each step.
The [trial record](evaluations/plan-slices.md) covers automatic selection,
plan quality and the limits of the comparison.

## Add tests for an existing feature

Ask [WBC Design Tests](skills/wbc-design-tests/SKILL.md), “We only test the
happy path. Which promises could break, and can you add tests for them?”
It reads the contract and existing suite, chooses a public observation for
each gap, enforces edge-only fakes, shared `Run<Iface>Contract` matrices,
and parameterized boundary tuples (`N=2`, `Cap+1`, `Max+1`, mid-flight cancel)
in standard `go test` / `cargo test` / `node --test`, and runs the requested tests.
For JS/TS logic modules, it bundles an optional single-edit mutation tester
([mutate.mjs](skills/wbc-design-tests/scripts/mutate.mjs)) to replay faults in an
isolated temp copy. The [evaluation](evaluations/design-tests.md) records what
the resulting tests caught.

## Audit web UI across responsive viewports

Ask [WBC Audit UI](skills/wbc-audit-ui/SKILL.md), “Check this frontend across
mobile and desktop viewports for overflow, clipping, text spill, tiny touch
targets, or runtime console/HTTP errors.” It runs the bundled
[dom-audit.mjs](skills/wbc-audit-ui/scripts/dom-audit.mjs) across up to 15
standard viewports via Playwright (falling back automatically to system
Chrome/Chromium when bundled Chromium is absent) and reports concrete CSS
selectors and severity totals.

## Project templates and Cross-Layer Milestone Audit

Use [templates](templates/README.md) to adopt standard-runner cross-layer
verification without introducing a custom test framework:

- **Walking Skeleton `e2e/` templates** ([Go](templates/go/e2e/walking_skeleton_test.go),
  [Rust](templates/rust/tests/e2e_walking_skeleton.rs)): fast (`<2s`),
  zero-external-network black-box tests using edge-only fakes (`httptest.Server` /
  loopback listener) executed by default under `go test -race ./...` or `cargo test`.
- **`contracttest` convention** ([Go](templates/go/contracttest/contract.go),
  [Rust](templates/rust/tests/contracttest.rs)): shared contract matrix
  (`Run<Iface>Contract` / `run_iface_contract!`) for interfaces or traits with
  2 or more implementations.
- **JS/TS Explicit-State Property Checker** ([property-checker.mjs](templates/js/property-checker.mjs)):
  zero-dependency ESM library (`checkModel`) executed inside `node --test` for
  stateful transition rules, guards, invariants, boundary probes (`values:`),
  field pinning (`pinned:`), and Tarjan-SCC liveness.
- **[Cross-Layer Milestone Audit](templates/MILESTONE-AUDIT.md)**: checklist
  gate run once per layer integration or every 3-4 modules with 4 fixed probes
  (orphan capability diff, vertical wire trace, path parity diff, and
  test-substitute/test-only-field audit).

## Diagnose a reported failure

Use [WBC Debug](skills/wbc-debug/SKILL.md) when an action gives an unexpected
result. It reproduces the failure and a nearby passing case before editing,
then replays both through the same entry point after a requested fix. The
[trial record](evaluations/debug-skill.md) covers automatic selection and
the limits of the measured behavior.

## Recurring defects

[wbc-prevent](skills/wbc-prevent/SKILL.md) investigates
recurring mistakes and selects a structural or executable prevention. It supports
assessment-only work and bounded implementation when requested. It does not run
a scheduler or authorize changes merely because it is installed.

## Audit and prune agent-facing context

[wbc-prune-context](skills/wbc-prune-context/SKILL.md) audits unstructured
agent-facing instructions, editor rules, local skills, and spec docs across a
repository. It uses [inventory.py](skills/wbc-prune-context/scripts/inventory.py)
to classify claims, converts mechanically enforceable rules into types, lints,
or tests first, and runs a pre-registered blinded multi-replicate ablation with
[ablation.py](skills/wbc-prune-context/scripts/ablation.py) (transcript file-open
audit + stripped-diff separate judge) to delete prose that does not earn its
context window. Use it on demand; it has no runtime dependency on WBC.

Example:

```text
Use $wbc-prevent on this repository. Assess these two incidents first.
Explain their common cause, or why the evidence does not establish one. Do not edit
product code during this assessment.
```

## Recheck findings or review a delivery

| When to use it | What you receive |
| --- | --- |
| After a report or recommendation, ask [$wbc-verify-findings](skills/wbc-verify-findings/SKILL.md) to recheck the findings above. | A revised recommendation. Each deciding question has a source, an observed answer, and a consequence for the advice. |
| After an implementation round, ask [$wbc-review-implementation](skills/wbc-review-implementation/SKILL.md) whether it achieved the agreed goal. | A goal-by-goal assessment of the actual entry point, plus a repository-wide scan for obsolete files and compatibility paths. |

Both skills return their review in the current session. The [review trial](evaluations/review-skills.md)
shows a passing helper test alongside a failing CLI promise.

## Hand off review findings

After a report, invoke [$wbc-fix-handoff](skills/wbc-fix-handoff/SKILL.md) in
the same session. It prepares a prompt for a fresh session to check the findings,
implement fixes, review the changes, and verify the results. Bring the resulting
report back to the original session to decide the next steps.

## Task and tool map

This map uses the tasks and installed capabilities observed in the WBC study.
It is not an inventory or audit of every personal repository.

| Recurring task | Existing tool or mechanism | Gap to establish | Stack decision |
| --- | --- | --- | --- |
| Apply Go/Rust engineering rules and inspect current evidence | WBC CLI and project-local skill | A concrete missing rule or evidence behavior | Keep in WBC; do not duplicate its rule list here. |
| Prevent mistakes after repeated corrections | Repository history, review records, types, lint, tests | Independent incidents with a common cause | Start with `wbc-prevent`. Its effectiveness is still to be evaluated in use. |
| Draft or review design decisions in a PRD or architecture document | Requirements, prior decisions, sources, and pattern catalog | The document proposes or adopts an approach | Use `wbc-system-design` to compare fit, rationale, and status. |
| Drive a real product to verify a behavior | Existing project tests, CLI/API drivers, browser tools | The required journey cannot be found or reliably driven | Defer a verification skill until a selected project demonstrates this gap. |
| Maintain a verification map | Source changes and existing executable checks | An actual map or driver has drifted | Defer; there is no selected verification skill to maintain. |
| Review design consistency | Available EGM review/drift workflows | Requirements and implementation diverge | Reuse when requested; do not create another design-review skill. |
| Audit responsive web layout and browser runtime errors | Existing unit/E2E tests miss CSS overflow, text spill, tiny touch targets, and viewport clipping | Deterministic multi-viewport DOM geometry and console/HTTP check | Use `wbc-audit-ui` (`scripts/dom-audit.mjs`); keep aesthetics and functional test authoring separate. |
| Improve interface design | Existing Impeccable/Unslop skills | A concrete interface problem | Keep separate from software-correctness and DOM-geometry workflows. |
| Evaluate weak tests | WBC TEST-01/TEST-02, native counterexamples, and optional `wbc-design-tests/scripts/mutate.mjs` | A supported miss or surviving mutant in a real task | Keep inside `wbc-design-tests` (and `templates/js/property-checker.mjs` for JS/TS state machines); do not add a competing generic test-quality skill. |

## Ownership

The user defines the outcome and project scope. The coding agent performs the
work. Project types, checks, and tests enforce supported invariants. WBC supplies
its declared rules and evidence states. These personal skills help select and use
those mechanisms; they do not become a parallel launcher or acceptance system.

The source of truth is `wbc-stack/` in the WBC repository. WBC's packaged skill
remains at `wbc/skills/wbc/`; its installer owns only that product integration.
The stack is excluded from the WBC wheel and source distribution.

Normal skill discovery is retained; the narrow description limits the task it
applies to. Installation does not prove a session selected or followed it.

## Optional installation

Installing WBC Stack installs every skill in the selected Stack checkout in one operation.
Run the [Stack installer](install.py) with Python 3.10 or later from the
write-better-code repository root. For personal use:

```sh
python3 wbc-stack/install.py
```

For a project, pass its existing root directory:

```sh
python3 wbc-stack/install.py --project /path/to/project
```

The default destination is `$CODEX_HOME/skills` or `~/.codex/skills`.
Project installs go into `.agents/skills` in that project. Each skill keeps
its own name. The installer discovers new skills from the checkout. It
prints the destination and the complete list on success.

Run the same command to complete a partial install. It keeps matching copies
and adds missing skills. If an existing skill differs, the command identifies
it and exits before adding skills. Review or move the conflicting copy and
rerun. Copies use the selected checkout revision. Project instructions remain
under the project's control.

## Validation and lifecycle

Check skill structure with the skill-creator validator after edits. For useful
behavioral evidence, apply it to a real request and inspect its decisions and
artifacts. A format check does not prove judgment quality. Record when a pilot is
controller-led rather than an independent agent test.

Change the skill for a demonstrated failure or changed interface, not on a calendar.
Keep project-specific commands in the project. Add a second skill only when the
existing workflow has a distinct unmet responsibility. Do not automatically add
pstack's generators, parallel maintenance, or PR workflow.

The [first read-only pilot](evaluations/first-pilot.md) applies the method to WBC's
retained study. It establishes no new recurring cause needing a product change.
It is a controller-led exercise, not independent behavioral validation.

The [Launchpad pilot](evaluations/launchpad-pilot.md) found a recurring mechanism
in current consumers and verified an authorized repair. It informed narrow checks
for related callers, verification boundaries, and test substitutes. It does not
establish improvement over work without the skill or validate the revised wording.

A later [paired assessment of WBC Prevent](evaluations/prevention-skill-comparison.md)
tested the revised instructions. With and without the skill, agents identified
the four exposed consumers and left the cause of two review timeouts open.

The [verification-guide pilot](evaluations/verification-guide-pilot.md) tested a
CLI journey through a shared driver. It did not evaluate skill value. Its adoption
recommendation is withdrawn. The [replacement experiment](evaluations/verification-skill-results.md)
completed 24 independent runs. Both arms detected all assigned defects, with no
false alarms or unsupported completion claims. No measured quality gain supported
adding a general verification skill. Timing differed, but coverage and preparation
cost prevent a net-efficiency claim. No new skill was installed.

## Provenance

The design is informed by pstack's `correct`, `create-verification-skill`, and
`maintain-verification-skill` workflows in `cursor/plugins`, inspected at commit
`bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7`.
The skill here is newly written for this workflow; no upstream scripts or skill
files are bundled. This is not a pstack installation or an upstream compatibility
promise. The source read was the locally retained pinned checkout, not a check of
the latest upstream version.

Key adaptations are evidence-based recurrence, a supported no-change result,
separate symptom and cause, project-owned exceptions, and no mandatory AGENTS.md
rule table. WBC's research did not establish that this new skill improves results.

The standalone JS/TS verification tools (`skills/wbc-audit-ui/scripts/dom-audit.mjs`,
`skills/wbc-design-tests/scripts/mutate.mjs`, and `templates/js/property-checker.mjs`)
are adapted under the MIT License from `DeadInternetStudios/100x-engineer-skill`
(`v0.1.10`, commit `9e4dcf8`); see the `NOTICE.md` alongside each component.
