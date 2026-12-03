# ADR-008: Paraphrase Family Split Isolation and Zero-Shot Topic Holdouts

## Status
Accepted

## Context
Random row-level train/test splits leak near-duplicate paraphrases of the exact same question across splits, inflating validation scores artificially.

## Decision
Group every prompt under an immutable `family_id` and assign whole families atomically across `train`, `val`, `test`, and `untouched_holdout`, supplemented by complete category holdouts for zero-shot domain transfer checks (`engine/rare_signal/eval/splits.py`).

## Consequences
Both Python leakage audits and the independent Go `splits` and `driftchron` verifiers halt any run where a paraphrase family crosses split boundaries.
