"""Dirichlet-Ordinal posterior credible intervals for 5-tier rarity distributions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TierCredibleInterval:
    """90% Dirichlet posterior credible interval per tier (1..5)."""

    mean_probs: tuple[float, ...]
    ci_low: tuple[float, ...]
    ci_high: tuple[float, ...]
    expected_points_ci: tuple[float, float]


def estimate_dirichlet_tier_intervals(
    p_tier_given_accepted: tuple[float, ...],
    *,
    effective_sample_size: float = 18.0,
    tier_points: tuple[int, ...] = (10, 25, 50, 75, 100),
    n_draws: int = 400,
    seed: int = 101,
) -> TierCredibleInterval:
    """Draw Dirichlet posterior samples around predicted tier simplex to bound expected points."""
    probs = np.clip(np.array(p_tier_given_accepted, dtype=np.float64), 1e-3, 1.0)
    probs /= np.sum(probs)
    alphas = np.maximum(0.2, probs * effective_sample_size)
    rng = np.random.default_rng(seed)
    draws = rng.dirichlet(alphas, size=n_draws)  # (n_draws, 5)

    pts_vec = np.array(tier_points, dtype=np.float64)
    exp_pts_draws = draws @ pts_vec
    lo = np.percentile(draws, 5, axis=0)
    hi = np.percentile(draws, 95, axis=0)

    return TierCredibleInterval(
        mean_probs=tuple(round(float(x), 4) for x in probs),
        ci_low=tuple(round(float(x), 4) for x in lo),
        ci_high=tuple(round(float(x), 4) for x in hi),
        expected_points_ci=(
            round(float(np.percentile(exp_pts_draws, 5)), 2),
            round(float(np.percentile(exp_pts_draws, 95)), 2),
        ),
    )
