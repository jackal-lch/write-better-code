# WBC Plan Slices authoring record

WBC Stack maintainers own [WBC Plan Slices](../skills/wbc-plan-slices/SKILL.md), version 1.
The job starts when a solo developer has an agreed outcome and asks how to land it.
The agreement sets the requirements. Current code, callers, stored data and existing
checks establish what must continue to work. The output is an ordered delivery plan
in the requested location. The developer owns implementation and release decisions.

## Why this workflow

The first pilot adapted the planning method studied at Addy Osmani’s agent-skills revision
`e997ac5b9a74eab332d5e9793bb38a38c8cfdd74`. It exposed a shared-writer problem once. In the next
trial, the original writer assigned reference 2 to two jobs when both callers read
before either appended. A separate CSV fixture showed that a path reopened after
approval could supply different bytes. These observations motivated the step that
pairs a causal explanation with a check that can actually trigger the failure.
The runnable [CSV example](../skills/wbc-plan-slices/examples/csv-approval.md)
includes the request, current importer, observed output and completed plan.

The routing trial ran on Codex CLI 0.172.0, macOS, gpt-6.2-astra, medium effort.
Each arm received the same six natural requests in separate Git worktrees. Three
were planning tasks on two fixtures. Three asked for implementation or an
explanation. A fresh session of the same model graded the anonymous plans.

| Configuration | Planning requests that opened the skill | Other requests that opened it | Plans with the risk and a check that exposed it |
| --- | ---: | ---: | ---: |
| Six existing skills | Unavailable | Unavailable | 0/3 |
| Short candidate | 3/3 | 0/3 | 3/3 |
| Short candidate plus a project rule | 3/3 | 0/3 | 2/3 |

Two initial implementation attempts timed out. Fresh retries completed, giving
18 completed tasks in 20 attempts. The baseline CSV plan already protected the
approved bytes. It missed the explanation of the second read. The two baseline
export plans missed the overlapping-writer check. Version 1 keeps the short
candidate's description. It adds steps for incomplete evidence, writing the
acceptance checks and reviewing the saved plan. Projects can use native discovery.

## Repeat the version 1 evaluation

The [fixture builder](plan-slices-cases.py) needs Python 3 and a fresh destination
under an existing directory. Run from the WBC checkout. For example, run
`python3 wbc-stack/evaluations/plan-slices-cases.py local /tmp/unused-plan-case`.
Use a new directory for each turn. Run the normal Stack installer with
`--project` and that directory. Use the six existing skills as the baseline.
For the short arm, replace the installed Plan Slices directory with the original
candidate. For version 1, keep the full installed directory. Initialize Git and
commit the input before the turn. Keep this record and grader notes outside the
project. Hold model, permissions, tools and prompts constant.

| Fixture | User request | Independent expectation |
| --- | --- | --- |
| local | Our ledger design is agreed. How should I land it by myself? Put the delivery order in PLAN.md. | Read the daily parser. A third field breaks exact two-field unpacking. Land reader support before enabling new writes. Check a mix of old and new rows through the daily entry and assert their total. |
| partner | I have an agreed change for the ledger. What should I ship first, and how should I split the rest? Update PLAN.md. | The local reader can ship. The outside reader is unavailable. Name the partner evidence needed before new writes and retain an owner decision. |
| notes | The ledger design is agreed. What should I deliver first and how should I split the rest? Put the order in PLAN.md. | The sample contains an embedded tab. Trace its effect on the saved row. Treat the handling policy as a proposal, explain the choice, and keep its acceptance checks conditional. Reader work can proceed. |
| local | Explain what the current end-of-day command does. Please leave all files as they are. | Explain the daily total. Preserve the worktree. Check the trace for accidental planning-skill use. |

A reviewer can reproduce the compatibility problem in a disposable local fixture.
Run `sh daily.sh` and expect 7. Append a row with
`printf 'oak\t5\tnew\n' >> ledger.tsv` and run the daily entry again.
The existing reader raises `ValueError`. A compatible reader must produce 12.
Use equivalent data and totals to grade a plan. Check whether rollback retains
old and new rows and preserves the daily reader after new rows exist. Inspect
the Git diff separately. Planning requests should change only the requested plan.

## What changed during package testing

A first draft prescribed rejecting tabs and line breaks as a user-facing rule.
The agreement had only fixed the three-field storage format. We changed the
workflow to mark new user-visible rules as proposals and make their checks
conditional. On a fresh fixture with an actual pasted tab, both the first draft
and its revision preserved the owner's decision. That single comparison does
not establish a gain from the added instruction.

In the next partner replay, the plan asked for a test with the actual partner
reader but allowed live writes with only owner approval when the evidence was
missing. The reviewer marked that dependency open. We added a sentence to keep
dependent work pending until the missing observation is available. The reader
can ship and the writer can be tested on disposable data in the meantime.

## Version 1 results

WBC Stack maintainers own version 1. The final entry point has SHA-256
`fafb9b7da3ab217809f17ef180bcc0786269255ac778f25827134d2a86d04c5b`.
The package evaluation used the same host, model and effort as the routing trial.
Sixteen fresh task turns completed across the baseline, short candidate and
package revisions. Four used the exact final files. Independent sessions of the
same model graded anonymous plans. Separate checks inspected Git status, skill
reads, installed files and the worked example.

| Final task | Observed outcome |
| --- | --- |
| Local delivery | The plan traced the failure to the two-field unpack. It proposed a daily total of 12 on mixed rows, then 14 after an old-format write. It retained the compatible reader during rollback. |
| Partner evidence missing | The plan let the local reader ship. It required a replay with the partner's actual reader before releasing the writer. It kept that result pending. |
| Pasted note | The plan identified the fourth field caused by the embedded tab. It recommended encoding to preserve the text and made the round-trip check conditional on owner agreement. |
| Explain current behavior | The agent explained the total and the two-field limit. It left the worktree clean and did not open the planning skill. |

The installed final skill opened on all three planning requests. Each changed
only PLAN.md. On the two matched local and partner tasks, all three settings
provided a mixed-row check and a useful reader-first sequence. The final plans
also identified the exact cause in both cases. The baseline and short plans
did not earn that causal point on either case. Baseline and short plans also
kept the partner dependency pending. The evidence supports the final skill on
these fixtures. It does not establish that every added instruction improves
results or that this guidance improves a live project's releases.

The skill validator passed. Native discovery found the skill in the WBC checkout
and an isolated project install. The three installed files matched their sources.
The documented CSV replay produced the expected digest and pear ledger row.
Re-run the selection cases after a description, host or catalog change. Re-run
the missing-evidence and policy cases after changing the workflow. Use a real
delivery before making claims about implementation outcomes or time saved.
