"""Tests for seed-ensemble JSD uncertainty, family difficulty stratification, and transliteration."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.pack_builder import build_annotated_prompt_pack
from rare_signal.eval import (
    analyze_category_family_variance,
    stratify_by_valid_pool_size,
)
from rare_signal.models_types import (
    CandidateProbabilityEstimate,
    EpistemicStatus,
    ObjectiveMode,
    PolicyResponse,
)
from rare_signal.normalization import expand_orthographic_variants, transliterate_to_latin
from rare_signal.probabilistic import (
    ComponentPredictions,
    aggregate_seed_predictions,
    build_conformal_utility_band,
)


def test_seed_ensemble_uncertainty_and_jsd() -> None:
    p1 = ComponentPredictions(
        p_accepted=np.array([0.85, 0.45]),
        p_tier_given_accepted=np.array([[0.1, 0.1, 0.2, 0.3, 0.3], [0.5, 0.2, 0.1, 0.1, 0.1]]),
        p_top_given_accepted=np.array([0.30, 0.10]),
        p_accepted_std=np.array([0.05, 0.09]),
        p_top_std=np.array([0.06, 0.08]),
    )
    p2 = ComponentPredictions(
        p_accepted=np.array([0.75, 0.65]),
        p_tier_given_accepted=np.array([[0.1, 0.1, 0.2, 0.3, 0.3], [0.1, 0.1, 0.2, 0.2, 0.4]]),
        p_top_given_accepted=np.array([0.32, 0.40]),
        p_accepted_std=np.array([0.05, 0.09]),
        p_top_std=np.array([0.06, 0.08]),
    )
    ens = aggregate_seed_predictions([p1, p2])
    assert ens.epistemic_top_std[1] > ens.epistemic_top_std[0]
    assert ens.tier_jensen_shannon_divergence[1] > ens.tier_jensen_shannon_divergence[0]
    lo, hi = build_conformal_utility_band(42.0, float(ens.total_acc_std[0]))
    assert 0.0 <= lo <= 42.0 <= hi <= 100.0


def test_transliteration_and_orthographic_variants() -> None:
    assert transliterate_to_latin("Москва") == "moskva"
    assert transliterate_to_latin("Αθήνα") == "athena"
    variants = expand_orthographic_variants("Phosphate")
    assert "fosfate" in variants


def test_family_stratification_metrics() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb)[:30]
    responses: list[PolicyResponse] = []
    for pr in prompts:
        cid = pr.expected_answer_ids[0] if pr.expected_answer_ids else None
        cand = None
        if cid is not None:
            cand = CandidateProbabilityEstimate(
                canonical_id=cid,
                exact_answer_string=cid,
                matched_surface=cid,
                aliases=(),
                p_accepted=0.9,
                p_accepted_ci=(0.8, 0.98),
                p_tier_given_accepted=(0.1, 0.2, 0.2, 0.2, 0.3),
                p_top_given_accepted=0.3,
                p_top_ci=(0.2, 0.4),
                expected_points=55.0,
                expected_depth_metres=550,
                cvar_points=30.0,
                cohort_rarity_score=0.5,
                policy_utility=55.0,
                retrieval_score=0.8,
                retrieval_stages=("bounded_join",),
                evidence_for=(),
                evidence_against=(),
                decision_timestamp_utc="2026-12-05T00:00:00Z",
                revision_id="r1",
                epistemic_status=EpistemicStatus.CONDITIONAL_ESTIMATE,
            )
        responses.append(
            PolicyResponse(
                request_id=f"req_{pr.prompt_id}",
                prompt_text=pr.prompt_text,
                dsl_spec=pr.dsl_spec,
                objective=ObjectiveMode.TOP_TIER,
                model_name="calibrated_joint",
                decision_timestamp_utc="2026-12-05T00:00:00Z",
                elapsed_ms=2.0,
                cache_hit=False,
                unknown_prediction=(cand is None),
                unknown_reason=None,
                candidates=(cand,) if cand else (),
                recommended_answer=cand,
                revision_id="r1",
            )
        )
    buckets = stratify_by_valid_pool_size(prompts, responses)
    assert len(buckets) >= 1
    cat_var = analyze_category_family_variance(prompts, responses)
    assert len(cat_var) >= 1
