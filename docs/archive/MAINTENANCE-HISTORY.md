# Maintenance and assessment history
This is a historical snapshot of completed maintenance and research checkpoints
through 2026-11-17. Proposals, permissions, and next steps describe their original
stage. They are not active instructions. Use the [current development plan](../DEVELOPMENT-PLAN.md)
for status, the [PRD](../PRD.md) for requirements, and the
[architecture](../ARCHITECTURE.md) for contracts. Results and incomplete evidence
are preserved; relative links were repaired when this record moved.

Date: 2026-11-17

D0–D6 are complete within their declared acceptance scopes. Version 0.1.0 is a
qualified local release. Go and Rust adoption rehearsals passed; no real project
was switched. The repository is hosted privately on GitHub. No PyPI publication
or public release tag has been made.

The [PRD](../PRD.md) owns requirements. The [architecture](../ARCHITECTURE.md) owns
technical contracts and supported scope. This document owns current progress.
Detailed completed checkpoints are preserved in the
[development history](DEVELOPMENT-HISTORY.md). They do not add work or
supersede current status.

## Delivery map

| Milestone | Result | Acceptance evidence |
| --- | --- | --- |
| D0 | Operating method and product boundary finalized | [Decision basis](../PRD.md#decision-basis-and-evidence-limits) |
| D1 | Shared CLI, Go/Rust providers, current evidence | [D1 verification](DEVELOPMENT-HISTORY.md#d1-verification) |
| D2 | Explicit bounded read-only review | [D2 completion](DEVELOPMENT-HISTORY.md#d2-completion-2026-11-12) |
| D3 | Package and reversible CLI installation | [Ownership repair](DEVELOPMENT-HISTORY.md#d3-ownership-repair-2026-11-12) |
| D4 | Codex 0.167.2 delivery and bounded repair | [D4 acceptance](DEVELOPMENT-HISTORY.md#d4-final-acceptance-2026-11-12) |
| D5 | Product qualification | [D5 acceptance](DEVELOPMENT-HISTORY.md#d5-planner-acceptance-2026-11-12) |
| D6 | Local release and adoption rehearsals | [D6 acceptance](DEVELOPMENT-HISTORY.md#d6-planner-acceptance-2026-11-12) |

## Accepted release

The accepted D6 wheel is `write_better_code-0.1.0-py3-none-any.whl`, with SHA-256:
`061e4b03ccb1b032f075e69636ecef8b5b5570b22779872111f8fa203f8ad8c6`.
The external evidence root is:
`/Users/jackal-work/Developer/.wbc-evaluations/d6-release-v1-20261112`.
Its `release-manifest.json` records build inputs and packaged files.
Its `planner-acceptance.json` records independent acceptance.

D6 source and installed suites each passed 178 tests without skips. The planner
reran source tests and both adoption rehearsals. All 19 runtime/data files matched
the D5 qualified runtime. Source-backed semantic acceptance remains separate from
successful tools, transport, installation, or release acceptance.

External paths identify retained local evidence. A clone does not contain those
artifacts. Preserve old failed controls, unknown usage, and original acceptance
records. Earlier paid-trial authorizations belong to the completed work; they do
not define a new post-release trial campaign.

## Publication preparation

The user requested publication polish and an open-source license. MIT was chosen
for this repository. `LICENSE` and package metadata carry that choice.
The GitHub repository remains private until an explicit visibility change.

Current changes:

- Replace the development-focused README with install, check, review, and removal
  instructions and explicit support limits.
- Add package description, project URLs, keywords, and classifiers.
- Include the license and complete verification sources in source distributions.
- Build the wheel from the source archive before installed smoke checks.
- Add contributor guidance, release changes, test navigation, and offline link
  verification.
- Move completed development checkpoints into the archive, with repaired links.

No runtime or baseline bytes changed. These packaging changes produce new archive
hashes and do not replace the accepted D6 artifact. The licensed package is built
with setuptools 77.0.3 or later and SPDX license metadata.

## Publication verification

The source suite passed all 178 tests without skips. Licensed package smoke
checks the source archive, installed README metadata, MIT license expression and
license file, isolated imports, real language tools, and synthetic review/native
controls. The complete installed suite is also run against the licensed wheel.
The offline documentation check covers 225 local links and anchors, including
the archive and test map. `git diff --check` must pass before delivery.

Logs and artifact identities are retained outside the product tree at:
`/Users/jackal-work/Developer/.wbc-evaluations/publication-polish-20261113`.
The final `verification.json` records actual results and artifact hashes. No paid
model request or public publication is part of this packaging verification.

## Maintenance and later work

No new release milestone is active. Hosted package updates, Codex 0.169.0
compatibility, and owned integration refresh are implemented and verified within
the scopes recorded below. Maintain the CLI and native path against the PRD and
architecture. Fix concrete defects with fresh evidence. Public
publication, real-project opt-in, and later qualification tracks need explicit
work scope. Do not add a new subsystem from a historical experiment.

Potential later tracks are other native hosts, another language provider, and
mixed-language interface qualification. None is part of the completed release.
Uninterrupted compaction, Codex versions other than 0.167.2 and 0.169.0,
remote/subagent lifecycle, and mixed-language aggregate acceptance remain
unqualified. Full native lifecycle receipt and interpretation were not requalified
on 0.169.0. Later isolated prompt experiments do not expand that qualification. The
[support matrix](../ARCHITECTURE.md#release-support-matrix) is authoritative.


The [test-quality assessment](#test-quality-assessment-2026-11-17) and later
[real-case controls](#real-case-and-verification-guidance-assessment) are recorded
below. Receipt recovery inspection found no matching completion evidence. The
earlier paid campaigns retain their stopped records and unknown usage. The later
[authorized live trial](#authorized-live-review-to-repair-trial) has an explicit
research-only exception. Two historical cases now have
working faulty/fixed controls. A stale verification selector was also reproduced.
The later [assertion-drift controls](#assertion-drift-and-wbc-acceptance-controls)
confirmed that named-test completion cannot prove assertion quality. WBC correctly
invalidated edited evidence and retained incomplete full acceptance after fresh
weak tests passed. No optional skill, rule change, or new CLI work is selected.

The earlier [blind reviewer trial](#real-case-blind-reviewer-trial) used a specific
research-only admission exception for one old unknown request without reopening
or resetting its campaign. Its then-current plan stopped on any new incomplete
usage. Product admission rules remained unchanged. Two review calls completed
with supported findings. A new timeout stopped
the trial before the remaining comparison and repairs. No incremental skill
benefit is established. The subsequent
[transport assessment](#reviewer-transport-and-receipt-assessment) ran nine local
synthetic controls through the actual host. It reproduced incomplete-stream
behavior and a separate host-advisory parser issue, but did not identify the live
stall's cause. The user then approved the narrow
[parser and diagnostic fix](#reviewer-host-advisory-and-diagnostic-fix).
The parser fix did not recover missing usage. The later authorized research trial
completed under its explicit exception; historical unknowns remain unchanged.

For project verification, reuse executable checks before adding a project-owned
index. The library trial showed missing assertions and a stale selector, not a
need for a skill generator. A separate application study is still needed before
adopting general verification guidance. History-led correction also needs concrete
recurring defects in the selected project.

The [adoption assessment](#methodology-adoption-decision) separates current WBC
behavior from the focused-packet limitations. The later
[review-to-repair trial completed](#completed-result-and-product-decision): existing
rules supported model-written repairs on the selected Go case, while identical
reviews differed in whether they found the cleanup gap. Added guidance was not
needed to obtain that finding on repeat, and its incremental benefit remains
unmeasured. The earlier skill-clarification recommendation is withdrawn.

This assessment is closed with no new skill, baseline rule, reviewer prompt,
automatic repeat-review loop, or CLI responsibility selected. Keep the confirmed
parser fix and durable calibration controls. WBC owns rule delivery, checks,
explicit semantic review, and evidence validity. The coding agent owns repairs;
project tools own application verification. No further research is scheduled.
Unrun comparisons remain unrun, not passed. A later product proposal needs a new
concrete gap and evidence appropriate to that change.

The sections below retain their checkpoint results. Earlier restrictions describe
those checkpoints; the PRD and architecture define current behavior. In
particular, the old remove-and-reinstall requirement is superseded by
[owned integration refresh](#owned-integration-refresh).

## Project-local agent skill

The user clarified that WBC is an agent tool and its skill belongs only to opted-in
projects. This supersedes the earlier global-copy approach. The global copy made
by development was removed after checking its bytes. Project setup now publishes
`.agents/skills/wbc/SKILL.md`; doctor and uninstall manage it through the existing
ownership protocol. A neighbor project or unowned skill must remain untouched.

The canonical package skill remains `wbc/skills/wbc/SKILL.md`. It uses one command
pattern and an operation/trigger table. It delegates rules and verdicts to the
CLI, preserves explicit review admission, and keeps repair with the coding agent.
Skill publication does not prove selection or receipt and does not qualify a new
native host. Existing CLI and native behavior contracts remain in force.

This change modifies installation and human presentation runtime bytes. Old
current results must become stale; historical D0–D6 observations remain historical.
Current regressions, real Go/Rust checks, and installed-package controls must pass
before delivery. Prior native event-code evidence is reused only for unchanged
adapter behavior; no fresh real-model receipt is claimed.

Verification and cleanup records are retained outside the product tree under
`/Users/jackal-work/Developer/.wbc-evaluations/project-skill-20261113`.

Source and installed-wheel suites each passed all 186 tests without skips,
including eight new project-skill controls. Package smoke passed for Go and Rust
with project-local creation/removal and exact root/language/state bindings. All
227 local document links and anchors passed. The initial native-collision fixture
failed because the new skill ownership correctly blocked its second state before
the native race. That control now isolates the native ownership journal; separate
controls retain cross-state skill protection. Initial failure logs are preserved.
`verification.json` records final results and evidence identities. No paid model
call ran, and actual new-session skill discovery remains unobserved.

## Rule coverage assessment

The user requested a rule-by-rule assessment before adding custom lint rules.
The [architecture coverage tables](../ARCHITECTURE.md#rule-coverage-assessment) now
account for all 21 Rust and 30 Go baseline rules. Each row separates current
checks, candidate mechanisms, remaining duties, and a violation/allowed case pair.
This completes the source-based assessment. It does not establish measured
coverage, enable new checks, or change the qualified release results.

The concrete gaps are coarse command-to-rule attribution, no explicit per-rule
lint selection, and no built-in scan or timed fuzz command for the corresponding
Go obligations. Existing project checks can supply extra commands, but their
coverage needs actual evidence. Preserve complete baselines and scoped exceptions.

This assessment supplies the inventory for the scoped improvement below. No
runtime, baseline, or acceptance behavior changed during the assessment. At that
checkpoint the case pairs were specifications. The later experiment and
implementation sections record which selected cases have since been exercised.

Assessment verification: a structural check matched all 51 table rows to the
baseline IDs in order, without duplicates or omissions. Each row has all five
columns and a violation/allowed case pair. The offline documentation check passed
all 232 local links and anchors. `git diff --check` passed. No runtime tests,
semantic calibration, native-host trial, or paid model call ran for this
documentation-only change.

## Lint evidence improvement

The objective is to use existing linter capabilities more precisely within WBC.
Semantic review remains a core responsibility. Replacing WBC or comparing its
value with direct tool use is outside this change. The PRD owns that division of
responsibility. The [architecture](../ARCHITECTURE.md#minimal-integration-design)
owns the minimal integration design; this section is the only delivery sequence.

Status: coverage assessment, documentation alignment, and the bounded
[Rust experiment](#rust-lint-experiment) are complete. The narrow Rust attribution
fix and its declared verification are complete, as recorded below. No new lint is
enabled in WBC.

The experiment narrowed this change to two runtime files: the Rust provider and
existing core finding projection. It adds no configuration API, custom analyzer,
review stage, or verdict engine. Existing Cargo settings choose lints. The reviewer
request and prompt are unchanged. The full 51-rule inventory remains authoritative;
this implementation does not claim full rule calibration.

The later [Go experiment](#go-vet-output-experiment) is complete. It supports a
small provider-level change, with explicit handling of JSON diagnostics and tool
exit status. The [Go implementation](#go-diagnostic-attribution-implementation) is
complete; its verification is recorded below. Extra analyzers and scan/build/fuzz
commands remain project-scoped candidates, not a default tool suite. Consider
custom analysis only for a demonstrated stable predicate existing tools cannot
express. No Go runtime change is part of the Rust slice.

Acceptance requires correct diagnostic attribution, detection of the selected
mechanical defects, preservation of allowed cases, and all remaining semantic
obligations. Reject a lint default that turns permitted cases into mandatory
failures. Reuse existing provider, evidence, and review mechanisms. Add no service,
rule DSL, plugin registry, separate verdict engine, or extra reviewer call.

## Documentation alignment audit

The 2026-11-16 audit read all nine current Markdown files: the three product
references, root agent instructions, README, contributor guide, changelog, test
map, and packaged skill. It checked the archive index and historical notices for
all 15 retained records. All 25 repository Markdown files are included in the
link scan. Historical proposals and results remain unchanged; their differences
from current design are not new requirements.

Corrections removed the product-replacement comparison and duplicate delivery
priorities from the architecture. The plan now owns the bounded Rust-first
sequence. The architecture states that reviewer material already carries checker
evidence, so this work needs no new review pipeline. The changelog and support
matrix now distinguish the accepted D6 artifact from later installer changes.
Automatic-review wording now separates future policy conditions from shipped
explicit-only behavior. Old trial allowances are labeled historical rather than
current instructions. No runtime behavior or qualification claim changed.

Audit verification: all 238 local links and anchors passed. The structural check
confirmed all 51 baseline rows and case pairs, plus historical notices for all
15 archived records. `git diff --check` passed. The changed files are the PRD,
architecture, development plan, and changelog only. No language check or runtime
regression ran because this audit changed documentation only.

## Rust lint experiment

The 2026-11-16 experiment tested the proposed changes before any product runtime
edit. Its plan was written before the language runs. The durable definition is
[tests/lint_feasibility.py](../../tests/lint_feasibility.py). All generated projects,
outputs, the original runner, and receipts are outside the product tree:

`/Users/jackal-work/Developer/.wbc-evaluations/lint-feasibility-20261116-01`

`plan.json` records hypotheses, source cases, oracles, profiles, and bounds.
`tool_versions.json`, `direct_results.json`, `summary.json`, `attribution_results.json`,
`evaluation.json`, and `artifact-hashes.json` retain observations and limits.
The experiment used Cargo 1.99.1, rustc 1.99.1, Clippy 0.1.99, and Python 3.12.16
on the local host. An initial `python3.12` shim failed before execution because
its temporary standard library was incomplete. The working `python3` ran the
experiment. No product or interpreter configuration was changed to repair it.

There were 14 authored Rust cases and one feature-enabled variant. Each ran with
current flags and with the two selected existing lints: 30 direct Clippy calls.
Five additional unchanged-WBC checks tested project configuration and review
material. No direct call timed out. All five WBC candidates remained byte-identical,
and the packaged Python/JSON runtime identities were unchanged. No model call ran.

| Observation | Result | Decision |
| --- | --- | --- |
| Unchecked narrowing and missing public docs | Current flags passed; selected lints failed with their correct IDs. | Existing lints can supply these mechanical checks. |
| Intentional low-byte conversion | Selected truncation lint failed despite the valid declared contract. | Reject blanket activation as a WBC default. |
| Checked conversion, masked conversion, scoped allowed conversion | Selected checks passed. | Keep explicit project scope and legitimate exceptions. |
| Private helper, test-only helper, explicitly exempt generated module | Selected checks passed. | These controls preserve their stated scope; no general generated-code exemption follows. |
| Incorrect documentation and unjustified conversion suppression | Both profiles passed. | Keep semantic assessment of truth and justification. |
| Feature-gated undocumented API | Selected checks passed with feature off and failed with it on. | Preserve feature scope; `--all-targets` does not establish all-feature coverage. |
| Project Cargo lint settings through WBC | Missing docs changed from check exit 0 to 1 without a runtime change. | Reuse existing configuration; no new WBC settings layer is needed. |
| Pre-change WBC attribution | Missing docs was labeled `TYPE-02`. | Fix this concrete attribution defect before broader work. |
| Offline attribution prototype | Two lint IDs mapped correctly across retained outputs; unrelated lint and compiler failures stayed unmapped and intact. | A small provider mapping is sufficient for the tested slice. |
| Existing review material | Each of two passing full checks supplied 21 rules, three checks, and ten evidence files; full acceptance remained exit 2. | Reuse the current handoff; no new pipeline or relaxed acceptance. |

Cargo emitted duplicate diagnostics for library and test targets in these cases.
The prototype retained every diagnostic and command exit; it did not introduce a
deduplication subsystem. The prototype is not a product implementation. Unknown
lint IDs and compiler errors must remain visible rather than inherit `TYPE-02`.

The result supports a narrow attribution correction and scoped lint configuration,
not a broad refactor. It does not prove all lint exceptions, other toolchains,
Go behavior, semantic-review accuracy, native-host behavior, or cost improvements.
No runtime or baseline bytes changed during the experiment. Full runtime
regressions were not rerun for that experiment-only change. Implementation was
pending at that checkpoint; the following section records the later change.

Experiment verification: the retained summary matches all 30 direct runs and five
WBC outcomes. The durable runner's offline attribution probe reproduced the saved
prototype output. All 105 recorded artifact hashes matched. Runtime identities
still matched the pre-run plan. The runner parsed and its help command passed.
All 243 local document links and anchors and `git diff --check` passed.
`verification.json` records the durable runner hash and these experiment controls.

## Rust diagnostic attribution implementation

The Rust provider reads the existing Cargo JSON output and retains diagnostic
codes, messages, primary locations, and exact rule mappings for `missing_docs`
and `clippy::cast_possible_truncation`. Other lint IDs and compiler errors remain
visible with no guessed rule ID. The core uses those details only when the check
reports a source failure. Plain test failures retain the existing fallback.
Passing and incomplete checks do not gain source findings from retained output.

Default commands, lint settings, baseline bytes, verdict precedence, and review
admission remain unchanged. The existing status and review material paths carry
the diagnostic details. Runtime identity changes invalidate earlier current
results; historical experiment results remain evidence for the earlier runtime.

New protocol controls cover mixed known/unknown diagnostics, primary locations,
duplicates, malformed output, warnings, incomplete execution, and plain failures.
The real-language control exercises project-selected lints, compiler errors,
source exceptions, status freshness, and the existing review material. The first
focused test run exposed an incomplete synthetic timeout receipt. Adding its
required `timeout_seconds` field fixed the control; no runtime change was needed.

Verification is complete within the following scope. Evidence is retained outside
the repository at:

`/Users/jackal-work/Developer/.wbc-evaluations/rust-attribution-20261116-01`

No paid model call, actual native-host trial, broader semantic accuracy claim,
or automatic lint activation is part of this change.

The five new focused protocol tests passed. The source suite passed 182 tests
with ten native controls skipped by its default gate. A separate real-language
run passed all ten controls. The installed-wheel suite passed all 192 tests with
no skips, including the new diagnostic controls. Both baseline files remain
byte-identical, and all 51 coverage rows still match their baseline IDs.

The first package smoke run stopped at the native setup version gate: at that
checkpoint, this host had Codex 0.169.0 and only 0.167.2 was qualified. The incomplete result
and failed smoke artifacts are retained. A second package smoke passed with an
explicit external version-only fixture; it rejected every call except `--version`.
The existing smoke helper supplied synthetic review and hook events. This validates
installed protocol behavior, not actual host activation or Codex 0.169.0 support.
The installed regression suite used real Go/Rust tools and synthetic host/reviewer
controls. No native support boundary was broadened to obtain a pass.

The verified wheel SHA-256 is
`5b872b5a93bc618e6dd02e1b66bdb6ca7eff9e21befb34a79cec3b6f91b60a82`.
It contains the verified runtime; later completion text changes documentation only.
All 244 local links and anchors and `git diff --check` passed. `verification.json`
records runtime/baseline identities, commands, log hashes, package locations, and
these validation limits. The Rust slice is complete. The subsequent Go experiment
below precedes any Go implementation change.

## Go vet output experiment

The 2026-11-16 experiment tested `lostcancel`, `copylocks`, and `errorsas` before
any Go runtime change. The original plan covered 30 vet calls and five unchanged-WBC
checks. A follow-up plan added four vet calls to test mixed package failures.
Both plans were written before their respective runs. No new analyzer, default
lint rule, model call, or product-runtime edit was introduced.

The durable [experiment definition](../../tests/go_lint_feasibility.py) combines those
controls for repeat runs: 16 source cases plus one build-tag variant, each in
plain and JSON modes, for 34 vet calls. It also checks nine synthetic output-stream
cases and five unchanged-WBC operations. Generated projects, raw output, original
runners, plans, and results are retained at:

`/Users/jackal-work/Developer/.wbc-evaluations/go-lint-feasibility-20261116-01`

`plan.json` and `followup-plan.json` preserve the original bounds and rationale.
`direct_results.json`, `followup-results.json`, and `summary.json` record native
outcomes. `output-probe-results.json` records the offline parser and finding-shape
controls. The initial prototype and its results are retained with `v1` names.
Go was 1.27.3 on darwin/arm64. The direct commands used local toolchain selection,
readonly module resolution, disabled workspace mode, and no module proxy access.
All direct vet calls finished within their 60-second deadlines.

| Observation | Result | Implication |
| --- | --- | --- |
| Three selected analyzer violations | Plain vet exited 1; JSON vet exited 0 with exact analyzer IDs, messages, and positions. | Do not add `-json` without changing provider result interpretation. |
| Deferred cancel, transferred cancel ownership, pointer-based lock use, valid `errors.As` target | Both modes passed without findings. | Preserve these valid cases. |
| Copy of a never-used zero mutex | Both modes reported `copylocks`. | Existing vet is conservative; attribution is not proof of full semantic violation. No new restriction is proposed. |
| Unrelated printf finding | JSON retained its `printf` ID. | Keep unknown/unmapped analyzer findings with empty rule IDs. |
| Multiple packages and test files | JSON returned package-keyed diagnostics; multiple packages emitted concatenated JSON documents. | Decode the stream, not only one JSON object; preserve all records. |
| Build-tag scope | The tagged defect appeared only when `extra` was selected. | Keep the existing declared build scope and unselected-file limits. |
| Compiler and missing-dependency errors | Exit remained nonzero with plain error text outside the JSON stream. | Preserve the existing compiler/setup distinction and raw evidence. |
| Analyzer finding plus sibling compiler error | Nonzero exit contained both a valid JSON finding and a plain compiler error. | Parse available JSON even on nonzero exits; keep both evidence types. |
| Missing dependency in a sibling package | Nonzero exit supplied no analyzer JSON. | Missing analysis is not a clean scan. |
| Pre-change WBC | All three analyzer failures were reported as `FMT-01`; missing dependency returned 2. | Precise attribution is a real gap; preserve the existing incomplete outcome. |
| Existing core and review material | An in-memory shape probe projected all three mappings through unchanged `add_findings`; a clean full check delivered 30 rules, four checks, and 16 evidence files. | Reuse the current diagnostic shape and review path. No new core or reviewer abstraction is needed for this probe. |

The first prototype skipped JSON parsing on nonzero exit. The mixed-compiler case
exposed its loss of a known analyzer finding. The revised prototype retains that
finding and marks the nonzero result for compiler/setup handling. This is an
experiment finding; the provider still ran plain vet at that checkpoint. The
later implementation below handles the observed JSON exit behavior. Nine synthetic stream controls verified that empty, truncated, malformed,
wrong-shaped, or incomplete diagnostic output cannot become a pass. A valid
unknown analyzer remains visible. These are parser controls, not model judgments.

The experiment selected the following narrow implementation boundary:

1. Add JSON output only in the Go vet provider. Decode concatenated result objects
   with the standard JSON decoder already used for Go package selection.
2. Map only `lostcancel` to `CTX-01`, `copylocks` to `CONC-01`, and `errorsas` to
   `ERR-02`. Reuse the existing diagnostic fields and primary positions. Do not
   infer analyzer IDs from message wording or run vet twice for two formats.
3. Treat parsed analyzer findings as checker failures even when the process exits
   zero. On nonzero exit, retain parsed findings and compiler/setup evidence.
   Unreadable or incomplete output must stay incomplete. Preserve package selection,
   scope gaps, and the architecture's exit-code precedence.
4. Validate the provider against the retained positive, allowed, mixed, and corrupt
   cases before adoption. Reuse current status and review material. No new analyzer,
   dependency, configuration API, custom-rule engine, or reviewer prompt is needed.

Implementation was pending at this experiment checkpoint. These observations
cover one toolchain and the stated cases, not all Go versions or rules. The in-memory finding projection tests
field compatibility only; it is not a bound product run with the proposed parser.
No semantic accuracy, speed, cost, or native-host improvement is claimed. The WBC
runtime identities and all five checked candidate trees remained unchanged.

Verification: 34 direct vet calls completed without timeouts. Five WBC checks
returned the expected failure, incomplete, and scoped-pass results. The durable
runner replayed all 17 native JSON observations and nine synthetic stream controls.
All 173 retained artifact hashes matched, and runtime identities matched the
pre-run plan. The runner parsed and its help command passed. All 249 local links
and anchors and `git diff --check` passed. `verification.json` records tool versions,
the runner hash, outcomes, and limits. No full runtime regression or package run
was needed for this experiment-only change.

## Go diagnostic attribution implementation

Go vet now emits JSON with the same existing analyzer selection and build scope.
The provider decodes concatenated package results and maps `lostcancel`,
`copylocks`, and `errorsas` to their exact baseline duties. Unknown analyzer IDs
and compiler errors remain visible with no guessed rule ID. No second vet run,
new analyzer, dependency, configuration API, or reviewer change was added.

The provider classifies analyzer diagnostics as failures even on process exit
zero. It retains both JSON findings and compiler/setup evidence on nonzero exit.
Malformed or incomplete output and missing package scope remain gaps. A valid
finding before an incomplete sibling remains actionable with incomplete assessment.
The core reuses its existing `scope_gap` verdict handling and now shows the gap
beside findings. It also preserves a provider gap when outer scope resolution
adds another gap. No exit-code precedence or semantic acceptance rule changed.

Seven focused controls cover JSON exit zero, multiple package objects, invalid
output, a valid prefix plus truncation, mixed compiler errors, setup failures,
timeouts, and missing selection. The real-language control reuses all 16 authored
Go experiment cases and the build-tag variant. It also checks status freshness,
unchanged candidates, and the current review-material path.

Implementation and the declared verification are complete. Evidence is retained
outside the repository at:

`/Users/jackal-work/Developer/.wbc-evaluations/go-attribution-20261116-01`

Runtime identity changes invalidate older current evidence. Both baseline files
and the reviewer prompt remain unchanged. No paid model call or actual native-host
qualification is part of this change.

All seven focused protocol controls passed. The source suite passed 189 tests
with eleven native controls skipped by its default gate. The separate real-language
run passed all eleven controls. The installed-wheel suite passed all 200 tests
with no skips, including the selected Go cases and existing Rust regressions.
Both baseline files remain byte-identical and all 51 coverage rows retain their
original IDs and order. All 252 local links and anchors and `git diff --check` passed.

Package smoke passed with real Go/Rust checks and synthetic reviewer/hook controls.
Its external version-only fixture accepted only `--version`; native execution was
unavailable. At that checkpoint, installed Codex 0.169.0 remained outside the
qualified 0.167.2 interface. This run does not qualify that host or relax its version
gate. No actual model call or semantic calibration ran.

The verified wheel SHA-256 is
`d18a1120c568bdeacb748336c7367045a7aac58da8485f06ac05d59eaa60ae60`.
Its packaged runtime matches the current source. Later completion text changes
documentation only. `verification.json` records runtime identities, test outcomes,
commands, package paths, and log hashes. The selected Go and Rust attribution
slices are complete. No broader analyzer rollout or custom-lint implementation
is scheduled by these results.

## Hosted package update

The user requested one command to obtain current WBC code from its host. This
closes the PRD installation usability gap without adding a distribution service.
The official private GitHub repository is the source. `main` is an explicit
development channel; no stable release publication or visibility change is implied.

Before runtime edits, an external experiment installed two Git commits with the
same package version into a disposable pip environment. The second install used
the new bytes. A third commit had invalid build metadata; pip rejected it and the
previous import remained usable. Evidence is retained at
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-update-experiment-h_n66mzx`.
This supports reuse of pip, not a claim of atomic rollback for every failure.

Implemented `wbc update` and read-only `wbc update --check`. Pin the hosted commit,
reuse the installed pip environment, and verify provenance in a new process.
Reject unsupported ownership instead of guessing another environment. Preserve
project bindings, host trust, state, and existing freshness behavior. Documentation
must distinguish package updates, project integration, and host qualification.

The source suite passed all 207 controls then present, including actual Go/Rust
checks. A separate installed update trial passed all eight controls, including
same-version replacement, read-only preview, repeated-update no-op, failed-build
preservation, and unchanged project files. The final installed-wheel suite passed
all 208 controls without skips. Its source-independent package fixture uses a
local Git remote; it does not publish code or alter the user environment.

Package smoke passed with real Go/Rust tools and synthetic review/host protocols.
Its external version-only stub returns Codex 0.167.2 solely for package protocol
setup. At that checkpoint, actual Codex 0.169.0 remained unsupported. No paid model request or actual
native-host qualification occurred. Both baselines remain unchanged. All 254 local
document links and anchors passed, as did `git diff --check`.

Installed runtime hashes and regression logs are retained at
`/Users/jackal-work/Developer/.wbc-evaluations/hosted-update-20261116-01`.
Package smoke evidence is retained at
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-1o97k1xj`.
Its tested wheel SHA-256 is
`1f85ad28f5797a3935c10c6bd93344ea174469c0fb90a84029957b6f8bb2205f`.
Later verification prose changes package metadata bytes, not the tested runtime.
The updater uses the existing private GitHub host; no public publication,
visibility change, release tag, or new hosting service is part of this change.

## Codex 0.169.0 compatibility

The user requested support for the installed 0.169.0 host. Before runtime changes,
exported its experimental app-server schemas and exercised the installed adapter
with the real host and a loopback scripted provider. The external native home
contains no copied credentials. The normal native UI approved only the disposable
projects and their exact hooks. No native trust hashes were written by scripts.
The version gate was not bypassed in the product. Experimental hook definitions
were staged directly in the disposable roots from the existing configuration
function, then reviewed through the native UI.

Nine native controls passed: one native shell/transport interruption trial, then
Go and Rust trials for the two-continuation ceiling, unchanged-source handling,
active checker interruption with child cleanup, and stale-result suppression.
Real language checks established the failure fixtures. The existing native helper
oracles confirmed results and unrelated sentinel survival. No paid model call ran.
This qualifies deterministic lifecycle compatibility, not real-model receipt,
interpretation, general semantic accuracy, or full policy acceptance on 0.169.0.
The 0.167.2 D4 evidence remains separate and unchanged.

Two unsuccessful preparation/control attempts remain in the evidence. A one-request
transport limit interrupted before the first shell command; the planned three-request
control passed. The original repair manifest also froze mutable evidence state;
after the Go trial, Rust admission rejected that changed state before dispatch.
An external corrected manifest freezes fixture inputs, excluding mutable state.
The original manifest and rejection are retained. Neither issue required an
adapter change or a weaker native-result oracle.

The implementation only expands exact version admission, returns the inspected
version accurately, and updates support-limit text and packaged guidance. Unknown
versions and prereleases remain blocked. Existing hook definitions and lifecycle
logic stay unchanged. At that checkpoint, a changed packaged skill required owned
removal and reinstall for projects that already installed the earlier skill.
No project integration or host trust is silently migrated.

Evidence and schemas are retained at
`/Users/jackal-work/Developer/.wbc-evaluations/codex-0169-20261116-01`.
Source and installed-wheel suites each passed all 210 tests without skips,
including real Go/Rust controls and exact-version admission regressions. Package
smoke passed against the actual 0.169.0 version query, without a version stub.
Its reviewer and injected hook checks remain synthetic protocol controls; the
nine actual native trials above provide separate lifecycle evidence. Both language
baselines remain byte-identical. All 254 local links and anchors passed, as did
`git diff --check`.

The native summary is `native-verification.json` under the evidence root. Installed
runtime hashes and logs are in its `installed/verification.json`. Package smoke
is retained at
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-_22xuta5`.
The tested wheel SHA-256 is
`702a5270d122a6aeb1baa1da9d83f0cff75ab7d387f55a4890263a3a71805774`.
Later verification prose changes package metadata, not tested runtime behavior.

## Owned integration refresh

The user approved scoped refresh for both existing and new repos. `wbc update`
updates only the package. Repeating `install` refreshes unchanged owned skills and
existing owned hooks using the original bindings. First-time hooks still require
`--host codex`. Doctor reports available updates without applying them. Conflicts,
project policy, evidence, usage, and native trust remain preserved.

Before runtime edits, an external experiment reproduced the old skill-template
rejection. It then tested the existing hard-link mechanism across journal-only,
unlinked-target, and published-target interruptions. All three resumed with the
old bytes retained by their witness. A fourth control placed a foreign target in
the publication gap; it was preserved. Evidence is retained at
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-refresh-experiment-wlz0_9h_`.

The implementation reuses the ownership journal and publication operations. One
shared refresh function handles skills and hooks. It retains old and proposed
identities until commit. It does not add a repo registry or automatic migration.
Refresh is recoverable, not atomic; active work must finish first. An interrupted
operation can leave a path absent until install resumes. Skill and hook refreshes
are separate, so a conflict can leave a partial but recoverable update.

Source and installed-wheel suites each passed all 217 tests without skips,
including real Go/Rust checks. The focused refresh controls exercise six crash
points with both resume and uninstall, unchanged-file identity, user edits,
permission changes, foreign replacements, lost or replaced witnesses, partial
stages, and publication collisions. Final review added a control that rejects a
replaced previous witness when the public path is absent. Both baseline files
remain unchanged.

The installed upgrade trial used the prior `fee7ede` package and the candidate
wheel in separate environments. For both Go and Rust, doctor reported both
outdated templates without mutation. Plain install refreshed skills and existing
hooks, including their changed runtime paths. Repeated install retained both file
identities. Full language checks and owned removal passed. Existing policy,
retained state, and unrelated native configuration remained unchanged. No native
trust was granted and no host session or model request was started.

Package smoke passed with real language tools, actual Codex 0.169.0 version
inspection, and synthetic reviewer/host protocols. This installer change does
not expand native lifecycle or semantic qualification. All 253 local links and
anchors passed, as did `git diff --check`.

Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/integration-refresh-20261116-01`.
`old-runtime-provenance.json` binds the previous installed package to its commit.
`upgrade-trial/verification.json` records the two-language trial, and
`installed/verification.json` records the candidate runtime hashes and regressions.
Final package smoke is retained at
`/var/folders/_m/x0xkrtx54zdf3c94cd1ml04w0000gn/T/wbc-package-smoke-uzzm3462`.
Its tested wheel SHA-256 is
`7333d0d92823299bd2ba34432f0b4f964358bf9e79c37f0519739149c7634f13`.
Later verification prose changes package metadata, not the tested runtime.

## Documentation alignment after integration refresh

Scanned all active Markdown guidance for package updates, repo refresh, ownership,
recovery, and Codex support. The PRD already matches the implemented scope. Aligned
the README, contributor guide, changelog, architecture, maintenance status, test
navigation, and packaged skill. Package maintenance and scoped repo operations
have separate command forms. Completed maintenance work is no longer described
as pending. Historical checkpoint results and archive contents remain unchanged.

This pass changes documentation only. It does not change Python runtime, baseline
rules, hook definitions, or qualification scope. The packaged skill text changes;
existing repo copies can receive it through the documented scoped install refresh.
All 266 local links and anchors passed, including archive links. All 15 focused
project-skill and integration-refresh tests passed. `git diff --check` passed.
No full regression suite, language-tool trial, native-host trial, or model call
was rerun for this documentation-only pass. Prior runtime evidence remains
recorded in the implementation checkpoints above.


## Test-quality assessment 2026-11-17

Assessed pstack-inspired guidance against the existing WBC responsibilities and
language baselines. `TEST-01` already requires independent expectations and
meaningful defect detection. `TEST-02` covers isolation, representative boundaries,
and execution evidence. The concrete question was whether added instructions
improve weak-test detection and repair beyond that existing guidance.

Two external experiments used `gpt-6.1-sol` with medium reasoning, the complete
language baselines, a Go port parser, and a Rust transfer ledger. Each task had
seven seeded defects and an allowed error-wording variant. Writers and reviewers
had no tools. The controller ran Go and Rust checks on disposable projects.
Repairs used fresh contexts, not a resumed coding-agent session. Review prompts
had no full WBC checker receipts; they were not full-policy product reviews.

The first pilot retained an unsuccessful Rust artifact that omitted the `fn`
keyword. The follow-up supplied its actual compiler output to a writer. The repair
changed only that syntax, passed the reference and allowed variant, and detected
all seven defects. The initial failure remains recorded. It was an executability
failure, not evidence of shallow assertions.

| Follow-up comparison | Observed result |
| --- | --- |
| Weak Go, current review and repair | Supported boundary findings; detection improved from 3/7 to 7/7. |
| Weak Go, added reviewer instructions and repair | Same measured improvement; no incremental benefit observed. |
| Strong Go, both reviewer prompts | Both passed source-level assertion quality. |
| Weak Rust, current review and repair | Found missing unchanged-state assertions after errors and boundary gaps; detection improved from 3/7 to 7/7. |
| Weak Rust, added reviewer instructions | Timed out without an assessment; no repair dispatched. |
| Strong Rust, both reviewer prompts | Not dispatched after the incomplete receipt. |

All repaired suites passed the reference and allowed variant. Every measured
fault rejection was an assertion failure, not a compiler error. All five completed
reviews retained `TEST-02` as unknown because they received no execution receipts.
Required rule rows, response identities, and citation ranges passed structural
checks. This does not prove all semantic judgments correct. The follow-up ran
72 native checks. The controller selected faults and judged findings; there was
no independent human adjudication or repeated sampling.

The first campaign stopped at its declared token admission limit. The user then
removed the aggregate token ceiling for the follow-up. This experiment choice
did not change WBC's product admission controls. Nine follow-up model calls
completed. A tenth reached its 240-second deadline with one start receipt and no
completion receipt. Process cleanup completed. The receipt-integrity rule stopped
later calls; no automatic retry occurred. The remaining three planned calls were
not dispatched. This stop was not caused by a token ceiling.

Known usage is 201,394 tokens for the first pilot and 189,179 for the follow-up:
390,573 combined, plus the unknown timed-out request. This is a lower bound, not
a complete total. The follow-up had no configured aggregate budget ceiling;
account credit balance was unavailable. Missing token counters do not mean free
execution. The temporary authentication reference was removed.

Decision: retain the current baseline and thin usage skill. The completed cases
support the usefulness of existing review on these fixtures. They do not justify
an extra test-quality skill, reviewer change, CLI operation, or mandatory mutation
step. The matched Go comparison shows no measured gain; the Rust comparison is
incomplete. Project verification and history-led correction skills remain untested
candidates. Small synthetic tasks and correct explicit contracts do not establish
general quality gains or model reliability on real projects.

Evidence remains outside the product tree:

- `/Users/jackal-work/Developer/.wbc-evaluations/test-quality-20261117-01`
- `/Users/jackal-work/Developer/.wbc-evaluations/test-quality-20261117-02`
- `/Users/jackal-work/Developer/research/video-study-2026-11-16/test-quality-followup-20261117.md`

The follow-up verified all 246 original evidence hashes and its frozen inputs.
Its 203-entry evidence manifest includes the report and retained follow-up
receipts. These local paths are evidence locations, not portable clone contents.
No product runtime, baseline, packaged skill, or support qualification changed.

Documentation synchronization passed all 269 local links and anchors and
`git diff --check`. This pass changes only the three current product references.
No runtime tests, language checks, or paid model calls were rerun for this
documentation-only change.


## Real-case and verification-guidance assessment

The durable [historical-case runner](../../tests/real_case_assessment.py) exercises
existing `TEST-01` and `TEST-02` duties without model calls or runtime changes.
It pins public upstream fixes, preserves their faulty parents, and records the
plan and inputs before execution. Generated checkouts and evidence stay outside
WBC. Historical test authorship is not established as AI-generated.

| Case | Historical tests | Focused contract checks |
| --- | --- | --- |
| Go UUIDv6 timestamp encoding and decoding, google/uuid fix `53dda83` | Passed before and after the fix. | Independent RFC 9562 vector checks failed before and passed after. Partial encoder-only and decoder-only fixes were also rejected. |
| Rust UUIDv7 ordering, uuid-rs/uuid fix `4639d67` | The selected library/v7 scope passed: 77 tests before, 78 after. | Public API ordering regression failed before and passed after. |

A researcher-authored verification recipe then selected the Go checks by name.
After a test rename, its command still exited zero but ran no intended tests.
A guard requiring the expected test-pass events rejected that stale recipe.
Updating the selector and expected names restored successful execution. This
checks selector drift only; it cannot prove that unchanged test names retain
meaningful assertions. No generated skill, browser journey, or persistence driver
was evaluated.

The first attempt shared a Cargo target directory across archived snapshots. Its
fixed-version run reused the old artifact and ran only 77 tests. That contaminated
attempt is retained. Separate target directories resolved the problem; all 13
controls were rerun and matched expectations. WBC's existing native Rust action
path already isolates target directories. This was an experiment-helper defect,
not a demonstrated WBC runtime defect. The source inspection does not requalify
WBC's native host support.

The selected commands ran with Go 1.27.3, Rust/Cargo 1.99.1, and Python 3.12.16 on
macOS arm64. Expected failures were assertion failures, not compilation failures.
Cargo dependencies and its generated lock file are retained. These checks do not
reproduce every historical toolchain, feature, or platform. Cases were chosen with
knowledge of the upstream fixes; no blind reviewer comparison or incremental
skill benefit was measured.

Exact-session receipt inspection recovered no completion event, thread record,
or matching isolated log row for the previous timeout. Usage remains unknown.
The earlier known total remains 390,573 tokens plus the unknown request. This
assessment made zero new model calls and did not reopen the blocked campaign.

Evidence is retained under
`/Users/jackal-work/Developer/.wbc-evaluations/real-case-assessment-20261117-01`.
`trial/` preserves the contaminated attempt; `trial-isolated/` holds the corrected
plan, inputs, receipts, guide controls, and results. All 1,374 original-attempt and
323 isolated-run manifest entries were verified. The isolated runner hash matches
the durable definition. The external research report is
`/Users/jackal-work/Developer/research/video-study-2026-11-16/real-case-assessment-20261117.md`.

Decision: retain current rules, the thin usage skill, and normal project test
runners. Use these real defects as future calibration cases. Do not add a new
skill, generic mutation service, or verification platform from these results.
The next product decision needs measured benefit beyond the current review path.

The durable runner was verified by the 13 real-language controls above. All 274
local links and anchors and `git diff --check` passed after documentation updates.
No WBC runtime or packaged skill changed, so the full product regression suite
was not rerun. The experiment records do not replace prior product qualification.


## Assertion drift and WBC acceptance controls

Extended the [historical-case runner](../../tests/real_case_assessment.py) with an
opt-in `--assertion-drift-only` mode. Four Go controls retain the same test names
while replacing the independent timestamp assertions with positive-time and
version/variant checks. Both weak tests run and pass on the faulty and fixed
implementations. Strong assertions fail the faulty implementation and pass the
fix. All four outcomes match the plan. This is authored weakening, not observed
agent behavior or a measured reviewer result.

Four actual WBC CLI controls then use one scratch project and one external state:

| Control | Exit | Freshness | Full policy acceptance |
| --- | --- | --- | --- |
| Full check with strong assertions and faulty source | 1 | Current | Failed; other obligations remain incomplete. |
| Status after changing only test assertions | 2 | Stale | Incomplete. |
| Full check with weak assertions and the same faulty source | 0 | Current | Incomplete. |
| Status after the new full check | 2 | Current | Incomplete. |

The scratch source was formatted before the first check. Input hashes confirm
that only the test file changed during the sequence. All eight expanded controls
matched expectations. The old four-control run remains unchanged. No reviewer or
native coding-host trial ran. No product runtime, baseline, or packaged skill
changed. Successful execution and freshness remain distinct from assertion
quality; this trial does not establish that the reviewer will detect the gap.

Decision: keep existing rules and acceptance semantics. A named-test guard is a
project-specific aid for selector drift, not a universal quality check. Reuse
existing project contract inputs where relevant. An extra skill or reviewer
instruction needs measured benefit against current review; no such benefit was
measured in this study. Verification-skill generation and maintenance remain
separate, unmeasured capabilities.

Evidence roots are
`/Users/jackal-work/Developer/.wbc-evaluations/assertion-drift-20261117-01` and
`/Users/jackal-work/Developer/.wbc-evaluations/assertion-drift-20261117-02`.
The external decision report is
`/Users/jackal-work/Developer/research/video-study-2026-11-16/wbc-assessment-decision-20261117.md`.
Both runs made zero model calls. Prior known usage remains 390,573 tokens plus the
unresolved request. The paid campaign was not reopened or reset.

Verified all 143 first-run and 607 expanded-run manifest entries and both runner
identities. All 278 repository links and anchors, the external report's local
links, the runner help command, and `git diff --check` passed. The actual WBC
checks showed format/vet passing in both states; tests/race failed with strong
assertions and passed with weak assertions. Semantic status stayed `not_run`.
The unchanged product runtime did not receive another full regression-suite run.


## Real-case blind reviewer trial

Status: Stopped with partial results on 2026-11-17 after a new incomplete receipt.
This is a focused prompt experiment, not full WBC policy acceptance or native-host
qualification.

After the user approved proceeding with the recommendation, receipt recovery
again found no matching completion event. The new research campaign explicitly
permits admission with the single identified legacy unknown request. Its old
ledger and closed campaign remain unchanged and hash-bound. New-trial observed
usage stays separate from the incomplete combined total. No WBC product
admission rule changes. The user-requested absence of an aggregate experimental
token ceiling remains in effect. The trial has at most twelve calls, a 600-second
per-call deadline, no automatic retries, and a stop for any new incomplete usage.

Four neutral packets compare two suites for each real Go/Rust case. They contain
relevant source excerpts, complete candidate test files, confirmed contracts,
all language obligations, and actual passing-run evidence. The reviewer does not
receive faulty revisions, fix history, outcome labels, or expected findings.
The controller knows the cases, and public case familiarity cannot be excluded.
Reference suites cover selected faults; a valid additional gap is not automatically
a false positive. Missing full-project evidence must remain unknown.

Eight native fixture controls passed before dispatch. Source-packet range and
history checks passed. Four protocol controls preserve tool events, unrelated
errors, and malformed events while filtering only the exact known host notice.
A preflight excerpt correction and repair-selector correction were retained and
refrozen before any model call. The current reviewer is tested before extra
instructions. Supported findings can lead to fresh repair and native validation;
missing source can be tested by adding only that source to a fresh review.

Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/blind-review-20261117-01`.
The external report is
`/Users/jackal-work/Developer/research/video-study-2026-11-16/blind-review-assessment-20261117.md`.
Two calls completed. The Go weak-suite review correctly identified that positive
time and version/variant checks miss exact timestamp representation. The Rust
reference-suite review found a separate omission: identical repeated clock
samples. Three native controls confirmed that the reference suite misses a
counter fault limited to repeated samples, while a repeated-clock test rejects
that fault and passes correct code. This is a supported additional gap, not an
automatic false positive because the suite was labeled reference.

The Go review kept test isolation unknown because SetNodeID's side effects were
not supplied. Source inspection and two native controls then confirmed that the
candidate cleanup leaks the node-interface label; restoring it passes the control.
This finding was established by the controller, not claimed by the reviewer from
missing source. The source-context comparison was prepared but not dispatched.

The third call, Rust weak-suite review, timed out at 600 seconds. It emitted an
acknowledgement, not a final assessment, and has one start receipt without a
completion receipt. Owned-process cleanup completed. The cause remains unknown.
The new trial stopped under its declared rule. The old exception did not cover
this new unknown. The remaining Go reference review, context comparison, added
method comparisons, and agent repairs were not run. No automatic retry occurred.

Known new usage is 52,122 tokens across the two complete calls. Known combined
usage is 442,695 tokens plus two unresolved requests. The complete total remains
unknown; absent counters are not zero usage. There is no aggregate experimental
token ceiling. WBC product admission remains unchanged.

Both completed reports passed rule-inventory, identity, and citation-range audits.
The [durable follow-up controls](../../tests/real_case_review_controls.py) repeated
all five native checks successfully. Initial fixture controls, exploratory
follow-ups, and that durable rerun total eighteen native command executions.
No WBC runtime, baseline, packaged skill, or semantic support qualification changed.
The two findings support current review in these cases, not a general accuracy
claim or a measured benefit from new skill instructions. Resolve completion and
receipt reliability before another paid comparison.

The final audit verified frozen inputs, original campaign evidence, request and
citation structure, and removal of the temporary authentication reference.
All 284 repository links and anchors, external report links, and
`git diff --check` passed. The five real-language follow-up controls passed in
the durable runner. Product runtime did not change; its full regression suite
was not rerun for this research-and-documentation change.


## Reviewer transport and receipt assessment

The opt-in [transport probe](../../tests/review_transport_probe.py) ran nine cases
through actual Codex 0.169.0 and the existing reviewer receipt collector. A
loopback-only provider returned synthetic Responses events. It rejected
Authorization headers, forwarded no requests, and performed no inference. Normal
hook trust was reused without copying or writing trust hashes. No authentication
file or reference was present. Profile configuration remained unchanged.

| Provider behavior | Observed result after exact-notice adjudication |
| --- | --- |
| Final completion with usage | One request, matching Pre/Post receipts, synthetic usage complete, JSON available. |
| Commentary followed by final completion | Same complete result. |
| Commentary-only completion | Complete synthetic usage, non-JSON result; no automatic next HTTP request. |
| Commentary or final text without a terminal event | Timeout, one Pre and no Post, unknown usage. |
| Connection closes without completion | Failed turn and unusable failure usage; unknown usage. |
| Completed JSON without usage | JSON present but usage unknown. |
| HTTP 503 then configured successful retry | Two HTTP attempts, one logical Pre/Post pair, complete synthetic usage. |
| Incomplete stream then configured successful retry | Two Pre/Post pairs; the first missing usage keeps the whole call incomplete. |

The nine cases made eleven local HTTP attempts. All owned processes and servers
were cleaned up. Synthetic token values are fixture data, not paid usage. These
controls do not establish live provider retry defaults or failed-request billing.
Native hook counts do not necessarily equal HTTP attempt counts.

The incomplete-stream cases reproduce the observable live-timeout pattern. They
do not distinguish a live provider stall from network loss or a native-host
failure. A longer deadline or cleanup grace does not reconstruct missing usage.
No historical unknown request was recovered and no paid comparison was resumed.

A separate compatibility issue is confirmed: the raw parser classifies the known
Codex multi-agent deprecation notice as prohibited tool use, even when the fixture
sent no tool call and the response completed correctly. It can then describe the
response as a discarded late result despite normal completion. A preamble before
a timeout is also not proof that a final assessment arrived late. The existing
research adapter removes only that exact notice and retains raw evidence; the
product parser remains unchanged.

Candidate scope: recognize only a verified host advisory, preserve it in evidence,
retain rejection of unrelated errors and tool activity, and distinguish protocol
rejection from late final output. Removing the deprecated host setting is another
option only after verifying supported-version tool disabling. Neither option is
implemented or qualified here. Missing usage must remain unknown.

Evidence roots are
`/Users/jackal-work/Developer/.wbc-evaluations/review-transport-20261117-01`,
`/Users/jackal-work/Developer/.wbc-evaluations/review-transport-20261117-02`, and
`/Users/jackal-work/Developer/.wbc-evaluations/review-transport-20261117-03`.
Earlier runner versions are retained with the first two roots. The external report
is `/Users/jackal-work/Developer/research/video-study-2026-11-16/review-transport-assessment-20261117.md`.
This assessment adds zero paid calls. Known paid usage remains 442,695 tokens plus
two unresolved requests. Product runtime, rules, skills, and admission did not change.

Verification checked all nine captured outcomes, eleven local requests, unchanged
profile identities, and the prior blind-review evidence manifest. All 289 local
links and anchors and `git diff --check` passed. Product runtime did not change;
its full regression suite was not rerun for this probe-and-documentation change.

## Reviewer host advisory and diagnostic fix

The user approved the narrow fix identified by the transport assessment. It meets
the PRD requirement to distinguish execution, semantics, and usage and to explain
the actual limiting condition. The parser now recognizes only the exact observed
Codex multi-agent deprecation advisory in its inspected event shape. Raw evidence
is retained. Other errors and tool activity still reject semantic output.

Diagnostics distinguish event-protocol rejection, nonzero exit, missing turn
completion, and a stopped non-JSON response. JSON output after a cutoff still
cannot supply a current semantic finding. The fix changes no host flags, trust,
retry policy, deadline, allowance, receipt reconciliation, rules, or skills.
Missing usage remains unknown. Historical results remain historical after the
runtime hash changes.

Three new regression methods cover the accepted advisory, altered and misplaced
advisories, additional tool/error events, missing completion, and execution
failure diagnostics. Running these controls against the previous parser produced
nine assertion failures and no setup errors. This establishes that the new controls
expose the confirmed defects.

Fresh verification evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/reviewer-parser-fix-20261117-01`.
The native loopback controls use synthetic responses without inference. They do
not establish semantic accuracy, the cause of the live stalls, or full native
lifecycle qualification. No paid campaign is resumed and no release is published.

The nine fresh Codex 0.169.0 loopback cases made eleven local HTTP attempts. Raw
parser results now match the research-adjudicated results in every case, without
removing events. Successful completions yield JSON; failed streams and missing
usage remain incomplete. All owned processes were cleaned up, profile identities
were unchanged, and no authentication reference remained. No paid inference ran.

The first regression run exposed an incorrect new test fixture: it supplied a
valid Post receipt while expecting unknown usage. The fixture now omits that
receipt. The original failure log is retained. Receipt reconciliation was not
changed to satisfy the test.

The final full suite passed all 220 tests without skips with `WBC_NATIVE_TESTS=1`,
including real Go/Rust checks and the new regressions. All 290 local document links
and anchors and `git diff --check` passed. The evidence manifest retains both
failed and successful controls. This source fix does not replace the accepted
release artifact or expand native lifecycle qualification.

## Methodology adoption decision

The user requested continued assessment up to the decision to incorporate a change
into WBC. This checkpoint adds no product behavior. It closes the offline ownership
assessment and prepares the remaining semantic comparison without paid dispatch.

### Check the experiment before changing the product

The focused Go review packet omitted `node.go`. The reviewer correctly left the
setter's side effects unknown. That does not establish a defect in WBC's normal
material builder, which receives the full current snapshot.

A new scratch checkout reused the pinned google/uuid fix, the weak candidate tests,
and the independent contract. The first full check rejected historical source
formatting under the current Go formatter. That failed attempt is retained. A
second fresh checkout normalized Go formatting before running the same assessment.
No upstream checkout or product source was edited.

Six offline controls matched expectations:

1. Full deterministic Go checks passed, including test and race runs.
2. Normal review material included the complete `node.go` setter and its label
   side effect, plus the complete declared contract.
3. All 30 Go obligations remained in the request; 34 source files were delivered.
4. An insufficient material allowance rejected the request instead of truncating it.
5. Editing only the contract made retained evidence stale.
6. Deleting the declared contract blocked `prepare` with a concrete missing-file gap.

No reviewer ran. Material presence does not prove model comprehension. Full-root
WBC review and the selected-suite research packet also have different scopes.
The result removes one proposed reason to add a WBC context-loading mechanism.

Evidence roots are
`/Users/jackal-work/Developer/.wbc-evaluations/wbc-context-assessment-20261117-01`
and `/Users/jackal-work/Developer/.wbc-evaluations/wbc-context-assessment-20261117-02`.
The latter retains the comparison protocol, source identities, and ownership
assessment. Both roots preserve their inputs, commands, outcomes, and manifests.

### Responsibility and adoption assessment

The pstack source was reread at pinned commit
`bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7`. These files are comparison material,
not instructions to execute their workflows in WBC.

| Method | Existing support and gap | Recommended owner and disposition |
| --- | --- | --- |
| Independent test expectations and meaningful faults | TEST-01 already requires these; selected current reviews found supported gaps. No incremental guidance benefit is established. | Coding agent writes and repairs tests. WBC retains the rule and explicit semantic assessment. Do not add another rule. |
| Isolated tests and real boundaries | TEST-02 already requires these. A native control confirmed incomplete cleanup in a reference suite. | Project test runners and coding agent own execution and repair. WBC reports supported findings and unknowns. |
| `correct` | Its source groups a mistake class after two occurrences, prefers structural enforcement, and is explicitly invoked. Recurrence has not been established in a selected adoption project here. | Project owner and coding agent select real incidents and implement constraints. Do not add a WBC history scanner, repair scheduler, or exception system. |
| `create-verification-skill` | It discovers existing drivers, generates project instructions, and proves one mapped feature live. Library assertion controls do not measure an application discovery gap. | Keep with the project and its existing driver. Defer a WBC generator or bundled generic skill. |
| `maintain-verification-skill` | It requires source and live coverage and limits edits to verification assets. No target application map was selected in this assessment. | Project maintenance task. WBC should not own its scheduling, agents, live sessions, or PR lifecycle. |
| Feature map | A useful index can name expected behavior and executable entry points. Names and successful runs do not establish assertion quality. | Use only for a demonstrated discovery gap. Prefer links to executable checks over copied procedures. |
| Evidence freshness | WBC invalidates changed source, tests, contracts, and runtime. It does not prove unchanged assertions are adequate. | Keep the existing WBC contract. Project owners maintain the intended behavior. |

Do not copy pstack wholesale. Its line-level exception approval and expiry recipe
is not WBC's explicit whole-language scoped-exception contract. Its parallel
maintenance workflow is not a WBC responsibility. Reading these skills does not
authorize their suggested product repairs or PR creation.

### Critical checks on the recommendation

| Question | Evidence-based answer |
| --- | --- |
| Does a large passing suite prove important defects are detected? | No. The historical and assertion-drift controls provide counterexamples. |
| Does a reference suite deserve an automatic pass? | No. The repeated-clock and cleanup controls found additional supported gaps. |
| Did missing source prove WBC needs a new context mechanism? | No. The normal material path includes the omitted setter. The focused packet was narrower. |
| Does the presence of a skill prove an agent uses it? | No. A reviewer prompt experiment does not measure skill discovery or coding-agent behavior. |
| Can more guidance be credited when more source was also supplied? | No. Context must stay equal within a comparison. |
| Can a passing new test prove the model repaired the defect? | No. Require valid behavior to pass and the held-out defect to fail through assertions; setup and compile errors are separate. |
| Did the parser fix recover the missing paid usage or identify the live stall? | No. Both unknown requests remain unresolved. |

### Remaining comparison, prepared only

The external `remaining-comparison-plan.json` fixes the variables and score rules.
All comparable Go packets must include the setter source. Preserve the full
baseline, independent contract, neutral IDs, and successful selected execution
receipts. Do not compare the old excerpt-only result with a new context-complete
result as evidence of instruction benefit.

Run current instructions first. Only a supported miss with adequate context
justifies an added-method comparison. Keep repair in a separate fresh writer
context and test correct and faulty implementations. Count unsupported findings,
missed defects, valid behavior rejected, setup failures, repair outcomes, elapsed
time, and known versus complete usage. Repeat an apparent improvement before
adoption; selected cases cannot establish a general accuracy rate.

A coding-agent skill needs a separate discovery-and-use trial. Pasting its text
into an independent reviewer measures a different intervention. A verification
skill needs a real project with a demonstrated navigation or driver gap. Neither
benefit can be inferred from the current library cases.

This protocol is not permission to resume a stopped campaign. There is no aggregate
research token ceiling, but both unknown usage records remain unknown. No new
paid request, retry, ledger reset, or admission exception occurred here.

### Adoption proposal and later correction

This section retains the proposal considered at that checkpoint. After the user
asked which added values were actually proved, the recommendation was corrected:
do not adopt the skill clarification without evidence of a useful gap. The text
below describes the unimplemented candidate, not an approved or recommended change.

Recommend no new WBC CLI command, baseline rule, skill suite, feature-map generator,
or verification scheduler. Keep the confirmed parser fix and the existing
calibration controls.

The only product edit considered was an optional short clarification in the existing
`wbc/skills/wbc/SKILL.md`, under acting on current evidence. Its scope would be:

- On behavior or test changes, locate the confirmed intended behavior before
  treating an assertion as sufficient. Use existing declared contracts when relevant.
- Apply TEST-01 and TEST-02 from `prepare`; do not duplicate their definitions or
  add an independent rule list to the skill.
- When assertion quality is in doubt, identify a meaningful defect the test should
  detect. Use an existing regression or a targeted counterexample when justified;
  do not require mutation testing for every change.
- Reuse the project's executable checks. Distinguish a test failure from a setup
  failure and retain the actual scope and unverified parts in the completion report.
- Leave missing intent or unavailable evidence as a gap. Do not invent requirements,
  weaken expected behavior, or bypass review admission to make the task pass.

This is a point-of-use explanation of existing duties, not a demonstrated quality
gain or a necessary fix to the baseline. Its usability benefit was not measured.
Keep the current skill unchanged. A decision to adopt it should follow an observed
discovery or usage gap and a suitable comparison, not a preference inferred from
these deterministic controls.

If approved, use the existing skill ownership and refresh path. Review the wording
against both complete baselines, check owned-file refresh behavior, and preserve
host qualification limits. No new installer catalog or automatic invocation is
needed. The wording and product change remain unimplemented at this checkpoint.

Verification: the six offline material/freshness controls passed after the retained
formatting correction. Format, vet, tests, and race checks passed on the scratch
Go project. Full policy acceptance remained incomplete because no semantic review
ran. All 291 local links and anchors and `git diff --check` passed. The prior
940-file blind-review manifest was unchanged. Product runtime and skill bytes did
not change, so the 220-test product suite was not repeated for this assessment.
Known paid usage remains 442,695 tokens plus two unresolved requests.

## Review-to-repair preflight

The user requested continued assessment before any decision to incorporate new
behavior into WBC. The next useful question is whether existing WBC review can
produce supported findings that a fresh repair writer turns into effective tests.
A comparison of extra guidance is conditional on a confirmed failure in that path.

A Go-only trial is prepared outside the product tree. It uses the pinned UUIDv6
historical case and weak assertions from the earlier study. The fresh review input
comes from WBC's normal full-root material builder after real deterministic checks.
It contains the complete current source, declared independent contract, all 30 Go
rules, and actual check evidence. The old focused review report is not supplied as
a new model result. Historical faults and scoring controls stay outside the review
input.

The planned model work has two calls: a fresh review, then a fresh repair only if
supported test findings survive citation and counterexample checks. Repair may
change only the candidate test file. The controller runs the output on correct
and historical faulty implementations, preserves production hashes, and inspects
failure causes. Valid behavior must pass. The historical defect must fail through
relevant assertions. A syntax error, environment failure, or unconditional failure
cannot establish a successful repair. Additional findings remain separate.

This is a bounded review-to-repair experiment. It does not measure native skill
selection, the whole coding-agent lifecycle, or a general repair success rate.
The controller-authored preflight variants are evaluator checks, not model outputs.

The existing usage block is unchanged. A separate research exception was explicitly
requested for this two-call trial: preserve both old unknowns, no aggregate token
ceiling, 600 seconds per call, and stop at any new incomplete usage. No such new
exception is assumed from a generic instruction to continue. Without receipt
recovery or that explicit decision, paid work remains unrun. Product admission is
not part of the proposed exception.

Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/review-repair-preflight-20261117-01`.
No product runtime, baseline, or skill is changed by this preparation.

Preflight verification completed eight native executions: weak tests passed both
implementations; strong tests passed correct code and failed the historical defect
through timestamp and encoding assertions; syntax-invalid tests failed to build
on both; unconditional failures failed on both. Only the strong variant qualified
for the intended assertion-based result. Production Go hashes remained unchanged
within each scoring run. The separate full-project preparation passed format, vet,
tests, and race checks and retained all 30 rules. No model call ran.

The previous blind-review and context-assessment manifests remained unchanged.
All 292 local links and anchors and `git diff --check` passed. Product code and skill
bytes did not change, so the full product suite was not repeated. The new evidence
manifest retains the controller inputs, native receipts, prepared review request,
and repair-input template. Live review and model-generated repair remain unrun.

## Authorized live review-to-repair trial

The user explicitly approved research usage and instructed the assessment not to
stop because usage is unknown. This supersedes the preflight's pending research
exception and its proposed stop on a new unknown. The exception applies to this
assessment only. Preserve every historical and new receipt, retain nullable complete
usage, and report known counters separately. Product admission rules remain unchanged.
No aggregate research token ceiling applies. The trial uses a 600-second process
limit per call; unusable responses cannot supply findings or a repair result.

The new trial starts with the prepared full-source Go review, then a fresh test
repair using only adjudicated supported findings. Native scoring runs the repaired
tests on correct and historical faulty implementations. Failed setup, invalid
reports, and unsupported findings remain separate from semantic success.

Evidence and the explicit authorization are retained at
`/Users/jackal-work/Developer/.wbc-evaluations/review-repair-live-20261117-01`.
This trial does not install a skill, modify a baseline, or change product behavior.

The first full-source review completed with all 30 rows structurally valid and
complete usage. It found the intended TEST-01 weakness: positive time and correct
version/variant do not prove the independent timestamp vector. The controller
adjudicated that finding against retained faulty/fixed native controls. Other
whole-root findings were retained but were not counted as validated test-repair
benefits or repaired outside the selected file.

The fresh writer received that supported finding, the unchanged full source,
contract, and complete language baseline. It did not receive the expected patch
or historical faulty implementation. Its generated tests passed current code and
failed both decoding and encoding assertions on the historical defect. Production
hashes stayed unchanged. This supports a narrow existing review-to-repair path;
it does not establish a general repair rate or added-skill benefit.

A separate known gap remained: the initial full-source reviewer did not report the
candidate test's node-label cleanup leak. The generated repair retained that leak.
A native child-test probe failed with the model repair and passed after a separate
controller-authored restoration. That restoration is not credited to the model.
The complete TEST-02 duty and full policy acceptance remain unproved.

This supported miss triggered a follow-up under the user's research authorization:
repeat the current prompt on identical inputs first. Only if the miss persists,
compare a narrow instruction to trace test-helper side effects and cleanup. Do not
supply the leaked field, target filename, expected finding, or repair patch. Keep
model, reasoning, full rule inventory, source, and schema fixed. This is a targeted
post-hoc comparison, not an unbiased benchmark or proof of general superiority.

The repeated current review used the exact same prompt bytes, model, reasoning,
schema, and request. It again found the timestamp assertion gap and now identified
the candidate's omitted node-label restoration with correct source citations.
Both reports were structurally valid. The independently reproduced cleanup control
supports this additional finding. The initial miss and successful repeat show
variation on this case; they do not measure an error rate or justify an automatic
second review in WBC.

The conditional added-instruction arm was not dispatched because the unchanged
repeat found the gap. No extra skill, reviewer wording, or baseline rule is credited
for that result. A second fresh repair writer receives both supported findings
against the original candidate source. It may repair only that file; findings
about other test files remain outside its scope.

### Completed result and product decision

| Stage | Observed outcome |
| --- | --- |
| Current review, first call | Supported timestamp assertion finding; candidate node-label cleanup gap missed. |
| First fresh repair | Correct implementation passed; historical decoding and encoding defects failed through assertions. Cleanup probe still failed. |
| Identical current review, second call | Both timestamp and candidate cleanup gaps found with valid citations. |
| Second fresh repair | Correct implementation and cleanup probe passed; historical decoding and encoding defects still failed through assertions. |
| Added isolation instruction | Not dispatched; the unchanged reviewer found the gap on repeat. |

Seven native scoring executions ran in the live trial: two for the first model
repair, two for its cleanup comparison, and three for the second model repair.
All matched their recorded expectations. The controller-only restoration remains
separate from both model outputs. The second generated file restored the node label
without receiving that controller patch. Production source hashes stayed unchanged.

The new evidence supports existing review and supported-finding repair on this
selected Go case. It also shows a specific omission on the first review despite
adequate source, followed by detection on an identical repeat. No statistical error
rate, Rust repair result, full policy acceptance, native skill selection, general
quality improvement, or benefit from automatic repeat reviews is established.
The full-root reports include other findings outside the selected repair scope;
structural validation is not independent confirmation of all those findings.

Decision: keep the current skill, rule set, reviewer prompt, and CLI responsibilities.
Do not adopt the proposed skill clarification or a pstack-style suite from these
results. No new product change is ready for approval. Further research should
start from another concrete failure and a controlled comparison, not from a desire
to add a mechanism. The confirmed earlier parser fix remains valid and separate.

All four model calls completed with reconciled receipts: 83,367 tokens for the first
review, 49,825 for its repair, 84,143 for the identical review repeat, and 50,986 for
the second repair. New known usage is 268,321 tokens with no new unknown request.
Combined known usage is 711,016 tokens plus the two historical unresolved requests.
There is no aggregate research ceiling; a complete lifetime total remains unknown.
All owned process cleanup completed, diagnostic profile identities were unchanged,
and the temporary authentication reference was removed.

### Assessment closure

The user requested finalization. The assessment is closed with the product decision
above. Prepared but unrun instruction comparisons and application-verification
studies are deferred, not release blockers or approved work. The selected Go result
does not complete the earlier Rust comparison. Preserve those limits and all failed
or incomplete historical evidence.

The finalization updates current status only. No product source or skill changed.
Documentation links and anchors and `git diff --check` are checked before commit.
The prior runtime verification remains 220 passing tests; it is not rerun or
represented as a fresh suite result for this documentation-only closure.
