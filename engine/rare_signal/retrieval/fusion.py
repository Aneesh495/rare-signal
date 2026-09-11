"""Score fusion and canonical deduplication across multi-stage retrieval results."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator, EligibilityVerdict
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec


@dataclass(frozen=True)
class RetrievedCandidate:
    """Fused candidate with per-stage contributions and deterministic eligibility verdict."""

    entity: CanonicalEntity
    fused_score: float
    stages: tuple[str, ...]
    verdict: EligibilityVerdict
    matched_surface: str


def fuse_retrieval_stages(
    kb: KnowledgeBase,
    spec: QueryDSLSpec,
    stage_outputs: dict[str, list[tuple[str, float]]],
    *,
    evaluator: EligibilityEvaluator | None = None,
    top_k: int = 80,
) -> list[RetrievedCandidate]:
    """Fuse ranked lists using Reciprocal Rank Fusion + deterministic eligibility weighting."""
    ev = evaluator or EligibilityEvaluator(kb.normalizer)
    stage_weights: dict[str, float] = {
        "bounded_join": 2.4,
        "bm25": 1.1,
        "char_ngram": 0.7,
        "svd_semantic": 0.9,
    }
    rrf_k = 30.0
    fused_scores: dict[str, float] = {}
    stage_hits: dict[str, list[str]] = {}

    for stage_name, ranked_list in stage_outputs.items():
        w = stage_weights.get(stage_name, 1.0)
        seen_in_stage: set[str] = set()
        for rank_idx, (cid, raw_score) in enumerate(ranked_list):
            if cid in seen_in_stage:
                continue
            seen_in_stage.add(cid)
            rrf = w / (rrf_k + rank_idx + 1.0)
            fused_scores[cid] = fused_scores.get(cid, 0.0) + rrf + 0.15 * w * min(1.0, max(0.0, raw_score))
            stage_hits.setdefault(cid, []).append(stage_name)

    out: list[RetrievedCandidate] = []
    for cid, f_score in fused_scores.items():
        ent = kb.by_id.get(cid)
        if ent is None:
            continue
        verdict = ev.evaluate(ent, spec)
        # Penalize candidates that fail deterministic constraints if bounded_join found valid ones
        adj_score = f_score + (0.65 if verdict.is_eligible else -0.45)
        out.append(
            RetrievedCandidate(
                entity=ent,
                fused_score=round(adj_score, 6),
                stages=tuple(stage_hits.get(cid, ())),
                verdict=verdict,
                matched_surface=ent.display_name,
            )
        )

    out.sort(key=lambda c: (-int(c.verdict.is_eligible), -c.fused_score, c.entity.canonical_id))
    return out[:top_k]
