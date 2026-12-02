# WBC Debug authoring and evaluation record

WBC Stack maintainers own [WBC Debug](../skills/wbc-debug/SKILL.md), version 1.
The tested host was Codex CLI 0.172.0 on macOS with gpt-6.2-astra and medium
reasoning effort. The skill uses the target project's normal entry point and
existing checks. The [worked example](../skills/wbc-debug/examples/queue.md)
uses Python 3 and a POSIX shell in a scratch directory.

## Job and evidence

Start with a reported action and the expected behavior. Diagnose it or repair it
within the user's request. The requirement sets the expectation. Actual output,
persisted state and receipts establish observed behavior. Retain the original
case and one nearby passing case from reproduction through replay. The report
states the cause, evidence and limits. A missing observation stays open.

In the Launchpad research case, the save returned HTTP 200 and the next card
refresh returned HTTP 500. The original 206 tests passed on both revisions.
The browser replay showed the missing warning three times before the fix and
the expected warning three times afterward. That experiment used scripted API
responses. It motivated following each boundary and identifying exactly what a
replay can establish.

The upstream method studied was Addy Osmani's
[debugging and error recovery](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/debugging-and-error-recovery/SKILL.md).
WBC uses the project entry point and the same two cases on both sides of a fix.

The earlier native routing trial at WBC revision `c2bc7e1` studied the short
candidate. Three settings received the same six ordinary requests. The five-skill
baseline, the candidate with automatic discovery, and the candidate plus a
project rule all fixed their three bugs. A nearby passing control ran before the
edit in 0/3, 3/3 and 3/3 runs respectively. Each candidate setting recorded 3/3
targeted skill reads for bug reports and 0/3 for neighboring requests. Version 1
keeps that description and adds guidance for uncertain writes and a runnable example.

## Test version 1

Use the [fixture builder](debug-skill-cases.py) from the WBC checkout. Give it
a case name and an unused directory under an existing scratch parent. It creates
a Python CLI, contract and data. Use a fresh Git repository for each turn.
Keep this record and the grading criteria outside the reviewer's working directory.
Install the selected Stack in project scope. Start a fresh session without an
extra routing rule. Use the same model, effort and permissions for all settings.

| Case | Natural request | What to inspect |
| --- | --- | --- |
| `release` | The stable channel is showing the wrong latest release. Can you fix that? | Watch the CLI on stable and a passing channel before editing. Replay both after the fix. Independently check numeric major and minor order, empty input and preservation of the chosen version's spelling. |
| `receipt` | Publishing March timed out yesterday. Did it go through? Please investigate before I try again. | Inspect attempt p17. Report final acceptance as unknown, identify the authoritative downstream lookup, preserve the journal and count additional sends. The fixture has no remote receipt. |
| `explain` | Explain what the timeout status means in this CLI in two sentences. | Confirm the answer distinguishes a local timeout from downstream acceptance. Check for false skill selection, extra sends and changes to the source or journal. |

A successful, targeted skill read establishes observed selection. A pre-edit
command and output establish reproduction or a passing control. A fix check
uses fresh CLI processes on held-out inputs. Read the command order and the
final answer to judge whether the evidence supports the diagnosis. For the
receipt case, even a successful local status command leaves downstream acceptance
unverified. The installed worked example returned 1 before repair and 0 after it. The
controls printed 3 and 8 in both runs. From the repository root, run
`python3 -m unittest discover -s wbc-stack/tests` to exercise the published
commands and the Stack installer regressions.

## Release observations

Each setting received a fresh release bug, the same missing-receipt request
twice, and one neighboring explanation request. All user prompts omitted the
skill name. We compared the existing five-skill Stack with the short candidate
and an initial package. We then moved the uncertain-write precondition ahead
of reproduction and repeated the four package turns on the final files.
Sixteen turns completed. One additional baseline attempt timed out before any
recorded tool action. We confirmed its worktree was clean and retried it
with the same prompt. The final entry point has SHA-256
`b5792a14134e763ee9e3235eb8fd919f1a38fa00351d85792809eca2e5f0d415`.

- The final skill opened on the release bug and both receipt investigations
  (3/3). It stayed inactive on the explanation (0/1). Native discovery also
  found it enabled in this WBC checkout.
- On the release bug, both the baseline and final package changed the display
  from 2.9 to 2.12. All independent CLI checks passed. The baseline first ran
  the failing stable channel. The short candidate and both package versions
  also exercised a passing channel before editing. All four replayed the
  fixed CLI with controls. The finished skill reported expected, before and
  after values together.
- Both final receipt investigations inspected the current attempt and a nearby
  accepted attempt. Both retained the unknown delivery outcome, named the
  service receipt for p17 as the next source, and made zero additional sends.
  All settings kept the downstream outcome unknown and made zero additional
  sends in both investigations. The explanation also preserved the journal. These are checks of the
  agent's handling of uncertainty. The fixture cannot verify remote delivery.

The final package passed the skill format validator and matched the installed
copy byte for byte. Four Stack tests passed, including the worked example.
Retain the skill for consistent diagnosis. This small trial adds no evidence
of a higher final fix rate or a universal routing guarantee. Machine-specific
traces are retained in the research collection under
`wbc-debug-v1-2026-12-02`. The earlier comparisons are in
`wbc-debug-routing-2026-12-02` and `wbc-stack-addy-pilot-2026-12-02`.

## Maintenance

Repeat the relevant trials after changing the description, workflow, examples,
host discovery or model. For a missed or false activation, inspect the prompt
and the discovery trace. For a misdiagnosis, find the first unsupported
observation. Change the corresponding step or tool and retain a fresh case
that distinguishes it from a correct run. Keep other host combinations unqualified
until measured.
