# Architecture

Date: 2026-11-13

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

## Small callable surface

These operations define the callable responsibilities. Exact flags and the
versioned wire schema settle with implementation. This table is not an installation
guide; use the development plan for delivered capability.

| Operation | Purpose | Paid reviewer work |
| --- | --- | --- |
| `prepare` | Resolve and return the installed pack's full obligations, contracts, facts, limits, and feedback instructions | Never |
| `check` | Run early or full deterministic checks for an explicit project/scope | Never |
| `review` | Explicit semantic checkpoint; obtain or reuse matching full checks, then assess the required rules | Only after admission |
| `status` | Read current evidence, findings, missing duties, freshness, and usage | Never |
| `install` | Select a built-in language pack for a project; optionally configure a qualified native host | Never |
| `doctor` | Inspect installation, tools, declared facts, and host setup | Never by default |
| `uninstall` | Remove only WBC-owned installation changes; retain user files and evidence | Never |

Use one project option and one JSON result form across languages. An early/full
selection belongs to `check`; it is not a separate workflow phase. Manual review
must work without a new edit or a native hook. The exact flags and file schema
can follow implementation needs; do not ship competing public spellings first.

Installation selects a built-in pack. It is not a project launcher or an arbitrary
remote plugin installer. Repeated installation must be idempotent. Record owned
edits, preserve other hooks/instructions, and support rollback. Use the host's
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
`status` for that full policy returns 2 unless a confirmed current violation makes
it return 1.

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
Codex 0.167.2 is qualified within the [D4 contract](#d4-codex-adapter-contract).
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

The JSON result has `schema_version: 1`. It includes `requested_scope`, `binding`,
`checks`, `obligations`, `findings`, `gaps`, `semantic_status`,
`full_policy_acceptance`, `assessment_complete`, `freshness`, and `exit_code`.
Human output, JSON, and native context retain the same support limits. These
limits name the qualified Codex version and separate language roots. They also
retain the unqualified compaction, version, remote/subagent, and aggregate paths.
`prepare` succeeds for guidance delivery to the caller only. Its result does not
establish model receipt. `check` evaluates its deterministic scope. `status`
evaluates full policy against the latest retained check. Each non-excluded rule
keeps a `not_run` semantic row until explicit review supplies evidence. A checker failure maps
to a mechanical subduty finding; it does not claim a complete semantic judgment.
Without a review attempt, paid usage is `not_applicable`, with zero paid calls
and no fabricated usage total.

### D3 CLI installation contract

`install`, `doctor`, and `uninstall` use the same required `--project`,
`--language`, optional `--state`, and `--json` arguments as the other operations.
All commands use `wbc.core.operate` and the shared exit-code table.

```sh
wbc install --project /absolute/language-root --language go --json
wbc doctor --project /absolute/language-root --language go --json
wbc uninstall --project /absolute/language-root --language go --json
```

Installation selects CLI-only use by default. It needs no native coding agent, reviewer
profile, credentials, or trust change. No existing instruction file or hook is edited. A project-local agent skill is
published as described in the [skill contract](#agent-skill-contract).
The policy configuration path remains `.wbc.json`. A fresh installation
creates schema version 1 with the selected language and mode `0600`. An existing
valid configuration is retained byte for byte. Its omitted language still uses
the explicit CLI language. Invalid configuration is not overwritten. Setup does
not add review policy or reset any usage ledger.

The existing external project/language state directory holds `installation.json`
and `installation.lock`. The ownership journal records the canonical root,
language, pending/installed/removed state, intended configuration creation,
SHA-256, permissions, and a unique `.wbc-install-<id>.tmp` project path.
Existing configuration has no WBC-owned edit. Installation uses a process lock
and flushes the journal before publishing a complete file with an exclusive hard
link. It never replaces an existing project file. Current support requires a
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

### D4 Codex adapter contract

The adapter is implemented and qualified for the locally inspected Codex CLI
**0.167.2** interface within the development plan's D4 matrix. Other versions
return an explicit interface gap during native setup. CLI-only use retains its
existing support. Separate Go and Rust native paths have normal trust, complete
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
runtime needs removal and reinstallation. Setup inspects `codex --version`; it
does not launch a coding-agent session or model. Doctor also inspects a retained
native installation. No native trust hash, project trust approval, host credential,
user instruction, plugin, or existing hook is written. The user must trust the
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
dispatches semantic review. Automatic semantic timing is unsupported; explicit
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
A larger payload reports incomplete delivery and directs the agent
to the full retained record; it does not silently omit obligations. The handler
sets `additionalContextLimit: 0` only for its bounded context events. Stop reasons
retain a concise finding preview and the full delivery record. Host spilling is
still possible for continuation prompts. Payload preparation, hook execution,
model receipt, agent response, and verified repair remain separate observations.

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
built-in baseline and default tool scope. A present file must use schema version 1.
Unknown fields, language mismatches, invalid values, and missing declared files
return incomplete results. No sibling profile or runtime import is required.

Supported fields are `language`, `contracts`, `inputs`, `facts`, `exceptions`,
`go` or `rust`, `timeout_seconds`, `environment_inputs`, `checks`, and the explicit
`review` configuration described below.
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

D1 supports explicit whole-root rule exclusions only. Other exception scopes fail
closed. An excluded rule keeps its original definition and exception record.
Built-in checks remain enabled. A custom check needs a unique `id`, direct `argv`,
`phase` (`early` or `full`), and baseline `rule_ids`. Its nonzero exit is unknown
unless the policy explicitly lists that exit in `source_failure_codes`.
No shell expansion or author assertion supplies a verifier verdict.

Each run retains a frozen snapshot and separate command work copies. The inventory
hashes file bytes and modes, including untracked files, deletions, configuration,
and checked-in generated files. Only root `.git` is omitted for Go; Rust also omits
root `target`. Symlinks and special files are unsupported. WBC binds packaged code,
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

The model is selected by the project. `reasoning` defaults to `medium`; other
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
The transport follows the [official non-interactive interface](https://learn.chatgpt.com/docs/non-interactive-mode)
and the locally checked CLI options. This reviewer transport is separate from a
native coding-agent lifecycle integration. Model availability is account-specific.

### Reports, freshness, and acceptance

The native reviewer response uses transport schema version 2. Its citation contains
only `path`, `line`, and `end_line`. The controller accepts only exact citation
keys and delivered paths with integer ranges. It attaches the hash and exact quote
from the frozen request, then runs the canonical version 1 validator. It does not
infer judgments, add citations, or correct a supplied hash or quote. Extra citation
fields invalidate that row. Both raw wire and canonical reports are retained with
hashes. Invalid rows still preserve valid sibling violations. This reduces model
copying; it does not establish a latency or cost improvement.

The canonical report uses schema version 1 with a matching `review_id`, `binding_hash`,
and one row for each rule. Each row has `id`, `status`, `reason`, `assessment`,
`evidence`, `missing_evidence`, `trigger`, and `consequence`. Assessment records
scope, verification, counterexample search, and limits. Status is `pass`,
`violation`, `unknown`, `not_applicable`, or `excluded`.

Each complete semantic verdict needs source citations. Each canonical citation supplies
`path`, `line`, `end_line`, `sha256`, and the exact quoted lines. WBC validates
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
and reviewer profile. Each envelope binds review ID, source binding, expected model,
native session/turn, event ID, sequence, timestamp, outcome, and native counters.
It retains only those allowed fields. Transcript paths, prompts, credentials, and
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
or turn its unknown cost into zero. The single follow-up Go legal control uses a
separate explicit allowance. Four contexts are the round ceiling, not an automatic
queue. Observed token bounds are not a provider spending guarantee.

Each attempt retains the request, prompt, schema, JSONL events, stderr, execution
receipt, validated rows, report when available, usage, and result outside the
candidate tree. Snapshot, output, and usage receipt hashes are checked on reuse.
Report validity, semantic verdict, usage completeness, model receipt, and full
acceptance remain separate. No native lifecycle or general quality claim follows
from these controls. Qualification results belong to the
[development plan](archive/DEVELOPMENT-HISTORY.md#d2-verification).

## Host and reviewer boundary

A host event is a hint to inspect current inputs. The host adapter calls shared
operations and maps their result into the native model context. It does not parse
only tool names as proof of edits or maintain a separate acceptance state machine.
Use small session metadata only for duplicate suppression, delivery, interruption,
and the continuation count for the originating turn.

The routine completion event runs checks. Semantic review starts on an explicit
request, or an explicitly enabled automatic policy after all admission conditions.
Only a new actionable finding requests repair continuation. Unknowns and limits
remain visible without paying for an acknowledgment-only loop.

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
Version `0.1.0` retains the D5 runtime. D6 evidence and final status belong to the
[development plan](archive/DEVELOPMENT-HISTORY.md#d6-implementation-2026-11-12).

| Area | Qualified path or requirement | Boundary and fallback |
| --- | --- | --- |
| Package | Self-contained `py3-none-any` wheel; Python 3.12+; no runtime dependencies | Wheel tagging does not prove every Python version or platform |
| Observed platform | macOS arm64, Python 3.12; POSIX installation with flock, hard links, directory fsync | Other POSIX platforms need local verification; Windows installation is unsupported |
| Go tools | Local Go and gofmt; vet/test/race; observed Go 1.27.3 on darwin/arm64 with C compiler and CGO for race | Required toolchain must exist locally; missing race support stays incomplete |
| Go roots | One module root; declared tags; readonly module resolution | No go.work, nested modules, vendor, local replacements, symlinks, or mixed manifest root |
| Rust tools | rustup-selected Cargo/rustc/rustdoc, rustfmt, Clippy; observed 1.99.1 aarch64-apple-darwin | Install required components and dependencies first; offline defaults need cached dependencies |
| Rust roots | Cargo workspace root; members and path dependencies inside root; explicit members/features/target | No inherited member root, external Cargo paths, Cargo config or arbitrary wrappers; no alternate-matrix inference |
| Reviewer | One fresh read-only `codex exec`; explicit model/reasoning/allowances; normal authentication and exact diagnostic-hook trust | Model availability is account-specific; unavailable tools, missing trust, limits, or unknown usage stay incomplete |
| Codex lifecycle | 0.167.2, separate supported Go/Rust roots, normal folder/hook trust | Other versions, remote/subagent lifecycle, and uninterrupted compaction are unqualified; use explicit CLI operations |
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
   full current root. Installation does not add review policy or reset usage.
5. Run `prepare`, early and full `check`, explicit `review`, and `status` with the
   same root, language, and state. Inspect exact argv, tools, scope, findings,
   missing duties, and usage. The agent owns repair or evidence-backed rebuttal.
   After each repair, obtain fresh verification. Do not require full acceptance
   merely to declare a valid rehearsal complete.
6. Only after reviewing unresolved differences, opt in to a selected integration.
   If old hooks overlap, the owner chooses and backs up the exact old hook change.
   WBC does not disable them. For Codex 0.167.2, add `--host codex`, then inspect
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
bytes, and symlink ancestors. Existing content is never merged or overwritten.
A partial installation can leave a valid policy; repeat setup with the original
state or remove owned publications. `doctor` does not finish pending publication.
It reports a missing, changed, or replaced skill as incomplete. Legacy policy-only
installs need an explicit repeat `install` to add their skill.

`uninstall` removes only an unchanged owned skill, before removing CLI policy.
It leaves directories, unrelated skills, and external evidence intact. Edited
witness bytes also require manual resolution. A different state cannot adopt the
skill. A new packaged skill hash requires explicit removal and reinstallation;
package upgrades do not silently change project instructions. Setup success is
publication, not observed skill discovery, hook activation, or model receipt.

Skill Markdown is outside the core runtime-identity inventory of Python/JSON
files. Skill packaging does not invalidate unchanged runtime evidence or grant
a project semantic acceptance. Package smoke verifies the distributed skill bytes
against the canonical source.
