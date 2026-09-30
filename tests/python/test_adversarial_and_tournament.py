"""Tests for query rewriting, MMR diversity, Dirichlet intervals, adversarial suite, and tournament."""

from rare_signal.config import EngineConfig
from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.eval.adversarial_suite import run_adversarial_suite
from rare_signal.eval.error_taxonomy import classify_error_taxonomy
from rare_signal.eval.splits import partition_by_split
from rare_signal.game.tournament import run_strategy_tournament
from rare_signal.models_types import ObjectiveMode, PolicyRequest
from rare_signal.policy import RareSignalPolicyEngine
from rare_signal.probabilistic import fit_model_suite_for_seed
from rare_signal.probabilistic.dirichlet_ordinal import estimate_dirichlet_tier_intervals
from rare_signal.retrieval.query_rewriter import rewrite_query_for_retrieval


def test_adversarial_suite_and_tournament() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    parts = partition_by_split(prompts)
    cfg = EngineConfig.from_repo(profile="fast")
    suite = fit_model_suite_for_seed(kb, parts.train, parts.val, seed=101)
    engine = RareSignalPolicyEngine(kb, cfg, suites_by_seed={101: suite})

    adv = run_adversarial_suite(kb, prompts, engine, cfg)
    assert adv.all_passed is True, f"Failed cases: {[c for c in adv.cases if not c.passed]}"

    rw = rewrite_query_for_retrieval("Nommer un pays qui se termine par ia")
    assert "country" in rw.expanded_terms

    d_ci = estimate_dirichlet_tier_intervals((0.05, 0.15, 0.30, 0.30, 0.20))
    assert d_ci.expected_points_ci[0] < d_ci.expected_points_ci[1]

    standings = run_strategy_tournament(kb, parts.test, engine, cfg, num_rounds=3, seed=101)
    assert len(standings) == 5
    assert standings[0].mean_round_points > 0.0

    sample_p = parts.test[:15]
    sample_r = [
        engine.recommend(
            PolicyRequest(prompt_text=p.prompt_text, objective=ObjectiveMode.EXPECTED_POINTS)
        )
        for p in sample_p
    ]
    tax = classify_error_taxonomy(sample_p, sample_r)
    assert tax.total_evaluated == len(sample_p)
