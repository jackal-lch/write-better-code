---
name: wbc-fix-handoff
description: Turn findings from the current conversation into a self-contained prompt when the user wants a fresh session to implement, review, fix, and verify them.
---

# WBC Fix Handoff

Prepare one prompt for the user to take to a fresh session. Leave implementation to that session.

Write the prompt as a direct assignment. Include the project location if known, the intended outcome, and the user's scope and constraints. Carry over each finding with enough evidence to check it. Preserve relevant paths, symbols, and reproduction steps. The receiving agent has no access to this conversation.

Give the receiving agent these instructions:

1. Check each finding against the current project. Implement the changes needed for confirmed findings. If a finding is already resolved or unsupported, record the evidence.
2. Review the changes against the findings and the intended behavior. Fix any gaps or regressions. Run the relevant checks. Repeat review, fix, and verification until every confirmed finding is resolved and verified. If blocked, finish all independent work and identify what is needed to continue.
3. Return a concise report the user can bring back to the original session for review and next-step planning. For each finding, state the outcome and the evidence. Include the changed files, checks actually run, their results, and any remaining blockers or decisions.

For both the prompt and the return report, follow the user's clipboard preference. On macOS, provide the absolute path to a unique temporary executable `.command` file that copies the exact handoff text with `pbcopy` when the user runs it. Include this delivery instruction in the prompt.
