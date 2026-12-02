---
name: wbc-debug
description: Diagnose and fix reported software failures, regressions, and unexpected behavior. Use when something stopped working, a saved change seems to disappear, or actual command output differs from the expected result.
metadata:
  version: "1"
---

# WBC Debug

Return a diagnosis the user can check. For a requested fix, show what the user now observes under the condition that failed.

1. **Establish the expectation.** Identify the action, input, relevant state and expected outcome. Cite the user's requirement, accepted contract or known working behavior. If intent is unclear, separate what you observed from what still needs a decision.
2. **Reproduce before editing.** If an acknowledgement was lost, inspect the existing operation's status or receipt before any retry. Keep an uncertain write pending when repeating it could duplicate the effect. Use the project's CLI, API, UI or a test that drives the same public path. Inspect its result and any persisted state. Run a nearby case that should pass. Change one relevant condition so the difference helps distinguish causes. Keep the same two cases for the final check.
3. **Locate the first wrong result.** Trace the failing action from the last correct observation across the next boundary. Compare the control. Name the file, symbol or operation responsible and the evidence that distinguishes it from the next plausible cause.
4. **Repair and replay.** For diagnosis alone, report the finding. When a fix is requested, change the responsible path and replay both cases through the same entry point. Verify the outcome against step 1. If a dependency is unavailable, use a substitute only to establish behavior it actually exercises. Identify the missing observation and the smallest check that could settle the rest.

Use one compact record for the two cases: **action and condition | expected | before | after | evidence**. A command with its actual output, a request receipt, or a test name with its decisive assertion can identify the evidence. Mark a check that did not run and explain why. Lead the final reply with the user-visible result, then give the cause, the decisive observations and any remaining uncertainty. Claim a verified fix only when the reported failure is corrected and the nearby case still passes.

The [worked queue diagnosis](examples/queue.md) shows the same public command returning success on both faulty and correct code. Its output and saved state establish which behavior the user received.
