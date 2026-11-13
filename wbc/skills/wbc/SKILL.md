---
name: wbc
description: Use Write Better Code for Go or Rust engineering-rule guidance, current checks, explicit semantic review, and evidence-backed repair. Apply when the user asks to use WBC or the project already uses WBC. Do not apply to unrelated Go/Rust work merely because of its language.
---

# Use Write Better Code

Use WBC's CLI as the authority for rules, scope, evidence, and verdicts. Keep
implementation, priorities, and repair with the existing coding agent. This skill
provides usage guidance; it does not prove hook activation or model receipt.

## Resolve the project

Use the user's selected Python environment and `wbc` executable. If the command
is unavailable, report the missing installation rather than guessing a different
environment or installing software silently.

Identify the canonical supported Go module root or Rust Cargo workspace root.
Use the selected `.wbc.json` language or the user's explicit selection. Resolve
ambiguous roots before checking. Do not aggregate Go/Rust results into one verdict.
Keep the same external state directory for setup, checks, review, and removal.
Use the project’s declared state location; if none is declared, the CLI defaults
to `~/.local/state/wbc`. Never place state inside the project tree.

In the examples below, `WBC_PROJECT_ROOT`, `WBC_LANGUAGE`, and `WBC_EVIDENCE_STATE`
represent the resolved absolute project path, `go` or `rust`, and external state.
Set them from the actual project, not from illustrative paths.

## Get current guidance and evidence

```sh
wbc prepare --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --json
wbc status --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --json
```

Read all obligations, declarations, explicit exceptions, findings, gap reasons,
limits, and feedback instructions. Do not replace `prepare` with a remembered rule
list. Missing project facts remain unknown. Do not create exceptions to get a pass.
`status` reads evidence without making a model call. Guidance is not a check pass.

## Check and repair

Reuse matching current check evidence delivered by hooks or retained by the CLI.
Do not duplicate a check just to acknowledge its result. When relevant inputs
change or evidence is missing, run the needed phase:

```sh
wbc check --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --phase early --json
wbc check --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --phase full --json
```

Use early diagnostics during relevant changes and full checks before a
source-changing task settles. Do not check an unchanged discussion. Repair current
supported findings or provide checkable rebuttal evidence. Read retained checker
output when a finding needs detail. A source change invalidates old findings;
obtain fresh verification. Do not repair from stale evidence or treat setup,
missing tools, or an unknown as a source defect. WBC does not edit application code.

## Request semantic review explicitly

```sh
wbc review --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --json
```

Use this only for an explicit review request within the authorized scope, with
project review policy and usable allowances. Completing a code edit or receiving
a Stop event does not itself authorize a paid review. The CLI checks prerequisites,
refreshes evidence when needed, and enforces admission. Do not edit allowances,
erase usage, change state, or retry after unknown usage to force admission.
If review cannot run, report its exact gap. Never invent a semantic pass.

## Interpret and report

- Exit 0 passes only the requested scope. Passing tools is not full acceptance.
- Exit 1 retains a confirmed current failure, even with unknown sibling duties.
- Exit 2 means incomplete or invalid current evidence; stale findings lose authority.

Read `requested_scope`, `freshness`, `assessment_complete`, `findings`, `gaps`,
`usage`, and `full_policy_acceptance`, not only the exit code. Report actionable
rule/location/trigger/consequence/evidence and remaining gaps. After repair, report
fresh verification and any incomplete semantic work separately.

## Installation and host limits

Only when setup or removal is requested, use `install`, `doctor`, or `uninstall`
with the same project/language/state arguments. Preserve existing user settings,
owned publication witnesses, and external evidence. Configuration presence is not
native activation. Codex 0.167.2 hooks require normal project/hook trust; this skill
does not grant it or configure hooks. Keep WBC's two-continuation bound when using
its native repair chain. For unsupported or uncertain lifecycle delivery, use
explicit CLI operations. Skill discovery alone does not qualify another host.
