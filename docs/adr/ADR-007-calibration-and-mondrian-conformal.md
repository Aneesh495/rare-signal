# ADR-007: Post-Hoc Calibration and Mondrian Conformal Prediction Sets

## Status
Accepted

## Context
Unadjusted model logits overstate confidence on cross-domain and low-frequency entities. Global conformal quantiles also under-cover hard categories when pool difficulty varies sharply between domains such as Geography and Science.

## Decision
Apply out-of-fold validation fitting with scalar/vector temperature scaling, isotonic/Platt reliability mapping, and category-conditioned Mondrian split conformal tier sets (`MondrianConformalTierPredictor`).

## Consequences
Empirical ECE and ordinal RPS drop relative to uncalibrated baselines while conditional tier prediction sets maintain finite-sample coverage bounds per category.
