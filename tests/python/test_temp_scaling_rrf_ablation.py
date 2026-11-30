"""Tests for temperature scaling, conformal diagnostics, RRF tuner, contradiction explainer, ablation builder, and daily scheduler."""

from __future__ import annotations

import numpy as np

from rare_signal.dsl.parser import DSLParser
from rare_signal.dsl.contradiction_explainer import explain_dsl_contradictions
from rare_signal.eval.ablation_report_builder import AblationRunObservation, build_ablation_report
from rare_signal.game.daily_seed_scheduler import schedule_daily_challenge
from rare_signal.models_types import PromptInstance, QueryDSLSpec
from rare_signal.probabilistic.conformal_band_diagnostics import evaluate_conformal_slices
from rare_signal.probabilistic.isotonic_temperature_scaling import TemperatureScaler
from rare_signal.probabilistic.mondrian_conformal import ConformalTierSet
from rare_signal.retrieval.reciprocal_rank_tuning import RRFTuningExample, tune_rrf_hyperparameters


def test_temperature_scaler_improves_overconfident_nll() -> None:
    rng = np.random.default_rng(7)
    n = 150
    probs = np.zeros((n, 5), dtype=np.float64)
    tiers = np.zeros(n, dtype=np.int64)
    for i in range(n):
        true_idx = int(rng.integers(0, 5))
        tiers[i] = true_idx + 1
        # Overconfident predictions (wrong class occasionally gets 0.92 confidence)
        pred_idx = true_idx if i % 4 != 0 else (true_idx + 1) % 5
        row = np.full(5, 0.02, dtype=np.float64)
        row[pred_idx] = 0.92
        probs[i] = row

    scaler = TemperatureScaler()
    res = scaler.fit(probs, tiers, fit_biases=True)
    assert res.temperature > 1.0
    assert res.nll_after <= res.nll_before
    transformed = scaler.transform(probs[:5])
    assert transformed.shape == (5, 5)
    assert np.allclose(np.sum(transformed, axis=1), 1.0, atol=1e-6)


def test_conformal_band_diagnostics_stratifies_coverage() -> None:
    sets = [
        ConformalTierSet("a", "Geography", (3, 4), 0.88, 0.72, 0.10),
        ConformalTierSet("b", "Geography", (2,), 0.91, 0.72, 0.10),
        ConformalTierSet("c", "Science", (1, 2, 3), 0.95, 0.80, 0.10),
        ConformalTierSet("d", "Science", (5,), 0.85, 0.80, 0.10),
    ]
    report = evaluate_conformal_slices(sets, [4, 3, 2, 5], alpha=0.10)
    assert report.total_samples == 4
    assert 0.7 <= report.overall_coverage <= 0.8
    assert report.singleton_fraction == 0.5
    assert len(report.category_slices) == 2


def test_rrf_tuning_finds_valid_configuration() -> None:
    examples = [
        RRFTuningExample(
            query_id="q1",
            stage_outputs={
                "bounded_join": [("e_hit", 0.95), ("e_other", 0.5)],
                "bm25": [("e_other", 0.9), ("e_hit", 0.4)],
                "svd_semantic": [("e_hit", 0.85), ("e_noise", 0.2)],
            },
            relevant_ids=frozenset({"e_hit"}),
            eligible_ids=frozenset({"e_hit", "e_other"}),
        ),
        RRFTuningExample(
            query_id="q2",
            stage_outputs={
                "bounded_join": [("e_b", 0.92)],
                "bm25": [("e_b", 0.8), ("e_c", 0.7)],
            },
            relevant_ids=frozenset({"e_b"}),
            eligible_ids=frozenset({"e_b"}),
        ),
    ]
    res = tune_rrf_hyperparameters(
        examples,
        k_candidates=(15.0, 30.0),
        bounded_join_weights=(2.0, 3.0),
        bm25_weights=(0.8, 1.1),
        semantic_weights=(0.9,),
        raw_blends=(0.15,),
        eligibility_bonuses=(0.65,),
    )
    assert res.trials_evaluated == 8
    assert res.best_trial.mrr == 1.0
    assert res.best_trial.ndcg_at_10 == 1.0


def test_dsl_contradiction_explainer_catches_conflicts() -> None:
    parser = DSLParser()
    prog = parser.parse("country starts_with=za ends_with=ia length_min=10 length_max=4 not_contains=za")
    report = explain_dsl_contradictions(prog)
    assert report.has_contradiction
    codes = {d.conflict_code for d in report.diagnostics}
    assert "INVERTED_LENGTH_RANGE" in codes
    assert "INCLUDED_FRAGMENT_EXCLUDED" in codes


def test_ablation_report_builder_computes_paired_deltas() -> None:
    obs = [
        AblationRunObservation("baseline", 11, 1.25, 0.52, 0.08, 0.71, 0.92),
        AblationRunObservation("baseline", 23, 1.30, 0.55, 0.09, 0.70, 0.96),
        AblationRunObservation("full_stack", 11, 1.08, 0.44, 0.04, 0.80, 0.78),
        AblationRunObservation("full_stack", 23, 1.12, 0.46, 0.05, 0.79, 0.80),
    ]
    rep = build_ablation_report(obs, baseline_variant="baseline")
    assert rep.best_variant == "full_stack"
    assert rep.variants[0].seed_win_count_nll == 2
    assert rep.variants[0].delta_nll_vs_baseline < 0.0
    assert "| `full_stack`" in rep.to_markdown_table()


def test_daily_seed_scheduler_respects_holdouts_and_determinism() -> None:
    spec = QueryDSLSpec(
        raw_prompt="Name a country",
        language="en",
        type_constraints=("country",),
        qualifiers=(),
        timeframe_start=None,
        timeframe_end=None,
        set_inclusions=(),
        set_exclusions=(),
        answer_format="proper_noun",
        parse_confidence=1.0,
        grammar_rule_id="test",
    )
    prompts = [
        PromptInstance(
            prompt_id=f"p{i}",
            family_id=f"fam{i}",
            category=["Geography", "Science", "Music", "History"][i % 4],
            prompt_text=f"Prompt {i}",
            language="en",
            dsl_spec=spec,
            split="train",
            revision_id="rev-1",
            created_at_utc="2026-12-06T00:00:00Z",
            expected_answer_ids=("ent_1",),
            top_editorial_ids=("ent_1",),
            tier_assignments={"ent_1": 3},
            annotator_judgments={},
            cohort_response_counts={},
            volunteered_attempt_counts={},
        )
        for i in range(12)
    ]
    pack_a = schedule_daily_challenge(
        prompts,
        date_iso="2026-12-06",
        rounds_per_pack=5,
        holdout_prompt_ids=("p0",),
        holdout_family_ids=("fam3",),
        max_per_category=2,
    )
    pack_b = schedule_daily_challenge(
        list(reversed(prompts)),
        date_iso="2026-12-06",
        rounds_per_pack=5,
        holdout_prompt_ids=("p0",),
        holdout_family_ids=("fam3",),
        max_per_category=2,
    )
    assert pack_a.schedule_digest == pack_b.schedule_digest
    assert len(pack_a.prompts) == 5
    selected_ids = {p.prompt_id for p in pack_a.prompts}
    assert "p0" not in selected_ids
    assert "p3" not in selected_ids
