"""Detailed calibration decomposition, MCE, risk-coverage abstention curves, and bootstrap CIs."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from rare_signal.probabilistic.calibration import compute_ece_and_brier, compute_ordinal_rps


@dataclass(frozen=True)
class BrierDecomposition:
    """Murphy (1973) decomposition: Brier = Reliability - Resolution + Uncertainty."""

    brier_score: float
    reliability: float
    resolution: float
    uncertainty: float
    ece: float
    mce: float
    log_loss: float


@dataclass(frozen=True)
class RiskCoveragePoint:
    """Selective abstention trade-off at a confidence threshold."""

    threshold: float
    coverage: float
    accepted_accuracy: float
    selective_risk: float
    abstained_count: int


@dataclass(frozen=True)
class ModelCalibrationAblation:
    """Calibration metrics + bootstrap confidence bounds for one ranker variant."""

    model_name: str
    acceptance_brier: BrierDecomposition
    top_tier_brier: BrierDecomposition
    ordinal_rps: float
    brier_ci_lower: float
    brier_ci_upper: float
    risk_coverage_curve: tuple[RiskCoveragePoint, ...]


def decompose_brier(
    probs: np.ndarray,
    labels: np.ndarray,
    *,
    n_bins: int = 10,
) -> BrierDecomposition:
    """Compute Murphy reliability-resolution-uncertainty decomposition and MCE/NLL."""
    n = len(probs)
    if n == 0:
        return BrierDecomposition(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    p = np.clip(np.asarray(probs, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    y = np.asarray(labels, dtype=np.float64)
    base_rate = float(np.mean(y))
    uncertainty = base_rate * (1.0 - base_rate)

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    reliability = 0.0
    resolution = 0.0
    mce = 0.0

    for b in range(n_bins):
        lo, hi = edges[b], edges[b + 1]
        if b == n_bins - 1:
            mask = (p >= lo) & (p <= hi)
        else:
            mask = (p >= lo) & (p < hi)
        cnt = int(np.sum(mask))
        if cnt > 0:
            mean_p = float(np.mean(p[mask]))
            mean_y = float(np.mean(y[mask]))
            gap = abs(mean_p - mean_y)
            reliability += (cnt / n) * ((mean_p - mean_y) ** 2)
            resolution += (cnt / n) * ((mean_y - base_rate) ** 2)
            if gap > mce:
                mce = gap

    ece, brier = compute_ece_and_brier(p, y, n_bins=n_bins)
    nll = float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
    return BrierDecomposition(
        brier_score=round(brier, 6),
        reliability=round(reliability, 6),
        resolution=round(resolution, 6),
        uncertainty=round(uncertainty, 6),
        ece=round(ece, 6),
        mce=round(mce, 6),
        log_loss=round(nll, 6),
    )


def compute_risk_coverage_curve(
    probs: np.ndarray,
    labels: np.ndarray,
    *,
    thresholds: Sequence[float] = (0.35, 0.50, 0.65, 0.75, 0.85, 0.92),
) -> tuple[RiskCoveragePoint, ...]:
    """Sweep confidence abstention thresholds to quantify risk-coverage trade-off."""
    n = len(probs)
    if n == 0:
        return ()
    p = np.asarray(probs, dtype=np.float64)
    y = np.asarray(labels, dtype=np.float64)
    points: list[RiskCoveragePoint] = []
    for thr in thresholds:
        keep = p >= thr
        kept = int(np.sum(keep))
        cov = kept / n
        if kept > 0:
            acc = float(np.mean(y[keep]))
            risk = 1.0 - acc
        else:
            acc = 1.0
            risk = 0.0
        points.append(
            RiskCoveragePoint(
                threshold=round(float(thr), 3),
                coverage=round(cov, 4),
                accepted_accuracy=round(acc, 4),
                selective_risk=round(risk, 4),
                abstained_count=n - kept,
            )
        )
    return tuple(points)


def bootstrap_brier_interval(
    probs: np.ndarray,
    labels: np.ndarray,
    *,
    seed: int = 101,
    n_boot: int = 200,
) -> tuple[float, float]:
    """Compute non-parametric 95% bootstrap CI over candidate-level Brier scores."""
    n = len(probs)
    if n == 0:
        return 0.0, 0.0
    sq_err = (np.asarray(probs, dtype=np.float64) - np.asarray(labels, dtype=np.float64)) ** 2
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        means[b] = float(np.mean(sq_err[idx]))
    lo, hi = np.percentile(means, [2.5, 97.5])
    return round(float(lo), 6), round(float(hi), 6)


class CalibrationAblationRunner:
    """Runs decomposition, ordinal RPS, and selective abstention studies per ranker."""

    def analyze_model(
        self,
        model_name: str,
        *,
        p_accepted: np.ndarray,
        y_accepted: np.ndarray,
        p_top_given_accepted: np.ndarray,
        y_top_given_accepted: np.ndarray,
        p_tier_given_accepted: np.ndarray,
        y_tier_zero_indexed: np.ndarray,
        seed: int = 101,
    ) -> ModelCalibrationAblation:
        acc_decomp = decompose_brier(p_accepted, y_accepted)
        top_decomp = decompose_brier(p_top_given_accepted, y_top_given_accepted)
        rps = compute_ordinal_rps(p_tier_given_accepted, y_tier_zero_indexed)
        ci_lo, ci_hi = bootstrap_brier_interval(p_accepted, y_accepted, seed=seed)
        rc_curve = compute_risk_coverage_curve(p_accepted, y_accepted)
        return ModelCalibrationAblation(
            model_name=model_name,
            acceptance_brier=acc_decomp,
            top_tier_brier=top_decomp,
            ordinal_rps=round(rps, 6),
            brier_ci_lower=ci_lo,
            brier_ci_upper=ci_hi,
            risk_coverage_curve=rc_curve,
        )
