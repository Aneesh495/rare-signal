# ADR-004: Multi-Stage Retrieval Fusion with Bounded Anytime Cache

## Status
Accepted

## Context
Strict exact-attribute joins lack recall under paraphrases, while dense or semantic similarity alone breaks hard lexical predicates. Interactive play also requires predictable latency budgets under load.

## Decision
Combine bounded relational attribute joins, BM25/BM25F, phrase collocation PMI, character n-gram/phonetic indexes, and SVD semantic projections using weighted Reciprocal Rank Fusion (`fuse_retrieval_stages`), wrapped in an anytime scheduler and byte/entry-bounded LRU cache.

## Consequences
Warm queries return deterministically in sub-millisecond latency while tight time budgets gracefully skip expensive semantic re-ranking without dropping hard eligibility guarantees.
