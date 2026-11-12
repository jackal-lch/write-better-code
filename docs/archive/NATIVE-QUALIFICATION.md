> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Native qualification result

Date: 2026-11-11

Status: Basic normal Codex activation passed. Native qualification remains
incomplete. The quality/cost pilot did not start. Core design remains on hold.

This is the historical first run. Later [requalification](NATIVE-REQUALIFICATION.md)
passed bounded normal interruption and guidance controls. The subsequent
[fixed pilot](FIXED-PILOT.md) started, then stopped on a reviewer timeout. Those
later results do not change the failure or unknown cost recorded here.

## Scope and method

This trial addresses the accepted plan's native activation and failure-handling
requirements. It does not add product features. Disposable scripts and projects
remain outside the WBC, WBG, and WBR trees at:

`/Users/jackal-work/Developer/.wbc-evaluations/native-and-pilot-20261111`

The host was Codex 0.167.1 with gpt-6.1-sol at medium effort. Scripts used the pinned
Python 3.12 interpreter. An isolated Codex home referenced the existing same-host
login. The reference link was removed after the trial. Global user configuration
and product runtime code were not changed.

The normal native review UI displayed the hook command and timeout. The hooks were
trusted through `/hooks`. Codex wrote the trust hashes. Fresh `codex exec` sessions
loaded that configuration. No command used `--dangerously-bypass-hook-trust`.
The first activation and the later qualification hook each had their own native
trust review. Saved configurations preserve the resulting hashes.

This qualifies an authored local fixture. It does not qualify a WBC installer,
resume, compaction, complete language-pack delivery, Claude Code, or Pi.

## Actual results

The basic activation session completed in 9.251 seconds. It ran one SessionStart,
one PostToolUse, and one Stop hook. The agent's reply included the startup receipt.

The six-case protocol was written before those sessions. It allowed six sessions,
120 seconds per session, at most two continuations, and 400,000 observed tokens.
It required a stop on a failed case or unknown usage. No live semantic reviewer
was used. Reviewer failures and review latency were controlled fault fixtures.

| Case | Observation | Result and limit |
| --- | --- | --- |
| Unchanged source | The agent read the source. No checkpoint checks or reviewer ran. | Passed for unchanged-source suppression. An early format check still ran on the first read; cheap-check suppression is not fully qualified. |
| Shell and multi-file edits | The agent wrote a call to a missing helper, then created the helper in a second shell call. Completion checks passed. | Passed for shell-change detection and allowing a temporary cross-file compile break. No syntax-error recovery claim. |
| Stale result | A controlled writer changed source during a simulated review. The old binding was discarded. The agent received the notice and inspected current source. Current Go checks passed. | Passed for this controlled source race and native notice delivery. No real asynchronous model cancellation claim. |
| Reviewer failure | An injected unavailable-reviewer notice reached the same agent. Its final reply reported unknown verification. | Passed for fault notice delivery. Correct source did not need blind repair. |
| Continuation limit | Two injected failure continuations ran. The agent reported incomplete verification. There was no third continuation. | Passed for this fixed limit. Not an optimal-budget claim. |
| Forced interruption | The runner sent SIGKILL to the native session process group while its Stop hook waited. The hook PID still existed at the immediate check. The event stream had no completed usage receipt. | Failed the frozen cleanup test. Ordinary Ctrl-C and cooperative cancellation were not tested. |

The hook had a fixed 75-second wait in the interruption fixture. A later process
check confirmed that its PID was gone. This is a bounded delayed exit, not immediate
cleanup. The failed result remains failed. Killing a host with SIGKILL prevents its
own cleanup code from running. This result does not establish a Codex Ctrl-C defect.
It establishes that killing only this session group did not remove all fixture
work immediately.

The stop rule fired after the sixth case. No quality/cost model calls followed.
No interrupted verification was treated as a pass.

## Cost and runner audit

| Scope | Reported total tokens | Completeness |
| --- | --- | --- |
| Basic activation | 22,448 | Complete |
| Five completed qualification cases | 241,797 | Complete |
| Interrupted case | Unknown | No completed usage receipt |

Cached input is already included in input totals. Do not count it again. The known
combined subtotal is 264,245 tokens. This is not the full cost. No monetary cost or
saving was computed.

The runner audit also found a budget-accounting error. Its admission loop read
`total_tokens` from the outer usage object instead of `known_tokens`. Independent
reconciliation produced the totals above. No call followed the interrupted case,
but the automatic token guard itself is not qualified. The original script is
retained. The corrected lookup has not been rerun. A post-call observed-token
limit is not a provider spending cap even when implemented correctly.

## Quality/cost preparation

Two task inputs were prepared: a concurrent atomic Go ledger and a Rust lease
queue. They are research fixtures, not new WBC responsibilities. The contracts,
seed source, and external behavior tests remain outside the product repositories.

For each language, the external tests accepted a reference implementation and
rejected both the incomplete seed and one known defect. The Go defect exposed a
mutable snapshot. The Rust defect allowed acknowledgment at the exact expiry.
All six calibration outcomes matched their expected result. These local tool
runs used no model. They establish those specific controls, not full oracle
completeness, token-exhaustion behavior, or task quality gains.

A disposable pilot hook draft also exists. It has not been trusted or executed.
The matched pilot protocol and input manifest are not frozen. No arm result,
complete-pack review result, or comparative benefit is claimed from that draft.

## Narrow next work

Keep the accepted method and scope fixed. Before any quality/cost call:

1. Correct and locally test the evaluation runner's usage admission logic. Treat
   interrupted usage as unknown. Do not invent a zero total or silently reset it.
2. Separate ordinary user interruption from forced host death. Fix the fixture's
   owned-process cleanup and stale-write handling. Preserve the failed evidence.
3. Run a bounded native interruption requalification under an explicit allowance.
   Keep real model execution distinct from local process controls.
4. Complete normal guidance, resume, and input-change coverage required by the
   pilot. Do not upgrade a receipt marker to full rule comprehension.
5. Freeze the matched task set, arm order, tool and rule identities, allowances,
   oracle limits, and stop rules. Then run the four accepted arms.

Do not design the shared core or expand host support while these conditions remain
open. The result supports normal local hook trust and several native control paths.
It does not yet qualify the complete operating method.

## Evidence files

The external evidence root contains:

- `activation-result.json`, `activation-model-events.jsonl`, and
  `activation-trust-reviewed.toml`.
- `qualification-protocol.json`, `qualification-trust-reviewed.toml`, and
  `qualification-hook-sha256.txt`.
- Per-case commands, prompts, raw host events, hook inputs and outputs, check
  records, state, and result files under `qualification/`.
- `qualification-results.json`, `qualification-audit.json`, and
  `qualification-manifest.json`.
- `run_qualification-original.py` and the corrected but unexecuted runner.
- `oracle-calibration.json`, `pilot-inputs/`, and the unexecuted pilot draft.

Historical automation-mode trials in [the feasibility record](FINAL-FEASIBILITY.md)
retain their original limits. This result does not retroactively qualify them.
