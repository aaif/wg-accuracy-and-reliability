# Durable execution for agents: a practitioner playbook for using the ecosystem today

*A hands-on engineering guide to keeping long-running AI agents reliable across crashes, restarts, deployments, and multi-day waits using the open-source ecosystem.*

**Table of contents**
1. [When durability is warranted and which topology fits](#1-when-durability-is-warranted-and-which-topology-fits)
2. [Applying, testing, and deploying durable execution](#2-applying-testing-and-deploying-durable-execution)
3. [Recovery mechanics](#3-recovery-mechanics)
4. [Attachment points and workflow-engine reuse](#4-attachment-points-and-workflow-engine-reuse)
5. [Protocol, storage, and observability constraints](#5-protocol-storage-and-observability-constraints)
6. [Certification and open ecosystem gaps](#6-certification-and-open-ecosystem-gaps)
- [Appendix A · Practice groups](#appendix-a-practice-groups) · [Appendix B · Technical reference tables](#appendix-b-technical-reference-tables) · [Appendix C · Computable measures](#appendix-c-computable-measures) · [Appendix D · Glossary](#appendix-d-glossary)

**Running example.** Throughout this guide, consider a **refund agent**: it ingests a customer request, calls an LLM to plan, queries an order database, calls an LLM to decide, waits up to two days for human approval above a monetary threshold, transfers 180 EUR via a payment API, and sends a confirmation email. The process executing it (the **worker**) can terminate at any point — unhandled exception, host suspension, rolling deployment, node drain, or network timeout. Orchestrators restart terminated processes with empty memory. **Durable execution** persists progress at each external boundary so a replacement worker replays finished steps from storage and resumes without re-paying earlier model calls, repeating human prompts, or duplicating side effects.

![Refund agent timeline showing four crash moments and recovery outcomes](../figures/refund-crash-timeline.png)

---

## 1. When durability is warranted and which topology fits

Durability introduces measurable overhead: one synchronous write per external boundary on the critical path, persistent storage and retention governance for prompts and outputs, determinism constraints on orchestration code, and potential format coupling to an engine. The engineering decision reduces to comparing **expected failure cost** (re-executed token spend, duplicated or lost state transitions, dropped human waits) against **protection overhead**.

### 1.1 Workload selection: when durability pays off and when to omit it
Omit durable execution for stateless, low-latency, read-only interactions (single-turn Q&A or inexpensive exploratory queries) where restarting from scratch is cheaper than persisting state.

Durability is warranted across six operational workload classes. **Transactional agents** (payments, ticketing, infrastructure provisioning) require step-level recording paired with keyed or reconcilable effects. **Human-in-the-loop workflows** (compliance sign-off, approval gates) require worker-free waits so thousands of parked runs do not pin compute. **Long-horizon benchmarks and batch evaluations** (e.g., 5,000 model calls at $0.02 = $100, where an interruption at call 4,200 wastes ~$84) justify step-level journaling on a local store at negligible overhead. **Autonomous coding, CI, and remediation agents** use step recording and graceful drain handling to survive sandbox timeouts and rolling updates. **Local CLI and developer agents** (long-horizon research or repository refactoring) benefit from local SQLite or append-only JSONL step logs across process signals, host suspension, and API rate limits. **Event-driven reactive agents** (webhooks, chatops, incident responders) leverage durable state to scale compute down between arriving events. *(Collaborating multi-agent systems exchanging messages also require consistent team-level recovery, which is not yet available off the shelf.)*

### 1.2 Deployment topologies: local process, single node, and multi-replica clusters
Durable execution is not tied to Kubernetes; match the persistence and control layers to the actual failure domain of your deployment.

In a **local process or workstation runtime** (CLI agents, offline benchmarks, developer assistants), failures are process signals (`SIGINT`/`SIGKILL`), host sleep, network drops, and provider rate limits. A local SQLite WAL table or append-only JSONL step journal plus position-derived idempotency keys is sufficient — no distributed workflow server is needed.

On a **single host or VM daemon**, failures include process crashes, out-of-memory kills, and software deployments. A relational database backing the step journal and checkpoints, paired with a clean `SIGTERM` handler, covers most runs; introducing a lightweight Postgres-backed engine (such as DBOS) becomes worthwhile when runs suspend for hours waiting on webhooks or human approvals.

In a **multi-replica Kubernetes cluster**, failures include rolling updates, voluntary node drains, spot/preemptible evictions, autoscaler scale-in, and network partitions across concurrent replicas. Here a **durable workflow engine** (such as Dapr Workflow, Temporal, Restate, or DBOS) is required to enforce single-writer ownership via leases, manage durable timers and external signals, and wake parked runs on any available pod — paired with an object store for large payloads and nested shutdown budgets.

### 1.3 Overlap with existing mechanisms — and six prerequisites
Existing reliability primitives solve adjacent problems but do not substitute for durable execution. A **response cache** eliminates duplicate LLM spend on identical prompts yet tracks neither run position nor side effects; **manual checkpoints** support explicit pause/resume yet cannot disambiguate in-flight tool calls; **retries with backoff** recover from transient network faults inside a live process, not a dead worker; **message queues** protect single short jobs rather than multi-step, multi-day state transitions; and **Kubernetes restart policies** replace terminated pods with empty memory. Retain what fits and add only the missing record or control layer.

Before enabling durability, verify **six prerequisites** so an engine does not merely replay existing defects faster:
1. A stable `run_id` that outlives any worker process, with step positions indexed by execution order rather than prompt content.
2. A tool inventory classifying every tool as *pure*, *read-only*, *idempotent*, *keyed*, *reconcilable*, or *unsafe* (defaulting undeclared tools to `unsafe`).
3. Deterministic orchestration glue between boundary calls (no unrecorded clocks, RNGs, UUIDs, or unordered set iterations driving control flow).
4. Serialisable working state with **zero embedded secrets** (credentials remain in a secret manager and are re-acquired on resume).
5. One retry owner per boundary (disable stacked retries across HTTP clients, frameworks, and engines).
6. An external **effects ledger** (at minimum in validation environments) counting actual committed actions in the system of record.

---

## 2. Applying, testing, and deploying durable execution

### 2.1 Integration patterns by stack
- **Custom loop / local CLI agent:** wrap each model and tool call in a `record_step(run_id, step_pos, fn)` helper backed by SQLite (WAL mode). Persist `(run_id, step_pos, "started")` before invoking a tool, pass `key = f"{run_id}:{step_pos}"` as the idempotency key, serve committed rows from SQLite on restart, and halt for reconciliation on any `started` row belonging to an unsafe tool.
- **LangGraph:** attach a persistent checkpointer (`SqliteSaver` locally, `PostgresSaver` in production) [S21], isolate **each side-effecting tool in its own graph node** (so node-start resume never re-executes a committed effect alongside another call), and pass a position-derived idempotency key.
- **Pydantic AI, Google ADK, or backend services:** run on Dapr Workflow, Temporal, Restate, or DBOS [S1, S12, S18, S20, S45]; wrap each model and tool invocation as an activity/step, externalise large payloads by reference, and forward position-derived keys to receivers.
- **Unmodified CLI harness (e.g., Goose):** wrap each conversation turn as one engine activity [S44] to survive crashes across turns immediately, and enforce idempotency keys on side-effecting tools inside the turn.

### 2.2 Run the included double-refund crash experiment
Run the zero-dependency Python script next to this guide to inject a real `SIGKILL` (`kill -9`) right after a simulated bank commits a 180 EUR refund, before the agent receives the reply:

```bash
python3 demo_refund_crash.py
```

Observed output from [demo_refund_crash.py](demo_refund_crash.py):

```text
Mode    | Refund | Email | Extra | Miss | LLM | Ask | Outcome
-----------------------------------------------------------------------
plain   |      2 |     1 |     1 |    0 |   4 |   2 | DOUBLE REFUND (2x LLM)
durable |      1 |     1 |     0 |    0 |   2 |   1 | OK (0 wasted calls)
unsafe  |      1 |     0 |     0 |    1 |   2 |   1 | STOPPED (unknown)
```

In **`plain`** mode, restarting from zero pays the customer twice (`Extra = 1`), pays for earlier model calls twice (`4` instead of `2`), and bothers the human twice. In **`durable`** mode (step journal + position-derived key `run-42:step-5`), finished calls are served from SQLite and the bank deduplicates the retried payment (`Extra = 0, Missing = 0`). In **`unsafe`** mode (bank ignores keys), recovery spots the payment row still marked `started`, flags **`outcome_unknown`**, and stops safely for reconciliation instead of blindly paying twice. Expect roughly 2–15 ms write overhead per step on local SQLite or 10–50 ms on a remote database *(illustrative; measure p50/p99 on your own store)* — tiny beside multi-second LLM calls or multi-day human waits.

### 2.3 Core operational rules and anti-patterns
Start with these **eight rules** (grouped design-review practices with sub-items sit in **Appendix A**):
1. **Make effects idempotent or keyed**, and declare how safe each tool is to repeat (default: `unsafe`).
2. **Never retry an unsafe tool silently** — stop and ask, or report the outcome as unknown.
3. **One owner of retries per boundary** — turn off overlapping retries across framework, engine, and platform.
4. **Keep large payloads out of engine history** — store references instead.
5. **Nest shutdown budgets** — step finish time ≤ engine drain time < platform grace period.
6. **Put one `run_id` on every span, log, and pod label** so you can join platform and agent events.
7. **Kill a worker mid-step in a reference run** and check an effects ledger before shipping.
8. **Do not treat a response cache as durability** — a cache saves tokens, not refunds.

Avoid the matching **anti-patterns**: treating a response cache as durability, stacking two retrying layers, relying solely on content-derived idempotency keys, auto-retrying an unsafe tool, stuffing large prompts into engine history, assuming eviction or out-of-memory kills are graceful, or holding an idle worker process during a multi-day human wait.

---

### 2.4 Production readiness checklist
Before deploying a durable agent to production with today's ecosystem, verify every item below:

- [ ] **Scope chosen deliberately:** short, read-only runs skip durability; long, costly, human-waiting, or side-effecting runs are protected (§1.1).
- [ ] **Layer matched to deployment topology:** local SQLite/JSONL journal for a single-host process; durable engine (e.g. Dapr Workflow, Temporal, Restate, DBOS) for multi-replica Kubernetes (§1.2).
- [ ] **Every tool classified:** each tool is marked *pure*, *read-only*, *idempotent*, *keyed*, *reconcilable*, or *unsafe* (default: `unsafe`), and unsafe tools never retry silently (§1.3, Appendix A §1).
- [ ] **Position-derived keys & handle capture:** idempotency keys come from `(run_id, step_position)` rather than prompt text, and any remote task handle is recorded immediately (§5.1, Appendix A §1).
- [ ] **Glue code repeatable & credentials excluded:** no raw clocks/randomness/unsorted sets driving replay branches; zero API keys or secrets persisted in journals or checkpoints (§3.1, §3.4, Appendix A §3, §7).
- [ ] **Large payloads stored by reference:** prompts, tool outputs, and conversation chunks live in an object store or database, not inline in engine history (§5.2, Appendix A §4).
- [ ] **Single retry owner & nested shutdown budgets:** overlapping retries across client/framework/engine are turned off, and `step finish ≤ engine drain < platform grace period` (§2.3, Appendix A §2, §6).
- [ ] **End-to-end `run_id` telemetry:** one `run_id` is attached to every span, log line, and pod label, with span links joining resumed segments (§5.3, Appendix A §7).
- [ ] **Crash-tested against an effects ledger:** workers have been killed mid-step (`SIGKILL`) and during planned drains (`kubectl drain`), with verified `extra = 0, missing = 0` on the ledger (§2.2, Appendix C).
- [ ] **Honest profile documented:** the team publishes its 6-dimension profile and explicitly states what is *not* covered (such as multi-agent team restore).

---

## 3. Recovery mechanics

### 3.1 Two rules every durable engine relies on
When a worker process dies in the middle of an external call — a database write, a payment API call, or an email — the durable engine cannot know whether that call finished before the crash. Its only safe default for liveness is **at-least-once execution**: on recovery, it runs the unfinished step again.

Repeating a step is harmless for read-only work such as looking up order 991, and harmless for **idempotent** operations where doing the action twice produces the same result as doing it once (for example, setting an order's status to `"refunded"`). It is dangerous for non-idempotent **effects** (actions that change the outside world, such as transferring 180 EUR): running the step twice refunds the customer twice. To achieve an *exactly-once effect* on top of at-least-once execution, the caller sends an **idempotency key** — a unique identifier for that specific step — and relies on the receiver to recognise and ignore any repeat carrying the same key. Exactly-once is therefore never given automatically by an engine; it is built from at-least-once execution plus a receiver that honours keys (or a recovery rule that stops and checks).

Engines that recover by re-running your orchestration code also rely on a second rule: **deterministic (repeatable) glue logic** [S2, S12, S20]. Given the same recorded answers from earlier steps, the agent's own control code between calls must ask for the exact same next step in the same order. If the refund agent's code reads the system clock ("after 5 pm, email instead of refunding"), replaying the run the next morning will ask for a different step than the one recorded — a **divergence**. Because an LLM call is never deterministic, it must be treated as an external step whose answer is recorded once and served back from the record during replay rather than called again.

### 3.2 Checkpoint, journal replay, response cache — and the hybrid approach
Three different mechanisms are routinely called "resume", even though they protect very different things. Choosing the wrong one is the most common mistake when adding durability to agents.

**Checkpointing (saving state snapshots)** writes a copy of the agent's working state (its conversation and local variables) at discrete points in the run. Its main strength is fast, constant-time restore: a new worker loads the latest snapshot and continues without re-executing earlier code. Its fatal weakness on its own is that a snapshot only records *where the agent was* at the last save — it cannot tell whether an in-flight payment call after that checkpoint actually succeeded. Saving full snapshots of a growing conversation on every step also causes storage to grow quadratically unless chunks are shared.

**History (journal) replay** appends one ordered record for every external boundary crossing (model call, tool call, human reply, timer) *before* the agent uses the result. On recovery, a new worker re-runs the agent's logic and serves every completed boundary from the journal, going live again only at the first step with no committed record. Its great strength is full visibility of external effects — including spotting a step marked *started* but never *committed* (an **outcome unknown** state) and detecting divergences if replay asks for different arguments. Its downside is replay latency: on a 5,000-step benchmark run, replaying the entire log from step 1 on every crash becomes slow, and it strictly requires deterministic glue code between calls.

**Response caching** stores model answers keyed by the prompt text so identical prompts can be served without paying the model provider again, even across different runs. It is effective for cutting token spend on deterministic or read-only batch runs, but it tracks neither run position nor side effects; a single changed word in a prompt causes a cache miss, and a cache can never prevent a double refund.

**The hybrid approach (periodic checkpoints + tail journal replay)** is what production systems converge on (the same write-ahead-log plus snapshot pattern used in databases and event sourcing [S39, S40]). Every external boundary is appended to the journal, while a state checkpoint is written every *k* steps (or at each turn boundary), and all large payloads (prompts, model answers, state chunks) are stored once by content hash and referenced by pointer. On recovery, the new worker loads the latest checkpoint and replays **only the short tail of journal records after it**. You get fast restore (bounded by *k*), full protection against duplicate effects, and linear storage growth — at the cost of maintaining both a checkpoint store and a journal, keeping glue logic deterministic between checkpoints, and tuning the interval *k* (frequent checkpoints reduce replay time but add write overhead).

| Mechanism | Pros | Cons | Prerequisites / constraints |
|---|---|---|---|
| **Checkpoint only** | Fast restore; simple mental model; no replay determinism needed | Blind to in-flight effects after the last checkpoint; quadratic storage if full state is copied every step | Serialisable working state |
| **Journal replay only** | Knows every external effect and spots *outcome unknown*; detects replay divergence | Slow recovery on long runs (replays from step 1); storage grows with step count | Deterministic glue logic; write-ahead journal availability |
| **Response cache only** | Reuses model answers across runs; cuts token spend on identical prompts | No run position; no side-effect safety; prompt drift causes misses | Identical prompts; read-only tolerance |
| **Hybrid (checkpoint + tail replay)** | Fast restore bounded by interval *k*; full effect safety; linear storage when payloads are shared by hash | More moving parts; must tune checkpoint interval *k*; still needs deterministic glue logic in the tail | Serialisable state + deterministic tail + content-addressed blob store + available journal |

**An explicit assumption about the journal.** Both journal replay and the hybrid approach assume that the durable journal is **highly available, low-latency enough to sit on the call path, and honest once it acknowledges a write** (an acknowledged step record is not silently lost later). In practice, this assumption is never completely transparent: every boundary incurs one durable write before the result is used, and if the journal store is temporarily unreachable, the agent must pause progress rather than execute an unrecorded side effect (preserving safety at the cost of availability until the store recovers).

![Analytical scaling trade-offs of hybrid recovery: storage growth vs run length and checkpoint interval tuning](../figures/recovery-tradeoffs.png)

### 3.3 Two halves of durability: record vs control
A durable deployment separates four logical layers: the **platform/runtime** (which manages worker processes and holds no run history), **durable control** (an engine that coordinates ownership and wakes parked runs), the **agent harness** (which runs the loop), and the **durable store** (which persists records and payloads). In practice, durability splits into two separable halves:
- The **record** (a step recorder plus persistent storage) answers *what happened and where the run stopped*. On a personal laptop or a single server, the record alone is often enough: if the process dies, you restart it with the same `run_id` and it picks up where it left off.
- The **control** (a durable engine) answers *who owns the run right now and when it should wake up*. In a multi-replica Kubernetes cluster, control adds what a passive database cannot: **single-owner leases** (a time-limited lock paired with a growing **fencing token** so a paused old worker's late writes are refused), durable timers and external-event wake-ups (so a two-day human approval holds zero workers), and structured retries.

These two halves do not have to come from the same product. Many teams use a workflow engine for control (timers, signals, leases) while keeping large prompts and conversation payloads in an object store or relational database by reference, avoiding engine history size limits (§5.2).

### 3.4 Boundaries, primitives, and what a run leaves behind
An agent only interacts with the non-deterministic outside world at discrete **boundaries**: model calls, tool calls, peer-agent messages, human approvals, user inputs, and timers. Treating each boundary like an operating-system handle means durable execution only needs six small primitives — just as record-and-replay debuggers record system calls [S34]: `call` (request/response with a fingerprint digest), `wait` (park until an external signal arrives), `timer` (scheduled wake-up), deterministic `clock`/`random`/`new_id`, `spawn` (start a child run), and `send` (deliver an identified message to a peer agent).

Across its lifetime, a run produces distinct classes of data with different owners: **run control data** (status, lease, timers — owned by the engine), **step history** (append-only boundary records — written by the recorder), **working state checkpoints** (conversation and local variables — written by the harness), **immutable payloads** (stored once by content hash and referenced by history, checkpoints, and caches), **external memory** (vector stores or user files — owned by their own systems), and **telemetry** (spans and logs carrying IDs only). One strict rule cuts across all of them: **secrets and API credentials never enter the durable record** — store a reference to the principal and re-acquire credentials on resume.

---

## 4. Attachment points and workflow-engine reuse

### 4.1 Mapping workflow engines to agents — and what cannot be reused as-is
Ordinary workflow engines already provide almost every building block an agent needs: a model or tool call maps to an *activity*, a human approval or peer reply maps to an *external event/signal*, an approval deadline maps to a *durable timer*, the agent's trajectory maps to the *event history*, a sub-agent maps to a *child workflow*, and the agent's glue code between calls maps to *deterministic workflow code*.

You can therefore reuse mature engines directly for timers, signals, backoff retries, child runs, and replay tooling (such as Temporal's replayer [S14] or Dapr's `workflow rerun` [S52]), along with standard Kubernetes grace periods and disruption budgets [S43]. Five workflow assumptions, however, **cannot** be reused as-is for agents:
1. Activity code is not repeatable (a model call returns different text if re-run).
2. At-least-once retry is unsafe as a default for real-world tool effects (it can double-pay a refund).
3. Request-content idempotency keys are fragile because a restored model may reword the request [S30] — keys must come from the step's *position* (`run_id` + step index).
4. Pod health is not run health (a Kubernetes pod can be healthy while run 42 is stuck waiting on a missing approval).
5. Standard telemetry does not tie pod restarts, engine retries, and agent traces together by `run_id` (§5.3).

### 4.2 Four places durability can attach — and the adoption trade-off
If you already have an agent written in a framework or custom loop, there are four architectural places where you can attach recording and recovery. The outermost option requires no code changes but sees little; the deepest option sees every call but couples your code to one engine.

![Four attachment points for durable recording along the agent call path](../figures/attachment-points.png)

At the outermost layer (**Way A — wrap the whole agent as one step**), an engine executes the unmodified agent for one conversation turn and records the turn's output (as in the published Goose-on-Dapr demo [S44]). It works across any framework with zero code changes and survives crashes between turns, but a crash *inside* a turn — such as between paying a refund and sending the email — re-runs the entire turn and relies completely on tool-level idempotency keys.

A deeper, portable option (**Way B — hook the harness's own call points**) places a recorder inside hooks or middleware that the harness exposes around model calls, tool calls, inputs, and waits (similar to how LangGraph hooks graph nodes via checkpointers [S21]). This reaches step-level protection without tying the agent to one workflow engine, provided the harness exposes those points.

The deepest option today (**Way C — let the engine own the loop**) rewrites the agent loop as a native workflow in Temporal, Dapr Workflow, Restate, or DBOS, making every model and tool call an engine activity (as in Dapr Agents [S50]). This gives full step-level control and native durable waits, at the cost of coupling your agent loop to one engine's SDK.

Finally, placing a **proxy or gateway (Way D)** in front of model and tool servers logs traffic in transit with zero agent changes, but a proxy cannot see user inputs or human waits, does not know which step of which run a call belongs to, and cannot resume a dead worker on its own.

In practice, teams choose among three adoption routes with a clear trade-off: writing directly to an engine SDK (Way C) gives maximum control over keys and retries at the highest porting cost; adopting a ready-made wrapper or engine-backed framework (Way A or packaged Way C) takes only configuration but locks you into that integration's granularity; and enabling native framework persistence (Way B) takes the least effort while limiting you to whatever the framework chooses to record.

---

## 5. Protocol, storage, and observability constraints

Before deploying any engine, three practical limitations in today's ecosystem shape how you wire an agent (full comparison matrices sit in **Appendix B**).

### 5.1 Protocols: an idempotency key is a hint, never a guarantee
If the payment reply is lost, can the agent safely resend the request? Across **MCP** (2026-07-28 revision) [S23], **A2A 1.0** [S24], synchronous LLM APIs, and the IETF `Idempotency-Key` HTTP draft [S25], **no specification requires a receiver to treat a repeated request as the same request**. MCP allows passing a custom key inside `_meta` (avoiding reserved prefixes), A2A provides a client-set `messageId` where duplicate detection is optional, and the HTTP draft uses "SHOULD" wording. Treat every wire key as a hint that you must verify against the receiver's actual behaviour — and when a callee returns a retrievable handle (such as an A2A task id or an OpenAI background response id), record that handle immediately so recovery can query status instead of repeating the call.

### 5.2 Engine storage limits: keep large payloads out of engine history
Workflow engines were designed for compact control metadata, not multi-megabyte agent conversations. Dapr Workflow defaults to a **4 MiB sidecar body limit** for history plus new events [S3], and Temporal enforces a **2 MB single-request payload limit** and a **50 MB / 51,200-event history cap** [S12] (with External Storage in public preview [S13]). Moreover, engine history formats are internal and non-portable [S1, S8], and no surveyed engine deduplicates payloads by content hash (LangGraph's Postgres saver deduplicates blobs by channel version [S21]). The practical rule is the same across every engine: **store large prompts, tool outputs, and conversation chunks in an object store or database by reference, and put only small pointers in the engine's history.**

### 5.3 Observability: bridging the missing `run_id` today
After a crash, operators need to answer simple questions: *did run 42 survive, how long did recovery take, and was the refund attempted twice?* Standard telemetry cannot answer them cleanly today [S10, S15, S16, S26, S27, S28]. OpenTelemetry's GenAI semantic conventions (in development) have no `run_id`, step, retry, or resume attributes; engine metrics are aggregate without per-run labels; and Kubernetes pod events share only a pod UID with application traces. Until standard conventions land, apply a simple workaround: **put one `run_id` on every span, log line, and pod label, and connect resumed segments to the original trace with OpenTelemetry span links.**

### 5.4 CNCF engine note: Dapr Workflow and Dapr Agents
Within CNCF, Dapr Workflow is the graduated engine whose replay model fits interactive agent loops. Using Dapr Agents [S50] gives step-level model recording and worker-free durable waits [S2], while leaving tool idempotency keys, external large-payload references (outside the 4 MiB default sidecar body limit [S3]), aligned sidecar/pod shutdown timeouts (5 s default vs Kubernetes's 30 s default [S43, S53]), and multi-agent team restore to your application and platform configuration.

---

## 6. Certification and open ecosystem gaps

### 6.1 Certification boundaries today
A system is never simply "durable" or "not durable" — it is described by **six independent evaluation dimensions**: *Recorded depth* (Nothing, Turn, or Step), *Effect safety* (Unprotected, Keyed, or Known), *Platform conditions* (Calm, Planned, or Unplanned), *Scope* (One agent or Team/MAS), *Waiting* (Holds a worker, Holds nothing, or Scales to zero), and *Evidence* (Untested, Tested, Comparable, or Proven). A system's stage on each dimension is its **profile** (see **Appendix B** for how surveyed systems compare).

- **Formal certification of a MAS: No.** Structural ecosystem gaps block formal certification today: no agreed resume semantics across frameworks, no protocol-level idempotency in MCP or A2A, no CNCF Kubernetes AI conformance requirement for graceful drain and resume, no off-the-shelf consistent restore for a collaborating team with messages in flight, no neutral fault-injection and ledger kit, no standard durability measures, and no shared conformance scenarios or formal model.
- **Self-verifying a single-agent profile with the current landscape: Yes.** Complete the checklist in §2.4, run black-box crash tests (`kill -9`, `kubectl drain`, Chaos Mesh, Litmus, or Toxiproxy) against an effects ledger checking `extra = 0, missing = 0`, and publish your honest 6-dimension profile stating explicitly what was tested and what is *not* claimed (such as `Scope: Team` or `Evidence: Comparable/Proven`).

### 6.2 Conclusion: what works today and where open ecosystem gaps begin
Everything in §1–§5 can be put into production today using existing open-source workflow engines, local step journals, position-derived idempotency keys, and an effects ledger.

Guidance alone, however, cannot close the remaining structural gaps across the ecosystem: a common harness-to-engine interface to avoid N×M SDK integrations, a portable deduplicated journal format shared across recovery/caching/replay, agreed resume and *outcome unknown* semantics, protocol-level idempotency in **MCP** and **A2A**, aligned Kubernetes shutdown budgets, consistent recovery for **multi-agent teams**, and neutral fault-injection, metric, and telemetry standards. Closing those gaps is the focus of ongoing architecture, protocol, and evaluation work across the community.

---

---

## Appendix A: Practice groups
Rather than 34 flat rules to memorise, operational practices fall into **seven cohesive groups** (each with concrete sub-items and the refund-agent risk it prevents). Group 7 also notes two adjacent security/privacy hygiene rules that become necessary as soon as prompts and histories are persisted.

### 1. Side-effect safety
*Without this: a retried payment call pays 180 EUR twice, or a restored model rewords the request and defeats content-based deduplication.*
- **Classify every tool** (*pure, read-only, idempotent, keyed, reconcilable, or unsafe*) and **default undeclared tools to `unsafe`** (a false `unsafe` costs one human check; a false `safe` costs a double payment).
- **Make effects idempotent or keyed** using a **position-derived key** (`run_id` + step index), not request text [S2, S30].
- **Never retry an unsafe tool silently** after a crash: mark it *outcome unknown* and stop to reconcile or ask a human.
- **Record retrievable handles immediately** (such as an A2A task id or background response id [S23, S24]) so recovery queries status instead of repeating the call, and **verify outcomes against an external effects ledger**.

### 2. Single-owner retries and crash-loop bounds
*Without this: 3 framework retries × 3 engine retries = 9 payment attempts, or a crashing step loops all night.*
- **Assign one retry owner per boundary** and disable overlapping retries across HTTP clients, frameworks, engines, and platforms.
- **Record only the final outcome** of a step after retries complete; never commit a transient timeout as a permanent failure.
- **Bound crash loops** so a step that fails *N* restarts without progress fails visibly rather than cycling indefinitely.

### 3. Repeatable (deterministic) glue logic
*Without this: replay after a restart iterates tools in a different order or reads a new clock, diverging from the recorded history.*
- **Use deterministic sources** for timestamps, randomness, and generated IDs inside orchestration logic [S2].
- **Canonicalise unordered data** (sort sets/dictionaries and order parallel tool results by stable tool-call ID, not completion time).
- **Record non-replayable decisions** (policy lookups, judge models, changing retrievers) as explicit steps, and **test repeatability** by replaying recorded runs across different processes, hash seeds, and shifted clocks.

### 4. State and payload management
*Without this: an attached invoice exceeds the engine's 4 MiB / 2 MB limit, or the same large model answer is stored three times.*
- **Store large payloads by reference** outside engine history (in an object store or database) [S3, S13, S20], and **store each payload once** by content hash so history, checkpoints, and caches share pointers.
- **Save conversation and agent state explicitly** (engines do not persist harness memory automatically [S1]), checkpointing after expensive local compute.
- **Do not treat engine history as your only portable record**, since internal layouts are bounded and non-portable [S1, S8].

### 5. Worker-free waits and human approvals
*Without this: an idle worker sits blocked for two days per refund, or a double-clicked approval applies twice.*
- **Park waits with durable signals and timers**, never by blocking an active worker process [S2].
- **Give every external input an ID** to ignore duplicate deliveries and reject mismatched payloads for the same ID.
- **Bind approvals to the exact step** (recording who approved, never auto-approving in production) and **set explicit wait timeouts** with a defined escalation or rejection path.

### 6. Platform and version coordination
*Without this: Kubernetes kills the pod at 30 s while the engine still drains, or a newly deployed prompt breaks parked runs.*
- **Nest shutdown budgets** so `step finish ≤ engine drain < platform grace period` (checking Kubernetes `terminationGracePeriodSeconds` against sidecar defaults [S43, S53]) and **handle `SIGTERM`** cleanly.
- **Use PodDisruptionBudgets** for voluntary drains while never assuming evictions or OOM kills are graceful [S43], and **avoid blind scale-in** while runs are active.
- **Pin in-flight runs to their starting code/prompt/model version** (or use engine versioning markers [S2]) so parked runs do not replay against changed logic.

### 7. Verification, telemetry, and adjacent data hygiene
*Without this: the first double refund is discovered by a customer, pod restarts cannot be joined to run 42, or API keys leak into backups.*
- **Inject faults before shipping:** kill workers mid-step and during waits/drains/scale-in against an effects ledger, and measure survival, recovery latency, wasted spend, and write overhead.
- **Propagate one `run_id`** across every span, log, and pod label, joining resumed segments with OpenTelemetry span links [S28], and count restarts per run rather than only per container.
- **Adjacent security/privacy hygiene for persisted journals:** never store credentials in records (store a principal reference and re-acquire tokens on resume), and apply encryption and retention policies to stored prompts and answers [S13].

---

## Appendix B: Technical reference tables

### B.1 Protocols: client keys, repeat safety, and in-flight reads
| Protocol | A client key | Repeat safe by the spec | Re-read an in-flight result |
|---|---|---|---|
| MCP (2026-07-28) [S23] | no field; custom key allowed in `_meta` (reserved prefixes excluded) | no idempotency or deduplication text found | tasks existed in 2025-11-25; removed from 2026-07-28 core path; stream resumption removed |
| A2A 1.0 [S24] | `messageId`, client-set | send "MAY be idempotent"; duplicate detection optional | yes once a task exists |
| OpenAI / Anthropic / Gemini | none documented for synchronous requests | unverified | background Responses / batch APIs by id; synchronous: no |
| HTTP `Idempotency-Key` (IETF draft -08) [S25] | yes | servers SHOULD return first outcome, 409 in flight, 422 on payload mismatch | not its purpose |

### B.2 Storage limits and concurrency primitives
| System | Where history lives | Large payloads | Concurrency primitive | App blobs in same store |
|---|---|---|---|---|
| Dapr workflow [S1, S3–S8] | actor state store (internal layout) | 4 MiB default sidecar body limit; references recommended | ETag & transactions (store-dependent) | yes (state API) |
| Temporal [S11–S13] | Cassandra, PostgreSQL, MySQL | 2 MB single request; 50 MB / 51,200 events history; External Storage preview | none offered to app | no |
| Restate [S17] | replicated log + embedded store | no mechanism found | none offered to app | unverified |
| DBOS [S19, S20] | Postgres tables | text columns; object store + reference recommended | Postgres transactions (internal) | yes (same Postgres) |
| LangGraph (Postgres) [S21] | checkpoints, writes, blobs tables | blobs deduplicated per (channel, version) | upsert; no ETag, no lease | yes |

### B.3 Standard observability gaps after an interruption
| Question after an interruption | Answerable with standard telemetry? | What is missing |
|---|---|---|
| Did the run survive? | partly | pod restarts visible; engine counters aggregate; no `run_id` on pod telemetry |
| How long to recover? | partly | pod restart gap and engine latency exist per type/queue, not per run |
| Resumed in the right place? | no | OpenTelemetry GenAI conventions have no resume, checkpoint, step, or replay attribute [S26] |
| Was an effect repeated? | partly | no standard attempt or idempotency attribute; model spans fold retries |
| Join pod events, engine metrics, and agent traces? | no / partly | pod UID is the only pod-to-trace join key; Dapr gives activity code no trace context; workflow metrics carry no `run_id` [S10, S15, S16, S27] |

### B.4 Surveyed system profiles (from documentation)
| System | Depth | Effects | Conditions | Scope | Waiting | Evidence |
|---|---|---|---|---|---|---|
| Goose on Dapr (demo) [S44] | Turn | Unprotected (app safeguards needed) | not shown | not shown | not shown | not shown |
| kagent [S47] | below Turn (snapshot revert; no auto-retry) | not examined | not examined | not examined | not examined | not examined |
| LangGraph [S21, S29, S51] | between Turn & Step (node-start resume) | Unprotected (idempotent effects advised) | not examined | not examined | not examined | third-party study reports violations |
| Dapr Workflow & Agents [S1, S2, S50] | Step (activities) | Unprotected (at-least-once) | not documented | One agent | Holds nothing | no formal model found |
| Temporal, Restate, DBOS [S12, S18, S20] | Step | Unprotected (at-least-once) | not examined | not examined | not examined | not examined |

---

## Appendix C: Computable measures
These can be computed from an effects ledger, engine records, platform events, and telemetry. Their names are candidate definitions.

| Measure | Definition | Standard signal today | Refund example |
|---|---|---|---|
| Run survival | runs in flight at an interruption that complete correctly / runs in flight | no | of 100 runs in flight at a drain, how many end with one refund and one email |
| Time to safe state | time from interruption to resumed progress (p50, p99) | partly | crash to "payment step resumed" |
| Checkpoint completeness | state fields equal after restore / state fields | no | is the pending approval still there after restore? |
| Re-executed step ratio | steps executed again after resume / steps completed before | no | earlier model calls paid again |
| Duplicate and lost effects | compare expected vs observed counts per logical effect identity within a fixed run and observation window; report **extra** (`sum(max(observed[k] - expected[k], 0))`) and **missing** (`sum(max(expected[k] - observed[k], 0))`) separately so duplicates and losses cannot cancel out (for example, expected `{A, B}` vs observed `{A, A}` is 1 extra and 1 missing, not 0); incomplete evidence stays unresolved rather than zero | no | extra refunds paid and approved refunds never paid, counted per refund id |
| Wasted spend | cost paid for steps already recorded or lost / total | partly | model spend paid twice |
| Unknown-outcome rate | steps found unknown / crashes | no | crashes that hit during a payment |
| Divergence rate | divergences per 1,000 resumes | no | replays that asked for a different amount |
| Durability overhead | added latency and bytes per step | partly | cost of durable writes per run |
| Storage amplification | bytes stored / unique bytes | no | the same answer stored in cache, history, and checkpoint |
| Crash-loop containment | steps ended by the restart limit | no | payment steps failed after N restarts |
| Drain success | steps finished or handed over within the grace period / pods stopped with a step in flight | partly | payments finished before the pod stopped |
| Wait cost | worker-seconds consumed while a run waits | partly | worker time during the two-day approval wait |
| Trace join coverage | resumed segments linked to their run's trace / resumed segments | no | the resumed refund linked to the original trace |

---

## Appendix D: Glossary
Every term is defined inline on first use; this table collects them for quick lookup.

| Term | Plain-English meaning | Refund-agent example |
|---|---|---|
| **Run** | One execution from request to outcome, with an id that outlives any worker process | Run 42: one customer's refund |
| **Worker** | The process currently driving a run | The pod or script handling run 42 |
| **Step** | One external interaction (model, tool, human, peer); engines often say *activity* | Calling the payment API |
| **Turn** | One user input and the agent's work until it replies or waits | From the request until "waiting for approval" |
| **Effect** | A real-world change a tool makes outside the agent | Moving 180 EUR; sending an email |
| **Idempotency key** | A unique request identifier that lets a receiver ignore repeats | `run-42:step-5` sent with the payment call |
| **Outcome unknown** | A step found *started* but not *committed* after a crash: it may or may not have happened | Bank moved money, then the worker died before hearing back |
| **Effects ledger** | A count of what really happened in the system of record | Refunds actually recorded by the payment system |
| **Divergence** | Replay asking for a different step or arguments than what the journal recorded | Replay asks to refund 200 EUR where the record says 180 EUR |
| **Lease & fencing token** | A time-limited worker ownership lock plus an increasing number that rejects stale writes | Paused worker A wakes up and cannot record a second refund |
| **Signal** | An external input arriving while a run is parked | The manager's approval click |
| **Compensation** | Undoing earlier finished steps when a later step fails permanently | Reversing a payment if downstream fulfilment fails permanently |

---

## Sources
Product documentation and specifications cited as `[S1]`–`[S56]` across this playbook. Research papers and formal specifications are maintained separately in [durable-execution-references.md](../durable-execution-references.md).

- S1 Dapr, [workflow architecture](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-architecture/)
- S2 Dapr, [workflow features and concepts](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/)
- S3 Dapr, [workflow payload size](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-payload-size/)
- S4 Dapr, [state management overview](https://docs.dapr.io/developing-applications/building-blocks/state-management/state-management-overview/)
- S5 Dapr, [supported state stores](https://docs.dapr.io/reference/components-reference/supported-state-stores/)
- S6 Dapr, [share state](https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-share-state/)
- S7 Dapr, [state query API](https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-state-query-api/) (alpha)
- S8 Dapr, [workflow protocol: state and history](https://docs.dapr.io/contributing/protocol-reference/workflow-protocol/workflow-protocol-state-and-history/)
- S10 Dapr, [metrics overview](https://docs.dapr.io/operations/observability/metrics/metrics-overview/)
- S11 Temporal, [persistence](https://docs.temporal.io/temporal-service/persistence)
- S12 Temporal, [Cloud limits](https://docs.temporal.io/cloud/limits), [workflow execution limits](https://docs.temporal.io/workflow-execution/limits) and [activities](https://docs.temporal.io/activity-definition)
- S13 Temporal, [External Storage](https://docs.temporal.io/external-storage) (public preview)
- S14 Temporal, [replay in the testing suite](https://docs.temporal.io/develop/python/testing-suite#replay)
- S15 Temporal, [observability (Python)](https://docs.temporal.io/develop/python/observability) and [(TypeScript)](https://docs.temporal.io/develop/typescript/observability)
- S16 Temporal, [SDK metrics](https://docs.temporal.io/references/sdk-metrics) and [cluster metrics](https://docs.temporal.io/references/cluster-metrics)
- S17 Restate, [architecture](https://docs.restate.dev/references/architecture)
- S18 Restate, [durable execution](https://docs.restate.dev/concepts/durable_execution)
- S19 DBOS, [system database schema](https://raw.githubusercontent.com/dbos-inc/dbos-transact-py/main/dbos/_schemas/system_database.py)
- S20 DBOS, [architecture](https://docs.dbos.dev/architecture)
- S21 LangGraph, [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers) and Postgres saver source (`libs/checkpoint-postgres`)
- S22 LangGraph, [time travel](https://docs.langchain.com/oss/python/langgraph/use-time-travel)
- S23 Model Context Protocol, [specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/index) and [tasks](https://modelcontextprotocol.io/specification/latest/basic/utilities/tasks)
- S24 A2A, [specification 1.0](https://a2a-protocol.org/latest/specification/)
- S25 IETF, [Idempotency-Key header, draft -08](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)
- S26 OpenTelemetry, [generative AI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai)
- S27 OpenTelemetry, [Kubernetes resource attributes](https://opentelemetry.io/docs/specs/semconv/resource/k8s/), [k8seventsreceiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/receiver/k8seventsreceiver)
- S28 OpenTelemetry, [traces: links](https://opentelemetry.io/docs/concepts/signals/traces/) and [trace API](https://opentelemetry.io/docs/specs/otel/trace/api/)
- S29 S. Khan, [Resume Means Resume](https://arxiv.org/abs/2608.03836), arXiv preprint, Aug 2026
- S30 [ACRFence](https://arxiv.org/abs/2603.20625), arXiv preprint, 2026
- S34 O'Callahan et al., [Engineering Record and Replay for Deployability](https://www.usenix.org/conference/atc17/technical-sessions/presentation/ocallahan), USENIX ATC 2017
- S39 Mohan et al., ARIES, ACM TODS 17(1), 1992; Redis, [persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
- S40 Microsoft, [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
- S43 Kubernetes, [pod termination](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/), [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/), [disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/), [node-pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/); KEDA, [scaling deployments](https://keda.sh/docs/2.21/concepts/scaling-deployments/)
- S44 AAIF, [Introducing Dapr durable execution for Goose](https://aaif.io/blog/introducing-dapr-durable-execution-for-goose)
- S45 Pydantic AI, [durable execution overview](https://pydantic.dev/docs/ai/integrations/durable_execution/overview/)
- S46 Argo Workflows, [retries](https://argo-workflows.readthedocs.io/en/latest/retries/)
- S47 kagent, [runtime and lifecycle](https://github.com/kagent-dev/kagent/blob/main/docs/architecture/runtime-and-lifecycle.md) and [persistence and checkpoints](https://github.com/kagent-dev/kagent/blob/main/docs/architecture/persistence-checkpoints-and-forks.md)
- S48 CNCF, [Cloud native agentic standards](https://www.cncf.io/blog/2026/03/23/cloud-native-agentic-standards/)
- S49 [Certified Kubernetes AI Conformance](https://github.com/cncf/k8s-ai-conformance)
- S50 Dapr Agents, [durable agent source](https://github.com/dapr/dapr-agents/blob/main/dapr_agents/agents/durable.py)
- S51 LangGraph, [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- S52 Dapr, [manage workflows](https://docs.dapr.io/developing-applications/building-blocks/workflow/howto-manage-workflow/)
- S53 Dapr, [arguments and annotations overview](https://docs.dapr.io/reference/arguments-annotations-overview/)
- S54 Dapr, [publish and subscribe overview](https://docs.dapr.io/developing-applications/building-blocks/pubsub/pubsub-overview/)
- S55 Dapr, [building blocks](https://docs.dapr.io/concepts/building-blocks-concept/)
- S56 Dapr, [workflow patterns](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-patterns/)
