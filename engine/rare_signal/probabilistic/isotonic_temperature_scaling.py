"""Vector and global temperature scaling with isotonic reliability post-processing."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class TemperatureScalingResult:
    """Summary of fitted temperature parameters and calibration improvements."""

    temperature: float
    class_biases: tuple[float, ...]
    nll_before: float
    nll_after: float
    brier_before: float
    brier_after: float
    ece_before: float
    ece_after: float
    sample_count: int


def _safe_clip_probs(probs: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    arr = np.asarray(probs, dtype=np.float64)
    arr = np.clip(arr, eps, 1.0)
    row_sums = np.sum(arr, axis=1, keepdims=True)
    row_sums = np.where(row_sums <= 0.0, 1.0, row_sums)
    return arr / row_sums


def _probs_to_logits(probs: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    clipped = _safe_clip_probs(probs, eps=eps)
    logits = np.log(clipped)
    return logits - np.mean(logits, axis=1, keepdims=True)


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals, axis=1, keepdims=True)


def compute_multiclass_nll(probs: np.ndarray, labels_0based: np.ndarray) -> float:
    """Compute mean negative log-likelihood for 0-based class labels."""
    if len(labels_0based) == 0:
        return 0.0
    p = _safe_clip_probs(probs)
    idx = np.clip(labels_0based.astype(np.int64), 0, p.shape[1] - 1)
    chosen = p[np.arange(len(idx)), idx]
    return float(-np.mean(np.log(chosen)))


def compute_multiclass_brier(probs: np.ndarray, labels_0based: np.ndarray) -> float:
    """Compute multi-class Brier score across all outcome classes."""
    if len(labels_0based) == 0:
        return 0.0
    p = _safe_clip_probs(probs)
    n, k = p.shape
    one_hot = np.zeros((n, k), dtype=np.float64)
    idx = np.clip(labels_0based.astype(np.int64), 0, k - 1)
    one_hot[np.arange(n), idx] = 1.0
    return float(np.mean(np.sum((p - one_hot) ** 2, axis=1)))


def compute_top1_ece(probs: np.ndarray, labels_0based: np.ndarray, *, n_bins: int = 10) -> float:
    """Compute Top-1 Expected Calibration Error over confidence bins."""
    if len(labels_0based) == 0:
        return 0.0
    p = _safe_clip_probs(probs)
    conf = np.max(p, axis=1)
    pred = np.argmax(p, axis=1)
    correct = (pred == labels_0based).astype(np.float64)
    edges = np.linspace(0.0, 1.0, max(2, n_bins) + 1)
    ece = 0.0
    n = float(len(labels_0based))
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        if i == 0:
            mask = (conf >= lo) & (conf <= hi)
        else:
            mask = (conf > lo) & (conf <= hi)
        count = int(np.sum(mask))
        if count == 0:
            continue
        acc = float(np.mean(correct[mask]))
        mean_conf = float(np.mean(conf[mask]))
        ece += (count / n) * abs(acc - mean_conf)
    return float(ece)


class TemperatureScaler:
    """Fits positive scalar temperature and optional per-class logit offsets via grid + golden search."""

    def __init__(
        self,
        *,
        min_temp: float = 0.25,
        max_temp: float = 4.5,
        l2_bias_penalty: float = 1e-3,
    ) -> None:
        self.min_temp = max(0.05, min_temp)
        self.max_temp = max(self.min_temp + 0.1, max_temp)
        self.l2_bias_penalty = max(0.0, l2_bias_penalty)
        self.temperature: float = 1.0
        self.biases: np.ndarray | None = None

    def fit(
        self,
        tier_probs: Sequence[Sequence[float]] | np.ndarray,
        true_tiers_1based: Sequence[int] | np.ndarray,
        *,
        fit_biases: bool = True,
    ) -> TemperatureScalingResult:
        """Optimize scalar temperature T > 0 (and small per-tier offsets) by NLL minimization."""
        probs = _safe_clip_probs(np.asarray(tier_probs, dtype=np.float64))
        labels = np.asarray(true_tiers_1based, dtype=np.int64) - 1
        n, num_classes = probs.shape
        if n == 0:
            self.temperature = 1.0
            self.biases = np.zeros(num_classes, dtype=np.float64)
            return TemperatureScalingResult(
                temperature=1.0,
                class_biases=tuple(0.0 for _ in range(num_classes)),
                nll_before=0.0,
                nll_after=0.0,
                brier_before=0.0,
                brier_after=0.0,
                ece_before=0.0,
                ece_after=0.0,
                sample_count=0,
            )

        logits = _probs_to_logits(probs)
        nll_before = compute_multiclass_nll(probs, labels)
        brier_before = compute_multiclass_brier(probs, labels)
        ece_before = compute_top1_ece(probs, labels)

        best_t = self._golden_section_temperature(logits, labels)
        biases = np.zeros(num_classes, dtype=np.float64)
        if fit_biases and n >= num_classes * 3:
            biases = self._coordinate_bias_refine(logits / best_t, labels, steps=24)

        scaled = _softmax((logits / best_t) + biases[None, :])
        self.temperature = float(best_t)
        self.biases = biases

        return TemperatureScalingResult(
            temperature=round(float(best_t), 6),
            class_biases=tuple(round(float(b), 6) for b in biases),
            nll_before=round(nll_before, 6),
            nll_after=round(compute_multiclass_nll(scaled, labels), 6),
            brier_before=round(brier_before, 6),
            brier_after=round(compute_multiclass_brier(scaled, labels), 6),
            ece_before=round(ece_before, 6),
            ece_after=round(compute_top1_ece(scaled, labels), 6),
            sample_count=int(n),
        )

    def _golden_section_temperature(self, logits: np.ndarray, labels: np.ndarray) -> float:
        def loss_at(temp: float) -> float:
            p = _softmax(logits / temp)
            return compute_multiclass_nll(p, labels)

        # Coarse sweep avoids flat plateaus before golden-section refinement
        grid = np.linspace(self.min_temp, self.max_temp, 29)
        losses = [loss_at(float(t)) for t in grid]
        best_idx = int(np.argmin(losses))
        lo = float(grid[max(0, best_idx - 1)])
        hi = float(grid[min(len(grid) - 1, best_idx + 1)])
        if hi <= lo:
            return float(grid[best_idx])

        phi = (math.sqrt(5.0) - 1.0) / 2.0
        c = hi - phi * (hi - lo)
        d = lo + phi * (hi - lo)
        fc = loss_at(c)
        fd = loss_at(d)
        for _ in range(30):
            if abs(hi - lo) < 1e-4:
                break
            if fc < fd:
                hi = d
                d = c
                fd = fc
                c = hi - phi * (hi - lo)
                fc = loss_at(c)
            else:
                lo = c
                c = d
                fc = fd
                d = lo + phi * (hi - lo)
                fd = loss_at(d)
        return (lo + hi) / 2.0

    def _coordinate_bias_refine(
        self,
        scaled_logits: np.ndarray,
        labels: np.ndarray,
        *,
        steps: int = 24,
    ) -> np.ndarray:
        n, k = scaled_logits.shape
        biases = np.zeros(k, dtype=np.float64)
        lr = 0.08
        one_hot = np.zeros((n, k), dtype=np.float64)
        idx = np.clip(labels, 0, k - 1)
        one_hot[np.arange(n), idx] = 1.0
        for _ in range(steps):
            p = _softmax(scaled_logits + biases[None, :])
            grad = np.mean(p - one_hot, axis=0) + self.l2_bias_penalty * biases
            biases = biases - lr * grad
            biases = biases - np.mean(biases)
        return biases

    def transform(self, tier_probs: Sequence[Sequence[float]] | np.ndarray) -> np.ndarray:
        """Apply fitted scalar temperature and class offsets to raw class probability matrix."""
        probs = _safe_clip_probs(np.asarray(tier_probs, dtype=np.float64))
        logits = _probs_to_logits(probs)
        bias = self.biases if self.biases is not None else np.zeros(probs.shape[1], dtype=np.float64)
        return _softmax((logits / max(1e-4, self.temperature)) + bias[None, :])
