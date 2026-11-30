---
name: wbc
description: Use Write Better Code for Go/Rust rule guidance, current checks, explicit semantic review, and evidence-backed repair when WBC is requested or configured in the project. Not for unrelated Go/Rust work.
---

# Use WBC

Let the CLI resolve rules, scope, evidence, and verdicts. Keep implementation,
priorities, repair, and evidence-backed rebuttal with the existing coding agent.

## Resolve scope once

Use the selected WBC environment and canonical Go module or Cargo workspace root.
Resolve ambiguous roots before checking; separate Go/Rust passes do not establish
mixed-language acceptance. Set `WBC_CLI` to the selected WBC executable. Use
`$WBC_PROJECT_ROOT/.venv-wbc/bin/wbc` for a repo-local installation, or `wbc`
when the selected environment is already on PATH. If WBC is missing, use an already authorized setup
method or report the missing command.

Use the project's declared external state, or the CLI default
`~/.local/state/wbc`. Keep that location unchanged across setup and verification;
state must stay outside the project. Never change state to escape usage limits.

## Choose the operation

Use this pattern for project operations. Replace `OPERATION` from the table and set the variables
from the actual root, language (`go` or `rust`), and external state:

```sh
"$WBC_CLI" OPERATION --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --json
```

| Operation | When to use it |
| --- | --- |
| `prepare` | Obtain all obligations, declarations, exceptions, limits, and feedback instructions at start/resume or after policy changes. Do not substitute a remembered rule list. |
| `status` | Inspect current evidence without a model call. Missing evidence is a gap, not a pass. |
| `check --phase early` | Get cheap diagnostics after relevant changes when matching current checks are absent. |
| `check --phase full` | Verify a source-changing task before it settles; reuse matching complete full checks from hooks or the CLI. |
| `review` | Perform an explicit user/agent review request within authorized scope and configured allowances. An edit or Stop event alone does not authorize paid review. |
| `doctor` | Diagnose installation and tool readiness; readiness is not conformance. |
| `install` / `uninstall` | Set up, refresh unchanged owned integration, or remove it when requested. Preserve user configuration, ownership evidence, and external state. |

For `check`, replace `OPERATION` with `check` and add the phase arguments as
separate arguments. Do not run checks for unchanged discussion or duplicate them
merely to acknowledge hook output. The CLI refreshes review prerequisites and
enforces admission. Report its exact gap if review cannot run; do not increase
allowances, erase usage, or retry unknown usage to force admission.

## Act on current evidence

Read `requested_scope`, `freshness`, `assessment_complete`, `findings`, `gaps`,
`usage`, and `full_policy_acceptance`, not just the exit code:

- **0:** Only the requested scope passed. Clean tools are not full acceptance.
- **1:** A current confirmed failure remains actionable even with unknown siblings.
- **2:** Current evidence is incomplete or invalid; stale findings have no authority.

Repair supported current findings or provide checkable rebuttal evidence. Read
retained checker output when detail is needed. Missing tools, unknown project
facts, and setup errors are gaps, not source defects. Do not invent exceptions.
After a source change, obtain fresh verification; report the rule, location,
trigger, consequence, evidence, and remaining gaps. Keep unresolved semantic work
explicit rather than inferring a pass from successful tools.

Codex 0.167.2 and 0.169.0 hooks require normal trust and allow at most two WBC repair
continuations per originating turn. This skill neither activates hooks nor proves
model receipt. Use explicit CLI operations when lifecycle delivery is unsupported
or uncertain; skill discovery does not qualify another host.
When package maintenance is requested, `"$WBC_CLI" update --check` previews the
hosted commit and `"$WBC_CLI" update` updates the package. These commands take no project,
language, state, or JSON options. They do not refresh repo files or upgrade Codex.

After a package update, use `doctor` to inspect the selected repo. Repeat `install`
with its original bindings to refresh outdated owned files. Preserve conflicts;
changed hooks still require normal host trust review. Existing owned hooks refresh
without repeating `--host`; adding hooks for the first time needs `--host codex`.
Do not scan other repos.

The 0.169.0 trials verify deterministic lifecycle behavior. Real-model receipt
and interpretation were not retested on that version.
