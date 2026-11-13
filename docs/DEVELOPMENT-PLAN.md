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


## Agent skill delivery

The user requested a thin WBC skill to make the CLI workflow discoverable. The
canonical file is `wbc/skills/wbc/SKILL.md`, shipped in the source archive and
wheel. It covers project/state resolution, complete guidance, early/full checks,
explicit review, current findings, repair/rebuttal, fresh verification, and
installation limits. It delegates rules and acceptance to the CLI.

The local skill copy is separate from project installation and native hooks. No
project instruction file or trust setting is changed. Skill availability does
not prove automatic selection or receipt. Other native host paths stay outside
qualification. Verification results are retained externally under
`/Users/jackal-work/Developer/.wbc-evaluations/wbc-skill-20261113`.

The skill passed the skill-creator validator. All 178 native-enabled regressions
passed without skips, and source-archive/wheel package smoke passed. All 226 local
links and anchors passed. Installed package resources reproduced the canonical
skill exactly. The documented copy procedure passed fresh-install, repeat-copy,
and existing-content-preservation controls. The local user-level copy is
installed; automatic discovery and actual model receipt remain unobserved. All
19 qualified Python/JSON runtime/data files are unchanged. No paid call ran.


### Skill editorial review

Condensed the skill into one command pattern and an operation/trigger table.
Removed repeated commands and overlapping warnings. Preserved complete guidance,
state continuity, explicit review admission, current-evidence repair, exit-code
precedence, and native trust/continuation limits. The local copy is synchronized.
This is a Markdown-only revision; runtime and rule bytes are unchanged.

The revised skill passed the creator validator, package smoke, 226 local link
and anchor checks, and local-copy byte comparison. The review covered unchanged
discussion, mixed failure/unknown results, stale findings, review admission, and
fresh repair verification. No live model-selection claim is added. Evidence is
retained in `wbc-skill-editorial-20261113/verification.json` under the external
evaluation root. Full native regressions were not repeated for this Markdown-only
revision; installed smoke exercised both real language paths.
