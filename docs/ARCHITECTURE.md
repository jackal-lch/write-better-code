# Architecture

Date: 2026-11-12

Status: Current initial architecture under the [PRD](PRD.md). This document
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
its result. A future host adapter must use this function and its returned
`exit_code`; it must not repeat the precedence table. Explicit review now uses
the same core. Installation and native host operations remain unimplemented. See the [verified milestone](DEVELOPMENT-PLAN.md#d1-verification).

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
`prepare` succeeds for guidance delivery to the caller only. Its result does not
establish model receipt. `check` evaluates its deterministic scope. `status`
evaluates full policy against the latest retained check. Each non-excluded rule
keeps a `not_run` semantic row until explicit review supplies evidence. A checker failure maps
to a mechanical subduty finding; it does not claim a complete semantic judgment.
Without a review attempt, paid usage is `not_applicable`, with zero paid calls
and no fabricated usage total.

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

The earlier [stream-only limitation and offline audit](DEVELOPMENT-PLAN.md#offline-comparison-after-the-d2-timeout)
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
[development plan](DEVELOPMENT-PLAN.md#d2-verification).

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
