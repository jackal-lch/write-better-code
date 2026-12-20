# Write Better Code

Engineering rules and current evidence for your coding agent.

WBC gives your coding agent the Go or Rust rules and deterministic checks.
Your agent uses the rules to review each coding iteration and fix defects.
You can also request an independent review for full policy acceptance.

## What it does

- Preserves all 30 Go rules and 21 Rust rules, with explicit project exceptions.
- Runs Go format, vet, tests, and race checks; or Rust format, Clippy, and tests.
- Guides file placement and verifies tests and wiring for an optional
  [Go or Rust structure profile](#select-a-repository-structure-profile).
- Binds evidence to source, policy, tools, environment, and selected build scope.
- Offers one fresh read-only reviewer on explicit request without per-project reviewer setup.
- Installs reversible project configuration and optional Codex 0.167.2/0.169.0 hooks.

Version 0.1.0 passed the declared local release and adoption rehearsals. No package
has been published to PyPI. See the [support matrix](docs/ARCHITECTURE.md#release-support-matrix)
for qualified environments and the [release record](docs/archive/DEVELOPMENT-HISTORY.md#d6-planner-acceptance-2026-11-12)
for evidence and limits. That record applies to the original release artifact.
Current `main` also includes the maintenance changes in [CHANGELOG.md](CHANGELOG.md).

## Install

Use Python 3.12 or later and a dedicated environment. Install Go with its C compiler
and CGO support for race checks, or Rust with rustfmt and Clippy. Installation uses
POSIX file locks, hard links, and directory fsync. Windows is not supported.

From a source checkout:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/wbc --help
```

From a locally built wheel:

```sh
python3.12 -m venv /absolute/wbc-venv
/absolute/wbc-venv/bin/python -m pip install --no-deps /absolute/write_better_code-0.1.0-py3-none-any.whl
```

Add the environment's `bin` directory to PATH, or use the absolute `wbc` path.
Neither an editable checkout nor the former WBG/WBR repositories is required.

### Install in a Go or Rust repo

From the Go module or Cargo workspace root, create a dedicated `.venv-wbc`
and call its CLI directly. This example uses Go and existing GitHub SSH access.
Keep the environment out of version control.

```sh
python3.12 -m venv .venv-wbc
.venv-wbc/bin/python -m pip install 'git+ssh://git@github.com/jackal-lch/write-better-code.git@main'
.venv-wbc/bin/wbc install --project . --language go
.venv-wbc/bin/wbc doctor --project . --language go
```

On first setup, WBC creates a schema 2 policy for the selected language if the
project has no policy. It selects the full language baseline. Existing projects
can keep their schema 1 policy and use the same in-session review workflow.

Once installed, continue using that executable for project commands. WBC omits
the active root `.venv-wbc` from snapshots. Keep source and build inputs outside it.
For any other virtual environment name, place the environment outside the checked
root. Git ignore rules do not control WBC's inventory; ignored files such as
`node_modules` remain covered. WBC preserves single-hop relative symlinks to
inventoried regular files (such as `node_modules/.bin` launchers) in isolated
copies. Other symlinks—including directory, chained, absolute, external, or
excluded targets, other Python virtual environments, `.wbc.json`, and owned
integration files—remain unsupported.

## Update an existing installation

Finish active WBC checks and reviews, then run:

```sh
wbc update --check
wbc update
```

`--check` only shows the hosted and installed commit identities. `update` installs
GitHub `main` into the same dedicated pip environment. No project path or language
is needed. This is a development channel, not a stable release channel. It uses
only commits pushed to the official repository; local unpushed changes are not
included. It can replace a local build with an older hosted revision.

The repository is currently private. Git and existing GitHub SSH access are
required. WBC uses normal SSH credentials; it does not collect tokens or create
an account. Network or authentication failures are reported without an install.
The command pins the fetched commit and delegates installation to pip. No PyPI
package or separate update server is required. Package build dependencies still
need access to the configured package index. pip failures are reported; atomic
replacement and rollback are not guaranteed.

The updater supports non-editable pip installations in a dedicated virtual
environment. Editable checkouts and installations owned by another package
manager must use their existing update method. Older WBC builds without this
command need one initial installation of the new build. From this checkout:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/wbc update --check
```

Use `.venv/bin/wbc update` if its directory is not on PATH. No placeholder Python
path is needed. For future fresh installs from the private host:

```sh
python3 -m venv ~/.local/share/wbc/venv
~/.local/share/wbc/venv/bin/python -m pip install 'git+ssh://git@github.com/jackal-lch/write-better-code.git@main'
~/.local/share/wbc/venv/bin/wbc --help
```

### Refresh an existing repo

`wbc update` replaces the package and its templates. It does not scan or modify
repos. To refresh an existing repo, run these commands from that repo:

```sh
wbc doctor --project . --language go
wbc install --project . --language go
```

Use `rust` for Cargo. Include the original `--state` if setup used a custom state
location. `doctor` reports outdated templates with exit 2 and
`sync_status: update_available`. Repeating `install` refreshes the owned skill and
any existing owned Codex hooks. New repos receive the current templates on their
first install. Adding Codex hooks for the first time still needs `--host codex`.

Refresh only replaces files whose ownership, bytes, and permissions still match.
User edits and unowned files stay untouched and produce a conflict. Current files
are not republished. Project policy, external evidence, usage, and host trust stay
unchanged. If hook definitions or runtime paths change, review the exact hooks
again through Codex `/hooks`. WBC does not grant that trust or run independent review.
Finish active WBC work before refreshing. An interrupted refresh can briefly leave
a skill or hook file absent; repeat `install` with the same bindings to recover.
Skill and hook refreshes are separate. If one succeeds and the other conflicts,
resolve the reported conflict and repeat `install`. Do not delete ownership
witnesses or state. See the [recovery contract](docs/ARCHITECTURE.md#owned-integration-refresh).

Changed runtime bytes make prior evidence stale. Run fresh checks and request
semantic review explicitly when needed. Preserve historical evidence. A WBC upgrade does not qualify another Codex version;
see the [support matrix](docs/ARCHITECTURE.md#release-support-matrix).

## Check a project

Select one supported language root. Use `--language rust` for a Cargo workspace.
Keep the same external state directory for setup, checks, review, and removal.
The state and project trees must be separate.

```sh
wbc install --project /absolute/project --language go --state /absolute/wbc-state
wbc doctor --project /absolute/project --language go --state /absolute/wbc-state
wbc prepare --project /absolute/project --language go --state /absolute/wbc-state
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase early --json
wbc check --project /absolute/project --language go --state /absolute/wbc-state --phase full --json
wbc status --project /absolute/project --language go --state /absolute/wbc-state --json
```

`prepare` returns every obligation, project declaration, and feedback instruction.
`check` runs deterministic tools on isolated copies. By default, `status` reads
the retained evidence for the full deterministic check. Declare real contracts, inputs, facts,
and exceptions in [project policy](docs/ARCHITECTURE.md#policy-and-evidence).

| Exit | Meaning for the requested scope |
| --- | --- |
| `0` | Passed for that scope only |
| `1` | A current confirmed failure; other evidence can still be incomplete |
| `2` | Incomplete, stale, invalid, or unavailable evidence |

By default, a clean full check and its current status both return 0. The coding
agent records its semantic review in the session. The CLI reports
`full_policy_acceptance` separately. Adding reviewer settings alone leaves the
default scope in effect. After a retained independent review attempt for the
current inputs, `status` reports the full policy verdict. Stale check evidence returns 2. The
[precedence table](docs/ARCHITECTURE.md#exit-code-precedence) defines mixed results.

### Select a repository structure profile

In the project's `.wbc.json`, set `schema_version` to 2 and add a pinned
`rulesets` entry. Keep the project's existing policy fields. For a Go service,
use this selection with the paths for its resources and router.

```json
{
  "schema_version": 2,
  "rulesets": [{
    "id": "repository-structure", "version": "1.0.0", "profile": "go-http-servemux",
    "scope": {"resources": "internal/httpapi", "router": "router/routes.go"}
  }]
}
```

From the project root, run `wbc prepare --project . --language go` to see the
entry path, companion test and an example. Run `wbc check --project . --language go --phase early`
to check placement. Run it again with `--phase full` to check the registration
and discover tests. Use the same `--state` as setup if you selected a custom path.
Use a literal single-segment route such as `GET /credits` for this profile.
Percent-encoded patterns such as `GET /cred%69ts` leave a structure coverage gap.

For Rust, use `rust-cargo-library` and run the commands with `--language rust`
from the Cargo workspace root. The `resources` path is relative to that root.
For a library at the root, use `{"resources":"src/endpoints"}`. For a member
named `other` in the `other/` directory, set `rust.members` to `["other"]` and
use `{"resources":"other/src/endpoints"}` as the profile scope.
Both profiles add three duties to the complete language baseline. After a repair,
run the full check again. A source edit makes the previous evidence stale.
Use `wbc status` to see which policy duties still need evidence.
See the [selection contract](docs/ARCHITECTURE.md#implemented-selection).

## Review each coding iteration

WBC directs the coding agent to perform a semantic review after each iteration
that changes Go or Rust code or tests. Apply the prepared rules to the public
behavior, ownership, and failure paths. Record the verdict and its evidence before
moving on. Repeat after a repair. This default needs no hooks or additional model
call. The agent reports its findings in the session. The CLI tracks the independent
review separately for full policy acceptance.

## Request semantic review

Use the coding agent's current session for normal iteration reviews. You can
also request an independent review directly. Run this command with a signed-in
Codex CLI. No reviewer setup or usage hooks are required.

```sh
wbc review --project /absolute/project --language go --state /absolute/wbc-state --json
```

WBC refreshes full checks as needed and starts a fresh read-only Codex process.
It uses the CLI's default model unless you set an
[optional override](docs/ARCHITECTURE.md#d2-explicit-review-contract).
There is no WBC call or token quota. Missing counters do not affect a verdict
or the next review. Existing projects need no migration. Old usage ledgers stay
untouched. A failed check, invalid report or unavailable CLI still appears in
the result.

Codex CLI, Claude Code and Antigravity CLI can use the ordinary WBC commands
and in-session workflow. The independent reviewer runs through Codex CLI.
The agent owns repair and obtains fresh evidence after a change.

## Project agent skill

`wbc install` publishes the packaged [WBC skill](wbc/skills/wbc/SKILL.md) only in
the selected project:

```text
project/
├── .wbc.json
└── .agents/skills/wbc/SKILL.md
```

Keep the `.wbc-install-*.tmp` ownership witnesses beside the installed files.
The skill includes the project's root, language, and external state. The agent
uses that binding when calling WBC. Treat generated bindings and ownership
witnesses as local installation files, not a portable template for another
checkout; install separately there. No global skill is installed. Other projects
remain unchanged. Start the agent
in this project; a compatible agent can discover the skill and use WBC itself.
You describe the development task rather than manually driving each CLI step.
For Codex, the skill is also available as `$wbc`. Skill discovery still depends on
the host and does not establish automatic lifecycle support for other agents.

`doctor` checks the owned project skill. `uninstall` removes it only when identity,
bytes, and permissions match. Existing unowned skills, edits, replacements, and
symlink directories are preserved and reported as incomplete. After a packaged
skill change, repeat `install` with the original bindings to refresh it. Legacy CLI-only
installations can add the skill by repeating `install` with the original state.
The installer leaves skill directories and unrelated files in place.

The skill delegates rules and verdicts to the CLI. It does not enable hooks,
grant trust, or authorize independent review.

## Optional Codex integration

```sh
wbc install --project /absolute/project --language go --state /absolute/wbc-state --host codex
```

Codex **0.167.2** has D4 qualification for separate Go and Rust roots.
Codex **0.169.0** has verified deterministic lifecycle support on those roots;
real-model receipt and interpretation were not retested on this version.
Review normal folder trust and exact hooks through `/hooks`. WBC does not approve trust or replace
unowned hooks. The adapter delivers guidance, checks actual changes, and offers
at most two actionable repair continuations per originating turn. It never
triggers independent review automatically.

Other versions, uninterrupted compaction, remote/subagent lifecycle, and
mixed-language aggregate acceptance remain unqualified. Use explicit CLI commands
when lifecycle delivery is uncertain. See the [adapter contract](docs/ARCHITECTURE.md#d4-codex-adapter-contract).

## Remove project integration

```sh
wbc uninstall --project /absolute/project --language go --state /absolute/wbc-state
```

For an installation with Codex hooks, add `--host codex`. Keep publication witnesses
named `.wbc-install-<id>.tmp`. Removal preserves user edits, replacements, unrelated
files, and evidence. Missing ownership evidence requires manual resolution; do
not delete usage records to reset an allowance. See
[ownership and recovery](docs/ARCHITECTURE.md#d3-cli-installation-contract).
Follow the [opt-in procedure](docs/ARCHITECTURE.md#controlled-opt-in-adoption)
before switching an existing project's integration.

## Development and evidence

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and package verification and
[CHANGELOG.md](CHANGELOG.md) for release changes. No general quality gain, cost
saving, or broad semantic accuracy is claimed.

The active product references have distinct roles:

| Document | Owns |
| --- | --- |
| [PRD](docs/PRD.md) | Requirements and product boundaries |
| [Architecture](docs/ARCHITECTURE.md) | Technical contracts, configuration, support, and evidence |
| [Development plan](docs/DEVELOPMENT-PLAN.md) | Delivery order, actual progress, and acceptance records |

[Archived records](docs/archive/README.md) preserve historical results, failures,
and unknown usage. External trial paths identify retained local evidence; a clone
does not contain those artifacts. Historical records are not current instructions.

## License

[MIT](LICENSE). Copyright 2026 jackal-lch.

## Optional WBC Stack

[WBC Stack](https://github.com/jackal-lch/write-better-code/tree/main/wbc-stack)
contains optional development skills in this same repository. It is installed
as a complete collection with `python3 wbc-stack/install.py` from the checkout.
Use `--project /path/to/project` for a project installation. WBC works independently.
`wbc install`, `wbc update`, and `wbc uninstall` do not manage the stack.
See `wbc-stack/README.md` in the checkout for the catalog and installation path.
