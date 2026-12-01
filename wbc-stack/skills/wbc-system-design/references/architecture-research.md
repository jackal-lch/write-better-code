# Research guide for architecture decisions

Use this guide when a product requirement spans several areas or the catalog
shortlist appears too narrow. Start with one user journey. State the expected
outcome, the event that can prevent it, and what the existing design guarantees.
Select the areas whose decisions could change that outcome.

## How the references shaped the catalog

| Primary reference | What to take from it | How to apply it |
| --- | --- | --- |
| [SEI, Architecture Tradeoff Analysis Method](https://www.sei.cmu.edu/library/atam-method-for-architecture-evaluation/) | An architecture decision can improve one quality attribute while putting another at risk. | Compare the same scenario under each design. Ask the owner which consequence matters if that priority is unknown. The skill adapts this idea for one developer. It does not perform a formal ATAM evaluation. |
| [Kleppmann and Riccomini, Designing Data-Intensive Applications, second edition](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/ch01.html) | Chapters 1 and 2 distinguish workload, operating responsibility, system of record and quality requirements. | Establish the workload and data authority before proposing replication, a different engine or separate analytics. Use the target engine's documentation for its guarantees. |
| [Fowler, Patterns of Enterprise Application Architecture](https://martinfowler.com/eaaCatalog/) | Session state, domain logic and long-lived business transactions have distinct pattern families. | Compare session placement separately from identity verification. Compare transaction script, table module and domain model for the same changing rule. |
| [Hohpe and Woolf, Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/patterns/messaging/) | Channel, routing and receiver behavior are distinct decisions that can coexist. | Walk a message from commit to receipt and effect. A reliable dispatch path can still deliver a duplicate. Check the receiver separately. |
| [Google, The Site Reliability Workbook, Implementing SLOs](https://sre.google/workbook/implementing-slos/) | The observation point determines which user failures the indicator captures. | Define an eligible event and a good event. Compare what a server, synthetic journey or real client can observe. Leave targets open when the owner has supplied no target. |

These references guide the questions. Each candidate in the YAML catalog has
its own source and locator. Read that passage before applying the candidate.
Product reports can demonstrate one design in use. A platform guarantee needs
evidence from the platform and version the project actually uses.

The orchestrator article that prompted this catalog illustrates four recurring
questions. Open `capabilities` for tool discovery, `communication` for routing,
`recovery` for lost work and late results, and `handoff` for conversation state.
Each now has technical references alongside the author's account. For example,
Erlang documents a receiver's message queue. Persistence across a process
restart is a separate property that the host must implement and verify.

## Find the right area

| Area | First observation to obtain | Reference to start with |
| --- | --- | --- |
| Delivery | Which part has an independent owner, release or operating constraint? | DDIA, chapter 1, cloud and self-hosting |
| Structure | Where does one business rule or external contract change? | Fowler, domain logic and data-source patterns |
| Communication | Who receives each message, how promptly and in which direction? | Enterprise Integration Patterns, channels and endpoints |
| Workflows | Which transition must survive a crash, duplicate or superseded worker? | Enterprise Integration Patterns, routing and idempotent receiver |
| Data | Which record is authoritative and which query or write dominates? | DDIA, data models and storage |
| Consistency | What concurrent history would violate a user promise? | [PostgreSQL, transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) |
| Resilience | What loss, delay or outage can the user tolerate and how will it be measured? | Google SRE, Implementing SLOs |
| Trust | Which identity, action, resource and context determine access? | [NIST, Guide to Attribute Based Access Control](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) |
| Clients | What must a person be able to do on the supported client or assistive device? | [W3C, ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/) |
| Pipelines | What counts as a correct result when input arrives late or changes? | [Apache Beam, programming model](https://beam.apache.org/documentation/basics/) |
| AI | Which steps, data and actions must remain under application control? | [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| Real time | Which deadline or device constraint determines success on target hardware? | [PortAudio, API overview](https://portaudio.com/docs/v19-doxydocs/api_overview.html) |
| Tooling | Which editor, build or execution boundary must be portable? | [Language Server Protocol, overview](https://microsoft.github.io/language-server-protocol/overviews/lsp/overview/) |
| Verification | What observation would distinguish an acceptable result from a failure? | SEI, ATAM scenarios and risks |
| Lifecycle | Who still depends on an old version, and how can a failed change be reversed? | [Google SRE, Canarying Releases](https://sre.google/workbook/canarying-releases/) |

## Example of a comparison

A solo developer already operates PostgreSQL. Losing a submitted job is
unacceptable. After a timeout, a superseded worker must be unable to publish
its result. Two designs can meet those requirements.

| Design | How it handles the two failures | Cost and boundary |
| --- | --- | --- |
| Job table and attempt check | Insert the job with the business change in one database transaction. Workers claim rows. Publish the result with an atomic check of the current attempt ID. | Workers poll the database. An abandoned claim needs reassignment. Every result writer must enforce the check. |
| Outbox and attempt check | Commit dispatch intent with the change. A relay delivers it to a broker. Use the same atomic check when accepting the result. | Operate a relay and a broker. Handle duplicate messages. The worker must also protect any external side effect. |

With one database, no broker and modest load, recommend the job table if its
claim and recovery traffic fits the database budget. An existing broker, multiple
independent consumers or measured database contention could change the choice.
That recommendation is an inference from the stated project conditions.
Verify the transaction configuration and the receiver's actual write path.
[PostgreSQL locking clause](https://www.postgresql.org/docs/current/sql-select.html) ·
[Rails guide, transactional integrity on jobs](https://guides.rubyonrails.org/active_job_basics.html#transactional-integrity-on-jobs) ·
[Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html)

For this example the option names might be `table-with-check` and
`broker-with-check`. Their `uses` lists would be
`[database-work-queue, attempt-id]` and `[outbox, attempt-id]`.
Acceptance refers to the selected plan name. Both plans can reuse the same
tactic. Selecting a single tactic still requires explaining why it suffices.
