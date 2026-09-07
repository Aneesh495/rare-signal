# Dependency and Original-Work Inventory

## Runtime Dependencies
| Dependency | Version | Purpose | Scope & Limits | License |
|---|---|---|---|---|
| Python | 3.14.x | Core engine, DSL, ranking, HTTP API, CLI | Standard library + scientific array primitives | PSF-2.0 |
| NumPy | 2.5.x | Dense linear algebra, vectorized scoring, SVD projections | Array math only; optimization loops implemented in-repo | BSD-3-Clause |
| SciPy | 1.18.x | Special functions (`erf`, `expit`) and L-BFGS-B numerical checks | Optimizer updates logged explicitly in-repo | BSD-3-Clause |
| Pandas | 3.0.x | Tabular summary export for evaluation study tables | Inspection/export convenience only | BSD-3-Clause |
| Go | 1.22+ | Independent verification engine (`verifier/`) | Pure Go standard library; zero third-party Go modules | BSD-3-Clause |
| TypeScript / Bun | 7.0 / 1.4 | Web UI compilation and bundling (`web/`) | Zero runtime third-party npm packages | Apache-2.0 / MIT |
| Graphviz (`dot`) | System | Rendering `.dot` architecture diagrams to `.svg` | Build-time documentation rendering | EPL-1.0 |

## Original Domain Modules (Authored In-Repo)
1. Typed Query DSL: lexer, weighted grammar parser, AST compiler, ambiguity resolver.
2. Multilingual Normalization & Canonicalization: Unicode folding, transliteration, obsolete/historical entity resolution, alias collision graph.
3. Curated Multi-Category Corpus & Lexical Priors: >= 1,200 annotated prompt instances across 12 categories, entity registries, cohort vs volunteered attempt logs.
4. Deterministic Eligibility Validator & Proposer Gate: lexical, domain, temporal, and set-membership predicates with evidence-for/against provenance.
5. Multi-Stage Retrieval & Anytime Cache: BM25, character n-gram index, bounded relational joins, SVD semantic projection, time-budget scheduler, bounded LRU cache.
6. Probabilistic Ranking & Calibration: baselines, empirical Bayes hierarchical shrinkage, ordinal proportional-odds IRLS/L-BFGS model, IPW selection-bias adjustment, editorial top-tier scorer, isotonic/Platt calibration, bootstrap uncertainty intervals, inter-annotator agreement.
7. Decision Policy Optimizer: separate objectives (`top_tier`, `expected_points`, `cohort_rarity`) and CVaR/risk constraints under time budgets.
8. Offline Research Game & Reversible Adjudicator: 25s timed challenge, blind mode, role-based reversible adjudication ledger, separate authorized external observation store.
9. Independent Cross-Language Verifier (Go): manifest integrity, split/leakage checks, alias double-count check, independent score/timing/calibration recomputation, semantic negative controls.
10. Interactive Web Application (TypeScript): timed challenge, prompt lab, dataset checker/editor, adjudication workbench, and model/study inspector.
