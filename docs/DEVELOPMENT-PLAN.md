# Product development plan

Date: 2026-11-13

D0–D6 are complete within their declared acceptance scopes. Version 0.1.0 is a
qualified local release. Go and Rust adoption rehearsals passed; no real project
was switched. The repository is hosted privately on GitHub. No PyPI publication
or public release tag has been made.

The [PRD](PRD.md) owns requirements. The [architecture](ARCHITECTURE.md) owns
technical contracts and supported scope. This document owns current progress.
Detailed completed checkpoints are preserved in the
[development history](archive/DEVELOPMENT-HISTORY.md). They do not add work or
supersede current status.

## Delivery map

| Milestone | Result | Acceptance evidence |
| --- | --- | --- |
| D0 | Operating method and product boundary finalized | [Decision basis](PRD.md#decision-basis-and-evidence-limits) |
| D1 | Shared CLI, Go/Rust providers, current evidence | [D1 verification](archive/DEVELOPMENT-HISTORY.md#d1-verification) |
| D2 | Explicit bounded read-only review | [D2 completion](archive/DEVELOPMENT-HISTORY.md#d2-completion-2026-11-12) |
| D3 | Package and reversible CLI installation | [Ownership repair](archive/DEVELOPMENT-HISTORY.md#d3-ownership-repair-2026-11-12) |
| D4 | Codex 0.167.2 delivery and bounded repair | [D4 acceptance](archive/DEVELOPMENT-HISTORY.md#d4-final-acceptance-2026-11-12) |
| D5 | Product qualification | [D5 acceptance](archive/DEVELOPMENT-HISTORY.md#d5-planner-acceptance-2026-11-12) |
| D6 | Local release and adoption rehearsals | [D6 acceptance](archive/DEVELOPMENT-HISTORY.md#d6-planner-acceptance-2026-11-12) |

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

No new product milestone is active. Maintain the qualified CLI and native path
against the PRD and architecture. Fix concrete defects with fresh evidence. Public
publication, real-project opt-in, and later qualification tracks need explicit
work scope. Do not add a new subsystem from a historical experiment.

Potential later tracks are other native hosts, another language provider, and
mixed-language interface qualification. None is part of the completed release.
Uninterrupted compaction, other Codex versions, remote/subagent lifecycle, and
mixed-language aggregate acceptance remain unqualified. The
[support matrix](ARCHITECTURE.md#release-support-matrix) is authoritative.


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
