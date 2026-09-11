"""Bounded relational join retriever matching typed DSL constraints."""

from __future__ import annotations

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec


class BoundedJoinRetriever:
    """Executes bounded type-and-attribute joins capped at max_candidates."""

    def __init__(
        self,
        kb: KnowledgeBase,
        evaluator: EligibilityEvaluator | None = None,
    ) -> None:
        self.kb = kb
        self.evaluator = evaluator or EligibilityEvaluator(kb.normalizer)

    def query(
        self,
        spec: QueryDSLSpec,
        *,
        max_candidates: int = 250,
    ) -> list[tuple[str, float]]:
        """Retrieve and score eligible entities within bounded join budget."""
        pool: list[CanonicalEntity] = []
        if spec.type_constraints:
            seen: set[str] = set()
            for req_t in spec.type_constraints:
                for ent in self.kb.by_type.get(req_t, ()):
                    if ent.canonical_id not in seen:
                        seen.add(ent.canonical_id)
                        pool.append(ent)
                # Broaden to compatible subtype aliases (e.g. city -> capital_city)
                if req_t == "city":
                    for ent in self.kb.by_type.get("capital_city", ()):
                        if ent.canonical_id not in seen:
                            seen.add(ent.canonical_id)
                            pool.append(ent)
                elif req_t == "animal":
                    for ent in self.kb.by_type.get("bird", ()):
                        if ent.canonical_id not in seen:
                            seen.add(ent.canonical_id)
                            pool.append(ent)
        else:
            pool = self.kb.entities

        results: list[tuple[str, float]] = []
        for ent in pool[: max_candidates * 2]:
            verdict = self.evaluator.evaluate(ent, spec)
            if verdict.is_eligible:
                results.append((ent.canonical_id, verdict.deterministic_score))
                if len(results) >= max_candidates:
                    break
        results.sort(key=lambda kv: (-kv[1], kv[0]))
        return results[:max_candidates]
