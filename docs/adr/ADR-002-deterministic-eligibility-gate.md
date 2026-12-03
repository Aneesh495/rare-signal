# ADR-002: Deterministic Eligibility Proposer Gate Before Probabilistic Scoring

## Status
Accepted

## Context
Purely neural or frequency-based rankers frequently score invalid entities highly when a constraint (such as landlocked status or atomic number range) fails deterministically.

## Decision
Run `EligibilityEvaluator` with explicit `EvidenceItem` traces (`evidence_for` and `evidence_against`) as an auditable proposer gate prior to rank fusion and probability calibration. Constraints inspect normalized canonical surfaces, domain attributes, and chronological windows.

## Consequences
Invalid candidates receive traceable rejection explanations and sharp probability penalties, ensuring validity precision remains inspectable across all baselines and learned models.
