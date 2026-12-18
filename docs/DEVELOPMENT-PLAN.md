# Product development plan

Status: Current delivery status under the [PRD](PRD.md) and
[architecture](ARCHITECTURE.md). Historical trial logs live in
[archive](archive/README.md).

## Delivery map

| Delivered scope | Evidence |
| --- | --- |
| D0–D6: CLI, 30 Go / 21 Rust baselines, explicit review, installation, Codex integration, local release | [Development history](archive/DEVELOPMENT-HISTORY.md) |
| Project-local skill, diagnostic attribution, hosted updates, Codex 0.169.0, owned refresh, parser fix | [Maintenance history](archive/MAINTENANCE-HISTORY.md) |
| Schema 2 policy, default agent review, Stages 1–6 repository-structure profiles, repo-local venv, optional `wbc-stack` | [Structure and stack history](archive/STRUCTURE-AND-STACK-HISTORY.md) |
| Shadow-path and test-substitute hardening (`WBC-DET-1..3`, `WBC-SEM-1..3`, `wbc-stack` templates) | Below |

## Accepted release

The accepted D6 wheel is `write_better_code-0.1.0-py3-none-any.whl`
(`sha256: 061e4b03ccb1b032f075e69636ecef8b5b5570b22779872111f8fa203f8ad8c6`,
evidence at `/Users/jackal-work/Developer/.wbc-evaluations/d6-release-v1-20261112`).
No public package, release tag, or real-project migration has occurred. See the
[release support matrix](ARCHITECTURE.md#release-support-matrix) for qualified scope.

## Repository structure refactor

Stages 1–6 are complete for the tested explicit CLI scope (`go-http-servemux` and
`rust-cargo-library` under `repository-structure@1.0.0`). Detailed stage logs,
follow-up repairs, and the Stage 6 agent trial live in
[structure and stack history](archive/STRUCTURE-AND-STACK-HISTORY.md#repository-structure-refactor).

## Shadow-path and test-substitute hardening

Implemented deterministic checks (`WBC-DET-1..3`), explicit semantic red-line
obligations (`WBC-SEM-1..3`), upgraded `wbc-design-tests` guidance, and
`wbc-stack` standard-runner templates and Cross-Layer Milestone Audit gate
without adding a custom testing framework:

- **Deterministic full-phase checks**: Built-in `audit`
  ([audit.go](../wbc/providers/go/audit.go), [audit.py](../wbc/providers/rust/audit.py))
  covering `WBC-DET-1` (test-only-written production fields) and `WBC-DET-2`
  (ignored `Subscribe*` errors, unchecked Go `Err() error`, unguarded silent
  drops), plus conditional `targets` (`WBC-DET-3`) when `go.targets` or
  `rust.targets` is configured.
- **Semantic red-line obligations**: [redlines.py](../wbc/rulesets/redlines.py)
  delivers `WBC-SEM-1..3` in `prepare`, `ITERATION_REVIEW`, the packaged skill,
  and `review` requests/prompts while preserving all 30 Go and 21 Rust baseline
  rules intact.
- **Optional companion stack**: Upgraded `wbc-design-tests` with edge-only
  fakes, external black-box packages, shared `Run<Iface>Contract` matrices, and
  parameterized boundary tuples (`N=2`, `Cap+1`, `Max+1`, mid-flight cancel);
  added Go/Rust Walking Skeleton `e2e/` and `contracttest` templates plus the
  4-probe Cross-Layer Milestone Audit gate under `wbc-stack/templates/`.
- **Verification**: All 287 prior tests passed with `WBC_NATIVE_TESTS=1` (0
  skips); after adding portability and repo-guard controls
  ([test_portability.py](../tests/test_portability.py),
  [test_repo_guards.py](../tests/test_repo_guards.py),
  [test_hardening.py](../tests/test_hardening.py)), all 11 native hardening
  tests, 7 guard/portability tests, 296 unit tests, 6 `wbc-stack/tests`, and
  template compile checks passed. No paid model calls ran.

## Maintenance

Fix concrete defects against the PRD and architecture, add regressions, update
the owning document, and archive completed stage logs instead of expanding this
file. Publication and real-project migration remain unscheduled.

## Instruction pruning and blinded ablation

Mechanically enforceable rules from `AGENTS.md` (3-doc layout, `wbc-stack`
isolation, package-data completeness, repo hygiene, and offline Markdown link
checks) were moved into [test_repo_guards.py](../tests/test_repo_guards.py).
Completed stage logs and the 51-rule candidate assessment tables moved to
[STRUCTURE-AND-STACK-HISTORY.md](archive/STRUCTURE-AND-STACK-HISTORY.md) and
[RULE-COVERAGE-ASSESSMENT.md](archive/RULE-COVERAGE-ASSESSMENT.md). A blinded
3-condition × 3-replicate ablation (`codex-cli 0.178.0`, 6 automated probes +
4-point blinded separate judge, pre-registered prune threshold >= 2.0 median
points) scored 10/10 across A (full `AGENTS.md` + 8 `.agents/skills` symlinks,
median 608K tokens / 159.7s), B (domain-only `AGENTS.md`, median 338K tokens /
117.7s), and C (minimal root `AGENTS.md`, median 297K tokens / 113.6s). Per the
pre-registered rule, `.agents/skills/*` symlinks were removed and `AGENTS.md`
was shrunk to minimal root instructions (94 B); shipped `wbc/skills/wbc/` and
`wbc-stack/skills/` deliverables remain intact.
