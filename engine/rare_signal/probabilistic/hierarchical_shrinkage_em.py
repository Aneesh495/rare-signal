"""Expectation-Maximization hierarchical prior variance estimator for Empirical Bayes pooling.

Estimates between-category variance (tau^2) and within-category observation noise (sigma^2)
via marginal likelihood / EM fixed-point updates over grouped binary or ordinal outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class HierarchicalVarianceEstimate:
    """Empirical Bayes hyperparameters and per-category posterior means after EM convergence."""

    grand_mean: float
    between_category_var: float
    within_category_var: float
    iterations: int
    converged: bool
    category_posteriors: dict[str, float]
    shrinkage_weights: dict[str, float]


def fit_hierarchical_em(
    category_outcomes: dict[str, Sequence[float]],
    *,
    max_iter: int = 40,
    tol: float = 1e-6,
) -> HierarchicalVarianceEstimate:
    """Estimate grand mean mu and variance components via Empirical Bayes EM."""
    groups = {k: list(v) for k, v in category_outcomes.items() if len(v) > 0}
    if not groups:
        return HierarchicalVarianceEstimate(0.0, 0.01, 0.1, 0, True, {}, {})

    n_total = sum(len(v) for v in groups.values())
    mu = sum(sum(v) for v in groups.values()) / max(1, n_total)
    # Initial variance components
    sigma2 = 0.12
    tau2 = 0.04

    post_means: dict[str, float] = {}
    shrink_b: dict[str, float] = {}
    converged = False
    iters = 0

    for it in range(1, max_iter + 1):
        iters = it
        prev_mu, prev_tau2, prev_sigma2 = mu, tau2, sigma2

        # E-step: compute BLUP posterior mean & conditional variance per category
        post_vars: dict[str, float] = {}
        for cat, vals in groups.items():
            n_k = len(vals)
            y_bar = sum(vals) / n_k
            obs_var = sigma2 / n_k
            # Shrinkage coefficient toward prior mu (higher when obs_var is large vs tau2)
            weight_data = tau2 / max(1e-9, tau2 + obs_var)
            post_means[cat] = weight_data * y_bar + (1.0 - weight_data) * mu
            shrink_b[cat] = weight_data
            post_vars[cat] = 1.0 / max(1e-9, (1.0 / max(1e-9, tau2)) + (n_k / max(1e-9, sigma2)))

        # M-step: update grand mean mu, between-category tau^2, within-category sigma^2
        k_groups = len(groups)
        mu = sum(post_means.values()) / max(1, k_groups)
        tau2 = sum((post_means[c] - mu) ** 2 + post_vars[c] for c in groups) / max(1, k_groups)
        tau2 = max(1e-5, min(1.0, tau2))

        ss_within = 0.0
        for cat, vals in groups.items():
            pm = post_means[cat]
            pv = post_vars[cat]
            for y in vals:
                ss_within += (y - pm) ** 2 + pv
        sigma2 = max(1e-5, min(1.0, ss_within / max(1, n_total)))

        if (
            abs(mu - prev_mu) < tol
            and abs(tau2 - prev_tau2) < tol
            and abs(sigma2 - prev_sigma2) < tol
        ):
            converged = True
            break

    return HierarchicalVarianceEstimate(
        grand_mean=round(mu, 6),
        between_category_var=round(tau2, 6),
        within_category_var=round(sigma2, 6),
        iterations=iters,
        converged=converged,
        category_posteriors={k: round(v, 6) for k, v in sorted(post_means.items())},
        shrinkage_weights={k: round(v, 6) for k, v in sorted(shrink_b.items())},
    )
