"""Unit tests for conformal tier sets, multi-level taxonomy priors, BM25F, and drift monitor."""

import numpy as np

from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.eval.chronological_drift import analyze_chronological_drift
from rare_signal.probabilistic.conformal_sets import (
    build_conformal_tier_set,
    evaluate_conformal_sets,
)
from rare_signal.probabilistic.topic_hierarchies import MultiLevelTaxonomyPriors
from rare_signal.retrieval.bm25_fielded import BM25FIndex


def test_conformal_sets_and_taxonomy_priors() -> None:
    rng = np.random.default_rng(42)
    cal_probs = rng.dirichlet([1.0, 2.0, 3.0, 2.0, 1.0], size=80)
    cal_tiers = np.array([int(rng.choice(5, p=p)) for p in cal_probs], dtype=np.int64)
    eval_probs = rng.dirichlet([1.0, 2.0, 3.0, 2.0, 1.0], size=120)
    eval_tiers = np.array([int(rng.choice(5, p=p)) for p in eval_probs], dtype=np.int64)

    res = evaluate_conformal_sets(cal_probs, cal_tiers, eval_probs, eval_tiers, alpha=0.10)
    assert res.empirical_coverage_on_eval >= 0.78
    assert 1.0 <= res.mean_set_size <= 5.0
    assert len(build_conformal_tier_set((0.1, 0.2, 0.4, 0.2, 0.1), 0.7)) >= 1

    kb = KnowledgeBase.build_curated()
    priors = MultiLevelTaxonomyPriors(kb.entities)
    node = priors.lookup("Geography", "country")
    assert node.count >= 100
    assert 0.0 < node.mean_familiarity < 1.0


def test_bm25_fielded_and_chronological_drift() -> None:
    kb = KnowledgeBase.build_curated()
    idx = BM25FIndex(kb.entities)
    hits = idx.query("ceylon sri lanka", top_k=5)
    assert hits and hits[0][0] == "country:sri_lanka"

    prompts = build_annotated_prompt_pack(kb, profile="fast")
    drift = analyze_chronological_drift(kb, prompts, cutoff_fraction=0.75)
    assert drift.early_count > 100
    assert drift.late_count > 50
