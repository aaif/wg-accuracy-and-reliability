# Durable execution for agents: an introduction, best practices and the open gaps

**Status:** working document for the question card [Q-PRD-01](../cards/Q-PRD-01-durable-execution.md), December 2026. It is a tutorial and a guide, not a proposal. **It stops at the gaps.** What to build or standardise to close them is left to the working group. Papers and specifications are in the separate [references](durable-execution-references.md).

**Audience.** Teams that run agents in production and platform teams that host them; people who evaluate agent systems.

**How sure we are.** Facts about products and standards were read in their own documentation or source between 12 November and 8 December 2026, some through automatic page summaries; each source says how it was read ([Sources](#sources)). Statements about what a product does *not* do are hypotheses until a second reviewer confirms them. Parts marked *our inference*, *our recommendation*, *example* or *illustrative* are not facts from a source. Nothing here has been measured by us.

---

## Introduction

### The problem
One example runs through this guide. A **refund agent** reads a customer request, asks a model what to do, looks up the order, asks a human to approve a refund over a limit (the human may answer two days later), issues the refund through a payment system, emails the customer and writes the final answer.

The process running it (the **worker**) can stop at any moment: a crash, a lost machine, a deployment, a scale-down, a timeout. Cloud platforms restart things, but a restarted process starts with empty memory. Here is what happens if the run simply starts again:

| Crash moment | What goes wrong if the run starts again |
|---|---|
| during the second model call | the first model call is paid again |
| while waiting two days for the human | the human is asked again |
| after the payment system took the money, before the agent heard back | the customer is refunded twice |
| between the refund and the email | nothing records the refund: it is paid again, or the customer is never told |

Each row is a different failure: wasted money, a person bothered twice, money paid twice, a customer left in the dark. A retry does not fix any of them, and restarting the pod does not either.

### What durable execution is
**Durable execution** records a run's progress as it goes, at every point where the run touches the outside world. After a crash, another worker reads the record, skips what is done and continues at the first step that has no record. For the refund agent, the record says "model call 1 answered X; the order lookup returned Y; the human approved on day 3". A new worker serves those answers from the record and goes live again at the refund. The software that looks after runs this way is a **durable engine** (§1.4).

### Why it matters now
- **Runs are long and costly, and platforms are unstable by design.** Spot nodes, rolling updates and autoscaling stop workers on purpose. Illustrative arithmetic: a benchmark of 5,000 model calls at $0.02 each costs $100; a crash at call 4,200 with no durability pays about $84 again (§5.1).
- **Agents mostly wait.** The refund agent works for seconds and waits two days. A durable run holds no worker while it waits, so a deployment can scale to zero between events (§1.7).
- **Agents differ from ordinary workflows** in four ways: a model asked again can answer differently; a tool call cut off by a crash has an unknown outcome; state is large; the waits are humans and other agents (§2.2).

### What this guide gives, and what it does not
It gives: the idea and the words (§1), how they map to agents (§2), where durability can attach (§3), what exists (§4), when you need it and what it costs (§5), a checklist of practices for today (§6), a phasing of the work as perspectives (§7), the gaps (§8), and measures you can compute today (appendix).

It does not recommend a product, propose a standard or an architecture, or report measurements. A first sketch of a contract and a data model is being prepared separately, as one way to close some of the gaps; it is not part of this guide.

---

## 1. What durable execution is

### 1.1 The idea: record, skip, continue
**Problem.** The refund agent's worker dies after the human approved. The new worker has nothing.

**Why the obvious answers fall short.** Services survive restarts by keeping state in a database, but a service request is short and forgets everything when it ends. A run is a chain of steps over days, and some steps changed the world. Saving "the conversation so far" is not enough: it does not say whether the refund call in flight went through. Retrying the whole run repeats the effects.

**The idea.** Record the result of each step **before** the run uses it. On recovery, re-run the agent's logic and answer each step from the record; the first step with no record is where the run goes live again.

**On the refund agent.** Crash after the approval: the record holds both model answers, the order and the approval. The new worker serves them, and no model, order service or human is contacted again. The run continues at the refund.

**Cost.** One durable write per step, in the call path, and the record must be stored (§5.2).

### 1.2 Two rules engines rely on
**At least once.** If a worker dies in the middle of a step, the engine cannot know whether the step finished, so it runs the step again. That is safe for "look up order 991". It is not safe for "pay the customer 180": done twice, it pays twice.

**Idempotent** means doing it twice has the same effect as doing it once. "Set the order status to refunded" is idempotent. "Pay the customer 180" is not. To get one effect from a step that may run twice, the caller sends an **idempotency key** (a unique number for this request) and the receiver ignores a second request with the same key. So *exactly once effect* is built from at least once plus a receiver that ignores repeats; it is never given.

**Repeatable logic.** Engines that replay code also require the orchestration code to be **deterministic**: given the same recorded answers, it must ask for the same steps in the same order [S2]. Temporal and Dapr state both rules [S2, S12]; DBOS states that its workflow functions must be deterministic [S20] and that a step can run again after a crash (its step pages, read at search level). Example: if the refund agent's code read the clock ("after 5 pm, email instead of refunding"), a replay the next morning would ask for a different step than the one recorded.

**Limit for agents.** A model call is neither repeatable nor deterministic. It must be recorded and never asked again during replay (§2.2).

### 1.3 Three ways to bring a run back
**Problem.** Three mechanisms are often all called "resume". They keep different things, and only one knows whether the refund happened.

- A **checkpoint** is a saved copy of the run's state at one point.
- A **history** (some engines call it a **journal**) is the ordered record of what each step returned. **Replay** is re-running the logic and answering each step from the history.
- A **response cache** keeps model answers keyed by the request text, and can serve them on any run.

The table compares them; read each row as a question you would ask after a crash.

| | Checkpoint (state) | History replay | Cache replay |
|---|---|---|---|
| Kept | a copy of the state at a position | what each boundary returned, in order | answers keyed by request content |
| Restore work | read the state; no re-compute | re-run the logic, answering boundaries from the record | re-run the logic, answering model calls from the cache |
| Knows whether an effect happened | no | yes | no |
| A changed request | not applicable | detected (a divergence) | a miss: the model is called again |
| Reuse across runs | no | no | yes |
| Storage grows with | state size | number of steps | distinct requests |

A **divergence** is replay asking for a step that differs from the recorded one, for example "refund 200" where the record says "refund 180".

On the refund agent, the difference shows at each crash moment:

| Crash moment | Checkpoint only | History (step level) |
|---|---|---|
| second model call | resumes at the last checkpoint; the call repeats | the finished first call is served from the record; only the cut-off call repeats |
| waiting for the human | resumes waiting; needs a wake-up | the question and any answer are recorded; the wait holds no worker |
| after the payment system took the money | cannot tell; may refund again | the step is found *started but not finished*: outcome unknown; the tool's declared rule decides (repeat with the same key, ask the payment system, ask a human) |
| between refund and email | cannot tell | the refund step is finished in the record; only the email runs |

**Each fails alone.** A checkpoint says *where* the run is, cheaply, but not *what happened* outside. A history says what happened but costs replay time. A cache saves model cost but has no position and no effects: it cannot protect a refund. Systems therefore combine them: restore the latest checkpoint, replay only the records after it, and store each payload once (event sourcing with snapshots is the same idea [S40]). The knob is the checkpoint interval: frequent checkpoints mean little replay but more writes.

### 1.4 Who does what: harness, runtime, engine, store, recorder
**Problem.** "Kubernetes restarts it" is the usual answer to "who resumes the refund agent?". Kubernetes restarts the pod, not the run. Five parts are easy to confuse; each has one job. The table gives each job and what it does for the refund agent.

| Part | Its job | For the refund agent | Examples |
|---|---|---|---|
| **Harness** | the agent's own logic and loop: decides the next step, calls the boundaries; hooks live here | the code that decides "now ask the human" | an agent framework or loop |
| **Runtime** | executes processes: starts, stops, schedules and scales them; sends stop signals; reports node and pod events | Kubernetes running the worker pod and telling it to stop before a drain | Kubernetes, a serverless platform, a plain process manager |
| **Durable engine** | owns runs, wakes them (timers, signals), retries steps | remembers that run 42 is waiting for the human and wakes it when the answer arrives | Temporal, Dapr Workflow, Restate, DBOS |
| **Store** | keeps the data: history, checkpoints, payloads | the database where run 42's record lives | a database, an object store, an engine's own store |
| **Recorder** | writes the record at each boundary, before the result is used | the hook that writes "refund step started" before calling the payment system | a hook in the harness, or the engine's step wrapper |

What the platform and the engines do, from their documentation:
- **Kubernetes manages pods, not runs.** It reschedules lost pods, warns a worker before stopping it (a grace period) and limits how many pods are disrupted at once, but nothing on it saves or restores a run's state [S43]. Autoscalers add or remove replicas without knowing which hold work in flight [S43].
- **Engines sit above it.** Argo Workflows (CNCF graduated) runs a workflow of containers and can retry a whole step [S46]. Dapr Workflow (CNCF graduated) runs in a sidecar, keeps each run's history in a state store, runs each activity at least once and offers durable timers and external events [S1, S2]. Temporal, Restate and DBOS are vendor projects with the same family of guarantees [S12, S17, S18, S20].
- So durable execution is a layer between the application and the platform: the platform keeps workers alive; the engine keeps runs alive.

**Do you need an engine?** Durability has two halves. The **record** (recorder plus store) says what happened and where the run was. The **control** (engine) says who runs it and when it wakes.
- **Record alone** gives resume: a worker started with the run's id restores and continues. Something must start it, by hand or because the platform restarted the pod. Enough for a single machine or a short wait.
- **Control** adds what the record cannot: one owner across replicas (so two workers do not both pay), wake-up on an event or a timer (the approval on day 3), retries, and waits that hold no worker.
- **Many products bundle** the record and the control (Temporal, Dapr: the history sits in a store they manage). Some also bundle the runtime: managed platforms that offer durable functions or workflows as a service (reported in earlier research; not re-verified here). **Plain Kubernetes is not durable for runs**, but it can be made durable by adding an engine, or a small supervisor plus a store.
- The halves can use different products (an engine for control, an object store for payloads), which keeps payloads out of an engine's size-limited history (§4.5).

### 1.5 Boundaries as handles, and the primitives
A **boundary** is a point where a run touches something outside itself: a model, a tool, another agent, a human, a timer. It works like a **file descriptor** in an operating system: the harness never touches the outside directly; it holds a handle and writes a request, reads an answer, or waits for an event. Durable execution then does for an agent what record-and-replay debuggers do for a program: it records the results of the "system calls" that cross the boundary [S34].

The **primitives** are the few operations a harness uses on a handle. The table says what each records, with the refund step that uses it.

| Primitive | Like in an operating system | What is recorded | Refund agent |
|---|---|---|---|
| `call(boundary, request)` | a blocking system call | request digest and the result | a model call; the order lookup; the payment |
| `wait(boundary)` | read or poll on a handle | the event that arrived | the human's approval |
| `timer(duration)` | a timer | the wake-up | "remind the approver after 24 hours" |
| `clock`, `random`, `new_id` | clock and random system calls | the value, so replay returns the same one | the refund's reference number |
| `spawn(child)` | fork | the child run's id and result | a sub-agent that drafts the email |
| `send(peer, message)` | write to a handle | the message and its id | "pay 180" to a separate payments agent |

A **request digest** is a short fingerprint of the request, used to check that replay asks the same thing. Events matter as much as calls: most of an agent's time is spent waiting on a handle, and what wakes it is an event.

### 1.6 What a run leaves behind, and who looks after it
A run produces several kinds of data. They differ in what they are for, who writes them and who looks after them.

| Data | What it is | Needed for | Written by | Looked after by |
|---|---|---|---|---|
| Definition | the agent's specification and tool declarations at start | resume on the same logic; replay | start | store (by reference) |
| Run and control data | run id, status, owner and lease, signals, timers, child links | ownership, wake, retries | engine | engine |
| History | one record per boundary crossing | resume without repeating steps; replay; audit | recorder | store |
| State (checkpoint) | the harness's working state: conversation, state-machine state, extension state (budget counters, pending approvals, queued user instructions, tool state), inboxes | quick restore | harness | store |
| Payloads | request and result bodies, state chunks | everything above, by reference | recorder, harness | store (once, by content hash) |
| Reusable derived data | response cache, summaries, indexes | saving cost across runs | harness, cache | store |
| External memory | long-term memory, files, vector stores | the agent's knowledge | harness | its own system |
| Telemetry | events, traces, metrics | operations, debugging | harness, engine, platform | observability stack |
| Secrets | credentials | never stored in the record | | a secret manager |

Example: for the refund agent, "run 42 waits for approval, wakes at the latest on day 4" is control data; "the order lookup returned order 991, 180 euros" is history; the conversation is state; the payment system's API key is a secret and never enters the record. The runtime holds no run data. History, state and cache all point at the same payloads, so a payload is stored once. The draft contract (§9) gives the model in detail.

### 1.7 Two values: reliability on an unstable platform, and waiting for free
- **Reliability.** Platforms are unstable by design: spot and preemptible nodes, rolling updates, drains, autoscaling. A run that lasts hours or costs real money (a benchmark of thousands of calls) must continue through them without repaying finished work or repeating finished effects.
- **Efficiency.** Agents spend most of their wall-clock time waiting: for models, tools, humans and other agents (our observation; the wait-cost measure in the appendix lets you check it). A durable run holds no worker while it waits. If something outside the worker holds the timers and events and starts a worker when one arrives (an engine, or an event-driven autoscaler plus a store; KEDA's documentation says it can scale a deployment to zero when no messages are pending and back up from zero when they arrive [S43]), a deployment can **scale to zero** between events. Cost falls to the worker-seconds actually used. Illustrative arithmetic: 1,000 refund runs each waiting two days for approval hold 1,000 workers for two days if each wait blocks a process; with durable waits they hold none until an answer arrives.
- **Reactive agents.** This is the same idea as an agent that acts when an event arrives (a message, a webhook, a human reply) instead of idling in a process. Durable execution gives such an agent a history and a state to wake up with.
- **Caveat.** Scale to zero needs a wake-up and a start path; not every engine's workers can scale to zero (not verified per product).

### 1.8 The words, in one place
Every term is defined where it first appears; this table collects them, with the refund meaning.

| Word | Meaning | Refund agent |
|---|---|---|
| run | one execution from a request to an outcome, with an id that outlives any process | run 42: one customer's refund |
| worker | the process that currently drives a run | the pod handling run 42 today |
| step | one interaction with the outside world (engines say *activity*) | the payment call |
| turn | one user input and the agent's work until it answers or waits | from the request to "waiting for approval" |
| lease, fencing token | a time-limited claim that a worker owns a run, and a number that grows with each new claim, so a paused old owner's writes are refused | worker A paused, worker B took over with a higher number; A wakes and cannot record a second refund |
| outcome unknown | the worker crashed during an effect and does not know whether it happened | the payment system took the money; the reply was lost |
| effect | a change a tool makes in the world | money moved; an email sent |
| signal | an input that arrives while the run waits | the approval |

## 2. How it maps to agents

### 2.1 The mapping
Ordinary workflow engines already have a word for every part of an agent run. Read the table left to right: the engine's term, what it is in an agent, and the refund case.

| Ordinary workflow | Agent run | Refund agent |
|---|---|---|
| activity | a model call; a tool call; a call to another agent | ask the model; pay; email |
| signal, external event | a human answer; a user input or steering; a peer's reply | the approval |
| timer | a wait for a human or a scheduled wake | the approval deadline |
| history | the trajectory: prompts, answers, tool results | everything the run saw |
| workflow code (deterministic) | the agent's own logic between calls: plan, choose a tool, assemble context | "if the amount is over the limit, ask a human" |
| child workflow | a delegated or spawned agent | the email-drafting sub-agent |
| versioning | a changed model, prompt or tool schema under in-flight runs | a new prompt deployed while run 42 waits |

### 2.2 What is different
1. **A model call is not repeatable.** Asked again, the answer can differ. A replayed run must return the *recorded* answer, and the agent's logic between calls must make the same decisions from the same inputs, or replay asks for a step that is not the next recorded one. Prompts that include clocks, tool lists in dictionary order or file reads break this quietly. *Example:* the refund agent's prompt includes today's date; on replay the prompt differs, so a cache keyed by the prompt misses and the model may now decide "refund 200".
2. **A restored agent may ask for a different request** at the same step than before the crash. A retry protection that assumes the request is identical (a key derived from the content) is then defeated [S30]. *Example:* "refund 180" becomes "refund 180 plus a 20 goodwill credit"; a key computed from the text is new, so the payment system pays again.
3. **The outcome of a tool call in flight is unknown**, and no protocol we checked requires a receiver to treat a repeated request as the same request (§4.4). At least once is the wrong default for a refund.
4. **The long waits are humans and other agents**, not timers. An answer can arrive after the run has moved to another worker, or arrive twice. A peer's reply can be lost when either side dies. *Example:* the approver clicks "approve" twice; the run must apply it once.
5. **State is large and grows.** A conversation is append-only; saving it whole at every step costs the square of its length.
6. **Prompts and answers become stored data**, which raises privacy and retention questions that ordinary workflow payloads often do not. *Example:* the customer's name, order and complaint now sit in the store.
7. **Correctness is not completion.** A run that completes after a restart can still have a wrong outcome (a duplicate effect, a different path). The measure that matters is whether the outcome is right: one refund and one email, not "the run finished".
8. **Teams of agents** exchange messages; a consistent restore needs the messages in flight, not only each agent's state. *Example:* if the refund is split between a triage agent and a payments agent, a "pay 180" message in flight must be neither lost nor processed twice.

### 2.3 What can be reused, and what cannot
Most of the machinery exists; a few of its assumptions do not hold for agents.

| Reusable as is | Not reusable as is (and why, on the refund agent) |
|---|---|
| the **engines**: durable timers, signals and external events, retries with backoff, child runs, history, versioning markers and, in some, replay tooling (a Temporal replayer [S14]; Dapr's `workflow rerun` command, which starts a new instance from a chosen history event [S52]) | the assumption that activity code is deterministic or repeatable: the model call is neither |
| the **practice of idempotency**: keys, receivers that ignore repeats, reconciliation by asking the receiver | at least once as a default for effects: it refunds twice |
| **event sourcing with snapshots** [S40]; **write-ahead log plus snapshot** recovery [S39] | per-pod health as a proxy for run health: the pod is healthy while run 42 is stuck |
| **Kubernetes mechanics**: grace periods, disruption budgets, readiness, autoscaling signals [S43] | request-content keys as the only protection: a changed request gets a new key (§2.2 item 2) |
| **fault injection tools** (Chaos Mesh, Litmus, Toxiproxy); **observability stacks** (OpenTelemetry), with the limits in §4.6; **sagas** for compensation where it applies | standard telemetry as a way to see one run across pod, engine and agent (§4.6) |

### 2.4 Where it fits in the lifecycle
D2 [§6](../06-evaluation-across-the-lifecycle.md) names five stages. Durable execution matters most in deployment, operations and recovery. The same record that makes recovery possible also makes development cheaper: a failed run can be replayed offline. The table gives, per stage, the job, a refund or benchmark example, the tools, and what to look at.

| Stage (D2 §6) | What durable execution is for | Example (refund agent, 5,000-call benchmark) | What it uses | What to look at |
|---|---|---|---|---|
| Research and selection | choose a level and an engine or framework from the cost of a crash and the cost of protection (§5) | decide step level for the benchmark, turn level for the refund desk | the guide in §5; engine and framework documentation | cost of a crash versus overhead |
| Development and integration | declare how safe each tool is to repeat; make the agent's own logic repeatable; **debug by replay** | replay a failed run offline, every boundary answered from the record, no model, tool or human contacted; step through it or rewind to step 12 | recorded runs; a replay tool (a Temporal replayer, LangGraph time travel [S14, S22]) | divergences; steps replayed |
| Pre-production validation | **fault injection** and regression | kill a worker mid-step, drain a node, partition a worker, roll out a new version; compare the effects ledger with the crash-free run | fault injection tools; an effects ledger; recorded runs as regression tests | run survival; duplicate effects; time to safe state |
| Deployment and operations | resume after pod loss, rolling update, scale-in; waits that hold no worker | a pod is replaced at call 4,200 and the run continues; 1,000 runs wait for approval with zero workers | the engine; aligned shutdown budgets; scaling signals | run survival; drain success; wait cost; trace join coverage |
| Recovery and improvement | resolve an unknown outcome; rerun from a step; turn incidents into tests | the refund call was cut off: ask the payment system by key, record the answer, continue; save the incident run as a regression test | outcome-unknown rule per tool; rerun from a step; recorded runs | unknown-outcome rate and resolution; divergence rate |

An **effects ledger** is a count of what really happened in the world (refunds actually paid, emails actually sent), kept by the system of record. It is the only honest way to count duplicates.

## 3. Where durability can attach, and how deep it can see
**Problem.** You already have a refund agent written in some framework. Where do you put the recorder? A system can only protect what it can see, so the choice sets what is protected.

**Why one place is not obviously right.** The outermost place needs no code change but sees little. The deepest place sees everything but means rewriting the agent for one engine.

Four places exist. The first table says how each works and what it sees; the second compares them on cost and coverage.

| Way | How it works | Sees | Cannot | Examples |
|---|---|---|---|---|
| **A. Treat the whole agent as one step** | the engine runs the unmodified agent for a turn and records the turn's result | turn start and end | anything inside the turn | a published Goose agent made durable per conversation turn on Dapr [S44] |
| **B. Hook the harness's own call points** | the agent harness exposes points for model calls, tool calls, inputs and waits; a recorder sits there | every boundary and input, whatever protocol is below | nothing, if the harness exposes the points; but needs its cooperation | framework persistence at node level (LangGraph checkpointers [S21]); harnesses with middleware |
| **C. Let the engine own the loop** | the loop is rewritten as the engine's workflow; each model or tool call is an engine step | every boundary, in the engine's terms | portability: one rewrite per framework per engine | Dapr Agents (model calls as workflow activities [S1]); frameworks running on Temporal, Restate, DBOS or Dapr [S14, S18] |
| **D. Proxy or gateway** in front of model and tool servers | traffic is recorded where it passes | requests and responses (our inference) | user inputs, human answers, which step a call belongs to, resuming the agent | LLM and tool gateways (not examined) |

| | A | B | C | D |
|---|---|---|---|---|
| Needs changes to the agent | no | harness must expose points | yes (rewrite) | no |
| Protects effects inside a turn | no | yes | yes | partly |
| Covers inputs and humans | at turn edges | yes | yes | no |
| Works across frameworks | yes | one contract, many harnesses | no | yes |
| Cost per step | none | one write | one engine round trip | one hop |
| Resumes the agent | yes | yes | yes | no |

**On the refund agent** (*our inference*). With A, a crash between the refund and the email redoes the whole turn, so the refund repeats unless the payment system honours a key. With B or C, the refund step is in the record, so only the email runs. With D, the gateway sees the payment request but does not know it is the payment step (turn 2, step 1) of run 42, and it cannot restart the agent.

**Limit.** This sets the ladder in §7: A reaches turn level; B and C reach step level (C for one engine only); D alone cannot give a resumable run.

## 4. Landscape
What exists, by kind, taken from the cited documentation; a product's own claims are quoted as its claims. Each subsection answers one question about the refund agent: which engine or framework resumes it, what the platform does, whether the payment call is protected on the wire, where the record lives, whether you can see what happened, and how anyone has tested it.

### 4.1 Engines
Read the middle column as "how would this engine bring run 42 back".

| Engine | How it resumes | Notes |
|---|---|---|
| Temporal | replays deterministic code against a recorded event history | activities may run more than once and should be idempotent; payload and history limits; External Storage for large payloads (public preview) [S12, S13] |
| Dapr Workflow (CNCF) | replays deterministic code against a history kept in a state store; activities at least once | durable timers, events, child workflows; history size bound by the sidecar body limit; history format internal [S1, S2, S3, S8] |
| Restate | journals each step; replays the journal | log-based storage [S17, S18] |
| DBOS | checkpoints each step's output in Postgres | steps may run more than once [S19, S20] |
| Argo Workflows (CNCF) | re-runs a failed step (container) | not a replay engine [S46] |

All five may run a step twice, so the payment step needs a key or a declared rule in every one of them.

### 4.2 Agent frameworks and harnesses
Read the last column as "what happens to the call that was in flight".

| Framework | Persistence | Resume behaviour |
|---|---|---|
| LangGraph | checkpointers save graph state per thread | a node resumes from its beginning, re-running its model and API calls (checkpointers and interrupts pages); side effects before an interrupt should be idempotent; replay and fork from a past checkpoint [S21, S22, S51] |
| Dapr Agents | engine-owned loop | model calls run as workflow activities [S50] |
| Pydantic AI | supports several engines | one framework on one engine is the documented pattern [S45] |
| kagent | snapshot and revert | restores the last durable snapshot without replaying the input; nothing retries the interrupted turn (an `automaticRecovery` session setting, off by default, can start the restore itself) [S47, runtime page] |
| Goose on Dapr (a demo) | turn as one activity | finished turns kept, interrupted turn continues; effects inside need the application's safeguards [S44] |
| AutoGen, CrewAI, LangChain, LlamaIndex | their own | not examined here; a measured study exists for several [S29] |

*Example:* if the refund call sits inside a LangGraph node with other calls, a resume re-runs the whole node, refund included.

### 4.3 Platform
Kubernetes (pod lifecycle, disruptions, eviction), KEDA (event-driven autoscaling), Kueue (batch admission and preemption): none knows about runs [S43]. CNCF's agentic standards post and the Kubernetes AI conformance programme mention agentic workloads; we found no requirement on checkpointing, resume or graceful termination [S48, S49]. For the refund agent: Kubernetes will replace the pod, but nothing in it knows that run 42 was in the middle of a payment.

### 4.4 Protocols
**Problem.** The payment reply was lost. Can the agent send the request again safely? Only if the protocol or the receiver promises to ignore a repeat. The table asks three questions per protocol: can the client send a key, does the specification require the server to treat a repeat as the same request, and can the client read the result of a call that was in flight.

| Protocol | A client key | Repeat safe by the spec | Re-read an in-flight result |
|---|---|---|---|
| MCP (2026-07-28) | no field; a key in `_meta` is allowed (a prefix whose second label is `modelcontextprotocol` or `mcp` is reserved; `progressToken`, `traceparent`, `tracestate`, `baggage` are reserved names) | no idempotency or dedup text found on the basic, transports and tools pages | MCP tasks (server-issued task id) were in the 2025-11-25 revision; in 2026-07-28 no tasks page exists at the core path and the extension was not read; earlier stream resumption was removed in this revision [S23] |
| A2A 1.0 | `messageId`, client-set (task ids are server-generated; a context id may be generated by the agent or supplied by the client) | send "MAY be idempotent"; agents "may" use `messageId` to detect duplicates; never required | yes once a task exists [S24] |
| SLIM (draft) | session and message ids | unverified | unverified |
| OpenAI | none documented for the request | unverified | background Responses by id; synchronous: no |
| Anthropic, Gemini (synchronous) | none documented | unverified | no or unverified; their batch APIs can be retrieved by id |
| HTTP `Idempotency-Key` (IETF draft -08) | yes | servers SHOULD return the first outcome, 409 while in flight, 422 for a different payload [S25] | not its purpose |

**No protocol requires a receiver to treat a repeated request as the same request.** If the refund agent sends "refund 180" twice because a reply was lost, no standard makes the payment system pay once. Some servers do (payment APIs with an idempotency header); an Internet-Draft describes one header with "should" wording; the agent protocols leave it to the application. A key is therefore a hint a receiver may honour, never a guarantee.

### 4.5 Storage
**Problem.** Run 42's record must live somewhere that survives the worker, holds large payloads (a long conversation), and stops two workers from overwriting each other. The table says, per system, where the history lives, how large payloads are handled, what tool it gives against concurrent writers, and whether the application can keep its own data next to it.

| System | Where history lives | Large payloads | Concurrency primitive offered | App can store its own blobs in the same store |
|---|---|---|---|---|
| Dapr workflow | actor state store (Redis, PostgreSQL, MySQL, SQLite and others), one key per event, layout documented as internal [S1, S8] | inline up to the sidecar body limit (4 MiB); the docs recommend references [S3] | ETag and transactions on stores that support them [S4, S5] | yes, through the state API, with an app-id key prefix [S4, S6] |
| Temporal | Cassandra, PostgreSQL, MySQL (SQLite for development) [S11] | 2 MB maximum payload for a single request (Cloud limits page); history limit 51,200 events or 50 MB (workflow execution limits page); External Storage in public preview [S12, S13] | none offered to the app | no |
| Restate | replicated log with an embedded store per partition [S17] | no mechanism found | none offered to the app | unverified |
| DBOS | Postgres tables [S19] | text columns; guidance: object store plus a reference [S20] | Postgres transactions (internal) | yes if the same Postgres is used |
| LangGraph (Postgres) | checkpoints, writes and blobs tables | blobs per (channel, version), deduplicated across checkpoints [S21] | upsert; no etag, no lease | yes |

Findings: Dapr's key-value API has no key-prefix listing and no value-size limits stated in its own documentation [S4, S5, S7]; an engine's history is not the application's checkpoint (it holds step inputs and outputs and its layout carries no stability promise) [S1, S8]; large payloads by reference is already common advice [S3, S13, S20]; only LangGraph's saver deduplicates payloads (by version, not by content) [S21]; no engine stores payloads by content hash (a name computed from the bytes, so equal payloads are stored once).

### 4.6 Observability: what can and cannot be answered today
**Problem.** After the crash, the operator wants to know: did run 42 survive, did it pay twice, how long did it take? The table lists those questions and whether standard telemetry from the platform, the engine and the agent harness answers them.

| Question after an interruption | Answerable with standard telemetry? | What is missing |
|---|---|---|
| Did the run survive? | partly | pod restarts are visible; engine counters are aggregate; no run-level signal, no run id on pod telemetry |
| How long to recover? | partly | pod restart gap and engine latency exist, per type or queue, not per run |
| Resumed in the right place? | no | the generative-AI conventions have no resume, checkpoint, step or replay attribute |
| Was an effect repeated? | partly | no standard attempt or idempotency attribute; tool call id is optional and provider-supplied; model spans fold retries |
| One interruption or many? | partly | restarts are counted per container, not per run |
| Join pod events with agent spans? | no | the pod uid as a resource attribute is the only join key and the application must set it |
| Join engine and agent traces? | partly | Temporal's TypeScript tracing carries trace context through Continue-As-New runs, child workflows and activities (Python not checked) [S15]; Dapr gives activity code none; no run id shared across layers |

Sources: [S10, S15, S16, S26, S27, S28]. The generative-AI conventions are in development status; OpenTelemetry says nothing specific about spans lasting hours or days; links are its documented way to connect later work to earlier work; persisting trace context across a restart is left to the application; Dapr and Temporal workflow metrics carry no run id. A workaround exists (a custom run-id attribute, a pod label, span links) but it is not a standard.

### 4.7 Evaluation
No public benchmark for run survival on production engines was found. Fault injection tools can create the failures (Chaos Mesh, Litmus, Toxiproxy). One preprint tests several agent frameworks with crash injection against a six-property resume contract and reports violations [S29]; it discusses durable-execution engines in its related work but does not probe or compare them, and it has no unknown-outcome state (an effect whose acknowledgement is lost counts as fired; effect idempotency is outside its contract) [S29]. In refund terms, the third crash moment (the payment went through, the reply was lost) is not one of its cases.

### 4.8 Where systems sit on the ladder (our reading of their documentation)
Each row places a system on the ladder of §7.2, with the reason.

| System | Level reached (§7) | Why |
|---|---|---|
| Goose on Dapr (demo) | turn level | one activity per turn; effects inside need safeguards [S44] |
| kagent | below turn level | snapshot and revert, no retry of the interrupted turn [S47] |
| LangGraph | between turn and step level | resume at a node boundary; calls inside the node repeat [S21] |
| Dapr Agents, Temporal, Restate, DBOS (for their own steps) | step level, at least once | steps recorded; effects left to application keys [S1, S12, S18, S20] |
| any of them across pod, engine and sidecar | not at the cluster level | shutdown budgets and retries are not aligned across layers (§8, G3) |
| any of them for a group of agents | not at the team level | child workflows exist; a consistent cut of agents with messages in flight was not found |

## 5. A guide: when you need it, when you do not

### 5.1 When do you need it?
**Problem.** Durability has a cost (§5.2). Paying it for every run is waste; skipping it for the refund agent is a double payment. Two examples set the poles.

- **The refund agent needs it.** It moves money, waits two days for a human, and calls a model more than once. Three of its four crash moments cost money or trust.
- **A quick chat answer does not** (*example*). "What are your opening hours?" takes two seconds, reads one page and changes nothing. If the worker dies, the user asks again. Recording it costs more than losing it.

The table generalises: find the row that matches your runs.

| If your runs... | Then durable execution is... | Level to aim for |
|---|---|---|
| last seconds, can be retyped, have no effects | not needed | none |
| last minutes to hours and cost real money in model calls | worth it | turn or step level |
| change the world (money, records, messages) | needed, with effect declarations | step level |
| wait for humans for hours or days | needed for the waits | any level with durable waits |
| are a benchmark of thousands of calls | worth it: a late crash is costly, the record is small beside the spend | step level |
| run in many pods that are replaced during the run (rolling updates, drains, spot instances) | needed | step level plus aligned shutdown |
| are teams of agents exchanging messages | needed for the messages | team level (not available off the shelf) |

Illustrative arithmetic, not a measurement: a benchmark of 5,000 model calls at $0.02 each costs $100. A crash at call 4,200 with no durability re-pays about $84. At turn level (10 calls per task) it re-pays at most about $0.20. At step level at most one call.

### 5.2 What it costs
Each row is a cost you take on, where it shows, how to measure it, and what it means for the refund agent.

| Cost | Where it shows | How to measure | On the refund agent |
|---|---|---|---|
| latency | one durable write per step, in the call path | added milliseconds per step, p50 and p99 | about seven writes per run (illustrative); small beside a two-day wait |
| storage | history, checkpoints, payloads | bytes per run; stored bytes over unique bytes | prompts, answers and the conversation per run |
| a repeatability rule | the agent's own logic must make the same decisions from the same inputs | divergences per 1,000 resumes | no reading the clock to choose "refund or email" |
| complexity | more states, more failure modes, more things to test | number of fault scenarios to pass | a payment that is "started but not finished" must be handled |
| privacy | prompts and answers are stored | what is kept, for how long, and who can read it | the customer's complaint and order sit in the store |
| lock-in | engine history formats and limits | whether the record can be exported | can run 42 be moved to another engine? |

### 5.3 You may already have part of it
**Problem.** Teams often think they have durability because they have one of its pieces. Each row below is something you may already run, what it gives for free, what it leaves uncovered, and when it is enough.

| You already have... | You get for free | Not covered | Enough when |
|---|---|---|---|
| **A response cache** (replay of model answers by request) | no re-paying for identical model calls on a rerun | position, effects, humans, waits; a changed request is a miss | runs are read-only and a rerun from the start is acceptable |
| **Manual checkpoints and resume** (save and load state) | pause and resume on purpose; rewind and what-if | surviving a crash you did not choose; knowing whether the call in flight took effect | a person decides when to resume and effects are idempotent |
| **Retries with backoff and a circuit breaker** | recovery from transient provider or tool errors inside a step | a crashed worker; a repeat of an effect | the only failures are transient errors |
| **A message queue with acknowledgements** | a unit of work is not lost; redelivery after a crash | order of steps inside the unit; recording results; waits of days | the work is one short unit |
| **Kubernetes restart policies, Jobs, deployments** | a lost pod is replaced | any run state; resuming rather than restarting | restarting from zero is cheap |
| **Autoscaling and scale to zero** | cost control | in-flight work on a removed replica | runs are short or restartable |
| **Idempotent tools and receivers** | repeats are harmless | recovery of progress; model cost | combined with a checkpoint, often enough |
| **Event sourcing with snapshots** | exactly the history-plus-checkpoint pattern | agent-specific parts (unknown outcome, regenerated requests, humans) | you can build the agent boundaries on top |
| **Tracing and logging** | evidence of what happened | recovery | you only need an audit trail |

*Example:* the refund agent with a response cache and Kubernetes restarts. A crash between the refund and the email restarts the run; the model answers come from the cache if the prompts are identical, the human is asked again, and the refund is paid again.

A useful rule: **count what a crash costs you** (repaid model calls, repeated effects, lost waits, humans asked twice). If the answer is small, use what you have. If it is large, add the missing piece, not everything.

### 5.4 When not to use it, and what to use instead
- **Short interactive chats:** the user can retype; use retries only.
- **Cheap, read-only exploration:** restart from the beginning.
- **Runs whose effects are all naturally idempotent and short:** a checkpoint plus retries may be enough.
- **A tool whose receiver cannot ignore repeats and cannot be asked:** do not hide it behind a retry. Mark it unsafe: on a crash, stop and ask a human, or tell the model the outcome is unknown. Keep the rest of the run durable. *Example:* a payment system with no key and no "did you pay?" query.
- **When the agent's own logic cannot be made repeatable:** turn level (restart the turn) is safer than step-level replay that will diverge.

## 6. Best practices with what exists today
A checklist, grouped by topic. For each practice, the middle column is what goes wrong on the refund agent without it. The last column says whether the practice is established (with a source) or *our recommendation*.

### 6.1 Tools and effects
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 1 | **Make effects idempotent or keyed.** Send a unique key; have the receiver ignore repeats. *Cost:* the receiver must support it. | a retried payment step pays 180 twice | engines run steps at least once and recommend idempotent activities [S2] |
| 2 | **Declare how safe each tool is to repeat**: pure, read-only, idempotent, idempotent by key, can be asked ("reconcilable"), or unsafe. **Default an undeclared tool to unsafe.** Reason: a wrong "unsafe" costs one human question; a wrong "safe" costs a double payment. | recovery cannot tell the order lookup (repeat freely) from the payment (never repeat blindly) | our recommendation |
| 3 | **Derive the key from the step's position (run and step), not from the request content.** Reason: the position is the same before and after the crash even if the model rewrites the request; the content is not. | a restored run asks "refund 180 plus 20 credit"; a content key is new and the payment system pays again | our recommendation, motivated by [S30] |
| 4 | **Keep an effects ledger** in the system of record, so you can count what really happened. | you cannot tell whether "refunds paid: 2" was a bug or two customers | our recommendation |
| 5 | **Never retry an unsafe tool silently.** After a crash, stop and ask, or tell the model the outcome is unknown. | the agent retries a payment system that cannot ignore repeats | our recommendation |
| 6 | **If a callee returns a handle you can read again** (an MCP task id, an A2A task id, a background response id), record it as soon as you get it, so recovery can re-read the call instead of repeating it [S23, S24]. | recovery cannot ask "how did task T end?" and must choose between paying again and giving up | our recommendation |

### 6.2 Retries
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 7 | **One owner of retries per boundary.** The harness, engine, framework and platform each retry; decide which layer retries, and turn the others off. | 3 framework retries × 3 engine retries = 9 payment attempts (illustrative) | our recommendation |
| 8 | **Record only the final outcome** of a step, after retries; never record a transient error as the step's result. | a one-second timeout is recorded as "payment failed" and replayed forever | our recommendation |
| 9 | **Bound crash loops.** After N restarts without progress, fail the step visibly. | a payment that crashes the worker restarts it all night | our recommendation |

### 6.3 Repeatability of your own logic
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 10 | **Take time, randomness and new ids from the engine's deterministic sources**, not from the standard library. | replay generates a new refund reference and no longer matches the record | established [S2] |
| 11 | **Sort anything unordered** (sets, dictionaries built from external data) before it can influence a decision; some languages randomise string hashing per process, so a set of strings iterates differently after a restart. | the tool list reaches the model in a new order after the restart, and the prompt no longer matches | our recommendation |
| 12 | **Order parallel results by a stable key** (the model's tool-call id), not by completion time. | the order lookup and the policy lookup finish in the other order on replay | our recommendation |
| 13 | **Record decisions that depend on something you cannot replay** (a judge model, a policy service, a retriever over a changing index). | the refund limit changed overnight; replay now wants approval for a different amount | our recommendation |
| 14 | **Test repeatability:** replay recorded runs in two processes with different hash seeds and a shifted clock. | the problems in 10 to 13 are found in production | our recommendation |

### 6.4 State and payloads
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 15 | **Keep large payloads out of the engine's history; store references.** | an attached invoice pushes the history over the engine's limit | established [S3, S13, S20] |
| 16 | **Do not rely on an engine's history as your only record or your checkpoint**: it holds step inputs and outputs, its layout is internal, and it is bounded. | you cannot export run 42 or rebuild its conversation outside the engine | established [S1, S3, S8] |
| 17 | **Save the agent's memory and conversation yourself** (the engine does not), and checkpoint right after expensive local computation, or record its result as a step. | the restored worker has the step results but not the conversation | established [S1] |
| 18 | **Store each payload once**; point to it from checkpoint, history and cache. | the same long answer is stored three times | our recommendation |

### 6.5 Waits and humans
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 19 | **Wait with signals and timers, not with a blocked worker.** | a worker sits idle for two days per refund | established [S2] |
| 20 | **Give every input an id and ignore repeats**; reject the same id with a different payload. | the approver clicks twice and the run applies two approvals | our recommendation |
| 21 | **Bind an approval to the exact step it approves** and record who approved. Do not auto-approve in production. | an approval for "refund 180" is applied to a replayed "refund 200" | our recommendation |
| 22 | **Put a timeout on every human wait,** with an explicit outcome (escalate, fail, reject). | the approver is on holiday and run 42 waits forever | our recommendation |

### 6.6 Platform
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 23 | **Let shutdown budgets nest:** the time a step needs to finish ≤ the engine's drain time < the platform's grace period. On Kubernetes, check the pod's `terminationGracePeriodSeconds` against the sidecar and engine settings. | the pod is killed at 30 seconds while the engine still waits for the payment call | our recommendation; the disagreement between layers is documented per product [S43] |
| 24 | **Handle the stop signal:** finish or hand over the step in flight. | a drain cuts the payment off and creates an unknown outcome | our recommendation |
| 25 | **Use disruption budgets** to limit how many workers are taken down at once (they cover voluntary disruptions only), and do not assume eviction and out-of-memory kills are graceful. | a node drain stops every refund worker at once | established [S43] |
| 26 | **Do not scale in blindly while runs are in flight;** prefer scaling signals that reflect queued or waiting runs. | scale-in removes the replica that was mid-payment | our recommendation |

### 6.7 Versioning
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 27 | **Pin a run to the version it started with**, or mark code changes with the engine's versioning markers, so in-flight runs do not replay against changed code. A changed model, prompt or tool schema under in-flight runs is not covered by engines' versioning (gap G11). | a new prompt ships while run 42 waits; on wake-up its replay no longer matches the record | established for code [S2]; prompts and models are a gap |

### 6.8 Testing and measuring
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 28 | **Kill a worker during a step, and during a wait,** in a reference run, and check the ledger. Use a fault injection tool to do it. | the double refund is first seen by a customer | our recommendation |
| 29 | **Measure what a crash costs:** runs that survive, time to resume, repeated model calls, duplicate effects. §5.2 lists the cost side. | you cannot say whether durability is worth its cost | our recommendation |
| 30 | **Test the unhappy platform paths:** a drain, a rolling update, a scale-in. | the refund works after a kill but not after a drain | our recommendation |

### 6.9 Observability
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 31 | **Put one run id on every span, log and pod label,** and link each resumed piece of work to the original (span links). A workaround for the missing convention (§4.6). | the pod restart and run 42's traces cannot be joined | established mechanism [S28]; the use is our recommendation |
| 32 | **Count attempts and restarts per run,** not only per container. | "container restarted 3 times" does not say which run paid twice | our recommendation |

### 6.10 Security and privacy
| # | Practice | Without it, on the refund agent | Basis |
|---|---|---|---|
| 33 | **Never store a credential in the record;** store a reference to the principal and re-acquire credentials on resume. | the payment system's key sits in every copy of the history | our recommendation |
| 34 | **Decide what prompts and answers are kept, for how long, and encrypt them.** | the customer's complaint is kept forever, readable by anyone with store access | one engine documents a payload codec for this [S13] |

### 6.11 Anti-patterns
Each is the opposite of a practice above: treating a response cache as durability (§5.3); stacking two engines, or an engine and a framework that both retry (7); a key derived from request content as the only protection (3); auto-retrying an unsafe tool (5); large payloads in engine history (15); assuming a graceful stop (24, 25); a human wait that holds a worker (19).

## 7. Perspectives: the phasing and the agenda
The [card](../cards/Q-PRD-01-durable-execution.md) summarises the ladder and the gaps in one table; this section is the reasoning behind it, offered as perspectives for the working group. It says how the levels were derived, what each level does at each refund crash moment, in what order to work, and what can be seen about performance at each level. Each level has one gap above it (G1 to G6, in ladder order); the other gaps (G7 to G12) are cross-cutting and matter at every level.

### 7.1 Method: how the ladder was derived
**Problem.** "Is this system durable?" has no yes-or-no answer: the refund agent on a turn-level system keeps the approval but can pay twice. We need steps that each add one guarantee and can each be tested.

The ladder is not a roadmap for one product. It is derived from six criteria, applied to the four ways to attach (§3) and to what the survey found. Each criterion is stated with what it means for the order, and a refund example.

| # | Criterion | What it means for the order | Refund example |
|---|---|---|---|
| C1 | **Depth of visibility.** A system can only protect what it can see. | Levels increase in how much of a run is visible: nothing, the turn, the step, the cluster, the team. | a system that sees only turn ends cannot tell whether the refund inside the turn happened; one that sees each step can |
| C2 | **Independent value.** A level must give a user something new without needing a later level. | You can stop at any level and still have gained. | stopping at L1 already stops the human being asked twice, even though the refund may repeat |
| C3 | **Testability.** Each level has its own fault scenario and its own metric. | A level is reached only when its test passes and its metric is measured; the test comes before the claim. | L2 is claimed only when "kill the worker after the payment system took the money" ends with one refund on the ledger |
| C4 | **Risk order.** Cheap and broad before deep and specific. | Wrapping any agent comes before hooking a harness; hooking comes before engine-specific rewrites. | wrapping the refund agent as one step per turn needs no change to its code; rewriting its loop for one engine costs the most |
| C5 | **Dependency.** A level relies on guarantees of the earlier ones. | One owner per run before step records; step records before a consistent restore of a group. | step records do not help if two workers both resume run 42 and both pay |
| C6 | **Gap-bounded.** Each level ends where a gap appears that more of the same work cannot close and that needs another kind of work (a practice, a tool, a standard, a measure). | Each level stops at a named gap, so the agenda follows the gaps. | turn-level work cannot see inside the turn, so the double refund (G2) needs step records and an unknown-outcome rule, not a better turn wrapper |

Evidence for the order: the systems found sit at turn level (demo on Dapr), between turn and step level (LangGraph), and at step level for their own steps (engines and engine-owned agent frameworks) (§4.8); none was found at the cluster or team level.

### 7.2 The ladder: what each level means, and the gap above it
A **level** is a guarantee about what happens when a worker is lost. The **gap above a level** is what stops it from offering the next guarantee; closing it gives the next level. The six level gaps are numbered in ladder order. Read each row as: the promise, what is not promised, how to test it, what blocks the next level, and what you can do today.

| Level | Guarantee when a worker is lost | Not guaranteed | Test | Gap above it (type · layer) | What to do today |
|---|---|---|---|---|---|
| **L0 By hand** | nothing automatic; a person restarts and reloads | everything | none | **G1** people do not know what exists, what to combine and what it costs (Coverage · Practice) | this guide (§5, §6) |
| **L1 Turn** | the run resumes by itself from the last finished turn; waits hold no worker; one owner per run | anything inside a turn: model calls repeat; an effect can repeat; the outcome of a call in flight is unknown | kill a worker between turns | **G2** in-flight step re-run and unknown outcome (Coverage · Infrastructure) | best practices 6.1 to 6.5; an effects ledger and fault injection to see it |
| **L2 Step** | at most the step in flight is lost; no finished step repeats; a cut-off call is reported unknown and resolved by a declared rule | behaviour during platform events: shutdown budgets disagree, scaling and retries compound | kill a worker inside a step | **G3** platform and scaling overlap (Continuity · Infrastructure) | best practices 6.2, 6.6 |
| **L3 Cluster** | the L2 guarantees hold during rolling updates, drains and scale-in, and are measured | a team of agents restored as a group; messages in flight can be lost or doubled | drain a node; roll out a version; scale in | **G4** team restore (Coverage · Infrastructure) | one owner per run; design agents so a peer's loss is visible |
| **L4 Team** | a team restores as a group; each in-flight message is processed once | results cannot be compared or ported between systems | kill a pod in a multi-agent run | **G5** interface and meaning of "resume" (Standardization · Interop) | state the invariants you rely on; run the same fault scenarios on each system |
| **L5 Checked** | the guarantees are checked against a published contract | production failures do not become tests | the shared scenarios on each system | **G6** production failures are not regression tests (Feedback · Evaluation) | keep recorded runs; replay them on new versions |

**The levels on the refund agent** (*our inference from the guarantees above*). The refund agent has two turns: the first ends when it asks for approval, the second starts when the answer arrives. Each cell is what happens at that crash moment at that level.

| Level | During the second model call | While waiting two days for the human | After the payment system took the money, before the agent heard back | Between the refund and the email |
|---|---|---|---|---|
| L0 | run lost; a person restarts it; both model calls paid again | run lost; the human is asked again | a person must check the payment system, or the refund repeats | nothing records the refund; a restart pays again |
| L1 | the first turn restarts: the first model call is paid again; the order lookup repeats (harmless: it only reads) | the question was recorded at the end of turn 1; no worker is held; the answer wakes the run | turn 2 restarts: the refund repeats unless the payment system honours a key (G2) | turn 2 restarts: same risk |
| L2 | only the cut-off call repeats; the first is served from the record | as L1 | the step is found started but not finished: outcome unknown; the tool's declared rule decides | the refund is recorded as done; only the email runs |
| L3 | as L2, also when the pod is drained, replaced in a rolling update or removed by scale-in | as L2 | as L2, and a drain lets the payment step finish or hand over within the grace period instead of cutting it off (G3) | as L2 |
| L4 | as L3, for every agent of a team | as L3 | if a triage agent sent "pay 180" to a payments agent, the message is processed once after a group restore (G4) | as L3 |
| L5 | as L4, and a published test shows the same result on any conforming system (G5) | as L4, checked | as L4, checked | as L4, checked |

Why this order: each row removes the worst failure left in the row above. L1 removes the lost run and the human asked twice; L2 removes the double refund; L3 makes L2 hold during ordinary platform operations, which happen far more often than crashes; L4 extends it to teams; L5 makes the claim comparable.

**Cross-cutting gaps (G7 to G11)** are not levels. They matter at every level. G7 to G10 are what you need to claim any level, because a level is reached only when its test passes and its measure is taken. G11 and G12 are what every level is built on: the runs it protects must survive version changes, and its components and data model must be agreed. Why G12 is not the gap above a level: it blocks L2 and every level after it equally, since all of them record the same things in the same components, and the one-gap-per-level rule would otherwise force renumbering G2 to G6. **G7** tooling, **G8** measures, **G9** telemetry that joins the layers, **G10** invariants and conformance, **G11** versioning of in-flight runs, **G12** a reference architecture and data model.

### 7.3 The agenda: what to address, in order
The order follows what can be done today and what depends on what. Each row is one work item, the gap it closes, what it produces and who could do it.

| Step | Gap | Type · layer | What it produces | Who |
|---|---|---|---|---|
| 1 **Awareness and best practices** | G1 | Coverage · Practice | this guide; a short checklist from §5 and §6 | working group, now |
| 2 **Tooling** | G7 | Coverage · Tool | a neutral fault-injection and effects-ledger kit; reference runs | working group with the evaluation work (D4) |
| 3 **Measures and telemetry** | G8, G9 | Observability · Evaluation, Infrastructure | names and definitions for run survival, time to safe state, checkpoint completeness, duplicate effects; run-id attributes with the observability group | D4; Observability WG |
| 4 **Reference architecture and data model** | G12 | Standardization / Coverage · Interop / Infrastructure | a shared answer to what the components are (harness, runtime, engine, store, recorder), what each is responsible for, which interfaces join them and which data model they share, with each payload stored once | reference pattern (D3) |
| 5 **Unknown outcome and interface** | G2, G5 | Coverage · Infrastructure; Standardization · Interop | an unknown-outcome rule per tool and a shared interface and meaning of resume | reference pattern (D3), recovery rules (D5), external bodies |
| 6 **Invariants, checklist, conformance** | G10 | Depth / Standardization · Evaluation | the invariants a system must hold and the scenarios that test them | D4, D5 |
| 7 **Platform alignment** | G3 | Continuity · Infrastructure | a reference pattern for shutdown budgets, ownership and scaling | D3; CNCF bridge |
| 8 **Teams, feedback, versioning** | G4, G6, G11 | Coverage / Feedback · Infrastructure, Evaluation, Practice | team-level restore; recorded-run regression; versioning guidance | later |

### 7.4 Why this order is justified
- **Awareness first** because it needs no new software and every later step depends on people sharing the same vocabulary and costs (C2, C5). A team that knows the payment step needs a key can fix the double refund this week.
- **Tooling and measures before standards** because a standard that cannot be tested cannot be adopted, and a claim without a measure cannot be compared (C3). "No double refund" means nothing until a ledger counts refunds.
- **Reference architecture before the interface** because an interface joins two components: the refund agent's recorder, store and engine must be agreed first, and the data model must say who stores what, once (C5).
- **Standardisation after measurement** because the interface should be informed by what the fault scenarios show; and the unknown outcome (G2) is both a gap and the strongest argument for the interface (C6): two systems that resume the refund agent differently need a shared meaning of resume.
- **Platform alignment after step level** because it only matters once steps are recorded (C5): there is no payment step to hand over in a drain until the payment is its own step.
- **Teams last** because a consistent restore of a group depends on one owner per run and step records (C5).
- **The ladder and the agenda are two views of the same gaps:** the ladder says what capability each level has, the agenda says which work item closes each gap, in the order the dependencies allow.

### 7.5 What can be seen about performance, level by level
Performance has two sides: what protection costs (overhead) and what it saves (recovery). Standard telemetry shows little of either per run (§4.6). Measure overhead as a distribution (p50 and p99), against a baseline with durability off. The table gives, per level, the questions, what standard tools show today and what you must add.

| Level | Performance questions | Visible today with standard tools | What you must add |
|---|---|---|---|
| 0 | what does a rerun waste? | provider token usage; cache hit counts | wasted spend per crash, from usage and a ledger |
| 1 | how long to resume? how many turns repeat? how long do runs wait? | engine workflow and activity latency, schedule-to-start latency, pod restarts, all aggregate and without a run label [S10, S16] | time to resume per run; repeated-turn count |
| 2 | what does a step cost? how long does replay take? how fast does storage grow? | an engine replay-latency metric (Temporal) [S16]; store size from the store | added latency and bytes per step (a span per step with run id, position and "served from record"); re-executed step ratio; storage amplification |
| 3 | how long to a safe state? did the drain finish the step? what did the autoscaler cut? | pod and node events (alpha receiver), restarts per container [S27] | drain success and time to safe state joined by run id |
| 4 | what does the inbox and the group restore cost? was every message processed once? | nothing standard | per-message overhead; group restore time; duplicates against the ledger |
| 5 | do systems meet the same invariants, and at what cost? | nothing standard | conformance results and divergence rate, produced by the shared scenarios |

**This document stops here.** What to build or standardise to close G5 and G2 (an interface, a data model, a contract, an architecture) is not part of this guide. A first sketch is being prepared separately for discussion.

## 8. The gaps
Types and layers follow D2 [§8](../08-key-gaps.md): types are Coverage, Depth, Transfer, Continuity, Observability, Feedback, Standardization, Adoption; layers are protocol, tool, interop, infrastructure, practice, evaluation, governance. The classification of these gaps is ours and open to correction (D2 notes that its two gap vocabularies still have to be merged in D1). G1 to G6 are the gap above each level of the ladder (§7.2), in order. G7 to G12 are cross-cutting. The last column says how each gap shows on the refund agent.

| # | Gap | Type · layer | Sits above | First step | On the refund agent |
|---|---|---|---|---|---|
| G1 | No comprehensive vendor-agnostic overview and no best-practice guidance: guarantees, limits and behaviour on platforms such as Kubernetes are documented per product | Coverage · Practice | L0 | this guide | the team does not know a key is needed on the payment call |
| G2 | The step in flight is re-run and its outcome is not tracked (unknown outcome); effects are left to application keys, and a key derived from request content can be defeated [S30] | Coverage · Infrastructure | L1 | an unknown-outcome rule per tool (D5) | the payment went through, the reply was lost, and the step runs again |
| G3 | Platform and scaling overlap: shutdown timeouts disagree across pod, engine and sidecar; eviction bypasses graceful stops; autoscalers cannot pick replicas without in-flight work; retries compound | Continuity · Infrastructure | L2 | a reference pattern (D3) | a drain kills the worker mid-payment before the engine's drain time is up |
| G4 | No consistent restore of a group of agents with messages in flight | Coverage · Infrastructure | L3 | team-level pattern | "pay 180" between two agents is lost or processed twice |
| G5 | No standard interface and no agreed meaning of "resume"; protocols do not fill it; a measured study finds frameworks that disagree [S29] | Standardization · Interop | L4 | a shared vocabulary and interface (D3) | one system pays twice on resume, another asks the human again |
| G6 | Production failures do not become regression tests (recorded runs are not replayable across systems) | Feedback · Evaluation | L5 | keep recorded runs; replay on new versions | last month's double refund is not a test today |
| G7 | No neutral tooling to inject faults and verify run survival against an effects ledger on any system | Coverage · Tool | all | a reference kit; reuse existing fault injection tools | nobody can kill the worker at the payment step on demand and count refunds |
| G8 | No standard measures: run survival, time to safe state, checkpoint completeness, duplicate effects; no conformance scenario for production engines | Observability · Evaluation | all | names and definitions (D4) | "how many refunds were paid twice this month?" has no standard name |
| G9 | Telemetry cannot join the layers: no run id, step, retry attempt, resume or checkpoint in the standard conventions; pod events and agent traces share only a pod uid; workflow metrics carry no run id | Observability · Infrastructure | all | attributes, with the Observability WG | the pod restart cannot be tied to run 42 |
| G10 | No invariants, checklist or conformance scenarios for durable execution of agents | Depth / Standardization · Evaluation | all | invariants and scenarios (D4, D5) | "no double refund" is not written down as a rule anyone checks |
| G11 | Versioning covers code shape but not a changed model, prompt or tool schema under in-flight runs | Coverage · Practice | all | guidance |
| G12 | No reference architecture: no shared answer to what the components are, what each is responsible for, which interfaces join them and which data model they share; the same payload can be stored by the cache, the history, the checkpoint and the engine's own history, and only one system deduplicates payloads, by version and not by content [S21] | Standardization / Coverage · Interop / Infrastructure | all | components, responsibilities, interfaces and a data model (D3) | a new prompt ships while run 42 waits for approval |

## Appendix: measures you can compute today
These can be computed from an effects ledger, engine records, platform events and telemetry. Their names are ours and not yet standard (G8). The third column says whether standard signals carry them (§4.6); the last gives a refund example.

| Measure | Definition | Standard signal today | Refund example |
|---|---|---|---|
| Run survival | runs in flight at an interruption that complete correctly / runs in flight | no | of 100 runs in flight at a drain, how many end with one refund and one email |
| Time to safe state | time from interruption to resumed progress (p50, p99) | partly | crash to "payment step resumed" |
| Checkpoint completeness | state fields equal after restore / state fields | no | is the pending approval still there after restore? |
| Re-executed step ratio | steps executed again after resume / steps completed before | no | model calls made twice |
| Duplicate and lost effects | effects in the system of record minus effects expected | no | refunds paid minus refunds approved |
| Wasted spend | cost paid for steps already recorded or lost / total | partly | model spend paid twice |
| Unknown-outcome rate | steps found unknown / crashes | no | crashes that hit during a payment |
| Divergence rate | divergences per 1,000 resumes | no | replays that asked for a different amount |
| Durability overhead | added latency and bytes per step | partly | cost of the seven writes per run |
| Storage amplification | bytes stored / unique bytes | no | the same answer stored in cache, history and checkpoint |
| Crash-loop containment | steps ended by the restart limit | no | payment steps failed after N restarts |
| Drain success | steps finished or handed over within the grace period / pods stopped with a step in flight | partly | payments finished before the pod stopped |
| Wait cost | worker-seconds consumed while a run waits | partly | worker time during the two-day approval wait |
| Trace join coverage | resumed segments linked to their run's trace / resumed segments | no | the resumed refund linked to the original trace |

---

## Sources
Product pages and documents were read on the dates shown; "search-only" means only search-result metadata was seen. 

- S1 Dapr, [workflow architecture](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-architecture/) (2026-12-08)
- S2 Dapr, [workflow features and concepts](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/)
- S3 Dapr, [workflow payload size](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-payload-size/)
- S4 Dapr, [state management overview](https://docs.dapr.io/developing-applications/building-blocks/state-management/state-management-overview/)
- S5 Dapr, [supported state stores](https://docs.dapr.io/reference/components-reference/supported-state-stores/)
- S6 Dapr, [share state](https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-share-state/)
- S7 Dapr, [state query API](https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-state-query-api/) (alpha)
- S8 Dapr, [workflow protocol: state and history](https://docs.dapr.io/contributing/protocol-reference/workflow-protocol/workflow-protocol-state-and-history/) (contributing docs; internals)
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
- S21 LangGraph, [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers) and the Postgres saver source (`libs/checkpoint-postgres`, github.com/langchain-ai/langgraph)
- S22 LangGraph, [time travel](https://docs.langchain.com/oss/python/langgraph/use-time-travel)
- S23 Model Context Protocol, [specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/index) (basic, transports, tools read in full; the tasks page does not exist at the 2026-07-28 path, so tasks come from the [latest](https://modelcontextprotocol.io/specification/latest/basic/utilities/tasks) and 2025-11-25 text)
- S24 A2A, [specification 1.0](https://a2a-protocol.org/latest/specification/)
- S25 IETF, [Idempotency-Key header, draft -08](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) (work in progress)
- S26 OpenTelemetry, [generative AI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) (development status)
- S27 OpenTelemetry, [Kubernetes resource attributes](https://opentelemetry.io/docs/specs/semconv/resource/k8s/), [k8seventsreceiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/receiver/k8seventsreceiver) (alpha)
- S28 OpenTelemetry, [traces: links](https://opentelemetry.io/docs/concepts/signals/traces/) and the [trace API](https://opentelemetry.io/docs/specs/otel/trace/api/)
- S29 S. Khan, [Resume Means Resume](https://arxiv.org/abs/2608.03836), arXiv preprint, Aug 2026 (read through a summary; artifact not located)
- S30 [ACRFence](https://arxiv.org/abs/2603.20625), arXiv preprint 2026 (abstract level)
- S39 Mohan et al., ARIES, ACM TODS 17(1), 1992 (search-only); Redis, [persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
- S40 Microsoft, [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
- S34 O'Callahan et al., [Engineering Record and Replay for Deployability](https://www.usenix.org/conference/atc17/technical-sessions/presentation/ocallahan), USENIX ATC 2017
- S43 Kubernetes, [pod termination](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/) (default grace period 30 s), [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) and [disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/); [node-pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/); KEDA, [scaling deployments](https://keda.sh/docs/2.21/concepts/scaling-deployments/)
- S44 AAIF, [Introducing Dapr durable execution for Goose](https://aaif.io/blog/introducing-dapr-durable-execution-for-goose)
- S45 Pydantic AI, [durable execution overview](https://pydantic.dev/docs/ai/integrations/durable_execution/overview/)
- S46 Argo Workflows, [retries](https://argo-workflows.readthedocs.io/en/latest/retries/)
- S47 kagent, [runtime and lifecycle](https://github.com/kagent-dev/kagent/blob/main/docs/architecture/runtime-and-lifecycle.md) and [persistence and checkpoints](https://github.com/kagent-dev/kagent/blob/main/docs/architecture/persistence-checkpoints-and-forks.md)
- S48 CNCF, [Cloud native agentic standards](https://www.cncf.io/blog/2026/03/23/cloud-native-agentic-standards/)
- S49 [Certified Kubernetes AI Conformance](https://github.com/cncf/k8s-ai-conformance)
- S50 Dapr Agents, [durable agent source](https://github.com/dapr/dapr-agents/blob/main/dapr_agents/agents/durable.py)
- S51 LangGraph, [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) (the durable-execution page was not used: it carries no resume or idempotency text)

Papers, surveys and specifications are listed, with how each was read, in the [references](durable-execution-references.md).
- S52 Dapr, [manage workflows](https://docs.dapr.io/developing-applications/building-blocks/workflow/howto-manage-workflow/) (the `workflow rerun` command: a new instance from the history of a finished one; page labelled v1.19)
