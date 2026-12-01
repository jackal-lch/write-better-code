---
name: wbc-system-design
description: Use when drafting, revising, or reviewing a product requirements document (PRD), system design, or architecture document. Frame each decision from a user promise and the existing implementation. Use established patterns to challenge the simplest design and explain the trade-off.
metadata:
  version: "7"
---

# WBC System Design

Help the user decide how the product should behave and how the system should
deliver that behavior. The design document owns the decision. During ordinary
coding, follow the accepted design. Bring a decision back to the document if
implementation reveals a new constraint or a choice the document left open.
Keep the working records for review. In conversation, lead with the consequence
for the user, the trade-off and the condition that would change the advice.

## 1. Inventory the current draft

Use the same procedure for new proposals, prior choices, and delegated
decisions. Before recommending a choice or asking the user to decide, run the
document workflow. For a new design, start with a short working draft that
states the user journey and decisions under consideration. For a native
document, inspect the original and use a faithful text export that includes
the meaning of figures, tables, and examples. Record any inaccessible content
as a coverage gap. Keep the review open until it can be examined.

Run commands from the skill directory using Python 3.10+ and PyYAML 6.0.3.
Use an existing environment with that dependency or use uv as shown in the
[complete example](examples/worked.md). Keep working files outside the product
tree. The examples below use a shell function for readability.

```sh
decision() { uv run --no-project --with pyyaml==6.0.3 python scripts/decision.py "$@"; }
decision inventory "$draft" > "$work/inventory.yaml"
```

The inventory binds the review to the document bytes and lists all nonblank
passages. Review each passage. Map every decision, including choices implicit
in figures, to a decision ID. A passage with no choice needs a specific
`no_decision` explanation. Map repeated mentions to the same ID. Each ID
points to the frame and assessment files and a fresh receipt filename for each stage. See the [inventory
example](examples/document/inventory.yaml). PRDs own user-visible behavior.
Architecture documents own the mechanisms that deliver it.

## 2. Frame the problem before looking up technologies

Walk one real journey. At what point does someone rely on the outcome? Trace
one interruption, conflict or limit that could break that promise. Inspect
the current implementation, contract or operating evidence. In a new project,
use the brief to establish what exists. Record what the evidence establishes,
where the gap is, or why the current behavior already suffices.

Write the [frame](examples/document/storage-frame.yaml). Define observable
criteria before naming a preferred technology. Mark each as a requirement or
preference. Use an owner's threshold when available. For an exact assignment
such as who chooses a branch, give the criterion one `expected_value` (for
example, `workflow`). Frame budget ownership separately if it can differ. A forecast or unverified
claim belongs in the assumptions you explain, never in an invented requirement.
Describe the simplest design you would try and where it would stop working.
This may be keeping what the user already runs.

In the inventory, set `frame` to this file and `frame_receipt` to an unused
filename. Run the command before researching alternatives or making a proposal.
It verifies the project quotation and records the frame against the current
document and decision. It runs without the catalog or an assessment file.

```sh
decision frame "$draft" "$work/inventory.yaml" "$decision_id"
```

## 3. Challenge the simplest design

Use `decision areas`, `decision list --area <area>` and `decision show <topic>`
to find a pattern that could explain or challenge your initial design. Read
its source. The [research guide](references/architecture-research.md) helps
when several areas apply. Give independent promises separate decisions if
they can change independently.

Compare the simplest design with the strongest plausible alternative under
the same conditions. Include adopting no change as `keep-current` when the
baseline is sufficient or its limits are unknown. If the baseline demonstrably
meets the promise and no change has a credible benefit, you can assess
`keep-current` alone. Explain which change you investigated in `catalog_check`
and which observation would justify reopening it. Spend no time rejecting
irrelevant entries one by one.

Use the [assessment](examples/document/storage.yaml). Map `simplest_option` to
the design from the frame. For each option record its fit, cost and whether it
meets, misses or has unknown behavior for each framed criterion. Each criterion judgment needs a
`result` and an `observation`. Trace a concrete input, actor and outcome or
give a counterexample. For `unknown`, identify the missing observation.
Distinguish a predicted outcome from a measured one. For a known result on
an exact-value criterion, also record the option’s `observed_value` using
the frame’s terms. The checker compares these two values. Read the prose
and source to catch an incorrect value or an unrecorded contradiction.

Name the framed `decisive_criterion` you compared. For each viable rival
tied on it, add an entry in `tradeoffs` keyed by the rival option ID.
Give the observed `difference`, its `bearer`, the evidence key in `basis`
(`project` refers to the frame), and `why` it matters here. Both options
can clear the same threshold at different costs or margins. Identify which
observation favors the default. Set `priority` to `supported` if the
evidence supplies that priority. If the owner’s preference could change
the advice and is unknown, use `unresolved`, route to `ask` and keep
the status open. Give the default, downside and switching answer. State the
scope of a recommended option in `claims`, a map of claim IDs to concrete
statements. Give independently changeable promises separate IDs. A required failure rules out
a recommendation. A material unknown calls for a check or a conditional
recommendation and a question. Never promote an unknown to settled.

For complementary tactics, explain their `interaction`. Compare complete
plans by giving each plan a name and listing its pattern IDs under `uses`.
For an unlisted option, point `external_basis` to a specific technical evidence
entry. For an uncovered topic, use `catalog_decision: external`, describe
the gap and research it. Cite a locator, local snapshot, exact short quote
and what it supports. Keep project evidence in the frame and technical
evidence in the assessment. Quote checks establish passage presence.
Verify that each passage actually supports the claim.

If a user's preference or a missing fact changes the answer, use `route: ask`.
State your recommended default **and why**, the downside, the precise question,
and what you would recommend under the other answer. When evidence cannot
support any technology yet, use `recommended_check` in place of
`recommendation`. Recommend the smallest discriminating check and explain
why, with conditional technology advice. Keep the decision open.

```sh
decision prepare "$draft" "$work/inventory.yaml" "$decision_id"
```

Use the resulting recommendation and trade-offs in the conversation **before
the question**, including for an approval request. The command checks the
inventory and evidence, renders the assessment and writes an exclusive receipt.
A nonzero exit leaves the choice unprepared. Fix the missing prerequisite.
If the essential check cannot run, report the blocker and leave the decision
open. The legacy v1 `render` command only displays earlier records.

## 4. Route, reconcile and gate the document

For decisions covered by a delegation use `route: recommend`. If a deciding
preference falls outside that delegation, ask its owner. Apply the same preparation
and evidence checks. Do not interrupt the user for preferences already
settled within the delegation. While awaiting an answer keep `open` or
`proposed`. An answer that changes a constraint requires a revised assessment
and fresh receipts for the changed inputs. Keep the earlier records as evidence.

If the criteria or project evidence change, reframe and prepare again using
fresh receipt paths. Recheck the relevant trade-off after a catalog change.
For revision 6 records, retain the old evidence and gate outputs. On a new
working copy add the observations, comparisons, claims and scoped authority,
then issue fresh frame and preparation receipts. When reopening a revision 5 record, move its project evidence, user journey
and baseline into a frame. Add criteria and option assessments before running
both stages. Retain old records as evidence of the earlier decision.

Accept only with authority scoped to that choice. Set the inventory entry's
`authority.basis` to `user`, `delegated`, or `prior`. Set `for_option` to the
recommended option. For each prepared claim ID, explain in `authority.covers`
which words approve it or delegate that choice. Read adjacent sentences.
A test result supports observed behavior. Approval requires an owner instruction
or an adopted contract for that scope. Keep a narrower approval and split off
any additional proposed claims. Cite the approving message, delegation or adopted design
using `locator`, `snapshot`, and `quote` relative to the inventory. The user can
choose an alternative. Update the recommendation and explain the user's
priority before preparing it again. A document's assertion that it is approved
requires corroboration from the decision owner or an authoritative prior record.

Walk the resulting document again and record `coverage_review` in the
inventory. Reconcile statuses and rationale in prose, diagrams and tables.
When reviewing, report by location and preserve the original's status in
`document_status`. Changes to the document require a refreshed inventory
and both receipt stages again. Retain the reviewed document and gate result together.

```sh
decision gate "$draft" "$work/inventory.yaml"
decision gate "$draft" "$work/inventory.yaml" --final
```

The first command permits a draft with outstanding questions. Only the
second permits reporting all inventoried decisions as settled. It rejects
stale or absent preparations, outstanding questions, unaccepted items, and
missing or mismatched authority. Both commands check structural coverage.
The reviewer still has to discover all choices in a passage, verify that the
sources are authentic and relevant, and judge the recommendation. Field and
quote checks cannot prove the observations, the deciding preference, or that
the approving words cover each claim. A host
that bypasses the skill has not performed this gate.
