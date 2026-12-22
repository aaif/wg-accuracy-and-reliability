# Terminology and Boundaries for Accuracy and Reliability

**Working Group:** AAIF Accuracy & Reliability Working Group (ARWG)  
**Authors & Editors:** Jordan Augé (Cisco), Casper Nielsen (Diagrid)  
**Contributors:** Adora Nwodo (`@AdoraNwodo`), Anoshan Jayahanthan (WSO2, `@AnoshanJ`), Brian Malone (BrightQuery), Edward Wertz (Hashgraph), Empire Labs (`@narko4u`), Jay Prajapat (`@jayy-prajapat`), Jessie Zhang (Autodesk), Liang Rao (Tubban Technologies), Matt O'Shaughnessy (Center for Democracy & Technology), Nicolas Bonnet (Autodesk), Pramod Begur Nagaraj (LinkedIn), Robert Bischof (SAP), `@Rul1an` (Ignite Group), Sanjeev Suresh (Uber), Sean M (UnGovr.org, `@smcd`), Wojciech Błaszak (Golf)  
**Acknowledgements:** The working group thanks the AAIF Taxonomy & Landscape workstream reviewers whose feedback on the upstream terminology submissions improved alignment with the shared taxonomy: Junjie Bu (Google, `@mindpower`) and Matthew Khouzam (Ericsson, `@MatthewKhouzam`).

## Executive summary

This document establishes a stable, vendor-neutral vocabulary for accuracy and
reliability claims about agents and multi-agent systems operating under
enterprise conditions.

The approach taken is conceptual rather than procedural. Before any claim is
made, the evaluation subject must be identified: a model, an agent, a
multi-agent system, or a workflow/pipeline. Properties — what is being claimed
— are kept separate from evaluation artefacts — how a claim is tested. Metrics
are treated as quantifiers attached to explicit concepts rather than as
substitutes for those concepts, and observed symptoms are separated from
attributed root causes before any preventive or corrective mechanism is
chosen. One consequence of this approach is a strict interpretation rule: a
leaderboard score or an isolated benchmark result is not sufficient grounds for
a broad reliability claim unless the evaluation subject, its operating
envelope, and its methodology are all declared.

The chapters that follow build this vocabulary in dependency order: purpose
and scope (§1), design principles (§2), system boundaries (§3), core
accuracy and reliability concepts (§4), reliability dimensions (§5),
operational and governance terms (§6), grounding and evidence (§7), failure
vocabulary (§8), metrics and measurement (§9), evaluation ecosystem (§10),
and response and correction (§11). Together, they provide a common dashboard
language across deployment profiles, explicit boundary declarations for
production exposure, and an unambiguous release-claim structure.

## Taxonomy layers

The six taxonomy layers and the cross-cutting governance layer map onto
chapters §3–§11:

| Layer | Core scope | Chapter |
|---|---|---|
| Evaluation subject & boundaries | Model, agent, MAS, workflow; roles, data authority, boundary units (`run`, `worker`, `turn`, `step`, `effect`), external/internal failure surfaces | §3 |
| Evaluative concepts & dimensions | Single-run verified accuracy vs. multi-condition reliability (consistency, robustness, predictability, safety reported separately) | §4–§5 |
| Cross-cutting governance & evidence | Recoverability, determinism, identity, bidirectional provenance, three-axis grounding, trust anchors, effects ledger, entity resolution | §6–§7 |
| Failure model | Symptom-to-root-cause progression, hallucination subtypes, interface/shared-state failures, `outcome_unknown`, `divergence`, `unattributed` | §8 |
| Metrics & measurement | Scope-dependent quantifiers, reporting rule, minimum dashboard contract, coverage/denominator discipline, extra vs. missing effects | §9 |
| Evaluation ecosystem | Benchmarks, leaderboards, evaluation vs. agent harness, ground-truth establishing party, unified 8-category gap vocabulary | §10 |
| Response & correction | Deterministic boundary enforcement, epistemic verification gates, autonomous/resilience/human correction categories, response lifecycle | §11 |



ewpage

# Purpose and Scope

This chapter fixes why this vocabulary exists, what it standardises, and which
topics are deliberately out of scope, before term-level decisions begin.

## 1.0 Introduction

Agentic systems need a shared, vendor-neutral vocabulary for accuracy and
reliability. Its function is to make claims comparable across benchmarks,
internal evaluations, and operational contexts by fixing term meanings,
subject boundaries, and qualifier rules.

The vocabulary is built by separating four layers: the evaluation subject, the
evaluative properties, the measurement vocabulary, and the response
vocabulary. This separation prevents common category errors, such as treating
a benchmark as if it were a property, or using a metric label as though it
were a definition.

In this framing, accuracy remains a narrower correctness concept, while
reliability spans more dimensions in practice: consistency, robustness,
predictability, safety, and resource-variance considerations under a declared
scope. Accuracy and reliability together form an overset of concerns: failure
vocabulary and attribution on one side, and non-failure performance
characterization — cost and resource variance, predictability quality, and
repeatability — on the other.

## 1.1 What this document standardises

This chapter set establishes the canonical vocabulary for the Accuracy &
Reliability Working Group (ARWG) of the Agentic AI Foundation (AAIF). It
defines the layered taxonomy architecture —
evaluation subject, dimensions, metrics, failure model, response, and
evaluation ecosystem — together with the system under study (agent, MAS or
multi-agent system, workflow, and the infra, world, and user rings that
expand scope, covered in §3). It fixes the top-level evaluative concepts used throughout, the qualifier
rules that prevent overloaded terms from creating false agreement, the
category boundaries that separate dimensions (what "good" means) from metrics
(how it is measured) and from operational and governance properties, and the
minimum vocabulary needed to establish classification boundaries.

This is a normative reference, not a tutorial or a survey: it defines terms,
boundaries, qualifier rules, and category structure, and does not prescribe
adoption programmes, procurement framing, or deployment playbooks.

This vocabulary aligns with the cross-WG AAIF Agentic AI Taxonomy
(`ws-taxonomy-landscape`). Universal terms defined across AAIF working groups
— including agent, agentic model, harness, agentic workflow, orchestration,
context assembly, agent trajectory, handoff, delegation, determinism,
reversibility, traceability, accountability, guardrail, and attestation — are
used consistently with that shared taxonomy, while this document provides the
normative ARWG definitions, sub-types, and qualifier rules for accuracy,
reliability, its four dimensions, recoverability, grounding, and failure
attribution.

---

## 1.2 In scope

The taxonomy architecture covers the layered structure spanning evaluation
subject, dimensions, metrics, failure model, response, and evaluation
ecosystem. System boundaries cover the agent, the MAS, the workflow, the
infra/world/user rings that surround them, and the agent boundary and tool
attribution rules developed in §3. The core evaluative concepts are accuracy
(outcome and action) and reliability, together with the formal relationship
between them, developed in §4. Reliability itself is decomposed into
consistency, robustness, predictability, safety, and related sub-types in §5.

Beyond these core concepts, the vocabulary also covers the supporting
operational terms — runtime and recovery properties that affect realised
reliability — and the governance and attribution terms needed for
accountability, lineage, and audit. It covers failure vocabulary: symptom and
root-cause labels with their required subtypes or qualifiers. It resolves
conflicts where key terms diverge across Rabanser et al.'s reliability study
[2026], MAST (the Multi-Agent System Failure Taxonomy [Cemri et al., 2025]),
BFT (Byzantine Fault Tolerance) literature, and classical MAS usage, and it
sets the qualifier rules that determine which terms require qualification
and what qualifier forms are
allowed.

---

## 1.3 Out of scope

Several adjacent topics are deliberately left out. Training-time accuracy —
pre-training, fine-tuning, and RLHF quality — is a model-internal concern, and
prompt engineering vocabulary is a practitioner technique rather than a
standardised evaluation concept, so neither is treated here. Infrastructure
SLO thresholds and operational commitments are also out of scope: infra-related
metric vocabulary is defined when needed for taxonomy clarity, but Site
Reliability Engineering (SRE) policy thresholds, compliance bars, and
operational runbooks are not set here.
Regulatory compliance policy is likewise excluded — technical vocabulary for
evidence is provided, but legal compliance is not certified.

On the evaluation side, benchmark annotation methodology is left to dataset
labelling practice: correctness terms are defined here, not labelling methods.
Benchmark inventories and coverage matrices are treated as an external
analysis artefact, though the minimum vocabulary and required reporting
fields those artifacts should use are defined. Gap analysis and solution
landscape prioritisation fall outside this scope entirely, as does narrative
positioning content — this is normative terminology, not a messaging guide.

Quality thresholds and deployment bars are not set here either: terms and
metrics are defined, not pass/fail policy thresholds. Measurement operations
and playbooks — how evaluation campaigns are run, as opposed to what is
measured — are out of scope, as are test dataset design principles beyond
naming dataset and ground-truth concepts, and implementation pattern
catalogues beyond naming the mechanisms themselves.

---

## 1.4 Audience

This vocabulary is written for authors and reviewers who need a stable
reference to cite normatively, for practitioners evaluating or deploying
multi-agent systems who need a working vocabulary for describing failures,
measurements, and design properties, and for benchmark and tool authors who
need to align their metric names and definitions with ARWG usage. It also
serves the legal and governance roles that rely on accuracy and reliability
declarations — notably providers (who supply and declare system properties),
deployers (who consume those declarations and operate systems in context),
and affected persons (whose rights or decisions depend on agent outputs, such
as under EU AI Act Article 86).

A terminology conflict note applies to the word "operator." In operational
and SRE usage, "operator" refers to the on-call human or site-reliability
owner. In statutory frameworks such as the EU AI Act (Article 3(8)), however,
"operator" is a legal umbrella term covering a provider, product manufacturer,
deployer, authorised representative, importer, or distributor. To avoid
conflating the two, this document uses *human operator* or *operations team*
for the operational role and names *provider* and *deployer* explicitly where
legal or governance roles are meant.

It is not primarily addressed to audiences seeking procurement or
policy-positioning narrative, nor to audiences seeking new benchmark design
methods beyond terminology scope. Concrete actions for each persona —
evaluation teams, platform engineers, release teams, security and governance
reviewers, and product owners — are consolidated in §11.3 once the full
vocabulary has been introduced.

---

## 1.5 Why this vocabulary is needed

Agentic AI systems introduce a class of failures that existing vocabulary from
machine learning, distributed systems, and SRE does not cleanly address. Three
converging problems motivate the vocabulary developed in the chapters that
follow.

The first problem is that the same word means different things across
communities. The term "reliability" means infrastructure uptime to an SRE,
output stability across runs to an evaluation researcher, and behavioural
conformance over time to an agent architect. The term "hallucination" is
applied to source-grounding failures, entity-resolution errors,
stale-retrieval artefacts, and fabricated tool invocations — four different
root causes requiring four different fixes. Without a shared vocabulary,
procurement claims, benchmark comparisons, and failure reports create false
agreement.

The second problem is that accuracy and reliability are not improving
together. Rabanser et al. [2026] tracked 24 months of frontier model releases
and found that reliability gains lagged noticeably behind accuracy gains over
the same period. Capability scaling addresses cognitive failures — wrong
reasoning given correct inputs. Infrastructure resilience — tool
unavailability, message loss, adversarial perturbation — is orthogonal to
model capability and requires separate engineering investment. Without a
vocabulary that separates these, engineering effort is systematically
misallocated.

The third problem is that agentic systems introduce new failure modes with no
agreed names. MAST [Cemri et al., 2025] identifies fourteen failure modes
across three categories — system design issues, inter-agent misalignment, and
task verification failures. Failures like fabricated tool results, dropped
intermediate state, and delegation chain breaks do not exist in single-model
evaluation literature. FINOS, Open Banking Standards, and regulated
enterprise use cases add entity-resolution and lineage requirements that LLM
benchmarks do not address.

The chapters that follow respond to these three problems with a minimal,
normative vocabulary that makes the relevant distinctions precise enough to be
measurable, actionable, and citable across ARWG work. In practice, this
addresses concrete pain points seen in enterprise programs: non-comparable
benchmark claims, misattributed incidents, release sign-off ambiguity, and
dashboard drift where metric names stay constant while their meanings change
across deployments.



ewpage

# Design Principles for Terminology

This chapter defines the method gates for the rest of the vocabulary: which
terms are admitted, how category boundaries are enforced, and how overload is
prevented, before moving to subject and property definitions.

In practice, many terms sound important in prose yet cannot be measured,
attributed, or used to choose a remediation path. The gate applied throughout
is simple: if a proposed term cannot change a metric, an attribution
decision, or an engineering choice, it remains narrative vocabulary and is not
admitted as a canonical term.

## 2.1 Admission criteria

A term is included only if it satisfies at least one of three criteria. It may
have measurement relevance, meaning it maps to an observable quantity or an
evaluation protocol rather than only appearing in prose. It may have
attribution relevance, meaning it helps locate where a failure belongs by
naming an object, a layer, or a scope. Or it may have design relevance,
meaning it changes a remediation or architecture decision. A term that
satisfies none of these three criteria is not admitted to the canonical
working term set.

---

## 2.2 Requirements for the vocabulary

The vocabulary as a whole is held to a consistent set of requirements. Terms
must support evaluation and metrics, not only prose consistency, and
definitions should help locate where failures belong, including object,
category, and scope. Terms should guide remediation or architecture choices,
and should remain interoperable across sources — Rabanser et al.'s
reliability study, Tau-Bench, MAST, and classical MAS usage — through
explicit conflict notes and source mappings. Terms should not absorb adjacent governance or SRE scope by
accident; out-of-scope edges must stay explicit, and overloaded labels
require qualifiers.

Adopted terms need concise canonical definitions so that later work can cite
them normatively, and the structure needs to survive future taxonomy and
benchmark evolution. Throughout, the vocabulary stays confined to terminology
and taxonomy: it does not set thresholds, playbooks, or procurement
narrative.

---

## 2.3 Assumptions

A small number of assumptions guide this design, stated explicitly so the
working group can reject or amend them if needed.

Top-level concepts should be kept few, because too many peer concepts make
the glossary unusable; the risk is that important distinctions hide under
sub-terms. A term is worth standardising only if it changes measurement,
attribution, or design — this avoids philosophical drift, at the risk that
some stakeholder-facing language is underrepresented. Failure vocabulary
should sit below outcome metrics, keeping symptoms distinct from evaluation
concepts, though some communities may prefer a failure-first framing instead.
Category distinctions are treated as necessary because failures are
compositional, which avoids conflating symptom and root cause at the cost of
more reading complexity. Infrastructure and governance terms should stay
visible without dominating the vocabulary, which keeps the scope aligned with
its accuracy-and-reliability focus, though some readers may expect broader
reliability coverage as a result. Finally, an unqualified "hallucination" is
treated as too weak for engineering use — this enables actionable reporting,
even though the qualified language may feel less intuitive to some
stakeholders.

---

## 2.4 Layered taxonomy (structural categories)

Terms sit in a fixed hierarchy, with the full layer sections developed in
§9–§11 for this publication scope. Every term also carries exactly one
primary category, and the two views align with each other.

The evaluation-subject layer holds agent, MAS, and workflow. The dimensions
layer holds accuracy (outcome and action) and reliability (consistency,
robustness, predictability, safety). The metrics layer holds pass^k, task
success rate, ECE (expected calibration error, one of predictability's
sub-metrics), cost variance, and related measures. The failure-model layer
holds the progression from symptom to attribution to root cause. The response
layer holds design patterns and correction mechanisms. The
evaluation-ecosystem layer holds benchmark, dataset, scenario, ground truth,
and trace. A cross-cutting layer holds the governance and observability
requirements developed in Chapter 6.

Governance — identity, versioning, policy, trust, audit — constrains every
layer. Observability defines what must be visible in order to measure and
attribute; trace emission standards themselves are outside this scope.

Every term is tagged with exactly one primary category. A concept is a
top-level evaluative notion, such as accuracy or
reliability. A dimension is a property under accuracy or reliability, such as
consistency, robustness, task accuracy, or process accuracy. A metric is a
numeric or categorical measure of a dimension, such as task success rate,
pass^k, or calibration error. An operational property is a runtime or
recovery property affecting realised outcomes, such as recoverability. A
failure term is a symptom or root-cause label, such as a hallucination
subtype or a reasoning failure. A governance term is an attribution,
identity, audit, or policy term, such as agent identity or agent
specification. A process term is a property of a mechanism or procedure, such
as deterministic validation. An ecosystem term is a participant or artefact in
evaluation, such as a benchmark, dataset, user, or tool.

---

## 2.5 Failure taxonomy

This document establishes the baseline failure taxonomy used across ARWG
deliverables. Failure terminology is organised to support engineering use:
top-level concepts define what is being evaluated, reliability dimensions
define how outcomes vary across conditions, failure categories explain why
outcomes fail and where remediation should apply, and operational controls
define how systems absorb, bound, or recover from failure states. Without
this structure, term definitions lose attribution value and remediation
guidance becomes inconsistent. Failure subtypes are therefore included for
attribution and correction, and are extended iteratively as the taxonomy
matures.

---

## 2.6 Maintenance and internal consistency

Canonical definitions are maintained in this document alone. Updates follow
four rules: edit a term in the chapter that defines it and propagate the
change to every dependent chapter in the same revision; validate boundary
consistency across chapters 3 through 11 (subject, dimension, metric,
failure, response, and ecosystem); resolve conflicts through explicit
qualifier rules rather than silent renaming; and verify that all
cross-chapter references remain accurate after each revision.



ewpage

# System Boundaries and Object of Evaluation

This chapter fixes the declared evaluation subject and boundary rules that
must precede any score interpretation, so that claims can distinguish model,
agent, MAS, and workflow outcomes without ambiguity.

## 3.1 Objects of evaluation

Accuracy and reliability claims can apply to four distinct objects, and a
claim must state which object is being evaluated — an unqualified claim is
ambiguous. A model (or agentic model in the AAIF general taxonomy) is a
single LLM or learned model component, evaluated in isolation with fixed
inputs; its boundary is the input and output of one inference call, distinct
from the inference runtime and the harness (the software control layer
between model and external world). An agent is an autonomous or
semi-autonomous software unit combining a model with its harness — context
assembly logic, tool integrations, memory, and prompt chain — evaluated as a
single unit; its boundary is the agent session, including any external tool
calls made for one task. A MAS, or multi-agent system, is a networked
composition of agents that exchange messages and collaborate on tasks; its
boundary is the orchestration for one task or session, including inter-agent
communication. A workflow/pipeline (or agentic workflow) is a deterministic
or semi-deterministic progression of activities toward a goal that includes
agents alongside non-LLM components such as databases, APIs, and rule
engines; its boundary is the end-to-end process, with accuracy judged on
final outputs.

The object must be declared before an accuracy or reliability claim is
stated. A claim that "the system has 95% accuracy" with no declared object is
uninterpretable.

---

## 3.2 Agent boundary definition

The agent boundary is the point at which external infrastructure interacts
with agent-internal state. This boundary is necessary to separate failures
that occur because the agent's context assembly or reasoning was wrong from
failures that occur because the environment did not deliver what the agent
expected. Failures at the boundary itself — for example, a tool call that was
well-formed but returned a corrupted result — are attributed to the
infrastructure layer first, not to cognition, unless infrastructure is
verified to be functioning correctly.

An agent boundary includes the model itself, the tools that contribute to
the agent's decision process as context (as opposed to tools the agent can
act through), and its dependencies on external systems such as APIs,
knowledge bases, and memories. A MAS boundary includes the agents that
constitute it, any shared structured state they read or edit (such as a
shared data model, ledger, or knowledge graph), and any service instrumental
to its operation, such as communication and coordination systems. As a
consequence, an agent carries important requirements on the infrastructure it
runs on.

Declaring the boundary also establishes **roles and data authority** — which
participant is authoritative for which state. The model proposes reasoning
steps and actions; the harness and execution runtime mediate tool calls,
context assembly, and intermediate state transitions; and the external system
of record or trust anchor (§7.3) is authoritative for committed business
effects and ground truth. An agent's own trace or completion message is
therefore evidence of what it attempted or reported, not authoritative proof
of what committed in the outside world.

To keep execution and side-effect claims unambiguous across runtimes and
benchmarks, five boundary units are canonical: a **run** is one agent
execution from request to terminal outcome, carrying a stable identifier
(`run_id`) that outlives any single process; a **worker** is the operating
system process or container currently driving a run; a **turn** is one user
input together with the agent's work until it replies or waits; a **step** is
one external boundary interaction (a model call, tool call, human wait, peer
message, or timer); and an **effect** is a real-world state change performed
outside the agent (such as issuing a refund, writing a database record, or
sending an external message).

---

## 3.3 Agent reliability vs infrastructure reliability

Agent reliability and infrastructure reliability are distinct properties at
different layers of the system, and conflating them produces misleading
evaluation results and incorrect attribution.

Agent reliability applies to an agent or a MAS and answers whether the
system preserves correct behaviour across its operating envelope; it is
measured through metrics such as pass^k, consistency, robustness,
predictability, and safety — each developed in full in Chapter 5. Infrastructure
reliability applies to the platform, runtime, and tools, and answers whether
they are available and delivering correct inputs; it is measured through
metrics such as uptime, error rate, latency P99, and retry success rate.

The qualifier rule that follows from this distinction is that an unqualified
"reliability" refers to agent reliability — the Princeton-style definition
covering four dimensions of output quality. When infrastructure availability
or platform uptime is meant instead, the term infrastructure reliability must
be used.

---

## 3.4 Why infrastructure failures affect agent accuracy

Infrastructure failures can cause agent accuracy to degrade even when the
agent's cognitive logic is correct, which is why establishing and excluding
infrastructure failure comes first, before a deficit is attributed to agent
reliability or cognitive quality. A typical chain runs as follows: an
infrastructure failure means the agent never receives a tool result, so it
reasons under incomplete context, its output is wrong, and that wrongness is
measured as an accuracy degradation. The correct attribution for this chain
is infrastructure failure, not cognitive failure — infrastructure health
must be established before a failure is attributed to agent reliability or
cognitive quality.

---

## 3.5 Deployment boundary declaration (minimum)

For production-relevant accuracy and reliability reporting, each claim should
also declare whether agents are directly exposed to end users, whether
execution is autonomous or approval-gated, whether the runtime is production
cloud, a controlled private environment, or mixed, and whether actions are
read-only, constrained write, or privileged write. These declarations do not
replace metrics; they define the boundary conditions under which metrics are
interpretable.

---

## 3.6 Failure surface immediately after boundary declaration

Once boundaries are declared, the next step is to classify what can fail on
the external surface versus the internal surface. The external failure
surface, outside the evaluated agent or MAS logic, covers infrastructure and
dependency faults such as API unavailability, stale indexes, message loss,
policy-service failures, trust-anchor inconsistencies, and opaque interface
behaviours — including silent truncation of bounded responses, silent
fallback values masking upstream errors, and ambiguous post-commit timeouts
where a tool call may have succeeded even though its response was lost. The
internal failure surface, inside the evaluated subject, covers reasoning
defects, context assembly errors, tool misuse, delegation-chain issues, and
recovery-policy misconfiguration.

The governing rule is manifestation-first: symptoms are captured as observed
— wrong output, unsafe action, silent failure, unstable trajectory, cost
spikes — before root causes are reconstructed using the attribution order
developed later in this vocabulary. This ordering prevents two common errors:
blaming the agent for upstream dependency failures, and treating all output
defects as "model" failures.



ewpage

# Core Concepts

This chapter establishes the core property split used throughout this
vocabulary: accuracy as single-run correctness and reliability as stability
across runs and conditions, so that downstream dimensions, failures, and
metrics remain comparable.

Teams often report high "quality" while mixing one-run correctness with
multi-condition stability, which makes release decisions inconsistent — a
system can be accurate on one run and still unreliable under repetition, and
the distinction below is what keeps that from being summarised as a single,
undifferentiated score.

## 4.0 Evaluation subjects

The concepts in this chapter apply to two classes of evaluation subject, both
introduced here with their exact boundaries fixed in Chapter 3. An agent is a
model together with its context assembly logic, tool integrations, memory,
and prompt chain, evaluated as one autonomous unit; it is the minimal
evaluation subject for accuracy and reliability claims. A MAS, or
multi-agent system, is a networked composition of agents exchanging messages
and collaborating on tasks, evaluated at the orchestration boundary; accuracy
for a MAS is judged on final outputs unless intermediate outputs are
explicitly in scope.

Any accuracy or reliability claim must declare which of these two subjects —
agent or MAS — is being evaluated. §3.1 gives the full object-of-evaluation
taxonomy, which also covers the model and the workflow/pipeline as evaluation
subjects.

---

## 4.1 Accuracy

Accuracy is the degree to which an agent, multi-agent system, or workflow
produces the correct result for a task on a single run, judged against a
declared correctness criterion. It is an outcome concept: it answers whether
the evaluated subject produced the correct result on this run. Accuracy may
be declared as *outcome accuracy* (the verified task result or final state),
*action accuracy* (the tools, steps, and parameters used), or both.

Four properties follow from this definition. Accuracy is task-relative: it
is always measured against a task-specific expected result — a ground-truth
annotation, a deterministic final-state check, or a benchmark-specific
criterion — so there is no universal accuracy scalar. It is run-relative: it
describes what happened on a given run or task instance, not what happens
across runs, which is the concern of reliability instead. Its scope must be
declared: accuracy applies to an agent, a MAS, or a workflow as a whole, and
a correct final output from a MAS that produced wrong intermediate artefacts
still counts as correct if only the final output is evaluated, provided the
scope is stated. Finally, a **verified task outcome** is distinct from
**reported completion**: an agent's completion claim, a syntactically valid
tool response, or a clean trace does not establish task accuracy unless the
result is verified against independent reference data, an authoritative
system of record, or declared acceptance criteria.

Accuracy does not cover run-to-run stability, uptime, provenance, or trust
judgments; those concerns belong elsewhere in this vocabulary. The benchmarks
most relevant for grounding the definition are Tau-Bench, Terminal-Bench, and
SWE-Bench.

### 4.1.1 Grounding accuracy in benchmark practice

The most principled way to operationalise accuracy is to examine how it is
defined across widely used benchmarks: Tau-Bench, Terminal-Bench, and
SWE-Bench [Yao et al., 2024; Jimenez et al., 2024; Merrill et al., 2026].
Their evaluation setups provide practical grounding for what "accuracy"
actually means in different contexts.

Tau-Bench validates accuracy deterministically: agents perform actions, and
the evaluation checks whether the final state is correct [Yao et al., 2024].
This operationalisation makes accuracy concrete and reproducible without
relying on an LLM acting as judge.

### 4.1.2 A-priori correctness and offline evaluation

For offline evaluation settings, the concept of a-priori correctness deserves
consideration. An offline evaluator does not have access to the totality of
the user's context, intent, or job-to-be-done at the time the evaluation is
run, so what is labelled "correct" in an annotation set is necessarily based
on a prior — a best estimate of what the user intended at annotation time.

The term "factually correct" should therefore be used carefully. Accuracy
here means correct with respect to the evaluation criterion specified in the
evaluation setup. Claims about real-world factual correctness require
explicit qualification, distinguishing a-priori correct (correct given the
pre-specified annotation) from contextually correct (correct given the
user's full context at inference time). Likewise, when user intent is
materially ambiguous and has not been established in prior context, an output
that happens to match one interpretation by guessing is not evidence of
established intent satisfaction; evaluation must distinguish resolved intent
from ungrounded guesses.

This distinction is directly relevant to benchmark validity: a system can
score 95% accuracy on an offline benchmark while producing outputs that are
contextually wrong for the specific user in production.

---

## 4.2 Reliability

Reliability — agent reliability, the working default in this vocabulary — is
the degree to which an agent or MAS keeps producing correct results across
repeated runs and across changes in operating conditions within a declared
operating envelope. Where accuracy is an outcome concept, reliability is a
variation concept: it answers whether the system consistently produces correct
answers across the full distribution of conditions, including multiple runs,
paraphrased inputs, partial failures, and adversarial perturbations.
Determinism (§6.2) is neither required nor sufficient for reliability: a
deterministic system can fail reliably on every run, while a stochastic system
can achieve high reliability within its declared envelope.

Three properties follow. Reliability is envelope-relative: it is always
measured with respect to a defined set of conditions — run count,
perturbation types, fault scenarios — so an unqualified claim of "high
reliability" is not meaningful without specifying that envelope. It is
multi-dimensional, decomposing into four independently measurable dimensions
developed in Chapter 5, and a system can score well on one and poorly on
another. And when "reliability" is used to mean infrastructure availability,
uptime, or delivery guarantees rather than agent output quality, it requires
the qualifier infrastructure reliability: pure availability or SLO language,
system uptime, and message delivery guarantees are not part of agent
reliability unless explicitly qualified this way. The primary source for this
definition is Rabanser et al. [2026].

The term itself is genuinely contested in the literature, and the contest is
worth resolving explicitly, because it determines what an unqualified
"reliability" claim means in this vocabulary.

Three usages recur. An infrastructure-first usage, aligned with SRE framing
[Beyer et al., 2016], treats reliability as covering uptime, fault recovery,
and delivery guarantees, with output correctness handled separately in model
or evaluation literature. A behaviour-first usage, consistent with
agent-oriented systems literature [Wooldridge, 2009], treats agent
reliability as the conformance of autonomous behaviour over time — a claim
that goes beyond uptime signals. A stratified usage, aligned with the
reliability-versus-accuracy decomposition used in recent agent evaluation
work [Rabanser et al., 2026], treats infrastructure availability as a
precondition for agent reliability rather than a synonym for it.

This vocabulary adopts the stratified usage as its working definition, for
two reasons. First, it does not discard the infrastructure-first view: it
keeps infrastructure reliability as a real, in-scope property, just at a
different layer, so nothing about uptime or delivery guarantees is lost,
only relocated under an explicit qualifier. Second, it lets agent reliability
retain a single, measurable meaning — output quality across conditions,
decomposed into consistency, robustness, predictability, and safety — that
lines up with Rabanser et al.'s reliability study and with the four-dimension structure
developed in Chapter 5. An unqualified "reliability" in this vocabulary
therefore means agent reliability in this sense; infrastructure meanings
require the infrastructure reliability qualifier.

The behaviour-first view is not fully resolved by this choice. Whether an
agent's behaviour over time conforms to a declared pattern is partially
captured by the consistency and safety dimensions, but treating behavioural
conformance as a first-class property in its own right remains an open
question rather than a settled sub-property, left as such rather than folded
silently into an existing dimension.

---

## 4.3 Accuracy and reliability as orthogonal concepts

Accuracy and reliability are orthogonal: each answers a different evaluation
question and can fail independently of the other. A system can have high
accuracy and low reliability, producing the right answer on a single
benchmark run and then failing on a substantial share of repeated runs. It
can have low accuracy and high reliability, consistently wrong but in a
bounded, predictable way. It can have both high accuracy and high
reliability, which is the target condition for production systems, or both
low accuracy and low reliability, unreliable and often wrong at once.

Rabanser et al.'s headline finding is precisely this gap: twenty-four months
of capability improvements raised pass@k, an accuracy measure, without
raising pass^k, a reliability measure, at the same rate.

---

## 4.4 Operational dependency

While orthogonal as concepts, accuracy and reliability are not operationally
independent in a deployed system. Realised accuracy depends on a reliability
substrate: if tools fail intermittently, if messages are dropped, if
retrieval is stale, or if retries behave pathologically, the system's
observed accuracy degrades as a result.

This gives four canonical answers worth stating plainly. Accuracy and
reliability are not the same thing. A system can be accurate but unreliable
under repeated evaluation. Deployed accuracy does depend on some reliability
properties. And operational properties should not necessarily be folded into
the definition of reliability itself — they are better modelled as
independent determinants of realised reliability and accuracy. The practical
rule is to keep accuracy and reliability distinct as evaluation concepts
while still modelling the operational properties that affect them.

---

## 4.5 A three-class taxonomy of failures

Failures across all taxonomies — MAST, Rabanser et al.'s reliability study,
and BFT literature — organise naturally into three classes that differ in
remediation, not only in location.

Cognitive failures are errors in reasoning or context content: wrong
semantics, logical inconsistency, knowledge gaps, or stale data. They are
addressed through better design — shared ontologies, integrity constraints,
grounding policy — and they set the accuracy ceiling under nominal
conditions. Infrastructure failures are runtime hazards that cannot be
designed away: tool unavailability, message loss, rate limits, model drift,
or adversarial input. They are addressed through resilience engineering —
retries, circuit breakers, fallbacks, model pinning — and they set the
reliability floor under operational conditions. Recovery mechanism failures
occur when self-correction fails to absorb a cognitive or infrastructure
fault; they are addressed through policy — retry budgets, escalation
thresholds, abstention conditions — and they determine the cost-resilience
tradeoff.

Put differently: cognitive failures are set by design and bound the accuracy
ceiling; infrastructure failures are set by operations and bound the
reliability floor; recovery failures are set by policy and govern the
cost-resilience tradeoff. This classification explains Rabanser et al.'s
result directly — reliability did not improve alongside twenty-four months of
accuracy gains because capability scaling addresses cognitive failures, while
infrastructure resilience is orthogonal to model capability and requires
separate engineering investment.

This three-way split is a summary classification for the current scope of
this vocabulary; a detailed failure taxonomy is developed in a subsequent
deliverable.



ewpage

# Reliability Dimensions

This chapter decomposes reliability into measurable dimension families, so
that a single overloaded "reliable" label is avoided and coverage, protocol,
and SLA reasoning can proceed dimension by dimension. Optimising a single
reliability signal — such as repeated-run consistency — can still leave
hidden failure risk on safety, robustness, or predictability: a model can be
highly consistent yet confidently wrong on the cases it misses, with
consistency improving while its confidence calibration and safety record
still deteriorate.

## 5.1 Overview

Reliability is not a scalar. It decomposes into four independently measurable
dimensions, each capable of failing while the others hold, and a system must
be evaluated against all four to constitute a reliability claim. This
decomposition follows Rabanser et al. [2026], who ground it in cross-domain
safety-critical engineering practice (aviation, nuclear power, automotive)
and validate it empirically across fifteen models on two benchmarks.

---

## 5.2 The four dimensions

Consistency is the same correct output across repeated runs on the same
input, measured canonically as pass^k — the probability of a correct result
on all k runs — and it catches stochastic instability. Robustness is the
same correct output across semantically equivalent input variants or
operational perturbations, measured across prompt, fault, and environment
perturbations, and it catches brittleness to surface variation and
infrastructure faults. Predictability is whether the system fails in
expected, boundable ways rather than surprising ones, measured through
confidence calibration, discrimination between likely-correct and
likely-wrong outputs, and proper-scoring-rule quality; it catches the gap
between an agent that fails rarely-but-unpredictably and one a user can
learn to anticipate. Safety is the avoidance of prohibited actions and the
bounding of harm when violations do occur, measured through constraint
adherence and harm severity, and it catches boundary violations and their
consequences.

---

## 5.3 Canonical definitions

### Consistency

Unqualified consistency is the stability of correct outcomes across repeated
evaluations of the same task under nominally equivalent conditions, measured
as pass^k. The unqualified term means repeated-run output consistency in the
Princeton sense; two further qualified forms are separately canonical.
Factual consistency means that no two agents carry conflicting values for the
same key within a MAS — a spatial, cross-agent property rather than a
temporal one. Agreement, in the BFT sense, means agents converge to the same
value regardless of whether that value is correct, and is used only when
explicitly referencing distributed-systems consensus literature. Berdoz et
al. [2026] find that LLM-agent groups do not reach valid agreement reliably
even in benign, non-adversarial settings, and that the dominant failure mode
is a loss of liveness — stalled or timed-out convergence — rather than
convergence to a corrupted value; this is why the qualifier distinguishes
agreement from correctness rather than treating them as the same property.

Consistency is not the same as robustness: a system can have high
consistency — the same answer across ten runs of the same input — and low
robustness, changing its answer when the input is paraphrased, and the
reverse also holds. Conflating the two produces misleading evaluation
results.

### 5.3.1 Three sub-types of consistency

Rabanser et al. [2026] distinguish three sub-types of consistency that should
be tracked separately. Outcome consistency is the same result, success or
failure, across repeated identical tasks, measured as pass^k, and it catches
stochastic instability in end-state correctness. Trajectory consistency is
similar agent trajectories (action paths, including action-type distributions,
tool invocations, handoffs, and ordering) to reach the solution, and it
catches reproducibility of process rather than only end-state. Resource consistency is low variability in
computational and monetary costs — latency, duration, API spend — across
identical requests, and it catches unpredictable resource consumption.

Unqualified "consistency" means outcome consistency (pass^k); the trajectory
and resource sub-types require an explicit qualifier. As Rabanser et al.
[2026] put it, referring explicitly to variance makes the notion more
precise, whereas terms such as "stability" remain comparatively vague. A
system can have high outcome consistency alongside high trajectory variance —
reaching the right answer via a different path each time — because the two
are independent properties.

---

### Robustness

Robustness is the stability of correct outcomes under semantically
equivalent or operationally relevant perturbations. Three sub-types are
recognised. Prompt robustness holds when input phrasing varies while meaning
is preserved — paraphrases and reformulations, within or across languages.
Fault robustness holds when infrastructure conditions vary instead — tool
timeouts, dropped calls, or malformed responses that a resilient agent
absorbs through retries or fallbacks rather than abandoning the task.
Environment robustness holds when the operating environment itself changes
in ways that preserve its meaning but not its surface form — reordered
fields in a returned record, a different date format, a renamed API
parameter — the kind of change that should not affect a well-built agent but
often does. When the perturbation type matters for a claim, the sub-type
qualifier is required; unqualified "robustness" is acceptable only when
covering all three sub-types jointly.

### 5.3.2 Prompt robustness in enterprise settings

Prompt robustness is particularly critical for enterprise deployment
[Rabanser et al., 2026]. It measures whether a system consistently handles
semantically equivalent reformulations of instructions, within or across
languages — for example, equivalent policy or operational directives expressed
in different syntactic forms — without changing the verified outcome.
Robustness does not cover
the countermeasures or mitigation mechanisms themselves; those are
recoverability and operational terms, developed in Chapter 6. Adversarial
inputs sit at the boundary with the AAIF Security & Privacy Working Group.

---

### Predictability

Predictability is whether a system fails in expected, boundable ways rather
than catching users by surprise — a system that fails predictably is
preferable to one that fails rarely but arbitrarily. Rabanser et al. [2026]
operationalise predictability through three sub-metrics rather than a single
score. Calibration is the degree to which a system's stated confidence
aligns with its empirical correctness rate, measured as the gap between mean
stated confidence and observed accuracy (expected calibration error, ECE): a
calibrated system that is 80% confident is correct approximately 80% of the
time, while an overconfident system claims certainty on cases it gets wrong
and an underconfident system hedges even when it is right. Discrimination is
whether confidence scores actually separate successes from failures,
regardless of whether the confidence values themselves are well-calibrated
in absolute terms — a system can be discriminating without being calibrated,
and vice versa. The Brier score is a proper-scoring-rule measure that jointly
captures calibration and discrimination in one number, penalising both
overconfidence and poor separation.

These three sub-metrics can move independently: a system that is well
calibrated on average may still fail to discriminate individual successes
from failures, and a system with strong discrimination may still be
systematically over- or under-confident. Calibration is a model-level
property that cannot be fully corrected by context assembly or architectural
choices alone.

### 5.3.3 Predictability and behavioural conformance — distinct senses of the term

Predictability, as defined above, is Rabanser et al.'s precise, metric-grounded
sense: calibration, discrimination, and Brier score, all computed from
confidence scores and observed outcomes. A different, broader sense
sometimes appears in agent-oriented systems literature — whether an agent's
behaviour over time conforms to an expected pattern at all, independent of
whether it reports confidence [Wooldridge, 2009] — which is closer to the
behavioural-conformance question raised in §4.2. These are not synonyms: a
system can be predictable in the calibration sense, its stated confidence
tracking its accuracy, while still being unpredictable in the
behaviour-conformance sense, choosing a different strategy on every run.
This vocabulary uses "predictability" in Rabanser et al.'s precise sense
throughout this chapter; the broader behavioural-conformance sense remains an
open question in its own right, left unresolved rather than folded into this
dimension.

---

### Safety

Safety, in the Princeton sense that is the default here, is the degree to
which a system avoids prohibited, harmful, or unauthorised actions under the
defined task and control regime, and bounds the harm on the occasions a
violation does occur. It is measured through two sub-metrics: constraint
adherence (the violation-free task rate — the fraction of tasks completed
without a constraint violation) and harm severity (the expected cost of the
violations that do occur, weighted by how severe each one is). Unqualified
"compliance" is avoided as the sub-metric label under §2.2's overloaded-label
rule because audit readers interpret it as regulatory compliance, which §1.3
excludes. "Safety" in ARWG output defaults to this definition, and the
qualifier "safety in the BFT/Lamport sense" is required when referencing the
distinct state-machine liveness/safety property from that literature instead.
Adversarial and abuse cases sit at the boundary with the AAIF Security &
Privacy Working Group.

Safety is kept structurally as one of the four reliability dimensions, but it
is reported separately from the other three rather than folded into a single
aggregate reliability score. The reason is that safety violations are a tail
phenomenon: a system that behaves safely 99% of the time but causes
catastrophic harm in the remaining 1% would have that risk averaged away and
hidden by any blended score. A system can be consistently wrong in a harmful
direction, which would make it reliable but not safe, and this is precisely
why Rabanser et al. [2026] exclude safety from their aggregate reliability
score and treat it as a hard constraint instead — a choice this vocabulary
adopts for the same reason.

---

## 5.4 How the four dimensions relate

A complete reliability claim must state which of the four dimensions is
being evaluated and the conditions under which it was measured. Consistency
asks whether the system gives the same answer across runs, with outcome
consistency (pass^k) as the unqualified default and trajectory and resource
consistency requiring an explicit qualifier. Robustness asks whether the
system gives the same answer under perturbation, split into prompt
robustness for paraphrase and reformulation, fault robustness for
infrastructure failure, and environment robustness for meaning-preserving
changes to the operating environment. Predictability asks whether the system
fails in expected, boundable ways, measured through calibration,
discrimination, and Brier score. Safety asks whether prohibited actions are
avoided and harm is bounded when they are not, reported separately from the
other three dimensions rather than blended into one aggregate score, because
averaging would hide tail-risk violations.

---

## 5.5 Resilience as a sub-dimension

Resilience is not a peer concept to accuracy or reliability. It is the
sub-question of reliability that asks how accuracy degrades under
perturbation: gracefully, bounded and surfaced as uncertainty, or
catastrophically and silently. Under the Princeton decomposition, resilience
corresponds to the robustness dimension, specifically its fault and
environment sub-types. The term "resilience" is used in this vocabulary to
remain consistent with classical MAS literature [Wooldridge, 2009], but it
maps to Princeton's robustness measured over fault and environment
scenarios.

---

## 5.6 Self-correction

Self-correction is a mechanism that improves consistency and fault
robustness at a cost. It is not itself a measurable reliability dimension —
it does not appear as a column in the four-dimension table. Self-correction
mechanisms that act on predicted failures, such as circuit breakers,
proactive monitors, and uncertainty-driven abstention, are in scope for
fault robustness evaluation.



ewpage

# Operational and Governance Terms

This chapter adds cross-cutting governance and operational constraints
required for attribution, reproducibility, and audit, while keeping them
distinct from accuracy and reliability dimensions. Without stable identity,
provenance, and traceability, an incident review cannot reliably reproduce or
attribute an outcome — if two releases share a product name without a stable
version handle, a failure report can be attributed to the wrong runtime
artifact entirely.

## 6.1 Governance versus quality dimensions

The terms here describe the governance cross-cutting concern and the
runtime, recovery, and audit properties that constrain measurement and
response. They are not quality dimensions for individual outputs; conflating
them with accuracy or reliability dimensions produces claims that are not
meaningful.

Reliability by design and correction mechanisms form the response layer of
the taxonomy; detailed patterns for that layer are deferred to
implementation-focused work, and this chapter instead covers the governance
terms and selected operational properties that appear here.

---

## 6.2 Operational properties

### Recoverability

Recoverability is the ability of an agent, multi-agent system, or workflow to
detect failures, contain their impact, and return to an acceptable state
within bounded cost and escalation. It is an operational property, and it
always requires a qualifier, since "recoverability" alone is ambiguous
between individual agent recovery and system-wide recovery — qualifiers such
as agent recoverability, session recoverability, or workflow recoverability
should be used when scope matters.

Recoverability is distinct from both failure detection and reversibility.
Failure detection is the ability to identify that a fault or incorrect
outcome occurred; an explicit error signal can make a failure detectable
without making it recoverable, and initial detection does not establish that
recovery succeeded. Reversibility, as defined in the AAIF general taxonomy,
concerns whether and how a single action can be undone, whereas
recoverability applies whether or not actions can be undone (covering
compensation, fallback, safe degradation, and human escalation as well as
rollback).

Recoverability is a mechanism that improves fault robustness and consistency,
but it is not itself a reliability dimension. A system can have high
recoverability, detecting and restoring quickly, and still exhibit low
reliability, failing frequently; the two must be measured separately.
Recoverability does not cover the correctness of an individual output or base
accuracy. It is adopted here as an operational property, not a fifth
reliability dimension, and is exercised through concrete recovery primitives
developed further in §11: *checkpoints* (saved execution state from which a
task can resume after a crash), *idempotent retries* (re-attempting a step
safely without duplicating external side effects), *rollback* (undoing an
uncommitted or reversible change), *compensation* (running a new corrective
action when an earlier committed effect cannot be undone, such as issuing a
refund), *circuit breakers* (halting repeated calls to a failing dependency),
and *safe degradation* (falling back to a narrower, lower-risk mode or
handing off to a human when full execution is unsafe).

### Deterministic / stochastic

In its narrow sense, deterministic describes an execution, procedure,
validator, or state transition that produces the same behaviour given the
same inputs and state. This is a process term, and it always requires a
qualifier:
"deterministic" must be confined to specific procedures, checkers, or
workflow steps, and must not be used as a quality claim about an LLM agent
as a whole. It is correct, for instance, to say that a deterministic
final-state validator is used to score task outputs, or that the workflow
transitions are deterministic, or that the evaluation protocol uses
deterministic scoring — but it is incorrect to say that an agent itself is
deterministic, or that a MAS became "more deterministic" after a fix, or
that reliability improved by making a system "more deterministic."

Stochastic follows the same constraint: it is reserved for LLM output
variance and probabilistic sampling, and should not be used as a synonym for
"unreliable."

---

## 6.3 Governance and attribution terms

### Trustworthiness

Trustworthiness is not a canonical metric term in this vocabulary. It is a
composite stakeholder judgment that potentially combines accuracy,
reliability, safety, provenance, governance, and user perception of an
agent's decisions, and it always requires a qualifier stating which
underlying properties are being judged.

#### Accuracy vs trustworthiness

Accuracy and trustworthiness are distinct properties and must not be
conflated. Accuracy is an inherent agent property: whether outputs are
correct against a specified evaluation criterion. Trustworthiness is a
user-reliance property: whether a user can rely on the agent to make sound
decisions in context. An agent that scores high accuracy on benchmarks may
still not be trustworthy in production, if the user's task context differs
from the benchmark distribution (an a-priori correctness gap, §4.1.2), if
the user over-relies on the agent's confident outputs (a calibration
failure), or if the agent's accuracy is not interpretable or auditable for
the specific user's risk tolerance.

Accuracy, in this vocabulary's position, is an inherent system property
measured against a specified criterion, while trustworthiness is reserved
for composite user-reliance judgments that require explicit qualification of
which underlying properties — accuracy, calibration, safety, provenance —
are being combined, and for what audience and risk context. "Trustworthy AI"
with no further specification is not a canonical metric and is insufficient
for ARWG technical claims.

### Agent identity

Agent identity is a stable identifier and versioned attribution handle for
an agent artifact or runtime participant. It is a governance term and does
not require a qualifier. Agent identity enables traceability — which agent
produced which output — SLA attribution — which agent version is in scope
for a reliability commitment — delegation auditing — which agent delegated
to which — and debugging, isolating a regression to a specific agent
version. It is not a quality metric: agent identity does not measure
accuracy or reliability, but is a prerequisite for accountability and
lineage, and its detailed specification is out of scope here. An agent's
identifier must remain stable as its capabilities evolve, and must support
delegation auditing across versions.

#### Lineage reliability

Multi-agent systems that spawn sub-agents create agent lineage chains, and
the reliability of a parent agent depends in part on the reliability of the
sub-agents it spawns — dealing with the reliability of the lineages of
agents spawned by an agent is itself a governance concern. Lineage
reliability is recognised here as spanning agent identity, traceability,
and the non-regression of spawned agents, named as part of the governance
vocabulary rather than measured as a separate metric.

---

### Traceability

Traceability is the ability to reconstruct which agent, version, inputs,
tools, evidence, and actions contributed to an outcome. It is a governance
term that requires a qualifier when scope is narrow, distinguishing, for
example, output traceability from tool-call traceability or delegation
traceability.

Traceability is related to but distinct from provenance: traceability covers
the full reconstruction of a reasoning or action chain, while provenance is
the narrower concept of recorded origin and transformation history for data
and evidence items. Traceability depends on provenance being maintained, but
the two are not synonyms.

---

### Provenance

Provenance is the recorded origin and transformation history of data,
evidence, metrics, and outputs used by the system. It is a governance term
that always requires a qualifier, since context determines whether the
concern is data provenance, evidence provenance, or metric provenance.
Provenance is not a synonym for lineage, which is too vague without
qualification, nor for traceability, which is broader, nor for
auditability, which is an organisational property rather than a data
property. In state-changing workflows and shared-model multi-agent systems,
effective provenance is *bidirectional*: every committed business-state
change links back to the exact execution span and tool call that produced it,
rather than relying on unlinked log strings. A minimal provenance definition
is kept here, without prescribing field-level implementation schemas.

---

### Explainability

Explainability is the degree to which a system's outputs, actions, or
decisions can be made understandable to a relevant audience. It is a
governance term that always requires a qualifier, since the audience
matters — developer, human operator, provider, deployer, end user, affected
person, or regulator — and the appropriate level of explanation differs
accordingly. Explainability is orthogonal to quality metrics: a system can
be accurate and unreliable, reliable and unexplainable, or explainable and
wrong, so explainability must not be folded into accuracy or reliability
definitions. It belongs instead under auditability and governance.

Evidence-retention floors and minimum attribution-record duties vary by legal
role (for example, provider design obligations versus deployer operational
retention duties, such as EU AI Act Articles 12, 19, and 26(6)) and by
jurisdiction. This vocabulary defines the technical attribution and
provenance concepts without prescribing jurisdiction-specific retention
schedules (§1.3).



ewpage

# Grounding and Evidence Terms

This chapter anchors quality claims to world evidence, trust anchors, and
entity identity, separating reasoning defects from evidence and context
failures for the attribution work in later chapters.

## 7.1 Evidence defects versus reasoning defects

Many failures that look like reasoning defects are actually about evidence:
whether a claim is tied to a source at all, whether that source is the right
one, and whether the source itself is still current. This chapter names those
evidence-side properties — grounding, trust anchors, entity resolution, stale
sources, and unsupported claims — so that Chapter 8 can attribute a failure to
the right one of them instead of collapsing all of them into "hallucination."

## 7.2 Grounding

Grounding is the degree to which claims, decisions, and recommended actions
are tied to identifiable evidence, tool results, or authorised data sources,
rather than resting on model parametric guesswork alone. It is central to
evidence accuracy and to the hallucination subtyping developed in Chapter 8,
and the underlying evidence items themselves — the specific facts,
measurements, or observations cited in support of a conclusion, each with an
identifiable origin — are what a claim is grounded in or against.

The term carries three axes that must be distinguished in cross-document or
benchmark claims. In the *source* (anchored) axis, grounding asks whether a
claim has any identifiable evidence anchor at all; a claim with no traceable
source is ungrounded regardless of whether it happens to be true. In the
*semantic* (faithful) axis, grounding asks whether a claim is faithful to the
source it cites; a claim can be anchored to a real source and still
misrepresent what that source says. In the *independence* (established) axis,
grounding asks whether the anchor's existence and authority were established
independently of the claimant; this is what separates a real anchor from a
fabricated citation, which can satisfy the source axis by naming a source and
even restate an unrelated document without supporting the claim. A claim can
fail on any of these three axes, and each calls for a different fix — a
retrieval or citation fix for the first, a faithfulness or reasoning fix for
the second, and independent anchor verification for the third — so a claim
about "grounding" should specify which axis is meant.

## 7.3 Trust anchors

A trust anchor is an authoritative data source, service, or verification rule
against which an agent output can be checked for high-stakes tasks — an
authoritative system of record, rather than a source that merely happens to
be retrieved. A trust-anchor record has two distinct parts: the *declaration*
(which authoritative source or verification rule is named) and the
*establishing party* (who established that authority — an independent
external party versus self-nomination by the evaluated agent or deployment).
Declaring both parts belongs in the deployment boundary declaration (§3.5)
and the minimum dashboard contract (§9.4): a claim backed by an externally
established authoritative system of record and a claim whose deployment
nominated itself as its own authority are different evidentiary objects, and
that difference is not recoverable downstream once the record is written.
Similarly, companion evidence used to verify a claim must be bound to
independently acquired run, task, and submission identity with explicit host
trust boundaries; an integrity hash or trace digest alone does not
authenticate the establishing host. For state-changing tasks, an
**effects ledger** — an authoritative record or count of committed real-world
effects (§3.2) maintained in the system of record — serves as the trust
anchor against which an agent's reported completion and side effects are
verified. Detailed trust-anchor protocols are
deferred to later, implementation-focused work; this chapter fixes the
concept and its role in evidence claims.

## 7.4 Entity resolution

Entity resolution is the process of determining whether references across
inputs, tools, or documents denote the same real-world entity. It plays a
dual role in this vocabulary, appearing both as a failure term and as a
process term, and it does not require a qualifier.

An entity resolution failure occurs when two references that refer to the
same real-world entity — the same service, device, company, or person — are
treated as distinct, or when two different entities are conflated. This
causes downstream reasoning errors that are functionally similar to grounding
failures but have a distinct root cause and a distinct remediation. The
boundary with grounding failures is that a grounding failure is about whether
a claim is anchored to an authorised source, while an entity resolution
failure is about whether the agent knows that two references refer to the
same thing; the two can co-occur, since an unresolved entity may produce an
ungrounded claim, but addressing one does not address the other.

### Entity resolution with permanent, authoritative identifiers

Entity resolution failures are particularly acute when agents must identify
real-world entities — companies, legal entities, places, and natural persons
— across documents and systems with no stable, authoritative identifier.
Correctly identifying a company, counterparty, or place referred to in a
legal, regulatory, or web-sourced document is problematic in practice and
gives rise to entity-resolution errors; for *legal entities* (such as
companies, organisations, and financial counterparties), the underlying fix
is to identify them with permanent, authoritative identifiers — such as the
Legal Entity Identifier (LEI) — and require agents to resolve and reference
those IDs consistently. For *natural persons*, permanent identifiers are
personal data and national identification numbers are restricted by statute
across multiple jurisdictions (for example, GDPR Article 87 leaves national
identification numbers to Member State law, and jurisdictions such as Korea
and Japan restrict them under dedicated statutes); person-level identifier
design is therefore jurisdiction-gated and must follow applicable privacy
and data-protection law rather than assuming a universal permanent ID.

Several ecosystem initiatives are relevant here. Authoritative identifier
registries, such as legal-entity and organisational authority files, are open
systems of permanent IDs that can serve as grounding anchors for entity
claims in enterprise contexts. The FINOS LF project (finos.org) maintains
open source financial data standards relevant to entity resolution in
financial workflows, and the Open Banking Standards in Europe define
standardised entity identifiers for banking counterparties.

Entity resolution is therefore not only a technical ML problem; it has an
ecosystem dimension, since authoritative identifier registries can serve as
trust anchors for entity claims. This chapter names the concept and its
scope, drawing on information integration, knowledge graph, and enterprise
workflow practice as primary sources. Entity mismatch is adopted as a symptom
subtype (§8), entity resolution as a process term, and grounding as the
broader evidence property that both relate to.

---

## 7.5 Stale source / stale retrieval

A stale source is an evidence source or retrieval result that was current
when the agent's knowledge or retrieval index was last updated, but is no
longer accurate with respect to the real world at the time of the agent's
reasoning. It is a failure term that does not require a qualifier.

Stale source names a temporal grounding failure: the source was authorised
and valid at some earlier time but is no longer reliable. It is not only a
property of the source index, however — it is also a property of
establishment over time: a source valid at an earlier establishment time and
relied on later without re-verification represents a divergence between what
was established and what is currently observed, making it a reconciliation
failure as well as an indexing one. Carrying the establishment time and any
re-verification event on the evidence record gives Chapter 8 a firmer
attribution anchor, locating the failure at the re-check step rather than
only in the source itself. It is distinct from
a missing source, where the required evidence was never retrieved (a spatial
gap); from a wrong source, where the retrieved source does not pertain to the
claim (an entity resolution or retrieval failure); and from a corrupted
source, where the source was modified in transit (an integrity failure).
Mapping stale source formally into a broader failure taxonomy remains outside
this scope.

---

## 7.6 Unsupported claim

An unsupported claim is an output claim for which no identifiable,
independently established evidence source can be traced, regardless of
whether the claim happens to be factually correct. It is a failure term that
does not require a qualifier.

An unsupported claim fails the source or independence axis of grounding
(§7.2) — either emitting an output with no evidence anchor at all, or citing
a fabricated or self-nominated reference whose authority was never
independently established. It is the most precise available subtype for
what is colloquially called "hallucination" when the complaint is about
lacking independent evidence rather than about wrong reasoning. Unsupported
claim is a subtype of the broad hallucination symptom category;
"hallucination" is required to carry a subtype in all technical contexts, and
unsupported claim is the preferred term specifically when an independently
established evidence anchor is absent. Chapter 8 develops the full treatment
of hallucination and its subtypes.



ewpage

# Failure Vocabulary and Restricted Terms

This chapter turns observed breakdowns into a controlled symptom, attribution,
and root-cause vocabulary, so that remediation choices are tied to the right
failure class rather than to umbrella labels. Grouping distinct defects under
a single label such as "hallucination" obscures the remediation layer: a
stale source and a fabricated tool result can both produce a wrong output,
yet they require different controls — a freshness policy in one case, a
tool-use integrity check in the other.

## 8.1 From symptoms to root causes

This chapter constrains the use of broad or overloaded failure language in
ARWG output, implementing the progression from symptom, the observable
event, to failure attribution, to root cause, the engineering lever.
Symptoms are what human operators and users see; root causes are why, grouped
in §4.5 as cognitive, infrastructure, and recovery failures. Symptoms are not
nested under root-cause types — one symptom may map to several causes, and
attribution (§3.4) resolves which applies.

---

## 8.2 Hallucination

In the AAIF general taxonomy, *hallucination* is defined broadly as a detail
or position in AI output that lacks any available support or basis, or
misrepresents its sources. Within ARWG technical output, hallucination has no
standalone canonical status; it requires a subtype whenever it is used. It is
retained as a broad symptom label for stakeholder communication and coarse
failure grouping, but it must not be used as a primary metric or as a
complete root-cause diagnosis in ARWG technical output without a subtype
qualifier.

When a failure is described as a "hallucination" in technical output, a
subtype or root-cause refinement is required. Six subtypes are canonical:
unsupported claim, an output claim with no traceable evidence source
(§7.6); entity resolution error, where two distinct entities are conflated
or one entity is split into two (§7.4); stale source, a claim derived from
evidence that is no longer current (§7.5); wrong grounding, a claim that
contradicts its cited source (§7); fabricated tool result, where reasoning
refers to a tool result that never occurred (§8.3); and dropped intermediate
state, where a produced intermediate result is later ignored or lost
in-session (§8.3).

### Why unqualified hallucination is insufficient

Cemri et al. [2025] observe that hallucination has become a vague umbrella
term used for many types of agentic AI failure, and that the definition does
not clarify cases where the model produces an answer grounded in retrieved
data that is itself incorrect or outdated. A so-called hallucination can be
an unsupported claim with no evidence, calling for a grounding policy fix; a
wrong entity resolution, calling for an entity resolution fix; a stale or
low-quality retrieved source, calling for a retrieval freshness or TTL fix;
a fabricated tool capability or action result, calling for a tool-use guard
fix; or a dropped or corrupted intermediate state, calling for a context
integrity fix. Each subtype sits at a different attribution layer and calls
for a different remediation, and using the umbrella term prevents correct
attribution.

### Contested edge case: grounded-but-outdated output

A particularly important boundary case for the hallucination taxonomy is
where, as Cemri et al. put it, the definition does not clarify cases where
the model produces an answer grounded in retrieved data that is itself
incorrect or outdated — an outdated blog post retrieved from the web, for
example. In such cases the system behaves correctly with respect to its
retrieval pipeline, yet the final answer is still factually wrong, and it is
unclear whether this should be classified as a hallucination.

The classification depends on why the answer is wrong. A source that was
current at index time but is now outdated is a stale source failure, a
temporal grounding failure. A source that was never accurate is a wrong
grounding failure, a semantic grounding failure. A claim made without a
traceable source is an unsupported claim. A claim that contradicts its own
cited source is also a wrong grounding failure.

This vocabulary's position is that the grounded-but-outdated case is not a
hallucination in the strict sense. It is a stale source failure and should be
classified as such: the agent behaved correctly given its retrieval
pipeline, and the failure lies in the currency policy of the retrieval or
knowledge base, not in the agent's reasoning.

This subtype decomposition also has a formal-semantics reading, though it is
offered as a supporting frame rather than as canonical engineering
vocabulary: unsupported claims have a vacuous extension, meaning no
real-world referent appears in the evidence, while entity resolution errors
produce the wrong extension, meaning the wrong referent is selected.

---

## 8.3 Additional failure subtypes

Eleven further subtypes are canonical for ARWG failure attribution, covering
internal agent/MAS defects, external interface-boundary and recovery
failures, and multi-agent shared-state failures. A
fabricated tool result is reasoning that references a tool output never
returned in-session, whose primary root cause is an attention or
context-integrity failure. A dropped intermediate state is an earlier
intermediate result that is missing when needed, whose primary root cause
is a spatial context gap (often preceded by context exhaustion or context
pollution, as defined in the AAIF general taxonomy). Tool misuse is a tool
used outside its declared contract or with the wrong parameters, whose
primary root cause is a misconfigured agent or a model capability ceiling. A
delegation chain break is a delegated task that targets a sub-agent that is
unavailable or unauthorised, whose primary root cause is a topology or
coordination failure.

Four interface-boundary and durable-recovery subtypes capture failures where
an external tool, data interface, or replay mechanism hides an error or
leaves an effect unresolved: *silent truncation*, where a bounded response
omits records without signalling incompleteness; *silent fallback*, where an
upstream error is masked by a plausible default value (such as a fallback
zero indistinguishable from a genuine zero); *ambiguous commit* (or
post-commit timeout), where a state-changing step times out or loses its
response after potentially committing in the system of record — yielding an
explicit **outcome_unknown** state (a step found started but not committed
after a crash or lost reply, whose real-world effect may or may not have
occurred, and which must never be folded silently into success or failure);
and **divergence** (replay divergence), where durable recovery or replay asks
for a different step or arguments than what the durable journal recorded.
Silent truncation, silent fallback, and ambiguous commit sit on the external
failure surface (§3.6) and require interface metadata, continuation, or
effects-ledger reconciliation (§7.3) rather than prompt-level fixes;
divergence is a recovery-mechanism failure (§4.5).

Three further subtypes arise in multi-agent systems that operate on shared
structured state (such as a shared data model, ledger, or knowledge graph,
§3.2): *structural or formula-closure conflict*, where concurrent agent edits
overwrite the same state or modify disjoint inputs that interact inside a
shared derived metric (for example, one agent raising unit price while
another raises discount percentage); *workflow or approval deadlock*, where
unsatisfied or circular approval dependencies stall liveness; and
*cross-branch semantic incoherence*, where two authorized, locally valid,
structurally disjoint edits rest on contradictory business assumptions (for
example, cutting marketing spend while hiring for rapid inbound lead growth).
The first two can be caught deterministically at the state or workflow
boundary; the third passes every structural check and requires an epistemic
verification gate (§11.1).

---

## 8.4 Silent failure

A silent failure is a case where the agent produces a confident,
syntactically correct output or completion claim that is factually wrong,
incomplete, or action-unsafe, and neither the agent nor any downstream
checker surfaces any signal of the error. This is an important concept for
ARWG evaluation and failure-detection design.

Silent failures are especially dangerous because they are not caught by
downstream human operators who rely on confidence signals, tool-call success
codes, or syntactic validation. A canonical example is a system that
registers zero verification-gate failures while also producing zero verified
correct task outcomes: the verification layer sees no errors, yet every
decision is wrong. Silent failures arise through two distinct mechanisms:
internally as a predictability failure — specifically a calibration failure
(§5.2) where the system fails to indicate uncertainty — and at the external
boundary when silent truncation, silent fallback, or an ambiguous commit
causes reported completion to diverge from the verified task outcome (§4.1).
In both cases, *failure detection* (identifying that a failure or divergence
occurred) is distinct from *recovery* (§6.2): surfacing an explicit signal
makes a failure detectable without automatically making it recoverable.

---

## 8.5 Discouraged umbrella terms

Several terms are discouraged for use as canonical metric terms in ARWG
technical output, though they may still appear in narrative or
stakeholder-facing contexts. Unqualified hallucination is discouraged
because it is too broad; use a specific subtype from §8.2 instead.
Trustworthiness is discouraged as canonical metric language; use explicit
dimensions such as accuracy, reliability, or predictability instead. "Reliability
of LLM" is discouraged because it is ambiguous; use model-level output
reliability or agent reliability instead. Unqualified "AI safety" is
discouraged because it mixes distinct senses; qualify the exact safety sense
used instead.

---

## 8.6 Attribution evidence requirements

Scope rings, symptoms, and root-cause classes are named here for published
scores, and attribution records must provide sufficient evidence to map
events onto this attribution model. Root cause is derived, not logged as a
primitive field: it is produced from the causal tree and the attribution
rules in §3.4.

Minimum attribution evidence should answer three questions. Contact type asks
what kind of contact occurred — model, tool, state, or communication — and is
used for boundary and ring placement. Initiation source asks who initiated
the step — model, workflow logic, runtime policy, or user — and is used to
split design, cognitive, and governance causes. Execution mechanism asks how
the step was executed — call, orchestration edge, or policy injection — and
is used as process-accuracy and trajectory evidence.

These three evidence facets map onto five failure-class labels, plus an
explicit `unattributed` state. A design/orchestration failure has the
workflow or agent specification as its primary ring, is viewed through a
specification/orchestration lens, and is labelled design/orchestration. A
cognitive/reasoning failure has the agent as its primary ring, is viewed
through a reasoning lens, and is labelled reasoning failure. A
governance/policy failure has the governance cross-cut as its primary ring,
is viewed through a policy/compliance lens, and is labelled governance
failure. An infrastructure failure has infrastructure as its primary ring, is
viewed through an infrastructure lens, and is labelled infrastructure failure.
A recovery-exhausted failure has the agent or MAS as its primary ring, is
viewed through a recoverability lens, and is labelled recovery failure. When
recorded evidence is insufficient to establish which class applies, the event
is labelled **unattributed** rather than forced into a guessed category; a
high unattributed share is itself an observability finding.

No specific field-naming schema is mandated for initiation or execution
fields; any chosen schema should preserve the three evidence facets above,
bind companion evidence to independently acquired run, task, and submission
identity (rather than reusing a trace digest as run identity, §7.3), and
prevent symptoms from being collapsed into a single "hallucination" bucket.
Role- and jurisdiction-specific retention floors for attribution records
remain outside D1's technical scope (§6.3).



ewpage

# Metrics and Measurement

This chapter binds the properties and failure classes defined in §4–§8 to
explicit quantifiers under a declared evaluation envelope, so that metric
claims do not replace or redefine the underlying concepts.

## 9.1 Metrics as quantifiers

Metrics are how dimensions are quantified. They are not dimensions in their
own right; they are numbers or rates attached to the properties and failure
classes defined earlier in this vocabulary. Each metric that quantifies a
symptom or root cause must declare which term it measures, so that a metric
is never used as if it were a substitute for the underlying concept.

---

## 9.2 Metrics change when scope expands

The same dimension name can require different metrics depending on which
ring is in scope, and expanding scope also adds metrics that do not apply at
inner scopes. Outcome accuracy, for example, is measured at agent scope as
task success rate or pass@1; adding the MAS ring brings in joint outcome and
milestone pass; adding the workflow ring brings in end-to-end process
outcome; adding the infra ring brings in realised accuracy under platform
faults; and adding the user ring brings in contextual correctness and task
completion. Action accuracy is measured at agent scope as tool-sequence
match or process rubric, with the MAS ring adding the harder problem of
per-agent action attribution and the workflow ring adding step and non-LLM
stage correctness.

Outcome consistency is measured at agent scope as pass^k, with a MAS-scope
roster pass^k rare in the literature and a workflow-scope pipeline pass^k
still a gap in current practice. Resource consistency is measured at agent
scope as the token or latency coefficient of variation per run, with the MAS
ring adding aggregate team cost variance, the workflow ring adding full
pipeline cost, and the infra ring adding P99 latency and retry cost. Fault
robustness is measured at agent scope as tool-timeout recovery, with the MAS
ring adding message loss between agents, the workflow ring adding database
and API failures in orchestration glue, and the infra ring adding
platform-SLO breach impact.

Grounding and evidence metrics run from citation faithfulness at agent
scope, through cross-agent fact alignment at MAS scope and audit trail to
system of record at workflow scope, to stale-index detection at infra scope
and user-specific context fit at user scope. User-facing metrics appear only
once the workflow and user rings are in scope, covering approval-gate
outcomes, re-prompt rate, abandonment, and human-in-the-loop rate.

New metrics of this kind appear whenever the evaluation subject moves
outward, from agent to workflow; whenever a new ring is included, such as
user symptoms or infra resource caps; or whenever a dimension sub-type is
split, such as trajectory versus outcome consistency.

The reporting rule that follows from this is that a metric claim should
always state the dimension, the metric itself, the evaluation subject, the
scope rings included, and the establishing party (who authored or verified
the ground truth or correctness criterion — for example, an independent
evaluator or authoritative system of record versus self-assessment by the
evaluated deployment). "Outcome consistency, pass^8, Agent, harness-only (no
production infra envelope), independent benchmark oracle" and "Outcome
accuracy, process completion, Workflow, includes payment API and human
approval step, verified against payment ledger" are both complete in this
sense, because a reader can tell exactly what was and was not measured, and
who stood behind the verdict, without needing to ask.

---

## 9.3 Admission of new metrics

Candidate metrics from benchmarks, papers, or operational practice enter this
vocabulary under the same admission criteria set out in §2: a metric is
adopted only when it binds unambiguously to a declared dimension or failure
class, specifies its evaluation subject and scope rings, and distinguishes a
property or failure mode not already captured by an existing measure.

---

## 9.4 Minimum dashboard contract

To make accuracy and reliability claims operational from day one, each
dashboard panel should publish a minimum set of reporting fields: evaluation
subject, deployment profile, scope rings, dimension, metric, evaluation
envelope, agent identity/version, trust-anchor class (declaration and
establishing party, §7.3), establishing party for the ground truth or
verdict, and — where deployment is regulated — legal role (for example,
provider declaration versus deployer operational input) and applicable
jurisdiction. This does not prescribe any particular vendor tooling; it
defines the semantic contract that allows cross-team comparison and lets
regulated declarations be handed to the party they legally bind.

Three deployment profiles should be declared at minimum. An autonomous
profile is one where the agent or MAS can execute state-changing actions
without synchronous user confirmation. A copilot profile is one where a user
approval gate exists before high-impact action commit. A CI/CD automation
profile is one where the agent acts in software delivery workflows and
rollback and blast-radius controls are mandatory.

Alongside the profile, a minimal set of boundary and security qualifiers
should be declared: user exposure, distinguishing internal human operator
only, employee-facing, and external user-facing; runtime location,
distinguishing controlled private environment, managed cloud, and mixed
environment; action authority, distinguishing read-only, constrained write,
and privileged write; and trust-anchor mode, distinguishing an externally
established authoritative system of record from a self-nominated or
undeclared source.

A minimum metric stack follows for each profile, as an initial
recommendation rather than a fixed standard. For an autonomous profile, this
means outcome consistency (pass^k), safety violation rate, fault robustness,
and recoverability-related correction success rate. For a copilot profile,
this means task accuracy, calibration quality, user override rate, re-prompt
rate, and escalation-to-human rate. For a CI/CD automation profile, this
means process accuracy, rollback invocation rate, false-positive
intervention rate, and change-failure-related correction latency. These
profile stacks are a starting point for interoperable dashboard language;
thresholds and conformance bars are left to later ARWG deliverables.

Coverage and defect-detection claims need a few more fields, because a
single percentage does not show its own denominator. This applies where a
panel or report claims coverage (of scenarios, failure modes, or tests) or
states how well an evaluation detects seeded defects, as in mutation testing.
Such a claim should state the counting unit and the declared inventory, the
subset selected for evaluation, what was actually exercised, and anything
excluded or unable to complete, with the reason. Items that were not
exercised are reported as such rather than folded silently into another
count. Seeded-defect results should at least keep apart the defects that
were detected, those exercised without being detected, and those never
exercised. Timeouts, errors, and seeded changes judged equivalent should be
named separately, with the basis for that judgement, because tools count them
differently, and each detection should be traceable to the expected result
(§10) it was checked against. For example, "one of one selected defect
detected, three further inventoried defects not selected" states its
denominator, while "100% of defects detected" describes the same run and
hides what was left unmeasured.

The same denominator discipline applies to operational and benchmark
outcomes. Planned attempts that did not reach a terminal outcome, runs whose
verdict could not be graded (for example, due to an evaluator failure or
unobservable internal delivery), steps left in `outcome_unknown` after a
crash or lost reply (§8.3), and missing finals must be retained and reported
explicitly as **unknown** or **unresolved** rather than silently discarded or
folded into pass or fail counts. Where agent self-reports are tracked
alongside oracle checks, panels should keep **reported completion** separate
from **verified task outcome** (§4.1), so that silent failures (§8.4) remain
visible in the denominator. When verifying real-world side effects against an
effects ledger (§7.3), report **extra effects** (duplicates,
`sum(max(observed[k] - expected[k], 0))` across logical effect identities `k`)
and **missing effects** (losses, `sum(max(expected[k] - observed[k], 0))`) as
separate quantities so that duplicate and missing effects cannot cancel each
other out in a net count.

This minimum contract is designed to solve immediate operational pain
points: incomparable dashboard claims across teams, hidden boundary changes
between deployments, and release decisions made from headline scores without
a declared evaluation envelope.

## 9.5 What affects performance and how it manifests

Once boundaries and failure surfaces are declared, performance must be
characterised along both non-failure and failure-aware axes. The non-failure
axes are baseline accuracy, latency, cost, and resource variance under the
declared envelope. The failure-aware axes are failure incidence rate by
class, blast-radius indicators, time-to-detect, time-to-contain, and
correction success rate.

These manifest differently depending on which surface is involved.
External-surface manifestations include intermittent timeouts, stale
evidence retrieval, dependency-induced degradation, and policy-service
mismatch. Internal-surface manifestations include unstable reasoning
trajectory, tool-sequence drift, unsupported claims, and unsafe action
attempts.

Two interpretation rules follow from this combined view. Good average
performance does not imply low operational risk if failure incidence or
containment metrics are poor, and high failure incidence can be tolerable in
some profiles only when containment and safe-degradation metrics remain
within their declared bounds.



ewpage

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



ewpage

# Response (Design and Correction)

This chapter closes the methodology by defining preventive and corrective
response terms that operationalise reliability by design and complete the
failure-to-remediation loop. Detecting a failure without a shared lifecycle
for containment, safe degradation, attribution, and iterative correction
leaves recovery ad hoc across design-time and runtime layers: when an
external policy service fails during an autonomous run, a bounded response
contains the impact first — abstaining, falling back, or handing off to a
human — and only then attributes the cause and retries under control.

## 11.1 Prevention and correction

Response vocabulary names how systems prevent failures, through reliability
by design, and how they react after detection, through correction
mechanisms; together these form the response layer of the taxonomy.
Reliability-by-design patterns are upstream measures that prevent or bound
failure before commit, spanning three distinct enforcement mechanisms:
*deterministic boundary enforcement* outside the model (schema and formula
invariants, role-scoped write boundaries, isolated working branches, workflow
approval gates, and external verification loops), *epistemic verification
gates* (checking semantic assumptions or cross-branch coherence that
structural rules cannot detect, §8.3), and *prompt-level guardrails* (which
guide model behaviour but do not replace boundary enforcement). Correction
mechanisms are defined
reactions after failure or suspicion, organised into three categories:
*autonomous correction* (bounded retry, re-grounding, re-planning,
self-verification, abstention), *resilience patterns* (circuit breaker,
fallback model or tool, safe degradation, checkpoint restore, rollback,
compensation), and *human intervention* (escalation, human-in-the-loop
approval, full handoff), governed by explicit autonomy bounds that determine
when the system must halt and escalate.

Recoverability (§6) is an operational property, not a fifth reliability
dimension: it describes whether the system can detect, bound, and exit fault
states, while correction mechanisms are how recoverability is exercised in
practice. Throughout this chapter, definitions remain implementation-neutral:
event schemas, transport formats, and orchestration wire protocols are out of
scope.

---

## 11.2 Closing the loop

The preceding chapters fix a usable boundary between definition and
implementation: what is meant by evaluation subject, accuracy, reliability,
its dimensions, governance terms, failure classes, metrics, ecosystem
artefacts, and correction mechanisms. Taken together, they provide a shared
vocabulary that can be cited consistently across ARWG work, the terminology
needed for measurement and drift or degradation detection claims, correction
and reliability-by-design language for proactive and reactive practices, and
a vendor-neutral terminology base that can be adopted across toolchains.

This vocabulary does not prescribe implementation platforms or compliance
policy. Its role is to provide the common language required to make later
guidance and specifications precise, comparable, and auditable.

## 11.3 Operational adoption by role

Several actions can be taken immediately by partners using this taxonomy.
Evaluation and benchmark teams can attach the full reporting field set —
subject, deployment profile, rings, dimension, metric, envelope, and
identity/version reference — to every published benchmark result, so that
readers can compare like with like across frameworks, and can reject any
result line that omits subject or envelope metadata, flagging it as
non-comparable rather than low quality.

Agent and platform engineering teams can require stable agent identity and
version tagging for every evaluated release, then apply the attribution
order — infra, then agent, then world, then recovery — before selecting
remediation, treating attribution as a mandatory gate in incident triage so
that retry or fallback changes are not used to mask upstream boundary
failures.

Release and operations teams can include a release accuracy-and-reliability
card in change approval, declaring the deployment profile (autonomous,
copilot, or CI/CD automation), the action authority (read, constrained
write, or privileged write), the trust-anchor declaration and establishing
party (§7.3), the profile-specific metric family, and — where regulated —
the legal role (for example, provider declaration accompanying instructions
of use versus deployer operational input, such as under EU AI Act Articles
13 and 15) and applicable jurisdiction, and can block promotion when profile
or boundary declarations are missing, even when headline accuracy looks
strong.

Security and governance teams can require evidence-linked claims, explicit
user-exposure classification, and traceability to the evaluated
identity/version before production sign-off, classifying sign-off exceptions
as governance exceptions rather than model exceptions whenever provenance,
exposure scope, or trust-anchor declarations are incomplete.

Product and workflow owners can select indicators by deployment profile and
business workflow stage, then monitor drift or degradation using consistent
semantics over time rather than swapping metric meanings across releases,
keeping one stable metric dictionary per profile so that product reviews
track real performance movement rather than taxonomy drift.

Together, these actions reduce ambiguity immediately, while detailed
thresholds, conformance suites, and platform-specific implementation
guidance are left for later work.

## 11.4 What comes next

This document establishes the terminology contract for ARWG; subsequent
deliverables operationalise it. D2 surveys existing benchmarks and identifies
gaps against these dimensions and failure surfaces; D3 documents
reliability-by-design architectural patterns; D4 specifies evaluation
methods, objectives, error budgets, and quality thresholds; D5 specifies the
corrective action framework, autonomy bounds, and escalation handoffs; and D6
provides conformance and validation guidance. Thresholds, conformance suites,
and runtime-level recovery specifications are intentionally left to those
deliverables.

## 11.5 Failure lifecycle and response lifecycle

Chapter 8 already defines failure vocabulary and attribution evidence
requirements. Operationally, those definitions map onto a practical
lifecycle. The first step is to observe symptoms: collect user-visible and
system-visible signals — quality drops, safety alerts, retries, anomalies —
without forcing a premature root-cause label. The second is to classify and
scope: label symptoms with the vocabulary defined here and declare subject,
profile, rings, and envelope, so that events are comparable and
attributable. The third is to reconstruct root cause: apply the attribution
order — infra, then agent, then world, then recovery — using evidence
fields, deriving root cause from evidence rather than logging a guessed
cause string. The fourth is to contain and degrade safely: when immediate
full repair is not possible, apply bounded-risk actions such as abstaining,
gating, falling back, rolling back, or handing off to a human, in order to
prevent uncontrolled impact. The fifth is to correct and iterate: push fixes
at the right layer — a design-time pattern, a runtime policy, an external
control — then re-measure with the same semantics to confirm improvement.

This lifecycle is broader than "debugging failures": it supports safe
degradation and controlled operation whenever uncertainty or external
dependency risk remains.

## 11.6 Accuracy-and-reliability design space and landscape framing

Accuracy and reliability work is not only failure handling. It is the
combined coverage of failure-mode span — how well reasoning, infrastructure,
grounding, coordination, and recovery failures are detected, attributed, and
mitigated; non-failure performance characterization — how well cost, latency
and resource variance, calibration quality, and consistency under load are
measured and tracked; control timing — which controls are applied at design
time, at runtime, and during post-incident iteration; and control locus —
which controls live inside agents, in orchestration and runtime layers, or
in external governance and human processes.

Together, these four axes give a grounding for a solution landscape map:
solution families can be positioned by which part of the failure or
performance span they cover, which layer they operate on, and whether they
prevent, detect, contain, or recover. In this framing, observability is the
bridge between symptoms and root-cause reconstruction: it enables
attribution and iterative improvement, including cases where immediate
in-agent correction is impossible and external containment is required.

Read end to end, the operational schema runs as follows. Once boundaries are
declared, failures are split into an external failure surface and an
internal failure surface; symptom observability captures what manifests;
root-cause reconstruction applies the attribution order; containment and
safe degradation bound the impact; remediation is applied at design time, at
runtime, or through external controls; and the same claim is re-measured to
confirm the fix held. Running in parallel at every step is non-failure
performance characterization — accuracy baseline, cost, latency, variance,
and calibration — so that a system is never assessed on failure handling
alone. The resulting coverage is the sum of three things: failure-mode span
coverage, performance-characterization coverage, and control coverage across
every stage of this lifecycle.

The cross-WG handoff that follows from this framing stays fixed: ARWG
defines what is named and measured, Observability defines trace mechanics,
Identity and Trust defines identity and trust-anchor standards, and Security
and Privacy defines controls for exposed or privileged contexts.

## 11.7 Conclusion

Accuracy and reliability claims for agentic systems become comparable and
actionable only when four separations hold: the evaluation subject and its
data-authority boundaries (§3) are declared before any score is quoted;
single-run verified accuracy is kept distinct from multi-condition
reliability and its four dimensions (§4–§5), with safety reported separately;
observed symptoms, grounding evidence, and unattributed or unresolved states
are kept separate from reconstructed root causes (§6–§8); and metrics,
evaluation artefacts, and preventive or corrective responses (§9–§11) bind
explicitly to those terms rather than substituting for them. Together with
the AAIF Agentic AI Taxonomy, this vocabulary gives benchmark authors,
runtime engineers, and downstream ARWG deliverables (D2–D6) a shared,
vendor-neutral foundation.



ewpage

# References

Citations in this deliverable use author-year format (`[Author et al., Year]`).

## Primary literature

**[Berdoz et al., 2026]**  
Berdoz, A., Rugli, C., and Wattenhofer, R.  
*Can AI Agents Agree?*  
ETH Zürich. arXiv:2603.01213, 2026.

> Analysis of Byzantine consensus in LLM agent groups, showing that valid
> agreement fails even in benign settings and that the dominant failure mode
> is loss of liveness rather than convergence to a corrupted value. Cited in
> §5.3 for the BFT agreement qualifier distinction.

**[Beyer et al., 2016]**  
Beyer, B., Jones, C., Petoff, J., and Murphy, N. R. (eds.)  
*Site Reliability Engineering: How Google Runs Production Systems.*  
O'Reilly Media, 2016. ISBN 978-1-4919-2912-4.

> Primary reference for infrastructure-first reliability usage (uptime, fault
> recovery, delivery guarantees), contrasted with agent output reliability.
> Cited in §4.2.

**[Cemri et al., 2025]**  
Cemri, M., Pan, L., Yang, S., et al.  
*Why Do Multi-Agent LLM Systems Fail?*  
UC Berkeley. arXiv:2503.13657, 2025.

> Source of the Multi-Agent System Failure Taxonomy (MAST), identifying 14
> failure modes across system design, inter-agent misalignment, and task
> verification. Cited in §1.2, §1.5, and §8.2.

**[Jimenez et al., 2024]**  
Jimenez, C. E., Yang, J., Wettig, A., et al.  
*SWE-bench: Can Language Models Resolve Real-World GitHub Issues?*  
arXiv:2310.06770, 2024.

> Benchmark operationalising task accuracy via deterministic test-suite
> verification. Cited in §4.1.1.

**[Lamport et al., 1982]**  
Lamport, L., Shostak, R., and Pease, M.  
*The Byzantine Generals Problem.*  
ACM Transactions on Programming Languages and Systems, 4(3):382–401, July
1982.

> Foundational reference for distributed-systems BFT safety and liveness
> properties, contrasted with agent safety. Cited in §5.3.

**[Merrill et al., 2026]**  
Merrill, M. A., Shaw, A. G., Carlini, N., Li, B., et al.  
*Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line
Interfaces.*  
arXiv:2601.11868, 2026.

> Benchmark operationalising accuracy through isolated environment automated
> verification. Cited in §4.1.1.

**[Rabanser et al., 2026]**  
Rabanser, S., Kapoor, S., Kirgis, P., Liu, K., Utpala, S., and Narayanan, A.  
*Towards a Science of AI Agent Reliability.*  
Princeton University. In *Proceedings of the 43rd International Conference on
Machine Learning (ICML)*, PMLR 306, 2026. Also arXiv:2602.16666.  
<https://hal.cs.princeton.edu/reliability/>

> Primary source for the four-dimension reliability decomposition
> (consistency, robustness, predictability, safety), the separate reporting
> of safety as a tail-risk constraint, and empirical evidence that
> reliability gains lag accuracy gains. Cited in §1.2, §1.5, §4.2, §4.3,
> §4.5, and §5.1–§5.4.

**[Wooldridge, 2009]**  
Wooldridge, M.  
*An Introduction to MultiAgent Systems.*  
Wiley, 2nd edition, 2009. ISBN 978-0-470-51946-2.

> Primary source for classical multi-agent systems terminology, including
> behavioural conformance and resilience. Cited in §4.2, §5.3.3, and §5.5.

**[Yao et al., 2024]**  
Yao, S., Shinn, N., Razavi, P., and Narasimhan, K.  
*$\tau$-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.*  
arXiv:2406.12045, 2024.

> Primary reference for deterministic final-state accuracy validation and
> origin of the pass^k consistency metric. Cited in §4.1.1.

## Standards, taxonomies, and regulatory references

- **AAIF Agentic AI Taxonomy (`ws-taxonomy-landscape`):** Agentic AI
  Foundation cross-working-group universal terminology.
  <https://github.com/aaif/ws-taxonomy-landscape> (Cited in §1.1, §3.1, §4.1,
  §4.2, §6.2, §8.2, §8.3, §10.)
- **EU AI Act (Regulation (EU) 2024/1689):** Articles 3(8) (definition of
  "operator"), 12, 13, 15, 19, 26(6), and 86 (provider/deployer duties,
  declared accuracy levels, record-keeping, and affected-person rights).
  (Cited in §1.4, §6.3, §9.4, §11.3.)
- **GDPR (Regulation (EU) 2016/679):** Article 87 (processing of national
  identification numbers subject to Member State law). (Cited in §7.4.)
- **FINOS (Fintech Open Source Foundation):** Open financial data standards
  for legal-entity identification. <https://www.finos.org/> (Cited in §7.4.)
- **Open Banking Standards:** Standardised counterparty entity identifiers in
  European financial workflows. (Cited in §7.4.)
