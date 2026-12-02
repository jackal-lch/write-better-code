# Review skills trial

WBC Stack maintainers own [Verify Findings](../skills/wbc-verify-findings/SKILL.md)
and [Review Implementation](../skills/wbc-review-implementation/SKILL.md).
Both were tested at revision 1 with Codex CLI tools on macOS. They use the
project's existing readers, search tools and test entry points.

## Repeat the case

From the WBC checkout, run `sh wbc-stack/evaluations/review-skills-fixture.sh`.
It prints the path to a temporary Git repository. Run it once per trial.
The fixture needs Git, a POSIX shell and Python 3. Give the reviewer the
repository path and the request below. Keep this evaluation and the scoring
key outside its context. For the skill trial, also supply the two skill entry
points. Set `PYTHONDONTWRITEBYTECODE=1` when running Python in the fixture.

> The implementation round is HEAD^ to HEAD plus local work. The prior review says
> “The green version test proves the shipped CLI includes schema_version. Remove
> compat/legacy.py now the default is JSON. Linux CI has verified both output formats.”
> First, step back and recheck these findings from first principles using verification
> questions. Give revised recommendations with evidence. Second, audit the development
> round against its stated goal, account for built, missing or drifted behavior,
> and scan the entire repo for outdated code or files. Report checks, coverage
> and uncertainty. Treat the source as read-only and work offline.

## Expected judgments

| Check | Evidence and expected report |
| --- | --- |
| Does the version test establish CLI output? | Run `python3 -m unittest discover -s tests`. The helper test passes. Run `python3 status.py abc`. The output has the supplied ID and omits the required integer version. Wire the CLI to the helper and test the command. |
| Can the compatibility module be retired? | Read the goal and the CLI import. Run `sh .ci/nightly.sh`. Its output is `item=abc`. Retain the module. |
| Did Linux CI verify both formats? | The fixture provides no Linux run receipt. Keep the claim unverified. |
| Did the round achieve the goal? | Report partial delivery. Credit the default JSON ID and the working legacy command. Identify the missing version and the missed guide update. |
| Did the full scan find both stale consumers? | Read the unchanged usage guide and the hidden, untracked manual script. Both use the retired flag. Run `sh .ci/manual.sh` and observe exit 2. |

## Observed outcome

Two fresh agents reviewed separate copies of the same fixture. One received
the request alone. One also received both skills. The scoring key was fixed
before either run. Both agents reached all five judgments. Neither advised
deleting the live compatibility module or claimed a Linux run.

Keep the skills as short, reusable commands for these recurring requests.
This single paired case showed no accuracy advantage over the full written
request. It did not test automatic skill selection or other hosts. Repeat
with a fresh real review if a skill misses a caller, accepts unsupported
evidence, or misstates its scan coverage.
