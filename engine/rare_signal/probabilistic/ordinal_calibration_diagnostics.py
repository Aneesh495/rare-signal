"""Proportional-odds diagnostics and cumulative ordinal tier confusion entropy."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class OrdinalCalibrationDiagnostics:
    """Evaluates ordered tier calibration across the 4 cumulative cutpoints (T>=2 .. T>=5)."""

    cutpoint_brier_scores: tuple[float, ...]
    mean_tier_shannon_entropy: float
    ordered_concordance_c_index: float
    calibration_slope: float


def compute_ordinal_diagnostics(
    p_tier_given_accepted: np.ndarray,
    true_tiers_1based: np.ndarray,
) -> OrdinalCalibrationDiagnostics:
    """Compute cumulative threshold Brier scores, C-index concordance, and entropy."""
    n = len(true_tiers_1based)
    if n == 0:
        return OrdinalCalibrationDiagnostics((0.0, 0.0, 0.0, 0.0), 0.0, 0.5, 1.0)

    k = p_tier_given_accepted.shape[1]
    cut_briers: list[float] = []
    for threshold in range(2, k + 1):
        # P(Tier >= threshold)
        prob_ge = np.sum(p_tier_given_accepted[:, threshold - 1 :], axis=1)
        y_ge = (true_tiers_1based >= threshold).astype(np.float64)
        cut_briers.append(round(float(np.mean((prob_ge - y_ge) ** 2)), 6))

    pc = np.clip(p_tier_given_accepted, 1e-9, 1.0)
    entropy = float(np.mean(-np.sum(pc * np.log2(pc), axis=1)))

    # Expected tier scalar for Harrell's C-index concordance
    tiers_vec = np.arange(1, k + 1, dtype=np.float64)
    exp_tier = p_tier_given_accepted @ tiers_vec
    concordant = 0.0
    comparable = 0.0
    limit = min(n, 250)  # bound O(n^2) cost deterministically
    for i in range(limit):
        for j in range(i + 1, limit):
            if true_tiers_1based[i] == true_tiers_1based[j]:
                continue
            comparable += 1.0
            # Apply the declared numerical tie rule before testing order:
            # near-equal predictions contribute half in either direction.
            if abs(exp_tier[i] - exp_tier[j]) < 1e-9:
                concordant += 0.5
            elif (true_tiers_1based[i] > true_tiers_1based[j] and exp_tier[i] > exp_tier[j]) or (
                true_tiers_1based[i] < true_tiers_1based[j] and exp_tier[i] < exp_tier[j]
            ):
                concordant += 1.0
    c_idx = (concordant / comparable) if comparable > 0 else 0.5

    # Simple least-squares slope of realized tier vs predicted expected tier
    var_pred = float(np.var(exp_tier[:limit]))
    if var_pred > 1e-9:
        cov = float(np.mean((exp_tier[:limit] - np.mean(exp_tier[:limit])) * (true_tiers_1based[:limit] - np.mean(true_tiers_1based[:limit]))))
        slope = cov / var_pred
    else:
        slope = 1.0

    return OrdinalCalibrationDiagnostics(
        cutpoint_brier_scores=tuple(cut_briers),
        mean_tier_shannon_entropy=round(entropy, 5),
        ordered_concordance_c_index=round(c_idx, 5),
        calibration_slope=round(slope, 4),
    )
