---
name: wbc-review-implementation
description: Audit a completed development round against its agreed goal. Use when the user wants to know what shipped, what was missed or drifted, and which obsolete code or files remain.
metadata:
  version: "1"
---

# WBC Review Implementation

1. State the goal in one sentence. Cite the request, accepted plan or owning contract. List its observable promises. Identify the project, starting revision and end state, including local changes. A diff describes work done. Use the agreed goal to judge it. If intent or the starting revision is unavailable, state which comparison remains possible.
2. Trace each promise from the user's actual entry point through the implementation. Read its callers, configuration and tests. Exercise the public path or the closest available check. Compare the result with an expectation taken from the goal. A passing helper test establishes only what that helper does. Record the command and observation, or label the evidence as inspection only.
3. Scan the whole project for leftovers from this round. In Git, start with `git status --short --untracked-files=all`, the base-to-end diff, and `git ls-files --cached --others --exclude-standard`. The inventory includes tracked files and non-ignored new files, including hidden paths. Derive old names, flags, formats and paths from the change. Search the inventory across code, docs, tests, manifests and automation, including files outside the diff. For example, run `git grep --untracked -n -F -e OLD_NAME -- .` from the root for each relevant name. Use the project's file inventory and search equivalents if Git is unavailable. Inspect relevant shipped or generated inputs separately if the inventory excludes them.
4. Read each candidate in context. Trace active callers, packaging, dynamic registrations, migrations and compatibility promises as applicable. A reference in an archive can document history. A public hook can have consumers outside the repository. Classify each candidate as obsolete, intentionally retained, or unresolved. Give the evidence for that judgment. Leave cleanup to an explicitly requested change.
5. When auditing a layer integration or milestone round (every 3-4 modules), run the 4 Cross-Layer Milestone Audit probes:
   - **Orphan capability diff**: verify bottom-layer exported capability flags/options have real production writers, not only `*_test.go` / `#[cfg(test)]` writers.
   - **Vertical wire trace**: trace from the outermost public API down to every real wire encoder/backend across all implementations of multi-implementation interfaces.
   - **Path parity diff**: compare secondary paths (resume, retry, queued, async child, batch continuation, reconcile) against the primary guarded choke point, synchronous critical-state accounting, and cross-resource visibility ordering (`412`/`409` races).
   - **Test-substitute & test-only-field audit**: reject acceptance tests that stub internal collaborators, populate capabilities only in test fixtures, peek into internal stores instead of public APIs, or cover only 1 implementation of a multi-implementation interface.

Lead the report with the goal and whether the round achieved it. Account for each promise as **built**, **missed**, **drifted** (implemented behavior differs from the agreement), or **unverified**. Cite a file and symbol, passage, or observed output for each. Then list the legacy candidates and their dispositions. State what the repository scan covered, what it excluded, and which checks actually ran. When a category has no findings, qualify that result by the scope examined.
