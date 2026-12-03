"""Tests for phrase collocation index, cross-category residuals, and prior sensitivity audits."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eval.cross_category_confusion import CategoryEvalSample, compute_cross_category_residuals
from rare_signal.probabilistic.prior_sensitivity_audit import audit_prior_sensitivity
from rare_signal.retrieval.phrase_collocation_index import PhraseCollocationIndex


def test_phrase_collocation_index_finds_multiword_entities() -> None:
    kb = KnowledgeBase.build_curated()
    idx = PhraseCollocationIndex(kb.entities)
    assert idx.indexed_ngram_count > 100
    hits = idx.search("Gulf Stream", top_k=10)
    assert any("Gulf Stream" in kb.by_id[h.canonical_id].display_name for h in hits if h.canonical_id in kb.by_id)


def test_cross_category_confusion_computes_bias_and_rmse() -> None:
    samples = [
        CategoryEvalSample("Geography", 3.6, 3, True, True, True),
        CategoryEvalSample("Geography", 3.4, 3, False, False, False),
        CategoryEvalSample("Science", 2.1, 4, False, True, False),
        CategoryEvalSample("Science", 2.3, 4, False, True, True),
    ]
    rep = compute_cross_category_residuals(samples)
    assert rep.total_samples == 4
    assert rep.most_overestimated_category == "Geography"
    assert rep.most_underestimated_category == "Science"
    assert rep.overall_tier_rmse > 1.0


def test_prior_sensitivity_audit_checks_kendall_stability() -> None:
    counts = np.array(
        [
            [2.0, 5.0, 3.0, 1.0, 0.0],
            [0.0, 1.0, 2.0, 6.0, 4.0],
            [4.0, 3.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 4.0, 7.0],
        ]
    )
    prior = np.full((4, 5), 0.2)
    cohort = np.array(
        [
            [0.15, 0.35, 0.25, 0.15, 0.10],
            [0.05, 0.10, 0.25, 0.35, 0.25],
            [0.40, 0.30, 0.15, 0.10, 0.05],
            [0.05, 0.05, 0.15, 0.35, 0.40],
        ]
    )
    rep = audit_prior_sensitivity(counts, prior, cohort, [2, 4, 1, 5])
    assert len(rep.points) == 12
    assert rep.min_kendall_tau >= 0.8
    assert rep.max_brier_spread >= 0.0
