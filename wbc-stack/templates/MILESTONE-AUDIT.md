# Cross-Layer Milestone Audit Gate

Run this gate once per layer integration (or every 3-4 completed modules). Per-module design reviews and green unit tests do not substitute for these 4 probes.

## Fixed Probes

### 1. Orphan Capability Diff
- List every exported capability flag, config field, wire option, or policy knob added in the lower layer(s).
- Diff against production callers in the upper/bootstrap layer(s) (excluding `*_test.go` and `#[cfg(test)]` / `tests/`).
- **Red line (`WBC-DET-1`)**: Any capability read in a production branch with 0 production write sites and >=1 test write sites is a release blocker unless explicitly documented and annotated as external config (`// wbc:allow external-config`).

### 2. Vertical Wire Trace
- Trace each user-visible feature from the outermost public entry point (HTTP/CLI/SDK/host bootstrap) down through every middle layer to every real wire encoder or persistence backend.
- Verify multi-implementation interfaces (Providers, Backends, Stores, Transports) through a shared `Run<Iface>Contract` / `contracttest` matrix covering every implementation, with feature toggles both on and off.
- **Red line**: Passing only on 1 implementation or only via a lower-layer helper constructor does not satisfy cross-layer acceptance.

### 3. Path Parity Diff
- Enumerate every execution path that performs the same responsibility: primary execute, resume/continuation, retry, queued vs immediate dispatch, async child/background task, batch continuation, and crash reconcile.
- Build or update a **Path Parity table** in the owning design doc comparing each path against the primary guarded choke point (policy/auth wrapper, input/output limits, gating, cancellation, synchronous critical-state accounting).
- **Red line (`WBC-SEM-1`, `WBC-SEM-3`)**: Reject duplicated raw lower-layer calls that bypass the primary guard, critical state derived solely from lossy/droppable event streams (`WBC-DET-2`), or cross-resource persistence ordering that causes external polling `412`/`409` races.

### 4. Test-Substitute & Test-Only-Field Audit
- Inspect every integration, API, and cross-layer test claiming milestone acceptance.
- **Red line (`WBC-SEM-2`)**: Reject the test as acceptance evidence if it:
  1. Stubs an internal production collaborator or callback (e.g. lifecycle/resume hooks, policy wrappers, internal processors, or dispatchers) instead of wiring the real component;
  2. Uses a test-only constructor/fixture that populates capabilities/metadata the real production entry point never populates;
  3. Peeks into internal storage or hardcodes internal IDs an external caller cannot obtain via public APIs;
  4. Tests a cross-cutting behavior on only 1 implementation of a multi-implementation interface.
- Confirm the fast (`<2s`), zero-external-network Walking Skeleton E2E test passes under default `go test -race ./...` / `cargo test`, and confirm configured cross-OS builds (`WBC-DET-3`) pass during `wbc check --phase full`.

## Sign-Off Record

Record for the milestone:
- Revision / commit audited
- Probe 1-4 results with exact file:line or command evidence
- Any open gaps or explicit Path Parity exceptions approved by the owner
