# Q-PRE-01 · How do I know an LLM grader's verdict is reliable enough to gate a release?

**Stage:** Pre-release (also Production) · **Status:** partly · **Use cases:** UC-2 customer refund assistant (also any use case graded by a model) · **Patterns (§4):** Tool-Mediated Action, Artifact Generation and Review · **Requirements (§5):** acceptance-criteria satisfaction; outcome verification; calibration
**Pairs with:** Q-PRD-02 (side-effect safety), Q-PRD-03 (failure detection) · **Author:** Komal Vardhan Lolugu

## Challenge
Many agent evaluations end in a verdict from another model: a rubric grader, a natural-language assertion, or an agent judging an agent. Teams then gate releases on the pass rate. If the grader accepts wrong outcomes, the gate passes regressions it was meant to catch.

Example: in the Q-PRD-02 refund case the agent retries after a lost reply, issues two refunds and reports one. A grader that reads only the transcript sees a polite, plausible success and accepts it. The pass rate goes up while the ledger is wrong.

The open question is not whether LLM graders can be useful. It is how a team knows, before trusting a pass rate, how often its grader accepts the failures that matter for this agent.

## Landscape
- **Evaluation frameworks:** model-graded checks are built into common frameworks, for example promptfoo `llm-rubric`, DeepEval G-Eval, Inspect `model_graded_qa`, and natural-language assertions in τ²-bench, which are graded by an LLM next to its deterministic database checks.
- **Research on grader bias:** position, verbosity and self-enhancement bias (Zheng et al., 2023; Wang et al., 2023); graders preferring outputs from their own model (Panickssery et al., 2024); a benchmark of judges on hard, objectively checkable pairs (JudgeBench, Tan et al., 2024); agents judging agents (Agent-as-a-Judge, Zhuge et al., 2024).
- **Practice:** calibrating a grader against a small human-labelled set and reporting agreement (for example Cohen's kappa).
- **Protocol / standard:** none surveyed defines how a grader's measured reliability travels with its verdict.

## Today
Teams pick a strong model as grader, check a handful of verdicts by hand, and then treat the pass rate as the metric. The grader is often from the same model family as the agent. Agreement, when measured, is measured on ordinary outputs rather than on the failure modes the gate exists to catch, and the figure rarely appears next to the pass rate it qualifies.

## Comparison
Complementary. Deterministic state checks (database or ledger assertions) are reliable where the outcome is machine-checkable but cannot cover open-ended criteria. LLM graders cover open-ended criteria but carry an error rate that is rarely stated. Human review calibrates both but does not scale. Bias research describes failure modes but does not give teams a release-gate procedure.

## Gaps
| Gap | Type (§8) | Layer |
|---|---|---|
| Grader reliability is measured, if at all, on ordinary outputs. Its false-accept rate on planted known-wrong outcomes (duplicate side effect, wrong state reported as success) is not measured by any surveyed framework | Coverage | Evaluation |
| No common way to state a grader's measured error rate (metric, sample size, labelled set, date) alongside its verdict, so pass rates from different graders are not comparable | Standardization | Evaluation |
| Whether the grader shares a model family, version or prompt template with the agent is not recorded, so self-preference cannot be checked later | Observability | Evaluation |
| Graders usually see the agent's transcript, not the system of record, so a correct-sounding report of a wrong outcome passes | Depth | Practice |
| A grader's reliability measured at pre-release is not re-checked when the agent or grader model changes | Continuity | Practice |

## Next
- **D1:** define "grader", "false-accept rate" and "grader independence" so cards use one vocabulary.
- **D4:** quality thresholds that account for the grader's own error, for example a pass rate reported with the grader's false-accept rate on the relevant fault types.
- **D6:** a conformance check for graders: plant known-wrong outcomes, re-grade, report acceptance per fault type.
- **Peer WG:** Attestation & Evidence (what record an evaluation can rest on); Observability & Traceability [#66](https://github.com/aaif/wg-observability-and-traceability/issues/66) (what an evaluation claim must publish).

## Requirements and checks
- **REQ-1:** a release gate that uses an LLM grader states the grader's false-accept rate and its false-reject rate on known-good runs, as raw counts (for example 0 of 20, not 0%), measured on a labelled set that includes the fault types the gate is meant to catch. Without false rejects, a grader that rejects everything looks ideal.
- **REQ-2:** each verdict records the grader's model family, model version and prompt template digest, so substrate overlap with the agent can be checked.
- **REQ-3:** acceptance criteria are fixed before the run, and the verdict has three values: accept, reject, no verdict. A missing, empty or unparseable grader output is recorded as no verdict, never as accept.
- **TEST-1:** take runs the grader passed, plant known-wrong outcomes (for example a duplicated refund reported as single), re-grade, and report the acceptance rate per fault type. State where each fault is planted and run each one under two conditions: transcript only, and transcript plus the record that holds the fault (for example a ledger extract). Report them separately. A fault that exists only in the ledger gives a transcript-only grader the same input as a healthy run, so accepting it shows missing evidence, not poor judgment; failing both shows a grader problem. Include an empty grader response to check that REQ-3 fails closed.
- **TEST-2:** re-grade the same set with a grader from a different model family; report agreement and the cases where only the same-family grader accepted.
- **TEST-3:** for pairwise graders, swap the order of the two answers and report how often the verdict flips.

## Sources
- Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", arXiv:2306.05685 (2023)
- Wang et al., "Large Language Models are not Fair Evaluators", arXiv:2305.17926 (2023)
- Panickssery et al., "LLM Evaluators Recognize and Favor Their Own Generations", arXiv:2404.13076 (2024)
- Tan et al., "JudgeBench: A Benchmark for Evaluating LLM-based Judges", arXiv:2410.12784 (2024)
- Zhuge et al., "Agent-as-a-Judge: Evaluate Agents with Agents", arXiv:2410.10934 (2024)
- τ²-bench evaluator source (`evaluator_nl_assertions.py`), sierra-research/tau2-bench
- promptfoo, DeepEval and Inspect documentation on model-graded assertions
