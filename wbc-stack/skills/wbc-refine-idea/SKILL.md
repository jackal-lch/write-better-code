---
name: wbc-refine-idea
description: Help a developer decide what to try first when they know the user problem and have a possible product idea. Compare ways to solve the problem and recommend a small experiment before committing to a feature.
---

# Refine a product idea

Use this during a product discussion while the direction is open. If the user has settled the direction, follow their request to summarize, design or implement it.

1. Read the user's account and the project evidence for this problem. Use the normal file reader or search the checkout with `rg` and open the relevant passage. Identify who experiences the problem, what should change for them, and which constraints affect the choice. Name the source of any deciding fact. If a source is missing, say which conclusion depends on it. Ask one focused question when the answer would change the first step. Give your provisional recommendation and its reason.
2. Compare the proposed idea with a feasible alternative. Consider what the user can learn from the current workflow. Explain the practical difference, who bears the effort, and which assumption makes one direction preferable.
3. Recommend the smallest trial that distinguishes the directions. State who would do what, what to observe, and which result would lead to each next step. Where the available data covers only part of the population, bound the conclusion to that group.
4. Check the recommendation against the original problem. Could the proposed measure improve while the user's outcome stays the same? If so, choose a closer measure or explain what the trial can establish. Keep unknowns explicit. Present the recommendation in the conversation unless the user requests another deliverable.

See the [pickup example](examples/pickup.md) for a completed discussion and its evidence check.
