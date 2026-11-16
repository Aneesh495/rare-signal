"""Tests for Bayesian Probit GLM, ordinal diagnostics, BM25F tuner, AC-3 SAT narrowing, and taxonomy DAG."""

from __future__ import annotations

import numpy as np

from rare_signal.corpus import KnowledgeBase, get_type_ancestors, list_types_for_category
from rare_signal.corpus.pack_builder import build_annotated_prompt_pack
from rare_signal.dsl import DSLCompiler
from rare_signal.eligibility import propagate_dsl_constraints
from rare_signal.probabilistic import (
    BayesianProbitRanker,
    compute_ordinal_diagnostics,
)
from rare_signal.retrieval import (
    classify_query_intent,
    tune_fielded_bm25_weights,
)


def test_bayesian_probit_and_ordinal_diagnostics() -> None:
    rng = np.random.default_rng(19)
    x = rng.normal(0.0, 1.0, size=(120, 4))
    w_true = np.array([1.2, -0.8, 0.5, 0.3])
    y = (rng.normal(0.0, 1.0, size=120) + (x @ w_true) > 0.0).astype(np.float64)

    model = BayesianProbitRanker(prior_precision=1.0, max_iter=20)
    diag = model.fit(x[:90], y[:90])
    assert diag.iterations >= 1
    probs, stds = model.predict_proba_with_std(x[90:])
    assert np.all((probs > 0.0) & (probs < 1.0))
    assert np.all(stds > 0.0)

    tier_probs = np.tile(np.array([[0.10, 0.15, 0.25, 0.25, 0.25]]), (30, 1))
    tiers = rng.integers(1, 6, size=30)
    od = compute_ordinal_diagnostics(tier_probs, tiers)
    assert len(od.cutpoint_brier_scores) == 4
    assert 0.0 <= od.ordered_concordance_c_index <= 1.0


def test_ac3_constraint_solver_and_intent_classifier() -> None:
    c = DSLCompiler()
    spec_ok = c.compile("type:chemical_element starts_with=y length_min=5").spec
    dom_ok = propagate_dsl_constraints(spec_ok)
    assert dom_ok.feasible is True
    assert dom_ok.min_length == 5
    assert dom_ok.required_prefix == "y"

    spec_bad = c.compile("type:country starts_with=a not_contains=a").spec
    dom_bad = propagate_dsl_constraints(spec_bad)
    assert dom_bad.feasible is False

    intent = classify_query_intent(spec_ok)
    assert intent.is_lexical_constrained is True
    assert "bounded_join" in intent.recommended_stage_order


def test_bm25f_tuner_and_taxonomy_dag() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb)[:40]
    trials = tune_fielded_bm25_weights(kb.entities[:300], prompts, grid=((1.4, 0.70),))
    assert len(trials) == 1
    assert 0.0 <= trials[0].recall_at_20 <= 1.0

    assert "city" in get_type_ancestors("capital")
    assert "chemical_element" in list_types_for_category("Science & Chemistry")
