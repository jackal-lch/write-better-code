# Architecture

Date: 2026-11-20

Status: Current local-release architecture under the [PRD](PRD.md). This document
defines technical responsibilities and contracts. The [development plan](DEVELOPMENT-PLAN.md)
owns implementation progress and delivery order. Historical comparisons and trial
records are [archived](archive/README.md). Design is not proof of implementation.

## Technical base

Use Python 3.12 or later and ordinary packaged modules/data for the first core.
Both existing products already use this base with no runtime dependencies.
Keep the first Go and Rust providers built in. A static provider selection is
enough. A plugin loader, registry, package marketplace, service, or daemon is not
needed to select two language packs.

Use one WBC package namespace. Keep language code under distinct Go and Rust
namespaces, rather than copying the existing top-level `adapters`, `profiles`,
and `rulepacks` packages into the same environment. Keep the original pack IDs,
versions, rule IDs, and definitions. Qualify findings by pack, version, rule, and
scope: Go ARC-01 and Rust ARC-01 are distinct obligations.

## Responsibility split

| Part | Owns | Must leave elsewhere |
| --- | --- | --- |
| Shared core | Resolve explicit policy; bind inputs; run bounded commands on snapshots; validate and retain evidence; enforce reviewer allowances; produce current results | Language discovery/build semantics; native event APIs; coding-agent tasks and repairs |
| Language provider | Baseline rules; project facts and supported roots; source/build scope; toolchain and command selection; evidence mapping and review material | Host installation, event timing, model-provider authentication, application feature decisions |
| Host adapter | Scoped installation; start/resume delivery; event-to-CLI mapping; model-visible findings; interruption and bounded continuation | Rule interpretation, duplicate check engines, unconditional paid review, coding-agent launch |
| Reviewer adapter | One fresh read-only model context; protocol/schema transport; per-attempt execution and usage receipts | Language policy, acceptance decisions, edits to candidate code, author assertions as evidence |

A project profile adds its real contracts, checks, environment facts, and explicit
scoped exceptions. It cannot silently remove baseline obligations. Missing facts
remain explicit. WBC does not conduct a new planning workflow to invent them.

## Optional companion stack

The [ruleset composition](#ruleset-composition) belongs to the
WBC runtime. The companion collection has a separate installation boundary.

`wbc-stack/skills/` contains opt-in host skills. `wbc/skills/wbc/` remains the only
product skill shipped and managed by WBC. Python discovery selects only `wbc`
and its subpackages; the source manifest excludes `wbc-stack/`. Package smoke
checks both the source archive and wheel for stack content.

The [Stack installer](../wbc-stack/install.py) discovers skill directories in
the selected checkout. It copies the complete set into the personal or project
skills directory. It checks existing copies before adding missing skills.
A differing copy requires review. The host discovers each skill by name.
The stack has no runtime import or dependency from WBC.

## Small callable surface

These operations define the callable responsibilities. The implemented CLI and
result contract appear below. Use the README for installation and the development
plan for delivered capability.

| Operation | Purpose | Paid reviewer work |
| --- | --- | --- |
| `prepare` | Resolve and return the installed pack's full obligations, contracts, facts, limits, and feedback instructions | Never |
| `check` | Run early or full deterministic checks for an explicit project/scope | Never |
| `review` | Explicit semantic checkpoint; obtain or reuse matching full checks, then assess the required rules | Only after admission |
| `status` | Read current evidence, findings, missing duties, freshness, and usage | Never |
| `install` | Install or refresh scoped guidance and existing owned hooks; optionally add a qualified native host | Never |
| `doctor` | Inspect installation, tools, declared facts, and host setup | Never by default |
| `uninstall` | Remove only WBC-owned installation changes; retain user files and evidence | Never |
| `update` | Update the package from official hosted source; no project assessment | Never |

Use one project option and one JSON result form across languages for project operations. An early/full
selection belongs to `check`; it is not a separate workflow phase. Manual review
must work without a new edit or a native hook. Preserve the implemented command
names and project schema; do not add competing public spellings.

Installation selects a built-in pack. It is not a project launcher or an arbitrary
remote plugin installer. Repeated installation must be idempotent. Record owned
edits, preserve other hooks/instructions, and support owned removal and interrupted-operation recovery. Use the host's
normal trust UI. Do not write trusted hashes, borrow another host's credentials,
launch a model probe, or change existing WBG/WBR installations as a side effect.

Start with an explicit supported language root. When discovery is ambiguous,
require explicit scope and return the concrete choices. Do not infer a mixed-project
acceptance result from separate green Go and Rust checks. Mixed-language aggregate
acceptance remains unsupported until its interface obligations have real evidence.

## Language provider duties

Each built-in provider supplies a small callable/data boundary:

- Pack identity and authoritative rules, with applicability and evidence duties.
- Supported root discovery, relevant input inventory, and known unsupported layouts.
- Required project facts, explicit exception resolution, and toolchain identities.
- Early/full commands, scope records, output interpretation, and rule mappings.
- Current source/change/contract material needed for the assigned semantic review.

The core must receive explicit failure or unsupported results. It must not replace
language behavior with a generic file-extension scan or a green subprocess exit.

For Go, retain module/workspace limits, build tags, source selection, environment,
format/vet/test/race scope, and supported generated/external inputs. Reuse the
existing Go scope receipts so the reviewer can inspect resolved commands and tools.
For Rust, retain Cargo workspace/member selection, lockfile/offline policy, features,
targets, toolchain/MSRV facts, async applicability, and build-input scope. Do not
copy Cargo's `target` exclusion into Go or make Go's module policy a Rust rule.

Keep the existing baseline checks first. A documentation-presence check can cover
a mechanical subduty when its policy scope is explicit. It does not establish the
full DOC-01 obligation. Unknown release, toolchain, or workload requirements must
not trigger invented dependencies, benchmarks, capacity limits, or app features.

## Result and acceptance boundary

The shared result must convey these logical fields. A released wire schema is not
frozen by this document:

- Requested operation and exact project, language, and evidence scope.
- Source/policy/tool/configuration/input binding and current/stale status.
- Actual check command, selected files/configuration, tool identity, execution,
  exit status, output artifacts, and scope limits.
- Semantic status: not run, pass, violation, or unknown, with required per-rule
  assessments and citations. Missing required rows stay incomplete.
- Actionable findings and unknown reasons, each bound to its current source/scope.
- Full policy acceptance, separate from tool execution and report validity.
- Assessment completeness for the requested scope, separate from a failed verdict.
- Complete/partial usage receipts, known counters, nullable complete total, actual
  limiting condition, and retained artifact paths.

Record only declared relevant environment evidence. Credentials stay outside
review material and reports. Tool identities and hashes must not require exposing
secret environment values.

A `check` can succeed for its requested deterministic scope while full policy
acceptance remains incomplete because semantic review has not run. Its output
must say both. `review` cannot succeed for full semantic scope with unknown rows.
`status` must expose unresolved full acceptance rather than copy the native host's
exit code. No bare generic success should hide a narrower requested scope.

### Exit-code precedence

The shared core selects the verdict and exit code once. The CLI and host adapter
consume that result. They must not implement their own precedence rules. Apply
the following table from top to bottom, within the requested verification scope.

| Condition | Exit code | Required result |
| --- | --- | --- |
| The requested project, scope, or evidence binding cannot be established, or the result is stale, invalid, or unreadable | 2 | Incomplete; do not present historical or unvalidated findings as current |
| A valid current result contains a confirmed violation or checker-reported source failure, even when other required items are unknown, missing, interrupted, or unavailable | 1 | Failed; retain all confirmed findings and every incomplete item; mark assessment completeness false when any required evidence is incomplete |
| No confirmed current failure exists, but required evidence is unknown, missing, unsupported, interrupted, exhausted, or affected by an execution/setup error | 2 | Incomplete; state each actual reason |
| Every requirement in the requested scope is established as satisfied or validly excluded, with no current failure or required evidence gap | 0 | Passed for that exact scope only |

A confirmed violation is enough to establish failure of the requested scope. An
unknown elsewhere does not erase it. Exit 1 does not mean that all assessments
completed. An unavailable checker, timeout, or malformed reviewer response is not
itself a confirmed source violation. It must not create a blind repair instruction.

For example, a current DOC-01 violation plus an unknown DEP-01 assessment returns
1 and retains both rows with incomplete assessment coverage. A stale DOC-01 finding
plus an unknown current DEP-01 assessment returns 2; the old finding is historical.
If all requested deterministic checks pass but semantic review was not requested,
`check` returns 0 for its narrow scope. Full policy acceptance stays incomplete;
ordinary `status` returns 0 after a current full deterministic pass. An early
check alone leaves full deterministic status incomplete.

Unknown usage still prevents later paid calls, including when a separate confirmed
violation makes the command return 1. Likewise, exit 1 alone does not authorize a
repair continuation. The host consumes the core's current findings, usage admission,
and continuation allowance. It must not use the numeric exit code as permission
to dispatch work. Human and JSON formats must report the same verdict, incomplete
items, and assessment completeness.

An unchanged assertion does not resolve a finding. A changed input invalidates the
old current verdict before any new check. A repair requires appropriate new
verification; retain unresolved obligations if budget or scope prevents it. Reuse
only exact current evidence. Do not build changed-source semantic caching.

## D1 implemented callable contract

The D1 runtime is `wbc.core.operate`. The CLI only parses arguments and renders
its result. Host adapters must use this function and its returned
`exit_code`; it must not repeat the precedence table. Explicit review now uses
the same core. CLI-only installation and the Codex adapter are implemented.
Codex 0.167.2 has D4 qualification. Codex 0.169.0 has deterministic lifecycle
verification. See the [adapter contract](#d4-codex-adapter-contract).
See the [verified D1 milestone](archive/DEVELOPMENT-HISTORY.md#d1-verification) for the initial
callable slice and its language scope limits.

The public commands are:

```sh
python3 -m wbc prepare --project /absolute/language-root --language go --json
python3 -m wbc check --project /absolute/language-root --language go --phase full --json
python3 -m wbc status --project /absolute/language-root --language go --json
```

Use `--language rust` for Cargo. `check --phase early` runs Go format/vet or Rust
format/Clippy. Full checks add Go test/race or Rust test, including doctests.
`--state` selects an external evidence directory. Its default is
`~/.local/state/wbc`. Candidate and evidence trees must be disjoint.
The installed wheel also exposes `wbc` with the same arguments.

The baseline-only JSON result has `schema_version: 1`. It includes `requested_scope`, `binding`,
`checks`, `obligations`, `findings`, `gaps`, `semantic_status`,
`full_policy_acceptance`, `assessment_complete`, `freshness`, and `exit_code`.
Human output, JSON, and native context retain the same support limits. These
limits name the qualified Codex version and separate language roots. They also
retain the unqualified compaction, version, remote/subagent, and aggregate paths.
`prepare` succeeds for guidance delivery to the caller only. Its result does not
establish model receipt. `check` evaluates its deterministic scope.
**Accepted.** By default `status` evaluates all deterministic duties against
the latest retained check. Always using the full-policy verdict made clean
projects return 2 solely because they had no independent review evidence.
The agent workflow requires a usable check result without a second model.
Callers that require independent acceptance read `full_policy_acceptance`.
A configured reviewer alone does not change the default status scope. A retained
explicit review attempt for the current binding selects `full_policy` status,
including an incomplete attempt. Stale or invalid check evidence still returns 2.
Each applicable semantic duty keeps a `not_run` row until a review supplies
evidence. A checker failure records a finding for the mechanical subduty.
Without a review attempt, paid usage is `not_applicable`, with zero paid calls
and no fabricated usage total.

### Hosted package update

`wbc update` is a package maintenance command. It needs no project or language.
`wbc update --check` reads the official hosted commit without changing the package.
These commands print package status, not the project evidence JSON schema. Their
exit is 0 for completed package scope and 2 for unavailable or incomplete setup,
consistent with the shared exit-code table. They produce no policy verdict.

The current source is `ssh://git@github.com/jackal-lch/write-better-code.git`,
`refs/heads/main`. This is the development channel, not a stable release pointer.
GitHub remains private. Normal Git/SSH access must already work. No credentials
are read from a coding host or stored by WBC. No PyPI publication is assumed.
Resolve one full commit with `git ls-remote`, then pass that immutable identity to
pip in the running Python environment. Use force reinstall because local builds
can share a version. Skip installation when pip provenance already matches.
Unknown local provenance is shown explicitly; it is not an up-to-date result.
Only pushed source is available. A newer local build can be replaced by older
hosted source when the user explicitly runs update.

Support only non-editable pip-owned packages within a virtual environment. Reject
system Python, editable installs, foreign package ownership, and source imports
that do not match the installed package. Use a per-environment update lock. The
user must finish checks and reviews first; this is not a runtime scheduler. pip
builds before replacement. Verify import and commit provenance in a fresh Python
process after installation. Build, network, authentication, installation, timeout,
and verification failures return incomplete. Do not promise atomic replacement
or rollback after installation starts. Use pip's existing build and cache behavior;
do not add an update daemon, custom archive format, or package manager.

Package updates leave project integrations and external state unchanged. Run
`doctor` for existing bindings after an update. Changed skill or hook templates
are refreshed by repeating scoped `install` with the original bindings. Changed runtime bytes
invalidate prior evidence through the existing freshness mechanism. No paid
review, host upgrade, trust migration, or automatic project repair occurs.

### D3 CLI installation contract

`install`, `doctor`, and `uninstall` use the same required `--project`,
`--language`, optional `--state`, and `--json` arguments as the other operations.
All project commands use `wbc.core.operate` and the shared exit-code table.

```sh
wbc install --project /absolute/language-root --language go --json
wbc doctor --project /absolute/language-root --language go --json
wbc uninstall --project /absolute/language-root --language go --json
```

First installation selects CLI-only use by default. It needs no native coding agent, reviewer
profile, credentials, or trust change. Unowned instructions and hooks are preserved. A project-local agent skill is
published as described in the [skill contract](#agent-skill-contract).
**Accepted.** First setup creates an editable schema 2 policy at `.wbc.json`
with mode `0600`. The product requires users to see the defaults at setup.
The previous two-field template hid the settings in the runtime. Explicit
values make them visible and pin them until the project edits the file.
Setup preserves an existing valid file byte for byte. Its omitted language uses
the CLI language. Invalid configuration stops setup. The usage ledger persists.

The generated policy selects the full baseline for the CLI language.
`contracts`, `inputs`, `environment_inputs`, `checks`, `rulesets`, and
`ruleset_exceptions` start as empty lists. `facts` and `exceptions` start as
empty objects. The command timeout is 120 seconds. Go uses empty `tags` and
`test_timeout` of `90s`. Rust uses offline mode, default Cargo features, and
workspace member selection. It leaves `toolchain`, `target`, and `locked` to
the provider so they follow the active toolchain, host, and presence of
`Cargo.lock`. The installer omits the optional `review` object. Projects can
configure it under the [explicit review contract](#d2-explicit-review-contract).

`install` and `doctor` report the pack returned by scope inspection. Inspection
uses the same validated policy and provider baseline as `prepare`. If inspection
cannot finish, the result omits `pack`. Before committing the installation
journal, `install` reads and validates the policy again. Its JSON content must
match the inspected policy with the selected language made explicit. When the
file is absent, setup inspects the same template it will publish. The pending
journal retains its text for recovery after a package update. Older pending
journals use the original two-field template. A changed effective policy returns 2
with retry instructions. Fresh setup and pending recovery commit only after
readiness inspection and this comparison. Removal uses the ownership journal
independently of scope inspection.

The existing external project/language state directory holds `installation.json`
and `installation.lock`. The ownership journal records the canonical root,
language, pending/installed/removed state, intended configuration creation,
SHA-256, permissions, and a unique `.wbc-install-<id>.tmp` project path.
Existing configuration has no WBC-owned edit. Installation uses a process lock
and flushes the journal before publishing a complete file with an exclusive hard
link. Existing policy is never replaced. Owned skill and hook refresh uses the
transaction below. Current support requires a
POSIX filesystem with file locks, hard links, and directory synchronization.
Failure of those operations returns incomplete setup.

For created configuration, the publication file stays as a hard-link identity
witness for the installation's lifetime. It is ownership evidence, not another
configuration path. Do not delete or replace it. A committed journal also records
the publication device and inode. Before recovery or removal, WBC requires the
configuration and witness to be the same regular file, with neither path a
symlink. A retained witness prevents inode reuse from granting ownership to an
unrelated replacement. Matching bytes and permissions alone never prove that
publication succeeded.

Pending setup can resume only when its existing configuration has that publication
identity. A file published by another state location is preserved and returns 2,
even if its contents and permissions match. If no configuration was published,
a matching staged file can be cleaned before retrying. A crash after the exclusive
link but before journal commit can recover from the retained same-file witness.
Partial or changed staged files are preserved with their exact path for manual
inspection. Remove such a staged file after inspection, then repeat install or
uninstall. `doctor` does not commit or clean pending setup.

Removal needs the ownership journal but does not need language tools or a valid
current policy. It removes created configuration only when publication identity,
bytes, and permissions still match. It then removes the owned witness. A user edit,
replacement, symlink, or missing witness stays unresolved and returns 2. An in-place
edit can be restored to its installed bytes and permissions before retrying. An
identical-content replacement does not inherit ownership. Resolve replacements or
missing identity evidence manually; WBC does not adopt them. Old journals without
a surviving witness also return 2 rather than acquiring deletion rights. After
manual removal of the configuration, uninstall can clear the remaining matching
owned witness and close the journal. Review other state locations before removing
a file that they may own.

Pre-existing configuration always stays. Repeated removal is safe. Ownership
records and all evidence, reviewer profiles, and usage ledgers remain in external
state. A different state location has no authority to remove an installation it
did not publish. Neighboring projects and WBG/WBR installations are not migrated
or removed.

Install and doctor reuse provider validation, tool identities, and scope resolution.
Scope resolution runs on an external disposable copy. No build, source check, or
paid reviewer call runs. Missing tools, unsupported configuration, and unresolved
scope return concrete gaps and exit 2. The selected root must have its own language
manifest. A root with both Go and Cargo manifests is unsupported. Go nested
modules, workspaces, vendoring, and local replacements keep their existing limits.
Cargo inherits the existing configuration, external-input, and member limits.
A Cargo root below a parent workspace is conservatively rejected; select the
workspace root explicitly. Setup does not guess workspace membership.

A successful doctor result means tools and configuration are ready for the
selected callable scope. It does not establish dependency availability, successful
checks, semantic correctness, model receipt, or full policy acceptance.
`readiness.tools_and_configuration` is `ready`; `policy_conformance` remains
`not_assessed`. `project_facts` reports declared facts as unverified. Missing
`async_execution` is explicit for Rust. Workload, release policy, external inputs,
and alternate build requirements still need project evidence. Full policy remains
incomplete, semantic review remains `not_run`, and paid calls remain zero.
Setup does not read host authentication profiles or write native trust records.

### Owned integration refresh

`install` reconciles the selected repo with current packaged skill and hook
content. It refreshes existing owned hooks even without `--host`; that option is
still required to add hooks for the first time. It never scans other repos.
Use the original project, language, and external state. `.wbc.json`, unrelated
files, evidence, usage, and native trust records are preserved.

Compare the desired bytes only after verifying the existing publication identity,
bytes, and permissions. A current file keeps its inode and witness. An outdated
owned file returns `sync_status: update_available` from `doctor`, with exit 2 and
readiness `update_required`. Doctor checks the skill and existing hook templates without publishing or changing
journals. An ownership or readiness conflict can stop inspection before later
components; it is not proof that those components are current. An edit, replacement, missing witness,
or invalid directory produces an incomplete result with the specific conflict.
`install` reports `sync_status: updated` after a completed refresh, or `current`
when no refresh is needed. These statuses do not establish model receipt or trust.

The existing per-state installation lock protects the refresh. The existing
journal retains its old publication and adds one validated `replacement` record
with a new hash and witness name. Flush this intent before unlinking the unchanged
old path. Keep its old hard-link witness. Publish the new bytes with the existing
exclusive-link operation; never overwrite a file that appears at the target.
Verify the new identity, clean the old witness, then commit the new journal.
No daemon, repo registry, policy migration, or new acceptance engine is added.

A refresh is recoverable, not an atomic swap. Finish active checks and reviews
first. A crash can leave the public path temporarily absent. Repeating install
resumes from the old or new proven identity. Doctor reports pending refresh and
does not repair it. Uninstall can resolve a pending refresh and remove only the
proven owned publication, without needing the pending template or language tools.
Partial, edited, or replaced witnesses and foreign collisions remain preserved
for resolution. If the package changes again before a pending refresh is
finished, use that earlier package to finish or use owned uninstall to resolve it.
Skill and hook refreshes are separate transactions; an incomplete install may have
refreshed one while preserving a conflict in the other. Repeat after resolution.

Hook definition or runtime-path changes require the host's normal exact-hook trust
review. WBC does not edit trusted hashes or infer activation from updated files.
The hook lifecycle and policy acceptance contracts remain unchanged.

### D4 Codex adapter contract

The adapter is implemented and qualified for the locally inspected Codex CLI
**0.167.2** interface within the development plan's D4 matrix. The **0.169.0**
interface also has actual native deterministic lifecycle verification for Go and
Rust. Its scripted trials do not establish real-model receipt or interpretation.
The exact version gate accepts these two versions; other versions return an
explicit interface gap during native setup. CLI-only use retains its
existing support. The D4 0.167.2 observations for separate Go and Rust native paths
have normal trust, complete
guidance delivery, actual model receipt, finding-driven same-agent repair, and
fresh deterministic verification evidence. Actual native scripted controls qualify
deterministic change cadence, continuation bounds, active checker interruption,
owned cleanup, and stale/late suppression. Model receipt and interpretation use
separate real-model observations. The development plan owns the acceptance matrix.

External diagnostic request hooks cannot block native dispatch. Offline native
controls exercise direct `turn/interrupt` after a validated request receipt. Later
bounded real-model controls have complete reconciled usage. Earlier request/token
bound failures and unknown usage remain unchanged. These observations do not
establish a hard real-model spending guarantee or add a WBC runtime function.
The hook-parent death defect is fixed by the worker lifetime pipe and qualified
with installed regressions plus actual native Go/Rust checker controls.
The [official hook reference](https://learn.chatgpt.com/docs/hooks) defines release
behavior. Local binary schemas confirm event inputs. Neither source proves that
this installed WBC adapter activated or that a model received its output.

Add `--host codex` to `install` to publish `.codex/hooks.json`. The command points
to the packaged Python interpreter and absolute adapter module. Moving that
runtime needs a scoped `install` refresh with the original bindings. Setup inspects `codex --version`; it
does not launch a coding-agent session or model. Doctor also inspects a retained
native installation. No native trust hash, project trust approval, host credential,
unowned user instruction, plugin, or unowned hook is written. The user must trust the
project layer and exact hooks through the normal native UI. Managed policy may
disable local hooks. Setup success means configuration exists, not activation.

The additive installer preserves an existing unowned hook file and returns 2.
It does not merge or replace that file. Use CLI-only installation or resolve that
path manually. Existing `.codex/config.toml` and its inline hooks stay unchanged.
Symlink configuration directories are unsupported. The new external
`codex-installation.json` journal uses D3's pending publication and retained
hard-link identity proof. Each new hook file has its own `.wbc-install-<id>.tmp`
witness beside it. Missing witnesses, replacement files, changed bytes or modes,
and cross-state collisions fail safely. Native removal runs before CLI removal
and needs no Codex executable. It preserves the directory, unrelated files,
evidence, and usage. Partial installation may leave a valid CLI installation;
repeat `install --host codex` or resolve and remove it. Default CLI installation
still works after native removal.

| Native event | Shared operation and delivery |
| --- | --- |
| `SessionStart` with `startup`, `resume`, `clear`, `fork`, or `compact` | `prepare` plus current `status`; full obligations, scope, feedback instructions, and current findings use `hookSpecificOutput.additionalContext` |
| `UserPromptSubmit` | Establish the originating turn; deliver current `status`; recover guidance if start was absent; do not check unchanged source |
| `PostToolUse`, all tool names | Inspect the actual shared binding; run early `check` only after change; return developer context without blocking a write or replacing the tool result |
| `Stop` | After a source-changing turn, run full `check`, or reuse validated matching full evidence; only supported current findings can request repair with `decision: block` and a reason |
| `Interrupt` | Publish a turn tombstone immediately; the owning WBC hook interrupts its shared-core check and the core cleans only its owned process groups; no continuation |

These are implemented protocol mappings, not automatic product-support claims.
The binding is the shared core's source, policy, runtime, tool, and environment
binding. Its inventory includes shell writes, untracked files, deletions, modes,
and relevant configuration. Tool arguments are hints, never proof of state.
Temporary multi-file breakage can return diagnostics between writes. No pre-write
hook runs. Identical phase/bindings coalesce; validated full evidence can satisfy
early scheduling. Unknown attempts do not retry on unchanged bindings. No event
dispatches the independent reviewer. The coding agent performs its own iteration review; explicit
`review` retains all D2 admission and usage controls.

The native command always uses hook transport exit 0. Codex exit 2 has blocking
semantics and must not stand for the core's incomplete result. The payload keeps
the returned core `exit_code`, findings, gaps, completeness, and full acceptance.
Stop has no model-context output for an ordinary incomplete result. Such results
use direct `systemMessage` details and external records. Ordinary `wbc status`
also exposes `native_integration` with the actual result and reasons. Stale,
unbound, or changed native records cannot supply current findings. This direct
CLI surface works when a host exits zero, skips hooks, or hides a UI warning.
It does not prove model receipt or force an acknowledgment turn.

Repair continuation uses a durable per-session chain. The originating prompt
starts the chain. An exact WBC-issued continuation reason links its new native
turn ID back to that origin. At most two distinct actionable bindings are offered.
Duplicate events and unchanged findings do not consume or reset that allowance.
An unknown continuation carrying `stop_hook_active` cannot start a new allowance.
If the host changes the issued prompt or omits turn lifecycle, automatic repair
is unsupported; use explicit checks and repair. Other hooks may stop processing
or request their own continuations. WBC does not own those decisions.

Events serialize per project/language. A new prompt marks the active generation
before waiting for work. Interrupt tombstones do not wait for that lock. A check
has a 480-second adapter deadline inside the 600-second hook timeout. Its watcher
raises interruption only in the owning Python worker; it never signals a retained
PID. `PostToolUse` and `Stop` use an isolated WBC Python worker. A private anonymous
pipe binds that worker to its hook parent. If the native host kills the parent,
pipe EOF requests the same core cancellation. The native tombstone and pipe
watchers share one interrupt latch. They cannot interrupt cleanup twice. The
worker retains incomplete evidence and suppresses output after parent loss.
Core cancellation retains its existing bounded process-group cleanup. Changed
bindings, interruption, and superseded generations suppress late delivery. Freshness
is checked again at the delivery boundary. Killing the worker itself, machine
loss, remote orchestration, subagent lifecycle, and events without the required root/turn scope are unsupported.
WBC does not inspect unstable transcript formats or launch a host process.

External `codex/` state retains event delivery records, phase coalescing, chain
counts, interruptions, and the latest direct status. It omits raw prompts, tool
arguments, assistant text, transcripts, and credentials. Prepared context has a
192 KiB cap. Start/resume guidance keeps every complete obligation, explicit
exception, project declaration, and feedback duty. Model context replaces its raw
binding inventory with a digest. Current feedback keeps verdicts, findings, gap
reasons, usage, scope, and project declarations without repeating full rule
definitions or raw binding inventories. Full core results remain in the linked
delivery record, including the original bindings and obligations. This projection
changes presentation only; it does not change core evidence or acceptance.
For evaluated optional duties, the adapter includes the qualified identity,
policy status, reason, and any raw observation. Current status can link both
the deterministic evidence directory and the semantic review directory.
A larger payload reports incomplete delivery and directs the agent
to the full retained record; it does not silently omit obligations. The handler
sets `additionalContextLimit: 0` only for its bounded context events. Stop reasons
retain a concise finding preview and the full delivery record. Host spilling is
still possible for continuation prompts. Payload preparation, hook execution,
model receipt, agent response, and verified repair remain separate observations.
An oversized Stop message with no repair continuation keeps the combined
verdict and the delivery record path in valid JSON.

Compaction is implemented through `SessionStart(source=compact)`, as described
by the official reference. `PreCompact` and `PostCompact` are not used as context
delivery channels. Manual/automatic compaction receipt has not been observed for
this artifact. Do not claim uninterrupted guidance. After compaction, resume,
missing trust, disabled hooks, unsupported versions, remote/subagent paths, or
uncertain delivery, explicitly call `prepare`, early/full `check`, `status`, and
`review` when requested. The [D4 record](archive/DEVELOPMENT-HISTORY.md#d4-implementation-and-qualification-2026-11-12)
owns qualification results. The explicit fallback was exercised in the native
Rust v10 trial; uninterrupted compaction remains unqualified.

### Policy and evidence

The optional project file is `.wbc.json`. An absent file selects the complete
built-in baseline and default tool scope. A present file must declare
`schema_version` as a JSON integer. WBC checks the type before selecting a
version. Boolean, string, and floating-point values (including `1.0`) produce
a policy diagnostic and exit 2. The supported versions are integers `1` and `2`.
Unknown fields, language mismatches, invalid values, and missing declared files
return incomplete results. No sibling profile or runtime import is required.

Both versions support `language`, `contracts`, `inputs`, `facts`, `exceptions`,
`go` or `rust`, `timeout_seconds`, `environment_inputs`, `checks`, and the explicit
`review` configuration described below. Schema 2 also accepts `rulesets` and
`ruleset_exceptions` lists. An omitted or empty `rulesets` list selects only
the complete language baseline. See the [selection contract](#ruleset-composition)
and the [optional exception contract](#implemented-rule-identity).
`contracts` and `inputs` contain existing paths inside the selected root.
`facts` contains explicit project facts; missing facts are not inferred exclusions.
Extra environment input names bind hashed values, not raw credentials.
For example:

```json
{
  "schema_version": 1,
  "language": "rust",
  "contracts": ["README.md"],
  "facts": {"async_execution": false},
  "rust": {"offline": true, "features": ["extra"]},
  "exceptions": {
    "ASYNC-01": {
      "scope": ".",
      "reason": "This language root has no async executor or await.",
      "exclude": true
    }
  }
}
```

Baseline `exceptions` support explicit whole-root rule exclusions only. Other
baseline exception scopes fail closed. An excluded rule keeps its original
definition and exception record.
Built-in checks remain enabled. A custom check needs a unique `id`, direct `argv`,
`phase` (`early` or `full`), and baseline `rule_ids`. Its nonzero exit is unknown
unless the policy explicitly lists that exit in `source_failure_codes`.
If a custom check changes declared inputs in its work copy, its result is
unknown. Report that change as the reason and retain the actual command receipt.
No shell expansion or author assertion supplies a verifier verdict.

Each run retains a frozen snapshot and separate command work copies. The inventory
hashes file bytes and modes, including untracked files, deletions, configuration,
and checked-in generated files. Both providers omit root `.git`. Rust also omits
root `target`. Both omit a real root `.venv-wbc` directory when it is the active
Python virtual environment running WBC. Keep declared contracts, inputs, ruleset
scope, and build inputs outside that tool environment. Git ignore rules do not
affect inventory. Symlinks and special files in the inventory are unsupported.
WBC binds packaged code,
rule data, resolved tools, policy, and relevant environment. It checks the binding
again before publishing results and on every `status`. It validates the retained
record digest, snapshot, and output hashes before reusing evidence. Old runs remain
history. Invalid or stale evidence never supplies current findings.

Commands retain actual argv, working directory, tool identities, selected scope,
exit status, bounded output artifacts, and time/output limits. The default command
deadline is 120 seconds, with a 4 MiB output limit per command. A timeout, unavailable
tool, setup error, or unrecognized nonzero diagnostic is unknown. Commands use WBC
process groups for cleanup. Work copies protect candidate files from normal tool
writes; they are not an operating-system sandbox for hostile project code.

### D1 provider support and limits

Go supports one module root without `go.work`, nested modules, vendor, or local
replacements. Those layouts return concrete unsupported-scope reasons. The provider
pins the local Go toolchain and records Go environment and tool identities. It sets
`GOENV=off`, `GOTOOLCHAIN=local`, `GOWORK=off`, and an empty `GOFLAGS` explicitly.
A newer required toolchain must be available locally; WBC does not silently download
one. `go.tags` selects build tags. `go.test_timeout` sets a positive `ms`, `s`, or
`m` duration. Commands use `-mod=readonly`; tests use `-count=1`.

Go scope receipts retain `go mod edit -json`, `go list -json ./...`, selected
package inputs, embed/C/assembly files, and unselected Go files. Formatting visits
all owned `.go` files, including generated and build-excluded files. Selection does
not prove analyzer coverage, test execution for every branch, or alternate builds.
External build inputs cannot be silently claimed as covered by the copied tree.

Rust supports a Cargo workspace root with members and path dependencies inside
that root. Metadata records manifests, target source paths, MSRV declarations,
features, and workspace membership. `rust` options are `toolchain`, `locked`,
`offline`, `features`, `all_features`, `no_default_features`, `target`, and `members`.
Clippy checks all targets in the selected members; tests use the same member,
feature, and target selection. Formatting covers the whole workspace.
Default resolution is offline and locked when a root lockfile exists. If no lockfile
exists, Cargo may create one only on a work copy. Its bytes and hash are retained.
This does not establish the project's release or lockfile policy.

Rustup selection is pinned, and the actual compiler, formatter, Clippy, Cargo,
and rustdoc binaries are bound. Cargo configuration files and arbitrary Cargo
or Rust tool-wrapper environment overrides are unsupported in D1. They return
incomplete results instead of losing their semantics during relocation. External
Cargo paths and inherited member roots are unsupported. Build scripts, system
libraries, dependency caches, and external generators do not gain a hermetic-build
claim from a successful command. Unstated inputs and alternate matrices remain
full-policy evidence gaps. No mixed-language interface acceptance is inferred.

The baseline JSON files were copied byte-for-byte from the reference products'
working trees on 2026-11-11. Both retain their original IDs and version `1.1.0`.
Go has 30 rules; Rust has 21. The source SHA-256 values are:

- Go: `021aac3a49f62b465f3cabda5e5a3478d9d92ad807b44441976c5b6c24f96561`.
- Rust: `9d5abdf2f89b7c280e626df33ccc6f682ea558d463293c758151423ad92ca427`.

Go scope receipt structure follows the reference `adapters/go_check.py` and
`wbg/check_scope.py`. Rust command and tool identity selection draws from
`wbr/defaults.py` and `wbr/engine.py`. The providers use WBC-owned modules under
separate namespaces. Legacy engines, host hooks, and review workflows were not
copied. The reference repositories and their uncommitted changes remain untouched.

## Ruleset composition

### Implemented selection

The [built-in resolver](../wbc/rulesets/__init__.py) reads the required Go or
Rust baseline from its provider. Schema 2 can also select a registered profile
by ruleset ID, exact version, profile name, and scope. A ruleset ID can appear
only once. Unknown IDs, unpinned or unknown versions, incompatible profiles,
and missing or extra scope fields return exit 2. Contracts, custom checks,
and baseline exceptions keep their schema 1 meaning.

A new Go module can select the direct ServeMux profile with this `.wbc.json`.

```json
{
  "schema_version": 2,
  "language": "go",
  "rulesets": [{
    "id": "repository-structure",
    "version": "1.0.0",
    "profile": "go-http-servemux",
    "scope": {
      "resources": "internal/httpapi",
      "router": "router/routes.go"
    }
  }]
}
```

The Rust profile uses the same ID and version. Set `profile` to
`rust-cargo-library` and use a scope such as `{"resources":"src/endpoints"}`.
Cargo member selection remains in the existing `rust.members` option.
Both profiles require project-relative POSIX paths. Absolute paths, parent
traversal, and symlinks that resolve outside the project are invalid. The
resources directory and Go router file may be absent before the first resource.
Existing paths must have the specified kind. Selection creates no project paths.
Go compares the resolved paths even when both are absent. The resources
directory cannot equal or descend from the router file. The router file can
sit inside the resources directory.

Both profiles add three deterministic duties. `prepare` renders the selected
layout. `install` and `doctor` check setup and tool readiness. Early checks
inspect the required files. A missing file supplies the same violation and path
to the finding and the duty summary in both check and retained status. File
presence establishes placement only. Full checks resolve the active language connections.
A full deterministic pass returns 0 from default status. The separate
`full_policy_acceptance` remains incomplete while semantic evidence is missing.
A current confirmed violation returns 1 and retains any coverage
gaps. A stale binding returns 2. Uninstall uses the ownership journal.

`update` operates on the package and takes no project policy.

### Implemented rule identity

A [rule identity](../wbc/rulesets/identity.py) contains the pack ID, pack
version, rule ID, and scope. A baseline rule uses the whole-root scope `.`.
Baseline `exceptions` keys and custom checks' `rule_ids` keep their schema 1
spelling. Core resolves those references within the baseline. An exception
lookup uses all four identity fields.

The first evidence path covers a single-origin provider check. Its mapping
can supply qualified rule identities. Core checks them against the selected
definitions, then retains the check, findings, and rule-specific gaps.
`status` validates the binding, reads the retained checks, and reconstructs
the same origins. A wrong version or scope makes the evidence incomplete.
The baseline-only result keeps schema 1. A selection with additional rule
definitions uses result schema 2 on this path. Its binding includes a digest
of the scoped profile definitions. Changing only a definition makes the
previous result stale. Each repository structure profile adds three deterministic definitions.

The reviewer receives every selected semantic duty, including explicit
exclusions. Deterministic-only obligations have semantic status `not_required`.
Their check output can still supply evidence to the reviewer. Bare IDs resolve
within a baseline-only semantic request. When a selected profile adds semantic
duties, the request and response both carry all four identity fields. Core
joins assessments, exceptions, and retained findings by that full identity.
See the [report and receipt contracts](#reports-freshness-and-acceptance).

Each `ruleset_exceptions` entry excludes one selected optional obligation. Use
the exact pack ID, pinned pack version, rule ID, and scope from `prepare`. Give
a non-empty reason. WBC rejects an unknown or unselected duty, an inexact version
or scope, and a repeated reference, even if the second reason differs. Each
policy error returns 2. Both structure profiles accept exact scoped exceptions for their three duties.

This policy uses the test fixture that shares `FMT-01` with the Go baseline.

```json
{
  "schema_version": 2,
  "rulesets": [{
    "id": "fixture-layout", "version": "1.1.0",
    "profile": "fixture-go", "scope": {"resources": "."}
  }],
  "ruleset_exceptions": [{
    "pack_id": "fixture-layout", "pack_version": "1.1.0",
    "rule_id": "FMT-01", "scope": ".", "reason": "Accepted fixture layout"
  }]
}
```

The check retains its observed status, diagnostics, and receipts. Core validates
the origin before applying the exception to findings and gaps. A fully excluded
check exposes `policy_status: excluded`. A diagnostic with no attributed rule
remains enforceable. A mixed check may report errors only on excluded duties,
or fail without identifying which duty failed. In both cases, evidence for
the remaining duties is unknown. A profile without an evaluator
keeps its missing-evaluator gap. When it has an exception, the gap lists its
remaining rule IDs. Human `status` names the excluded duty and its reason.
Adding or removing an exception makes prior evidence stale. A new check must
establish current findings.

When a prerequisite check rejects a rule origin, `review` returns incomplete
with exit 2 and the specific check diagnostic in human and JSON output. It
discards the rejected rows before review admission. No reviewer runs or review
receipt is published. With fresh state, the next `status` returns 2 for missing
check evidence. A current confirmed violation with an independent evidence gap
still returns 1.

### Combined acceptance for evaluated duties

A built-in profile registers a reader for a named provider check. The Go reader
uses stdout from the completed inspector receipt. The Rust reader uses
`observations.json` from the provider's `duty_report`. The corresponding
artifact map must contain the exact output path and its SHA-256 digest.
Core reads that file once per evaluation, verifies the digest and passes the
same bytes and the selection to the reader. The reader returns
explicit observations keyed by pack ID, exact version, rule ID, and scope.
The [core evidence path](../wbc/rulesets/evidence.py) checks each identity
against the selected definitions. The run binding includes those definitions,
the provider check name, and the registered reader identity. The runtime
fingerprint covers packaged reader code.

Core preserves the raw check and its output artifacts. Each evaluated
obligation records its `deterministic_status` and reason. An `observation`
also records the check, observed status, reason, and locations when available.
An explicit exception can therefore exclude an observed violation while
another duty passes. A missing receipt, an omitted duty, or an unknown
observation leaves a qualified gap for each affected applicable duty. A
confirmed violation keeps its finding and evidence link alongside other gaps.
If the selected output is missing or its digest differs, the fresh check names
the affected artifact and leaves the duties unknown. An independent current
violation still gives exit 1 when the overall evidence binding is valid.
Reuse also checks all listed artifacts. A changed listed artifact invalidates
the retained record.

The same resolution runs for `check`, retained `status`, and `review`.
Full deterministic acceptance requires the baseline checks and evidence for
every applicable optional duty. Only a passing full check admits semantic
review. Full policy acceptance also requires evidence or an explicit exclusion
for every selected semantic duty, including the complete language baseline.
The deterministic Go fixture sends only baseline obligations to semantic
review. It exercises this contract with two package results from
a single `go test` receipt. A zero exit with only one observed package
leaves the second duty unknown.

### Go repository structure profile

Select `repository-structure@1.0.0` and `go-http-servemux` with the schema 2
policy above. Install and doctor use normal tool readiness. The packaged
[descriptor](../wbc/rulesets/repository_structure/go-http-servemux.json) supplies
the roles, filenames, direct registration form and first-resource example.
The [provider](../wbc/providers/go/structure.py) renders those paths under the
configured scope. When a candidate example exists, prepare inspects an isolated
copy with the selected tags. A local example names the resolved registration
and discovered test. Otherwise the packaged example uses `invoices`.

The resource population includes the immediate child directories of
`resources`, including empty directories. The binding records their names.
Early checks inspect both required files and retain the directory listing.
They report missing paths and observed sibling files. Full checks also inspect
the declared router and include the expected directory of each resolved
route, even when its handler lives outside the resource tree. The supported
pattern is a constant one-segment path such as `/invoices` or `GET /invoices`.
ASCII spaces and tabs can separate the method from the path. The inspector
preserves every path byte. A segment containing whitespace leaves a coverage
gap and cannot supply a local example. For example, `"GET /credits "` serves
`/credits%20` and does not register `/credits`. A percent sign in the
declared segment also leaves a coverage gap. For example, ServeMux dispatches
`GET /cred%69ts` for a request to `/credits`. The inspector reports the
encoded pattern as unresolved and uses the packaged example if it has no
other verified registration.
The path names the resource independently of the handler package. Swapping
two canonical handlers therefore fails both registrations.

The [Go inspector](../wbc/providers/go/servemux.go) reads the recorded
`go list -mod=readonly -test -deps -export` inventory with the provider's
build tags and target. It checks the inventory digest before using it.
It type-checks the active router file in its package with compiler export data.
Go can list the configured router as a dependency even when `./...` skips
its directory. For example, an application can import `_transport`.
The inspector accepts the router when the selected package lists that file in
`GoFiles`. A router absent from the active inventory leaves a coverage gap.
The router may allocate its mux with `http.NewServeMux()`,
`new(http.ServeMux)`, or `&http.ServeMux{}`. The inspector resolves the
predeclared `new` by identity. A registration through a variable named
`new` still leaves a coverage gap.
The supported call is a direct `(*net/http.ServeMux).HandleFunc` method call
with a package function as the handler. Both `mux.HandleFunc(...)` and
`(mux.HandleFunc)(...)` resolve to the same method. Parentheses around
the handler also preserve its identity. A direct instantiation such as
`credits.Handle[int]` resolves to the package function and its declaration file.
Calling a method stored in a variable or passing a handler through a function
variable leaves a coverage gap. Each resource needs a canonical handler and a
resolved call.
Helper files may contain other functions.

The inspector joins selected internal or external companion declarations
to the Go-generated test main's test table by package and function. Another
file's test cannot satisfy the duty. For a resource with an entry or companion
file, the provider checks whether Go matched the directory with `./...`.
If Go omitted it (for example, `resources/_credits`), the provider queries
that package directly with the same build settings. Each direct query has
its own receipt. The inspector verifies the digest of each inventory it uses.
An unavailable inventory for an existing companion leaves a discovery gap.
A successful inventory with no matching test produces a violation.
Discovery does not measure assertions
or endpoint behavior. A checked router with an empty population reports
verified empty scope. An inactive or unresolved router, unsupported call,
unavailable build or unreadable test inventory leaves an explicit gap.
Indirect calls in the declared router and cgo router packages are outside
the supported resolution. The check establishes a static connection.
An independent request supplies evidence of HTTP dispatch.

Core reads the inspector output through its verified receipt. One duty can
contain observations from several resources and unresolved calls. It keeps
each finding and gap. A violation alongside a gap returns 1 with incomplete
coverage. A deterministic pass leaves baseline semantic review outstanding.
The runtime fingerprint includes the Go inspector and descriptor.

### Rust repository structure profile

The [descriptor](../wbc/rulesets/repository_structure/rust-cargo-library.json)
supplies the entry, companion, helper guidance and three rule definitions.
The [Rust provider](../wbc/providers/rust/structure.py) uses the selected
Cargo member and library target. A workspace with multiple members needs one
explicit `rust.members` selection. Scope paths start at the workspace root.
For example, `store/src/endpoints` pairs with `store/tests/<resource>_api.rs`
in member `store`. Prepare shows the packaged example before the first entry.
It shows a local pair when both the compiled entry and a runnable test resolve.

The resource directory relative to the library source directory names the
logical endpoint module. For example, `src/endpoints` selects
`crate::endpoints` for `src/lib.rs`. Each immediate child directory and each
active child of that module identifies a resource. Helper modules may live
inside a resource. The early checks retain the file listing. The full check
compares the union of both populations against the required paths.

Cargo runs `rustc --lib` for the selected member with the provider's feature,
target, lock and offline flags. It emits active cfg values and library dep-info.
The [module reader](../wbc/providers/rust/modules.py) follows direct inline and
file module declarations from the library root. It reads Unicode module
identifiers, strips the raw identifier prefix `r#` from module names, and
compares identifiers in NFC. The reader opens path overrides with their literal
spelling. It uses the NFC spelling of a path component for comparison only
when the filesystem identifies both spellings as the same object. This lets
the provider count a resource directory once while preserving distinct directories.
A Unicode inline helper can appear before or after the endpoint declaration.
The reader handles simple file
`#[path]` overrides and Boolean `cfg` expressions. The resource itself or its
entry module must resolve to the descriptor's entry file in the compiler inputs. A
text include also appears in dep-info. It supplies no module connection.
A missing active connection fails. The reader skips an item macro excluded by
a supported `cfg` expression, including its other outer attributes.
At the entry module boundary it checks leading inner attributes (`#![...]`).
An outer attribute on the first item, such as a struct's `#[derive(Debug)]`,
belongs to that item. An unresolved inner attribute leaves a coverage gap.
An active item macro leaves a coverage gap.
When its argument group and item terminator identify the end of the call,
the reader continues with the next declaration. A finding from a sibling
remains visible in either declaration order. Full check and retained status
return 1 with incomplete coverage when a confirmed violation and a gap coexist.
Module re-exports, attribute expansion, unsupported paths and unavailable
compiler evidence can also leave a coverage gap.
When an outer attribute can transform an item, the reader skips its
declaration and continues at a recognized item boundary. For a struct such
as `struct Marker<const N: usize = { 1 + 2 }>;`, the braces belong to the
generic parameter. The semicolon ends the declaration. The reader can
inspect a directly declared endpoint before or after this struct, including
when the struct has `#[derive(Debug)]`. Type aliases, named constants and
statics end at their top-level semicolon. A block in a constant initializer
can be followed by more of the expression. For a function, trait or
`impl`, braces inside generic parameters or arguments belong to its header.
The reader skips the item body and continues with the next declaration.
Inside the namespace, an
unresolved expansion can introduce other resources. The check reports that
gap alongside any independently verified misplaced entry.
A completely inspected library with no resources reports verified empty scope.

For each resource, Cargo metadata must identify the required integration source
in the same member. The provider selects that package and test target explicitly.
It compares the complete and ignored libtest listings under the active options.
A required feature can belong to a dependency. Cargo can reject the selected
test target with a diagnostic naming the package, target and required features.
The provider requests Cargo JSON build events. It accepts the feature diagnostic
from Cargo stderr only when Cargo exits 101 before emitting any build events.
A compiler error leaves discovery unknown. After a successful build and command,
the provider reads the libtest inventory that follows the build events.
At least one non-ignored test must remain. A zero-test target fails. Custom
harnesses and unreadable inventories leave a discovery gap. Each check retains
the command receipts, compiler outputs and a digest-bound observation report.
Status verifies the retained artifacts. Compilation and test discovery establish
neither HTTP dispatch nor the quality of assertions.

| Duty | Implemented Go direct ServeMux profile | Implemented Rust Cargo library profile |
| --- | --- | --- |
| `STRUCT-01` Locate the resource entry | `internal/httpapi/<resource>/api.go` owns the registered handler. Other files may hold helpers. | `src/endpoints/<resource>/api.rs` owns the resource entry. Other modules may hold helpers. |
| `STRUCT-02` Find the required test | Go discovers a runnable test declared in the resource's `api_test.go` for the selected build. | Cargo discovers a runnable test in the selected member's `tests/<resource>_api.rs` integration target. |
| `STRUCT-03` Verify the active connection | Resolve the declared router's direct registration to the handler in the required file under the active Go build settings. | Resolve the resource module to the required file in the selected library's compiler inputs under the active features. This duty establishes compilation. HTTP dispatch requires separate evidence. |

Paths in the table use the initial project layouts. Each profile names the
component population it can check. For Go, reconcile resource directories with
registrations in the declared router. For Rust, reconcile the declared endpoint
module's active children with the resource directories and selected Cargo
target. Starting from directories alone would miss entries placed elsewhere.
An unsupported helper registration, unresolved module, or unavailable inventory
makes the affected coverage unknown. Report an established empty scope explicitly.
If WBC cannot enumerate the scope, it must report the gap.

| Operation | Agent-visible contract |
| --- | --- |
| `prepare` | Render the selected scope, entry and test patterns, allowed helpers, and one conforming local example when available. Use the packaged example for the first resource. |
| `check --phase early` | Check observable placement and required files. Name the rule, expected path, actual evidence, and repair. Defer language checks that need a build. |
| `check --phase full` | Reuse provider build selection and test discovery. Record which entry, registration or build target, and test the tools actually resolved. |
| `review` and `status` | Send only semantic duties to the reviewer. Report each selected ruleset and combined acceptance. A deterministic structure pass can coexist with incomplete baseline review. |

Identify each obligation and finding by pack ID, version, rule ID, and scope.
Keep schema 1 baseline exceptions bound to their original pack. Use qualified
references for ruleset exceptions and findings. Bind evidence to the resolved
selection, profile content, checker implementation, and project inputs.
Recompute current evidence after a change. Retain older receipts as history.
Preserve the existing result contract for baseline-only callers. Version the
composed result that exposes multiple packs. Use the existing
[exit-code precedence](#exit-code-precedence) for both. A host hook calls the
same operation as the CLI. The coding agent owns the repair.

## Rule coverage assessment

Assessment date: 2026-11-16. This section applies the PRD's
[deterministic and semantic duties](PRD.md#deterministic-and-semantic-duties).
It inventories all 21 Rust and 30 Go rules without changing their definitions,
exceptions, or acceptance requirements. It is a source and tool-document review,
not a measured defect-detection rate. Candidate checks and case pairs below are
proposals. The later [Rust experiment](archive/MAINTENANCE-HISTORY.md#rust-lint-experiment)
and [Go experiment](archive/MAINTENANCE-HISTORY.md#go-vet-output-experiment) exercised selected
cases before the attribution implementations below. These controls do not
establish calibration of all 51 rules.

The later [test-quality assessment](archive/MAINTENANCE-HISTORY.md#test-quality-assessment-2026-11-17)
exercised existing `TEST-01` guidance on weak and strong synthetic suites. Native
fault checks measured selected assertion strength separately from compilation.
These were prompt experiments without full WBC check prerequisites, not accepted
product reviews or native lifecycle qualification. No reviewer, provider, skill,
or evidence contract changed. The subsequent
[real-case controls](archive/MAINTENANCE-HISTORY.md#real-case-and-verification-guidance-assessment)
reproduced historical assertion gaps and a stale test selector. Their shared-build
failure was confined to the experiment helper; native Rust actions already use
separate target directories. These controls do not measure reviewer accuracy or
qualify a verification-skill generator. The
[assertion-drift controls](archive/MAINTENANCE-HISTORY.md#assertion-drift-and-wbc-acceptance-controls)
confirmed that current evidence and named-test completion can coexist with weak
assertions. The actual CLI retained incomplete full acceptance in that case;
no new acceptance state or automatic test-quality verdict is introduced.
The subsequent [blind-review trial](archive/MAINTENANCE-HISTORY.md#real-case-blind-reviewer-trial)
retains two supported findings and an incomplete comparison. It does not change
review transport, usage admission, or semantic support qualification.

### Current checks and attribution

The current [Rust provider](../wbc/providers/rust/__init__.py) runs formatting
and Clippy in early checks, then adds tests in full checks. Clippy uses
`--all-targets` and `-D warnings`, plus the declared Cargo scope. The current
[Go provider](../wbc/providers/go/__init__.py) runs formatting and vet in early
checks, then adds ordinary and race tests in full checks. These checks preserve
the provider limits above. Tests, race detection, scans, and benchmarks are not
linters. A test command can pass without exercising the behavior in a rule.

The initial assessment found whole-command attribution. Current command-level
`MAPPING` values are below. Rust compiler diagnostics now have their own rule
attribution; command labels do not establish per-rule coverage.

| Language | Command action | Assigned rule IDs |
| --- | --- | --- |
| Rust | `format` | `API-01` |
| Rust | `clippy` | None; use diagnostic attribution below |
| Rust | `tests` | `DEP-01`, `TEST-01`, `TEST-02`, `DOC-01` |
| Go | `format` | `FMT-01` |
| Go | `vet` | None; use diagnostic attribution below |
| Go | `tests` | `DEP-01`, `TEST-01`, `TEST-02`, `DOC-01` |
| Go | `race` | `CONC-01` |

The initial Go path labeled every vet finding `FMT-01`; the initial Rust path
labeled every Clippy failure `TYPE-02`. Both now use exact diagnostic attribution
for the selected IDs below. The [Go output experiment](archive/MAINTENANCE-HISTORY.md#go-vet-output-experiment)
established that analyzer findings can exit zero, while compiler/setup failures
can coexist with JSON on nonzero exit. The Go provider handles both evidence types.
Command labels still do not establish full-rule coverage.
The [core](../wbc/core.py) preserves raw output and limits mechanical findings to
subduties. Full acceptance remains incomplete when semantic evidence is absent.

WBC does not translate baseline text into lint implementations or select an
explicit lint set for each rule. `-D warnings` does not enable allowed-by-default
lints. Project lint attributes can affect results; WBC cannot assume every project
has the same effective lint set. Extra commands can use the existing project
`checks` configuration. Their presence, tool versions, scope, and actual results
must be verified before claiming coverage.

### Reading the coverage tables

Each current-evidence cell describes a possible contribution from shipped checks,
not a full-rule pass. "None dedicated" means no built-in command specifically
checks that duty. Incidental compiler findings or project tests may still help.
Candidate cells name the next suitable mechanism, not qualified WBC support.
Every remaining duty still needs evidence or a valid scoped exception. Review
cannot replace missing runtime, scan, build, or measurement evidence.

Each final cell gives a violation case followed by an allowed case. These are
calibration specifications. Selected cases now have the controls recorded in the
development plan; the full table is not an executed suite. Each checker must state
which subduty it tests. For semantic cases, they test the review assessment rather
than require a linter to infer project intent. Do not report success for an entire
row because one sample passes.

### Rust coverage

| Rule | Current deterministic evidence | Candidate mechanism | Remaining duty | Violation / allowed case |
| --- | --- | --- | --- | --- |
| `ARC-01` | None dedicated. | Review state owners and representative call paths. | Clear responsibilities and invariant ownership. | Two components mutate one invariant without a contract / one small module owns it clearly. |
| `ARC-02` | Cargo metadata records dependencies; no boundary policy check. | Check an explicit dependency allowlist with existing metadata tooling; custom analysis only for an uncovered boundary. | Runtime data flow and justified boundary changes. | Core imports a forbidden adapter / core uses an allowed port. |
| `ARC-03` | None dedicated. | Review actual callers and change needs. | Whether abstraction serves a real use. | Unused interface hierarchy / one implementation behind a justified test boundary. |
| `TYPE-01` | Compiler checks Rust types; tests run existing cases. | Project tests for construction, mutation, and decoding paths. | Domain invariants and meaningful type distinctions. | Deserialization bypasses validation / all entry paths enforce the declared range. |
| `TYPE-02` | Clippy checks its effective lint set; tests may cover bounds. | Select existing conversion lints such as `cast_possible_truncation`; test declared boundaries. | Units, deliberate rounding, and failure semantics. | Unchecked narrowing loses required data / explicit checked conversion or specified wrapping. |
| `OWN-01` | Borrow checking and some Clippy diagnostics. | Select relevant existing ownership lints; inspect retention and measure claimed hot paths. | Whether copies, lifetimes, and shared ownership fit actual use. | Leaking storage to evade a lifetime / justified owned storage or shared ownership. |
| `API-01` | Formatter, compiler naming checks, and some Clippy conventions. | Configure existing naming and conversion checks where they match policy. | Names agree with units, effects, and caller expectations. | Read-like name hides a write / short but clear local name. |
| `API-02` | Compiler checks compiled callers. | Existing API-diff tooling and consumer or protocol tests. | Behavioral compatibility, visibility, and trait semantics. | Signature stays stable but wire behavior breaks / authorized versioned migration. |
| `ERR-01` | Some compiler and Clippy findings; existing failure tests. | Scoped existing panic-use lints as candidates; test external-input failures. | Panic reachability and justified invariants. | Malformed request reaches `unwrap` / test uses `unwrap` on its premise. |
| `ERR-02` | Some unused-result warnings; existing tests. | Existing result-use checks and error-classification tests. | Useful causes, retry distinctions, and logging boundary. | Error becomes a success-shaped default / documented harmless cleanup failure is ignored. |
| `ASYNC-01` | Compiler and applicable Clippy lock diagnostics. | Existing lock-across-await lints; targeted executor and contention tests. | Blocking duration, lock scope, and workload impact. | Blocking guard spans `await` / brief guard is released before `await`. |
| `ASYNC-02` | Some unused-result warnings; existing lifecycle tests if present. | Project lifecycle and overload tests; inspect task ownership. | Observe, stop, and await tasks; justify resource bounds. | Request input starts unbounded retained work / bounded workers have an explicit owner. |
| `ASYNC-03` | Existing tests only; no dedicated retry check. | Controlled cancellation, retry, and partial-effect tests. | Idempotency, remote effects, and shutdown completion. | Timeout is treated as proof a remote write stopped / operation has tested recovery. |
| `SAFE-01` | Compiler and effective safety-related Clippy lints. | Existing safety-documentation lints; Miri or other suitable project checks. | Preconditions and soundness across callers and foreign code. | Unsafe pointer use lacks a valid lifetime / justified FFI has documented and tested preconditions. |
| `SEC-01` | No dedicated security scan; existing tests may help. | Existing security analyzers and project authorization or redaction tests. | Threat model, trust boundaries, and sensitive data flow. | Authorized type exposes another user's record / access checks enforce the real ownership contract. |
| `DEP-01` | Cargo metadata, selected build/test scope, and lock/offline handling. | Declared MSRV and feature/target checks; existing dependency policy tools. | Dependency need, license policy, and full supported matrix. | Default build is claimed as all-feature evidence / the declared single target is checked. |
| `OBS-01` | Compiler checks formatting arguments; no logging-policy check. | Existing logging checks and output/redaction tests. | Useful context, duplication, and work-state visibility. | Multiple layers log the same failure / CLI uses `println` for its documented output. |
| `TEST-01` | Cargo executes existing tests. | Review independent oracles; targeted fault or mutation controls when useful. | Expected results come from a valid basis and detect meaningful defects. | Test copies the production algorithm / expected value comes from the protocol. |
| `TEST-02` | Cargo executes the selected test scope. | Project isolation and real-boundary checks; diagnose repeat failures where relevant. | Controlled time and state, representative boundaries, and valid evidence. | Shared global state makes tests order-dependent / isolated fixtures use controlled coordination. |
| `DOC-01` | Cargo test can run eligible doctests; no WBC-enabled presence lint. | Enable existing `missing_docs` for explicit API scope; select applicable documentation lints. | Documentation truth, invariants, examples, and design reasons. | Public contract is absent or contradicts behavior / private trivial helper needs no narration. |
| `PERF-01` | Some Clippy performance diagnostics; no benchmark command. | Project benchmarks for claims; source bounds and boundary tests for small work. | Representative workloads and justified complexity. | Optimization claim has no measurement / small bounded helper has inspectable bounds. |

### Go coverage

| Rule | Current deterministic evidence | Candidate mechanism | Remaining duty | Violation / allowed case |
| --- | --- | --- | --- | --- |
| `ARC-01` | None dedicated. | Review package responsibilities and state ownership. | Clear invariant owners and testable decisions. | Hidden global state crosses unrelated packages / small program has one clear owner. |
| `ARC-02` | Go enforces language import rules; no declared-boundary check. | Existing configurable import checks; custom analyzer only for an uncovered explicit policy. | Data flow and justified visibility changes. | Core imports a forbidden adapter / import follows the declared dependency policy. |
| `ARC-03` | None dedicated. | Review actual interface consumers and shared algorithms. | Abstractions serve a real caller. | Speculative interface per struct / small consumer interface isolates a real boundary. |
| `TYPE-01` | Compiler and existing tests. | Tests for zero values, constructors, mutation, and decoding. | Domain invariants across all entry paths. | Exported-field mutation bypasses validation / zero value is valid by contract. |
| `TYPE-02` | Vet detects selected conversion mistakes. | Existing conversion analyzers and explicit range tests. | Intentional overflow, units, rune semantics, and parse failure. | Narrowing silently loses required bits / declared wrapping has boundary tests. |
| `OWN-01` | No dedicated alias or retention check; race tests may expose some misuse. | Project aliasing and pool-lifetime tests; memory profiles for retention claims. | Mutation rights and retained-storage lifetime. | Returned pooled buffer changes under a caller / shared immutable slice has an explicit contract. |
| `API-01` | Formatter and selected vet signature checks. | Existing naming/style analyzers with scoped configuration. | Names match behavior and keep callers readable. | Name hides side effects / short local identifier is clear in context. |
| `API-02` | Compiler checks selected callers. | Existing API-diff tools and consumer/protocol tests. | Error, nil, wire, and embedded-method compatibility. | Stable signature changes nil semantics / explicit migration permits the change. |
| `ERR-01` | Vet checks selected defects; existing failure tests. | Existing typed-nil analysis and malformed-input tests. | Panic reachability and truthful failure results. | Success returns a typed nil inside a non-nil error interface / invariant panic has a valid basis. |
| `ERR-02` | Vet checks some `errors.As` misuse. | Existing unchecked-error analysis; error-chain tests. | Useful wrapping, error identity, and harmless exceptions. | Required write error is discarded / harmless best-effort cleanup is documented. |
| `CONC-01` | Vet includes lock-copy checks; full checks run race tests. | Keep those checks; add project invariant and contention tests when required. | Lock order, happens-before relations, and multi-field invariants. | Used mutex is copied / shared state uses a valid lock discipline. |
| `CONC-02` | Existing tests and race tests; no task-owner proof. | Project lifecycle and overload tests. | Goroutine ownership, channel closure, and resource limits. | Consumer exit leaves a producer blocked / cancellation releases and joins owned work. |
| `CONC-03` | Existing tests; no dedicated retry or remote-effect check. | Coordinated cancellation, duplicate-delivery, and shutdown tests. | Retry classification, idempotency, and durable effects. | Retry duplicates a durable effect / tested idempotency handles partial success. |
| `SAFE-01` | Vet checks selected unsafe/cgo mistakes; selected code compiles. | Applicable checkptr, cgo, sanitizer, or target tests. | Foreign lifetime, pinning, allocation release, and all preconditions. | Foreign code retains an invalid Go pointer / supported lifetime contract is enforced. |
| `SEC-01` | No dedicated security analyzer; existing tests may help. | Existing security checks and malicious-input or denied-access tests. | Authorization, path/URL scope, TLS intent, and secrets. | Input escapes an allowed resource root / legitimate access remains inside its boundary. |
| `DEP-01` | Module and tool identities, readonly resolution, selected builds/tests. | Declared version/matrix checks and existing dependency policy tools. | Dependency need, licenses, vulnerabilities, and all supported inputs. | Host-only pass is claimed as all-target evidence / explicit single-target policy is checked. |
| `OBS-01` | Vet checks selected formatting and logging-call mistakes. | Existing logging analysis and output/redaction tests. | Useful context, bounded cardinality, and duplicate logs. | Sensitive token enters a log field / simple CLI writes appropriate diagnostics to stderr. |
| `TEST-01` | Go executes existing tests; vet checks some test API mistakes. | Review oracles; selected fault or mutation checks when useful. | Tests detect relevant defects against independent expectations. | Assertion merely repeats mock setup / protocol-derived result fails under a relevant fault. |
| `TEST-02` | Ordinary and race tests run in selected scope. | Project isolation, coordination, and real-boundary checks. | Representative I/O, controlled state/time, and failure diagnosis. | Parallel tests alter shared environment / isolated tests coordinate without arbitrary sleeps. |
| `DOC-01` | Go test runs eligible executable examples; no dedicated presence check. | Existing exported-documentation/style checks for declared scope. | Accurate zero-value, error, ownership, and concurrency contracts. | Comment promises concurrency safety the code lacks / private trivial helper has no comment. |
| `PERF-01` | Existing tests; no benchmark/profile command. | Project benchmarks/profiles for claims; static bounds for small work. | Representative evidence and justified caching or pooling. | Cache is claimed faster without measurements / bounded helper needs no benchmark claim. |
| `FMT-01` | Gofmt and vet directly cover the base mechanical duties. | Keep these; select and pin extra analyzers only when policy needs them. | Required extra analyzer scope and reasons for suppressions. | Owned source is not gofmt-clean / optional style preference is validly omitted. |
| `CTX-01` | Vet checks lost cancel functions. | Existing context analyzers and cancellation-path tests. | Context ancestry, detached-work reasons, and request lifetime. | Returned cancel function is lost / deliberate background task has its own bounded owner. |
| `RES-01` | Vet checks selected defer and HTTP-response mistakes. | Existing resource analyzers and injected partial-I/O tests. | Every release path, important close errors, and accumulation. | Early return leaks an acquired body / cleanup preserves the required error contract. |
| `DATA-01` | Vet checks selected struct tags; existing codec tests. | Existing decoding checks and project protocol boundary tests. | Null/absent/zero semantics, precision, validation, and secrets. | Single-document decoder accepts forbidden trailing data / forward-compatible reader accepts allowed fields. |
| `DB-01` | Existing tests only; no dedicated transaction check. | Project database tests and existing query/security analysis. | Transaction scope, commit failure, isolation, and pool sizing. | Transaction path writes through the outside connection / rollback and commit failures are handled. |
| `NET-01` | Vet checks selected HTTP misuse; existing network tests. | Existing HTTP analyzers and slow-peer/body-limit tests. | Appropriate timeouts, streaming exceptions, and complete shutdown. | Untrusted body has no required bound / streaming uses suitable per-operation limits. |
| `FUZZ-01` | Go test can execute seeds; no timed fuzz campaign is built in. | Run a declared project fuzz command with explicit time and scope. | Useful properties, adequate corpus, and proportional need. | Seed-only run is claimed as a campaign / bounded helper has exhaustive cases. |
| `VULN-01` | No built-in vulnerability scan. | Project `govulncheck` or approved workflow with database freshness evidence. | Reachability, remediation, and permitted offline policy. | Missing scanner is called clean / current scan and justified remediation are retained. |
| `BUILD-01` | Selected tags/host inputs are recorded; unsupported layouts are rejected. | Explicit matrix and generation checks from project policy. | All supported configurations and reproducible generated inputs. | One host pass is claimed as cross-platform proof / declared target and generation inputs are verified. |

### Tool selection and custom-rule boundary

Use this order for each mechanical subduty:

1. Configure a suitable existing compiler, formatter, or lint check.
2. Reuse a suitable existing analyzer, test, scanner, or project command.
3. Add a small custom analyzer only when an explicit, stable predicate remains
   uncovered. Record its scope, legitimate exceptions, and toolchain support.
4. Use semantic review for the remaining contextual judgment. Require actual
   external evidence when the rule calls for tests, scans, or measurements.

Do not enable every optional lint group as a substitute for this assessment.
Do not turn justified uses of `unwrap`, `clone`, shared ownership, interfaces,
or detached work into blanket violations. A pattern detector can identify a
review candidate without proving a baseline violation. A missing document is a
mechanical fact; an incorrect contract requires comparison with actual behavior.

No custom analyzer is selected by this assessment. Explicit dependency boundaries
are a possible candidate only if existing configurable tools cannot express the
project's policy. Go offers the existing `go/analysis` interface. Adding a Rust
lint requires real analyzer logic and tests; baseline JSON is not a Clippy plugin.
Keep any selected checker callable outside WBC. Use the existing provider or
project-check path rather than add a second analysis engine to the core.

For each selected check, record the tool version, lint ID or command, effective
configuration, source/build scope, evidence limits, and residual semantic duty.
Do not weaken baseline acceptance to make this mapping easier. The
[development plan](archive/MAINTENANCE-HISTORY.md#lint-evidence-improvement) owns delivery order.

### Minimal integration design

The Rust and Go diagnostic-attribution slices below are implemented. Other
candidate checks in the coverage tables remain proposals. The bounded Rust experiment
rejected blanket activation of the conversion lint because a valid intentional
conversion failed. Cargo manifest lint settings already work through WBC. No new
lint configuration API or reviewer pipeline is added.

Use existing lint capabilities to improve WBC's deterministic evidence and its
handoff to semantic review. Keep language-specific selection and diagnostic
interpretation in the provider. Keep execution, freshness, and acceptance in the
shared core. Do not add a coverage service, rule DSL, plugin loader, separate
subduty verdict engine, or another review stage.

The existing review request already includes `checks`, tool identities, scope,
configuration, and raw evidence through `wbc.review_protocol.material`. Reuse that
path. Rust check records now include `diagnostics` with `code`, `level`, `message`,
primary `locations`, and `rule_ids`. The provider reads the existing Cargo JSON
output from Clippy and test commands. It maps only `missing_docs` to `DOC-01` and
`clippy::cast_possible_truncation` to `TYPE-02`. Other codes, including compiler
errors, have empty `rule_ids`. Duplicate target diagnostics remain intact.

For a failed check with error diagnostics, the core emits one mechanical finding
per error. Each finding carries `diagnostic_code`, its own rule IDs, message,
primary locations, and the existing raw-evidence links. It does not associate a
secondary span with the primary fault. A failed check without structured errors
keeps the command-level fallback, including plain test failures. The Clippy
fallback has empty rule IDs. Unknown execution and passing checks do not produce
source findings, even when their retained output contains diagnostics.

Malformed/non-diagnostic lines remain in raw output. No code is guessed from text.
Status restores the same details from current bound evidence. The existing review
material includes the check records without a new transport or prompt change.
A quiet lint run does not prove that an optional lint was enabled or that every
relevant path was checked.

Go vet now uses `-json` with the same default analyzers, module policy, and build
tags. The provider decodes concatenated JSON objects from stdout and maps only
`lostcancel` to `CTX-01`, `copylocks` to `CONC-01`, and `errorsas` to `ERR-02`.
It normalizes absolute positions inside the work copy to project-relative paths.
Other analyzer IDs remain visible with empty rule IDs. No analyzer ID is inferred
from message text. The provider runs vet once, after its existing package selection.

Parsed analyzer diagnostics mean a checker failure even with process exit zero.
On nonzero exit, the existing source/setup distinction also applies to stderr.
Recognized compiler errors become unmapped diagnostics alongside analyzer findings;
setup or unrecognized execution failures remain gaps. An unsuccessful command
cannot establish complete analyzer coverage. Empty, malformed, truncated, or
unsupported JSON results, unexpected stderr, and failed package selection also
retain a `scope_gap`. Valid diagnostics read before an incomplete sibling remain
visible. Without a supported finding the result is incomplete; with one it fails
and remains incomplete. Interrupted execution supplies no current findings.

This reuses the core's existing `scope_gap` completeness check and diagnostic
projection. The core now reports the gap beside a source finding and preserves a
provider gap when adding an outer scope gap. It does not add a second verdict
engine. Evidence freshness, review admission, and whole-rule acceptance remain
unchanged. All raw output stays linked, including malformed output and errors.

The reviewer still receives every complete baseline rule and scoped exception.
It can use verified mechanical results without repeating their execution. It must
assess the remaining semantic requirements, applicability, and evidence limits.
A mapped diagnostic is evidence for a subduty, not a new whole-rule verdict.
No model call, semantic exclusion, or acceptance change follows from a lint pass.

Select optional lints only after checking their scope and legitimate exceptions.
In the current pipeline, `-D warnings` can make a warning block review admission.
A candidate pattern must not become a mandatory failure unless it establishes the
scoped mechanical violation. Keep ambiguous patterns for semantic assessment.
Prefer existing lint settings and source suppressions when they express the rule;
a suppression alone does not discharge the baseline obligation.

### Validation

Validate selected checks with the case pairs above, including baseline exceptions,
test code, generated files, selected targets, and relevant version differences.
Retain durable regression definitions in the repository. Keep generated projects
and run evidence outside product trees. Missing tools, unsupported scope, stale
inputs, and interrupted runs must remain incomplete. Verify diagnostic attribution
as well as the subprocess exit code. Run relevant regressions and real Go/Rust
checks after provider or runtime changes. Protocol tests do not establish semantic
accuracy or new native-host support.

The improvement must yield a concrete result: detect a selected mechanical defect
or attribute an existing diagnostic correctly, while preserving allowed cases and
all semantic obligations. Keep the same existing check/review path. This work adds
no product-replacement comparison or paid evaluation campaign. Do not claim lower
model cost or better semantic accuracy without separate evidence.

### Tool references

These sources describe available tool capabilities. They do not prove activation
or accuracy for the locally selected toolchain:

- [Clippy usage and lint selection](https://doc.rust-lang.org/clippy/usage.html).
- [Clippy lint catalog](https://rust-lang.github.io/rust-clippy/master/index.html).
- [Rust allowed-by-default lints](https://doc.rust-lang.org/rustc/lints/listing/allowed-by-default.html).
- [Adding Clippy lints](https://doc.rust-lang.org/clippy/development/adding_lints.html).
- [Go vet checks](https://pkg.go.dev/cmd/vet).
- [Go analysis interface](https://pkg.go.dev/golang.org/x/tools/go/analysis).
- [Staticcheck catalog](https://staticcheck.dev/docs/checks/).
- [Go race detector limits](https://go.dev/doc/articles/race_detector).

## D2 explicit review contract

`wbc review --project /absolute/language-root --language go --json` is explicit.
It does not install a host hook, schedule automatic review, or launch the coding
agent. `wbc.core.operate("review", ...)` uses the same D1 binding and verdict
functions. An optional `cancel` threading event cancels only WBC-owned work.
CLI SIGINT and SIGTERM cancel the review path. No automatic reviewer retry exists.

Review needs an explicit `.wbc.json` `review` object. It has these fields:

```json
{
  "model": "gpt-6.1-sol",
  "reasoning": "medium",
  "max_calls": 1,
  "token_budget": 50000,
  "reservation_tokens": 50000,
  "timeout_seconds": 120,
  "deadline_seconds": 180,
  "request_bytes": 524288
}
```

The example above configures a separate Codex process. A coding agent reviewing
in its own session needs no such object. `reasoning` defaults to `medium`; other
fields are required. Tokens are observed input plus output. Cached input stays
inside input and is also reported separately. These settings are admission and
observed-usage controls, not a provider spending guarantee. Command output remains
bounded by D1's 4 MiB limit. The review material limit is at most 2 MiB.

### Prerequisites, context, and transport

Reuse only matching, complete full deterministic evidence. Otherwise run full D1
checks. A source failure, missing tool, unsupported layout, or incomplete check
blocks reviewer dispatch. Current checker failures remain actionable and return
1 even when semantic work is missing. Before dispatch, validate source, tools,
configuration, policy, snapshot, and retained check output again.

The request includes every original rule definition and explicit scoped exception,
project facts and contract files, the full current root, source hashes and numbered
lines, language scope, actual check argv, tool identity, outputs, and limitations.
It does not inherit the author's coding conversation. Its `change` field declares
`full_current_root` with an exact source manifest. It does not invent a Git base
or historical API contract. Historical compatibility stays unknown when it needs
an unavailable baseline. D2 does not add changed-source semantic caching.

No rule or file is silently truncated to fit a prompt. Oversized, non-UTF-8,
binary, or credential-like source material blocks dispatch with a concrete reason.
This is a review-material limit, not an expansion of D1 language support. D1's
unsupported language layouts remain unchanged.

The built-in transport uses one fresh `codex exec` context with read-only sandboxing,
an empty temporary working directory, an isolated reviewer profile, and the user's
own Codex authentication reference. The reference is removed after the call.
Credentials are not copied into artifacts or prompts. User/project rules, memory,
plugins, MCP apps, and model tools are disabled. Only the two diagnostic request
hooks in the isolated profile are enabled. They require normal native `/hooks`
review and trust. WBC never writes or copies active trusted hashes. No coding-agent
lifecycle hook is installed.
The controller supplies all evidence. Any observed tool use invalidates semantic
output. No resume, fork, delegation, or conversation inheritance is used.
The event parser permits only the exact inspected multi-agent deprecation advisory
as an `item.completed` error item with no fields beyond `id`, `type`, and `message`.
Its raw event remains in the hashed execution output. Changed messages, other
error events, and tool activity still invalidate semantic output. This exception
does not supply a missing completion event or usage receipt. Diagnostics separate
protocol rejection, nonzero exit, incomplete turns, and stopped non-JSON responses
from discarded JSON output after a cutoff. No tool-disabling setting changes.

The transport follows the [official non-interactive interface](https://learn.chatgpt.com/docs/non-interactive-mode)
and the locally checked CLI options. This reviewer transport is separate from a
native coding-agent lifecycle integration. Model availability is account-specific.

### Reports, freshness, and acceptance

The baseline-only reviewer response uses transport schema version 2. A citation
to a unique path needs only `path`, `line`, and `end_line`. If several items
share a path, the request gives each a `material_id`. The reviewer must copy
that ID into its citation. Both review protocols use this rule.

For example, a project can contain a file named `@checks/0/tests.out` while a
check delivers output with that same name. Each ID identifies an item by its
origin and zero-based position in the frozen request's `source_files` or
`evidence_files` list. The controller resolves the path and ID together.
A missing ID on a shared path or an ID that was never delivered for that
path invalidates the row. Other valid rows keep their verdicts.

The controller checks the integer line range on the resolved item and takes
the quote and digest from that item. Only a resolved project source item
satisfies the source-evidence requirement. A row can also cite command
output. The reviewer supplies each judgment and chooses each citation.
Extra wire fields invalidate the row. WBC retains the raw wire report and
its canonical form with hashes. Baseline wire reports expand to version 1.

The baseline canonical report uses schema version 1 with a matching `review_id`, `binding_hash`,
and one row for each rule. Each row has `id`, `status`, `reason`, `assessment`,
`evidence`, `missing_evidence`, `trigger`, and `consequence`. Assessment records
scope, verification, counterexample search, and limits. Status is `pass`,
`violation`, `unknown`, `not_applicable`, or `excluded`.

If an optional profile adds semantic duties, request version 2 selects wire
report version 4 and canonical report version 3. Each row identifies its
obligation with `pack_id`, `pack_version`, `id`, and `scope`. Both reports
echo the review ID, project binding hash, and `request_hash`. The last field
is the SHA-256 digest of the serialized request before adding that field.
It covers the ordered qualified obligations and definitions, their exceptions,
the delivered source and check evidence, and the call identity. The controller
validates citations against the same bytes it hashed for the request.

Row order has no meaning. A bare, missing, duplicated, or unselected identity
cannot establish that duty. A valid sibling finding survives a row error. A
report from another request supplies no current assessments. Validated composed
rows retain their originating review ID and request hash. An incomplete later
call on the same project binding keeps a prior confirmed violation for the same
identity and retains its original artifacts. `status` checks the published
record, request, and matching report and receipt before reusing current rows.
It compares current assessments with the validated response. For a carried
violation, it checks the original request, project binding, and assessment.

Each complete semantic verdict needs source citations. Each canonical citation supplies
`path`, `line`, `end_line`, `sha256`, and the exact quoted lines. It retains
the `material_id` for a shared path. WBC validates
paths against delivered material, ranges against original lines, hashes against
bytes, and quotes against text. Unknown rows need precise missing evidence.
Violations need a trigger and consequence. A reviewer cannot invent a project
exclusion or use `not_applicable` to waive universal baseline duties.
Conditional applicability still needs a source-backed semantic judgment.

Invalid, missing, or duplicate rows become unknown. Valid sibling violations remain
visible. An invalid top-level report identity supplies no semantic verdicts.
`report_valid` records protocol validity, not judgment accuracy. A whole-policy
pass needs every duty satisfied or validly excluded, full deterministic evidence,
complete usage, and no unresolved review limit. All operations use the existing
exit-code precedence table. No exit code grants repair or paid-call permission.

WBC monitors source changes during review, cancels its process group when needed,
and validates all bindings before delivery. Late, cancelled, timed-out, or stale
output cannot supply a new current semantic finding. Evidence remains historical.
`status` joins the latest check with matching semantic evidence and never invokes
a model. A new source state drops old semantic authority. An unknown response or
failed rebuttal does not erase a previous confirmed finding on the same binding.
No application repair, author waiver, or acknowledgment-only loop is added.

### Bounded cancellation and result cutoff

The shared command runner first sends SIGINT to its owned leader when verification
times out, is cancelled/interrupted, becomes stale, or reaches a limit. It does not
interrupt the whole group at this point. Receipt-writing children can finish during
a bounded grace period. The current default is two seconds, capped by the remaining
outer deadline. An expired outer deadline leaves zero grace. A second interruption
or excessive output ends the grace period without restarting its clock.

At the cutoff, WBC sends SIGKILL to the remaining owned process group and reaps its
leader. The forced reap wait is capped at one second. OS signal delivery and
scheduling are not a wall-clock completion guarantee. The receipt records the
signal target, configured/effective grace, actual grace duration, cutoff reason,
forced group cleanup, errors, and leader reaping. A cleanup failure keeps review
usage incomplete and blocks later paid work. No unrelated process or process-name
search is part of cleanup.

The execution stop reason is final before draining starts. A cooperative exit 0,
completed stream, or full pass report emitted during cleanup cannot change a timeout,
cancellation, interruption, stale result, or deadline into success. Raw late output
and valid request receipts are retained. Usage may be reconciled independently;
late semantic output is discarded. A current supported finding cannot be erased
by a late pass. Missing or inconsistent usage remains unknown.

Normal completion sends no interrupt. Remaining children are still cleaned up, and
their drain cannot extend the command or outer verification deadline. These changes
add no review time, model allowance, retry, or native-host integration. Offline
process controls do not establish why a model ran past 240 seconds or guarantee
that a native program/provider will emit a usable Post receipt.

The later [transport assessment](archive/MAINTENANCE-HISTORY.md#reviewer-transport-and-receipt-assessment)
used actual Codex 0.169.0 with loopback synthetic responses. It confirmed that
output without a terminal event can leave usage unknown, and that a successful
stream retry does not erase an earlier incomplete receipt. It also found a
separate host-advisory parser issue. These observations do not identify the cause
of the live stalls, change admission, or establish provider billing totals.

### Allowances and receipts

External state stores `review-usage.json` with a digest and a process lock.
Allowances apply cumulatively to the selected project and language in that state
location. Source edits do not reset calls or observed tokens. A reservation is
written before the reviewer starts. A busy or unsettled reservation blocks another
call. A process crash leaves an unsettled reservation; WBC does not guess its cost.
A new explicit invocation always requests a fresh reviewer, within the allowance.

The reviewer profile is under the external project state at `reviewer-home`.
WBC creates only its own hook definition and minimal settings. It reports missing
normal native trust before reserving or dispatching a paid call. Unexpected profile
settings or auth files block dispatch. The CLI does not open a TUI or approve hooks
automatically. The current qualification used the native UI directly; installation
and host timing remain outside D2.

`PreModelRequest` and `PostModelRequest` invoke the bundled diagnostic collector.
It returns `{}` and supplies no model context or decision. The collector writes to
the call's external `request-receipts` directory, outside the temporary workspace
and reviewer profile. Each envelope binds review ID, call binding, expected model,
native session/turn, event ID, sequence, timestamp, outcome, and native counters.
For baseline reviews the call binding is the project binding hash. For composed
reviews it is the exact request hash, which includes that project binding.
The reservation, execution receipt, and diagnostic events use the same call
binding. The controller checks it against the dispatched request and verifies
the event stdout bytes before using them for the report and usage accounting.
One call can assess many duties. WBC counts its tokens once. Each verdict
needs its own valid assessment and evidence.
The collector retains only the allowed fields. Transcript paths, prompts, credentials, and
arbitrary error text are not copied from the hook input.

Before returning, the collector flushes and fsyncs the record, atomically renames
it, and fsyncs the parent directory. Sequence allocation uses a process lock.
Unfinished `.pending` files remain evidence gaps. Bounds are 64 KiB per payload,
256 records, and 1 MiB total receipt input. Cleanup removes the temporary workspace
and auth reference, not request receipts. WBC retains the native-approved profile
for future explicit calls; a changed definition needs fresh native review.

Reconciliation requires ordered Pre/Post pairs for every observed request. It
validates identity, digest, sequence, model, native session/turn, outcome, and every
counter. Duplicate, missing, malformed, unpaired, or mismatched records remain
unknown. Failed native request attempts remain accounted for. If the stream has
completion usage, its counters must match the request sums. Cached input remains
inside input and is also reported separately. Complete Post receipts can preserve
observed usage after an outer timeout or cancellation without accepting semantic
output. An unfinished request or unavailable usage keeps the complete total null.

The result retains native and request counters separately, plus the known counters,
Pre/Post counts, and complete/partial status. Unknown usage blocks later paid calls,
including when a current finding returns 1. Call/token exhaustion and a failed local
reservation state the actual limit. A reservation overrun also blocks later calls.
Reservation and settlement files are flushed before returning. No automatic budget
reset or old-ledger reconciliation command is added.

Before launching the reviewer, WBC retains and flushes `dispatch.json` with actual
argv, options, binding, rule count, and prompt/schema/collector/profile hashes.
Collector source bytes are copied into the run evidence. The isolated profile's
current hashes are checked before dispatch and delivery. Historical usage binds
immutable run copies and receipts, not mutable profile or package files.

The earlier [stream-only limitation and offline audit](archive/DEVELOPMENT-HISTORY.md#offline-comparison-after-the-d2-timeout)
remain historical evidence. Durable capture cannot recover the old absent receipt
or turn its unknown cost into zero. Historical follow-up allowances and context
ceilings applied only to those trials. They do not authorize new calls or define
current runtime limits. Current admission uses the explicit project review policy.
Observed token bounds are not a provider spending guarantee.

Each attempt retains the request, prompt, schema, JSONL events, stderr, execution
receipt, validated rows, report when available, usage, and result outside the
candidate tree. Snapshot, output, and usage receipt hashes are checked on reuse.
Report validity, semantic verdict, usage completeness, model receipt, and full
acceptance remain separate. No native lifecycle or general quality claim follows
from these controls. Qualification results belong to the
[D2 verification record](archive/DEVELOPMENT-HISTORY.md#d2-verification).

## Host and reviewer boundary

A host event is a hint to inspect current inputs. The host adapter calls shared
operations and maps their result into the native model context. It does not parse
only tool names as proof of edits or maintain a separate acceptance state machine.
Use small session metadata only for duplicate suppression, delivery, interruption,
and the continuation count for the originating turn.

The shared `prepare` guidance, installed project skill, and Codex feedback direct
the coding agent to review each iteration that changes code or tests. The agent
records its semantic verdict in the session before proceeding and reviews any
repair on the changed revision. This instruction applies to both language packs.
Delivery of the instruction does not create a reviewer receipt.

The routine completion event runs checks. The shipped integration starts semantic
review only on an explicit request after admission. The PRD's conditions for any
future automatic policy do not imply current automatic-review support. Only a new
actionable finding requests repair continuation. Unknowns and limits remain visible
without paying for an acknowledgment-only loop.

Bound reviewer context includes the current source/change, complete assigned duties,
project contracts, and actual checker provenance. Use existing receipt/material
mechanisms before adding retrieval machinery. Diagnostic usage hooks may record
attempt outcomes; they cannot inject author context or change reviewer decisions.
Missing provider usage stays unknown. Cancel only WBC-owned work and discard late
results, including after source changes and user interruption.

Codex is the first native target because bounded native controls were exercised.
CLI use remains available to other agents. Claude Code/Pi automatic activation and
long-session compaction are separate qualifications, not assumed compatibility.

## Reuse and compatibility

Use selective extraction from the existing Go and Rust products. Their engines,
configuration, build scope, and lifecycle workflows differ. Shared function names
do not establish compatibility. The [recorded source comparison](archive/CORE-BOUNDARIES.md#source-comparison-and-extraction-choice)
retains the source identities and the original measurements.

Keep language behavior in its provider. Reuse shared validation, bounded execution,
guidance, and evidence mechanisms only after relevant regression checks. Do not
import all indexing, planning, or historical edit-semantic paths into the core.
Existing `wbg` and `wbr` entry points stay unchanged during initial extraction.
WBC's selected semantic cadence is an intentional product behavior choice, not a
pure package rename.

The [development plan](DEVELOPMENT-PLAN.md) is the only current delivery sequence.
It owns milestone state, dependencies, and completion evidence.


## Release support matrix

This matrix separates the package requirement from observed qualification.
The accepted D6 artifact retained the D5 runtime. The later project-skill change
modified installer runtime; its verification is recorded in the
[project-skill maintenance record](archive/MAINTENANCE-HISTORY.md#project-local-agent-skill). The
[D6 record](archive/DEVELOPMENT-HISTORY.md#d6-implementation-2026-11-12) remains
historical artifact evidence. Later runtime changes have separate records for
[Go attribution](archive/MAINTENANCE-HISTORY.md#go-diagnostic-attribution-implementation),
[Rust attribution](archive/MAINTENANCE-HISTORY.md#rust-diagnostic-attribution-implementation),
[package updates](archive/MAINTENANCE-HISTORY.md#hosted-package-update),
[Codex 0.169.0](archive/MAINTENANCE-HISTORY.md#codex-01690-compatibility), and
[integration refresh](archive/MAINTENANCE-HISTORY.md#owned-integration-refresh).
The [installed profile verification](DEVELOPMENT-PLAN.md#installed-profile-verification)
records the later Go and Rust structure checks.

| Area | Qualified path or requirement | Boundary and fallback |
| --- | --- | --- |
| Package | Self-contained `py3-none-any` wheel; Python 3.12+; no runtime dependencies | Wheel tagging does not prove every Python version or platform |
| Observed platform | macOS arm64, Python 3.12; POSIX installation with flock, hard links, directory fsync | Other POSIX platforms need local verification; Windows installation is unsupported |
| Go tools | Local Go and gofmt; vet/test/race; observed Go 1.27.3 on darwin/arm64 with C compiler and CGO for race | Required toolchain must exist locally; missing race support stays incomplete |
| Go roots | One module root; declared tags; readonly module resolution | No go.work, nested modules, vendor, local replacements, symlinks, or mixed manifest root |
| Go structure | Installed `go-http-servemux` profile on Go 1.27.3, darwin/arm64 | Direct ServeMux registration and test discovery. Indirect wiring keeps a gap. |
| Rust tools | rustup-selected Cargo/rustc/rustdoc, rustfmt, Clippy; observed 1.99.1 aarch64-apple-darwin | Install required components and dependencies first; offline defaults need cached dependencies |
| Rust structure | Installed `rust-cargo-library` on Cargo/rustc 1.99.1, darwin/arm64 | One selected library, direct module declarations and standard libtest discovery. Unsupported expansion leaves a gap. |
| Rust roots | Cargo workspace root; members and path dependencies inside root; explicit members/features/target | No inherited member root, external Cargo paths, Cargo config or arbitrary wrappers; no alternate-matrix inference |
| Reviewer | One fresh read-only `codex exec`; explicit model/reasoning/allowances; normal authentication and exact diagnostic-hook trust | Model availability is account-specific; unavailable tools, missing trust, limits, or unknown usage stay incomplete |
| Codex lifecycle | 0.167.2 D4 qualification; 0.169.0 actual native deterministic controls; separate Go/Rust roots and normal folder/hook trust | Real-model receipt and interpretation were not retested on 0.169.0. Other versions, remote/subagent lifecycle, and uninterrupted compaction remain unqualified |
| Structure guidance and checks in coding sessions | Codex CLI 0.170.0, gpt-6.2-astra at low reasoning effort, through the explicit installed CLI bridge. Both arms passed first-resource creation, extension and drift repair on Go 1.27.3 and Cargo/rustc 1.99.1 on macOS arm64. | Five of six original pairs completed and tied. A separate Go first-resource guidance-only run tied the retained checks run. Native product-hook delivery and full policy acceptance require separate evidence. [Stage 6 results](DEVELOPMENT-PLAN.md#stage-6-installed-agent-trial) |
| Other agents | Explicit CLI operations | No qualified automatic lifecycle adapter |
| Acceptance | Selected checks and source-backed semantic assessments with complete usage | No mixed-language aggregate/interface acceptance, protected merge gate, general semantic accuracy, quality gain, cost saving, or spending guarantee |

Go requires its declared module/toolchain and any build dependencies. Rust requires
its declared edition/MSRV, selected target, features, components, and dependencies.
A successful local build does not prove an MSRV or alternate target matrix.
Project release policy, workload, benchmark goals, system libraries, generators,
and build-script inputs need explicit facts and evidence. WBC does not infer them.
The complete provider limits remain in [provider support](#d1-provider-support-and-limits).

## Controlled opt-in adoption

The project owner must opt in before a real project's integration changes.
A release rehearsal on a disposable fixture is not user adoption. WBC does not
redirect `wbg` or `wbr`, migrate their reports, or remove their files.

1. Identify the canonical language root and inventory its manifests, workspace,
   tags/features/targets, generated inputs, toolchain, environment, and build
   dependencies. Check the support matrix before installing. Save the existing
   configuration and integration bytes, modes, and paths outside the project.
2. Export the old tool's complete resolved obligations. Compare every pack ID,
   version, rule ID, definition, scope, and exception with `wbc prepare --json`.
   Preserve all 30 Go or 21 Rust rules. Compare exception reasons and exact scope;
   WBC currently supports only whole-root exclusions. Do not assume a renamed
   command preserves old scheduling or acceptance semantics.
3. Compare declared project facts, contracts and their bytes, build inputs,
   environment bindings, tool selections, and selected build matrix. Record each
   difference and its consequence. Resolve unsupported layouts or keep the old
   integration. Missing evidence remains unknown; do not translate it into an
   exclusion. Old WBG/WBR reports remain historical inputs.
4. Choose a dedicated external state path. Use CLI-only `install` and `doctor`
   first. Existing valid `.wbc.json` stays unchanged. Add actual facts, contracts,
   inputs, and bounded explicit review policy as needed. Keep review scope as the
   full current root. Setup preserves existing policy and usage.
5. Run `prepare`, early and full `check`, explicit `review`, and `status` with the
   same root, language, and state. Inspect exact argv, tools, scope, findings,
   missing duties, and usage. The agent owns repair or evidence-backed rebuttal.
   After each repair, obtain fresh verification. Do not require full acceptance
   merely to declare a valid rehearsal complete.
6. Only after reviewing unresolved differences, opt in to a selected integration.
   If old hooks overlap, the owner chooses and backs up the exact old hook change.
   WBC does not disable them. For Codex 0.167.2 or 0.169.0, add `--host codex`, then inspect
   normal folder trust and `/hooks`. Unowned hooks cause incomplete setup and
   remain untouched. CLI-only use remains available.
7. Rehearse rollback with `uninstall` using the original state. Verify old tooling
   and unrelated files still match the inventory. WBC removes only its unchanged
   owned publications. Edited files, replacements, or missing witnesses need
   manual resolution. Pre-existing policy remains. Preserve state, evidence,
   reviewer profiles, and usage. Restore an owner-selected old integration from
   its backup if it was changed. Removing the dedicated Python environment is a
   separate owner action after native hooks that point to it have been removed.

This procedure does not promise equivalence with legacy semantic scheduling.
Any unresolved rule, fact, build, or integration difference must be visible before
switching. The [D6 record](archive/DEVELOPMENT-HISTORY.md#d6-implementation-2026-11-12)
identifies actual rehearsals and their limits.


## Publication packaging

The build backend requires setuptools 77.0.3 or later for SPDX license metadata.
The package declares the MIT expression and includes `LICENSE`.
The package includes its Markdown README, project URLs, keywords, and supported
Python/platform classifiers as distribution metadata. The classifiers describe
requirements and intended use; the release support matrix owns qualification.
Publication-only packaging retained the original runtime and baseline bytes.
The later project-skill installer change is tracked in the current plan.

`MANIFEST.in` includes source, complete rule data, current and historical docs,
and durable Python verification controls in the source distribution. The wheel
contains the runtime/data and distribution metadata. Generated trials, caches,
credentials, and external acceptance artifacts are not build inputs.

`tests/package_smoke.py` builds a source archive, extracts it safely, and builds
the wheel from that extracted tree. It removes copied build trees before
installed execution and checks the installed long description and version.
Both artifact identities remain in the external smoke directory. This checks
source-release completeness without claiming byte-identical archive reproduction.


## Agent skill contract

`wbc/skills/wbc/SKILL.md` is the canonical self-contained CLI guidance. It ships in
the source archive and wheel as package data. Read it through `importlib.resources`
from the selected WBC environment. It delegates complete obligations to `prepare`,
current results to `status`/`check`, and explicitly requested semantic work to
`review`. It adds no checker, rule list, verdict engine, or agent launcher.

`install` publishes `.agents/skills/wbc/SKILL.md` only in the selected project.
It appends a JSON binding with the canonical root, language, and exact external
state, so the agent does not guess a default when setup used custom state.
The entire guidance and binding are covered by the publication hash. Generated
bindings and hard-link witnesses are local installation state. They are not
portable across checkouts; a copied unowned skill is preserved, not adopted.
No user/global skill path is written. The project skill folder is a repository
scope in the [official Codex skill documentation](https://learn.chatgpt.com/docs/build-skills).
Other agents need their own compatible discovery path; this does not add native
host qualification. Hooks remain the native timing mechanism.

The external `skill-installation.json` journal reuses the existing pending
publication, permissions, hash, and retained hard-link witness protocol. Its
witness stays beside the skill. Setup rejects an unowned skill, even with matching
bytes, and symlink ancestors. User content is never merged or overwritten.
Unchanged owned content can be refreshed by explicit scoped installation.
A partial installation can leave a valid policy; repeat setup with the original
state or remove owned publications. `doctor` does not finish pending publication.
It reports a missing, changed, or replaced skill as incomplete. Legacy policy-only
installs need an explicit repeat `install` to add their skill.

`uninstall` removes only an unchanged owned skill, before removing CLI policy.
It leaves directories, unrelated skills, and external evidence intact. Edited
witness bytes also require manual resolution. A different state cannot adopt the
skill. A new packaged skill hash is reported by `doctor` and refreshed by repeating
`install` with the original bindings. Package upgrades alone do not change project
instructions. Setup success is
publication, not observed skill discovery, hook activation, or model receipt.

Skill Markdown is outside the core runtime-identity inventory of Python/JSON
files. Skill packaging does not invalidate unchanged runtime evidence or grant
a project semantic acceptance. Package smoke verifies the distributed skill bytes
against the canonical source.
