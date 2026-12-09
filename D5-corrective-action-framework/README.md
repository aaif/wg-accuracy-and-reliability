# D5. Corrective Action Framework: proposed outline

**Status:** Draft outline for WG discussion (not a WG decision)  
**Type:** Specification (charter §Goals, Phase 3)  
**Proposed lead:** Pramod Begur Nagaraj (volunteer; owner to be confirmed by the chairs)  
**Builds on:** D1 Terminology & Taxonomy draft in PR #8 (§3.5, §4.6, §6, §8, §11), D2 question cards

## 1. Purpose and scope

D5 specifies what an agent or multi-agent system should do *after* an accuracy or reliability failure is detected or suspected: which category of response applies, when the system may act on its own, when it must stop and hand off to a person, and what it must signal and hand over at each step.

- **In scope:** response categories, the decision rules for choosing between them, autonomy bounds, escalation triggers, failure signalling and state-handoff content, SLA/QoS reporting for recovery, recovery patterns (state restoration, rollback, compensation), conformance tests.
- **Out of scope:** how signals are emitted (Observability & Traceability WG), identity and trust-anchor standards (Identity & Trust WG), security controls (Security & Privacy WG), production recovery platforms, domain compliance policy.

## 2. Starting point in D1

D5 adopts D1 terms rather than redefining them: the three failure classes (cognitive, infrastructure, recovery-mechanism, §3.5), the external and internal failure surfaces (§4.6), recoverability (§6), the attribution order *infra → agent → world → recovery* (§11.5), and the response lifecycle *observe → classify and scope → reconstruct root cause → contain and degrade safely → correct and iterate* (§11.7). D5 makes the last two lifecycle steps normative.

## 3. Response categories

| Category | Applies when | Typical mechanisms | Must exit to |
|---|---|---|---|
| **A. Autonomous correction** | Failure is attributable, low impact, no external side effect committed, budget remains | Bounded retry, re-grounding, re-planning, self-verification, abstention | B or C when the retry or verification budget is spent |
| **B. Resilience patterns** | Infrastructure failure, or A cannot absorb the fault | Circuit breaker, fallback model or tool, safe degradation, checkpoint restore, rollback, compensation | C when no safe state can be reached, or the action authority is privileged |
| **C. Human intervention** | Autonomy bound is reached, impact is irreversible or unclear, or attribution fails | Escalation, human-in-the-loop approval, full handoff, task abandonment with notice | Resume, reassign, or close with an explicit outcome |

## 4. Decision model and autonomy bounds

Inputs that select a category: failure class and attribution result; deployment profile (autonomous, copilot, CI/CD automation); action authority (read, constrained write, privileged write); side-effect state (before or after commit, linking to Q-PRD-02); remaining retry, cost and time budgets; and confidence in the diagnosis.

Autonomy bounds (charter safety requirement): a minimal set of conditions under which the system **must** halt and escalate instead of recovering on its own, for example an unattributed failure after the budget is spent, a privileged write with an unknown outcome, repeated recovery-mechanism failure, or a conflict between grounding evidence and the trust anchor.

## 5. Signalling and handoff requirements

- **Failure signal:** the minimum fields a corrective action must make observable (subject identity and version, failure class, attribution, category chosen, mechanism, outcome). Emission format is left to the O&T WG.
- **Escalation triggers:** a named, testable trigger set with thresholds declared per deployment profile.
- **State handoff:** the minimum content a person or another agent needs to take over: goal, steps completed, side effects committed and pending, evidence used, reason for escalation, and what was already tried. Includes data-minimisation and retention guidance (charter safety requirement).
- **SLA/QoS reporting:** time to contain, time to recover, recovery success rate, escalation rate, and at least one user-observable signal (re-prompt, override, abandonment) to meet the DoD user perspective.

## 6. Recovery pattern catalogue

Each pattern is described with its preconditions, what it guarantees, and how the recovery itself can fail: idempotent retry, checkpoint and state restoration, rollback, compensation (saga style), fallback and degradation, circuit breaking. Links to Q-PRD-01 (durable execution) and Q-PRD-02 (side-effect safety) rather than repeating them.

## 7. Conformance

Per the charter DoD, D5 ships with conformance scenarios: fault-injection cases per category (for example, a tool timeout, a silently corrupted tool result, a garbled hand-off between agents, a failure after commit), the expected category and signal for each, and pass criteria. Scenarios are tool-neutral, so any fault-injection approach or reference implementation can run them. This also feeds D6.

## 8. Proposed plan

1. Agree this outline after D1's first version (target 2026-12-20), so D5 does not pull effort from D1 and D2.
2. Draft sections 3 and 4 (categories, decision model, autonomy bounds).
3. Draft sections 5 and 6, coordinating section 5 with the O&T WG through the existing liaison.
4. Write conformance scenarios (section 7) and follow the charter's specification review: 2-week internal review, 30-day public comment, 2 Maintainer approvals.

## 9. Open questions for the WG

- Should D5 start as a report and become a specification once D4 thresholds exist?
- Is three categories the right granularity, or should "safe degradation" stand alone?
- Which D2 topics (including the failure-detection topic) should D5 cite as evidence?
- Who else wants to co-author? A small group fits the WG's one-topic-per-group approach.

*Declared interest:* the proposed lead maintains Agentic Chaos, an open-source fault-injection toolkit for agentic workflows. D5 stays vendor and tool neutral; Agentic Chaos would be one possible way to run the conformance scenarios, alongside others.
