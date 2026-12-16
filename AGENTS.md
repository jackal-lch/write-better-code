# Agent instructions

- Write repository content and progress updates in English. Use short, active
  sentences, simple words, and consistent terms. Use Traditional Chinese for final
  replies unless the user requests another language.
- Use only three active product references: [PRD](docs/PRD.md) for requirements,
  [architecture](docs/ARCHITECTURE.md) for technical contracts, and
  [development plan](docs/DEVELOPMENT-PLAN.md) for delivery order and current status.
  Read their relevant sections before changing code or behavior.
- [Archived records](docs/archive/README.md) are historical evidence, not current
  instructions. Do not load them by default for coding or treat their proposals,
  status statements, or next steps as additional requirements.
- Update the owning current document when requirements, technical contracts, or
  implementation status change. Record milestone completion from actual evidence.
  Keep the three documents consistent. Do not add competing current plans.
- Help the user's existing coding agent. The agent owns implementation, priorities,
  and repair. WBC must not become a launcher or workflow manager.
- Stay within the PRD scope. Tie each change or experiment to a declared requirement
  and a concrete gap. Prefer existing tools and mechanisms over new subsystems.
- Use WBC System Design (`wbc-stack/skills/wbc-system-design/SKILL.md`) when
  drafting, revising, or reviewing product and architecture documents. Check
  each design choice through the document gate, including delegated choices.
  Give a recommendation and reason whenever asking the user to decide.
  Require the final gate before reporting all choices settled. During implementation, follow the
  accepted design and reopen choices whose assumptions change.
- Reference projects and experiments do not authorize new product responsibilities.
  Do not add mandatory TDD, general write interception, reviewer swarms, application
  QA infrastructure, or merge/release automation as inferred requirements.
- Preserve the complete language baselines, explicit scoped exceptions, language
  semantics, evidence freshness, and agent ownership of repair. Unknown, failed,
  stale, missing, or unsupported evidence is not a pass.
- Keep tool execution, semantic judgment, model receipt, usage completeness, and
  full policy acceptance distinct. Use the architecture's single exit-code table.
- Keep design, implemented behavior, and qualified product support distinct.
  Do not inherit another product's measured claims without WBC evidence.
- Run relevant regressions and real language checks for provider/runtime changes.
  Distinguish protocol tests, semantic calibration, and native host trials.
- After documentation changes, run the link and anchor check listed in the
  [contributor setup instructions](CONTRIBUTING.md#setup). Preserve historical
  results; archives need only link repairs or clearly labeled factual corrections.
- Keep generated trial projects, model outputs, and trial evidence outside product
  trees. Keep durable regression definitions in the repository.

- `wbc-stack/` is a separately installed companion collection, not WBC runtime.
  Keep its source in this repository, exclude it from WBC distributions, and do
  not make WBC installation or operation depend on it. Its catalog is usage
  documentation, not an additional WBC product plan.
