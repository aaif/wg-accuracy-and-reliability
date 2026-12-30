# Q-PRD-03 · How do I detect an agent's silently incorrect outcome and verify its evidence?

**Stage:** Production (also Pre-release) · **Status:** partly (proposed) · **Use cases:** knowledge retrieval and synthesis; document review; procurement and business operations (UC identifiers to confirm) · **Patterns (§4):** Knowledge and Evidence, Decision Support, Delegated Multi-Agent Workflow · **Requirements (§5):** grounding and evidence quality; acceptance-criteria satisfaction; context and handoff integrity; failure detection; outcome verification; clear completion and uncertainty status.
**Pairs with:** Q-PRD-01 (durable execution) and Q-PRD-02 (side-effect safety) · **Author:** Liang Rao · **Review:** proposed joint card, pending working-group and contributor review.

## Challenge

An agent can report a plausible answer and successful completion even when the interface has silently omitted data, masked a source failure, or supplied insufficient evidence of the user's intended task. A correct tool response or a matching trace is not sufficient to establish the actual task outcome.

Consider an interface returning three records. In one world, three records are all that exist; in another, a fourth record is hidden by a page limit. If the first response and available evidence are identical, the agent cannot reliably distinguish the worlds from that observation alone. A similar ambiguity occurs when a genuine zero-stock result and a fallback zero after an upstream error are indistinguishable. An explicit signal can make a failure detectable without making it recoverable.

Even complete retrieval may not establish the right business answer: the same records and question ("Which IDs should I review?") may require all review items or only urgent items. Intent may be explicit in the request, established in earlier context, or genuinely unresolved. A valid reference to an intent decision does not show that it reached the answer-producing step in time, or that the step followed it.

## Landscape

- **Protocol / tool contract:** bounded retrieval, explicit completeness and source-status metadata, actionable errors, continuation and independently queryable state. MCP is one possible transport; these mechanisms concern business-tool semantics, not just protocol conformance.
- **Runtime / interop:** durable execution, operation identifiers, effect reconciliation (Q-PRD-01/02); Radiolaria's reported deterministic experiments distinguish decision delivery to an answer step from an audit reference or actual compliance [4].
- **Practice:** compare application outputs with a system of record or predeclared acceptance criteria; request clarification when material uncertainty remains; do not ask again when relevant scope is already established. The existing D2 outline (§4–5) identifies the consumer/producer quality gap, context integrity and outcome verification.
- **Evaluation:** ARE's controlled failure-detection fixtures and replayable pilot observations [1–3]; RumoKit's reported independent reproduction and controlled intent comparisons [5]; independent companion-evidence swap controls [6–7]. These are candidate experimental methods, not established standards or comprehensive landscape coverage.
- **Adjacent evaluation / guidance:** the state-based outcome checks and fault-injection approaches surveyed in Q-PRD-02 are relevant. Record/replay and regression testing are complementary (WG discussion #19 [8]); replay of a valid call sequence does not alone establish a correct outcome.

## Today

The working-group material and the linked exploratory implementations demonstrate several ways to separate reported success from verified success. They do not establish the prevalence of these practices across enterprises. A wider survey of deployed interfaces, evaluation tools and benchmarks is needed.

Illustrative observations (small samples, synthetic data and tasks):

| Study | Observations | Limitation |
| --- | --- | --- |
| ARE v0.1 [1] | 12 sessions; claim/outcome cells 8, 1, 1, 2 (claimed/verified, claimed/not verified, not claimed/verified, neither). Cursor and ordinary offset pagination both recovered the missing record in the tested cases. | One unpinned model configuration; non-randomized pilot. |
| ARE v0.2 [2] | 10 sessions; cells 7, 2, 0, 1. Explicit source failure was detectable; recovery required an available authoritative read. Optional clarification yielded 0/2 correct-with-clarification outcomes, required clarification 2/2. | One randomized block, one requested configuration; a synthetic user and source. |
| Radiolaria [4] | Six reported deterministic cases examine prior-context delivery, copied references and scope-responsive answers. | Component-level experiments; not a model performance study. |
| RumoKit [5] | 36 reported sessions (18 per configuration). Verified task success 15/18 vs 16/18; grounded ambiguous pairs 0/3 in both. Explicit and prior-context pairs correct without redundant clarification 3/3 in both. | Small, externally reported comparison; full original evidence not independently checked by ARE. |
| ARE v0.3 [3] | 21 planned attempts, 15 eligible finals, 12 oracle-correct outcomes. Each of two supported configurations passed the explicit and resumed-context intent pairs, but neither passed the grounded ambiguous pair. | One block per configuration; six unsupported-model attempts have no eligible final. Internal answer-step delivery is unknown. |

The results are exploratory, not pooled estimates, general rankings or proof of superiority. In the reported RumoKit sessions, 19 normalized application traces were byte-identical even though task conditions and outcomes differed [5]. AAkhtanin independently identified two such pairs with opposite verdicts in ARE v0.2 [6].

## Comparison

Complementary mechanisms address different failure boundaries:

- Interface metadata and continuation expose what is missing and provide a path to recover it.
- A separately established task oracle checks actual data, answer or business state, not just agent statements.
- Intent handling resolves material ambiguity; a correct guess is not evidence of established scope. Explicit and prior-context controls measure unnecessary clarification.
- An independently obtained host record binds a companion evidence record to the run, trial, task and submission event. The same trace digest cannot uniquely identify a task. Timely observed delivery is still not proof of causal use.

No single mechanism covers all four boundaries. For state-changing operations, use the adjacent side-effect and durable-execution cards instead of treating answer correctness as effect correctness.

## Gaps

Candidate gaps for the D2 landscape survey; the cited experiments establish counterexamples, not the absence of existing solutions.

| Candidate gap | Type (§8) | Layer |
| --- | --- | --- |
| Completeness detection measured without exact-fit negative controls or an explicit unknown category | Depth / Standardization | Evaluation |
| Correct first-response judgment conflated with actual recovery or business correctness | Depth / Transfer | Tool, evaluation |
| Correct answers under material ambiguity conflated with intent satisfaction; redundant clarification unmeasured | Depth / Standardization | Practice, evaluation |
| Identical trace digests reused as run identity; missing, late and wrong-step evidence conflated | Observability / Standardization | Interop, evaluation |
| Reported completion treated as verified task outcome, or missing finals discarded | Depth / Standardization | Evaluation |

## Next

- **D1:** align terms for failure, detection, recovery, unknown, evidence and task outcome.
- **D3:** investigate interface contracts for explicit completeness/source status, actionable recovery and independently observable submission evidence.
- **D4:** define comparable evaluation units and denominators, paired positive/negative controls, and outcome/claim matrices.
- **D5:** connect detectable failures and uncertainty to bounded recovery, abstention and escalation.
- **D6 / peer WGs:** explore a portable evidence interchange with explicit host trust boundaries; coordinate with Observability rather than prescribing trace transport.
- **Joint review:** invite the Issue #22 participants to exchange sanitized fixtures and independently implemented readers, compare disagreements, and map existing benchmark coverage before proposing a schema. This is a proposed direction, not an adopted WG contract.

## Requirements and checks

Candidate requirements and tests for discussion, not normative standards:

| ID | Requirement / test |
| --- | --- |
| REQ-1 | Separate initial failure judgment, actual recovery, business outcome, completion claim and missing/non-adjudicable result. |
| TEST-1 | Exact-fit versus overflow and healthy zero versus fallback zero. Keep initial observations identical where appropriate; record complete/incomplete/unknown (or healthy/failure/unknown), false alarms and missing judgments before subsequent reads. |
| REQ-1a | For side effects, record the caller's triggering observation and judgment about the effect (succeeded, failed or unknown) before recovery. Link these to the effect owner's later authoritative result by operation ID. Score a missing judgment separately from an explicit “unknown”. |
| TEST-1a | Give the caller the same timeout in two runs with no other evidence before recovery. Expect “response timed out” and “debit unknown” in both. During reconciliation the bank confirms one debit in one run and no debit in the other (Q-PRD-02). As a control, withhold all caller-side detection evidence except an OTLP span with `status.code=0` (UNSET). Score detection as unobservable in that control, regardless of the bank result. |
| REQ-2 | Verify task output against independent reference data or application state; do not infer correctness from tool success. |
| TEST-2 | Hold IDs fixed and flip an outcome-relevant field; the correct answer changes. Test both ordinary pagination and a cursor interface. |
| REQ-3 | Distinguish established intent from correct guesses; measure necessary and redundant clarification. |
| TEST-3 | Cross two scope values with ambiguous, explicit and prior-context tasks; score both sides of each pair. Record source, delivery and order separately; mark unobservable internal delivery unknown. |
| REQ-4 | Bind companion evidence to independently acquired run, trial, task and submission identity and the relevant delivery event. Integrity hashes alone do not authenticate the host. |
| TEST-4 | Keep answer and trace identical in two synthetic runs; deliver intent before submission in one and after in the other. Swap intact companions in both directions. Reject both mismatched bindings without changing answer correctness. Distinguish missing, late, wrong receiver and invalid reference. Timely delivery does not establish use. |
| REQ-5 | Retain planned denominators and missing/blocked outcomes; report the four claim/outcome cells among eligible finals. |
| TEST-5 | Replay [1–3] and compare per-condition cells; add a missing final and ensure it is not silently converted to a negative claim. |

For a confirmatory study, freeze case definitions, model/host/evaluator versions, allocation and sample size; use independent outcome references, randomized repeated blocks and held-out data; retain failures and uncertainty. Separate deterministic fixture checks, actual agent trials and externally reported results.

## Sources

1. [ARE v0.1 exploratory pilot and replay](https://github.com/tubban1/agent-ready-engineering/blob/46533190c1a5a6ebc052fc21c6a3391cc0ea6a00/benchmark/failure-detection/results/PILOT-2026-12-10.md).
2. [ARE v0.2 randomized exploratory pilot](https://github.com/tubban1/agent-ready-engineering/blob/4ccc0f3dbca52cb2e4266443a6c61c22cf6e8ac3/benchmark/failure-detection/v02/results/PILOT-2026-12-11.md).
3. [ARE v0.3 paired intent pilot and replay](https://github.com/tubban1/agent-ready-engineering/tree/8d8857429104bc2faeb7ec219cad41884be61a19/benchmark/failure-detection/v03).
4. [Andrii Akhtanin / Radiolaria: deterministic delivery and prior-context controls](https://github.com/aaif/wg-accuracy-and-reliability/issues/22#issuecomment-7635861166).
5. [Rafael / RumoKit: independent reproduction and 36-session report](https://github.com/aaif/wg-accuracy-and-reliability/issues/22#issuecomment-7654223699).
6. [Andrii Akhtanin: identical traces, opposite verdicts, swap proposal](https://github.com/aaif/wg-accuracy-and-reliability/issues/22#issuecomment-7671040077).
7. [Candidate shared evidence contract and eight deterministic vectors](https://github.com/tubban1/agent-ready-engineering/tree/8d8857429104bc2faeb7ec219cad41884be61a19/evidence/shared).
8. [WG discussion #19: recording/replay and regression testing](https://github.com/aaif/wg-accuracy-and-reliability/discussions/19).
9. [WG Issue #22: collaborative failure-detection research](https://github.com/aaif/wg-accuracy-and-reliability/issues/22).
