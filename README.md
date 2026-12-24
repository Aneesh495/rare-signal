# Rare Signal: Calibrated Trivia Rarity Engine & Blind Research Workbench

Rare Signal is a local-first trivia answer ranking engine, calibration study framework, and interactive blind-challenge web application backed by an independent Go verification harness.

## Key Capabilities
- **Typed Query DSL & Pre-Flight Conflict Guards**: Translates English, multilingual, and operator-constrained queries into AST programs with deterministic satisfiability checks and conflict relaxation hints.
- **Deterministic Eligibility & Proof Certificates**: Evaluates surface, lexical, attribute, temporal, and set constraints with explicit `evidence_for` / `evidence_against` explanations.
- **Multi-Stage Retrieval & Bounded Anytime Cache**: Fuses bounded relational joins, BM25/BM25F, phrase collocation PMI, phonetic/n-gram indexes, and SVD projections via Reciprocal Rank Fusion under explicit latency budgets.
- **Editorial vs Popularity Separation**: Decouples five-tier ordinal reward calibration (`P(tier | accepted)`) and Mondrian conformal intervals from curated top-editorial bonus likelihood (`P(top_editorial | accepted)`).
- **Decision Policy Separation**: Independently optimizes `top_tier`, risk-constrained `expected_points` (CVaR), and `cohort_rarity`, with principled zero-valid abstention.
- **Blind Commit-Reveal Challenge & Reversible Adjudication**: Plays 25-second timed challenge rounds with cryptographic commitment digests and role-based append-only JSONL adjudication rollback.
- **Independent Go Verifier**: Pure-Go verification tool checking manifest integrity, split isolation, scoring conservation, timing discipline, calibration bounds, and 20 semantic negative controls.

## Quick Start
```bash
make doctor
make test
make build
PROFILE=full make bench
PROFILE=full make acceptance
make verify
make docs
```

To launch the local interactive workbench server:
```bash
make serve PORT=8765
```
Open `http://127.0.0.1:8765` in Chromium/Firefox/Safari to explore the 5 workspace tabs: **Timed Challenge**, **Prompt Lab**, **Dataset Checker**, **Adjudication**, and **Study Inspector**.

## Project Documentation
- Engine Specification: [`ENGINE_SPEC.md`](ENGINE_SPEC.md)
- Domain & Architecture: [`docs/spec/domain_and_architecture.md`](docs/spec/domain_and_architecture.md)
- Source & License Registry: [`docs/spec/source_registry.md`](docs/spec/source_registry.md)
- Experimental Evaluation Plan: [`docs/spec/experiment_plan.md`](docs/spec/experiment_plan.md)
- Architecture Decision Records: [`docs/adr/`](docs/adr/)
- Source-Linked Walkthroughs: [`docs/walkthroughs/`](docs/walkthroughs/)
- Operations & Triage Runbook: [`docs/runbooks/failure_runbook.md`](docs/runbooks/failure_runbook.md)
- Public Build Status: [`BUILD_STATUS.md`](BUILD_STATUS.md)
- Dependency & Originality Inventory: [`INVENTORY.md`](INVENTORY.md)

Evaluation summaries expose `top_recall_tie_sensitivity` alongside the
existing deterministic recall. For a cutoff intersecting a contiguous block
with exactly equal policy utility and acceptance, the report gives the
minimum and maximum hit rate and the expectation for uniformly choosing
the retained members. The actual policy recommendation and existing recall
are unchanged; this diagnoses dependence on tie order, not uncertainty in
calibration or retrieval.

For a bounded local JSON array of prompt keys, run
`python -m rare_signal.eval.cache_locality trace.json --capacities 1 4 16 64`.
It replays the actual retrieval LRU cache against the given key order,
a grouped order and a seeded shuffle with identical key frequencies.
Constant payloads, fixed revision, long TTL and nonbinding byte budget
isolate entry-count locality. It does not execute retrieval/model requests
or estimate end-to-end latency.
