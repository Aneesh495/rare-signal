"""Hyperparameter sensitivity audit across Dirichlet prior concentration and cohort shrinkage weights."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class PriorSensitivityPoint:
    """Single evaluated combination of Dirichlet pseudo-count strength and cohort shrinkage."""

    dirichlet_alpha: float
    cohort_blend: float
    posterior_brier: float
    posterior_nll: float
    kendall_tau_vs_reference: float
    mean_top1_confidence: float


@dataclass(frozen=True)
class PriorSensitivityReport:
    """Grid audit verifying monotonic stability and non-fragility under prior perturbations."""

    reference_alpha: float
    reference_blend: float
    min_kendall_tau: float
    max_brier_spread: float
    best_point: PriorSensitivityPoint
    points: tuple[PriorSensitivityPoint, ...]


def audit_prior_sensitivity(
    observed_counts: np.ndarray,
    prior_probs: np.ndarray,
    cohort_probs: np.ndarray,
    true_tiers_1based: Sequence[int],
    *,
    alpha_grid: Sequence[float] = (0.5, 1.5, 3.0, 6.0),
    cohort_blends: Sequence[float] = (0.25, 0.50, 0.75),
    reference_alpha: float = 1.5,
    reference_blend: float = 0.50,
) -> PriorSensitivityReport:
    """Sweep Dirichlet pseudo-count and cohort prior blends, logging Brier/NLL and rank tau."""
    counts = np.asarray(observed_counts, dtype=np.float64)
    prior = np.asarray(prior_probs, dtype=np.float64)
    cohort = np.asarray(cohort_probs, dtype=np.float64)
    labels = np.asarray(true_tiers_1based, dtype=np.int64) - 1
    n, k = counts.shape
    tier_weights = np.arange(1.0, float(k) + 1.0, dtype=np.float64)

    ref_post = _posterior_matrix(counts, prior, cohort, reference_alpha, reference_blend)
    ref_expected = ref_post @ tier_weights

    points: list[PriorSensitivityPoint] = []
    for alpha in alpha_grid:
        for blend in cohort_blends:
            post = _posterior_matrix(counts, prior, cohort, float(alpha), float(blend))
            exp_tier = post @ tier_weights
            tau = _kendall_tau_b(exp_tier, ref_expected)
            brier = _multiclass_brier(post, labels)
            nll = _multiclass_nll(post, labels)
            top1_conf = float(np.mean(np.max(post, axis=1))) if n > 0 else 0.0
            points.append(
                PriorSensitivityPoint(
                    dirichlet_alpha=float(alpha),
                    cohort_blend=float(blend),
                    posterior_brier=round(brier, 6),
                    posterior_nll=round(nll, 6),
                    kendall_tau_vs_reference=round(tau, 6),
                    mean_top1_confidence=round(top1_conf, 6),
                )
            )

    briers = [p.posterior_brier for p in points]
    min_tau = min((p.kendall_tau_vs_reference for p in points), default=1.0)
    spread = (max(briers) - min(briers)) if briers else 0.0
    best = min(points, key=lambda p: (p.posterior_nll, p.posterior_brier))

    return PriorSensitivityReport(
        reference_alpha=reference_alpha,
        reference_blend=reference_blend,
        min_kendall_tau=round(min_tau, 6),
        max_brier_spread=round(spread, 6),
        best_point=best,
        points=tuple(points),
    )


def _posterior_matrix(
    counts: np.ndarray,
    prior: np.ndarray,
    cohort: np.ndarray,
    alpha: float,
    blend: float,
) -> np.ndarray:
    mixed_prior = (1.0 - blend) * prior + blend * cohort
    mixed_prior = np.clip(mixed_prior, 1e-6, 1.0)
    mixed_prior = mixed_prior / np.sum(mixed_prior, axis=1, keepdims=True)
    num = counts + alpha * mixed_prior
    denom = np.sum(num, axis=1, keepdims=True)
    return num / np.where(denom <= 0.0, 1.0, denom)


def _multiclass_brier(probs: np.ndarray, labels: np.ndarray) -> float:
    if len(labels) == 0:
        return 0.0
    n, k = probs.shape
    one_hot = np.zeros((n, k), dtype=np.float64)
    idx = np.clip(labels, 0, k - 1)
    one_hot[np.arange(n), idx] = 1.0
    return float(np.mean(np.sum((probs - one_hot) ** 2, axis=1)))


def _multiclass_nll(probs: np.ndarray, labels: np.ndarray) -> float:
    if len(labels) == 0:
        return 0.0
    p = np.clip(probs, 1e-12, 1.0)
    idx = np.clip(labels, 0, p.shape[1] - 1)
    return float(-np.mean(np.log(p[np.arange(len(idx)), idx])))


def _kendall_tau_b(x: np.ndarray, y: np.ndarray) -> float:
    n = min(len(x), len(y))
    if n < 2:
        return 1.0
    concordant = 0
    discordant = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[i] - x[j]
            dy = y[i] - y[j]
            prod = dx * dy
            if prod > 1e-12:
                concordant += 1
            elif prod < -1e-12:
                discordant += 1
    total = concordant + discordant
    if total == 0:
        return 1.0
    return (concordant - discordant) / float(total)
