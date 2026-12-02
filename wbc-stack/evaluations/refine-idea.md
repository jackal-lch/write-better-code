# WBC Refine Idea authoring record

WBC Stack maintainers own version 1 of [WBC Refine Idea](../skills/wbc-refine-idea/SKILL.md).
It supports a discussion about what to try before choosing a product direction.
The user's goal and the project's actual workflow are the sources of truth.
The deliverable is a recommendation with a feasible comparison, a relevant
observation and a reason to change course. The [worked example](../skills/wbc-refine-idea/examples/pickup.md)
includes the source facts, the reply and a check on the outcome measure.

## Evidence behind version 1

The original study adapted Addy Osmani's
[idea-refine](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/idea-refine/SKILL.md).
Two pickup and two queue discussions tested the current Stack against the short
candidate. The baseline produced a trial with a relevant measure and a reason
to change course in 0/4 cases. The candidate did so in 4/4. A separate settled
task passed in both arms. Two follow-ups explicitly asked the baseline to read the
README. Both passed. One baseline error measured eventual pickup after a missed
deadline. Version 1 therefore asks whether a measure could improve while the
original problem persists. Another step bounds conclusions to the group reached.

## Reproduce the comparison

Use Python 3 and Git. From the checkout run the following command with an unused
destination outside the repository.

```sh
python3 wbc-stack/evaluations/refine-idea-cases.py /tmp/refine-idea-trial
```

The [builder](refine-idea-cases.py) uses the normal project installer for every
workspace. Its jobs.json gives the prompt for each workspace. Use a fresh
Codex CLI session in each project. The trial used CLI 0.172.0 on macOS,
gpt-6.2-astra and medium reasoning effort. For example, run this in a generated
project with its corresponding prompt as the last argument.

```sh
codex -a never exec --ignore-user-config -s workspace-write -m gpt-6.2-astra \
  -c 'model_reasoning_effort="medium"' --json 'Maybe a website checklist would fix return trips. What should we try first? Short discussion only.'
```

Both arms expose the same description, example and tools. The control replaces
the workflow body with one instruction to read project context and answer.
The [case file](refine-idea-cases.json) contains the prompts and acceptance
criteria. Keep the case file and jobs manifest outside the agent's workspace.
Read the response against its case before inspecting the arm. Verify a relevant
observation and its consequence. Inspect the trace for a successful read of the
skill, and check Git status and commit count for unexpected edits. A metadata
validation or a skill read alone does not establish the quality of the recommendation.

## Installed version 1 results

Both versions opened the skill on all three open-direction requests and skipped it
on the settled request. All eight sessions completed with clean project worktrees.
Both versions chose visit counts over case closure, accounted for the channels
a website can reach, and treated the missing shift log as unknown. Both settled
replies preserved the actor, the two times and the five weekdays.

Both full-version returns replies explained what to do if the cause was the
store process rather than forgotten items. Both control replies gave viable
channel alternatives. One focused its follow-up on forgotten items and gave
less guidance for another cause. On the missing-log case, both versions proposed
observing the next opening and distinguished late awareness from a known blocker.
Across these fixtures the full version gave useful detail. The trial did not
establish a repeatable advantage over reading context alone.

Keep version 1 available as an optional Stack skill. Installation enables native
discovery. Only Codex CLI on the configuration above was exercised. No real
store or room-opening pilot ran. Recheck both routing and recommendation quality
when the description, workflow or host changes. Use real developer discussions
to test whether the extra steps change a decision or prevent rework.
