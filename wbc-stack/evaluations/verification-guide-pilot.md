# Verification guide feasibility pilot

Date: 2026-11-17

Correction: The original recommendation to defer a verification skill based on
this pilot is withdrawn. The experiment tested CLI behavior, not the incremental
value of a skill. It did not evaluate adoption. The execution results below are
retained as evidence of those operations only. The later
[independent experiment](verification-skill-results.md) records separate results.

## Method and scope

Inspected pstack's `create-verification-skill` and `maintain-verification-skill`
at retained commit `bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7`. This was not a check of
latest upstream. The generator emphasizes launch, readiness, user-path driving,
observable side effects, retained evidence, and a feature map. The maintenance
workflow separates instruction drift, driver gaps, and product defects.

Used WBC at `bcd530ae802210f3491221add6640a3df6279002` for a real CLI journey:
install project integration, inspect readiness, repeat installation, remove owned
files, and preserve user edits. This is tied to the existing project-skill ownership
contract. It tests the possible discovery/verification gap without adding product
requirements or calling a model.

The baseline used CONTRIBUTING.md, tests/README.md, the packaged WBC skill,
the architecture contract, and installation/project-skill tests. The treatment
used a temporary project-specific guide with one mapped feature, distilled from
pstack. It was neither installed nor added to the stack. No full pstack generation
or maintenance workflow was claimed: there was no feature-reader swarm or PR.

Both runs used the same external driver and independent disposable Go projects
and state directories. The driver called the public CLI in subprocesses with real
tool discovery, then checked outputs and file side effects. It did not mock the
CLI or call internal installation functions. This controls execution differences,
but does not measure an agent's ability to discover or follow either resource.

## Executed results

| Check | Existing resources | Temporary guide |
| --- | --- | --- |
| Install, doctor, repeated installation without replacing the skill inode | Pass | Pass |
| Remove unchanged owned skill and policy | Pass | Pass |
| Refuse removal of an edited skill and preserve its bytes | Pass | Pass |
| Preserve unrelated user instructions and external state | Pass | Pass |
| Reject a deliberately invalid language argument; replay valid commands successfully | Pass | Pass |
| Remove disposable project while retaining logs and state | Pass | Pass |

Each arm ran 12 CLI operations. All expected exit codes and file assertions passed.
The stale-instruction control was an injected `--language golang` command, not
observed historical drift. It failed argument parsing; it was not classified as a
product defect. Correction used the supported `go` argument without changing code
or weakening the ownership assertions. This is a narrow drift control, not proof
of autonomous maintenance or detection of silently outdated expectations.

The guide added no new executable oracle for this journey. Its possible benefit
is consolidating existing instructions, which this experiment did not measure.
Passing twice through a shared driver is not evidence of skill efficacy, parity
between agents, reduced discovery cost, or better defect detection.

## Limits and next decision

No independent agent comparison, injected product defect, live host hook,
installed-package trial, browser journey, or paid review ran. The real CLI used
the development checkout. One mapped feature was driven; other WBC surfaces were
not qualified. The original before/after tests in Launchpad remain separate evidence.

This result cannot support adopting or rejecting a verification skill. Retain the useful
criteria: real user entry points, observable side effects, owned cleanup, and an
explicit distinction between instruction drift and product defects. Existing
project tools can implement them without another skill.

A further trial must let independent agents choose and execute verification, with
and without a candidate skill. A baseline that performs well is a valid result;
do not select only tasks that favor the treatment. See the
[replacement experiment protocol](verification-skill-protocol.md).

## Evidence

External directory:
`/Users/jackal-work/Developer/.wbc-evaluations/verification-skill-20261117-01/`.

It retains the plan, temporary guide and feature map, execution driver, per-command
stdout/stderr, per-arm result records, and aggregate results. Disposable projects
were removed; external state and evidence survived. These local artifacts are not
runtime dependencies of any skill.
