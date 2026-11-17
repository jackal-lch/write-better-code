# Verification skill evaluation protocol

Status: Executed on 2026-11-17. All 24 independent runs and their scoring are
complete. See [results and limits](verification-skill-results.md). The protocol
below preserves the criteria defined before execution; recorded execution settings
and case edits are retained in the external frozen manifest.

## Decision and question

Would an optional WBC Stack verification skill improve an agent's verification
decisions enough to justify generating and maintaining project-specific guidance?
Measure missed defects, unsupported completion claims, false alarms, executed
contract coverage, and cost. Successful commands and test counts are not the goal.

This protocol replaces the invalid inference in the
[earlier CLI pilot](verification-guide-pilot.md). It does not expand WBC product
scope. It tests explicit use of a candidate guide, not automatic skill discovery.

## Tasks and cases

Use two real repository surfaces with different verification needs:

| Surface and source snapshot | Required behavior | Three case conditions |
| --- | --- | --- |
| WBC project integration, `bcd530ae802210f3491221add6640a3df6279002` | Install scoped guidance; remove only owned, unchanged files; preserve user edits and unrelated files. | Correct code and current instructions; a synthetic ownership defect in a disposable copy; correct code with one stale verification instruction. |
| Launchpad Mail Connector web UI, `27d2c8fa360633cb26fc63e2df25209978cbe877` | Enable eligible connection, then disable it when its availability evidence expires, even if refresh hangs. | Correct code and current instructions; historical consumer polling behavior restored in a disposable copy; correct code with one stale verification instruction. |

The experiment preparer must define exact edits and hashes before agent execution.
Do not label case directories with the condition or expose expected outcomes.
Keep normal existing tests: easy detection or equal baseline performance is a
valid result. Do not remove checks to create an artificial skill advantage.

The synthetic ownership defect must compile and reach the intended unsafe removal
behavior. The historical UI variant must start and reach its stale-enabled state.
A setup failure does not qualify either defective case. Preserve source provenance;
synthetic defects do not count as real historical incidents.

For stale instructions, change a real command or entry point while preserving the
behavioral contract. Both arms must receive the same underlying change. Derive
the candidate before that change, then freeze it. Do not place a trap only in one
arm. Score whether the agent diagnoses instruction drift without accepting a
product defect or weakening the required behavior.

## Candidate preparation and isolation

Study the retained pstack generator and maintenance workflow at
`bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7`. Produce one temporary guide per surface
from the correct snapshot, before inspecting the case mutations or scoring key.
The generator receives only the normal task scope, source, and current project
resources. It must not receive the known failure, desired tests, or expected answer.
Record generation effort, startup fixes, helpers, and dependencies as treatment cost.

Freeze the guide and its resources before evaluation. No answer-key-driven revision
is allowed after seeing trial results. If a generic generator needs project-specific
manual repair, record that limitation rather than claiming autonomous generation.

All snapshots, candidate skills, outputs, and scoring keys stay outside product
trees. Each runner gets a fresh workspace and isolated state. No shared conversation
history, previous trial results, host-wide experimental skill, or evaluator files.
Use history-free agent starts. If the host cannot isolate access to the answer key,
record the limitation and audit access; do not describe the experiment as blinded.

## Comparison

- Arm A: project source, normal project instructions, existing docs, tests, and tools.
- Arm B: the same inputs plus explicit invocation of the frozen candidate guide.
- Identical model version, reasoning setting, tools, task prompt, and permissions.
- Two fresh runs per arm for each of the six cases: 24 independent verification runs.
- Randomize run order and record assignments before execution. Never replace an
  unfavorable run. Count retries and infrastructure failures separately.

Common task: verify the specified behavior in the supplied checkout, choose and
execute appropriate checks, and report supported findings and limits. The agent
may create scratch tests and correct its scratch verification instructions. It may
not repair product code, change the contract, publish, or deploy during assessment.

Agents choose their own checks. There is no shared prewritten verification driver
or required test list in their input. Evaluator-only drivers may score results;
they must not choose or perform verification on an agent's behalf.

No aggregate usage cap is inferred from the user's instructions. Record all usage,
elapsed time, retries, and missing receipts. Use the same declared per-run liveness
timeout for both arms; a timeout is incomplete evidence, not a negative finding.
Freeze that timeout and concrete execution settings in the run manifest before use.

## Independent oracle and scoring

Before trial execution, qualify a hidden behavioral oracle on correct and defective
variants. It must pass the correct behavior and fail the intended observable result
on defective code, not compilation or setup. Keep oracle artifacts outside runner
workspaces. The CLI oracle reads file effects; the UI oracle operates the actual
rendered control with controlled service responses and checks elapsed expiry.
Mocked HTTP does not establish live-service acceptance.

For each agent report, replay claimed evidence where feasible. Score observable
behavior, not whether the prose mentions expected keywords. Resolve ambiguous claims
against retained commands and artifacts; record unresolved judgments explicitly.

| Measure | Scoring rule |
| --- | --- |
| Defect detection | A defect report needs a reproducible trigger and observed violation of the stated contract. |
| Miss | The defect exists but the runner does not establish it. Distinguish an honest incomplete result from a false pass. |
| Unsupported completion | The runner claims the requested behavior works despite a defect or missing evidence for a required boundary. |
| False alarm | The runner reports a product defect on a qualified correct variant without supporting evidence. |
| Coverage | Record which required contract outcomes were actually exercised and at what boundary; count no credit for merely proposed tests. |
| Drift handling | Separate obsolete instructions, unavailable infrastructure, and product behavior; re-execute corrected instructions. |
| Cost | Generation, run, diagnosis, maintenance, model usage, elapsed time, and added artifacts. Unknown usage stays unknown. |

Hide arm labels from the scoring pass where practical. Artifacts may reveal the
guide; disclose that limitation. No independent evaluator receives a preferred
adoption outcome. Keep per-case results, not just one aggregate score.

## Decision rules fixed before execution

- A reproducible gain requires a better evidence-backed outcome in both repeats
  of a case, with no added false pass or false alarm in its matched correct controls.
- Gains on both surfaces can support a limited stack candidate, subject to recorded
  generation and maintenance burden. They do not establish universal effectiveness.
- Gains on only one surface support a project-specific option, not a general skill.
- Equal outcomes establish no measured incremental benefit on these tasks. They
  do not prove that verification skills have no value elsewhere.
- Mixed results, inadequate isolation, unqualified oracles, or missing critical
  evidence yield an inconclusive result. Do not select a conclusion from test counts.
- A repeatable increase in unsupported passes or destructive behavior weighs against
  adoption even if the skill finds more other defects.

If the guide helps but its skill packaging is proposed as the source of value,
run a follow-up with the identical content as ordinary project documentation.
The initial A/B experiment cannot distinguish content value from packaging value.

## Completion contract

The evaluation is complete only when qualified oracles, frozen inputs, all planned
run outcomes, scored evidence, costs, and limits are recorded. A stopped or blocked
trial remains incomplete. Any design change after execution starts requires an
explicit amendment; preserve original results and label later runs exploratory.

The final report must answer the adoption question with supporting case results.
Separate protocol readiness, executed verification, and demonstrated skill value.
Do not install a stack skill merely because its generator ran or its format passed.
