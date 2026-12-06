# Rare Signal Public Build Status

Current status: Complete end-to-end build, full-profile empirical study, independent Go verification, and real-browser workflow validation passing.

## Component Status
- `engine/rare_signal`: Typed Query DSL, multilingual canonicalizer/exonym graph, 2,823 deduplicated curated entities, 1,278 annotated prompts across 13 categories, multi-stage RRF + HMT randomized SVD retriever, bounded LRU anytime cache, hierarchical Empirical Bayes / ordinal / calibrated joint rankers, Mondrian conformal bands, blind commit-reveal session manager, reversible JSONL adjudication ledger, and HTTP API active.
- `verifier`: Pure-Go independent verification binary (`verifier/bin/raresignal-verify`) verifying manifest SHA-256 hashes, split isolation, alias dedup, independent score/depth conservation, timing discipline, simplex bounds, observation separation, and 20 semantic negative controls.
- `web`: Strict TypeScript workbench across five interactive views (`Timed Challenge`, `Prompt Lab`, `Dataset & Checker`, `Adjudication`, `Model & Study`), pre-flight DSL conflict guards, inline SVG charts, `AbortController` request cancellation, keyboard shortcuts, and mobile responsive layout.
- `docs`: Architecture spec, 12 rendered Graphviz SVG diagrams, 12 ADRs, 4 source-linked walkthroughs, failure runbook, and regenerated empirical study report verified clean by `check-prose`.

## Gate Status
- Corpus >= 1,000 annotated prompts across >= 8 categories: PASSED (1,278 prompts across 13 categories, 2,823 canonical entities, 0 cross-split family leaks).
- Multi-stage retrieval & anytime cache benchmarks (`PROFILE=full`): PASSED (140 prompts: Recall@5 = 0.9889, Recall@20 = 0.9938, MRR = 0.9917, cached p50 = 0.008 ms).
- 3-seed probabilistic ranking & calibration evaluation (`PROFILE=full`): PASSED (`calibrated_joint`: 93.75 realized pts, Top@3 = 0.970, ECE = 0.0117, Ordinal RPS = 0.0715 vs `popularity`: 83.73 realized pts, ECE = 0.2557).
- Independent Go verifier & semantic negative controls: PASSED (20/20 negative controls rejected with exact expected failure codes).
- Real-browser Playwright verification (`1280x800` desktop & `390x844` mobile): PASSED (zero uncaught errors, zero horizontal overflow, verified captures saved in `artifacts/captures/`).
- Official external Krillion accuracy: unverified (no representative public ground truth corpus >= 30; external observation store remains strictly isolated from local game data).
