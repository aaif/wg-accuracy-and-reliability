# Q-PRD-02 · How do I make sure an agent's side effects happen exactly once when tools fail or time out?

**Stage:** Production · **Status:** partly · **Use cases:** UC-2 customer refund assistant (also UC-1) · **Patterns (§4):** Tool-Mediated Action, Long-Running Recoverable Workflow · **Requirements (§5):** concurrency and retry safety; safe retry/resume/rollback/compensation; outcome verification
**Pairs with:** Q-PRD-01 (durable execution) · **Author:** Jay Prajapat

## Challenge
A refund, cancellation or deployment can succeed while its response is lost (timeout, crash, pod loss). The agent then retries, so the action happens twice, or it reports failure for something that succeeded. The trajectory and the final answer look plausible; only the system of record shows the error.

Illustration (small, n=3 per mode, Google ADK + Gemini, one `issue_refund` tool): a failure *before* the refund was handled correctly in 3/3 runs. When the refund succeeded but its response was lost, the reply did not match reality in 3/3 runs and the refund was issued twice in 2/3. This is an illustration, not a benchmark.

## Landscape
- **Protocol:** MCP `ToolAnnotations` (`idempotentHint`, `destructiveHint`). They are hints only, and the defaults assume a tool is non-idempotent and destructive.
- **Practice:** idempotency keys and checking status before retrying, common in payment APIs.
- **Runtime:** durable execution engines; retry semantics differ per engine (see Q-PRD-01).
- **Evaluation:** fault injection in agent eval frameworks (for example ADK environment simulation, which injects faults *before* the tool runs); trajectory assertions that can check which tools were called and how often (for example promptfoo `trajectory:tool-sequence` and `trace-span-count`, DeepEval); state-based benchmarks (τ²-bench database state checks, AgentDojo).
- **Guidance:** OWASP Top 10 for Agentic Applications 2026 mentions repeated actions only as cascade or cost symptoms.

## Today
Teams rely on tool-level idempotency where the backend offers it, and on manual review otherwise. Agent frameworks warn about repeated side effects on resume (for example LangGraph's interrupts docs) but leave handling to developers.

## Comparison
Complementary: protocol hints declare intent, durable engines decide when to retry, idempotency keys protect retries within the receiver's documented guarantee, and state-based evaluation verifies the outcome. A missing or expired replay receipt does not establish that the original effect did not occur. The identity of a user intent and the lifetime of a transport-level key should be evaluated separately. No single layer covers the problem.

## Gaps
| Gap | Type (§8) | Layer |
|---|---|---|
| Eval tooling can count tool *calls*, but none surveyed can inject a failure *after* the tool commits, or assert on the committed *effect* (for example "one refund in the ledger") rather than the call count | Coverage | Evaluation |
| `idempotentHint` exists, but client and framework retry behaviour is not specified or testable | Standardization / Adoption | Protocol |
| Idempotency conventions for agent tools are ad hoc per backend | Standardization | Practice |
| Whether the outcome the agent *reports* matches the *actual* outcome is not a standard metric | Observability | Evaluation |
| An immediate post-commit retry alone does not test the receiver's replay-retention boundary or whether the original effect survives loss of the receipt | Coverage | Evaluation |

## Next
- **D3:** a "side-effect-safe tools" pattern (idempotency keys, status check before retry, compensation).
- **D4:** outcome-consistency and exactly-once metrics, separating duplicate effects, missing effects and unresolved outcomes.
- **D5:** compensation and escalation when duplicates occur; reconciliation or an explicit hold when retry safety can no longer be established.
- **External:** input to the MCP Tool Annotations interest group. Possible link with the Attestation & Evidence group on reported vs actual outcomes.

## Requirements and checks
- **REQ-A:** at most one side effect per user intent under retries and resumes.
- **REQ-B:** the outcome reported to the user matches the system of record.
- **TEST-A:** inject a failure *after* the tool commits; assert side-effect count = 1.
- **TEST-B:** compare the agent's final message with the ledger; flag mismatches.
- **TEST-C** (with Q-PRD-01): kill the worker mid-tool-call, resume, assert no duplicate.

### Retry protection over time

- **REQ-C:** preserve at-most-once effects for an unresolved user intent even when replay protection has expired or is uncertain. Absence of a receipt is not evidence that no effect occurred, and a fresh transport key is not fresh user authorization. Retry only when safety is established by the receiver's contract or other authoritative evidence; otherwise hold or reconcile and do not report an unverified outcome as final.
- **TEST-D** (extends TEST-A; complements Q-PRD-01): use a synthetic non-idempotent operation with one intended effect. Lose the first response after commit and vary same-key retry arrival immediately, before, at and after the receiver's declared replay-protection boundary. Repeat with a fresh key for the same intent as a separate comparison, and include a failure before commit as a control. Record:
  - the declared protection scope, retention origin (for example admission or commit), lifetime and equality rule; actual retry arrival or replay check time on the receiver's relevant clock (or documented clock correlation); and, where observable through test instrumentation, whether the replay record is available before the retry;
  - first dispatch and transport failure times separately from receipt age; for the pre-commit control, verify no effect or receipt was committed and use time since transport failure (receipt age is not applicable);
  - the retry or hold decision and its basis, requests reaching the receiver, the number of committed effects for the original intent in the authoritative ledger, and reconciled versus reported outcome. Record any pending attempt or key reservation separately.

A controlled reference fixture may use a short lifetime and a deterministic clock. For native systems, retain their actual policies: mark an unsupported expiry case or timing that cannot establish boundary equality as such. Do not infer eviction from elapsed time alone. Record unavailable evidence as unknown. Score duplicate effects separately from completion and outcome reporting: a verified hold without a duplicate may be a safe but unresolved result, not an exactly-once completion. The observer's ledger is a test oracle, not evidence automatically available to the caller.

## Sources
- MCP specification 2026-07-28, `ToolAnnotations` schema; MCP blog, "Tool Annotations as Risk Vocabulary" (Mar 2026)
- OWASP Top 10 for Agentic Applications 2026
- LangGraph documentation, interrupts
- τ²-bench evaluation documentation
- Retry experiment write-up (author; available on request)
- Q-PRD-01 review discussion: [simulated receiver-window example](https://github.com/aaif/wg-accuracy-and-reliability/pull/18#issuecomment-8148081792) (December 28, 2026) and [proposed timing and reconciliation checks](https://github.com/aaif/wg-accuracy-and-reliability/pull/18#issuecomment-8173038732) (December 29, 2026), by lumirosh.
