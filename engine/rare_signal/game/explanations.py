"""After-round score, ocean-depth, and editorial rarity explanation generator."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.config import ScoringRules
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.game.rules import AnswerEvaluation
from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class RoundPromptExplanation:
    """Post-reveal explanation for a single prompt in a research game round."""

    prompt_id: str
    prompt_text: str
    category: str
    evaluation: AnswerEvaluation
    top_editorial_examples: tuple[str, ...]
    eligible_pool_size: int
    depth_contribution_metres: int
    explanation_prose: str

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["evaluation"] = asdict(self.evaluation)
        return d


def build_prompt_explanation(
    prompt: PromptInstance,
    evaluation: AnswerEvaluation,
    kb: KnowledgeBase,
    rules: ScoringRules,
) -> RoundPromptExplanation:
    """Build detailed post-round score and editorial rarity explanation."""
    top_names = tuple(
        kb.by_id[cid].display_name
        for cid in prompt.top_editorial_ids[:3]
        if cid in kb.by_id
    )
    pool_size = len(prompt.expected_answer_ids)
    if evaluation.timed_out:
        prose = (
            f"Clock expired before submission; scored 0 points (0 m). "
            f"Pool contained {pool_size} valid answers; top editorial picks included "
            f"{', '.join(top_names) if top_names else 'none'}."
        )
    elif not evaluation.accepted:
        prose = (
            f"Answer '{evaluation.submitted_raw}' was not accepted ({evaluation.reason}). "
            f"Valid pool size: {pool_size}. Top editorial picks: "
            f"{', '.join(top_names) if top_names else 'none'}."
        )
    else:
        tier_label = rules.tier_labels[evaluation.tier - 1]
        prose = (
            f"Accepted '{evaluation.resolved_display_name}' in Tier {evaluation.tier} "
            f"({tier_label}) for {evaluation.points} pts ({evaluation.depth_metres} m depth). "
            f"{'Hit Top Editorial Tier!' if evaluation.is_top_editorial else 'Top editorial picks: ' + ', '.join(top_names)}."
        )

    return RoundPromptExplanation(
        prompt_id=prompt.prompt_id,
        prompt_text=prompt.prompt_text,
        category=prompt.category,
        evaluation=evaluation,
        top_editorial_examples=top_names,
        eligible_pool_size=pool_size,
        depth_contribution_metres=evaluation.depth_metres,
        explanation_prose=prose,
    )
