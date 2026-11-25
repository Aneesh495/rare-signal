"""Hierarchical Dirichlet-Multinomial smoothing for sparse ordinal rarity tier histograms.

Smooths noisy small-sample tier distributions toward category-level empirical priors
via conjugate Dirichlet pseudocounts alpha_k = precision * pi_k.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class SmoothedTierDistribution:
    """Dirichlet posterior expectation and variance over ordinal tiers 1..5."""

    canonical_id: str
    posterior_probs: tuple[float, ...]
    posterior_stds: tuple[float, ...]
    effective_sample_size: float
    credible_expected_points: float


class DirichletTierSmoother:
    """Conjugate Dirichlet-Multinomial smoother per trivia category."""

    def __init__(self, *, prior_concentration: float = 6.0) -> None:
        self.prior_concentration = prior_concentration
        self.category_priors: dict[str, np.ndarray] = {}
        self.global_prior = np.array([0.24, 0.23, 0.21, 0.17, 0.15], dtype=np.float64)

    def fit_category_priors(self, category_tier_counts: dict[str, np.ndarray]) -> dict[str, tuple[float, ...]]:
        """Estimate normalized empirical Dirichlet mean vectors per category."""
        total_counts = np.zeros(5, dtype=np.float64)
        for cat, vec in category_tier_counts.items():
            v = np.maximum(0.0, np.asarray(vec, dtype=np.float64))
            if v.shape != (5,):
                continue
            total_counts += v
        if float(np.sum(total_counts)) > 0.0:
            self.global_prior = (total_counts + 1.0) / float(np.sum(total_counts + 1.0))

        out: dict[str, tuple[float, ...]] = {}
        for cat, vec in sorted(category_tier_counts.items()):
            v = np.maximum(0.0, np.asarray(vec, dtype=np.float64))
            # Empirical Bayes mix toward global prior
            smoothed = v + 4.0 * self.global_prior
            pi = smoothed / float(np.sum(smoothed))
            self.category_priors[cat] = pi
            out[cat] = tuple(round(float(x), 6) for x in pi)
        return out

    def smooth_entity_counts(
        self,
        canonical_id: str,
        category: str,
        observed_tier_counts: Sequence[float] | np.ndarray,
        *,
        points_table: tuple[int, ...] = (10, 25, 50, 75, 100),
    ) -> SmoothedTierDistribution:
        """Compute posterior predictive mean and marginal Dirichlet standard deviations."""
        prior_pi = self.category_priors.get(category, self.global_prior)
        alpha = self.prior_concentration * prior_pi
        counts = np.maximum(0.0, np.asarray(observed_tier_counts, dtype=np.float64))
        post_alpha = alpha + counts
        alpha0 = float(np.sum(post_alpha))
        mean_p = post_alpha / max(1e-9, alpha0)
        var_p = (post_alpha * (alpha0 - post_alpha)) / max(1e-9, (alpha0**2) * (alpha0 + 1.0))
        std_p = np.sqrt(np.maximum(0.0, var_p))

        exp_pts = float(sum(float(mean_p[i]) * points_table[i] for i in range(min(5, len(points_table)))))
        return SmoothedTierDistribution(
            canonical_id=canonical_id,
            posterior_probs=tuple(round(float(x), 6) for x in mean_p),
            posterior_stds=tuple(round(float(x), 6) for x in std_p),
            effective_sample_size=round(alpha0, 3),
            credible_expected_points=round(exp_pts, 4),
        )
