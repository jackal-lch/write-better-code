# WBC Stack

Optional development guidance and skills maintained in the WBC repository.
WBC remains a standalone product. Installing, updating, or removing WBC does
not install or manage Stack guidance. You can use the guidance and skills
without WBC.

Start with demonstrated task gaps; keep a skill only if actual use supports it.

## Copyable repository guidance

Use [AGENTS.example.md](AGENTS.example.md) as a source for your repository's
`AGENTS.md`. Copy the sections that fit the project into its existing
instructions. Keep project-specific commands and requirements in the project.

Get the example from the WBC Stack source. Installing an individual skill
copies only that skill. Each repository owns its adopted instructions and can
review Stack updates before applying them.

## First skill

[wbc-prevent](skills/wbc-prevent/SKILL.md) investigates
recurring mistakes and selects a structural or executable prevention. It supports
assessment-only work and bounded implementation when requested. It does not run
a scheduler or authorize changes merely because it is installed.

Example:

```text
Use $wbc-prevent on this repository. Assess these two incidents first.
Explain their common cause, or why the evidence does not establish one. Do not edit
product code during this assessment.
```

## Task and tool map

This map uses the tasks and installed capabilities observed in the WBC study.
It is not an inventory or audit of every personal repository.

| Recurring task | Existing tool or mechanism | Gap to establish | Stack decision |
| --- | --- | --- | --- |
| Apply Go/Rust engineering rules and inspect current evidence | WBC CLI and project-local skill | A concrete missing rule or evidence behavior | Keep in WBC; do not duplicate its rule list here. |
| Prevent mistakes after repeated corrections | Repository history, review records, types, lint, tests | Independent incidents with a common cause | Start with `wbc-prevent`. Its effectiveness is still to be evaluated in use. |
| Drive a real product to verify a behavior | Existing project tests, CLI/API drivers, browser tools | The required journey cannot be found or reliably driven | Defer a verification skill until a selected project demonstrates this gap. |
| Maintain a verification map | Source changes and existing executable checks | An actual map or driver has drifted | Defer; there is no selected verification skill to maintain. |
| Review design consistency | Available EGM review/drift workflows | Requirements and implementation diverge | Reuse when requested; do not create another design-review skill. |
| Improve interface design | Existing Impeccable/Unslop skills | A concrete interface problem | Keep separate from software-correctness workflows. |
| Evaluate weak tests | WBC TEST-01/TEST-02 and native counterexamples | A supported miss in a real task | Do not add a generic test-quality skill based on the completed WBC experiments. |

## Ownership

The user defines the outcome and project scope. The coding agent performs the
work. Project types, checks, and tests enforce supported invariants. WBC supplies
its declared rules and evidence states. These personal skills help select and use
those mechanisms; they do not become a parallel launcher or acceptance system.

The source of truth is `wbc-stack/` in the WBC repository. WBC's packaged skill
remains at `wbc/skills/wbc/`; its installer owns only that product integration.
The stack is excluded from the WBC wheel and source distribution. A personal skill
installation is managed separately by the host's skill mechanism.

Normal skill discovery is retained; the narrow description limits the task it
applies to. Installation does not prove a session selected or followed it.

## Optional installation

After the containing commit is pushed, ask Codex:

```text
Use $skill-installer to install wbc-prevent from
jackal-lch/write-better-code, path wbc-stack/skills/wbc-prevent.
```

The repository is private, so access needs the user's existing GitHub credentials.
The existing installer copies only the selected skill into the personal skills
location. It refuses an existing destination; inspect that installation before
replacing it. Updates are explicit through the skill installation mechanism,
not `wbc update` or `wbc install`. No stack installer or CLI is added here.

To use the companion skill only in this checkout, link its source from the
checkout root:

```sh
mkdir -p .agents/skills
ln -s ../../wbc-stack/skills/wbc-prevent .agents/skills/wbc-prevent
```

Keep the link local to the checkout. Codex discovers the skill from this repo,
and source edits are visible through the link. Remove the link to remove this
installation. A downloaded copy does not track checkout edits.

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
