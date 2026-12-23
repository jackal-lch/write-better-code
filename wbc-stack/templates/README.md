# WBC Stack Templates and Milestone Gate

Copyable project templates for Go, Rust, and JavaScript/TypeScript repositories using standard `go test -race ./...`, `cargo test`, and `node --test`. No custom testing framework is required.

## Contents

| Template | Purpose | Runs by default under |
| --- | --- | --- |
| [Go Walking Skeleton E2E](go/e2e/walking_skeleton_test.go) | Fast (`<2s`), zero-external-network external black-box (`package e2e_test`) HTTP E2E with edge-only `httptest.Server`, real middle/upper layers, and public-API-only ID acquisition | `go test -race ./...` |
| [Go Contract Test Convention](go/contracttest/contract.go) | Shared `Run<Iface>Contract` matrix (modeled on `testing/fstest`) for interfaces with 2+ implementations, including boundary tuples (`N=2`, `Cap+1`, `Max+1`, mid-flight `ctx` cancel) | `go test -race ./...` |
| [Rust Walking Skeleton E2E](rust/tests/e2e_walking_skeleton.rs) | Fast (`<2s`), zero-external-network black-box integration test with loopback edge fake and public-API-only ID acquisition | `cargo test` |
| [Rust Contract Test Convention](rust/tests/contracttest.rs) | Shared `run_iface_contract!` matrix for traits with 2+ implementations, covering feature toggles and boundary tuples | `cargo test` |
| [JS/TS Explicit-State Property Checker](js/property-checker.mjs) | Zero-dependency ESM library (`checkModel`, `formatReport`) for multi-step state machines, guards, invariants, boundary probes (`values:`), field pinning (`pinned:`), and Tarjan-SCC liveness | `node --test` |
| [Cross-Layer Milestone Audit](MILESTONE-AUDIT.md) | Gate checklist run once per layer integration or every 3-4 modules with 4 fixed probes | Manual / agent milestone review |

## Adoption

1. Copy the Walking Skeleton `e2e/` test into the repository before wiring the second layer. Keep it un-gated (no opt-in build tag or `#[ignore]`) so it runs by default on every `go test -race ./...` or `cargo test`.
2. Add a `contracttest` helper as soon as an interface or trait gains a second implementation (Provider, Backend, Store, Transport).
3. Run the [Cross-Layer Milestone Audit](MILESTONE-AUDIT.md) at every layer integration boundary and every 3-4 completed modules.
