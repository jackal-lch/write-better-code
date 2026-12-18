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

## Run the Cross-Layer Milestone Audit gate

Once per layer integration (or every 3-4 completed modules), run the four fixed probes from `wbc-stack/templates/MILESTONE-AUDIT.md` in addition to module unit tests:

1. **Orphan capability diff**: compare bottom-layer exported capabilities against upper-layer production callers (`WBC-DET-1`).
2. **Vertical wire trace**: trace the outermost public entry point down to every real wire encoder or backend via a shared `contracttest` matrix (`Run<Iface>Contract`).
3. **Path parity diff**: verify secondary execution paths (resume, retry, queued, async child, batch continuation, reconcile) reuse the primary guarded choke point and synchronous critical-state accounting (`WBC-SEM-1`, `WBC-SEM-3`).
4. **Test-substitute & test-only-field audit**: reject stubbed internal collaborators, test-only capability fixtures, store backdoors, and single-implementation claims (`WBC-SEM-2`), and keep the fast (`<2s`) zero-network Walking Skeleton `e2e/` test green under default `go test -race ./...` or `cargo test`.
