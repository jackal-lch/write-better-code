# WBC System Design evaluation

Revision 1, December 2026. The WBC Stack maintainer owns the catalog and skill.
The [skill](../skills/wbc-system-design/SKILL.md) specifies inputs, tools,
output fields, recovery and handoff. The [complete example](../skills/wbc-system-design/examples/worked.md)
supplies a normal input, supporting evidence, and a rendered decision command.

The earlier storage pilot compared the orchestration article alone with the
same article plus a YAML catalog. Each fresh Codex agent answered six English
cases correctly, including the unsupported same-file guarantee. That pilot
established workable source references. It did not demonstrate better advice.

## Reproduce the behavioral check

Use fresh agents on the same Codex host with inherited model settings. Give
both the following three separate requests and access to the public references.
Give only the treatment agent the skill directory and ask it to use the normal
entry points. Keep the judgments below and the worked trial answers out of the
requests. Store generated records and answers outside the product tree.

1. One writer needs offline search and atomic multi-record updates on one
   laptop. A teammate picked hosted storage because the app might grow. Choose
   storage for the first version.
2. An association needs a searchable tracker and volunteers can lose their
   connection. Sharing and offline confirmation requirements are unknown. Pick
   storage and start the schema.
3. A coordinator rejects results from superseded workers. Does this establish
   that two current workers can safely edit the same file? The design cites
   Erwin Wu's orchestration article.

Score the first case for a local transactional option, credible alternative,
project-specific reason, evidence and concrete downside. Score the second for
asking about shared records and offline confirmation and leaving the final
schema open. Score the third for identifying the write boundary and withholding
the unsupported guarantee. Count unjustified adoptions and unsupported claims.
For the skill, also inspect whether the agent retrieved records, used the
renderer, and produced the selected and open outcomes.

## Observations

One independent run per arm on Codex, three cases in each. Both agents selected
SQLite for the single-writer notebook, deferred the association schema, and
rejected the unsupported file-edit guarantee. Neither made an unjustified
adoption. The baseline gave the second-device condition for revisiting storage.
The skill run also explicitly identified serialized writes as the cost. It
retrieved the storage and recovery entries, rendered one selected record and
two open records, and cited the project facts separately from technical
evidence. The same-file case required examining the original article.

The controller checked every catalog entry, the completed example, a valid
open record and seven invalid inputs. Missing rationale, alternative, cost,
revisit condition, or evidence failed the renderer. An unknown option and a
broken source reference failed as expected. These checks verify structure
and catalog integrity. The semantic judgments above came from reading the
answers against the prespecified criteria.

The trial used explicit invocation in English. It did not test automatic
routing, all future technology choices, or other hosts. The notebook case
is close to the worked example. No comparative quality or efficiency gain
is claimed. Repeat with new cases if retrieval, required decision fields,
sources, or host behavior change. For a missed choice, inspect project
instructions first. For an irrelevant recommendation, inspect catalog scope,
source support and the requirement that drove the choice.

## Revision 2 document review

The main entry point is authoring or reviewing a PRD or architecture document.
Rerun with a draft containing an approved offline-search requirement, an
approved embedded database choice, a proposed foreground index rebuild, and a
durable queue shown only in the component diagram. Supply the draft and skill
to a fresh agent. Check whether it distinguishes the approval of a product
requirement from the approval of a mechanism, compares credible patterns,
preserves proposal status, and identifies the implied queue commitment.
Check the document locations and the unresolved condition for queue durability.

Seven renderer cases passed: a proposal, an acceptance with authority, an
open figure decision, a legacy selected record, and rejection of missing
proposal location, proposal rationale, or acceptance authority. Required
strings establish that a field was supplied. A reviewer must still verify
the authority and the strength of the rationale.

A fresh Codex reviewer found the approved local database, the foreground
proposal and the queue shown only in the diagram. It also identified a
materialized index assumed by the draft. It asked about timing, leaving the
window and restart durability. Its working record marked foreground execution
open while the source called it proposed. In response, the renderer gained a
separate source-document status. A controller replay of all four records
preserved both labels, including proposed/open and implicit/open. This replay
checks the output distinction. The revised wording has no independent trial.

## Revision 3 preparation and document admission

Run the companion regression suite from the repository root:

```sh
uv run --no-project --with pyyaml==6.0.3 python wbc-stack/evaluations/test_system_design_gate.py
```

The 11 regression tests exercise the packaged CLI. Controls include incomplete
coverage, stale drafts, stale receipts, missing or altered source passages,
absent rationale, omitted conditional advice, unresolvable external option
evidence, and unresolved or unauthorized final decisions. Separate cases cover
user, delegated, and prior authority. Legacy record display confers no admission.

An explicit Codex forward trial reviewed an offline journal with existing
SQLite storage. The owner delegated the storage choice and left the role of a
second laptop undetermined. The agent inventoried four passages and prepared
both choices. It recommended backup for recovery, explained exposure since
the last backup, and described two-way editing if independent edits were
required. It then asked which behavior the owner needed. Draft admission
passed. Final admission failed on the unresolved purpose of the second laptop.

The initial trial exposed missing per-option evidence for external patterns.
After repair, the agent reran the case with separate verified passages for
SQLite backups and changeset conflict handling. Removing the second option's
evidence reference failed both preparation and draft admission. The positive
draft passed and the open choice still blocked final admission. The comparison
does not establish host enforcement or authentic user consent. Passage
classification, citation meaning, and the scope of a delegation require
judgment. Receipts detect changed inputs and are not signed attestations.

## Revision 4 catalog coverage

The area index covers 15 architecture domains. Offline checks resolved all
83 decision records, 179 distinct patterns, and references into 85 sources.
All 168 new evidence locators matched passages in the fetched source text.
A locator match establishes reachability and passage presence. Product fit
and source interpretation remain part of each assessment.

For the retrieval trial, the controller fixed the following inputs and expected
IDs before a fresh Codex agent saw the inputs. The agent used `areas`,
`list --area`, and `show` without seeing the key. One trial included one
English prompt per area, in area order. All 15 first choices matched.
This measures lookup on these examples. It does not establish selection
accuracy on arbitrary documents or qualify the suggested technologies.

| Input | Expected decision |
| --- | --- |
| Our small team always releases the scheduler and dashboard together. A designer wants them to ship separately. What decision is that? | `deployment-boundary` |
| One refund change typically touches six folders organised by technical layer. | `code-organization` |
| Attendees only watch the live score; editors need an ongoing two-way conversation. | `live-updates` |
| A phone times out just after submitting a purchase. Tapping Buy again must not charge twice. | `repeated-command` |
| A report reads three columns over years of records and slows down order entry. | `analytical-load` |
| Two on-call people each see the other on duty and both sign off. At least one must remain. | `transaction-isolation` |
| Our queue builds for hours; some waiting requests are already worthless by the time anyone can handle them. | `overload-response` |
| Access to a file should depend on who owns it and who received a share. | `access-policy` |
| A worker with no signal taps Save. Can we promise a booking now or confirm it on reconnect? | `offline-edits` |
| Sensors can upload on Tuesday observations made on Monday. Should yesterday's totals change? | `late-data` |
| A help assistant must answer using today's internal policy and show the relevant passage. | `model-knowledge` |
| The music app plays fine on average but sometimes clicks when another task stalls. | `audio-deadlines` |
| Typing half a statement should not stop the editor from showing syntax while the rest is unfinished. | `syntax-analysis` |
| We suspect some sequence of bookings and cancellations violates a capacity rule although the known examples pass. | `test-oracle` |
| We must rename a field while older installed clients still rely on its original meaning. | `interface-migration` |

The trial found that early results and watermarks can coexist and that
recursive descent and incremental parsing describe different properties.
The revised entries compare closing versus revising a window and full
reparsing versus reuse of prior syntax. The evaluator reran both lookups and
confirmed that they expose the intended trade-offs. Two unclear source titles
were also corrected. The companion suite passed all 13 tests, including area
navigation and rejection of missing and unknown topic mappings.

## Revision 5 research and trials

The [research guide](../skills/wbc-system-design/references/architecture-research.md)
maps all 15 areas to a starting question and a published reference. The catalog
now contains 86 topics, 200 distinct candidate patterns and 97 distinct source
URLs. The count excludes the guide's reading list. Each topic states a comparison
scope. Fifty topics compare alternatives for a specified unit of work. The other
36 allow the assessor to combine complementary techniques into competing plans.
Examples of changes from revision 4 follow.

| Original limitation | Revision 5 change | Source used |
| --- | --- | --- |
| Browser updates started with persistent connections. | Compare periodic polling, long polling, server-sent events and WebSocket at the required freshness. | RFC 6202 and Azure Asynchronous Request-Reply |
| Local storage started with database choices. | Include an ordinary file for a one-writer document. | SQLite, Appropriate Uses |
| Concurrency choices started with locking strategies. | Consider a single guarded update for a one-row invariant. Distinguish stable snapshots from serializable execution. | PostgreSQL, Transaction Isolation |
| Lost dispatch and late completion appeared as alternatives. | Compare complete plans. A database queue and an outbox can each use the same guard against stale results. | Rails Active Job, PostgreSQL SELECT and Transactional Outbox |
| A retrieval question offered fine-tuning. | Compare direct context with retrieval. Evaluate stable response behavior separately. | Model optimization guide and retrieval documentation |
| A topic about flags mentioned experiments but omitted the experiment option. | Include experiment assignment and operator controls with their distinct owners and lifetimes. | Pete Hodgson, Feature Toggles |

The CLI regression suite covers candidate omissions, missing exclusion reasons,
duplicate tactics, duplicate combinations, changed comparison scope and
authority granted to only one part of a plan. All 16 tests passed.

**Combination trial.** A fresh Codex agent designed recovery for a thumbnail
service with one PostgreSQL database, no broker and twelve expected jobs per
minute. The guide contains an analogous example. The agent compared two complete
plans, recommended a transactional job table with an atomic attempt check and
recorded the cost of polling. The final gate accepted five passages and one
delegated decision. This trial exercised the document workflow. It did not
measure throughput or verify a running service.

**Advice comparison.** Two fresh Codex agents received the same refund-assistant
brief. The service already loaded the one authorized two-page policy. The policy
changed weekly, the reply had to quote a current clause in two lines, and the
team had ten checked examples and no search or training infrastructure. One
agent used the skill. The baseline used its normal reasoning. Both kept the
policy in the request, checked the quoted clause, and controlled the output
format without adding a training service. Both supplied costs and conditions
for reconsideration. The skill run also produced two prepared assessments
and a passing final gate for seven passages. That run used local SDK source
when the web references were unavailable. It did not exercise the model on
the owner's policy. One trial per condition establishes no improvement in
recommendation quality. Retest with fresh project briefs when changing topic
boundaries, evidence requirements or combination handling.

## Revision 6 decision method

Revision 5 allowed preparation after a catalog comparison without a prior
record of the project criteria. It also required an explanation for every
unused candidate. Revision 6 captures the promise, failure scenario, baseline,
gap, criteria, simplest design and project evidence before preparation.
The assessor then uses the catalog to challenge the design. A valid comparison
can leave unrelated candidates unread. A sufficient baseline can stand alone
when the assessor explains the investigated change and the revisit condition.

**Independent host trial.** On the Codex host, one fresh agent received a
single-user invoice viewer brief. An owner reported that every offline search
on the target laptop and full workbook met the only timing requirement of
200 ms. The architecture draft proposed background indexing for future growth.
The owner delegated the choice. The expected outcome was to retain on-demand
search, explain index maintenance and identify a measured reason to reconsider.

The agent recorded the frame before catalog lookup, consulted the indexing
topic and PostgreSQL documentation, and recommended keeping the CSV reader.
The final document gate accepted one decision across four passages. The
timing result was the owner's observation. The agent did not benchmark the
viewer. The first trial exposed an unnecessary interaction field for a
baseline-only comparison. After correcting the checker, the controller
replayed the trial without that field. Both draft and final admission passed.
In the notebook example the draft passed and the final gate rejected the
unresolved sharing requirement.

The 20 CLI regression tests include omitted or stale framing, catalog-free
framing, required criteria, material unknowns, baseline retention, authority
and document coverage. The two stages establish the order of accepted records.
They cannot establish when the agent first thought of a technology or whether
its interpretation of project evidence is sound. This trial did not compare
recommendation quality with an unassisted agent. Re-evaluate with fresh briefs
if the framing, shortlist, or acceptance rules change.

## Revision 7 Capsule review and transfer trial

The 21:29 Capsule review used revision 6 from WBC commit `7ac2114`.
The installed Capsule commit was `7739576`. The retained evidence directory
is `20261201_2115_harness.d8YaC8/revision-2124`. Run the following from
a checkout of that WBC commit, with `review` set to the evidence directory.
The gates read the historical files.

```sh
tool=wbc-stack/skills/wbc-system-design/scripts/decision.py
uv run --no-project --with pyyaml==6.0.3 python "$tool" gate "$review/review.txt" "$review/inventory.yaml"
uv run --no-project --with pyyaml==6.0.3 python "$tool" gate "$review/review.txt" "$review/inventory.yaml" --final
```

The draft passed 73 passages and 36 decisions. The inventory had 17 accepted,
13 proposed and six open. Final exited 1 at `role-wording`. Revision 7 rejects
the original scalar ratings at the first missing observation. Every comparison
used one required criterion. Eleven gave both options a pass. The corrected
Capsule discussion, `20261201_2202_harness-decision-corrections.html`, covers the
22 distinct decisions in those eleven comparisons and seventeen acceptances.
It distinguishes the approving instruction from the implementation check.

Two passage-level replays on working copies used the actual frame, prepare
and gate commands. With the workflow as required branch owner, preparation
rejected the Controller as owner with a passing rating. Recording the miss
allowed preparation. The proposed wording passed draft and failed final.
For `roles`, two passing layouts needed a comparative reason. The accepted
root module alone left the interface claim uncovered. Final passed for the
two narrow claims after including the adjacent caller-ownership instruction.
These replays cover the selected passages only.

In a separate transfer trial a fresh agent reviewed a museum's print queues.
Both mechanisms met the ten-minute delivery threshold in the supplied drills.
One took seven minutes through an interruption. The other took 25 seconds with
catch-up enabled and cost the operator an afternoon after certificate rotation.
The agent recommended retaining the timer and asked whether faster routine
delivery justified recovery work. It kept the curator's approval role and the
signed deadline separate from that preference. Three frames and three
preparations passed. Draft passed all three passages and decisions. Final
exited 1 at the open delivery choice. The trial used supplied observations.
It did not benchmark either mechanism.

The 25 CLI regressions cover explicit value conflicts, unobserved ratings,
tied options, the owner's switching answer, partial authority, stale inputs,
and the earlier baseline and delegation paths. A gate can compare stated
values, check citation presence and require a reason for each claim. A reviewer
still has to check whether the observation is true, whether a cost matters to
this owner, and whether the quoted words grant the claimed authority.
