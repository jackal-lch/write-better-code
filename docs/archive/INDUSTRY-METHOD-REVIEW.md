> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Reference implementation and outcome review

Date: 2026-11-11

Status: Research update. No operating method or core implementation is approved.
This challenges the recommendation in the [method assessment](HARNESS-METHOD-ASSESSMENT.md).

The [current guidance and guardrail review](MODERN-HARNESS-LESSONS.md) adds pinned
upstream pstack, Ponytail, Karpathy-inspired guidelines, Matt Pocock Skills, and
Probity. It adds a guidance-only comparison and keeps upstream and port behavior
separate.

## Result

Do not finalize a single timing rule for every type of check. Working reference
implementations separate cheap edit diagnostics, broader tests, review procedures,
and final handoff checks. Their usefulness and costs differ.

The earlier completion-checkpoint recommendation remains a candidate. It did not
have enough evidence to exclude early deterministic feedback. It also did not
establish that paid semantic review on every changed turn is worth its cost.

The most useful revised candidate is early, concise deterministic feedback plus
bounded semantic review at a coherent checkpoint. This is not a new feature set.
It changes when the existing checks run and what feedback the agent receives.
Compare it against simpler alternatives before selecting it.

## Evidence standard

Separate implementation evidence from outcome evidence. Source code can show what
a mechanism does. A project's use or popularity cannot prove that it improves
code quality. A passing upstream test cannot prove a net benefit for a real agent.

This review inspected primary documentation, pinned source, and published author
evaluation reports. It did not rerun these projects' paid benchmarks or install
their workflows. Their results remain attributed to their tasks, models, and rigs.

Additional source snapshots and SHA-256 receipts are retained outside the repository:
`/Users/jackal-work/Developer/.wbc-evaluations/industry-methods-20261111`.
Earlier pstack, gstack, and Probity snapshots remain under
`/Users/jackal-work/Developer/.wbc-evaluations/mechanisms-20261111`.

## Aider: diagnostics inside the editing loop

At commit `5dc9490bb35f9729ef2c95d00a19ccd30c26339c`,
[`base_coder.py`](https://github.com/Aider-AI/aider/blob/5dc9490bb35f9729ef2c95d00a19ccd30c26339c/aider/coders/base_coder.py)
applies an edit batch, then lints edited files. Automatic lint defaults to enabled;
automatic tests default to disabled. Errors can become the next repair message,
subject to the interaction's confirmation behavior. The reflection cap is three.

[`linter.py`](https://github.com/Aider-AI/aider/blob/5dc9490bb35f9729ef2c95d00a19ccd30c26339c/aider/linter.py)
adds nearby code context to diagnostics. The
[`/test` path](https://github.com/Aider-AI/aider/blob/5dc9490bb35f9729ef2c95d00a19ccd30c26339c/aider/commands.py)
automatically shares command output on a nonzero exit rather than dumping every
successful run into chat.

This supports testing cheap local feedback separately from full tests or semantic
review. It does not prove Aider's defaults are optimal for WBC or that WBC can own
another host's edit tools. Retain complete execution evidence even if the model
sees only a concise result. A semantic reviewer may need passing evidence too.

## SWE-agent: feedback shape matters; historical gates are not current defaults

The [2024 paper](https://arxiv.org/html/2405.15793v3), Table 3, reports 15% resolution
for its edit action without linting and 18% with linting on SWE-bench Lite. It also
reports lower results for full-file viewing than its selected 100-line window.
These are historical model/interface ablations, not current WBC measurements.

The current inspected
[`str_replace_editor`](https://github.com/SWE-agent/SWE-agent/blob/3ea751c087f32b16e039a2233dd6eefecef325d5/tools/edit_anthropic/bin/str_replace_editor)
at commit `3ea751c087f32b16e039a2233dd6eefecef325d5` differs from the paper's
lint-and-revert editor. Its optional linting defaults off at the registry lookup.
When enabled on replacement, it compares pre/post errors and can return a warning
while retaining the edit. The inspected default configuration does not set that
lint flag. Do not describe historical rollback as the current default.

Its
[`submit` tool](https://github.com/SWE-agent/SWE-agent/blob/3ea751c087f32b16e039a2233dd6eefecef325d5/tools/review_on_submit_m/bin/submit)
can return configured review reminders before submission. That is a bounded
instruction step, not proof that tests ran or an independent semantic reviewer
approved the code.

The transferable lesson is to test error recovery and observation format, not
merely trigger frequency. Early advisory diagnostics may help without rejecting
temporary cross-file breakage. WBC must keep current source coordinates and evidence
limits; concise context cannot silently remove a required semantic obligation.

## gstack: procedure execution, defect detection, and cost are separate outcomes

The inspected evaluation repository is pinned at
`cefc1c03ac93300ec0ef355221f2661921688e01`.

The authors' [full-review report](https://github.com/garrytan/gstack-evals/blob/cefc1c03ac93300ec0ef355221f2661921688e01/wiki/board/2026-11-04-geva-281-r2-after-pin-results-home-field.md)
reports known blocking-bug recall of 26.2% versus 3.6%, at 8.9 times the cost per
session. In 42 of 66 review sessions, the required readers ran only after a hook
blocked completion. The authors flag home-field bias: 41 of 42 bugs originated in
gstack-family reviews. The treatment bundles procedure and hook, so it cannot
identify the hook's independent benefit. It does not establish autonomous repair.

Their [investigate report](https://github.com/garrytan/gstack-evals/blob/cefc1c03ac93300ec0ef355221f2661921688e01/wiki/board/2026-11-07-geva-380-r3c-results.md)
reports 47.2% versus 50.0% task success, with a 95% difference interval of -5.8 to
+11.4 points. Procedure exposure was 99.4%, but no improvement was detected.
Cost per successful task rose about 43%. The report says raw transcripts are not
public and another crew had not reproduced it.

These reports justify neither blanket rejection nor blanket adoption of hooks or
review procedures. Measure whether the method runs, whether it finds real problems,
whether repairs succeed, and the cost of the complete episode. Do not count
procedure compliance as code-quality improvement. Expensive review can help and
still be a poor default for routine changes.

## pstack and Probity: useful references with narrower evidence

The inspected
[pstack-claude verification skill](https://github.com/michael-denyer/pstack-claude/blob/bc09365fe61c725c486ba95157fc4048bf8a0b99/plugins/pstack/skills/create-verification-skill/SKILL.md)
defines how to drive a real behavior, identify the intended instance, capture
evidence, and clean up. WBC can accept a project's existing probes without becoming
their author, launcher, or application QA platform. The inspected material does
not supply a controlled quality/cost gain for WBC.

The earlier direct
[Probity rule trial](MECHANISM-EVALUATION.md#upstream-command-history-rule)
established that command occurrence does not prove execution success. Its AI TDD
validator was not live-calibrated. Do not infer that intercepting a tool makes a
model verdict reliable or economical.

## Changes to the assessment

| Earlier assumption or emphasis | Revised position |
| --- | --- |
| Run checking mainly at completion | Separate fast diagnostics from broad verification and semantic review |
| End-of-turn review is the best minimal default | It is an unproven candidate, especially for paid semantic work |
| A hook solves agent noncompliance | It improves invocation opportunity; output quality and repair still need measurement |
| Long review procedures are necessarily wasteful | Some improve defect detection; assess the added cost and task fit |
| A small diagnostic message is enough | Include the evidence and local context needed for a correct next action |
| Reviewer token usage describes harness cost | Count coding-agent rereads, repair/rebuttal work, retries, stale calls, and reviewer usage |

Do not infer safe semantic skipping from a green lint run. If a required rule has
not received adequate review, it remains unverified. Shorter transport must preserve
the required evidence; smaller payload bytes do not establish smaller billed usage.

## Method comparison needed before choosing a default

Compare these treatments on fixed tasks, models, rules, tools, and independent
acceptance checks:

- Ordinary host agent without WBC: establishes what the agent already does.
- Guidance and deterministic feedback: isolates the benefit of inexpensive checks.
- The same feedback plus checkpoint semantic review: measures the added reviewer.
- The same feedback plus background semantic review: isolates semantic cadence.

Keep the checker set, reviewer prompt, source scope, and feedback format equal
when comparing cadence. Otherwise a difference cannot be attributed to timing.
Test concise evidence-oriented feedback as a separate comparison rather than
silently changing it in one timing arm.

Count independently verified task results, confirmed defects repaired, misses,
false positives, redundant corrections, stale results, and actual model receipt.
Measure total input/output usage and user-visible wait across the whole episode.
Treat missing usage and unfinished runs explicitly. Report each host separately.

Use small-task and multi-file cases, legitimate temporary breakage, and failures
the ordinary agent already repairs without WBC. Include at least one runtime
behavior that normal linting cannot decide. A useful method must add value over
the agent's existing loop, not merely demonstrate that a reviewer can find a seed.

No new core design follows from these references alone. The selected method must
earn its added steps and cost under WBC's existing scope.
