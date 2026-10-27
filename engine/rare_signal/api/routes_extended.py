"""Extended API handlers for objective comparison, tournament runs, entity provenance, and matrix view."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.eligibility.explain_matrix import build_eligibility_matrix
from rare_signal.game.tournament import run_strategy_tournament
from rare_signal.models_types import ObjectiveMode, PolicyRequest
from rare_signal.retrieval.alias_graph import AliasResolutionGraph


def handle_compare_objectives(
    policy_engine: Any,
    payload: dict[str, Any],
    default_seed: int,
) -> tuple[int, dict[str, Any]]:
    """Run the same prompt under all 3 objectives and 2 risk settings for live comparison."""
    prompt_text = str(payload.get("prompt_text", "")).strip()
    if not prompt_text:
        return 400, {"error": "prompt_text is required"}
    model_name = str(payload.get("model_name", "calibrated_joint"))
    cohort_name = str(payload.get("cohort_name", "general_trivia_2026"))

    comparisons: dict[str, Any] = {}
    for obj in (ObjectiveMode.TOP_TIER, ObjectiveMode.EXPECTED_POINTS, ObjectiveMode.COHORT_RARITY):
        resp = policy_engine.recommend(
            PolicyRequest(
                prompt_text=prompt_text,
                objective=obj,
                risk_aversion=0.35 if obj == ObjectiveMode.EXPECTED_POINTS else 0.0,
                cohort_name=cohort_name,
                model_name=model_name,
                seed=default_seed,
            )
        )
        comparisons[obj.value] = {
            "recommended": resp.recommended_answer.to_dict() if resp.recommended_answer else None,
            "unknown_prediction": resp.unknown_prediction,
            "top_3": [c.to_dict() for c in resp.candidates[:3]],
        }
    return 200, {"prompt_text": prompt_text, "cohort_name": cohort_name, "objectives": comparisons}


def handle_entity_lookup(kb: Any, canonical_id: str) -> tuple[int, dict[str, Any]]:
    ent = kb.by_id.get(canonical_id)
    if ent is None:
        return 404, {"error": f"Unknown canonical_id '{canonical_id}'"}
    return 200, {"entity": ent.to_dict()}


def handle_constraint_matrix(kb: Any, evaluator: Any, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    prompt_text = str(payload.get("prompt_text", "")).strip()
    if not prompt_text:
        return 400, {"error": "prompt_text is required"}
    comp = DSLCompiler().compile(prompt_text)
    pool = []
    for req_t in comp.spec.type_constraints:
        pool.extend(kb.by_type.get(req_t, ()))
    if not pool:
        pool = kb.entities[:40]
    rows = build_eligibility_matrix(comp.spec, pool, evaluator, limit=25)
    return 200, {
        "prompt_text": prompt_text,
        "dsl_valid": comp.is_valid,
        "matrix": [r.to_dict() for r in rows],
    }


def handle_tournament(
    kb: Any,
    prompts: list[Any],
    policy_engine: Any,
    config: Any,
) -> tuple[int, dict[str, Any]]:
    standings = run_strategy_tournament(kb, prompts, policy_engine, config, num_rounds=3, seed=101)
    return 200, {"standings": [s.to_dict() for s in standings]}


def handle_disambiguate_surface(kb: Any, surface: str) -> tuple[int, dict[str, Any]]:
    """Inspect alias graph resolution, collisions, and obsolete redirects for a surface."""
    clean = surface.strip()
    if not clean:
        return 400, {"error": "surface query parameter is required"}
    graph = AliasResolutionGraph(kb)
    rep = graph.resolve_surface(clean)
    return 200, {
        "disambiguation": asdict(rep),
        "top_collisions": [
            {"surface": surf, "candidate_ids": list(cids)}
            for surf, cids in graph.list_collisions(limit=12)
        ],
    }
