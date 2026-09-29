"""Tests for probabilistic ranking, IPW selection bias, calibration, agreement, and policies."""

from rare_signal.config import EngineConfig
from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.eval.family_transfer import evaluate_family_transfer
from rare_signal.models_types import ObjectiveMode, PolicyRequest
from rare_signal.policy import RareSignalPolicyEngine
from rare_signal.probabilistic import (
    compute_annotator_agreement,
    compute_ece_and_brier,
    compute_ordinal_rps,
    fit_model_suite_for_seed,
)
from rare_signal.probabilistic.reliability_diagram import compute_brier_decomposition


def test_multi_seed_training_calibration_and_agreement() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    train = [p for p in prompts if p.split == "train"][:180]
    val = [p for p in prompts if p.split == "val"][:60]

    agreement = compute_annotator_agreement(train)
    assert agreement.items_evaluated > 100
    assert 0.5 <= agreement.acceptance_exact_agreement <= 1.0

    suite = fit_model_suite_for_seed(kb, train, val, seed=101)
    assert len(suite.optimizer_trace) >= 6
    assert suite.selection_bias_report.min_ipw_weight >= 0.25
    assert suite.selection_bias_report.max_ipw_weight <= 4.0

    # Check calibration metrics on val split
    from rare_signal.probabilistic.training import build_split_dataset

    val_ds = build_split_dataset(kb, val, seed=202)
    preds = suite.joint_ranker.predict(val_ds.features, val_ds.categories)
    ece, brier = compute_ece_and_brier(preds.p_accepted, val_ds.y_accepted)
    assert ece < 0.20
    assert brier < 0.20
    acc_mask = val_ds.y_accepted > 0.5
    rps = compute_ordinal_rps(preds.p_tier_given_accepted[acc_mask], val_ds.y_tier[acc_mask])
    assert 0.0 <= rps < 0.35

    brier_decomp = compute_brier_decomposition(preds.p_accepted, val_ds.y_accepted)
    assert len(brier_decomp.bins) == 10
    assert abs((brier_decomp.reliability - brier_decomp.resolution + brier_decomp.uncertainty) - brier_decomp.brier_score) < 0.015

    cfg = EngineConfig.from_repo(profile="fast")
    engine = RareSignalPolicyEngine(kb, cfg, suites_by_seed={101: suite})
    transfer = evaluate_family_transfer(engine, prompts, cfg.scoring, seed=101)
    assert transfer.bootstrap_vs_popularity.n_prompts > 10


def test_policy_objective_separation_and_unknown_abstention() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    train = [p for p in prompts if p.split == "train"][:180]
    val = [p for p in prompts if p.split == "val"][:60]
    suite = fit_model_suite_for_seed(kb, train, val, seed=101)

    cfg = EngineConfig.from_repo(profile="fast")
    engine = RareSignalPolicyEngine(kb, cfg, suites_by_seed={101: suite})

    res_top = engine.recommend(
        PolicyRequest(
            prompt_text="Name a country ending in ia",
            objective=ObjectiveMode.TOP_TIER,
            model_name="calibrated_joint",
        )
    )
    res_cohort = engine.recommend(
        PolicyRequest(
            prompt_text="Name a country ending in ia",
            objective=ObjectiveMode.COHORT_RARITY,
            model_name="calibrated_joint",
        )
    )
    res_risk = engine.recommend(
        PolicyRequest(
            prompt_text="Name a country ending in ia",
            objective=ObjectiveMode.EXPECTED_POINTS,
            risk_aversion=1.5,
            min_p_accepted=0.65,
            model_name="calibrated_joint",
        )
    )
    assert res_top.unknown_prediction is False
    assert res_top.recommended_answer is not None
    assert res_cohort.recommended_answer is not None
    assert res_risk.recommended_answer is not None
    assert res_risk.recommended_answer.p_accepted >= 0.65

    # Zero-valid / impossible prompt triggers unknown_prediction=True
    res_imp = engine.recommend(
        PolicyRequest(
            prompt_text="Name a landlocked country in Oceania",
            min_p_accepted=0.5,
            model_name="calibrated_joint",
        )
    )
    assert res_imp.unknown_prediction is True
    assert res_imp.recommended_answer is None
