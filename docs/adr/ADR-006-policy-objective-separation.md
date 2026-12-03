# ADR-006: Decision Policy Objective Separation and CVaR Risk Constraints

## Status
Accepted

## Context
A user aiming for a curated top-tier bonus answer needs a different ranking than a tournament player maximizing risk-adjusted expected points under strict false-answer penalties or studying cohort obscurity.

## Decision
Expose three distinct decision objectives (`top_tier`, `expected_points`, `cohort_rarity`) paired with explicit CVaR tail-risk aversion (`lambda`), `min_p_accepted` acceptance floors, and zero-valid abstention (`unknown_prediction`).

## Consequences
The engine never optimizes a single conflated heuristic; users and benchmarks inspect how recommendations shift under different payoff and risk regimes.
