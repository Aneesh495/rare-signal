"""Credible intervals, bootstrap uncertainty estimation, and interval coverage checks."""

from __future__ import annotations

import math

import numpy as np


def compute_credible_interval(
    mean_prob: float,
    std_prob: float,
    *,
    z_score: float = 1.645,  # 90% normal-approx interval on logit scale
) -> tuple[float, float]:
    """Compute asymmetric logit-space credible interval clamped to [0.001, 0.999]."""
    p = max(0.002, min(0.998, mean_prob))
    s = max(0.01, std_prob)
    logit_p = math.log(p / (1.0 - p))
    # Delta method std on logit scale: s / (p*(1-p))
    logit_std = min(2.2, s / max(0.04, p * (1.0 - p)))
    lo = 1.0 / (1.0 + math.exp(-(logit_p - z_score * logit_std)))
    hi = 1.0 / (1.0 + math.exp(-(logit_p + z_score * logit_std)))
    return round(lo, 4), round(hi, 4)


def empirical_interval_coverage(
    intervals: list[tuple[float, float]],
    observed_rates: np.ndarray,
) -> float:
    """Measure empirical coverage of predicted probability intervals against empirical targets."""
    if not intervals or len(observed_rates) == 0:
        return 0.0
    hits = 0
    for (lo, hi), obs in zip(intervals, observed_rates):
        if lo - 1e-6 <= float(obs) <= hi + 1e-6:
            hits += 1
    return round(hits / len(intervals), 4)
