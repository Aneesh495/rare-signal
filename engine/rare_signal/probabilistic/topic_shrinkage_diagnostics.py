"""Hierarchical Empirical Bayes topic shrinkage and variance-reduction diagnostics."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.probabilistic.empirical_bayes import EmpiricalBayesRanker


@dataclass(frozen=True)
class TopicShrinkageSummary:
    """Diagnostics showing pooling weight and shift from raw rate to Empirical Bayes posterior."""

    category: str
    sample_count: int
    shrinkage_weight: float
    accepted_rate_shrunk: float
    top_rate_shrunk: float
    tier_5_prob_shrunk: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def summarize_topic_shrinkage(ranker: EmpiricalBayesRanker) -> list[TopicShrinkageSummary]:
    """Extract per-category shrinkage telemetry from a fitted EmpiricalBayesRanker."""
    rows: list[TopicShrinkageSummary] = []
    for cat, post in sorted(ranker.category_posteriors.items()):
        t5 = post.tier_probs_shrunk[4] if len(post.tier_probs_shrunk) == 5 else 0.0
        rows.append(
            TopicShrinkageSummary(
                category=cat,
                sample_count=post.sample_count,
                shrinkage_weight=post.shrinkage_weight,
                accepted_rate_shrunk=post.accepted_rate_shrunk,
                top_rate_shrunk=post.top_rate_shrunk,
                tier_5_prob_shrunk=t5,
            )
        )
    return rows
