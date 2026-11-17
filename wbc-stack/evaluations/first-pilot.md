# First correction pilot

Date: 2026-11-17

Status: Controller-led, read-only application of the skill to retained WBC
research evidence. This is not an independent agent trial, a new model call, or
proof that the skill improves results. WBC was not changed by this pilot.

## Request and scope

Assess recurring mistakes in the completed WBC study before recommending another
constraint. Use actual incident records. Do not count researcher-authored faults
or repeated mentions of the same source as separate real incidents.

The scope is the retained study, not all WBC development or other personal repos.
Current product decisions take precedence over old trial plans and permissions.

## Results

| Candidate | Evidence | Classification | Action and verification limit |
| --- | --- | --- | --- |
| Missing reviewer completion and usage | The enhanced Rust follow-up timed out at 240 seconds; the later q08 review timed out at 600 seconds. Each retained a start without a usable completion receipt. | Two real occurrences of a symptom. A shared underlying cause is unresolved. | Do not invent a provider, network, or model root cause. Existing cleanup and unknown-usage behavior remain distinct from cause diagnosis. No new architectural constraint is justified by these records. |
| Candidate node-label cleanup leak | The first full-source review omitted it; an identical repeat found it. The first model repair retained it; a later repair addressed the supported finding. | Repeated observations of one candidate defect, not independent recurring project incidents. | Keep the native regression evidence. Do not infer a universal repeat-review requirement or a new rule from this case. |
| Host advisory classified as tool use | The transport controls reproduced the parser issue. Commit `fd96340` fixed exact-advisory handling and failure diagnostics; `9a4633a` removed the now-obsolete experiment filter. | Already addressed. Synthetic controls are verification, not evidence of repeated production incidents. | Reuse the current parser and its tests. Do not recreate the workaround or add another warning to agent instructions. |

No new recurring cause requiring a product change was established in this scope.
That is a valid assessment outcome. A future implementation pilot should use two
independent incidents with a supported common cause in the chosen project.

## Source records

The local study documents are retained under
`/Users/jackal-work/Developer/research/video-study-2026-11-16/`:

- `test-quality-followup-20261117.md`: the first timed-out Rust review and its limits.
- `blind-review-assessment-20261117.md`: the later q08 timeout and missing source in the focused Go packet.

The WBC repository is `/Users/jackal-work/Developer/write-better-code`:

- `docs/DEVELOPMENT-PLAN.md`: closed assessment and current product decision.
- `docs/archive/MAINTENANCE-HISTORY.md`: transport, repair, repeat-review, and verification checkpoints.
- `wbc/reviewer.py`: current advisory recognition and separate failure diagnostics.
- `tests/test_review_receipts.py`: exact-advisory and adverse-event controls.

These are local evidence locations, not dependencies that the skill needs in
other projects. This pilot inspected retained evidence; it did not rerun those
historical model calls or claim their test results as fresh executions.

## What this validates

The written method can describe no-change, unresolved-cause, and already-addressed
outcomes without expanding the task. It keeps synthetic tests separate from real
incident frequency. This controller-led exercise does not establish how reliably
another agent will follow the skill or whether it outperforms ordinary guidance.
