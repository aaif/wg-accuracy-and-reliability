# Q-PRD-01 · How do I keep a long-running agent run going when the process running it crashes, restarts or is moved?

**Stage:** Production · **Status:** partly · **Use cases:** long-running incident, approval and remediation workflows · **Patterns (§4):** Long-Running Recoverable Workflow · **Requirements (§5):** state continuity; concurrency and retry safety; safe retry, resume, rollback or compensation
**Evaluation dimensions (§7):** Recoverability, operational fault robustness, repeated-run success rate · **Pairs with:** Q-PRD-02 (side-effect safety), Q-PRD-03 (failure detection & evidence integrity) · **Author:** Jordan Augé · **Declared interest:** vendor-neutral; candidate gaps for WG discussion, not adopted standards.

## 1. Why durable execution matters across the lifecycle
Teams running agents beyond short interactive chats encounter the same three operational failures:
- A long benchmark, coding task, or research run crashes near the end and forces every earlier model call to be paid for again.
- A tool call times out, the agent retries, and the system creates two tickets, sends two emails, or issues two payments.
- A deployment keeps idle worker processes running overnight solely to wait for a human to approve a step.

This family of problems is addressed by **durable execution**. Consider a concrete **refund agent**. It reads a customer request, asks a model what to do, looks up the order, asks a human to approve a refund above a threshold (the human may reply two days later), issues the refund through a payment API, emails the customer, and writes the final response.

The process driving the agent (the **worker**) can terminate at any moment: an unhandled exception, host suspension, a lost node, a rolling deployment, an autoscaler scale-down, or a network timeout. Cloud orchestrators such as Kubernetes automatically start a replacement process, but that new process starts with empty memory. Restarting the run from the beginning turns four ordinary interruptions into costly incidents:
- **Crash halfway through a multi-step run (after an earlier model call already finished):** earlier model calls are paid for again.
- **Crash while waiting two days for human approval:** the run is lost and the human is asked a second time.
- **Crash after the payment system moved the money, before the agent received the reply:** restarting pays the customer twice.
- **Crash between the refund and the email:** nothing records that the refund succeeded, so it is either repeated or the customer is never notified.

**What durable execution is.** Durable execution records a run's progress at every point where it interacts with the outside world — a model, a tool, another agent, a human, a user input, or a timer. When a worker stops, a new worker reads the record, skips every step that already finished, and continues from the first unrecorded step. Without it, an interrupted run can take a different path, repeat a real-world action, or vanish silently while still producing a plausible final message. Recovery is therefore both a **reliability** property (returning to a valid execution state) and an **accuracy** property (ensuring the real-world outcome remains correct). *(For readers unfamiliar with the underlying mechanics — at-least-once replay, idempotency keys, or checkpoints versus journals — §1–§2 of the accompanying [Durable Execution Playbook](../studies/G1-durable-execution-guide/durable-execution-guide.md) explains them before returning here.)*

**Why agents differ from ordinary workflows.** Workflow engines have solved crash recovery for deterministic business processes for years, but four characteristics change with agents:
1. **Model calls are not repeatable:** asking the same model twice can produce a different answer, so recovery must serve the *recorded* answer rather than calling the model again.
2. **In-flight tool calls have an unknown outcome:** if a worker dies after calling a payment API but before hearing back, re-running blindly can double-pay — and a restored model may even reword the request, defeating duplicate checks computed from request text [14].
3. **Working state is large and grows:** conversations grow at every turn, quickly hitting engine history limits if copied whole at every step.
4. **Long waits involve humans and other agents:** approvals and peer replies arrive hours or days later, often on a different worker, and can be delivered more than once.

**Position across the application lifecycle.** Although durable execution is most visible in production, the same step record brings value at every stage of the D2 lifecycle:
- **Development and integration:** developers can replay a failed run offline step by step, answering every model and tool call from the record without spending tokens or touching live APIs.
- **Pre-production validation:** teams can inject crashes and network faults into a reference run and verify that no real-world action was duplicated or lost.
- **Deployment and operations:** long runs survive rolling updates, spot-instance preemption, and crashes, while runs waiting for humans hold no worker process so compute can scale down between events.
- **Recovery and improvement:** interrupted steps with uncertain outcomes are surfaced explicitly for reconciliation rather than guessed, and recorded production failures can be turned into permanent regression tests.

## 2. Core ingredients and practical deployment concerns
Durable execution can sound complex because it touches storage, distributed systems, and cloud platforms. In practice, the core mechanism rests on four straightforward ingredients:
1. **A durable step record:** write what each external call returned to persistent storage *before* the agent uses the result.
2. **Safe handling of side effects:** classify every tool by whether repeating it is safe (read-only or idempotent), safe with an **idempotency key** (a unique request identifier that lets the receiver ignore repeats), or **unsafe** (cannot be repeated blindly; stop and check or ask a human on recovery).
3. **Separating run state from the worker process:** keep the run's history and waiting timers outside process memory so another worker can pick up where the first stopped.
4. **Coordinated shutdown and ownership:** give active steps time to finish during planned restarts, and ensure only one worker drives a given run at a time.

**Layering by deployment topology: from a local process to multi-replica Kubernetes.** Durability does not require a cluster or a distributed workflow server; match the persistence and control layers to the failure domain:
- **Local process or workstation runtime (CLI agents, offline benchmarks):** failures are process signals (`SIGINT`/`SIGKILL`), host suspension, network drops, or provider rate limits. A local SQLite WAL table or append-only step journal paired with idempotency keys on side-effecting tools is sufficient — no workflow engine is required.
- **Single host or virtual machine:** failures are process crashes, out-of-memory kills, and software deployments. A relational database backing the step journal or checkpointer with clean `SIGTERM` handling covers most runs; a lightweight engine becomes useful when runs suspend for hours waiting on webhooks or human replies.
- **Multi-replica Kubernetes cluster:** failures include rolling updates, node drains, spot evictions, and autoscaler scale-in across concurrent replicas. Here, a durable engine is required to enforce single-writer ownership per run, hold durable timers, and wake parked runs on any available pod.

**Practical answers to three common objections.**
- *"My tools will never support idempotency keys."* You can still make the rest of the run durable (preserving model calls, read-only lookups, and human approvals). For any tool whose receiver cannot ignore repeats or be queried for status, mark that tool **unsafe**: if a crash interrupts it, recovery stops and escalates to a human (or reports the uncertain outcome) instead of retrying blindly.
- *"I use a custom harness, or a closed-source harness like Claude Code."* Even without modifying a harness's internals, wrapping each conversation turn as a durable unit preserves finished turns and human waits across crashes. Going deeper — protecting individual tool calls inside a turn without rewriting the harness for every engine — requires either lifecycle hooks or a small, standard boundary interface (an open gap examined in §5).
- *"How does this interact with features I already have?"* Durable execution complements, rather than replaces, adjacent mechanisms. **Response caching** saves token spend on identical prompts but tracks neither run position nor side effects (it cannot prevent a double refund). **Checkpointing** saves a state snapshot for fast restore but cannot tell whether a payment call in flight succeeded. **Retries** recover from transient network errors inside a step, not from a dead worker, and compound dangerously when enabled at multiple layers at once. **Autoscaling** controls compute cost, but without coordination with durable control it can terminate replicas mid-step. Finally, stateless, low-latency read-only interactions can omit durability altogether because restarting from scratch is cheaper than persisting every step.

## 3. What exists today — and what remains unknown
Building on those ingredients, a substantial part of the machinery already exists in mature open-source projects, alongside lighter framework mechanisms.

**Workflow engines (CNCF and wider open source).** Within the CNCF ecosystem, there are only two graduated workflow engines, and they serve different workloads. **Argo Workflows** runs container-based directed acyclic graphs (DAGs) and recovers by re-running failed container steps, making it well suited to batch and ML pipelines rather than fine-grained conversational loops [4]. **Dapr Workflow** replays fine-grained code activities against a history in a pluggable state store and provides durable timers, external events, and child workflows, making it a closer structural fit for interactive agents [3]. Outside CNCF, open-source engines such as **Temporal**, **Restate**, and **DBOS** offer the same family of replay or step-checkpoint guarantees, with distinct strengths including external storage for large payloads (Temporal), replicated log storage (Restate), and lightweight Postgres-native step checkpoints without a separate server (DBOS) [1][4]. All five engines run an interrupted step *at least once*, meaning side-effecting tools still require application-level safeguards.

**Agent frameworks and harnesses (varying degrees of persistence).** Current agent frameworks sit at very different points on the durability spectrum:
- **Turn-level wrapping:** a published AAIF demonstration wraps an unmodified **Goose** agent on Dapr so each conversation turn runs as one durable activity — finished turns survive crashes, while side effects inside an interrupted turn rely on application safeguards [10].
- **Snapshot and revert:** **kagent** restores the last durable snapshot after a failure without replaying the input or automatically retrying the interrupted turn (unless an opt-in recovery setting is enabled) [15].
- **Node-level checkpointing:** **LangGraph** persists graph state between nodes via checkpointers (`SqliteSaver`, `PostgresSaver`); after an interruption, execution resumes from the *beginning of the interrupted node*, re-running any model and tool calls inside that node [5].
- **Activity-per-call integration:** **Dapr Agents** executes model calls as Dapr workflow activities [16], and **Pydantic AI** provides integrations with multiple workflow engines [17], giving step-level persistence at the cost of coupling the agent loop to an engine SDK.

**Platform, protocols, and observability.** **Kubernetes** replaces failed pods, warns workers before planned stops, and limits voluntary disruptions, but knows nothing about agent runs [8][9]. Agent protocols (**MCP** and **A2A**) allow passing optional identifiers, yet neither requires a receiver to treat a repeated request as the same request; an idempotency key remains a hint rather than a protocol guarantee [6][7]. Standard telemetry (**OpenTelemetry** GenAI semantic conventions and engine metrics) carries no standard run identifier, step position, retry attempt, or resume attributes linking cluster events to agent traces [11][12].

**What remains unknown.** Public engineering literature and empirical benchmarks on how production teams run durable agents are still sparse. Many experienced teams likely operate internal solutions that have not been published. Conversely, no public benchmark evaluates run survival on production workflow engines, and the one published study testing agent frameworks against a formal resume contract reports violations while omitting durable-execution engines and unknown-outcome states [13]. A concise tabular synthesis of the ecosystem sits in **Appendix A**.

## 4. Evaluating durability: separation of concerns and six dimensions
To analyse what is missing objectively, it helps to separate the four logical layers involved in a durable run: the **platform/runtime** (which manages worker processes and holds no run history), **durable control** (an engine that ensures only one worker owns a run at a time and wakes parked runs on timers or human replies), the **agent harness** (which runs the loop, records external steps before using results, and restores working state), and the **durable store** (which persists the step record, checkpoints, and payloads).

![High-level separation of concerns in durable agent execution](../studies/figures/durable-layers-overview.png)

With those roles separated, a system is never simply "durable" or "not durable". Instead, any system — whether a local script, a framework, or a Kubernetes deployment — can be evaluated by asking **six independent questions**. The questions themselves are not ordered against one another (a team can improve side-effect safety without changing how it handles node drains), whereas within each question there is a clear progression from higher risk or cost to lower risk or cost:

1. **What work is lost when a worker crashes? (Recorded depth)**
   There is a natural progression in how finely progress is saved. At the lowest level, **nothing** is recorded and a crash loses the entire run. Recording at the **turn** level preserves finished conversation turns and human approvals, losing at most the current turn. Recording at the **step** level preserves every individual model and tool call, losing at most the single call in flight.

2. **Can a real-world action happen twice or be silently lost? (Effect safety)**
   Here too, protection progresses in stages. When effects are **unprotected**, retrying an interrupted payment step can pay the customer twice. When effects are **keyed**, the caller sends a unique key derived from the step's position so a receiver that honours keys ignores repeats. At the strongest stage (**known**), a cut-off call whose reply never arrived is explicitly marked *outcome unknown* and resolved by a rule declared per tool (retry with the same key, query the receiver by key, or stop and ask a human) rather than retried silently.

3. **Does recovery still hold when the platform moves workers? (Platform conditions)**
   A system that survives a crash on a quiet machine (**calm** conditions) may still fail on a live cluster. Supporting **planned** platform moves means handling node drains, rolling updates, and autoscaler scale-in cleanly within shutdown grace periods. Supporting **unplanned** conditions means surviving sudden node loss, forced evictions, and network splits without two workers simultaneously executing the same step.

4. **Does durability cover one agent or a collaborating team? (Scope)**
   Protecting a **single agent** run is the baseline. Protecting a **multi-agent system (MAS)** requires restoring a group of agents consistently together with messages in flight between them, ensuring handoffs are neither lost nor processed twice and team-wide budgets survive restarts.

5. **Does waiting for a human or peer cost compute? (Waiting efficiency)**
   A run waiting two days for approval can **hold an idle worker process** (expensive at scale), **hold no worker** by parking its state in a store until an event arrives, or **scale to zero** by waking and starting a worker only when an approval or timer fires.

6. **How do you know these claims are true? (Evidence)**
   Claims progress from **untested** (relying solely on product documentation), to **tested** (verified locally by killing workers and counting real outcomes in an effects ledger), to **comparable** (evaluated against shared conformance scenarios and captured production regressions), and finally to **proven** (key recovery invariants checked on a formal model held to the implementation by tests).

Teams can use these six questions as a quick self-check on their own agent: any question left at an early stage identifies an explicit operational risk. Using today's tools, a team can self-verify a **single-agent** profile (for example, step-level recording, keyed effects, planned drain handling, worker-free waits, tested against a local ledger). However, formal or multi-agent certification is not possible today because of the gaps below.

## 5. Key gaps, operational impact, and remediation paths
Comparing what exists today against the six evaluation questions exposes open gaps across four areas: **foundation**, **execution and safety**, **efficiency**, and **verification and observability**. Each gap below states what is missing in plain English, gives a concrete example, explains the operational impact and benefit of solving it, and identifies the remediation needed (best-practice sharing, open experimentation tooling, interoperability contracts, protocol extensions to **MCP** and **A2A**, or conformance standards). A compact summary and working-group routing table sits in **Appendix B**.

### Foundation gaps

- **G1 · Ecosystem guidance, overlap clarity, and documented production practices *(Priority: High)***
  - *What is missing:* Teams lack vendor-neutral guidance on when durable execution is worth its cost, how to reuse existing CNCF and open-source engines, how durability differs from caching, checkpointing, retries, and Kubernetes restarts, and what production patterns work in practice.
  - *Concrete example:* A team turns on an LLM response cache and Kubernetes pod restarts for its refund agent, assuming the run is durable. When a pod dies after paying a refund, the cache serves the old model text, the human is asked again, and the customer is refunded twice.
  - *Impact & benefit:* Closing this gap delivers immediate value with zero new software, preventing avoidable double charges and wasted token spend.
  - *Remediation needed:* Best-practice sharing, worked CNCF engine examples, and empirical practitioner case studies.

- **G2 · Common harness and framework interface — the N×M integration problem *(Priority: High)***
  - *What is missing:* There is no small, language-neutral boundary interface between agent harnesses/frameworks and durable engines. Today, every framework must build custom adapters for every engine (and engines maintain separate SDKs per language), while closed-source harnesses cannot be wrapped deeply from outside.
  - *Concrete example:* Moving an agent from a local SQLite journal to Dapr Workflow or Temporal forces rewriting the agent loop. Worse, stacking a framework retry SDK, a guardrail hook, and an engine SDK causes them to collide — multiplying retries or breaking replay.
  - *Impact & benefit:* One thin harness-side contract lets frameworks and closed-source harnesses integrate once and run cleanly on any compliant backend, eliminating N×M maintenance and vendor lock-in.
  - *Remediation needed:* Interoperability contract and reference adapters (D3).

- **G3 · Portable storage format, payload deduplication, and cross-function reuse *(Priority: High — decoupled from G2; solve after G2)***
  - *What is missing:* Engine histories use internal, non-portable formats with tight payload limits. Large prompts and conversations are stored redundantly across engine histories, harness checkpoints, response caches, and traces, and one recorded journal cannot be reused across crash recovery, caching, scale-to-zero parking, offline replay, and regression testing.
  - *Concrete example:* On a 100-turn run, saving full conversation snapshots at every step grows storage quadratically, stores the same model answer three or four times, and prevents exporting a failed production run to replay on a developer's laptop.
  - *Impact & benefit:* Storing immutable payloads once by content hash and referencing them from one portable journal cuts storage amplification, removes engine lock-in, and unifies recovery, caching, debugging, and testing on one data layer.
  - *Remediation needed:* Open data model and portable storage contracts (D3).

- **G4 · Agent-aware versioning for in-flight runs *(Priority: Medium)***
  - *What is missing:* Workflow engines version *code shape*, not a changed model version, revised system prompt, or updated tool schema deployed while long-running agents are parked waiting for humans.
  - *Concrete example:* While a refund run waits two days for approval, the team ships a new prompt. When the approval arrives, replay feeds old recorded answers into new logic and diverges or fails mid-refund.
  - *Impact & benefit:* Pinning or safely migrating prompts, models, and tool schemas allows continuous delivery without breaking long-lived runs.
  - *Remediation needed:* Best-practice patterns and engine/harness versioning metadata (D3).

### Execution and safety gaps

- **G5 · Agreed meaning of "resume" across frameworks *(Priority: High)***
  - *What is missing:* Agent frameworks do not agree on what "resume" guarantees, and empirical testing finds widely used frameworks violating basic resume properties [13].
  - *Concrete example:* After the same crash, one framework restarts the entire graph node and pays the refund again; another restores conversation text but drops the pending human approval and asks the human twice. Both claim to support resume.
  - *Impact & benefit:* An agreed resume contract makes recovery predictable across tools before placing agents near financial or operational systems.
  - *Remediation needed:* Shared resume semantics and conformance properties (D3, D4).

- **G6 · In-flight step re-run and unknown outcome *(Priority: High)***
  - *What is missing:* Engines run interrupted steps *at least once* with no standard *outcome unknown* state. Meanwhile, idempotency keys computed from request text break if a restored model rewords the tool call [14].
  - *Concrete example:* A worker dies right after the bank transfers 180 EUR, before the reply reaches the agent. On restart, either the step blindly retries against a bank without key support (double refund), or the restored model rewords the call to "180 EUR plus 20 EUR goodwill credit", generating a new key and paying twice even against a keyed bank.
  - *Impact & benefit:* Position-derived keys plus an explicit *outcome unknown* state — settled by a per-tool rule (retry by key, query receiver, or escalate to a human) — turns ambiguous crashes into safe, auditable recovery.
  - *Remediation needed:* Per-tool effect classification and recovery policies (D3, D5).

- **G7 · Protocol-level idempotency and handle retrieval in agent protocols (MCP and A2A) *(Priority: High)***
  - *What is missing:* Neither **MCP** nor **A2A** requires receivers to honour an idempotency key or provides a guaranteed, uniform way to re-read the outcome of an interrupted long-running call [6][7].
  - *Concrete example:* An agent calls a payment tool over MCP or delegates a task to a peer agent over A2A, and the connection drops before the response arrives. Because the protocol does not guarantee deduplication on retry or universal status lookup by client key, safe recovery falls back to ad-hoc backend conventions.
  - *Impact & benefit:* Standardizing optional-to-required idempotency key semantics and status-lookup handles directly in AAIF protocols (MCP and A2A) protects every agent and tool speaking those protocols.
  - *Remediation needed:* Direct protocol contributions and liaison with **MCP** and **A2A** working groups.

- **G8 · Platform and scaling coordination on Kubernetes *(Priority: High)***
  - *What is missing:* Shutdown timeouts disagree across Kubernetes pods (30 s default), engine sidecars (e.g. 5 s default in Dapr), and slow tool calls; forced evictions bypass graceful stops; autoscalers remove replicas without knowing which hold in-flight work; retries across layers compound; and CNCF Kubernetes AI conformance has no resume or graceful-drain requirement [8][9][18].
  - *Concrete example:* A routine node drain sends `SIGTERM` while a payment call takes 40 seconds. The sidecar exits at 5 seconds or the pod is killed at 30 seconds, turning routine maintenance into an *outcome unknown* incident.
  - *Impact & benefit:* Nested shutdown budgets (`step finish ≤ engine drain < pod grace period`) and lease-aware draining make spot nodes, rolling updates, and autoscaling safe for live agent runs.
  - *Remediation needed:* Reference deployment patterns (D3) and liaison with **CNCF Kubernetes AI conformance**.

- **G9 · Multi-agent system (MAS) durable execution *(Priority: High for enterprise MAS)***
  - *What is missing:* Single-agent runs can be persisted individually, but there is no standard way to recover a **collaborating team of agents** with messages in flight, define where a message lives durably while moving (sender record, durable broker, receiver inbox), or preserve shared team-level cost/token budgets across crashes.
  - *Concrete example:* A triage agent sends `"pay 180 EUR"` to a payments agent and crashes before recording acknowledgement, or the message broker restarts while the handoff is queued. Depending on timing, the refund is silently dropped or executed twice, and a crashed sub-agent resets its spend counter to zero.
  - *Impact & benefit:* Consistent team-level recovery and deduplicated handoffs are prerequisites for certifying or running reliable multi-agent systems in production.
  - *Remediation needed:* MAS recovery patterns, broker durability assumptions, and open multi-agent lab experimentation (D3, D4).

### Efficiency gap

- **G10 · Scale-to-zero wake link for parked runs *(Priority: Hypothesis — unexamined)***
  - *What is missing:* Workflow engines hold durable timers and human-wait events, while autoscalers (such as KEDA) scale deployments on queues and external metrics rather than parked runs. No standard bridge links the two.
  - *Concrete example:* 1,000 refund runs wait two days for human approvals. Without a clean wake signal from the engine to the autoscaler, deployments keep idle worker pods running continuously just in case a reply arrives.
  - *Impact & benefit:* Validating this hypothesis and exposing a runnable-run wake signal allows event-driven deployments to scale to zero between human or peer events, cutting idle compute cost.
  - *Remediation needed:* Empirical validation and engine/autoscaler integration patterns (D3).

### Verification and observability gaps

- **G11 · Measuring and testing durability: neutral fault-injection and effects-ledger methodology *(Priority: High)***
  - *What is missing:* Teams lack a standard, vendor-neutral methodology and toolkit to inject realistic failures (hard kills mid-step, post-commit drops before reply, node drains, concurrent resumes) and verify outcomes against an external **effects ledger** rather than trusting the agent's final text.
  - *Concrete example:* An agent passes all unit tests and ships to production, where its first double-refund bug appears during a routine pod restart because nobody tested killing the worker between the bank commit and the reply.
  - *Impact & benefit:* A repeatable fault-injection and ledger verification harness lets teams test any stack honestly before production and compare engines on real failure behaviour.
  - *Remediation needed:* Open experimentation tooling, reference fault-injection scenarios, and multi-agent lab testbeds (D4).

- **G12 · Standard durability measures *(Priority: High)***
  - *What is missing:* There are no agreed definitions for run survival rate, time to safe state, extra versus missing effects (counted separately per logical effect identity so duplicates and losses cannot cancel out), wasted token spend, wait cost, or storage amplification.
  - *Concrete example:* Two platforms both report "99.9% reliability": one counts containers that restarted without error, while the other counts runs that finished with zero duplicate side effects. Operators cannot compare them or weigh reliability gains against latency overhead.
  - *Impact & benefit:* Shared metrics make both the benefits (prevented duplicates and saved tokens) and the costs (write latency and storage overhead) transparent and comparable.
  - *Remediation needed:* Standard metric definitions (D1, D4).

- **G13 · Disconnected telemetry across platform, engine, and agent layers *(Priority: High)***
  - *What is missing:* Standard observability conventions (OpenTelemetry GenAI and engine metrics) lack shared `run_id`, step position, retry attempt, resume, and checkpoint attributes. Cluster events and agent traces share only a pod identifier, while engine metrics remain aggregate [11][12].
  - *Concrete example:* After a node drain restarts a container three times, on-call engineers see "container restarted 3 times" in cluster logs and two payment spans in traces, with no automated join showing which customer run was interrupted or whether it recovered cleanly.
  - *Impact & benefit:* Propagating a shared `run_id` and step/resume attributes across pods, engines, and traces turns disconnected alerts into one end-to-end operational timeline.
  - *Remediation needed:* Semantic convention proposals with the **OpenTelemetry / Observability WG**.

- **G14 · Invariants, conformance scenarios, formal models, and incident-to-test feedback *(Priority: Medium)***
  - *What is missing:* There is no shared set of recovery invariants (such as write-ahead logging, single-owner fencing, or never silently retrying an unknown effect), no shared conformance suite or model-checked baseline for production engines, and no standard way to replay captured production failures as automated regression tests.
  - *Concrete example:* Rare race conditions — such as a paused old worker waking up after another worker took over and writing a second refund — escape manual testing, while real production incidents are fixed once and later reintroduced because they cannot be replayed offline in CI.
  - *Impact & benefit:* Shared invariants, conformance suites, and offline incident replay close the loop from production failures back to CI and lay the foundation for future durability certification.
  - *Remediation needed:* Conformance specifications, formal models, and replayable regression workflows (D4, D5).

## 6. Requirements and checks
- **REQ-1 (Crash survival without duplicate or lost effects):** An in-flight run completes with zero extra and zero missing real-world effects after a hard worker kill (`SIGKILL`) at any step. *Check:* Kill a worker mid-step and right after a tool commits before replying; verify the external effects ledger matches expected counts per logical effect identity (`extra = 0, missing = 0`).
- **REQ-2 (Safe handling of uncertain outcomes):** A side-effecting tool without receiver-side idempotency is never silently retried after a crash. *Check:* Interrupt an unsafe tool between commit and reply; verify recovery marks the step *outcome unknown* and escalates or reconciles rather than issuing a second effect.
- **REQ-3 (Planned platform move):** On Kubernetes or managed runtimes, rolling updates, node drains, and scale-in do not cut off an active step. *Check:* Drain a node while a run is in flight; verify the stop signal is honoured within nested shutdown budgets and the run finishes cleanly.

## 7. Conclusion
**What you can put in production today.** Durable execution for single-agent runs does not require waiting for new standards. Teams can ship reliable agents today by following four core steps (detailed as a production readiness checklist in the accompanying G1 practitioner playbook):
1. **Keep durability proportional to risk:** use a local SQLite or file step journal on a single host, and a mature workflow engine (such as CNCF-graduated Dapr Workflow, or Temporal, Restate, or DBOS) on multi-replica Kubernetes; omit durability for stateless, read-only interactions.
2. **Protect side effects explicitly:** classify every tool (defaulting undeclared tools to *unsafe*), pass position-derived idempotency keys, and stop for reconciliation whenever an unsafe step is interrupted.
3. **Keep infrastructure aligned:** store large prompts and conversations by reference outside engine history, disable overlapping retry layers, nest shutdown budgets (`step ≤ engine drain < pod grace period`), and propagate a single `run_id` across logs, traces, and pod labels.
4. **Verify against a ledger before launch:** kill workers mid-step and during planned drains, and verify `extra = 0, missing = 0` in the system of record.

**What production will look like once the gaps are closed.** Closing the gaps in §5 turns those per-team workarounds into portable, verifiable infrastructure across the ecosystem:
- **Zero N×M lock-in (G2, G3):** any agent framework or closed-source harness integrates once with a small boundary contract and runs unchanged from a laptop journal to any compliant workflow engine, backed by one portable, content-hashed journal shared across recovery, checkpoints, caching, and offline replay.
- **Protocol-backed safety (G5, G6, G7):** **MCP** and **A2A** carry uniform idempotency keys and status-lookup handles, while frameworks agree on resume semantics and explicit *outcome unknown* handling.
- **Cluster-native and multi-agent reliability (G8, G9, G10):** Kubernetes AI conformance covers graceful drain and resume, parked runs wake deployments from zero, and collaborating **multi-agent teams (MAS)** recover consistently with deduplicated handoffs and preserved spend budgets.
- **Honest, comparable certification (G11–G14):** open experimentation labs, neutral fault-injection and effects-ledger kits, shared metrics, cross-layer `run_id` telemetry, and replayable incident regressions let enterprises benchmark and certify both single agents and multi-agent systems before deployment.

---

## Appendix A · Landscape synthesis
Research papers and specifications are maintained separately from product documentation in the accompanying references collection.

| Layer | What exists today | What it gives — and where it stops |
|---|---|---|
| **AAIF landscape** [2] | Diagrid Dapr Runtimes (Goose per-turn demo [10]); Google ADK (Dapr/Temporal integrations); LangGraph (checkpointers [5]); MCP and A2A; OpenTelemetry GenAI SIG, Datadog, Arize | Building blocks exist across engines, frameworks, protocols, and monitoring, but are not connected by a shared resume contract. |
| **CNCF & open-source workflow engines** | **CNCF graduated (two):** Dapr Workflow [3], Argo Workflows [4]. **Other open-source (indicative):** Temporal [1], Restate [4], DBOS [4] | Argo re-runs container steps for batch DAGs; Dapr replays fine-grained code activities with durable timers and external events. Other engines add distinct features (External Storage, replicated logs, Postgres-native checkpoints). All run interrupted steps *at least once*. |
| **Agent frameworks & harnesses** | Goose on Dapr (per-turn activity [10]); kagent (snapshot/revert [15]); LangGraph (node-start checkpointers [5]); Dapr Agents (model calls as activities [16]); Pydantic AI (multi-engine integrations [17]) | Persistence granularity varies widely across turn, snapshot, node, and step levels; frameworks disagree on "resume" [13] and leave side-effect safety to applications. |
| **Platform (runtime)** | Kubernetes (pod lifecycle, grace periods, disruption budgets, eviction), KEDA, Kueue [8][9] | Replaces lost pods and scales replicas, but has no awareness of agent runs. CNCF Kubernetes AI conformance has no resume requirement [18]. |
| **Protocols** | MCP (2026-07-28) [6], A2A 1.0 [7], HTTP `Idempotency-Key` (IETF draft) [19] | None requires a receiver to honour a repeated request key; a key remains a hint rather than a guarantee. |
| **Observability** | OpenTelemetry GenAI conventions [11], Dapr and Temporal metrics [12] | No standard `run_id`, step, retry, resume, or checkpoint attributes; pod events and agent traces share only a pod identifier. |
| **Evaluation** | Chaos Mesh, Litmus, Toxiproxy; one 2026 resume-contract preprint [13] | No public run-survival benchmark on production engines; the preprint omits durable engines and *outcome unknown*. |

## Appendix B · Gap summary and remediation routing

| ID | Theme | Priority | Remediation mechanism | Deliverable / Liaison |
|---|---|---|---|---|
| G1 | Foundation | High | Best-practice sharing, worked CNCF examples, practitioner case studies | D2 (G1 study) |
| G2 | Foundation | High | Common harness/framework interface & reference adapters | D3 |
| G3 | Foundation | High | Portable storage format, content-hashed payloads & cross-function reuse *(after G2)* | D3 |
| G4 | Foundation | Medium | Versioning guidance & metadata for models, prompts, and tool schemas | D3 |
| G5 | Execution & safety | High | Shared resume semantics & conformance properties | D3, D4 |
| G6 | Execution & safety | High | Per-tool effect classes, position keys, and *outcome unknown* recovery rules | D3, D5 |
| G7 | Execution & safety | High | Protocol-level idempotency & handle-retrieval extensions | **MCP**, **A2A** WGs |
| G8 | Execution & safety | High | Nested shutdown-budget reference patterns & conformance requirements | D3, **CNCF** AI Conformance |
| G9 | Execution & safety | High (MAS) | Multi-agent team recovery patterns, durable handoffs & open lab testbeds | D3, D4 |
| G10 | Efficiency | Hypothesis | Empirical validation & engine-to-autoscaler wake signal patterns | D3 |
| G11 | Verification & obs. | High | Neutral fault-injection & effects-ledger testing methodology / open lab kit | D4 |
| G12 | Verification & obs. | High | Standard durability metric definitions (incl. separate extra/missing counts) | D1, D4 |
| G13 | Verification & obs. | High | Cross-layer telemetry attributes (`run_id`, step, retry, resume) | **OpenTelemetry** / Observability WG |
| G14 | Verification & obs. | Medium | Recovery invariants, conformance scenarios, formal models & incident replay | D4, D5 |

## Appendix C · Relation with other topics in D2
- **Q-PRD-02 (Side-effect safety):** Q-PRD-02 focuses on tool-level idempotency contracts and verifying committed effects in a system of record when tools fail or time out. Q-PRD-01 focuses on surviving worker crashes and carrying an interrupted call's *outcome unknown* state across restarts until reconciliation (G6, G7, G11). Together they cover end-to-end exactly-once effects without duplicating tool specifications.
- **Q-PRD-03 (Failure detection and evidence integrity):** On a lost-reply timeout, Q-PRD-03 evaluates whether the caller detected the timeout and recorded an explicit *unknown* judgment at detection time, whereas Q-PRD-01 preserves that uncertain state across process restarts until reconciled (G6). In addition, Q-PRD-03 highlights the risk of reusing identical trace digests as run identity, which directly aligns with missing cross-layer `run_id` propagation in telemetry (G13).

## References
[1] Temporal Technologies. "Activities" and "Temporal Cloud Limits." Temporal Documentation, 2026. https://docs.temporal.io/activity-definition ; https://docs.temporal.io/cloud/limits

[2] Agentic AI Foundation (AAIF). "Taxonomy and Landscape (`landscape/landscape.yml`)." GitHub Repository, 2026. https://github.com/aaif/ws-taxonomy-landscape

[3] Dapr Project (CNCF). "Workflow Architecture" and "Workflow Features and Concepts." Dapr Documentation, 2026. https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-architecture/ ; https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/

[4] Restate, DBOS, and Argo Workflows (CNCF). "Durable Execution," "DBOS Architecture," and "Argo Workflows Retries." Product Documentation, 2026. https://docs.restate.dev/concepts/durable_execution ; https://docs.dbos.dev/architecture ; https://argo-workflows.readthedocs.io/en/latest/retries/

[5] LangChain. "LangGraph Checkpointers." LangGraph Documentation, 2026. https://docs.langchain.com/oss/python/langgraph/checkpointers

[6] Model Context Protocol. "Model Context Protocol Specification (Revision 2026-07-28)." Specification, 2026. https://modelcontextprotocol.io/specification/2026-07-28/basic/index

[7] Agent2Agent (A2A) Protocol. "A2A Specification 1.0." Specification, 2026. https://a2a-protocol.org/latest/specification/

[8] Kubernetes (CNCF). "Pod Lifecycle" and "Disruptions." Kubernetes Documentation, 2026. https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/ ; https://kubernetes.io/docs/concepts/workloads/pods/disruptions/

[9] KEDA (CNCF) and Kubernetes (CNCF). "Scaling Deployments" and "Node-Pressure Eviction." Documentation, 2026. https://keda.sh/docs/2.21/concepts/scaling-deployments/ ; https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/

[10] Agentic AI Foundation (AAIF). "Introducing Dapr Durable Execution for Goose." AAIF Blog, 2026. https://aaif.io/blog/introducing-dapr-durable-execution-for-goose

[11] OpenTelemetry (CNCF). "Generative AI Semantic Conventions" and "Kubernetes Resource Attributes." OpenTelemetry Specification, 2026. https://github.com/open-telemetry/semantic-conventions-genai ; https://opentelemetry.io/docs/specs/semconv/resource/k8s/

[12] Dapr Project and Temporal Technologies. "Metrics Overview" and "SDK Metrics." Documentation, 2026. https://docs.dapr.io/operations/observability/metrics/metrics-overview/ ; https://docs.temporal.io/references/sdk-metrics

[13] S. Khan. "Resume Means Resume: A Machine-Checked Conformance Contract for Checkpoint, Interrupt, and Resume Semantics in Workflow Persistence Layers." arXiv preprint arXiv:2608.03836, August 2026. https://arxiv.org/abs/2608.03836

[14] ACRFence Authors. "ACRFence: Preventing Semantic Rollback Attacks in Agent Checkpoint-Restore." arXiv preprint arXiv:2603.20625, 2026. https://arxiv.org/abs/2603.20625

[15] kagent Project. "Runtime and Lifecycle" and "Persistence, Checkpoints and Forks." GitHub Documentation, 2026. https://github.com/kagent-dev/kagent/blob/main/docs/architecture/runtime-and-lifecycle.md

[16] Dapr Agents Project. "Durable Agent Implementation (`dapr_agents/agents/durable.py`)." GitHub Repository, 2026. https://github.com/dapr/dapr-agents/blob/main/dapr_agents/agents/durable.py

[17] Pydantic AI. "Durable Execution Overview." Pydantic AI Documentation, 2026. https://pydantic.dev/docs/ai/integrations/durable_execution/overview/

[18] Cloud Native Computing Foundation (CNCF). "Certified Kubernetes AI Conformance." GitHub Repository, 2026. https://github.com/cncf/k8s-ai-conformance

[19] Internet Engineering Task Force (IETF). "The Idempotency-Key HTTP Header Field (draft-ietf-httpapi-idempotency-key-header-08)." Internet-Draft, 2026. https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/
