---
name: wbc-plan-slices
description: Turn an agreed feature or design into a practical implementation order for a solo developer. Use when the user asks what to land first, how to split a change, or how to plan independently verifiable increments. An implementation request for an already planned step belongs to the coding workflow.
metadata:
  version: "1"
---

# WBC Plan Slices

Deliver an ordered plan that one developer can land and verify a step at a time. Use the requested plan file or answer in the conversation. Leave implementation for the development request.

1. **Find the agreement.** Read the accepted outcome, constraints and existing plan. Keep decisions the owner already made. If delivery exposes a new user-visible rule, label it as a proposal and give its reason. Keep acceptance checks for that rule conditional on agreement. If a missing decision changes the order, identify which steps can proceed. For the blocked step, recommend an option, give the reason and name the decision the owner needs to make.
2. **Trace one real flow.** Follow the current entry point to its readers, writers and stored state. Look for any other caller that must work while the change lands. Use the project's search, code reader and existing checks. Cite the path or symbol and what it establishes. If a caller or contract is unavailable, name the missing observation and what would resolve it. Keep steps that depend on that evidence pending. Permission to release does not establish compatibility.
3. **Choose the first useful result.** Pick the smallest step a user or operator can exercise. Explain why it can land first. If a prerequisite must land alone, identify the later action that depends on it and how to verify the prerequisite. Keep subsequent steps independently checkable. One step can suffice.
4. **Write the plan in delivery order.** For each step give the observable result, its dependencies, and an acceptance check with the entry point, starting state, action and expected output or saved state. Reuse the project's plan format. Where old and new paths interact, describe how the failure can happen. Give a check that forces that condition and would fail on the unsafe behavior. Add rollout, rollback or retirement conditions when they affect a user's data, existing callers or an owner's decision.
5. **Review the saved result.** Read back the plan or review the reply. Trace each step against the agreement and its predecessors. Check that its acceptance would distinguish the intended behavior from the identified failure. Label observations made during planning and checks that still need implementation. For a file request, inspect the diff for scope and preserve unrelated work.

The [CSV approval example](examples/csv-approval.md) shows a complete two-step plan and a runnable observation that explains the order.
