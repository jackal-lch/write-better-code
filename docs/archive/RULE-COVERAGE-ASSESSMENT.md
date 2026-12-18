# Historical 51-rule coverage assessment tables

Archived verbatim from [ARCHITECTURE.md](../ARCHITECTURE.md#rule-coverage-assessment) (2026-11-16 candidate mechanism inventory). Authoritative rule definitions live in `wbc/providers/{go,rust}/baseline.json`.

### Reading the coverage tables

Each current-evidence cell describes a possible contribution from shipped checks,
not a full-rule pass. "None dedicated" means no built-in command specifically
checks that duty. Incidental compiler findings or project tests may still help.
Candidate cells name the next suitable mechanism, not qualified WBC support.
Every remaining duty still needs evidence or a valid scoped exception. Review
cannot replace missing runtime, scan, build, or measurement evidence.

Each final cell gives a violation case followed by an allowed case. These are
calibration specifications. Selected cases now have the controls recorded in the
development plan; the full table is not an executed suite. Each checker must state
which subduty it tests. For semantic cases, they test the review assessment rather
than require a linter to infer project intent. Do not report success for an entire
row because one sample passes.

### Rust coverage

| Rule | Current deterministic evidence | Candidate mechanism | Remaining duty | Violation / allowed case |
| --- | --- | --- | --- | --- |
| `ARC-01` | None dedicated. | Review state owners and representative call paths. | Clear responsibilities and invariant ownership. | Two components mutate one invariant without a contract / one small module owns it clearly. |
| `ARC-02` | Cargo metadata records dependencies; no boundary policy check. | Check an explicit dependency allowlist with existing metadata tooling; custom analysis only for an uncovered boundary. | Runtime data flow and justified boundary changes. | Core imports a forbidden adapter / core uses an allowed port. |
| `ARC-03` | None dedicated. | Review actual callers and change needs. | Whether abstraction serves a real use. | Unused interface hierarchy / one implementation behind a justified test boundary. |
| `TYPE-01` | Compiler checks Rust types; tests run existing cases. | Project tests for construction, mutation, and decoding paths. | Domain invariants and meaningful type distinctions. | Deserialization bypasses validation / all entry paths enforce the declared range. |
| `TYPE-02` | Clippy checks its effective lint set; tests may cover bounds. | Select existing conversion lints such as `cast_possible_truncation`; test declared boundaries. | Units, deliberate rounding, and failure semantics. | Unchecked narrowing loses required data / explicit checked conversion or specified wrapping. |
| `OWN-01` | Borrow checking and some Clippy diagnostics. | Select relevant existing ownership lints; inspect retention and measure claimed hot paths. | Whether copies, lifetimes, and shared ownership fit actual use. | Leaking storage to evade a lifetime / justified owned storage or shared ownership. |
| `API-01` | Formatter, compiler naming checks, and some Clippy conventions. | Configure existing naming and conversion checks where they match policy. | Names agree with units, effects, and caller expectations. | Read-like name hides a write / short but clear local name. |
| `API-02` | Compiler checks compiled callers. | Existing API-diff tooling and consumer or protocol tests. | Behavioral compatibility, visibility, and trait semantics. | Signature stays stable but wire behavior breaks / authorized versioned migration. |
| `ERR-01` | Some compiler and Clippy findings; existing failure tests. | Scoped existing panic-use lints as candidates; test external-input failures. | Panic reachability and justified invariants. | Malformed request reaches `unwrap` / test uses `unwrap` on its premise. |
| `ERR-02` | Some unused-result warnings; existing tests. | Existing result-use checks and error-classification tests. | Useful causes, retry distinctions, and logging boundary. | Error becomes a success-shaped default / documented harmless cleanup failure is ignored. |
| `ASYNC-01` | Compiler and applicable Clippy lock diagnostics. | Existing lock-across-await lints; targeted executor and contention tests. | Blocking duration, lock scope, and workload impact. | Blocking guard spans `await` / brief guard is released before `await`. |
| `ASYNC-02` | Some unused-result warnings; existing lifecycle tests if present. | Project lifecycle and overload tests; inspect task ownership. | Observe, stop, and await tasks; justify resource bounds. | Request input starts unbounded retained work / bounded workers have an explicit owner. |
| `ASYNC-03` | Existing tests only; no dedicated retry check. | Controlled cancellation, retry, and partial-effect tests. | Idempotency, remote effects, and shutdown completion. | Timeout is treated as proof a remote write stopped / operation has tested recovery. |
| `SAFE-01` | Compiler and effective safety-related Clippy lints. | Existing safety-documentation lints; Miri or other suitable project checks. | Preconditions and soundness across callers and foreign code. | Unsafe pointer use lacks a valid lifetime / justified FFI has documented and tested preconditions. |
| `SEC-01` | No dedicated security scan; existing tests may help. | Existing security analyzers and project authorization or redaction tests. | Threat model, trust boundaries, and sensitive data flow. | Authorized type exposes another user's record / access checks enforce the real ownership contract. |
| `DEP-01` | Cargo metadata, selected build/test scope, and lock/offline handling. | Declared MSRV and feature/target checks; existing dependency policy tools. | Dependency need, license policy, and full supported matrix. | Default build is claimed as all-feature evidence / the declared single target is checked. |
| `OBS-01` | Compiler checks formatting arguments; no logging-policy check. | Existing logging checks and output/redaction tests. | Useful context, duplication, and work-state visibility. | Multiple layers log the same failure / CLI uses `println` for its documented output. |
| `TEST-01` | Cargo executes existing tests. | Review independent oracles; targeted fault or mutation controls when useful. | Expected results come from a valid basis and detect meaningful defects. | Test copies the production algorithm / expected value comes from the protocol. |
| `TEST-02` | Cargo executes the selected test scope. | Project isolation and real-boundary checks; diagnose repeat failures where relevant. | Controlled time and state, representative boundaries, and valid evidence. | Shared global state makes tests order-dependent / isolated fixtures use controlled coordination. |
| `DOC-01` | Cargo test can run eligible doctests; no WBC-enabled presence lint. | Enable existing `missing_docs` for explicit API scope; select applicable documentation lints. | Documentation truth, invariants, examples, and design reasons. | Public contract is absent or contradicts behavior / private trivial helper needs no narration. |
| `PERF-01` | Some Clippy performance diagnostics; no benchmark command. | Project benchmarks for claims; source bounds and boundary tests for small work. | Representative workloads and justified complexity. | Optimization claim has no measurement / small bounded helper has inspectable bounds. |

### Go coverage

| Rule | Current deterministic evidence | Candidate mechanism | Remaining duty | Violation / allowed case |
| --- | --- | --- | --- | --- |
| `ARC-01` | None dedicated. | Review package responsibilities and state ownership. | Clear invariant owners and testable decisions. | Hidden global state crosses unrelated packages / small program has one clear owner. |
| `ARC-02` | Go enforces language import rules; no declared-boundary check. | Existing configurable import checks; custom analyzer only for an uncovered explicit policy. | Data flow and justified visibility changes. | Core imports a forbidden adapter / import follows the declared dependency policy. |
| `ARC-03` | None dedicated. | Review actual interface consumers and shared algorithms. | Abstractions serve a real caller. | Speculative interface per struct / small consumer interface isolates a real boundary. |
| `TYPE-01` | Compiler and existing tests. | Tests for zero values, constructors, mutation, and decoding. | Domain invariants across all entry paths. | Exported-field mutation bypasses validation / zero value is valid by contract. |
| `TYPE-02` | Vet detects selected conversion mistakes. | Existing conversion analyzers and explicit range tests. | Intentional overflow, units, rune semantics, and parse failure. | Narrowing silently loses required bits / declared wrapping has boundary tests. |
| `OWN-01` | No dedicated alias or retention check; race tests may expose some misuse. | Project aliasing and pool-lifetime tests; memory profiles for retention claims. | Mutation rights and retained-storage lifetime. | Returned pooled buffer changes under a caller / shared immutable slice has an explicit contract. |
| `API-01` | Formatter and selected vet signature checks. | Existing naming/style analyzers with scoped configuration. | Names match behavior and keep callers readable. | Name hides side effects / short local identifier is clear in context. |
| `API-02` | Compiler checks selected callers. | Existing API-diff tools and consumer/protocol tests. | Error, nil, wire, and embedded-method compatibility. | Stable signature changes nil semantics / explicit migration permits the change. |
| `ERR-01` | Vet checks selected defects; existing failure tests. | Existing typed-nil analysis and malformed-input tests. | Panic reachability and truthful failure results. | Success returns a typed nil inside a non-nil error interface / invariant panic has a valid basis. |
| `ERR-02` | Vet checks some `errors.As` misuse. | Existing unchecked-error analysis; error-chain tests. | Useful wrapping, error identity, and harmless exceptions. | Required write error is discarded / harmless best-effort cleanup is documented. |
| `CONC-01` | Vet includes lock-copy checks; full checks run race tests. | Keep those checks; add project invariant and contention tests when required. | Lock order, happens-before relations, and multi-field invariants. | Used mutex is copied / shared state uses a valid lock discipline. |
| `CONC-02` | Existing tests and race tests; no task-owner proof. | Project lifecycle and overload tests. | Goroutine ownership, channel closure, and resource limits. | Consumer exit leaves a producer blocked / cancellation releases and joins owned work. |
| `CONC-03` | Existing tests; no dedicated retry or remote-effect check. | Coordinated cancellation, duplicate-delivery, and shutdown tests. | Retry classification, idempotency, and durable effects. | Retry duplicates a durable effect / tested idempotency handles partial success. |
| `SAFE-01` | Vet checks selected unsafe/cgo mistakes; selected code compiles. | Applicable checkptr, cgo, sanitizer, or target tests. | Foreign lifetime, pinning, allocation release, and all preconditions. | Foreign code retains an invalid Go pointer / supported lifetime contract is enforced. |
| `SEC-01` | No dedicated security analyzer; existing tests may help. | Existing security checks and malicious-input or denied-access tests. | Authorization, path/URL scope, TLS intent, and secrets. | Input escapes an allowed resource root / legitimate access remains inside its boundary. |
| `DEP-01` | Module and tool identities, readonly resolution, selected builds/tests. | Declared version/matrix checks and existing dependency policy tools. | Dependency need, licenses, vulnerabilities, and all supported inputs. | Host-only pass is claimed as all-target evidence / explicit single-target policy is checked. |
| `OBS-01` | Vet checks selected formatting and logging-call mistakes. | Existing logging analysis and output/redaction tests. | Useful context, bounded cardinality, and duplicate logs. | Sensitive token enters a log field / simple CLI writes appropriate diagnostics to stderr. |
| `TEST-01` | Go executes existing tests; vet checks some test API mistakes. | Review oracles; selected fault or mutation checks when useful. | Tests detect relevant defects against independent expectations. | Assertion merely repeats mock setup / protocol-derived result fails under a relevant fault. |
| `TEST-02` | Ordinary and race tests run in selected scope. | Project isolation, coordination, and real-boundary checks. | Representative I/O, controlled state/time, and failure diagnosis. | Parallel tests alter shared environment / isolated tests coordinate without arbitrary sleeps. |
| `DOC-01` | Go test runs eligible executable examples; no dedicated presence check. | Existing exported-documentation/style checks for declared scope. | Accurate zero-value, error, ownership, and concurrency contracts. | Comment promises concurrency safety the code lacks / private trivial helper has no comment. |
| `PERF-01` | Existing tests; no benchmark/profile command. | Project benchmarks/profiles for claims; static bounds for small work. | Representative evidence and justified caching or pooling. | Cache is claimed faster without measurements / bounded helper needs no benchmark claim. |
| `FMT-01` | Gofmt and vet directly cover the base mechanical duties. | Keep these; select and pin extra analyzers only when policy needs them. | Required extra analyzer scope and reasons for suppressions. | Owned source is not gofmt-clean / optional style preference is validly omitted. |
| `CTX-01` | Vet checks lost cancel functions. | Existing context analyzers and cancellation-path tests. | Context ancestry, detached-work reasons, and request lifetime. | Returned cancel function is lost / deliberate background task has its own bounded owner. |
| `RES-01` | Vet checks selected defer and HTTP-response mistakes. | Existing resource analyzers and injected partial-I/O tests. | Every release path, important close errors, and accumulation. | Early return leaks an acquired body / cleanup preserves the required error contract. |
| `DATA-01` | Vet checks selected struct tags; existing codec tests. | Existing decoding checks and project protocol boundary tests. | Null/absent/zero semantics, precision, validation, and secrets. | Single-document decoder accepts forbidden trailing data / forward-compatible reader accepts allowed fields. |
| `DB-01` | Existing tests only; no dedicated transaction check. | Project database tests and existing query/security analysis. | Transaction scope, commit failure, isolation, and pool sizing. | Transaction path writes through the outside connection / rollback and commit failures are handled. |
| `NET-01` | Vet checks selected HTTP misuse; existing network tests. | Existing HTTP analyzers and slow-peer/body-limit tests. | Appropriate timeouts, streaming exceptions, and complete shutdown. | Untrusted body has no required bound / streaming uses suitable per-operation limits. |
| `FUZZ-01` | Go test can execute seeds; no timed fuzz campaign is built in. | Run a declared project fuzz command with explicit time and scope. | Useful properties, adequate corpus, and proportional need. | Seed-only run is claimed as a campaign / bounded helper has exhaustive cases. |
| `VULN-01` | No built-in vulnerability scan. | Project `govulncheck` or approved workflow with database freshness evidence. | Reachability, remediation, and permitted offline policy. | Missing scanner is called clean / current scan and justified remediation are retained. |
| `BUILD-01` | Selected tags/host inputs are recorded; unsupported layouts are rejected. | Explicit matrix and generation checks from project policy. | All supported configurations and reproducible generated inputs. | One host pass is claimed as cross-platform proof / declared target and generation inputs are verified. |

### Tool selection and custom-rule boundary

Use this order for each mechanical subduty:

1. Configure a suitable existing compiler, formatter, or lint check.
2. Reuse a suitable existing analyzer, test, scanner, or project command.
3. Add a small custom analyzer only when an explicit, stable predicate remains
   uncovered. Record its scope, legitimate exceptions, and toolchain support.
4. Use semantic review for the remaining contextual judgment. Require actual
   external evidence when the rule calls for tests, scans, or measurements.

Do not enable every optional lint group as a substitute for this assessment.
Do not turn justified uses of `unwrap`, `clone`, shared ownership, interfaces,
or detached work into blanket violations. A pattern detector can identify a
review candidate without proving a baseline violation. A missing document is a
mechanical fact; an incorrect contract requires comparison with actual behavior.

No custom analyzer is selected by this assessment. Explicit dependency boundaries
are a possible candidate only if existing configurable tools cannot express the
project's policy. Go offers the existing `go/analysis` interface. Adding a Rust
lint requires real analyzer logic and tests; baseline JSON is not a Clippy plugin.
Keep any selected checker callable outside WBC. Use the existing provider or
project-check path rather than add a second analysis engine to the core.

For each selected check, record the tool version, lint ID or command, effective
configuration, source/build scope, evidence limits, and residual semantic duty.
Do not weaken baseline acceptance to make this mapping easier. The
[development plan](MAINTENANCE-HISTORY.md#lint-evidence-improvement) owns delivery order.
