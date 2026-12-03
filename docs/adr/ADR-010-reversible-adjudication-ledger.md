# ADR-010: Append-Only Role-Based Reversible Adjudication Ledger

## Status
Accepted

## Context
Crowd or AI label overrides inevitably contain edge cases and disputes; mutable in-place updates destroy auditability and hide permission bypasses.

## Decision
Persist every label proposal, editor acceptance/rejection, and rollback into an append-only JSONL adjudication ledger (`engine/rare_signal/game/adjudication.py`). Reviewers may only submit `propose` events; only editors may execute `approve`, `reject`, or `revert`.

## Consequences
Replaying the JSONL ledger deterministically reconstructs active entity status, while both the Python API and Go verifier reject role escalations or orphaned reverts.
