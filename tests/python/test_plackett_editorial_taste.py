"""Tests for Plackett-Luce editorial ranking and editorial taste feature decomposition."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.models_types import PromptInstance
from rare_signal.probabilistic import (
    EditorialListSample,
    PlackettLuceRanker,
    analyze_editorial_taste,
    rank_by_editorial_taste,
)


def test_plackett_luce_recovers_editorial_ordering() -> None:
    rng = np.random.default_rng(42)
    true_theta = np.array([0.8, 0.2, 1.4, -0.7, 0.9, 1.6, 0.3, -0.2, 0.5, 0.1, -0.6, -0.8, 0.3, 0.4])
    samples: list[EditorialListSample] = []
    for k in range(35):
        feats = rng.normal(0.0, 1.0, size=(5, len(true_theta)))
        utilities = feats @ true_theta + rng.gumbel(0.0, 0.15, size=5)
        order = tuple(int(i) for i in np.argsort(-utilities))
        samples.append(
            EditorialListSample(
                prompt_id=f"pl_{k}",
                candidate_ids=tuple(f"c_{i}" for i in range(5)),
                features=feats,
                ordered_indices=order,
            )
        )

    model = PlackettLuceRanker(l2_penalty=1.0, max_iter=150)
    diag = model.fit(samples)
    assert diag.mcfadden_r2 > 0.20
    assert diag.mean_top1_prob > 0.55

    # Check held-out pairwise ordering consistency
    test_feats = rng.normal(0.0, 1.0, size=(4, len(true_theta)))
    test_u = test_feats @ true_theta
    best_idx = int(np.argmax(test_u))
    worst_idx = int(np.argmin(test_u))
    assert model.predict_pairwise_win_prob(test_feats[best_idx], test_feats[worst_idx]) > 0.70

    ranked = model.rank_candidates([f"cand_{i}" for i in range(4)], test_feats)
    assert ranked[0].canonical_id == f"cand_{best_idx}"
    assert all(0.0 <= r.ci_lower_prob <= r.choice_probability <= r.ci_upper_prob <= 1.0 for r in ranked)


def test_editorial_taste_prefers_sweet_spot_over_chalk_and_noise() -> None:
    kb = KnowledgeBase.build_curated()
    prompt_text = "Name a country in Africa starting with M"
    dsl = DSLCompiler().compile(prompt_text).spec
    prompt = PromptInstance(
        prompt_id="taste_1",
        family_id="fam_taste",
        category="Geography",
        prompt_text=prompt_text,
        language="en",
        dsl_spec=dsl,
        split="train",
        revision_id="r1",
        created_at_utc="2026-12-05T00:00:00Z",
        expected_answer_ids=("country:morocco", "country:mauritania"),
        top_editorial_ids=("country:mauritania",),
        tier_assignments={"country:morocco": 1, "country:mauritania": 5},
        annotator_judgments={},
        cohort_response_counts={"country:morocco": 40, "country:mauritania": 3},
        volunteered_attempt_counts={"country:morocco": 60, "country:mauritania": 2},
    )
    morocco = kb.by_id["country:morocco"]
    mauritania = kb.by_id["country:mauritania"]
    b_mor = analyze_editorial_taste(morocco, prompt)
    b_mau = analyze_editorial_taste(mauritania, prompt)
    assert b_mau.sweet_spot_proximity > b_mor.sweet_spot_proximity
    assert b_mau.composite_taste_score > b_mor.composite_taste_score

    ranked = rank_by_editorial_taste([morocco, mauritania], prompt)
    assert ranked[0].canonical_id == "country:mauritania"
