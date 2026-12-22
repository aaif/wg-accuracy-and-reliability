# D4. Objectives and error budgets: proposed section

**Status:** Draft section for WG discussion (not a WG decision)
**Type:** Section of a Specification (charter Phase 2, D4 Agent Output Quality Standard)
**Proposed author:** Adora Nwodo (volunteer; D4 ownership is for the chairs to confirm)
**Builds on:** D1 Terminology & Taxonomy draft in PR #8 (system boundaries, failure vocabulary, metrics and measurement, response and correction), the D5 outline in PR #23, and the discussion in issue #25

## 1. Purpose and scope

D4 defines evaluation dimensions, measurement techniques and quality thresholds. This section proposes how a threshold is expressed and accounted for once an agent is in production: as an objective over a window, with the allowed misses treated as an error budget, and with burn above the expected level traced to where it started.

- **In scope:** the form of an objective, windows, error budgets, baseline, run-level origin tags, the evidence a tag needs, what is reported, and the signals handed to D5.
- **Out of scope:** the numeric thresholds themselves (profile-specific, later D4 work), how signals are emitted (Observability & Traceability WG), what a system does when a budget runs out (D5), identity and trust-anchor standards (Identity & Trust WG), and infrastructure SLOs for platforms, which D1 keeps out of scope and which appear here only as evidence for attribution.

## 2. Starting point in D1

This section adopts D1 terms and does not redefine them.

- **The reporting rule.** A metric claim states the dimension, the metric, the evaluation subject and the scope rings, together with the deployment profile and evaluation envelope from the minimum dashboard contract.
- **The metric stacks per deployment profile** (autonomous, copilot, CI/CD automation), which D1 offers as a starting point and for which it leaves thresholds to later deliverables.
- **The failure-aware axes.** Failure incidence rate by class, time-to-detect, time-to-contain and correction success rate.
- **The attribution order** (infra, then agent, then world, then recovery) and the rule that infrastructure health is established before a deficit is attributed to the agent.
- **The failure-class labels** from the attribution evidence requirements, and the rule that root cause is derived from evidence, not logged as a guessed string.

D1 also notes that high failure incidence can be tolerable in some profiles when containment stays within declared bounds. An error budget is one way to make that tolerance explicit and countable.

## 3. Objectives

An objective is a D1 metric claim with a target and a window added.

> Over **[window]**, at least **[target]** of **[eligible events]** meet **[good-event definition]**, for **[evaluation subject, deployment profile, scope rings, envelope]**.

- **REQ-1. Eligible events are runs that reached a terminal outcome.** A run that is waiting for a human approval, or is still in progress, is not counted until it resolves. Otherwise an agent that parks most of its runs shows a near perfect rate.
- **REQ-2. The good-event definition is decidable per run from recorded evidence**, for example an evaluator verdict, a human review verdict, or a verified outcome in the system of record.
- **REQ-3. The window is rolling and declared.** A long window sets the budget. A shorter one is used to detect fast burn.
- **REQ-4. Each agent declares at least one objective from the D1 stack for its profile and at least one user-observable objective** (re-prompt, override or abandonment), in line with the charter's user-perspective criterion.

Illustrative shapes, with targets left open:

| Profile | Dimension and metric | Objective shape |
|---|---|---|
| Copilot | Outcome accuracy, task accuracy | At least T% of completed tasks pass review over a rolling window |
| Copilot | User-facing, user override rate | At most T% of proposals are overridden over a rolling window |
| Autonomous | Safety, safety violation rate | No violations over the window (see zero-budget objectives below) |

## 4. Error budgets

For an objective with target *t* and *N* eligible events in the window, the budget is *(1 − t) × N* misses. Burn is the number of misses so far. Burn rate is burn relative to an even spend across the window.

- **REQ-5. Budget remaining and burn rate are reported for every objective.**
- **REQ-6. Some objectives have no budget.** Where a miss is irreversible or unsafe, the target is 100% and every miss is an incident. These are declared as zero-budget objectives and are not averaged with the others.
- **REQ-7. Unresolved outcomes are counted separately.** An eligible run whose outcome could not be graded, for example because an evaluator failed, is neither a pass nor a miss.
- **REQ-8. Budget status has three values.** With *m* confirmed misses and *u* unresolved outcomes, the objective is **met** if *m + u* is within the budget, **missed** if *m* alone exceeds it, and **not determinable** otherwise. Measurement uncertainty is kept apart from agent failure. What a system does with a not determinable window is for D5.

## 5. Baseline and burn above baseline

Most misses have no change behind them. The agent is simply wrong some of the time, and that is what the budget exists to absorb.

- **REQ-9. Each objective declares a baseline**, the miss rate under established operating conditions for the declared envelope and versions, measured over a stated reference period.
- **REQ-10. Baseline burn stays visible in the budget** and belongs to the team that owns the agent. It is not attributed to an external or organizational change.
- **REQ-11. Attribution applies to burn above baseline**, that is, to a sustained rise in the miss rate and to individual misses that carry direct evidence of an origin.

## 6. Run-level origin

Where the evidence supports it, a miss above baseline carries one origin tag. Following D1's attribution order, infrastructure evidence is checked first.

| Origin | D1 failure-class label | Minimum evidence | Who owns the fix |
|---|---|---|---|
| Own change (prompt, tool, code, configuration) | Design/orchestration or reasoning | A release marker on the run, and a rate that differs from the prior version or from held-back traffic | The agent's team |
| Model change with no release | Infrastructure (D1 lists model drift as an infrastructure hazard) | A provider version or behaviour identifier where one exists, and a fixed test set scored on a schedule | The agent's team pins or switches, and the provider is told |
| Tool or dependency | Infrastructure | The tool call outcome on the run (error, timeout, contract violation, stale data) | The tool's owner |
| Upstream agent | Depends on the declared evaluation subject. External surface for a single agent, coordination inside the subject for a MAS | A handoff record that says whether the input was verified | The upstream agent's owner |
| Unattributed | None | None yet | The agent's team, until the evidence says otherwise |

- **REQ-12. At most one origin tag per miss**, assigned at run level from telemetry.
- **REQ-13. Unattributed is an explicit value.** A miss is not forced into a category.
- **REQ-14. Each tag records the evidence it rests on.** A change that happens near a rise in burn is not, on timing alone, evidence that it caused the rise.
- **REQ-15. Tags are derived from evidence fields**, consistent with D1's rule that root cause is derived and not logged as a primitive.

## 7. Controls that missed it

Which control failed to catch a miss is a separate question from where the miss started. It is answered at incident review once burn crosses a declared threshold, which is where D5 picks up. Controls include validation at a handoff, monitoring and evaluators, human approval, and recovery.

Human approval needs its own measurement. When reviewers approve nearly everything, a high approval rate stops being evidence of agent quality. Two candidate measures for discussion are the gap between what the agent proposed and what the reviewer finally decided, and the share of seeded known-bad proposals that reviewers catch.

## 8. Reporting

- **REQ-16. For each objective and window, a report states** the target, eligible events, confirmed misses, unresolved outcomes, budget status and budget remaining, the baseline, and burn above baseline split by origin, including the unattributed share.
- **REQ-17. Incidents report time-to-detect and time-to-contain** using the D1 terms.
- **REQ-18. Nonterminal runs are reported beside the objective.** For each window, a report states the count and age of nonterminal runs, split between runs waiting on an approval within its declared time and runs that are overdue or stalled, and how runs carried over from earlier windows were reconciled. A completion or timeliness objective can be declared separately for the profile.

A large unattributed share is itself a finding. It says the telemetry cannot yet support attribution.

## 9. Signals handed to D5

This section does not say what a system should do when a budget runs low. It makes three signals available for the D5 decision model: budget remaining, burn rate, and the origin split. Burn that the agent's own behaviour caused and burn that started in a provider or a dependency may call for different responses, and D5 is the place to say which.

## 10. Conformance

In line with the charter's Definition of Done, the section would ship with tool-neutral scenarios and the expected ledger output for each.

| Scenario | Expected result |
|---|---|
| TEST-1. Steady state, no changes | All burn is baseline. No origin tags |
| TEST-2. A release introduces a regression | Burn above baseline tagged own change, with the release marker as evidence |
| TEST-3. Model behaviour changes behind a stable name, no release | The fixed test set shifts. Burn above baseline tagged model change |
| TEST-4. A tool returns stale data | Affected misses tagged tool or dependency |
| TEST-5. A release coincides with an unrelated tool outage | Misses with tool evidence are tagged tool. The release is not tagged on timing alone |
| TEST-6. Most runs are parked waiting for approval | Parked runs are excluded from eligible events until they resolve |
| TEST-7. Evidence is insufficient | Misses are reported as unattributed |
| TEST-8. An evaluator fails for part of a window, and the unresolved outcomes could change the result | Status is not determinable until the outcomes are recovered. Confirmed grades do not change |
| TEST-9. Of 100 runs started, 10 reach a terminal pass and 90 are overdue | The quality objective reports on the 10 eligible events. The 90 overdue runs are reported beside it, and the quality rate alone is not read as overall reliability |

TEST-8 uses three windows of three eligible, equally weighted runs, with an objective that allows at most one miss. A question mark is an outcome the evaluator has not resolved. The cases come from roli-lpci in issue #25.

| Known grades | Possible misses | Expected status |
|---|---|---|
| Pass, pass, ? | 0 or 1 | Met |
| Miss, pass, ? | 1 or 2 | Not determinable |
| Miss, miss, ? | 2 or 3 | Missed |

When the unresolved outcome in the second window is recovered, the test checks five things. The eligible population and the denominator stay fixed. The retained answer is graded with the original criteria. Confirmed grades do not change. The status updates without any change to the agent's response. The recovery is recorded as a new evaluation, and the earlier unresolved state stays in the record.

## 11. Open questions for the WG

- Does this belong in D4 as a section, or should it start as a D2 question card?
- Should it run as a workstream of the group, with a lead, a goal and a target date?
- Should budget policy differ by deployment profile, and should the default window?
- How is a baseline re-established after an intended change, such as adopting a new model version?
- Who may change an origin tag after an incident review, and how is that recorded?
- A provider behaviour identifier does not exist in a common form today. Is that a request for I1, for another WG, or for an external body?
- Who would like to co-author or try the ledger on a real agent?

## 12. Proposed plan

1. Review this section in January, after D1's first version.
2. Agree the objective form and the origin table, then tighten the REQ and TEST statements.
3. Try the ledger on two or three real agents from volunteering members and report what did not fit.
4. Fold the result into the D4 draft under whoever the chairs confirm as owner.

*Related work:* error budgets come from site reliability engineering practice (see the [SRE books](https://sre.google/books)). A longer write-up of the motivation is at https://adorahack.com/the-agent-burn-ledger

*Thanks* to gouda11-11 and roli-lpci, whose comments in issue #25 shaped the baseline, origin and unresolved-outcome parts of this draft, and to greggbutlerac-debug for the nonterminal-run case.

*Declared interest:* none commercial. This comes from running AI systems in production.
