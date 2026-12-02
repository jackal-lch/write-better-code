# Agent instructions

## Run the check for the changed area

After an edit, run the check that covers the changed files. If the project
maintains commands in a contributor guide, read its current check section
before selecting the command. Follow its directory-specific exceptions.

## Justify decisions in product and architecture documents

Use the separately installed `$wbc-system-design` skill when drafting, revising,
or reviewing a PRD or architecture document. Check each proposed and accepted
design choice by first recording the user promise, observed baseline and
decision criteria. Use published patterns to challenge the simplest design.
Explain which design fits the requirement,
why an alternative fits less well, and what the choice costs. Preserve its
status and cite the evidence. Use the same preparation for delegated choices.
Give the recommended option, reason, cost, and switching condition with
each decision question. Require the final document gate before reporting
all choices settled. Mark unresolved choices open. Implementation
follows the accepted design. Return new or invalidated choices to the owning
document. If the gate is unavailable, report the gap and keep the review open.

## Reproduce and verify bug fixes

For behavior bugs, reproduce the failure before editing when possible, then repeat the original action under the same conditions after the fix. If a regression test covers that path, use it to verify that the intended assertion fails before the fix and passes after it. Check nearby behavior the fix could affect. Report what you observed and what you could not verify.

## Resume work across sessions

When pausing work that will resume in another session or handing it off, record the goal, worktree or revision, verified results and evidence links, open items, and the next authorized action. Use the project's existing task record when available. On resume, check whether the verified inputs still match before relying on earlier results.
