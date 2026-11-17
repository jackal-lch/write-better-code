# Product development plan

Date: 2026-11-17

WBC has completed D0–D6 within their declared acceptance scopes. Later maintenance
is implemented as listed below. The methodology adoption assessment is closed.
No new feature or research milestone is active.

The [PRD](PRD.md) owns requirements. The [architecture](ARCHITECTURE.md) owns
technical contracts and the support matrix. This document owns delivery status.
Completed records belong in the [archive](archive/README.md); their old proposals
and next steps are not current requirements.

## Delivery map

| Delivered scope | Evidence |
| --- | --- |
| D0–D6: CLI, complete Go/Rust baselines, review, installation, Codex integration, and local release | [Development history](archive/DEVELOPMENT-HISTORY.md) |
| Project-local agent skill | [Skill verification](archive/MAINTENANCE-HISTORY.md#project-local-agent-skill) |
| Go and Rust diagnostic attribution | [Go](archive/MAINTENANCE-HISTORY.md#go-diagnostic-attribution-implementation), [Rust](archive/MAINTENANCE-HISTORY.md#rust-diagnostic-attribution-implementation) |
| Hosted package updates | [Update verification](archive/MAINTENANCE-HISTORY.md#hosted-package-update) |
| Codex 0.169.0 deterministic compatibility | [Native controls](archive/MAINTENANCE-HISTORY.md#codex-01690-compatibility) |
| Owned skill and hook refresh | [Refresh verification](archive/MAINTENANCE-HISTORY.md#owned-integration-refresh) |
| Reviewer host-advisory handling and failure diagnostics | [Parser verification](archive/MAINTENANCE-HISTORY.md#reviewer-host-advisory-and-diagnostic-fix) |

## Accepted release

The accepted D6 wheel is `write_better_code-0.1.0-py3-none-any.whl`, with SHA-256
`061e4b03ccb1b032f075e69636ecef8b5b5570b22779872111f8fa203f8ad8c6`.
Its evidence root is
`/Users/jackal-work/Developer/.wbc-evaluations/d6-release-v1-20261112`.
Later source changes do not replace that accepted artifact.

MIT licensing and publication metadata are present. The GitHub repository remains
private. No public package or release tag has been published, and no real project
was migrated by the adoption rehearsals. See the
[release support matrix](ARCHITECTURE.md#release-support-matrix) for qualified scope.
Codex 0.169.0 deterministic lifecycle trials do not requalify full real-model
lifecycle receipt, interpretation, or uninterrupted compaction.

## Methodology adoption decision

Keep the existing WBC skill, complete rule baselines, reviewer prompt, and CLI
responsibilities. Do not add a pstack-style skill suite, verification-skill
generator, automatic repeat review, or application QA workflow from this study.
The proposed skill clarification was withdrawn because added value was unmeasured.

WBC supplies rules, deterministic checks, explicit semantic review, and evidence
validity. The coding agent owns implementation and repair. Project tools own
application verification. A feature map or history-led correction task needs a
concrete project gap; reference workflows alone do not authorize new duties.

### Completed result and product decision

The selected Go trial showed that existing review could identify weak timestamp
assertions and support model-written repairs. Repaired tests accepted correct
code and rejected the historical defect through assertions. The first review
missed a cleanup gap; an identical repeat found it. The second generated repair
also passed the independent cleanup control.

This is narrow feasibility evidence, not a general accuracy rate, added-skill
benefit, or proof that automatic repeat review is useful. Seven native scoring
executions matched their expected outcomes. Four model calls used 268,321 tokens
with complete receipts. Combined known research usage is 711,016 tokens plus two
historical unresolved requests. The research exception did not change product
admission. See the [complete trial](archive/MAINTENANCE-HISTORY.md#authorized-live-review-to-repair-trial).

### Assessment closure

The assessment is closed. Unrun instruction comparisons, the incomplete Rust
comparison, and application-verification studies remain deferred, not passed or
release blockers. The earlier parser fix and durable regression controls remain.
Historical evidence and unknown usage are preserved outside product trees.

## Maintenance and later work

Fix concrete defects against the PRD and architecture. Run relevant regressions
and real language checks for runtime/provider changes. Update the owning active
document and archive completed checkpoints instead of adding parallel plans.
Unknown, stale, missing, unsupported, or incomplete evidence is not a pass.

No further experiment, product expansion, publication, or migration is scheduled.
Later work needs a concrete gap and verification appropriate to the change.

## Repository cleanup

Completed maintenance and research records moved to
[maintenance history](archive/MAINTENANCE-HISTORY.md). Active references now point
to their owning contracts or archived evidence. Historical results were preserved.
The obsolete research-only notice filter was removed from the transport probe;
it now exercises the product parser directly and keeps raw outputs. Unused imports
were removed. Referenced qualification helpers and all language rules remain.

Verification passed all 220 tests without skips with `WBC_NATIVE_TESTS=1`, including
real Go/Rust checks. Nine direct-parser native transport controls matched their
prior verified outcomes; eleven local HTTP attempts made no model calls. All 312
local document links and anchors and `git diff --check` passed. The archived body
matches the original record except for link targets. Evidence is retained at
`/Users/jackal-work/Developer/.wbc-evaluations/repository-cleanup-20261117-01`.

This cleanup adds no product behavior or support qualification. Removing an unused
runtime import changes runtime hashes, so prior evidence is historical and requires
fresh verification before reuse under the existing freshness contract.

## Optional WBC Stack

The user chose one repository with separate installations. The personal skill
source moved into `wbc-stack/`, while WBC remains a standalone package and CLI.
The initial stack contains `wbc-prevent`, its task map, provenance,
and the read-only pilot. That migration kept the skill body and invocation metadata unchanged.
This packaging decision does not establish additional skill effectiveness.

The personal Codex symlink is redirected to the new source. The old independent
repository and its complete Git bundle are retained as migration evidence outside
the active project. There is one active source of truth. WBC package discovery and
source packaging explicitly exclude the stack. Optional remote installation uses
the existing skill installer after this commit is pushed; no new installer is added.

Verification results and migration identities are retained at
`/Users/jackal-work/Developer/.wbc-evaluations/stack-migration-20261117-01`.

The skill structure check and all 314 local document links and anchors passed.
Package smoke built the wheel from the source archive, confirmed stack exclusion
from both distributions, and passed isolated installation, real Go/Rust checks,
and synthetic review/native controls. The first build attempt lacked setuptools;
the successful retry used an isolated build environment. Both logs are retained.
The migration check confirmed that the existing skill link resolved to the new
source with unchanged body and metadata. WBC runtime files were unchanged; the full product suite was not repeated
for this repository-layout and packaging change. Remote installation was not run
because the new path is not pushed yet. No paid model calls ran.

The subsequent [Launchpad pilot](../wbc-stack/evaluations/launchpad-pilot.md)
supported three narrow skill clarifications: trace related current paths, state
verification boundaries, and inspect test substitutes for contract bypass.
Project-specific details remain in the evaluation record. The skill's scope,
invocation metadata, and WBC product responsibilities remain unchanged. The pilot
was controller-led; effectiveness of the revised wording remains unmeasured.

The companion skill is now named `wbc-prevent`. Its directory, invocation metadata,
installation examples, and local personal symlink use that name. The rename does
not change its behavior or add a WBC CLI dependency.

The [verification-guide pilot](../wbc-stack/evaluations/verification-guide-pilot.md)
ran the same real CLI journey through existing resources and a temporary guide.
Both sets of 12 operations and file assertions passed. That did not evaluate skill
value. The adoption recommendation based on it is withdrawn. The
[replacement experiment](../wbc-stack/evaluations/verification-skill-results.md)
completed 24 independent runs with qualified oracles and separate scoring. Both
arms detected all four assigned defects, with no false alarms or unsupported
completion claims. No repeated quality gain met the general-skill adoption
criterion. Guide runs were shorter but often narrower; net cost remains unproven.
No verification or maintenance skill was added. WBC product scope is unchanged.
