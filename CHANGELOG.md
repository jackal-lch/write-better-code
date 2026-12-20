# Changelog

## Unreleased

- Support single-hop relative symlinks to inventoried regular files (such as
  `node_modules/.bin` launchers) in Go and Rust inventories, snapshots, and work
  copies. Preserve traversed intermediate directories and canonicalize filesystem
  case and Unicode normalization aliases. Enforce excluded `.venv-wbc`, `.git`,
  and Rust `target` boundaries across declared contracts, inputs, and ruleset
  scopes. Re-verify retained snapshots before publishing check results, run
  `prepare` structure guidance in disposable external workspaces without creating
  uninitialized state trees, and keep path-specific symlink refusals and
  ownership protections.

- Run explicit review with CLI defaults. Remove WBC call and token limits,
  reservations and the usage ledger from review and status. Existing ledgers
  stay untouched. Per-call counters are informational. Independent review no
  longer requires project settings or diagnostic hook approval.

- Write the full editable schema 2 policy on first installation for Go and Rust.
  Include the language defaults. Default status reports full deterministic checks.
  The coding agent can complete its review in the session without a second model.

- Require the coding agent to review each Go or Rust code or test iteration.
  The project skill, CLI guidance, and Codex feedback carry the same default.

- Add two optional repository structure profiles in schema 2. `prepare` gives
  the entry path and companion test before the first resource exists. Early
  checks report misplaced or missing files. Full checks verify runnable tests
  and wiring. Each profile adds three duties to the existing language baseline.
- The Go profile resolves direct ServeMux registrations, including generic
  handlers. It checks selected packages that Go omits from wildcard discovery.
  The Rust profile checks the selected Cargo library, test target and features.
  It preserves endpoint findings across helper declarations and disabled items.
  See the [profile contract](docs/ARCHITECTURE.md#implemented-selection) for
  supported cases and coverage gaps.

- Host optional development skills under `wbc-stack/` with separate host-level
  installation. Exclude them from WBC distributions and leave WBC's installer unchanged.

- Recognize the exact inspected Codex host advisory without treating it as tool
  use. Keep raw evidence, reject unrelated errors and tool activity, and distinguish
  incomplete responses from protocol rejection and discarded late JSON output.
- Remove the superseded notice-filter workaround from the transport probe.
  Consolidate completed maintenance and research records in the archive.

- Refresh unchanged WBC-owned skills and existing hooks by repeating `install`.
  Report template updates in `doctor`; preserve user edits, policy, state, and trust.
  Existing hooks refresh without repeating `--host`; first-time hooks still need it.

- Support Codex 0.169.0 deterministic lifecycle on separate Go/Rust roots after
  actual native trials. Real-model receipt and interpretation were not retested.

- Add `wbc update` and `wbc update --check` for the official hosted development
  branch, using the current dedicated pip environment. Preserve project state.

- Attribute selected Go vet diagnostics from JSON. Preserve findings on exit zero
  and retain compiler/setup gaps without enabling new analyzers.

- Attribute Rust missing-documentation and truncation diagnostics to their specific
  rules. Preserve unmapped compiler/lint failures and keep lint defaults unchanged.

- Install the thin WBC agent skill per project, with owned removal and no global copy.

- Add MIT licensing, publication metadata, and source-distribution verification.
- Simplify installation and operating instructions.
- Add contributor guidance, test navigation, and a local documentation-link check.
- Move completed development checkpoints into the historical archive.

Go and Rust diagnostic attribution change provider/core runtime. Verification is
recorded for [Go](docs/archive/MAINTENANCE-HISTORY.md#go-diagnostic-attribution-implementation)
and [Rust](docs/archive/MAINTENANCE-HISTORY.md#rust-diagnostic-attribution-implementation).
The project-skill change modifies installer runtime and has separate verification
in the [maintenance history](docs/archive/MAINTENANCE-HISTORY.md#project-local-agent-skill).
Publication-only packaging and documentation changes retain runtime behavior.
The language baselines remain unchanged. Later verification records cover
[hosted package updates](docs/archive/MAINTENANCE-HISTORY.md#hosted-package-update),
[Codex 0.169.0 compatibility](docs/archive/MAINTENANCE-HISTORY.md#codex-01690-compatibility), and
[owned integration refresh](docs/archive/MAINTENANCE-HISTORY.md#owned-integration-refresh).
Package updates do not refresh repo files automatically. Follow the
[scoped refresh instructions](README.md#refresh-an-existing-repo).

## 0.1.0 — 2026-11-12

First local release. D1–D6 passed their declared acceptance scopes.

- Complete Go and Rust rule packs with 30 and 21 obligations.
- Shared prepare, early/full check, explicit review, and current status.
- Isolated deterministic execution with retained provenance and freshness checks.
- Read-only semantic review with persistent usage admission and cancellation.
- Reversible CLI installation with publication ownership and user-edit protection.
- Codex 0.167.2 lifecycle delivery and bounded same-agent repair feedback.
- Installed-artifact qualification and controlled Go/Rust adoption rehearsals.

No public package publication or real-project integration change was performed.
Compaction, other native host versions, remote/subagent lifecycle, and mixed-language
aggregate acceptance remain unqualified. See the
[release acceptance](docs/archive/DEVELOPMENT-HISTORY.md#d6-planner-acceptance-2026-11-12).
