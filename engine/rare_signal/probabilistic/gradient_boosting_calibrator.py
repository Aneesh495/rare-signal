"""Pure-NumPy gradient-boosted residual stump ensemble for non-linear feature calibration.

Captures non-additive threshold interactions (for example low corpus frequency combined with
high contextual familiarity false-friends) on top of linear hierarchical log-odds.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class DecisionStump:
    """Single depth-1 regression tree stump fitted to negative gradient residuals."""

    feature_idx: int
    threshold: float
    left_value: float
    right_value: float
    gain: float


@dataclass
class GradientBoostedResidualCalibrator:
    """Lightweight stagewise additive stump booster using logistic binomial deviance."""

    n_estimators: int = 32
    learning_rate: float = 0.12
    l2_leaf: float = 2.0
    max_thresholds_per_feature: int = 12
    base_logit: float = 0.0
    stumps: list[DecisionStump] = field(default_factory=list)

    @staticmethod
    def _sigmoid(z: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))

    def fit(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        *,
        sample_weights: np.ndarray | None = None,
    ) -> list[float]:
        """Fit binary log-loss gradient-boosted stumps and return per-round training loss."""
        n = len(labels)
        if n == 0:
            return []
        y = np.asarray(labels, dtype=np.float64)
        w = np.ones(n, dtype=np.float64) if sample_weights is None else np.asarray(sample_weights, dtype=np.float64)
        w = np.maximum(w, 1e-6)

        mean_y = float(np.sum(w * y) / np.sum(w))
        mean_y = max(1e-4, min(1.0 - 1e-4, mean_y))
        self.base_logit = math.log(mean_y / (1.0 - mean_y))
        logits = np.full(n, self.base_logit, dtype=np.float64)
        self.stumps.clear()

        losses: list[float] = []
        n_features = features.shape[1]

        # Precompute candidate quantile split thresholds per feature
        cand_thresholds: list[np.ndarray] = []
        quantiles = np.linspace(0.08, 0.92, self.max_thresholds_per_feature)
        for j in range(n_features):
            col = features[:, j]
            vals = np.unique(np.quantile(col, quantiles))
            cand_thresholds.append(vals)

        for _ in range(self.n_estimators):
            probs = self._sigmoid(logits)
            # First and second derivatives of binomial deviance (Newton step)
            grad = w * (probs - y)
            hess = w * probs * (1.0 - probs)
            total_g = float(np.sum(grad))
            total_h = float(np.sum(hess))

            best_stump: DecisionStump | None = None
            best_gain = 1e-6

            for j in range(n_features):
                col = features[:, j]
                for thr in cand_thresholds[j]:
                    left = col <= thr
                    if not np.any(left) or np.all(left):
                        continue
                    g_l = float(np.sum(grad[left]))
                    h_l = float(np.sum(hess[left]))
                    g_r = total_g - g_l
                    h_r = total_h - h_l
                    gain = (
                        (g_l * g_l) / (h_l + self.l2_leaf)
                        + (g_r * g_r) / (h_r + self.l2_leaf)
                        - (total_g * total_g) / (total_h + self.l2_leaf)
                    )
                    if gain > best_gain:
                        best_gain = gain
                        v_l = -g_l / (h_l + self.l2_leaf)
                        v_r = -g_r / (h_r + self.l2_leaf)
                        best_stump = DecisionStump(
                            feature_idx=j,
                            threshold=float(thr),
                            left_value=float(v_l),
                            right_value=float(v_r),
                            gain=float(gain),
                        )

            if best_stump is None:
                break
            self.stumps.append(best_stump)
            step = np.where(
                features[:, best_stump.feature_idx] <= best_stump.threshold,
                best_stump.left_value,
                best_stump.right_value,
            )
            logits += self.learning_rate * step
            p_cur = np.clip(self._sigmoid(logits), 1e-6, 1.0 - 1e-6)
            loss = float(-np.sum(w * (y * np.log(p_cur) + (1.0 - y) * np.log(1.0 - p_cur))) / np.sum(w))
            losses.append(round(loss, 6))

        return losses

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        """Predict calibrated probabilities over feature matrix."""
        if features.shape[0] == 0:
            return np.zeros(0, dtype=np.float64)
        logits = np.full(features.shape[0], self.base_logit, dtype=np.float64)
        for st in self.stumps:
            step = np.where(
                features[:, st.feature_idx] <= st.threshold,
                st.left_value,
                st.right_value,
            )
            logits += self.learning_rate * step
        return self._sigmoid(logits)
