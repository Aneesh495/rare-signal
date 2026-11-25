"""Tests for Dirichlet tier smoothing, bigram phrase proximity index, paired bootstrap, and blind commitment."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus import KnowledgeBase
from rare_signal.eval import run_paired_bootstrap_test
from rare_signal.game import compute_blind_seal_hash, verify_blind_reveal
from rare_signal.probabilistic import DirichletTierSmoother
from rare_signal.retrieval import PhraseProximityIndex


def test_dirichlet_tier_smoother_and_paired_bootstrap() -> None:
    smoother = DirichletTierSmoother(prior_concentration=8.0)
    priors = smoother.fit_category_priors(
        {
            "Geography": np.array([25.0, 20.0, 18.0, 15.0, 12.0]),
            "Astronomy": np.array([10.0, 12.0, 15.0, 20.0, 22.0]),
        }
    )
    assert priors["Astronomy"][4] > priors["Geography"][4]
    dist = smoother.smooth_entity_counts("astro:haumea", "Astronomy", np.array([0, 0, 1, 2, 7]))
    assert abs(sum(dist.posterior_probs) - 1.0) < 1e-4
    assert dist.credible_expected_points > 55.0

    res = run_paired_bootstrap_test(
        "calibrated_joint",
        [75.0, 100.0, 50.0, 100.0, 75.0, 80.0],
        "popularity",
        [10.0, 25.0, 25.0, 50.0, 10.0, 25.0],
        n_boot=300,
        seed=101,
    )
    assert res.mean_delta > 40.0
    assert res.p_value_two_sided < 0.05
    assert res.wins_a == 6


def test_phrase_proximity_and_blind_commitment() -> None:
    kb = KnowledgeBase.build_curated()
    pidx = PhraseProximityIndex(kb.entities)
    hits = pidx.search("Cape of Good Hope or Great Barrier Reef", top_k=10)
    assert len(hits) >= 1
    assert any(h.unigram_overlap >= 2 for h in hits)

    seal = compute_blind_seal_hash("p1", ("c:1", "c:2"), {"c:1": 2, "c:2": 5})
    ver_ok = verify_blind_reveal(
        prompt_id="p1",
        committed_hash=seal,
        expected_answer_ids=("c:1", "c:2"),
        tier_assignments={"c:1": 2, "c:2": 5},
        decision_ts_utc="2026-12-05T12:00:05Z",
        reveal_ts_utc="2026-12-05T12:00:30Z",
    )
    assert ver_ok.valid is True
    ver_tamper = verify_blind_reveal(
        prompt_id="p1",
        committed_hash=seal,
        expected_answer_ids=("c:1", "c:2"),
        tier_assignments={"c:1": 2, "c:2": 5},
        decision_ts_utc="2026-12-05T12:00:35Z",
        reveal_ts_utc="2026-12-05T12:00:10Z",
    )
    assert ver_tamper.valid is False
