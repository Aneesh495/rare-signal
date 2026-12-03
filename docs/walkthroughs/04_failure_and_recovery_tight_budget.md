# Walkthrough 4: Failure and Recovery Path (Contradictory DSL, Request Cancellation, Tight Budgets)

This walkthrough exercises intentional failure modes across DSL satisfiability, network request cancellation, and anytime time-budget truncation, verifying clean recovery without corrupted state.

## Source Code Links
- Contradiction explainer: [`engine/rare_signal/dsl/contradiction_explainer.py`](../../engine/rare_signal/dsl/contradiction_explainer.py)
- Anytime retrieval scheduler: [`engine/rare_signal/retrieval/scheduler.py`](../../engine/rare_signal/retrieval/scheduler.py)
- HTTP API middleware & validation: [`engine/rare_signal/api/middleware.py`](../../engine/rare_signal/api/middleware.py)
- Web conflict guard & store abort logic: [`web/src/components/dslConflictBanner.ts`](../../web/src/components/dslConflictBanner.ts), [`web/src/state/store.ts`](../../web/src/state/store.ts)

## Step-by-Step Failure and Recovery Scenarios
1. **Contradictory DSL Input**:
   - Trigger: Enter `country length_min=10 length_max=4` in Prompt Lab or Dataset Checker.
   - Expected Behavior: `detectClientDslConflicts` displays an `INVERTED_LENGTH_RANGE` pre-flight warning with repair instructions, while `explain_dsl_contradictions` flags the exact inverted bounds rather than silently ignoring one bound.
   - Recovery: Adjusting `length_max=12` removes the conflict banner immediately and restores non-empty eligible candidates.
2. **Impossible Intersection / Zero-Valid Abstention**:
   - Trigger: Query `Name a landlocked country in Oceania` (`Sample: Impossible`).
   - Expected Behavior: `EligibilityEvaluator` returns zero eligible entities; `recommend` sets `unknown_prediction=true`, `recommended_answer=null`, and explains the abstention cleanly instead of hallucinating a coastal island nation.
3. **Tight Anytime Budget Degradation (`time_budget_ms=1`)**:
   - Trigger: Set Time Budget to `1` ms in Prompt Lab or run `benchmark-retrieval`.
   - Expected Behavior: `scheduler.py` completes fast bounded joins within budget, skips costly secondary expansion stages cleanly, and returns valid partial/exact candidates without throwing timeout exceptions.
4. **In-Flight Request Cancellation & Invalid Payload Recovery**:
   - Trigger: Clicking `Cancel Request` aborts the active `AbortController` signal cleanly without stale state overwrite; malformed API payloads return structured JSON HTTP 4xx errors shown in the dismissible error banner without crashing the view.
