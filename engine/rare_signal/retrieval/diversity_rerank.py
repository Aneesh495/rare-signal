"""Maximal Marginal Relevance (MMR) diversity reranker for candidate pools."""

from __future__ import annotations

from rare_signal.retrieval.fusion import RetrievedCandidate


def _jaccard_tokens(a: str, b: str) -> float:
    sa = set(a.split())
    sb = set(b.split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def rerank_mmr_diversity(
    candidates: list[RetrievedCandidate],
    *,
    lambda_relevance: float = 0.78,
    top_k: int = 25,
) -> list[RetrievedCandidate]:
    """Select diverse high-scoring candidates while preserving deterministic eligibility ordering."""
    if len(candidates) <= 2:
        return candidates[:top_k]

    eligible = [c for c in candidates if c.verdict.is_eligible]
    ineligible = [c for c in candidates if not c.verdict.is_eligible]

    selected: list[RetrievedCandidate] = []
    remaining = list(eligible)
    while remaining and len(selected) < top_k:
        best_idx = 0
        best_score = -1e9
        for i, cand in enumerate(remaining):
            rel = cand.fused_score
            if not selected:
                div_pen = 0.0
            else:
                max_sim = max(
                    _jaccard_tokens(cand.entity.normalized_name, s.entity.normalized_name)
                    + (0.25 if cand.entity.entity_type == s.entity.entity_type else 0.0)
                    for s in selected
                )
                div_pen = max_sim
            mmr = lambda_relevance * rel - (1.0 - lambda_relevance) * div_pen
            if mmr > best_score:
                best_score = mmr
                best_idx = i
        selected.append(remaining.pop(best_idx))

    if len(selected) < top_k:
        selected.extend(ineligible[: top_k - len(selected)])
    return selected
