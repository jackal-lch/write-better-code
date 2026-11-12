> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Minimal core boundaries

Date: 2026-11-11

Status: Initial core boundary design under the finalized
[operating method](METHOD-DECISION.md). This is a design, not implemented behavior
or a stable released API. No runtime is extracted in this step.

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

These are proposed operation names for the first implementation, not commands
that already exist in this repository.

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

## Source comparison and extraction choice

The source comparison used the current WBG and WBR trees. It found 15 module names
in common, 61 common top-level function names, and 24 identical function ASTs.
Only `__main__.py` was byte-identical among those modules. AST identity does not
prove compatibility: imports, constants, policy, and surrounding state can differ.

| Existing source | Relevant behavior | Extraction treatment |
| --- | --- | --- |
| Both `pyproject.toml` files and `wbg/cli.py` / `wbr/cli.py` | Python 3.12, JSON CLI, shared command concepts | Reuse the base and small operation set; do not import every historical command |
| Both `config.py` and `defaults.py` files | Strict profiles, baseline resolution, explicit exceptions | Keep shared validation separate from Go/Rust fact and build policy |
| Both `engine.py` files | Snapshots, bounded commands, freshness, review, and acceptance | Extract selected responsibilities; reconcile differing signatures, cancellation, and budget support |
| Both `guidance.py` files | Bounded guidance and receipts | Strong reuse candidate; preserve completeness and delivery limits |
| WBG `adapters/go_check.py` and `wbr/defaults.py` | Different Go/Cargo command and scope selection | Keep in language providers; expose resolved evidence to the common result |
| Both `codex_hooks.py` and `product.py` files | Existing lifecycle delivery and installation | Reuse native capability lessons; implement the newly selected cadence separately |
| Both reviewer adapters and `wbg/review_usage.py` | Read-only review and strict observed usage | Use one transport boundary; do not inherit unmeasured cross-product claims |

The comparison and an 88-file source manifest are retained outside product trees:

`/Users/jackal-work/Developer/.wbc-evaluations/method-finalization-20261111`

WBG currently has extra indexing, planning, and edit-semantic paths. WBR has a
smaller checkpoint path and Rust-specific facts. These are not requirements to
copy into WBC. Existing public `wbg` and `wbr` behavior stays unchanged during the
first extraction. Do not disguise WBC's changed semantic cadence as a pure rename.

## First implementation slice and its completion criteria

Implement `prepare`, deterministic `check`, and current `status` through the same
shared evidence/result path, with separate built-in Go and Rust providers. Establish
this callable path before adding native installation. Keep required semantic duties
visible as not run; do not edit a baseline to make the first slice appear accepted.
Then connect explicit `review` to that same current evidence and bounded transport.
After both providers work, add scoped Codex installation and lifecycle delivery.

For this slice, require actual Go and Rust checks, known bad/clean controls, all
30/21 obligations retained, stale input invalidation, unsupported/setup failure,
and honest requested-scope/full-acceptance/exit behavior. For review, add current
citations, per-attempt usage, timeout cleanup, unknowns, repair and rebuttal controls.
For installation, separately verify packaged execution, owned-file rollback,
normal native trust, same-agent delivery, and interruption. Keep artifacts outside
the product tree. Use selected regression tests and bounded controls, not another
unbounded quality campaign.

This order is an implementation boundary, not a new agent workflow. No runtime,
installer, native support claim, or migration is delivered by this design document.
The [product development plan](../DEVELOPMENT-PLAN.md) extends this first slice into
the complete release and adoption sequence, with dependencies and completion criteria.
