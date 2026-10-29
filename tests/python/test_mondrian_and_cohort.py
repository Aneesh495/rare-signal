"""Tests for Mondrian conformal tier prediction, GBDT residual calibrator, and cohort simulator."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.game import TriviaCohortSimulator
from rare_signal.probabilistic import (
    GradientBoostedResidualCalibrator,
    MondrianConformalTierPredictor,
)


def test_mondrian_conformal_guarantees_category_coverage() -> None:
    rng = np.random.default_rng(11)
    n = 150
    probs = rng.dirichlet(np.array([1.2, 1.5, 2.0, 2.2, 2.5]), size=n)
    tiers = np.array(
        [int(rng.choice([1, 2, 3, 4, 5], p=probs[i])) for i in range(n)],
        dtype=np.int64,
    )
    cats = ["Geography" if i % 2 == 0 else "Science & Chemistry" for i in range(n)]

    cal = MondrianConformalTierPredictor(alpha=0.10, min_category_samples=15)
    stats = cal.fit(probs, tiers, cats)
    assert "Geography" in stats and "Science & Chemistry" in stats
    assert stats["Geography"].empirical_coverage >= 0.84
    assert stats["Science & Chemistry"].empirical_coverage >= 0.84

    pset = cal.predict_set("ent:1", "Geography", np.array([0.05, 0.10, 0.20, 0.30, 0.35]))
    assert len(pset.allowed_tiers) >= 1
    assert 5 in pset.allowed_tiers


def test_gradient_boosted_calibrator_improves_logloss() -> None:
    rng = np.random.default_rng(29)
    x = rng.normal(0.0, 1.0, size=(240, 6))
    # Non-linear threshold interaction
    z = 1.8 * (x[:, 0] > 0.1) * (x[:, 1] < 0.4) - 1.1 * x[:, 2]
    probs_true = 1.0 / (1.0 + np.exp(-z))
    y = (rng.uniform(0.0, 1.0, size=240) < probs_true).astype(np.float64)

    clf = GradientBoostedResidualCalibrator(n_estimators=28, learning_rate=0.15)
    losses = clf.fit(x[:180], y[:180])
    assert len(losses) >= 5
    assert losses[-1] < losses[0]
    preds = clf.predict_proba(x[180:])
    assert np.all((preds > 0.0) & (preds < 1.0))


def test_cohort_simulator_exposes_chalk_trap_vs_deep_cut() -> None:
    kb = KnowledgeBase.build_curated()
    morocco = kb.by_id["country:morocco"]
    mauritania = kb.by_id["country:mauritania"]
    mali = kb.by_id["country:mali"]
    sim = TriviaCohortSimulator(n_players=600, seed=101)
    res = sim.simulate_prompt_cohort([morocco, mali, mauritania])
    by_id = {r.canonical_id: r for r in res}
    assert by_id["country:morocco"].simulated_share > by_id["country:mauritania"].simulated_share
    assert by_id["country:mauritania"].unique_bonus_probability > by_id["country:morocco"].unique_bonus_probability
