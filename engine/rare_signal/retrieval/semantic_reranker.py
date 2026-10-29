"""Maximal Marginal Relevance (MMR) & attribute-affinity semantic reranker.

Prevents top-K trivia suggestions from collapsing onto orthographic variants or
redundant sub-entities by balancing prompt-qualifier affinity with lexical and
semantic diversity across candidate representations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity, QueryDSLSpec
from rare_signal.normalization.unicode_fold import fold_unicode


def _char_trigrams(surface: str) -> set[str]:
    padded = f"^{fold_unicode(surface)}$"
    if len(padded) < 3:
        return {padded}
    return {padded[i : i + 3] for i in range(len(padded) - 2)}


def jaccard_trigram_similarity(a: str, b: str) -> float:
    """Compute trigram Jaccard overlap between two entity surfaces."""
    ta = _char_trigrams(a)
    tb = _char_trigrams(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


@dataclass(frozen=True)
class RerankedEntityResult:
    """Single entity entry produced by MMR diversity reranking."""

    canonical_id: str
    display_name: str
    base_relevance: float
    diversity_penalty: float
    mmr_score: float


class SemanticDiversityReranker:
    """Reranks candidates using attribute alignment plus Maximal Marginal Relevance."""

    def __init__(self, *, mmr_lambda: float = 0.72) -> None:
        self.mmr_lambda = mmr_lambda

    def score_attribute_affinity(self, entity: CanonicalEntity, spec: QueryDSLSpec) -> float:
        """Compute normalized affinity between entity attributes and typed DSL qualifiers."""
        score = 0.35 if (not spec.type_constraints or entity.entity_type in spec.type_constraints) else 0.05
        if not spec.qualifiers:
            return round(score + 0.15 * entity.editorial_memorability, 6)

        hits = 0
        for q in spec.qualifiers:
            key = q.field.casefold()
            val = str(q.value).casefold()
            if key in entity.attributes:
                attr_val = str(entity.attributes[key]).casefold()
                if q.operator in {"=", "eq", "in"} and val == attr_val:
                    hits += 1
                elif q.operator == "!=" and val != attr_val:
                    hits += 1
            elif key == "surface":
                norm = entity.normalized_name
                if q.operator == "starts_with" and norm.startswith(val):
                    hits += 1
                elif q.operator == "ends_with" and norm.endswith(val):
                    hits += 1
        frac = hits / max(1, len(spec.qualifiers))
        total = 0.55 * frac + 0.25 * score + 0.20 * entity.editorial_memorability
        return round(min(1.0, max(0.0, total)), 6)

    def rerank_mmr(
        self,
        entities: Sequence[CanonicalEntity],
        spec: QueryDSLSpec,
        *,
        base_scores: dict[str, float] | None = None,
        top_k: int = 10,
    ) -> list[RerankedEntityResult]:
        """Greedily select top_k candidates maximizing lambda*rel - (1-lambda)*max_sim."""
        if not entities or top_k <= 0:
            return []

        rel_map: dict[str, float] = {}
        for ent in entities:
            aff = self.score_attribute_affinity(ent, spec)
            ext = base_scores.get(ent.canonical_id, aff) if base_scores else aff
            rel_map[ent.canonical_id] = 0.6 * ext + 0.4 * aff

        remaining = list(entities)
        selected: list[CanonicalEntity] = []
        results: list[RerankedEntityResult] = []
        lam = self.mmr_lambda

        while remaining and len(results) < top_k:
            best_idx = 0
            best_mmr = -math.inf
            best_pen = 0.0
            for idx, cand in enumerate(remaining):
                rel = rel_map[cand.canonical_id]
                if not selected:
                    max_sim = 0.0
                else:
                    max_sim = max(
                        jaccard_trigram_similarity(cand.display_name, sel.display_name)
                        for sel in selected
                    )
                # Penalize exact same category-era duplication slightly
                if selected and any(
                    set(cand.categories) == set(s.categories) and cand.entity_type == s.entity_type and max_sim > 0.45
                    for s in selected
                ):
                    max_sim = min(1.0, max_sim + 0.12)
                mmr = lam * rel - (1.0 - lam) * max_sim
                if mmr > best_mmr:
                    best_mmr = mmr
                    best_idx = idx
                    best_pen = max_sim

            chosen = remaining.pop(best_idx)
            selected.append(chosen)
            results.append(
                RerankedEntityResult(
                    canonical_id=chosen.canonical_id,
                    display_name=chosen.display_name,
                    base_relevance=round(rel_map[chosen.canonical_id], 6),
                    diversity_penalty=round(best_pen, 6),
                    mmr_score=round(best_mmr, 6),
                )
            )
        return results
