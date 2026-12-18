---
name: wbc
description: Use Write Better Code for Go/Rust rule guidance, current checks, semantic review after each coding iteration, and evidence-backed repair when WBC is requested or configured in the project. Not for unrelated Go/Rust work.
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
state must stay outside the project.

## Review every coding iteration

After every coding iteration that changes code or tests, perform a semantic review
in the current coding session before proceeding. This is the default for Go and
Rust projects, including projects without hooks or reviewer configuration.

Use the applicable obligations and explicit red-line obligations (`WBC-SEM-1` single
choke point and synchronous critical state, `WBC-SEM-2` reject invalid test substitutes,
`WBC-SEM-3` cross-resource state visibility ordering) from `prepare`. Trace the changed
behavior from its public entry point. Check who owns it, what can fail, and how cleanup
works. Record the verdict, a concrete code or test reference, and any remaining gap. Fix
confirmed defects and repeat the review on the changed revision. A test-only change also
needs review. Identify which defect the assertion would catch and reject invalid test
substitutes.

Run the independent `review` command when requested, including under a project's
standing request for it each iteration. Use the installed CLI defaults. Do not ask
for project reviewer settings, usage allowances, or balances. Report the
coding agent's assessment and the CLI's `full_policy_acceptance` separately.

## Choose the operation

Use this pattern for project operations. Replace `OPERATION` from the table and set the variables
from the actual root, language (`go` or `rust`), and external state:

```sh
"$WBC_CLI" OPERATION --project "$WBC_PROJECT_ROOT" --language "$WBC_LANGUAGE" --state "$WBC_EVIDENCE_STATE" --json
```

| Operation | When to use it |
| --- | --- |
| `prepare` | Obtain all obligations, declarations, exceptions, limits, and feedback instructions at start/resume or after policy changes. Do not substitute a remembered rule list. |
| `status` | Read the full deterministic check result. A retained independent review for the current binding selects full policy status. |
| `check --phase early` | Get cheap diagnostics after relevant changes when matching current checks are absent. |
| `check --phase full` | Verify a source-changing task before it settles; reuse matching complete full checks from hooks or the CLI. |
| `review` | Perform an explicit review in the requested scope. An edit or Stop event alone does not request independent review. |
| `doctor` | Diagnose installation and tool readiness; readiness is not conformance. |
| `install` / `uninstall` | Set up, refresh unchanged owned integration, or remove it when requested. Preserve user configuration, ownership evidence, and external state. |

For `check`, replace `OPERATION` with `check` and add the phase arguments as
separate arguments. Do not run checks for unchanged discussion or duplicate them
merely to acknowledge hook output. The CLI refreshes review prerequisites. Report actual tool,
authentication, or evidence failures. Missing usage data has no effect on the
verdict or the next review.

## Act on current evidence

For the default workflow, finish the in-session review and obtain a current full
check. Report both results. The separate `full_policy_acceptance` field can
remain incomplete when the session holds the only semantic review.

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
