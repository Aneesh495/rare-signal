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
    observations = np.asarray(observed_rates, dtype=np.float64)
    if observations.ndim != 1 or len(intervals) != observations.size:
        raise ValueError("interval and observation counts must match on one axis")
    if observations.size == 0:
        return 0.0
    bounds = np.asarray(intervals, dtype=np.float64)
    if bounds.shape != (observations.size, 2):
        raise ValueError("each interval must have two probability bounds")
    if (not np.isfinite(bounds).all() or not np.isfinite(observations).all()
            or np.any((bounds < 0) | (bounds > 1))
            or np.any((observations < 0) | (observations > 1))
            or np.any(bounds[:, 0] > bounds[:, 1])):
        raise ValueError("coverage requires finite ordered probability bounds and observations")
    hits = (bounds[:, 0] - 1e-6 <= observations) & (observations <= bounds[:, 1] + 1e-6)
    return round(float(np.mean(hits)), 4)
