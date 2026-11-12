> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Native requalification: historical evidence

Date: 2026-11-11

Recorded result: The bounded Codex controls needed for the short matched pilot
passed. Core design was on hold at that trial stage. This is historical evidence,
not the current work status or a product release qualification.

The [fixed pilot](FIXED-PILOT.md) later stopped on a reviewer timeout. The subsequent
[fixed retry](FIXED-PILOT-RETRY.md) completed eight comparisons. The current
[method decision](METHOD-DECISION.md) is finalized, and the initial
[core boundaries](CORE-BOUNDARIES.md) are documented. Runtime implementation and
product qualification remain pending.

## Why this run exists

The [first native qualification](NATIVE-QUALIFICATION.md) stopped after a forced
host-death test left a hook alive and no complete usage receipt. Its failure and
unknown cost remain in the record. The user then instructed work to proceed.
This separate run corrects the evaluation controls before the matched trial.
It does not reset the earlier unknown total to zero.

Artifacts remain outside the product repositories:

`/Users/jackal-work/Developer/.wbc-evaluations/native-requalification-20261111`

No WBG or WBR runtime files were changed. The isolated home uses normal native
hook trust. Auth remains a reference to the existing same-host login; credentials
are not prompt inputs or copied evidence.

## Controls verified

Ten local controls passed. They cover nested usage extraction, unknown and invalid
usage rejection, cache-inclusive counting, exact allowance boundaries, admission
of the next reserved call, multiple receipts, command timeout, cancellation, and
ordinary command completion. These are evaluation-runner tests, not semantic
accuracy tests.

The native Codex TUI received Ctrl-C while its Stop hook waited. Codex emitted an
Interrupt event for the same turn. The waiter exited without its wait deadline
expiring. It did not write a late Stop result. A completed PostModelRequest receipt
retained 18,816 tokens. This tests interruption after a completed model request.
Interruption during an in-flight request can still leave unknown usage.

A separate local dummy-host test checked the guard for forced host death. Its hook
exited 0.073 seconds after the host exited and returned no verdict. This used no
model. It is not a repeat of the earlier native SIGKILL test. Native graceful
interruption and the local parent-death guard must remain separate claims.

Native guidance sessions also passed:

| Session | Verified delivery | Incremental reported tokens |
| --- | --- | --- |
| Go startup | All 30 rule IDs; first and last requirements summarized | 15,342 |
| Go resume | SessionStart source `resume`; all 30 rule IDs again | 20,962 |
| Rust startup | All 21 rule IDs; first and last requirements summarized | 15,161 |

No source files changed in these read-only guidance tasks. Receipt and summaries
establish access to the supplied rules. They do not prove rule compliance during
implementation. Compaction remains unqualified. The short pilot must not claim
that it tested compaction or general long-session recovery.

## Usage reconciliation

PreModelRequest and PostModelRequest records matched for the four native tasks.
Completed fresh-session hook counters matched `codex exec` JSON usage. The resume
control exposed cumulative session counters: its raw 36,304-token result includes
the earlier 15,342-token task. Subtracting the reconciled earlier counters gives
20,962 new tokens. The raw records and the original failed comparison are retained.
No repeat model call was needed to correct this accounting assumption.

The complete incremental total for this requalification is 70,281 reported tokens.
Cached input is inside input totals. This total excludes the earlier campaign,
whose interrupted cost remains unknown. It is not a monetary-cost estimate.

## Scope limits

These results qualify local normal trust, basic event delivery, this graceful
interruption, complete small-pack receipt, and one resume path on Codex 0.167.1.
They do not qualify a WBC installer, core, all host integrations, every policy/input
race, all process trees, semantic accuracy, or quality gains.

The trial's usage and cleanup hooks use the documented native events. See the
[official OpenAI hook documentation](https://learn.chatgpt.com/docs/hooks).
The installed build warned that several events ignore `additionalContextLimit`.
The configuration was narrowed to set that field only on SessionStart and
PostToolUse. These adjustments happened before the paid controls and pilot.

The two prepared task oracles were calibrated again after seed formatting. Each
language accepted a reference and rejected the incomplete seed and one known
mutant. This is six local expected outcomes, not model quality evidence.

The frozen four-arm pilot followed these controls. Keep its costs, failures, and
quality results separate from these activation and runner controls.
