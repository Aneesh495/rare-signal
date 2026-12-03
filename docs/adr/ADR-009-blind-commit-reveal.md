# ADR-009: Cryptographic Blind Challenge Commit-Reveal Protocol

## Status
Accepted

## Context
Evaluating human or autonomous strategies requires hiding target tiers and editorial labels until after a timed decision commits so post-hoc outcomes cannot bias selection.

## Decision
Record a SHA-256 commitment digest (`sealed_commitment_hash`) and enforce `labels_revealed=false` with strict 25-second wall-clock checks prior to explicit reveal transitions (`reveal_timestamp_utc >= decision_timestamp_utc`).

## Consequences
Round replay logs permit independent Go verification (`timing`, `blindseal`) that zero hidden answers leaked before decision submission and zero timed-out answers received points.
