# Durable execution for agents: references

**Status:** companion research and standards collection for question card [Q-PRD-01](../cards/Q-PRD-01-durable-execution.md) and its [G1 playbook](G1-durable-execution-guide/durable-execution-guide.md). It is **separate from the product landscape**: the landscape describes products and their documentation; this collection lists academic papers, surveys, and specifications.

**Reading status.** Every entry states how it was read:
- **read**: the page or text was read;
- **abstract**: the abstract page was read, not the full paper;
- **metadata**: only bibliographic metadata was seen;
- **reading queue**: identified, relevance not yet assessed.

**Gaps** refer to [Q-PRD-01](../cards/Q-PRD-01-durable-execution.md) (§5 and Appendix B): **Foundation**: G1 ecosystem guidance & best practices, G2 common harness/framework interface, G3 portable storage format & cross-function reuse, G4 agent-aware versioning; **Execution & safety**: G5 agreed resume semantics, G6 in-flight step re-run & unknown outcome, G7 protocol-level idempotency & handle retrieval (MCP/A2A), G8 platform & scaling coordination (Kubernetes/CNCF), G9 multi-agent system (MAS) durable execution; **Efficiency**: G10 scale-to-zero wake link; **Verification & observability**: G11 fault-injection & effects-ledger testing, G12 standard durability measures, G13 cross-layer telemetry (`run_id`), G14 invariants, conformance, formal models & incident replay.

---

## 1. Resume semantics and recovery of agents

The closest work to the card. Mostly 2026 preprints: not peer-reviewed, and some very recent. Read them as evidence to check, not as settled results.

| Reference | Read | What it gives this topic | Gap |
|---|---|---|---|
| S. Khan, **Resume Means Resume: A Machine-Checked Conformance Contract for Checkpoint, Interrupt, and Resume Semantics in Workflow Persistence Layers**, [arXiv:2608.03836](https://arxiv.org/abs/2608.03836), Aug 2026 (CC BY 4.0) | read (HTML text through a summary; PDF did not parse; artifact repository not located) | A contract of six safety properties plus liveness (prefix continuation, effect exactly-once, fork determinism, checkpoint validity, consume-once, recovery determinism), a 251-line TLA+ model checked by TLC and, for the reference model, proved with TLAPS, and a harness of 47 probes with crash injection (exceptions and a hard kill; effects counted in process and in an on-disk ledger). Reports violations in LangGraph, CrewAI and pydantic-graph and documented at-least-once replay in LlamaIndex. **Scope:** durable-execution engines are discussed in related work but not probed or compared (Dapr is not mentioned); no unknown-outcome state (an effect whose acknowledgement is lost counts as fired; effect idempotency is outside the contract); tasks are deterministic stand-ins, not LLM or tool calls. The 47 is its numbered harness probes (probe numbers go higher; a key-gated live-model matrix also exists). Directly usable as a conformance baseline and as a template for the fault scenarios | G5, G14 |
| **ACRFence: Preventing Semantic Rollback Attacks in Agent Checkpoint-Restore**, [arXiv:2603.20625](https://arxiv.org/abs/2603.20625), 2026 | abstract | After a restore the model may issue a different request at the same step, which defeats a retry protection that assumes the request is identical. Motivates keys derived from the step's position and a visible divergence when the request differs | G6 |
| **Safe to Resume?**, [arXiv:2608.29381](https://arxiv.org/abs/2608.29381), 2026 | abstract | Double-payment style failures when popular agent tools resume after an interruption: motivating evidence for the refund example and for the crash matrix | G6 |
| Zhuang et al., **AgentRewind: Recoverable Execution for Long-Horizon LLM Agents**, [arXiv:2608.14380](https://arxiv.org/abs/2608.14380), 2026 | abstract | Returns an agent to an earlier state using aligned checkpoints of its context and of the controlled environment, and introduces a benchmark. Relevant to rewind and to what a checkpoint must contain | G6 |
| Feng et al., **Get Experience from Practice: LLM Agents with Record & Replay**, [arXiv:2505.17716](https://arxiv.org/abs/2505.17716), 2025 | abstract | Records an interaction trace and replays it on similar tasks, guarded by a check function. Record and replay for *reuse*, not for crash recovery; useful to separate the two uses of a recorded trace | G1 |
| Mohammadi et al., **Atomix: Timely, Transactional Tool Use for Reliable Agentic Workflows**, [arXiv:2602.14849](https://arxiv.org/abs/2602.14849), 2026 | metadata | Transactional tool use for agents. A revision is reported not to claim crash-safe exactly-once; to verify before citing | G6 |
| Chang and Geng, **SagaLLM**, [arXiv:2503.11951](https://arxiv.org/abs/2503.11951), 2025 | metadata | Saga-style compensation for multi-step LLM workflows | G6 |
| Wu et al., **Crab: A Semantics-Aware Checkpoint/Restore Runtime for Agent Sandboxes**, [arXiv:2604.28138](https://arxiv.org/abs/2604.28138), 2026 | reading queue (page fetched, not read) | Checkpoint and restore of agent sandboxes | G6 |
| Mraz et al., **Tracking State Footprints: How Agents Can Transact**, [arXiv:2610.03140](https://arxiv.org/abs/2610.03140), 2026 | reading queue (page fetched, not read) | Agents and transactions | G6 |

## 2. Durable orchestration and stateful serverless: systems and semantics

| Reference | Read | What it gives | Gap |
|---|---|---|---|
| Burckhardt, Gillum, Justo, Kallas, McMahon, Meiklejohn, **Durable Functions: Semantics for Stateful Serverless**, OOPSLA 2021 (PACMPL 5), DOI [10.1145/3485510](https://doi.org/10.1145/3485510), [arXiv:2103.00033](https://arxiv.org/abs/2103.00033) | metadata | A formal model of a durable-orchestration system: the main prior art for "a formal model of durable execution" | G5, G14 |
| Burckhardt et al., **Netherite: Efficient Execution of Serverless Workflows**, PVLDB 15(8), 2022 | metadata | Engineering of a high-throughput durable workflow engine | G2 |
| Zhang, Cardoza, Chen, Angel, Liu, **Fault-tolerant and Transactional Stateful Serverless Workflows** (Beldi), OSDI 2020, [arXiv:2010.06706](https://arxiv.org/abs/2010.06706) | metadata | Logging and transactions for exactly-once stateful serverless workflows | G6 |
| Jia and Witchel, **Boki: Stateful Serverless Computing with Shared Logs**, SOSP 2021 | metadata | Shared logs as the substrate for durable function state | G3 |
| Li, Chandramouli, Burckhardt, Madden, **DARQ Matter Binds Everything**, SIGMOD 2023 | metadata | Composing durable components with precise recovery guarantees | G2 |
| Setty et al., **Realizing the Fault-Tolerance Promise of Cloud Storage Using Locks with Intent** (Olive), OSDI 2016 | metadata | Intent logging and locks for fault-tolerant use of cloud storage | G6 |
| Garcia-Molina and Salem, **Sagas**, SIGMOD 1987, DOI [10.1145/38713.38742](https://doi.org/10.1145/38713.38742) | metadata | Compensation of long-running transactions | G6 |
| Stonebraker, Zhou, Kraft, Li, **Consistency and Correctness in Data-Oriented Workflow Systems**, CIDR 2026 | abstract | Argues that durability is necessary but not sufficient for correct workflows and proposes further guarantees | G6, G14 |
| Helland, **Life Beyond Distributed Transactions: An Apostate's Opinion**, CIDR 2007 | metadata | Idempotence and entities as the basis for scalable applications | G6 |

## 3. Recovery theory

| Reference | Read | What it gives | Gap |
|---|---|---|---|
| Elnozahy, Alvisi, Wang, Johnson, **A Survey of Rollback-Recovery Protocols in Message-Passing Systems**, ACM Computing Surveys 34(3), 2002, DOI [10.1145/568522.568525](https://doi.org/10.1145/568522.568525) | metadata | The vocabulary of checkpointing and log-based recovery: the basis for the checkpoint-versus-journal trade-off | G3 |
| Chandy and Lamport, **Distributed Snapshots**, ACM TOCS 3(1), 1985 | metadata | Consistent global snapshots: the basis of a group checkpoint of several agents with messages in flight | G9 |
| Mohan et al., **ARIES**, ACM TODS 17(1), 1992 | metadata | Write-ahead logging with snapshots and redo: the model for "log plus periodic checkpoint" | G3 |
| Microsoft, [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) | read | Event stream as the source of truth; snapshots as an optimisation; costs (events cannot be edited; deleting personal data is hard) | G3 |

## 4. Deterministic replay, debugging and time travel

| Reference | Read | What it gives | Gap |
|---|---|---|---|
| O'Callahan et al., **Engineering Record and Replay for Deployability**, USENIX ATC 2017 ([page](https://www.usenix.org/conference/atc17/technical-sessions/presentation/ocallahan)) | read | Records the non-deterministic inputs and replays deterministically; the basis of a reverse-execution debugger. Reverse stepping as checkpoint plus replay forward | G14 |
| Chen et al., **Deterministic Replay: A Survey**, ACM Computing Surveys 48(2), 2015, DOI [10.1145/2790077](https://doi.org/10.1145/2790077) | metadata | Survey of how replay systems handle non-determinism | G14 |
| Dunlap et al., **ReVirt**, OSDI 2002 | metadata | Replay of a whole machine from logged non-deterministic events | G14 |

## 5. Formal verification of recovery, logs and workflows

| Reference | Read | What it gives | Gap |
|---|---|---|---|
| Khan (see §1) | read | A machine-checked model of resume semantics for agent frameworks | G14 |
| Newcombe et al., **How Amazon Web Services Uses Formal Methods**, CACM 58(4), 2015 | metadata | Industrial use of TLA+ to find design bugs; the method for the small models of ownership, the record and the effect boundary | G14 |
| Ongaro and Ousterhout, **In Search of an Understandable Consensus Algorithm** (Raft), USENIX ATC 2014 | metadata | A replicated log with a TLA+ specification: the substrate that stores often provide | G14 |
| Wilcox et al., **Verdi**, PLDI 2015 | metadata | Verified distributed systems | G14 |

No TLA+ specification of a production durable-execution engine was found.

## 6. Storage structures for cheap checkpoints and history

| Reference | Read | What it gives | Gap |
|---|---|---|---|
| Git, [objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) and [packfiles](https://git-scm.com/book/en/v2/Git-Internals-Packfiles) | read | Content-addressed Merkle objects: shared, tamper-evident snapshots compared by hash | G3 |
| Xia et al., **FastCDC**, USENIX ATC 2016 ([page](https://www.usenix.org/conference/atc16/technical-sessions/presentation/xia)) | read | Content-defined chunking: deduplication of large, mostly similar payloads | G3 |
| Okasaki, **Purely Functional Data Structures**, 1998; Bagwell, **Ideal Hash Trees**, 2000 | metadata | Persistent structures: every version an immutable root, an update copies a path | G3 |
| Redis, [persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) | read | An append-only log plus snapshots with an atomic manifest swap | G3 |
| Anthropic and OpenAI, prompt caching documentation ([Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)) | read | Prefix caching: an append-only conversation prefix can be resent cheaply; edits before the cache point invalidate the rest; short lifetime | G3 |

## 7. Standards and specifications

| Reference | Read | What it says that matters here | Gap |
|---|---|---|---|
| Model Context Protocol, [specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/index) and [tasks](https://modelcontextprotocol.io/specification/latest/basic/utilities/tasks) | read in full on basic, transports and tools (through summaries); the tasks page was not found at the 2026-07-28 path | Request ids are JSON-RPC ids; a vendor key is allowed in `_meta` under reverse-DNS rules; silent on idempotent retry; long calls can use a server-issued task id (documented in the 2025-11-25 revision and the latest text; the 2026-07-28 core pages have no tasks page); earlier stream resumption removed in this revision | G5, G6, G7 |
| A2A, [specification 1.0](https://a2a-protocol.org/latest/specification/) | read (about 80% of the page) | `messageId` is client-set and duplicate detection by `messageId` is optional; task ids are server-generated; a context id may be agent-generated or client-supplied; tasks can be re-read | G5, G6, G7 |
| IETF, [The Idempotency-Key HTTP Header Field, draft -08](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) | read | One header; servers SHOULD return the first outcome, 409 while in flight, 422 for a different payload. Internet-Draft, work in progress | G5, G6, G7 |
| MCP SEP-1686 (Tasks) and the later move of Tasks to an extension | metadata | Long-running request handling in MCP | G6, G7 |
| OpenTelemetry, [generative AI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) | read (through a summary) | Development status; agent and workflow spans, a workflow name attribute; no run id, workflow id, step, retry, resume or checkpoint attribute (registry read through summaries; a2a and mcp model folders not checked) | G13 |
| OpenTelemetry, [Kubernetes resource attributes](https://opentelemetry.io/docs/specs/semconv/resource/k8s/), [events receiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/receiver/k8seventsreceiver) (alpha), [trace links](https://opentelemetry.io/docs/concepts/signals/traces/) | read (through summaries) | Pod uid as the join key; events as logs; links as the documented way to connect later work to earlier work | G13 |
| CNCF, [Cloud native agentic standards](https://www.cncf.io/blog/2026/03/23/cloud-native-agentic-standards/); [Certified Kubernetes AI Conformance](https://github.com/cncf/k8s-ai-conformance) | read | Mention agentic workloads; no requirement found on checkpointing, resume or graceful termination | G8 |

No standard we found mandates idempotency for agent protocols or defines an unknown-outcome state.

## 8. How to add a reference
1. One row, in the section whose question it informs; if it fits none, add a section.
2. Give the authors, title, venue or preprint id, year and a link.
3. State how it was read (read, abstract, metadata, reading queue) and say so in anything that cites it.
4. Say which gap it informs and one sentence of what it gives. Do not write more than was read.
5. Statements about what a paper *does not* cover are hypotheses until a second reviewer confirms them.
6. Move an entry up from metadata or abstract only after the paper is read.

## 9. Reading queue (first)
1. Khan, in full, including the supplement and the artifact (locate it; ask the author).
2. Burckhardt et al., Durable Functions semantics: record which of the architecture document's invariants it already proves.
3. ACRFence and Safe to Resume?: the method and the evaluated cases, before relying on them.
4. Atomix and SagaLLM: what they guarantee about crashes.
5. Stonebraker et al., CIDR 2026: the guarantees they add beyond durability.
