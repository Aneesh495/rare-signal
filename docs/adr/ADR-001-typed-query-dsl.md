# ADR-001: Typed Query DSL and Weighted Parse Candidates

## Status
Accepted

## Context
Trivia prompts arrive in natural language, explicit key-operator-value constraints, and non-English forms. Treating prompts purely as bag-of-words queries causes systematic lexical and categorical misses (such as ignoring suffix exclusions or numeric discovery years).

## Decision
Parse every prompt into an explicit `DSLProgram` carrying a primary `ParseCandidate` plus weighted alternatives (`alternatives`) before compiling into `QueryDSLSpec`. Contradictions (inverted numeric/length intervals, conflicting prefixes, excluded substrings) are flagged explicitly rather than silently dropped.

## Consequences
Deterministic eligibility filtering and human-readable conflict diagnostics share one canonical specification (`engine/rare_signal/dsl/`). Ambiguous prompts remain auditable rather than collapsing silently to a single guess.
