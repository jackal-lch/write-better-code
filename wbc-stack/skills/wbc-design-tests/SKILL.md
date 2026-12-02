---
name: wbc-design-tests
description: Add tests for an existing feature when the user wants confidence in its behavior or asks which gaps in its suite matter.
---

# Design tests for an existing feature

1. Read the request, the documented behavior, the public entry point and its callers. Read the existing tests and the project's test command. Identify a promise that the existing tests could still pass if the feature broke. Cite the contract or caller that needs it. Treat behavior with no established expectation as an open question.
2. Choose an input or sequence that distinguishes correct behavior from a plausible failure. State who performs each action and what they can observe. Pick the smallest test that reaches that observer. For a shared or durable result, ask who needs to see it and when. A second call on the same object can miss a failure that appears after reopening, restarting or switching callers.
3. Add the missing case using the existing runner, isolation and fixture conventions. Assert the public result and any promised side effect. Leave private names and incidental ordering free to change. If the request asks only for a plan, give the cases, expected observations and runner without editing files.
4. Run the affected tests through the project command. Check that the intended cases actually ran. Where practical, replay a plausible fault in a disposable copy and inspect the failing assertion. A setup error proves nothing about the promise. If a required dependency or observer is unavailable, report the remaining gap. A substitute must observe the same behavior to support the same claim.

Deliver the requested tests or plan. For each material claim, identify the promise, the observation that covers it and the test or command that supplies the evidence. Report failures and unverified boundaries. A failing test can expose a product defect. Keep repairs within the user's scope.

The [worked reservation example](examples/reservations/README.md) shows how choosing the observer changes the test.
