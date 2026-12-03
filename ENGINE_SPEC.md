# Rare Signal Engine Specification

## 1. Purpose and Research Scope
Rare Signal is a local-first trivia answer ranking engine, calibration benchmark suite, and offline blind challenge workbench. Given a structured or natural-language prompt and an explicit decision objective (`top_tier`, `expected_points`, `cohort_rarity`), the engine determines candidate eligibility deterministically, calibrates five-tier conditional reward distributions and acceptance probabilities, optimizes risk-constrained utility, and outputs auditable proof traces verified independently in Go.

## 2. Architecture Components
1. **Query DSL & Constraint SAT (`engine/rare_signal/dsl/`, `engine/rare_signal/eligibility/`)**:
   - Lexical tokenizer and weighted grammar parser handling English, French, Spanish, German, Italian, and explicit `field=val` operators.
   - `ContradictionReport` (`contradiction_explainer.py`) identifying inverted ranges, empty character intersections, and incompatible set rules with relaxation repairs.
   - `EligibilityEvaluator` emitting explicit `EvidenceItem` justifications (`evidence_for`, `evidence_against`) and epistemic status tags (`exact_proof`, `measured_outcome`, `conditional_estimate`, `unknown`).
2. **Normalization & Canonical Entity Knowledge Base (`engine/rare_signal/normalization/`, `engine/rare_signal/corpus/`)**:
   - NFKD Unicode folding, homoglyph detection, multi-script transliteration, and historical/obsolete exonym alias maps.
   - Domain registries covering geography, chemistry, astronomy, biology, history, literature, music, sports, linguistics, and mythology.
3. **Multi-Stage Retrieval & Anytime Cache (`engine/rare_signal/retrieval/`)**:
   - Inverted attribute joins, BM25 / BM25F fielded ranking, bigram/trigram collocation PMI, character n-gram & phonetic fuzzy lookup, and SVD semantic projection fused via parameterized Reciprocal Rank Fusion (`reciprocal_rank_tuning.py`).
   - Byte- and entry-bounded LRU anytime cache guaranteeing monotonic degradation under strict millisecond budgets.
4. **Probabilistic Calibration & Risk Policy (`engine/rare_signal/probabilistic/`, `engine/rare_signal/policy/`)**:
   - Baselines (`raw_frequency`, `popularity`, `valid_first`, `curated_heuristics`) contrasted against empirical Bayes hierarchical shrinkage, ordinal proportional-odds / probit models, IPW selection-bias weighting, Plackett-Luce editorial scorers, scalar/vector temperature scaling, isotonic reliability mapping, and Mondrian conformal tier sets.
   - Objective separation across `top_tier`, `expected_points`, and `cohort_rarity` with CVaR tail-risk aversion and abstention gates.
5. **Offline Blind Challenge & Reversible Adjudication (`engine/rare_signal/game/`)**:
   - Commit-reveal 25-second timed challenge (`sealed_commitment_hash`, explicit reveal transition, deterministic replay checks).
   - Append-only JSONL role-based adjudication ledger supporting `propose`, `approve`, `reject`, and `revert`.
6. **Independent Cross-Language Verification (`verifier/`)**:
   - Pure-Go verifier (`raresignal-verify`) validating SHA-256 manifests, path traversal safety, paraphrase-family split isolation, alias dedup, score conservation, blind reveal order, calibration simplex consistency, observation separation, and semantic negative controls.
7. **Interactive Web Workbench (`web/`)**:
   - Five views implemented in strict TypeScript with custom inline SVG charts, keyboard shortcuts, `AbortController` request cancellation, and local persistence.

## 3. Epistemic Honesty Boundaries
- Offline evaluation uses grouped paraphrase-family splits (`train`, `val`, `test`, `untouched_holdout`) and zero-shot category holdouts.
- External observation provenance stays strictly separated from local synthetic cohorts and local game sessions. Without at least 30 representative non-selective external observations, `official_krillion_accuracy_status` remains explicitly marked `"unverified"`.
