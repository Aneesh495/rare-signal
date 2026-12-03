# Experimental Evaluation Plan and Pre-Specified Acceptance Gates

## 1. Research Questions
1. Does deterministic eligibility gating eliminate hard constraint violations compared to unconstrained popularity/frequency rankers?
2. Does separating editorial taste features from general corpus familiarity reduce inverse miss cases and lift top-editorial recall?
3. Do out-of-fold temperature/isotonic calibration and Mondrian split conformal sets lower Expected Calibration Error (ECE) and Ordinal Ranked Probability Score (RPS) across unseen paraphrase families and held-out categories?
4. Does grouping splits by paraphrase `family_id` prevent data leakage while preserving variance stability across 3 independent random seeds?

## 2. Evaluation Protocol
- **Paraphrase Family Grouping**: Prompts sharing a paraphrase root share one `family_id` and map atomically into `train`, `val`, `test`, or `untouched_holdout`.
- **Zero-Shot Topic Holdouts**: Full domain categories (e.g., held-out evaluation slices) test domain-transfer robustness under shift.
- **Multi-Seed Fitting**: Learned rankers train and report dispersion across seeds `101`, `202`, `303`.
- **Baselines Evaluated**:
  - `raw_frequency`, `popularity`, `valid_first`, `curated_heuristics`, `eb_hierarchical`, `ordinal_hierarchical`, `calibrated_joint`.
- **Primary Metrics**:
  - `mean_realized_score`, `mean_expected_score`, `validity_precision`, `top_recall_at_1`, `top_recall_at_3`, `top_recall_at_5`, `acceptance_ece`, `acceptance_brier`, `ordinal_rps`, `interval_coverage_90`, `unknown_prediction_accuracy`.

## 3. Pre-Specified Pass Conditions
1. Zero cross-split paraphrase family leaks verified by both Python audit and Go verifier.
2. Learned `calibrated_joint` model outperforms uncalibrated `raw_frequency` and `popularity` on ordinal calibration (lower `acceptance_ece` / `ordinal_rps`) and maintains valid `unknown_prediction_accuracy`.
3. Inter-annotator agreement (`Fleiss' kappa` on acceptance, ordinal `Krippendorff's alpha` on tiers 1..5) and miss-case diagnostics are exported reproducibly.
4. Independent Go verifier accepts every unedited bundle and rejects all 20 semantic negative controls with exact expected error codes.
