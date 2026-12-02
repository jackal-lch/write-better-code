---
name: wbc-verify-findings
description: Recheck earlier findings, issues, or recommendations when the user asks for a second look from first principles or a Chain-of-Verification review. Return a revised judgment backed by the original evidence.
metadata:
  version: "1"
---

# WBC Verify Findings

Use the findings above in the conversation or in the supplied report. Return the review in this session. If the earlier material is unavailable, ask for it.

1. Recover the problem. Who needs which outcome, under what constraints? Locate the requirement or owner's statement. Separate each material claim about what happens from the proposed remedy. Treat the earlier review as the first draft.
2. Write a neutral, answerable question for each premise that could change the advice. Include a question that could overturn the leading explanation. For “add retries because writes disappear,” ask “What does the caller observe when the first write succeeds but its acknowledgement is lost?” A repeat write could itself cause the defect.
3. Answer each question from its source before reconciling it with the draft. Inspect current code and callers for mechanics, the owning document for intent, and a real invocation for observed behavior. For a research claim, read the original study and check its setting and limits. Record the observation and locator. Keep the proposed answer out of each lookup. When working in one conversation, use a fresh source check for each question. An unavailable source or unrun check leaves the specific claim unverified.
4. Rebuild the recommendation from the verified answers. Check whether the existing behavior already meets the goal and whether the proposed remedy addresses the demonstrated cause. Lead with what to do and why. For each original finding, show what holds, what needs correction, or what remains unknown. Include the deciding question, its evidenced answer and the consequence for the advice. For an unresolved issue, name the smallest check that would settle it.

This adapts the draft, question, independent answer and revision sequence from [Dhuliawala et al., Chain-of-Verification](https://aclanthology.org/2024.findings-acl.212/). Report the evidence and conclusions. A review request authorizes assessment. Apply changes only when the task also asks for them.
