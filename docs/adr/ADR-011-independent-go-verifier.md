# ADR-011: Independent Zero-Dependency Go Verification and Negative Controls

## Status
Accepted

## Context
Self-verification scripts written in the same language and sharing helpers with the engine risk masking silent schema bugs, floating-point drift, or serialization omissions.

## Decision
Implement an independent pure-Go verifier binary (`verifier/cmd/raresignal-verify`) using zero third-party Go dependencies to recompute manifest SHA-256 hashes, split isolation, canonical deduplication, scoring conservation, timing bounds, and negative controls.

## Consequences
Release acceptance requires a passing `raresignal-verify` pass over unedited bundles AND 20 mutated semantic negative controls rejecting with exact expected failure codes.
