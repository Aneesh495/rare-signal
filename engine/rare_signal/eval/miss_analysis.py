"""Miss-case discovery showing where lower estimated popularity fails to yield top tier."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.models_types import PolicyResponse, PromptInstance


@dataclass(frozen=True)
class PopularityMissCase:
    """Explicit failure case where naive popularity/frequency picked a non-top obscure item."""

    prompt_id: str
    prompt_text: str
    category: str
    popularity_pick_id: str
    popularity_pick_name: str
    popularity_pick_familiarity: float
    popularity_pick_memorability: float
    popularity_pick_realized_tier: int
    top_editorial_id: str
    top_editorial_name: str
    top_editorial_familiarity: float
    top_editorial_memorability: float
    explanation: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def extract_popularity_miss_cases(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    popularity_responses: list[PolicyResponse],
    *,
    limit: int = 25,
) -> list[PopularityMissCase]:
    """Identify cases where the lowest-familiarity answer still failed to achieve Tier 5."""
    cases: list[PopularityMissCase] = []
    for prompt, resp in zip(prompts, popularity_responses):
        if prompt.has_zero_valid_answers or not prompt.top_editorial_ids:
            continue
        rec = resp.recommended_answer
        if rec is None or rec.canonical_id not in prompt.expected_answer_ids:
            continue
        realized_tier = prompt.tier_assignments.get(rec.canonical_id, 0)
        if realized_tier >= 5:
            continue
        top_cid = prompt.top_editorial_ids[0]
        pop_ent = kb.by_id.get(rec.canonical_id)
        top_ent = kb.by_id.get(top_cid)
        if pop_ent is None or top_ent is None:
            continue
        if pop_ent.contextual_familiarity <= top_ent.contextual_familiarity:
            cases.append(
                PopularityMissCase(
                    prompt_id=prompt.prompt_id,
                    prompt_text=prompt.prompt_text,
                    category=prompt.category,
                    popularity_pick_id=pop_ent.canonical_id,
                    popularity_pick_name=pop_ent.display_name,
                    popularity_pick_familiarity=pop_ent.contextual_familiarity,
                    popularity_pick_memorability=pop_ent.editorial_memorability,
                    popularity_pick_realized_tier=realized_tier,
                    top_editorial_id=top_ent.canonical_id,
                    top_editorial_name=top_ent.display_name,
                    top_editorial_familiarity=top_ent.contextual_familiarity,
                    top_editorial_memorability=top_ent.editorial_memorability,
                    explanation=(
                        f"'{pop_ent.display_name}' has lower familiarity "
                        f"({pop_ent.contextual_familiarity:.2f} <= {top_ent.contextual_familiarity:.2f}) "
                        f"but scored Tier {realized_tier} due to lower editorial memorability "
                        f"({pop_ent.editorial_memorability:.2f} vs {top_ent.editorial_memorability:.2f})."
                    ),
                )
            )
        if len(cases) >= limit:
            break
    return cases
