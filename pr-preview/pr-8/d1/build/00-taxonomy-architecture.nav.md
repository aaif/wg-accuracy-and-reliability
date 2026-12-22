[Back to D1 index](../index.html) | [ToC](../toc.html) | [Single page](../d1-single-page.html)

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
