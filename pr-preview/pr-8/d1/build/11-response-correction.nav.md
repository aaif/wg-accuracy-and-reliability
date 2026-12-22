[Back to D1 index](../index.html) | [ToC](../toc.html) | [Single page](../d1-single-page.html)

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
