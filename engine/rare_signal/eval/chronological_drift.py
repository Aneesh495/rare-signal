"""Chronological distribution-shift and historical revision drift analyzer."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eval.splits import build_chronological_split
from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class ChronologicalDriftReport:
    """Compares pool size, familiarity, and tier distributions across early vs late windows."""

    early_count: int
    late_count: int
    early_mean_pool_size: float
    late_mean_pool_size: float
    early_mean_familiarity: float
    late_mean_familiarity: float
    familiarity_shift: float
    revision_ids_observed: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def analyze_chronological_drift(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    *,
    cutoff_fraction: float = 0.75,
) -> ChronologicalDriftReport:
    """Compare early vs late chronological prompt windows for distribution drift."""
    early, late = build_chronological_split(prompts, cutoff_fraction=cutoff_fraction)

    def summarize(group: list[PromptInstance]) -> tuple[float, float]:
        pools: list[int] = []
        fams: list[float] = []
        for p in group:
            pools.append(len(p.expected_answer_ids))
            for cid in p.expected_answer_ids:
                ent = kb.by_id.get(cid)
                if ent is not None:
                    fams.append(ent.contextual_familiarity)
        mean_pool = sum(pools) / max(1, len(pools))
        mean_fam = sum(fams) / max(1, len(fams))
        return mean_pool, mean_fam

    e_pool, e_fam = summarize(early)
    l_pool, l_fam = summarize(late)
    revs = tuple(sorted({p.revision_id for p in prompts}))

    return ChronologicalDriftReport(
        early_count=len(early),
        late_count=len(late),
        early_mean_pool_size=round(e_pool, 2),
        late_mean_pool_size=round(l_pool, 2),
        early_mean_familiarity=round(e_fam, 4),
        late_mean_familiarity=round(l_fam, 4),
        familiarity_shift=round(l_fam - e_fam, 4),
        revision_ids_observed=revs,
    )
