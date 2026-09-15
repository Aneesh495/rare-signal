"""Selection-bias propensity modeling and Inverse Propensity Weighting (IPW)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -25.0, 25.0)))


@dataclass(frozen=True)
class SelectionBiasReport:
    """Diagnostics quantifying divergence between representative cohort and volunteered attempts."""

    mean_ipw_weight: float
    min_ipw_weight: float
    max_ipw_weight: float
    propensity_auc_proxy: float
    volunteered_skew_correlation: float


class SelectionBiasCorrector:
    """Fits propensity P(volunteered | x) vs representative cohort and yields stabilized IPW weights."""

    def __init__(self, *, l2: float = 2.0, min_clip: float = 0.25, max_clip: float = 4.0) -> None:
        self.l2 = l2
        self.min_clip = min_clip
        self.max_clip = max_clip
        self.weights: np.ndarray = np.zeros(0, dtype=np.float64)
        self.bias: float = 0.0
        self.is_fitted: bool = False

    def fit_and_compute_weights(
        self,
        features: np.ndarray,
        cohort_counts: np.ndarray,
        volunteered_counts: np.ndarray,
    ) -> tuple[np.ndarray, SelectionBiasReport]:
        """Fit logistic propensity for volunteered over-representation and return stabilized IPWs."""
        n, d = features.shape
        if n == 0:
            return np.zeros(0, dtype=np.float64), SelectionBiasReport(1.0, 1.0, 1.0, 0.5, 0.0)

        # Target indicator: 1 where volunteered attempts disproportionately exceed representative cohort share
        cohort_share = cohort_counts / max(1.0, float(np.sum(cohort_counts)))
        vol_share = volunteered_counts / max(1.0, float(np.sum(volunteered_counts)))
        y_over = (vol_share > cohort_share * 1.15).astype(np.float64)

        w = np.zeros(d, dtype=np.float64)
        b = 0.0
        lr = 0.25
        for _ in range(120):
            logits = features @ w + b
            p = _sigmoid(logits)
            err = p - y_over
            grad_w = (features.T @ err) / n + (self.l2 / n) * w
            grad_b = float(np.mean(err))
            w -= lr * grad_w
            b -= lr * grad_b

        self.weights = w
        self.bias = b
        self.is_fitted = True

        prop = np.clip(_sigmoid(features @ w + b), 0.1, 0.9)
        base_rate = float(np.mean(y_over))
        raw_ratio = (cohort_counts + 1.0) / (volunteered_counts + 1.0)
        # Stabilized IPW combines propensity adjustment with direct cohort/volunteered ratio
        stabilized = (0.5 * (max(0.1, base_rate) / prop)) + (0.5 * raw_ratio)
        clipped = np.clip(stabilized, self.min_clip, self.max_clip)
        clipped = clipped / max(1e-9, float(np.mean(clipped)))

        # Correlation between familiarity (1 - feature[3]) and volunteered skew
        unfam = features[:, 3]
        skew_vec = np.log((volunteered_counts + 1.0) / (cohort_counts + 1.0))
        if float(np.std(unfam)) > 1e-8 and float(np.std(skew_vec)) > 1e-8:
            corr = float(np.corrcoef(unfam, skew_vec)[0, 1])
        else:
            corr = 0.0

        pos = prop[y_over > 0.5]
        neg = prop[y_over <= 0.5]
        auc_proxy = float(np.mean(pos) - np.mean(neg) + 0.5) if len(pos) > 0 and len(neg) > 0 else 0.5
        auc_proxy = max(0.0, min(1.0, auc_proxy))

        report = SelectionBiasReport(
            mean_ipw_weight=round(float(np.mean(clipped)), 4),
            min_ipw_weight=round(float(np.min(clipped)), 4),
            max_ipw_weight=round(float(np.max(clipped)), 4),
            propensity_auc_proxy=round(auc_proxy, 4),
            volunteered_skew_correlation=round(corr, 4),
        )
        return clipped, report
