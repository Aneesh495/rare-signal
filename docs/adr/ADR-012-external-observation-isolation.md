# ADR-012: Strict Isolation of Authorized External Observations

## Status
Accepted

## Context
Synthetic cohorts, offline game logs, and scarce volunteered external observations reflect selection bias and non-representative play patterns compared against an unobserved live Krillion population.

## Decision
Store local game rounds separately from authorized external observation records (`observations_report.json`), track `representative_external_count`, and lock `official_krillion_accuracy_status = "unverified"` unless at least 30 representative non-selective external samples exist.

## Consequences
No evaluation table, UI header, or Go-verified report may extrapolate unverified external accuracy claims onto official external platform play.
