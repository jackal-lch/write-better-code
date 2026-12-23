---
name: wbc-design-tests
description: Add tests for an existing feature when the user wants confidence in its behavior or asks which gaps in its suite matter.
---

# Design tests for an existing feature

Keep every test in the project's standard runner (`go test`, `cargo test`, `unittest`). Do not introduce a custom testing framework.

## Workflow

1. Read the request, the documented behavior, the public entry point and its callers. Read the existing tests and the project's test command. Identify a promise that the existing tests could still pass if the feature broke. Cite the contract or caller that needs it. Treat behavior with no established expectation as an open question.
2. Choose an input or sequence that distinguishes correct behavior from a plausible failure. State who performs each action and what they can observe. Pick the smallest test that reaches that observer through the real boundary. For a shared or durable result, ask who needs to see it and when. A second call on the same object can miss a failure that appears after reopening, restarting, switching callers, or polling across resources before a parent transition commits.
3. Add the missing cases using the existing runner, isolation and fixture conventions, applying the mandatory boundary rules below. Assert the public result and any promised side effect. Leave private names and incidental ordering free to change. If the request asks only for a plan, give the cases, expected observations and runner without editing files.
4. Run the affected tests through the project command (e.g. `go test -race ./...` or `cargo test`). Check that the intended cases actually ran. Where practical, replay a plausible fault in a disposable copy and inspect the failing assertion. For JS/TS logic modules, you may automate single-edit fault replay in an isolated temp copy with `node scripts/mutate.mjs --cmd "<test cmd>" --file <src> [--lines a-b]` (or `--edits <json>` for other languages) and triage surviving mutants; for stateful JS/TS transition logic, copy the standard-runner template `property-checker.mjs` (from `wbc-stack/templates/js/`) into the project's `node --test` suite and isolate each action's `apply` to the unit under test so downstream errors do not mask missing input guards. A setup error proves nothing about the promise. If a required dependency or observer is unavailable, report the remaining gap. A substitute must observe the same behavior to support the same claim.

## Mandatory test design rules

### Edge-only fakes and external black-box packages

- Place API, integration, and cross-layer tests in external black-box packages (`package <pkg>_test` in Go; `tests/*.rs` integration targets in Rust).
- Fake or mock **only** outermost I/O boundaries (`httptest.Server`, local loopback listeners, tempdir SQLite/Postgres, controlled clock/transport). Wire the real middle and upper layers (real orchestration, policy/auth wrappers, lifecycle/retry hooks, and encoders or storage adapters).
- Reject invalid test substitutes as acceptance evidence for integration, API, or cross-layer claims:
  1. Never stub an internal production collaborator or callback (e.g. lifecycle/resume hooks, policy wrappers, processors, or dispatchers) when testing an end-to-end or cross-layer flow.
  2. Never use a test-only constructor or fixture that populates capability flags or metadata that the real production entry point never populates.
  3. Never peek into internal storage or hardcode internal IDs an external caller cannot obtain; acquire every session, resource, interaction, or entry ID exclusively through public APIs.

### Shared contract test matrix (`Run<Iface>Contract`)

- For any interface, trait, or protocol with 2 or more implementations (Providers, Backends, Stores, Transports), define a shared contract suite (`Run<Iface>Contract`, modeled on Go's `testing/fstest`) and run it against **every** implementation.
- Cross-layer features (such as caching, streaming, retries, auth propagation, or persistence guarantees) must be exercised from the real host entry point down to every real wire encoder or backend, toggling feature flags both enabled and disabled. Testing only 1 implementation is insufficient evidence for a cross-cutting claim.

### Parameterized capacity and boundary tuple

- Do not rely on uninjectable magic buffer, queue, or payload constants in production logic when verifying overflow or limit behavior. Accept parameterized capacity/limit options (with safe production defaults) so overflow tests stay fast and deterministic in standard `go test` / `cargo test`.
- For stateful batches, queues, event streams, and bounded buffers, cover the full boundary tuple rather than single-item happy paths:
  1. **`N=2` compound faults**: multi-item or multi-tool sequences (e.g. approve + deny/answer, trailing sibling re-entering the same policy guard).
  2. **`Cap+1` overflow**: exceed buffer capacity by at least 1 to verify lossless synchronous critical state (billing/tokens/terminal state) and explicit overflow error/signaling.
  3. **`Max+1` payload limit**: exceed max body/output/text size by 1 to verify truncation, spill, or rejection semantics.
  4. **Mid-flight caller `ctx` cancel**: cancel or disconnect the caller context mid-operation and verify clean unwind, resource release, and no goroutine/task leaks.

## Output and references

Deliver the requested tests or plan. For each material claim, identify the promise, the observation that covers it and the test or command that supplies the evidence. Report failures and unverified boundaries. A failing test can expose a product defect. Keep repairs within the user's scope.

### Worked and proven examples

- The [worked reservation example](examples/reservations/README.md) shows how choosing the observer changes the test.
- Historical motivating examples (for reference only; apply the rules above generically to any repository's domain and entry points) from Capsule commit `f0a43a4`:
  - `agent/accounting_events_test.go` — parameterized `Cap+1` event-stream overflow + synchronous cumulative usage/cost accounting.
  - `agent/provider_contract_test.go` — real `agent.Open` entry point across 6 cloud wire encoders × `prompt_cache` toggle.
  - `agent/e2e_gateway_contract_test.go` — black-box HTTP + SSE E2E with edge-only fakes, zero stubbed internal resume hooks, and zero store backdoors.
