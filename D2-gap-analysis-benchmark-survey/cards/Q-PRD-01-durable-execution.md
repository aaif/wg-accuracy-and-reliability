# Q-PRD-01 · How do I keep a long-running agent run going when the process running it crashes, restarts or is moved?

**Stage:** Production · **Status:** partly · **Use cases:** long-running incident, approval and remediation workflows · **Patterns (§4):** Long-Running Recoverable Workflow · **Requirements (§5):** state continuity; concurrency and retry safety; safe retry, resume, rollback or compensation
**Dimensions (§7):** Recoverability, operational fault robustness, repeated-run success rate · **Pairs with:** Q-PRD-02 (side-effect safety) · **Author:** Jordan Augé

## Short answer
Engines that record a run's progress and resume it exist and are mature for ordinary workflows [1][3][4]. They work for agents too, but four things differ: a model asked the same question again can answer differently, a tool call cut off by a crash may or may not have taken effect, the state is large, and the long waits are humans and other agents. Durable execution pays off twice: long, costly runs survive an unstable platform, and a run that waits holds no worker, so a deployment can scale to zero. The gaps are in awareness and best practice, tooling, measures, a shared reference architecture and data model, a shared interface and meaning of "resume", and behaviour across a cluster and a team. This card lands on the gaps. The [guide](../studies/durable-execution-guide.md) explains what durable execution is, how it maps to agents, what exists, when to use it, what to do today, and how the work can be phased.

## Challenge
Take a refund agent. It reads a customer request, asks a model what to do, looks up the order, asks a human to approve a refund over the limit (the human may answer two days later), issues the refund through a payment system, emails the customer and writes the final answer. The process running it (the **worker**) can stop at any time: a crash, a lost machine, a deployment, a scale-down, a timeout. Four moments show what is at stake.

| Crash moment | If the run simply starts again |
|---|---|
| during the second model call | the first model call is paid again |
| while waiting two days for the human | the human is asked again |
| after the payment system took the money, before the agent heard back | the customer is refunded twice |
| between the refund and the email | nothing records the refund: it is paid again, or the customer is never told |

**Durable execution** records the run's progress at every point where it touches the outside world (a model, a tool, another agent, a human, a user input, a timer). A new worker reads the record, skips what is done and continues. Without it, a run can take another path, pay twice or vanish without reporting failure, while its final answer still looks fine. So recovery is a reliability question (does the run get back to a correct state?) and an accuracy question (is the outcome still right?). It also has a cost, and many runs do not need it; the guide (§5) says when.

## Landscape
Taken from the cited documentation (read 12 November to 8 December 2026; the main claims were re-read in full by a second reviewer on 8 December, with corrections applied).
- **In the AAIF landscape** [2]: Diagrid Dapr Runtimes (a workflow engine; a published demo makes a Goose agent durable one conversation turn at a time [10]); Google ADK (integrates with Dapr and Temporal); LangGraph (checkpointers [5]); MCP and A2A (protocols for tool and agent calls); OpenTelemetry GenAI SIG, Datadog, Arize (monitoring).
- **Outside it:** engines (Temporal, Restate, Dapr Workflow, DBOS, Argo) bring a run back by replaying a recorded history or journal, or by re-running a step, and they run a step at least once (a step cut off by a crash runs again) [1][3][4]; agent frameworks that bring persistence or sit on an engine (Dapr Agents, Pydantic AI, kagent); the platform (Kubernetes warns a worker before stopping it and limits disruption; none of it knows about runs [8][9]).
- **Evaluation:** no public benchmark for run survival on production engines; one preprint tests several frameworks against a six-property resume contract and finds violations; it discusses durable-execution engines only in related work and has no unknown-outcome state [13].

Research and standards are kept apart from the landscape, in the [references](../studies/durable-execution-references.md).

## Today
Teams pick one engine and put each model and tool call in a step the engine can retry. Human waits are well covered. Safety of effects is left to the application, usually through an **idempotency key**: a unique number sent with the request so the receiver can ignore a repeat. For the refund agent, the payment call carries a key and the team trusts the payment system to pay once. No protocol we checked requires a receiver to do that, so a key is a hint, not a guarantee [6][7]. Where systems sit: a turn-level demo on Dapr [10], node-level resume in LangGraph [5], step-level recording in engines for their own steps [1][3][4]; none was found at cluster or team level (guide §4.8).

## The ladder, and the gap above each level
A **level** is a guarantee about what happens when a worker is lost. The **gap above a level** is what stops it from offering the next guarantee: closing the gap above Ln gives you L(n+1). The six level gaps (G1 to G6) are numbered in ladder order. Six more gaps (G7 to G12) are cross-cutting: they matter at every level. Types and layers follow D2 §8; the levels are derived in the guide (§7.1).

Read each row as: if a worker dies, what this level promises, what it does not, and what must be closed to reach the next row. On the refund agent, L1 stops the human being asked twice but can still refund twice; L2 stops the double refund.

| Level | Guarantee when a worker is lost | Not guaranteed | Gap above it (type · layer) |
|---|---|---|---|
| **L0 By hand** | nothing automatic; a person restarts and reloads | everything | **G1** awareness and best practice (Coverage · Practice) |
| **L1 Turn** | the run resumes by itself from the last finished turn; waits hold no worker; one owner per run | anything inside a turn: model calls repeat, an effect can repeat | **G2** in-flight step re-run and unknown outcome (Coverage · Infrastructure) |
| **L2 Step** | at most the step in flight is lost; no finished step repeats; a cut-off call is reported as unknown | behaviour during platform events (drain, eviction, scale-in) | **G3** platform and scaling overlap (Continuity · Infrastructure) |
| **L3 Cluster** | the L2 guarantees hold during rolling updates, drains and scale-in, and are measured | a team of agents restored as a group | **G4** team restore (Coverage · Infrastructure) |
| **L4 Team** | a team restores as a group; each in-flight message is processed once | results cannot be compared or ported between systems | **G5** interface and meaning of "resume" (Standardization · Interop) |
| **L5 Checked** | the guarantees are checked against a published contract | production failures do not become tests | **G6** production failures are not regression tests (Feedback · Evaluation) |

## Gaps
**Level gaps (one above each level, in ladder order).** Each row is what blocks the next level; the type and layer say what kind of work closes it.

| # | Gap | Type (§8) | Layer |
|---|---|---|---|
| G1 | No comprehensive vendor-agnostic overview and no best-practice guidance (the guide is a first step) | Coverage | Practice |
| G2 | In-flight step re-run and unknown outcome. Effects are left to application keys; a key derived from request content can be defeated if a restored agent asks for a different request [14] | Coverage | Infrastructure |
| G3 | Platform and scaling overlap: shutdown timeouts disagree across pod, engine and sidecar; eviction bypasses graceful stops; autoscalers pick replicas without regard to in-flight work; retries compound [8][9] | Continuity | Infrastructure |
| G4 | No consistent restore of a group of agents with messages in flight | Coverage | Infrastructure |
| G5 | No standard interface and no agreed meaning of "resume"; protocols do not fill it [6][7]; a measured study finds frameworks that disagree [13] | Standardization | Interop |
| G6 | Production failures do not become regression tests | Feedback | Evaluation |

**Cross-cutting gaps.** These matter at every level. G7 to G10 are what you need to claim any level: a level is reached only when its test passes and its measure is taken. G11 and G12 are what every level is built on: the runs it protects must survive version changes, and its components and data model must be agreed.

| # | Gap | Type (§8) | Layer |
|---|---|---|---|
| G7 | Tooling: no neutral kit to inject faults and verify run survival against an effects ledger (a count of what really happened, such as refunds actually paid) | Coverage | Tool |
| G8 | Measures: no standard names for run survival, time to safe state, checkpoint completeness, duplicate effects; no conformance scenario for production engines | Observability | Evaluation |
| G9 | Telemetry cannot join the layers: no run id, step, retry attempt, resume or checkpoint in standard conventions; pod events and agent traces share only a pod uid; workflow metrics carry no run id [11][12] | Observability | Infrastructure |
| G10 | No invariants, checklist or conformance scenarios | Depth / Standardization | Evaluation |
| G11 | Versioning covers code shape, not a changed model, prompt or tool schema under in-flight runs | Coverage | Practice |
| G12 | Reference architecture: no shared answer to what the components are (harness, runtime, engine, store, recorder), what each is responsible for, which interfaces join them, which data model they share, and how to avoid storing the same payload several times | Standardization / Coverage | Interop / Infrastructure |

**Conclusion.** What can be done today is G1: awareness and best practice, with the cost and the overlap with caching, checkpoints, retries and scaling made explicit. Next come the cross-cutting gaps that every claim depends on: tooling, measures and telemetry (G7, G8, G9). Then the reference architecture and its data model (G12), because an interface joins components that must be agreed first. Then the unknown outcome and the interface together (G2, G5), platform alignment (G3), invariants and conformance (G10), and finally teams, feedback and versioning (G4, G6, G11).

## Next
- **Now (D2):** the [guide](../studies/durable-execution-guide.md) and a short checklist from its best practices (G1).
- **D4:** names and definitions for the measures, and a neutral fault-injection and ledger kit (G7, G8, G10).
- **D3:** a reference pattern (one owner per run; nested shutdown budgets across pod, engine and sidecar) (G3), a reference architecture with its data model (G12) and, with external bodies, the interface (G5, G2). A first sketch of a contract and a data model is being prepared separately for discussion; it is not part of this card.
- **D5:** recovery rules for interrupted runs (the unknown-outcome rule per tool).
- **External:** bridge to the CNCF AI conformance work, which says nothing on resume today; input to the Observability WG on run id, step and resume attributes.

## Requirements and checks
- **REQ-A:** an in-flight run completes correctly after a crash, machine loss, deployment, scale-in or timeout.
- **REQ-B:** after resume, no completed step is repeated and no side effect is duplicated.
- **TEST-A:** kill a worker with no grace period during a step of a 20-step reference run; assert resume at or after the last durable step and zero duplicate effects.
- **TEST-B** (Kubernetes): delete a worker with a grace period and drain its node; assert the signal is handled and the run completes.
- **TEST-C:** roll out a new worker version mid-run; assert no non-determinism errors.
- **TEST-D:** trigger scale-in and preemption while runs are in flight; assert none is cut off or restarted from the beginning.
- **TEST-E** (with Q-PRD-02): partition a worker from the engine, then heal; assert exactly one completion per step.
- **TEST-F:** several processes resume the same parked step at once; assert one effect, not one per process [13].
- **TEST-G:** after a restore the model returns a different request at a recorded step; assert a stop, never a second effect [14].

None of these checks has been run yet.

## Sources
Product pages and documents were read between 12 November and 8 December 2026, some through automatic summaries. Statements about what a product does not do come from its documentation and are hypotheses until a second reviewer confirms them. A fuller list, with how each was read, is in the [guide](../studies/durable-execution-guide.md#sources).

1. Temporal, [Activities](https://docs.temporal.io/activity-definition); [limits](https://docs.temporal.io/cloud/limits)
2. AAIF, [ws-taxonomy-landscape](https://github.com/aaif/ws-taxonomy-landscape), `landscape/landscape.yml`, as of 10 Nov 2026
3. Dapr, [workflow architecture](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-architecture/) and [features and concepts](https://docs.dapr.io/developing-applications/building-blocks/workflow/workflow-features-concepts/)
4. Restate, [durable execution](https://docs.restate.dev/concepts/durable_execution); DBOS, [architecture](https://docs.dbos.dev/architecture); Argo Workflows, [retries](https://argo-workflows.readthedocs.io/en/latest/retries/)
5. LangGraph, [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)
6. Model Context Protocol, [specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/index)
7. A2A, [specification 1.0](https://a2a-protocol.org/latest/specification/)
8. Kubernetes, [pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) and [disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)
9. KEDA, [scaling deployments](https://keda.sh/docs/2.21/concepts/scaling-deployments/); Kubernetes, [node-pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/)
10. AAIF, [Introducing Dapr durable execution for Goose](https://aaif.io/blog/introducing-dapr-durable-execution-for-goose)
11. OpenTelemetry, [generative AI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) (development status) and [Kubernetes resource attributes](https://opentelemetry.io/docs/specs/semconv/resource/k8s/)
12. Dapr, [metrics overview](https://docs.dapr.io/operations/observability/metrics/metrics-overview/); Temporal, [SDK metrics](https://docs.temporal.io/references/sdk-metrics)
13. S. Khan, [Resume Means Resume](https://arxiv.org/abs/2608.03836), arXiv preprint, Aug 2026 (read through a summary; artifact not located)
14. [ACRFence](https://arxiv.org/abs/2603.20625), arXiv preprint, 2026 (abstract level only)
