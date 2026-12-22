[Back to D1 index](../index.html) | [ToC](../toc.html) | [Single page](../d1-single-page.html)

# Evaluation Ecosystem

This chapter defines the ecosystem nouns needed to describe how evaluation
runs — benchmark, scenario, trace, harness, and participants — while keeping
those terms separate from agent quality properties. Comparing systems by
leaderboard position alone can hide changes in scenario design, subject
boundaries, or evaluation envelope: a top rank on a benchmark with model-only
scope cannot be treated as evidence of workflow reliability in production
unless the workflow envelope is also declared and measured.

## Benchmarks, leaderboards, and harness vocabulary

A benchmark is one way to measure the system under study; it is not a
property of the agent itself. A complete evaluation programme must declare
the evaluation subject, the scope rings, the dimensions, and the envelope —
agent specification, governance, infra assumptions — and not only a headline
score.

A benchmark, in the strict sense, is a documented evaluation package with
scenarios, datasets, scoring rules, statistical coverage, and reporting
conventions. A leaderboard is a ranked comparison surface, often built from
one good attempt — pass@1 or best-of-k, for example — on benchmark items, and
is not equivalent to a full benchmark protocol or a deployment guarantee. An
evaluation scenario is one test condition: a task instance, a perturbation,
and an envelope together. A dataset is the set of items that stand in for
user tasks or world state, and its coverage — which task types, domains,
failure modes, and envelope parameters it exercises — determines whether
gaps in results are benchmark gaps or agent gaps. Ground truth, or expected
result, is the declared correctness criterion for an item, and it always has
an *establishing party* — an author or authority that stands behind the
criterion (for example, an independent annotator, a deterministic test
oracle, or an authoritative system of record). A score whose ground truth has
no external author, or whose evaluator verdict is extracted from or
manipulable by text produced by the evaluated subject, is a self-assessment
and carries limited evidentiary weight. Statistical coverage is whether the
sample size and diversity actually support the claim being made. In this
vocabulary, an *evaluation harness* (the test runner and scoring
infrastructure that executes scenarios and records traces) is kept distinct
from an *agent harness* (the software control layer between an agentic model
and the external world, §3.1).

The distinction between a leaderboard and a benchmark matters because
industry often publishes leaderboard rank from a single successful run or a
best-of-k trial, while reliability dimensions — pass^k, trajectory
consistency, resource consistency — and outer-ring claims — workflow
outcome, user symptoms, infra envelope — require a benchmark with a declared
protocol, not a leaderboard row alone. Scores that cannot be tied to
identity, policy context, or a frozen specification carry limited
attribution value.

This separation is treated as settled here: benchmark, scenario, trace, and
evaluator are ecosystem nouns describing how evaluation runs, while
accuracy, reliability, dimensions, and failure classes are property nouns
describing what is claimed. Benchmarks usually mimic users and world state
with fixed datasets, and rarely include full production infra, real user
behaviour, or live trust anchors; gap analysis asks which system-boundary
stages a given benchmark actually exercises.

Mapping enterprise requirements to benchmark coverage — including dimension
by object matrices and populated inventories — is left to later work.
Even so, this chapter establishes the framing needed to build an accuracy
and reliability landscape map: coverage of failure-mode spans, coverage of
non-failure performance characterization, and placement of controls across
design-time, runtime, and external governance layers.

## Gap classification vocabulary

To keep gap analyses consistent across ARWG deliverables (such as D2 question
cards and benchmark surveys), eight canonical gap categories unify earlier
shorthand labels into one non-redundant vocabulary. Each category names a
distinct failure of the evaluation or engineering ecosystem — whether a
capability is absent (*Coverage*), tested only under nominal conditions
(*Depth*), fails to transfer from components to production (*Transfer*),
loses state or evidence across lifecycle stages (*Continuity*), cannot be
measured in production (*Observability*), fails to turn incidents into
regressions (*Feedback*), lacks cross-tool comparability (*Standardization*),
or remains impractical to deploy (*Adoption*):

| Category | Replaces | Meaning |
|---|---|---|
| Coverage | missing | No suitable evaluation, control, or mechanism exists for the requirement |
| Depth | partial | Only simplified, nominal, or single-condition cases are tested; realistic faults, ambiguity, or edge cases are absent |
| Transfer | — | Component-level or offline results do not predict end-to-end system or production behaviour |
| Continuity | discontinuous | Evidence, execution state, or guarantees cannot be carried across lifecycle stages, retries, or handoffs |
| Observability | unmeasurable | The required outcome, effect, or failure signal cannot be measured or verified in production |
| Feedback | — | Production failures and incidents do not feed back into regression tests or design improvements |
| Standardization | fragmented | Multiple methods or conventions exist, but they are incompatible or non-comparable across tools and frameworks |
| Adoption | unadopted | A method or standard exists in principle, but remains impractical or unimplemented in enterprise deployments |
