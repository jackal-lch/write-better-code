# Architecture skill exploratory pilot

Date: 2026-11-18

Decision: Do not add or install the skill yet. This pilot demonstrates that its
questions can produce a concrete candidate. It does not establish that the skill
improves architecture review over the existing agent.

## Source and scope

The upstream [improve-codebase-architecture skill](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/engineering/improve-codebase-architecture/SKILL.md)
and its `codebase-design` companion were inspected at commit
`5863806dd4e15c63174bee4e7515a4256792ecfa`. The upstream skill file has SHA-256
`35b03a3db61e0f5aa333ea59b54963e45a3d2ace6649b2ef4f9576603e2582a6`.
No upstream content is bundled or installed.

The task was to find a useful architecture candidate in WBC's installation
subsystem. Recent history included changes to `wbc/installation.py` and
`wbc/codex_installation.py`. The current architecture specifies ownership,
crash recovery, read-only diagnosis, and preservation of unowned files. The
working tree contained unrelated user changes. The inspected installation files
were unchanged relative to the checkout. Their SHA-256 values were respectively
`a0d8d2170773b6571f172b6959e0e2a6b377aa11c670e854ab9a3daabae30618` and
`78ea15993a3b6bf6856d104005f7fed3c30148ecd08ffdcd1520881f8327b8fc`.

## Execution and finding

One controller applied the upstream exploration questions to current source,
contracts, and tests. This was a guided source review, not a native skill run.
It did not spawn the required fresh subagent, produce the prescribed HTML report,
or conduct the interactive grilling stage. No baseline run was performed. The
controller had already read the skill before reviewing the source, so a later
self-review would not be an independent baseline. Time and model usage were not
measured. These limits prevent a comparative effectiveness claim.

**Candidate: investigate consolidating the owned-file lifecycle.**
`project_skill` in `wbc/installation.py` and `native_installation` in
`wbc/codex_installation.py` each coordinate journal state, publication identity,
content and mode checks, pending recovery, refresh, and removal. They already
share `refresh_owned` and lower-level primitives. Removing either caller would
move its lifecycle duties elsewhere; the deletion test does not establish that
either is an unnecessary wrapper. The duplicated orchestration is a plausible
maintenance friction, not evidence of a defect.

It may be worth exploring whether a shared owned-file lifecycle can hide more
of those transitions while leaving skill generation, Codex version checks,
directory policy, and user-facing results with their current owners. Such a
change could localize ownership fixes, but could also obscure important behavior
differences and add a new abstraction around an already shared protocol. No
implementation, interface design, or claim of improved testability is established.
Rank: **worth exploring**, conditional on a real change that touches both paths.

Existing tests exercise both paths and the shared recovery behavior. The commands
`python3 -m unittest tests.test_installation tests.test_codex` and
`PYTHONPATH=.:tests python3 -m unittest test_project_skill test_refresh` passed
49 and 15 tests, respectively. An initial attempt to run the latter modules as
`tests.*` failed at import because those modules import `test_installation` by
its top-level name; the second command supplied the required import path. These
tests verify existing behavior, not the proposed refactor or skill effectiveness.

## Stack fit

Useful elements are hotspot scoping, explicit caller-facing complexity, the
deletion thought experiment, and checking existing decisions before suggesting
change. The upstream output format requires a visual HTML report even when a
short finding would suffice. Its workflow also invokes companion skills and
updates a glossary during discussion. These choices need not fit an existing
repository's documentation or agent workflow. The upstream requirement to use a
fresh subagent is also a host and task constraint, not a universal prerequisite.

Before adoption, compare independent fresh runs with and without the frozen
guidance on multiple real repositories. Judge candidates against source, existing
contracts, and maintainers' needs. Record unsupported or redundant proposals,
cost, and any side effects. Include a no-change outcome. The present pilot does
not establish whether the packaged skill, its ideas, or ordinary review is better.
