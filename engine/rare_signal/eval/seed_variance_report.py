"""Seed-to-seed ranking concordance, Kendall's tau similarity, and top-K stability audit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from scipy.stats import kendalltau


@dataclass(frozen=True)
class SeedPairwiseStability:
    """Rank-order similarity between two independent training seeds over test prompts."""

    seed_a: int
    seed_b: int
    mean_kendall_tau: float
    top1_agreement_rate: float
    top3_jaccard: float
    prompts_compared: int


def compute_seed_concordance(
    seed_a: int,
    seed_b: int,
    rankings_a: Sequence[Sequence[str]],
    rankings_b: Sequence[Sequence[str]],
) -> SeedPairwiseStability:
    """Measure Kendall rank correlation, Top-1 match rate, and Top-3 Jaccard across two seeds."""
    taus: list[float] = []
    top1_hits = 0
    jacc3: list[float] = []
    n = min(len(rankings_a), len(rankings_b))

    for idx in range(n):
        ra = list(rankings_a[idx])
        rb = list(rankings_b[idx])
        if not ra or not rb:
            continue
        if ra[0] == rb[0]:
            top1_hits += 1
        set_a = set(ra[:3])
        set_b = set(rb[:3])
        jacc3.append(len(set_a & set_b) / max(1, len(set_a | set_b)))

        common = [cid for cid in ra if cid in rb]
        if len(common) >= 3:
            pos_a = [ra.index(cid) for cid in common]
            pos_b = [rb.index(cid) for cid in common]
            tau_val, _ = kendalltau(pos_a, pos_b)
            if tau_val == tau_val:  # skip NaN
                taus.append(float(tau_val))

    return SeedPairwiseStability(
        seed_a=seed_a,
        seed_b=seed_b,
        mean_kendall_tau=round(sum(taus) / len(taus) if taus else 0.0, 5),
        top1_agreement_rate=round(top1_hits / max(1, n), 5),
        top3_jaccard=round(sum(jacc3) / len(jacc3) if jacc3 else 0.0, 5),
        prompts_compared=n,
    )
