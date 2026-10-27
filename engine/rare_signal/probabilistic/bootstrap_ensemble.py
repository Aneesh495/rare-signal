"""Seed-ensemble uncertainty quantification and epistemic disagreement entropy.

Combines calibrated predictions across independent training seeds (e.g. 101, 202, 303)
to separate irreducible aleatoric uncertainty from seed-dependent epistemic variance.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from rare_signal.probabilistic.baselines import ComponentPredictions


@dataclass(frozen=True)
class EnsembleUncertaintySummary:
    """Decomposed aleatoric and epistemic uncertainty across candidate rows."""

    mean_p_accepted: np.ndarray
    mean_p_top: np.ndarray
    mean_p_tier: np.ndarray
    epistemic_acc_std: np.ndarray
    epistemic_top_std: np.ndarray
    tier_jensen_shannon_divergence: np.ndarray
    total_acc_std: np.ndarray


def _entropy_bits(probs: np.ndarray) -> np.ndarray:
    pc = np.clip(probs, 1e-9, 1.0)
    return -np.sum(pc * np.log2(pc), axis=-1)


def aggregate_seed_predictions(
    seed_predictions: Sequence[ComponentPredictions],
    *,
    weights: Sequence[float] | None = None,
) -> EnsembleUncertaintySummary:
    """Aggregate multiple seed ComponentPredictions into ensemble means and JSD uncertainty."""
    if not seed_predictions:
        empty = np.zeros(0, dtype=np.float64)
        return EnsembleUncertaintySummary(
            mean_p_accepted=empty,
            mean_p_top=empty,
            mean_p_tier=np.zeros((0, 5), dtype=np.float64),
            epistemic_acc_std=empty,
            epistemic_top_std=empty,
            tier_jensen_shannon_divergence=empty,
            total_acc_std=empty,
        )

    m = len(seed_predictions)
    if weights is None:
        w = np.full(m, 1.0 / m, dtype=np.float64)
    else:
        w = np.asarray(weights, dtype=np.float64)
        w = w / np.sum(w)

    acc_stack = np.stack([p.p_accepted for p in seed_predictions], axis=0)  # (m, N)
    top_stack = np.stack([p.p_top_given_accepted for p in seed_predictions], axis=0)
    tier_stack = np.stack([p.p_tier_given_accepted for p in seed_predictions], axis=0)  # (m, N, 5)
    aleatoric_acc_stack = np.stack([p.p_accepted_std for p in seed_predictions], axis=0)

    mean_acc = np.tensordot(w, acc_stack, axes=(0, 0))
    mean_top = np.tensordot(w, top_stack, axes=(0, 0))
    mean_tier = np.tensordot(w, tier_stack, axes=(0, 0))
    mean_tier = mean_tier / np.maximum(np.sum(mean_tier, axis=1, keepdims=True), 1e-9)

    epistemic_acc_var = np.tensordot(w, (acc_stack - mean_acc[None, :]) ** 2, axes=(0, 0))
    epistemic_top_var = np.tensordot(w, (top_stack - mean_top[None, :]) ** 2, axes=(0, 0))
    mean_aleatoric_var = np.tensordot(w, aleatoric_acc_stack**2, axes=(0, 0))

    # Jensen-Shannon divergence across tier distributions measures seed disagreement
    entropy_of_mix = _entropy_bits(mean_tier)
    per_seed_entropies = _entropy_bits(tier_stack)  # (m, N)
    mean_seed_entropy = np.tensordot(w, per_seed_entropies, axes=(0, 0))
    jsd = np.maximum(0.0, entropy_of_mix - mean_seed_entropy)

    return EnsembleUncertaintySummary(
        mean_p_accepted=mean_acc,
        mean_p_top=mean_top,
        mean_p_tier=mean_tier,
        epistemic_acc_std=np.sqrt(np.maximum(0.0, epistemic_acc_var)),
        epistemic_top_std=np.sqrt(np.maximum(0.0, epistemic_top_var)),
        tier_jensen_shannon_divergence=jsd,
        total_acc_std=np.sqrt(np.maximum(0.0, epistemic_acc_var + mean_aleatoric_var)),
    )


def build_conformal_utility_band(
    expected_utility: float,
    total_std: float,
    *,
    quantile_scale: float = 1.645,
) -> tuple[float, float]:
    """Return bounded non-negative expected-points prediction interval [lo, hi]."""
    half = max(0.0, quantile_scale * math.sqrt(max(0.0, total_std))) * 100.0
    lo = max(0.0, expected_utility - half)
    hi = min(100.0, expected_utility + half)
    return round(lo, 3), round(hi, 3)
