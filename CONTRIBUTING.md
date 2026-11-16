# Contributing

Read [AGENTS.md](AGENTS.md) and the three active product references before changing
behavior. Use the [PRD](docs/PRD.md) for scope, the
[architecture](docs/ARCHITECTURE.md) for contracts, and the
[development plan](docs/DEVELOPMENT-PLAN.md) for status. This guide adds no product
requirements or delivery plan.

## Setup

Use Python 3.12 or later. Runtime dependencies are empty. Build verification also
needs setuptools and pip. Real language tests need Go, a C compiler with CGO, and
Rust with rustfmt and Clippy. See the
[support matrix](docs/ARCHITECTURE.md#release-support-matrix) for observed versions.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e . "setuptools>=77.0.3"
.venv/bin/python -m unittest discover -s tests -v
WBC_NATIVE_TESTS=1 .venv/bin/python -m unittest discover -s tests -v
.venv/bin/python tests/check_docs.py
git diff --check
```

Without `WBC_NATIVE_TESTS=1`, real-language and installed-update controls are skipped.
The update trial uses a disposable local Git repository and virtual environment.
It needs Git and pip build dependencies, which can require package-index access.
It does not change the user installation or contact the hosted WBC repository.
Protocol tests use synthetic responses and cannot prove semantic accuracy or native model
receipt. The full regression and package commands make no paid model calls.

See the [verification map](tests/README.md) for suite responsibilities.

This development setup is editable. Update its checkout with Git and refresh the
editable install when packaging changes. `wbc update` supports dedicated,
non-editable pip installations; it does not update a development checkout.

## Verify a package

```sh
.venv/bin/python tests/package_smoke.py
```

The smoke test builds a source distribution and a wheel, installs in a separate
venv, removes copied build sources, and checks both language packs, real checks,
synthetic review, installation ownership, and native protocol feedback. It retains
its output and `summary.json` in an external temporary directory.

Run the full controls against that installed wheel:

```sh
.venv/bin/python tests/d5_installed_regressions.py --smoke /absolute/smoke-root --evidence /absolute/new-evidence-root
```

For changes to skill or hook templates or their installer, also use the
[installed integration refresh trial](tests/README.md#installed-integration-refresh-trial).
Supply an older installed CLI and the candidate smoke CLI in separate environments.
This checks an existing repo upgrade; fresh package smoke alone does not cover it.
The user-facing flow is [package update, then scoped repo refresh](README.md#refresh-an-existing-repo).

Keep generated projects, build output, and model evidence outside this repository.
Do not delete retained acceptance artifacts, ownership journals, or usage ledgers
as routine cleanup. Old result hashes do not authorize current findings after a
runtime change. A rebuilt archive can differ while its runtime bytes remain equal.

## Submit a change

Tie each change to a requirement and a concrete gap. Add meaningful regression
controls for behavior changes. Run the relevant checks, then update the owning
current document. Include actual commands, outcomes, skips, and support limits in
the change description. Preserve complete baseline rules and explicit exceptions.

Do not add credentials, raw transcripts, or local trial output to a commit. When
reporting a possible security issue, use a private channel to the repository owner
and provide a minimal redacted reproduction. Do not post credentials or private
project source in an issue.

Public publication, release tags, and real-project migration require an explicit
request. Package verification alone does not authorize them.
