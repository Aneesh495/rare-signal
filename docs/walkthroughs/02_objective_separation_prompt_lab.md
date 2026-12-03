# Walkthrough 2: Objective Separation in Prompt Lab & Policy Recommender

This walkthrough demonstrates how the Prompt Lab separates editorial top-tier likelihood, risk-constrained expected points, and cohort obscurity on the same eligible candidate set.

## Source Code Links
- Query DSL parser & compiler: [`engine/rare_signal/dsl/parser.py`](../../engine/rare_signal/dsl/parser.py)
- Deterministic eligibility prover: [`engine/rare_signal/eligibility/evaluator.py`](../../engine/rare_signal/eligibility/evaluator.py)
- Reciprocal rank fusion: [`engine/rare_signal/retrieval/fusion.py`](../../engine/rare_signal/retrieval/fusion.py)
- Policy objectives & CVaR utility: [`engine/rare_signal/policy/optimizer.py`](../../engine/rare_signal/policy/optimizer.py)
- Web Prompt Lab view & proof certificate: [`web/src/views/promptLabView.ts`](../../web/src/views/promptLabView.ts), [`web/src/components/proofCertificateModal.ts`](../../web/src/components/proofCertificateModal.ts)

## Step-by-Step Execution
1. **Parse & Pre-Flight Guard**: Entering a prompt such as `Name a landlocked country in Africa ending in i` invokes client-side `detectClientDslConflicts` immediately and server-side `DSLParser.parse`, producing typed constraints (`entity_types`, `continent=africa`, `landlocked=true`, `ends_with=i`).
2. **Deterministic Eligibility Trace**: `EligibilityEvaluator.evaluate` attaches `EvidenceItem` records explaining why Burundi, Djibouti (fails landlocked), Eswatini, and Malawi pass or fail each predicate.
3. **Multi-Stage Retrieval & Fusion**: Candidate stages (`bounded_join`, `bm25`, `char_ngram`, `svd_semantic`) fuse via `fuse_retrieval_stages` while respecting duplicate canonical suppression.
4. **Three-Way Objective Comparison**: Clicking **Compare 3 Objectives** runs `POST /api/recommend` across:
   - `top_tier`: prioritizes curator-distinctive picks (highest `P(top_editorial | accepted)`).
   - `expected_points`: maximizes `E[Points] - lambda * (E[Points] - CVaR_Points)`.
   - `cohort_rarity`: prioritizes low cohort familiarity (`inverse familiarity`).
5. **Proof Certificate Inspection**: Every candidate renders its epistemic status (`conditional_estimate` vs `exact_proof`), 90% probability intervals, and rule-level eligibility trace.
