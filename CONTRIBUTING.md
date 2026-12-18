# Contributing

Use Python 3.12+ (zero runtime dependencies; setuptools/pip for packaging; Go +
CGO C compiler and Rust + rustfmt/Clippy for native checks). See the
[support matrix](docs/ARCHITECTURE.md#release-support-matrix).

## Setup

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e . "setuptools>=77.0.3"
.venv/bin/python -m unittest discover -s tests -v
WBC_NATIVE_TESTS=1 .venv/bin/python -m unittest discover -s tests -v
.venv/bin/python tests/check_docs.py
git diff --check
```

Without `WBC_NATIVE_TESTS=1`, real-language and installed-update controls skip.
Default regressions make no paid model calls. See [tests/README.md](tests/README.md)
for opt-in helpers.

## Verify a package

```sh
.venv/bin/python tests/package_smoke.py
.venv/bin/python tests/d5_installed_regressions.py --smoke /absolute/smoke-root --evidence /absolute/new-evidence-root
```

For skill/hook template or installer changes, also run the
[installed integration refresh trial](tests/README.md#installed-integration-refresh-trial)
(see [README refresh flow](README.md#refresh-an-existing-repo)).

Keep generated projects, build output, and trial evidence outside this repo.
Public publication, release tags, and real-project migration require an explicit
request. Report security issues privately with a minimal redacted reproduction.
