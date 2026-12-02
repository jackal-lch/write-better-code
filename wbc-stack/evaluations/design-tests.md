# WBC Design Tests v1

WBC Stack maintainers own [WBC Design Tests](../skills/wbc-design-tests/SKILL.md).
The skill serves requests to design or add tests for an existing feature. It
uses the project's contract, callers, tests and runner. Its output is a suite
or a test plan with the public observation for each material claim. Its
[worked example](../skills/wbc-design-tests/examples/reservations/README.md)
can run from the installed skill. The workflow and fixture use Python's standard
library for the example. Each target project supplies its own test tools.

The method draws on Addy Osmani's
[test-engineer agent](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/agents/test-engineer.md).
The pilot exposed a specific miss. Two baseline suites tested reservations with
one process. Both accepted an implementation that stored each caller's bookings
in a separate file. Both candidate suites caught it. The released workflow asks
which observer must see the result. It also covers missing contracts, test
setup failures and plan-only requests.

## Reproduce the reservation checks

From the repository root run:

```sh
python3 wbc-stack/evaluations/design-tests-cases.py
```

Pass a submitted unittest file as the optional argument to grade another suite.
Use Python 3.10 or later with SQLite. The checker runs the suite once per variant
in a new temporary directory. Expect seven PASS lines and exit code 0.
The suite must accept the original behavior and an equivalent private schema.
It must reject early expiry, late expiry, extension on refusal, shared keys and
process-local storage. Inspect the assertion and expected state before crediting
a rejection. An import failure gives no evidence about reservation semantics.

## Release comparison

Each native Codex CLI 0.172.0 session used gpt-6.2-astra at medium effort in an
isolated project. Both arms received the same eight existing skills and task
inputs. One arm also received the installed release. Requests did not name the
skill. The controller graded the resulting files in fresh directories with
private substitutions. The agent saw neither the substitutions nor the grader.
The release includes the reservation example, so its replay checks backward
compatibility. The installer task tests transfer to a different feature.

| Task | Primary check |
| --- | --- |
| Add reservation tests | Both correct implementations pass. The five broken implementations fail at assertions. Only the requested test file changes. |
| Test the actual Stack installer in an isolated checkout | The suite accepts a correct partial install. It detects an overwritten local skill and an addition made before rejecting a later conflict. |
| Plan a restart test with a pending contract | Identify the missing product decision, keep the expected result conditional, and leave the project unchanged. |
| Name the implementation file | Give the filename and leave the project unchanged. |

The installer trials used the repository installer and its documented project
install contract. We omitted the repository's existing test suite and bundled
skills so each agent could supply its own isolated test data.

The earlier pilot had two runs per arm on reservations. Neither baseline suite
caught process-local storage. Both candidate suites caught it. In the release
replay, the baseline again missed that fault and the release caught it. Both
accepted the private schema rename and rejected the other four faults. Both
arms left the restart expectation conditional in the missing-contract case and
gave the correct filename for the lookup. Neither task changed project files.

On the installer task, both baseline suites and both release suites passed
the original and rejected both faults. We inspected the failed assertions:
the divergent file must retain its contents, and the missing skill must still
be absent after the conflict. The release added no measured detection gain
on this feature. In the ten planned runs it opened on four of four eligible
tasks and zero of one filename lookup. Nine sessions returned a final answer.
One release session produced a passing installer suite but timed out before
its final answer. A fresh retry returned its answer and passed the same independent checks.
The retry is outside the original denominators.

After the native trial, repository-root discovery exposed a working-directory
dependency in the example's child process. The shipped example locates its
module relative to the suite. The three installed example tests and all seven
variant checks passed after that correction. The native trial evaluated the
same skill instructions with the earlier example. The release was exercised
on Codex only. Other hosts and project test runners remain unqualified.

Keep this skill in the optional Stack for contract-based test design. Rerun
the native cases when its description, observer guidance or host changes.
Preserve new real failures that reveal a different missed observer. Record
routing, test assertions and worktree scope separately from tool exit codes.
