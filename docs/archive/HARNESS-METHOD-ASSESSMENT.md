> Historical reference. This record is not current product guidance.
> Use the [PRD](../PRD.md), [architecture](../ARCHITECTURE.md), and
> [development plan](../DEVELOPMENT-PLAN.md) for coding. Status and next-step
> statements below describe the time of the original record.

# Harness method assessment

Date: 2026-11-11

Status: Operating-method recommendation for discussion. Core design is on hold.
This document does not approve a runtime, API, module layout, or migration.

Historical candidate assessment. Use the [consolidated plan](PLAN-FOR-REVIEW.md)
for the historical proposal. Use [the method decision](METHOD-DECISION.md) for the
current method, and [the feasibility record](FINAL-FEASIBILITY.md) for
actual native probe results. This document does not select a default.

The [reference implementation and outcome review](INDUSTRY-METHOD-REVIEW.md)
challenges this recommendation. Treat completion-only checking as a candidate,
not a selected default. Evaluate cheap early diagnostics separately from broad
verification and paid semantic review. Core design remains on hold.

## Decision before architecture

First choose when review happens, how execution is triggered, which evidence is
used, and how findings return to the coding agent. Only then design a shared core.
The existing Go and Rust implementations are evidence and constraints, not a
reason to preserve either product's scheduling as the new default.

The earlier mechanism evaluation did not compare review schedules or native host
delivery. It cannot establish the best complete operating method. Keep empirical
results, documented host capabilities, and engineering judgments separate.

## First principles

WBC improves the existing agent's output against declared rules. It needs a closed
loop, not control over the entire development process:

1. Make requirements available before relevant work.
2. Observe actual changes without depending only on agent declarations.
3. Check a coherent, identified source state against the requirements.
4. Return useful, current evidence to the agent's model context.
5. Let that agent repair, rebut with evidence, or report a blocker.
6. Recheck the changed state within a bounded budget.

Missing any link weakens the result. Automatic execution without model-visible
delivery is not a working feedback loop. Model-visible feedback without repair is
not a repair outcome. A successful command does not prove the intended behavior.

WBC does not need to reject every imperfect intermediate edit. Many valid changes
temporarily break builds across files. The useful control point is a coherent
review checkpoint, not every generated token or proposed write.

## Mechanisms are different layers

Hooks and native extensions are triggers and delivery integrations. A CLI is a
callable execution interface. Scripts implement checks. Tools and MCP expose calls
to a host or model. Prompts express judgment criteria. Gates decide whether a
specific action or status may proceed. These are not mutually exclusive products.

The following comparisons are engineering judgments about those control points.
They are not measured quality, speed, or cost rankings.

| Method family | Invocation and feedback | Strength | Limit and cost | WBC disposition |
| --- | --- | --- | --- | --- |
| Rules files, prompts, and skills | Host loads instructions; model chooses how to act | Low integration cost; guides decisions before defects exist | Compliance and command invocation remain voluntary; repeated large text costs context | Use concise rule guidance; insufficient alone |
| Slash command, shell CLI, or script | Human or agent calls it; tool result returns to caller | Portable; explicit scope; easy to reproduce | Can be skipped; results printed outside the session do not reach the model automatically | Required explicit review path and callable executor |
| Model-callable tool or MCP | Model invokes a structured operation | Good input/output contract; supports hosts without shell access | Tool availability does not ensure invocation; background notifications are not guaranteed model turns | Optional transport only when a host needs it; not the scheduling policy |
| Synchronous lifecycle hook | Host invokes a command and waits | Automatic at an observable boundary; immediate feedback | Host-specific trust and event semantics; expensive hooks delay the agent | Preferred automatic review at a completion checkpoint |
| Asynchronous lifecycle hook | Host starts background work; delivers later | Work can overlap coding | Intermediate source, superseded results, late delivery, cancellation, and concurrency | Not the initial semantic default |
| Native extension/plugin events | Host event handlers invoke work and inject context | Can express a final actionable boundary and richer delivery | Different APIs, versions, and lifecycle details per host | Use the native equivalent of the selected hook method |
| Pre-tool interception or wrapped edit tools | Inspect or deny an operation before execution | Useful for narrow rules about a known operation | Incomplete cross-file code; alternate write paths; model latency per write; false blocks | Not the code-quality review boundary |
| File watcher or polling daemon | Filesystem changes trigger work | Sees writes outside named edit tools | Cannot identify agent intent or reliably inject into its session by itself; background service lifecycle | Unnecessary for the initial method |
| Outer CLI wrapper, SDK runner, or custom agent loop | Own the agent process and tool/message flow | Strong scheduling and delivery control | Changes how users launch agents; owns interruption, auth, session state, and compatibility | Outside WBC's lightweight existing-session scope |
| Git hooks and CI/required checks | Commit or remote events execute checks | Useful evidence and protected delivery control where configured | Late feedback; may lack working-tree changes and same-session delivery | External consumer of checks, not the coding-session method |
| Editor/LSP diagnostics | Editor reports syntax, types, or lint findings | Fast feedback for supported languages and clients | CLI hosts vary; not a general semantic obligation reviewer | Reuse actual tool evidence where available; do not build an editor platform |
| Permissions and OS sandboxing | Restrict resources and actions | Real boundary for the resources actually controlled | Does not establish architecture, correctness, or compliance with prose rules | Host responsibility; not a substitute for WBC review |

A prompt-based or model-based hook still relies on fallible model judgment.
Running that judgment from a hook makes invocation automatic, not the verdict
deterministic. JSON schemas can validate response structure, not reasoning truth.

## When to review

| Timing | Benefit | Failure mode or overhead | Assessment |
| --- | --- | --- | --- |
| Before editing | Can guide design choices | Proposed code and runtime evidence do not yet exist | Supply rules; do not require speculative code approval |
| During generation or before each write | Earliest possible intervention | Sees incomplete code; blocks multi-file work; highest interruption frequency | Poor default for semantic review |
| After every edited file/tool | Early local diagnostics | Can review temporary breakage; shell and patch tools differ; many repeated runs | Do not launch a semantic call per edit |
| After a quiet edit interval | Coalesces edits and overlaps work | Quiet time is not semantic completeness; long edits still create many bursts | Candidate optimization only if measurement justifies it |
| After a successful test/build command | Source is more likely coherent | Agent may not run that command; success can mean zero tests or weak coverage | Useful explicit early checkpoint, not the only automatic trigger |
| At the end of a changed agent turn | Natural handoff with a coherent work batch | Adds end-of-turn wait; a turn is not necessarily a whole task | Recommended automatic baseline |
| Only on explicit human/agent request | Lowest surprise; useful for existing code and interim review | No automatic coverage | Required fallback and manual override |
| At commit/merge or session exit | Delivery boundary or cleanup point | Too late for normal repair; an exited session may not accept feedback | Not the primary feedback point |

Do not infer task completion from an assistant saying "done". Use host lifecycle
events. Do not equate a low-level model response, tool iteration, end of a user
turn, idle session, and session exit.

## Recommended minimal operating method

Use concise startup guidance, a callable CLI review operation, and a small native
integration that runs review when a source-changing turn is about to settle.
Use the same review operation for explicit early review and human-triggered review.
Do not add a persistent daemon, MCP server, outer agent runner, or mandatory
per-edit semantic review to the initial method.

### Start and change observation

At session start or resume, provide the applicable rule guidance and how findings
will arrive. Avoid repeated full rule dumps. Refresh changed policy and required
context after compaction through the host's supported mechanism.

During work, observe potential changes cheaply. A tool event is a hint, not proof
of a changed file. Check actual source state at the review boundary, including
untracked files, deletions, and relevant policy/configuration changes. Do not rely
only on events named Write or Edit, transcript command text, or the Git HEAD SHA.

No relevant change means no automatic review. An explicit review can still inspect
existing code without a new edit. A matching, current review may be reused only
for its actual evidence scope; unchanged source alone is insufficient if policy,
tools, configuration, or declared inputs changed.

### Deterministic checks

At the checkpoint, identify the candidate state and execute the configured language
and project checks on that state. Use actual exit status, selected configuration,
output, and test evidence. A test command's presence in history is not a receipt.

Formatting, compilation/type analysis, static analysis, tests, race checks, and
project behavior checks have different coverage. A successful run establishes only
that coverage. Report zero executed tests separately when the runner can establish
that fact. Do not infer that each behavior has been tested from a broad green run.

Return actionable mechanical failures first. Do not pay for ordinary semantic
review of a source state that is already awaiting a mechanical repair. Missing
tools and execution failures remain setup or evidence gaps, not code defects.
Do not spin a repair loop merely because the environment is unavailable.

The language's checks need not all be cheap. Run required expensive checks at the
checkpoint rather than on every write. A separate early CLI check is available
when the agent or human wants faster feedback.

### Semantic review

After required mechanical checks succeed, use a fresh read-only review context.
Send the predefined rules, project contracts, exact change and relevant current
source, and actual check evidence. Independence here means a separate context,
not a requirement for a different model provider or a team of agents.

The reviewer judges semantic obligations such as ownership, error handling,
validation boundaries, concurrency reasoning, and architecture under the declared
rules. It should not invent unrelated quality goals or rewrite project policy.
Requesting source-grounded counterexamples is more useful than asking whether the
code "looks good".

Do not assume a diff contains enough context. Include related source needed for
the obligation. Missing callers, implementations, or configurations limit the
conclusion. Mark affected obligations unknown instead of claiming whole-project
compliance. If source or budget limits prevent adequate review, say so. This
method does not mandate a code graph, retrieval service, or unlimited full-source
model input.

Every result identifies its scope. Relevant obligations cannot silently disappear.
A scoped review is not a complete project acceptance result. Manual broader review
uses an explicit scope and the same evidence requirements.

### Return findings to the same agent

Return concise, structured findings through the host's model-visible context or
tool result. A terminal notification, UI warning, log file, or report path alone
does not establish that the model received the actual findings.

Each actionable finding needs the rule, current location, triggering condition,
consequence, and supporting evidence. Distinguish an executed failure, a semantic
finding, and an unknown assessment. A semantic finding is not automatically an
independently confirmed defect.

The agent should inspect the finding, repair it when valid, provide a source-based
rebuttal when incorrect, or report a blocker. WBC does not edit the agent's plan,
patch code, or silently waive a rule. A suggested fix is guidance, not proof that
the fix works.

Check freshness again before delivery. Superseded evidence must not be presented
as current. Retain full details outside the short message; deliver the actionable
content directly rather than only telling the agent that a report exists.

### Bounded continuation, not workflow orchestration

For supported hosts, a new actionable finding can request another agent response
at the completion checkpoint. This completes the feedback loop without gating
individual writes or defining plan/implement/test phases.

Bound the repair/review cycle. As an initial operational limit, allow at most two
repair continuations for one user turn. This limit is a proposed safety bound,
not an experimentally optimal value. Also bound command and reviewer runtime and
usage. Do not repeat unchanged findings endlessly or start parallel review loops.

After repair, verify the new source. If the bound is exhausted, retain unresolved
findings and report incomplete verification. A tool failure, unknown, user abort,
or request for user input must not create an endless forced continuation. Never
turn an incomplete result into a pass to end the loop.

Some hosts emit the assistant's final text before running their Stop event.
Continuation can repair the handoff cycle, but it cannot retract text already
displayed. Do not promise that a completion hook prevents every premature claim
of success or provides a protected merge gate.

## Host capability and honest fallback

Primary references checked on 2026-11-11:

- [Codex hooks](https://learn.chatgpt.com/docs/hooks): supports command hooks,
  model-visible additional context, and synchronous Stop continuation. Background
  completion does not start a turn when idle. Session exit cancels pending hooks.
- [Claude Code hooks](https://code.claude.com/docs/en/hooks): supports command hooks,
  Stop continuation, and asynchronous delivery. Its documented `asyncRewake` can
  wake on exit code 2; ordinary background delivery has different behavior.
- [Pi extensions](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md): supports lifecycle events and model-visible custom messages.
  Current documentation distinguishes low-level `agent_end` from the actionable
  `agent_before_settle` and notification-only `agent_settled` events.
- [MCP tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools):
  exposes callable tools; its tool model alone does not require automatic review.

The local CLIs reported Codex 0.167.1, Claude Code 2.1.296, and Pi 1.5.0. These
version checks do not qualify native integrations. Current online documentation
does not prove every installed version implements every described event.

Codex and Claude Code can map the selected checkpoint to their synchronous Stop
behavior. Pi needs the corresponding actionable extension event for its pinned
version, not an assumed hook with an identical name. Each integration must prove
invocation, current result delivery, and bounded continuation in the real host.

A host with no suitable events can call the CLI and return its tool output. That
is explicit review, not automatic harnessing. If it also lacks a way to put results
into the model context, WBC can produce a report but cannot claim an automatic
repair loop. Do not build an outer launcher to disguise this capability gap.

## What is established and what is not

The [first evaluation](MECHANISM-EVALUATION.md) established narrow real-tool
behavior cases, focused semantic controls, one controlled repair, and concrete
interception counterexamples. It also measured material model overhead on tiny
fixtures. It did not compare native schedules, prove same-session semantic repair,
or measure benefit against an otherwise identical unguided coding agent.

The recommended completion-checkpoint method follows from minimizing mandatory
machinery while keeping invocation and feedback in the same session. This is an
engineering selection under WBC's constraints, not a measured universal optimum.
Pure background semantic review remains a plausible alternative if native trials
show earlier useful repair without excessive stale work, cost, or lost delivery.

Before core design, test the recommended method against background-after-edit and
explicit-only review on the same tasks. Freeze task, model, rules, tools, and
external oracles. Measure final behavior, confirmed findings, misses, false
positives, repair outcomes, stale calls, received messages, interruption, latency,
tokens, and unresolved exits. Include shell writes, multi-file temporary breakage,
no-change discussion, source changes during review, user interruption, and a
reviewer failure. These trials select the method; they are not permission to add
unrelated functionality.
