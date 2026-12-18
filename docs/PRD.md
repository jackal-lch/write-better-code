# Product requirements

Date: 2026-11-19

Status: Current product requirements. The operating method is finalized.
Implementation progress belongs to the [development plan](DEVELOPMENT-PLAN.md).
Technical responsibilities and result contracts belong to the
[architecture](ARCHITECTURE.md). Historical records are [archived](archive/README.md)
and do not add requirements.

## Purpose and scope

Help the user's existing coding agent follow declared engineering rules. The agent
owns implementation and repair. WBC supplies rules for each coding iteration,
current checks, and independent review on request. Go and Rust are the first packs.

Preserve all 30 Go and 21 Rust baseline obligations. Scheduling a semantic review
explicitly does not disable those obligations. A tool-only result cannot establish
full baseline conformance when required semantic evidence is missing.

## Repository structure rules

A new Go or Rust project can select a versioned repository structure ruleset
alongside its complete language baseline. The first use case is a new API
resource. The coding agent must be able to learn where its entry and test
belong before either file exists. One project selection must supply both the
guidance and the hard checks. The project owner selects the scope. The agent
can add helper files as the resource grows.

An agent that puts a resource in the wrong file must receive the expected
path, the observed location when known, and the evidence for the finding.
It must be able to repair the code and verify the result through the same CLI.
Show separate results for placement, test discovery, and the connection to the
selected build or router. The Go profile must reconcile direct routes with resource directories in both
directions. The Rust profile must do the same for active endpoint modules in
the selected Cargo library. Confirm that Rust compiles the entry as source
under the selected features. Discover a runnable integration test in the
selected member. Report a verified empty scope or the specific coverage gap.
File size, duplicated logic, and test effectiveness need separate evidence.
The first release target covers the component kinds and profiles qualified in the
[delivery plan](DEVELOPMENT-PLAN.md#repository-structure-refactor).

## Users and product outcome

The user works through an existing coding agent. WBC helps that agent discover
the applicable rules, execute current checks, request semantic review, and act
on supported findings. It does not replace the coding agent.

The first product supports built-in Go and Rust providers through one Python 3.12+
CLI. A qualified Codex integration adds native timing and delivery. Other agents
can call the CLI; their automatic integrations need separate qualification.
Installation must be scoped, reversible, and preserve unrelated user configuration.
It selects supported language rules; it does not launch or generate a project.
On first setup, the user can inspect and edit the default settings for the
selected language in the generated project policy. The coding agent reviews
changes in its session. Neither in-session nor explicit review requires project
reviewer settings or a WBC usage allowance.

Users must be able to update the WBC package from its official hosted source with
one command. Use the existing package installer and preserve the environment,
project policy, host trust, evidence, and usage. State which hosted channel is
used. Do not equate a package update with project acceptance or host qualification.
This responsibility does not include a registry service or release automation.

Package updates do not scan repos. Repeating installation in an existing repo
must refresh unchanged WBC-owned skills and existing owned hooks. New repos use
the current templates. Preserve user edits, unowned files, policy, evidence,
usage, and host trust. Report current templates, available updates, and conflicts.
Readiness inspection must not apply a refresh. Use existing ownership records;
do not add a global repo registry or silently approve changed hooks.

A user can prepare guidance, check the current code, request explicit semantic
review, and inspect current evidence and missing obligations. The agent owns
repair and evidence-backed rebuttal. A user must be able to distinguish a scoped
tool pass from full policy acceptance. The architecture defines the operations;
the development plan defines their delivery order.

The Codex 0.167.2 adapter is qualified within the development plan's D4 matrix
for separate Go and Rust roots. Actual native scripted controls establish timing,
continuation bounds, cancellation, owned cleanup, and stale suppression. Separate
real-model observations establish guidance receipt, finding interpretation,
same-agent repair, and fresh verification. Earlier failed campaign bounds and
unknown usage remain unchanged. Explicit CLI fallback is exercised; uninterrupted
compaction, untested host versions, remote/subagent lifecycle, and mixed-language
aggregate acceptance are not qualified. D4 completion is not release qualification
or full semantic acceptance. The development plan's
[final acceptance](archive/DEVELOPMENT-HISTORY.md#d4-final-acceptance-2026-11-12) records the
evidence and limits.

Codex 0.169.0 also supports the adapter's deterministic lifecycle for separate
Go and Rust roots. Actual native scripted trials verify timing, the continuation
limit, interruption, cleanup, and stale suppression. They do not establish
real-model receipt or interpretation on 0.169.0. Preserve this distinction in
readiness, user guidance, and support claims.

D1–D6 passed planner acceptance within their declared scopes. D6 delivers the
first versioned local release and controlled adoption rehearsals. Public
publication and real-project integration changes have not occurred.
Its [implementation record](archive/DEVELOPMENT-HISTORY.md#d6-implementation-2026-11-12)
separates release verification, historical model evidence, and planner acceptance.
The [support matrix](ARCHITECTURE.md#release-support-matrix) and
[opt-in procedure](ARCHITECTURE.md#controlled-opt-in-adoption) retain the scope
above. A rehearsal does not authorize a real project's integration change.

## Selected timing

| Point | Default action | Model use |
| --- | --- | --- |
| Start or resume | Deliver authoritative rules, scope, and the feedback contract | No reviewer call |
| Actual relevant input change | Coalesce identical bindings; return cheap deterministic diagnostics | No reviewer call |
| Each coding iteration that changes code or tests | The coding agent reviews the changed behavior against the prepared obligations and records evidence before continuing. Repeat after a repair. | Current coding session |
| Source-changing turn about to settle | Run the configured broader deterministic checks | No reviewer call |
| Explicit agent or human review request | Check current prerequisites, then use one fresh read-only reviewer | One independent CLI invocation |
| New supported finding | Return evidence to the same agent for repair or rebuttal | At most two repair continuations per originating turn |
| Unknown, unavailable evidence, or limit | Report the precise gap and current incomplete status | No forced acknowledgment-only continuation |

The coding agent uses its current session for each iteration review. A separate
reviewer requires an explicit request and current evidence. Use the authenticated
CLI defaults when the project supplies no reviewer overrides. Do not require a
project model, local call or token budget, reservation, or usage hook setup.

An unchanged discussion does not trigger automatic checks or review. An
explicit request may review unchanged source. Observe actual files, including
shell writes, untracked files, deletions, and relevant policy/configuration inputs.
Do not block individual writes because a multi-file change is temporarily broken.

## Execution and delivery

Use scripts and existing language tools behind one callable CLI. Native hooks or
equivalent extension events provide timing and model-visible delivery. Prompts
express semantic duties. A skill or instruction file can make the callable path
known; its presence alone does not prove receipt or compliance. The shipped WBC
skill is a thin CLI usage guide for the existing agent. It does not duplicate
baseline rules, change acceptance, enable hooks, or request a separate review. Skill
discovery and CLI installation remain separate observations. Project setup places
this guidance only under the selected root's `.agents/skills/wbc`; it must not
install a global skill. Removal uses the same ownership protections as project
configuration. Existing unowned or modified skills remain untouched.

The host adapter calls the same operations available to the user and agent. It
must not create a second checker or acceptance implementation. A host without
qualified lifecycle delivery gets explicit CLI use. That fallback is not automatic
host support. WBC never launches or owns the coding-agent process.

Short feedback includes the rule, current location, trigger, consequence, and
supporting evidence. An unknown includes its missing evidence and reason, not only
its rule ID. Keep raw evidence separately. A path or terminal warning alone does
not prove that the coding agent received a finding.

The coding agent can repair, give checkable rebuttal evidence, or report a gap.
WBC does not patch application code, rewrite the agent's plan, weaken tests, or
waive findings on the author's assertion. Reassess disputed findings against
current evidence. Unresolved disputes stay visible.

## Deterministic and semantic duties

Choose commands from language rules and declared project requirements. Separate
cheap diagnostics from broader build, analysis, test, and race checks. Preserve
language-specific toolchain, module/workspace, feature, target, and generated-file
scope. Do not invent a release policy, workload, benchmark target, or build matrix.

Keep actual command argv, toolchain identity, selected scope, configuration, exit
status, output, and evidence limits. A wrapper name or a transcript assertion is
insufficient provenance. Reuse only complete evidence with the same relevant
bindings. WBC consumes project checks; it does not generate a test framework.

Use deterministic tools for decidable parts of a rule. For example, Rust's existing
missing-docs lint can detect absent documentation. It cannot establish whether the
text correctly describes ownership or error behavior. A mechanical subcheck does
not replace the rest of a semantic obligation.

Reuse existing lint capabilities before writing a custom analyzer. Improving
lint selection and evidence attribution supports WBC's semantic review; it does
not replace it. Preserve complete rules and exceptions. Reuse the provider,
checker evidence, and review path rather than add another rule engine. The
[coverage assessment](ARCHITECTURE.md#rule-coverage-assessment) separates current
checks from candidate improvements and remaining semantic duties.

An explicit semantic review receives the authoritative obligations, project
contracts, exact change, necessary current source, and actual check evidence.
It uses one fresh read-only context. It does not inherit the coding conversation
as fact. Missing context remains unknown. Every required assessment remains
accounted for; no rule is removed to reduce a prompt or obtain a pass.

Full deterministic checks also include low-noise static hardening checks for
test-only-written production capability fields (`WBC-DET-1`), unchecked lossy
subscriptions and silent channel drops (`WBC-DET-2`), and optional configured
target-OS builds (`WBC-DET-3`) when declared in `.wbc.json`. Both `prepare`
and `review` carry three explicit semantic red-line obligations—single choke
point and synchronous critical state (`WBC-SEM-1`), invalid test substitute
rejection (`WBC-SEM-2`), and cross-resource state visibility ordering
(`WBC-SEM-3`)—without altering the 30 Go or 21 Rust baseline obligations or
introducing a custom testing framework.

## Evidence and limits

Bind evidence to source, policy, tools, configuration, declared inputs, and scope.
Check those bindings before reuse, review dispatch, result delivery, and acceptance.
A new source state invalidates the old current verdict. Retain old artifacts as
history, not current repair instructions. A completed repair needs fresh evidence.

Keep separate results for deterministic execution, semantic assessment, delivery,
usage, and full policy acceptance. Passing tools is not full semantic acceptance.
The default status must report whether the full deterministic checks passed.
An independent review requires an explicit request. Its absence must not block
the agent from completing a task after its own review and current checks.
A valid report format is not a correct judgment. Prepared guidance is not receipt.
A host exiting zero is not a harness pass.

Commands return a direct structured result and an appropriate exit status for the
requested verification scope. Unknown, failed, missing, stale, unsupported,
interrupted, or exhausted evidence cannot be presented as a pass. Full acceptance
still requires every applicable obligation and any explicit scoped exceptions.
Mixed outcomes follow the single [exit-code precedence table](ARCHITECTURE.md#exit-code-precedence).
Confirmed current failures remain actionable when other assessments are unknown.
Report incomplete coverage and unavailable counters separately. An exit code
alone cannot request a new review.

WBC applies no local usage limit to subscription CLIs. Never count calls or tokens
for admission. Never block a review, its verdict, or a later call on usage data.
Keep available per-call counters for information. Leave unknown totals null.
Leave any old ledger untouched. The CLI or provider can still report an actual
authentication or service error.

Retain execution deadlines, evidence validation and process cleanup. Report the
actual failure without inventing a source defect.
Cancel only WBC-owned checks/reviewers and suppress late results. Local hooks are
not a protected merge or release gate.

## Decision basis and evidence limits

The [completed trial](archive/FIXED-PILOT-RETRY.md) supports this selected cadence.
It established bounded component feasibility, not general quality improvement or
cost savings. The proposed explicit-review default was not a separate matched arm.
The archive retains the measurements, failed controls, and qualification limits.

The [test-quality experiments](archive/MAINTENANCE-HISTORY.md#test-quality-assessment-2026-11-17)
found useful repairs from existing guidance on selected synthetic cases. They did
not establish an incremental benefit from extra reviewer instructions. The Rust
comparison remains incomplete. They do not authorize a new skill suite, mandatory
mutation testing, or a broader verification service. The later
[real-case review trial](archive/MAINTENANCE-HISTORY.md#real-case-blind-reviewer-trial) produced
two supported findings but stopped at a new incomplete receipt. Its research-only
exception applied only to that trial.

The subsequent [authorized review-to-repair trial](archive/MAINTENANCE-HISTORY.md#authorized-live-review-to-repair-trial)
used complete source and existing rules on one Go case. Model-written repairs
rejected the historical defect while accepting correct code. A cleanup gap was
missed on the first review and found on an identical repeat. This supports narrow
feasibility, not a general accuracy rate, added-skill benefit, or automatic repeat
review. The research exception applied only to that trial.

An experiment is not a product release qualification. Use the development plan
for delivered and verified capability. Do not infer installer, compaction, or
additional native-host support from the documented design.

## Product boundary

The repository also hosts `wbc-stack/`, an optional collection of development
skills requested separately by the user. Installing WBC Stack installs every
skill in the selected Stack checkout in one operation. It is not part of the WBC product or
its Python distributions. WBC installation, update, removal, and acceptance do
not depend on or manage the stack. Stack skills must remain usable without WBC;
sharing a repository does not add CLI or workflow responsibilities.

No launcher, workflow manager, mandatory TDD, general write interception, reviewer
swarm, application QA platform, registry service, or merge/release service is added.
Do not infer mixed-language interface correctness from separate language passes.
Keep existing WBG/WBR behavior unchanged until an explicit migration. Historical
commands and experimental modules are not automatically WBC requirements.

The product must not claim general quality gains, cost savings, full conformance,
or native host support without corresponding evidence. Research results explain
the selected method; they are not proof that the product has been implemented.
