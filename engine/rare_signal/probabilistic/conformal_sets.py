"""Split-conformal prediction sets over ordinal rarity tiers with finite-sample coverage."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class ConformalTierCalibration:
    """Calibrated conformal threshold q_hat for nonconformity score 1 - P(tier = y)."""

    alpha: float
    quantile_threshold: float
    calibration_samples: int
    empirical_coverage_on_eval: float
    mean_set_size: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def fit_conformal_tier_quantile(
    cal_tier_probs: np.ndarray,  # shape (M, 5)
    cal_true_tiers: np.ndarray,  # shape (M,) in 0..4
    *,
    alpha: float = 0.10,
) -> float:
    """Compute finite-sample split-conformal quantile q_hat on held-out validation split."""
    m = len(cal_true_tiers)
    if m == 0:
        return 0.90
    true_probs = cal_tier_probs[np.arange(m), cal_true_tiers]
    nonconformity = 1.0 - true_probs
    level = min(1.0, max(0.0, ((m + 1) * (1.0 - alpha)) / m))
    return float(np.quantile(nonconformity, level, method="higher"))


def build_conformal_tier_set(
    tier_probs: tuple[float, ...] | np.ndarray,
    q_hat: float,
) -> tuple[int, ...]:
    """Return 1-indexed tier set {k in 1..5 : 1 - P(T=k) <= q_hat}, always non-empty."""
    probs = np.asarray(tier_probs, dtype=np.float64)
    included = [int(k + 1) for k in range(len(probs)) if (1.0 - float(probs[k])) <= q_hat + 1e-9]
    if not included and len(probs) > 0:
        included = [int(np.argmax(probs)) + 1]
    return tuple(included)


def evaluate_conformal_sets(
    cal_probs: np.ndarray,
    cal_tiers: np.ndarray,
    eval_probs: np.ndarray,
    eval_tiers: np.ndarray,
    *,
    alpha: float = 0.10,
) -> ConformalTierCalibration:
    """Calibrate q_hat on cal split and measure finite-sample coverage & set size on eval split."""
    q_hat = fit_conformal_tier_quantile(cal_probs, cal_tiers, alpha=alpha)
    n = len(eval_tiers)
    if n == 0:
        return ConformalTierCalibration(alpha, round(q_hat, 4), len(cal_tiers), 0.0, 0.0)

    covered = 0
    sizes: list[int] = []
    for i in range(n):
        c_set = build_conformal_tier_set(eval_probs[i], q_hat)
        sizes.append(len(c_set))
        if int(eval_tiers[i] + 1) in c_set:
            covered += 1

    return ConformalTierCalibration(
        alpha=alpha,
        quantile_threshold=round(q_hat, 4),
        calibration_samples=len(cal_tiers),
        empirical_coverage_on_eval=round(covered / n, 4),
        mean_set_size=round(sum(sizes) / n, 3),
    )
