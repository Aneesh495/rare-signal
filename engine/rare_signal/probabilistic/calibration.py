"""Probability calibration (Platt scaling + PAVA isotonic regression) and calibration metrics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize


def _logit(p: np.ndarray) -> np.ndarray:
    pc = np.clip(p, 1e-5, 1.0 - 1e-5)
    return np.log(pc / (1.0 - pc))


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -25.0, 25.0)))


@dataclass(frozen=True)
class CalibrationMetrics:
    """Standard calibration diagnostics."""

    ece: float
    brier: float
    rps: float  # Ranked Probability Score for ordinal tiers


def compute_ece_and_brier(probs: np.ndarray, labels: np.ndarray, *, n_bins: int = 10) -> tuple[float, float]:
    """Compute Expected Calibration Error (ECE) and Brier score."""
    if len(probs) == 0:
        return 0.0, 0.0
    brier = float(np.mean((probs - labels) ** 2))
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(probs)
    for b in range(n_bins):
        lo, hi = edges[b], edges[b + 1]
        if b == n_bins - 1:
            mask = (probs >= lo) & (probs <= hi)
        else:
            mask = (probs >= lo) & (probs < hi)
        cnt = int(np.sum(mask))
        if cnt > 0:
            acc = float(np.mean(labels[mask]))
            conf = float(np.mean(probs[mask]))
            ece += (cnt / n) * abs(acc - conf)
    return round(ece, 6), round(brier, 6)


def compute_ordinal_rps(tier_probs: np.ndarray, true_tiers: np.ndarray) -> float:
    """Compute Ranked Probability Score across K=5 ordered rarity tiers."""
    if len(true_tiers) == 0:
        return 0.0
    k_classes = tier_probs.shape[1]
    cdf_pred = np.cumsum(tier_probs, axis=1)
    one_hot = np.zeros_like(tier_probs)
    one_hot[np.arange(len(true_tiers)), true_tiers] = 1.0
    cdf_true = np.cumsum(one_hot, axis=1)
    rps = float(np.mean(np.sum((cdf_pred[:, :-1] - cdf_true[:, :-1]) ** 2, axis=1) / max(1, k_classes - 1)))
    return round(rps, 6)


class PlattCalibrator:
    """Logistic temperature + bias probability calibrator fitted on validation split."""

    def __init__(self) -> None:
        self.a: float = 1.0
        self.b: float = 0.0
        self.is_fitted: bool = False

    def fit(self, probs: np.ndarray, labels: np.ndarray) -> tuple[float, float]:
        if len(probs) < 5:
            self.is_fitted = True
            return self.a, self.b
        z = _logit(probs)

        def nll(params: np.ndarray) -> float:
            a, b = params[0], params[1]
            p = np.clip(_sigmoid(a * z + b), 1e-7, 1.0 - 1e-7)
            loss = -float(np.mean(labels * np.log(p) + (1.0 - labels) * np.log(1.0 - p)))
            reg = 0.01 * ((a - 1.0) ** 2 + b**2)
            return loss + reg

        res = minimize(nll, np.array([1.0, 0.0]), method="BFGS")
        self.a = float(np.clip(res.x[0], 0.2, 4.0))
        self.b = float(np.clip(res.x[1], -3.0, 3.0))
        self.is_fitted = True
        return self.a, self.b

    def transform(self, probs: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            return probs
        return np.clip(_sigmoid(self.a * _logit(probs) + self.b), 0.002, 0.998)


class IsotonicCalibrator:
    """Pool Adjacent Violators Algorithm (PAVA) monotonic calibrator implemented from scratch."""

    def __init__(self) -> None:
        self.x_thresholds: np.ndarray = np.array([0.0, 1.0])
        self.y_values: np.ndarray = np.array([0.0, 1.0])
        self.is_fitted: bool = False

    def fit(self, probs: np.ndarray, labels: np.ndarray) -> None:
        if len(probs) < 8:
            self.is_fitted = True
            return
        order = np.argsort(probs)
        x_sorted = probs[order]
        y_sorted = labels[order].astype(np.float64)

        # PAVA blocks: [sum_y, count, x_min, x_max]
        blocks: list[list[float]] = []
        for xi, yi in zip(x_sorted, y_sorted):
            blocks.append([float(yi), 1.0, float(xi), float(xi)])
            while len(blocks) >= 2:
                prev = blocks[-2]
                curr = blocks[-1]
                if (prev[0] / prev[1]) > (curr[0] / curr[1]):
                    prev[0] += curr[0]
                    prev[1] += curr[1]
                    prev[3] = curr[3]
                    blocks.pop()
                else:
                    break

        xs: list[float] = []
        ys: list[float] = []
        for sum_y, cnt, x_lo, x_hi in blocks:
            xs.append(0.5 * (x_lo + x_hi))
            ys.append(float(np.clip(sum_y / cnt, 0.005, 0.995)))

        self.x_thresholds = np.array(xs, dtype=np.float64)
        self.y_values = np.array(ys, dtype=np.float64)
        self.is_fitted = True

    def transform(self, probs: np.ndarray) -> np.ndarray:
        if not self.is_fitted or len(self.x_thresholds) < 2:
            return probs
        return np.clip(np.interp(probs, self.x_thresholds, self.y_values), 0.002, 0.998)
