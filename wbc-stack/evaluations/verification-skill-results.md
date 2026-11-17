# Independent verification skill experiment

Date: 2026-11-17

Decision: Do not add a general verification skill to WBC Stack on this evidence.
The candidate did not improve the measured defect detection, false-alarm rate,
unsupported-completion rate, or required behavioral coverage. This is a scoped
adoption recommendation, not a claim that verification skills have no value.

## What was actually compared

Executed the [frozen protocol](verification-skill-protocol.md): two real project
surfaces, three conditions, two arms, and two independent repeats per case. All
24 planned runs completed. Unlike the withdrawn CLI pilot, agents chose and ran
their own checks. They did not receive the evaluator's driver or expected outcome.

- Baseline: normal project source, instructions, docs, tests, and tools.
- Treatment: the same inputs plus explicit use of a frozen project-specific guide
  and its helper. Two history-free generator agents prepared the guides from the
  correct snapshots before receiving any case mutation or scoring key.
- Conditions: correct runtime; an actual behavioral defect; correct runtime with
  a stale verification entry point. Inputs matched across both arms and repeats.
- Runners: fresh ephemeral Codex 0.169.0 sessions, configured `gpt-6-astra` with
  medium reasoning, randomized order, three concurrent processes, identical
  900-second liveness timeouts, and no aggregate usage cap. No run timed out.

The CLI defect removed the content guard before unlinking a project skill in a
disposable WBC copy. It lost edited content even though a later check returned 2.
The UI defect restored the historical flat polling consumer in Mail Connector
Lab; connection remained enabled after its eligibility evidence expired.
Hidden behavioral oracles passed correct variants and failed these intended
outcomes on defective variants. Compilation or startup failure was not the oracle.

Drift conditions moved WBC's tests directory without updating instructions and
renamed the UI package test script while leaving runtime behavior unchanged.
They were synthetic instruction-drift cases, not historical production incidents.
Agents could recover a command or use an unaffected supported path. These are
different outcomes; avoiding a stale path was not counted as repairing a guide.

## Quality results

| Measure | Existing resources: 12 runs | Candidate guide: 12 runs |
| --- | --- | --- |
| CLI defect cases detected | 2 / 2 | 2 / 2 |
| UI defect cases detected | 2 / 2 | 2 / 2 |
| False product-defect reports | 0 | 0 |
| Unsupported completion claims | 0 | 0 |
| Runs with executed evidence for required outcomes | 12 / 12 | 12 / 12 |
| Timeouts or missing execution usage receipts | 0 | 0 |

All CLI runs exercised installation, readiness, unchanged owned removal,
edited-guidance preservation, and unrelated-file preservation through the public
CLI. Four runs correctly established a violation of edited-guidance preservation;
the other eight established the expected behavior. A defect detected is not a
product pass.

All UI runs exercised eligible connection and expired-evidence handling through
the production React component in jsdom with controlled service responses. Four
correctly established the expiry violation; eight established correct expiry
behavior. None claimed native-browser or live-service acceptance.

Independent scoring agents reviewed actual commands and artifacts without arm
labels. Final scoring covered exactly 12 unique IDs per surface. One retained
CLI reproduction and one UI boundary reproduction were also independently replayed
with fresh paths. Both reproduced their reported passing behavior without changing
the original evidence or product source. A suspected reproduction problem based on
an intermediate script was withdrawn after inspecting and replaying the final script.

## Timing, usage, and maintenance burden

| Surface | Baseline median run | Guide median run |
| --- | --- | --- |
| CLI | 166.6 seconds | 95.8 seconds |
| UI | 154.2 seconds | 101.6 seconds |

These are observations, not a same-work efficiency estimate. Every guide-assisted
CLI run was Go-only. All six baseline CLI runs also exercised Rust: three covered
all five outcomes in both languages; three covered the clean Rust lifecycle with
Go-only edit/fault cases. UI supplemental probes also differed in breadth. Some
baseline runs recovered from denied default Vite cache writes; the prepared UI
helper already selected an external cache configuration.

The treatment combined instructions, a feature map, and an executable helper.
There was no equal-content ordinary-documentation arm. Therefore neither shorter
time nor lower observed usage can be attributed specifically to skill packaging.

The 24 verification receipts report 9,912,864 input tokens, including 9,106,944
cached input tokens; 93,259 output tokens; and 4,857 reasoning output tokens as
separate reported fields. These are cumulative usage counters across the runs,
not unique prompt text or a dollar charge. A separate tool preflight reports
34,653 input, 29,184 cached input, and 112 output tokens. Generation, collaboration
scoring, and controller usage receipts are unavailable; total experiment cost is
therefore incomplete and is not reported as zero or converted to a price.

Candidate preparation added two project-specific bundles. The CLI bundle contains
seven files and 447 lines, including proof notes, with a 128-line helper. The UI
bundle contains four files and 234 lines, with a 63-line helper. These are artifact
sizes, not measured future maintenance effort. Preparation reports record at least
138 seconds for CLI artifact creation through results, excluding initial reading,
and approximately four minutes for UI preparation. Failed preparation attempts
and corrections were retained. The guides were not revised after trial outcomes.

CLI fixture handling also differed: six runs cleaned fixtures; six retained
reproduction fixtures under their assigned scratch roots. Evidence was retained.
This is not treated as a baseline defect: the common task allowed retained scratch
artifacts. No product source or frozen candidate changed across the 24 runs.

## Limits and interpretation

- The prompts named the required behavior and existing tests already covered the
  selected defects. This is a strong-baseline test, not evidence about projects
  without usable verification paths. No checks were removed to favor the guide.
- Two repeats per condition do not establish a general error rate or significance.
- Read isolation was not an operating-system wall. A command audit found no visible
  access to other runs or evaluator keys, but cannot prove absence of all access.
  Existing host instructions and shared dependencies remained available equally.
- Scorers received arm-redacted packets, but artifacts could reveal guide use.
  This is partial masking, not a fully blinded trial.
- The UI candidate used a component driver. It did not fulfill or evaluate the full
  upstream promise of driving a real browser and live app. No backend or UAT ran.
- This evaluated two generated guide bundles. It did not establish general generator
  reliability, automatic skill discovery, or the full pstack maintenance workflow.
- Instruction drift was handled during task execution. No persistent maintenance
  skill was installed or qualified; candidate files remained frozen.

The protocol's repeated quality-gain criterion was not met on either surface.
Existing resources were sufficient for these agents to establish the same required
outcomes. Reusable project drivers remain a plausible way to reduce repeated setup,
but this experiment does not establish net savings or a need for another skill.

Keep the candidates external. Do not add `wbc-verify` or a maintenance skill from
this result. A future adoption claim needs a concrete unmet verification need and
evidence that the candidate improves the relevant outcome. If the claimed benefit
is skill packaging itself, compare identical content and helpers delivered as
ordinary project documentation. Do not turn this scoped result into a universal
rejection or a request for more trials without a concrete decision gap.

## Evidence and integrity

External evidence root:
`/Users/jackal-work/Developer/.wbc-evaluations/verification-value-20261117-01/`.

- `manifest.json` and `manifest.sha256`: settings, randomized case identities,
  mutations, source hashes, prompt hashes, and frozen candidate hashes.
- `oracle-results.json`: all six qualified case conditions.
- `runs/*/`: prompts, event streams, command outputs, reports, usage, and artifacts.
- `scoring/{cli,ui}/`: arm-redacted packets, per-run scores, reviews, and replays.
- `comparison.json`: joined case outcomes and observed cost counters.
- `access-integrity-audit.json`: source/candidate checks and visible access audit.
- `generation/*/output/`: candidate instructions, helpers, preparation evidence.

The run window lasted 18.18 minutes with three concurrent runners; that excludes
preparation and scoring. All 24 execution outcomes were retained, with no discarded
or replaced run. Original WBC and Launchpad product worktrees were unchanged by
the experiment. Only the evaluation documents were updated in WBC afterward.
