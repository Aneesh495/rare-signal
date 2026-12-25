"""Reliability curve computation and Murphy Brier decomposition (reliability, resolution, uncertainty)."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class ReliabilityBin:
    """Single bin of an empirical reliability diagram."""

    bin_index: int
    lower: float
    upper: float
    count: int
    mean_predicted: float
    empirical_rate: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class BrierDecomposition:
    """Murphy decomposition: Brier = Reliability - Resolution + Uncertainty."""

    brier_score: float
    reliability: float
    resolution: float
    uncertainty: float
    ece: float
    bins: tuple[ReliabilityBin, ...]

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["bins"] = [b.to_dict() for b in self.bins]
        return d


def compute_brier_decomposition(
    probs: np.ndarray,
    labels: np.ndarray,
    *,
    n_bins: int = 10,
) -> BrierDecomposition:
    """Compute binned reliability diagram and Murphy Brier decomposition."""
    probs, labels = np.asarray(probs), np.asarray(labels)
    if (isinstance(n_bins, (bool, np.bool_)) or not isinstance(n_bins, (int, np.integer))
            or n_bins < 1):
        raise ValueError("n_bins must be a positive integer")
    if (probs.ndim != 1 or labels.ndim != 1 or probs.shape != labels.shape
            or probs.dtype.kind not in "biuf" or labels.dtype.kind not in "biuf"
            or not np.isfinite(probs).all() or np.any((probs < 0) | (probs > 1))
            or not np.isin(labels, [0, 1]).all()):
        raise ValueError("expected matching finite probabilities in [0,1] and binary labels")
    probs, labels = probs.astype(np.float64), labels.astype(np.float64)
    n = len(probs)
    if n == 0:
        return BrierDecomposition(0.0, 0.0, 0.0, 0.0, 0.0, ())

    base_rate = float(np.mean(labels))
    uncertainty = base_rate * (1.0 - base_rate)
    brier = float(np.mean((probs - labels) ** 2))

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bins: list[ReliabilityBin] = []
    rel = 0.0
    res = 0.0
    ece = 0.0

    for idx in range(n_bins):
        lo, hi = float(edges[idx]), float(edges[idx + 1])
        if idx == n_bins - 1:
            mask = (probs >= lo) & (probs <= hi)
        else:
            mask = (probs >= lo) & (probs < hi)
        cnt = int(np.sum(mask))
        if cnt == 0:
            bins.append(ReliabilityBin(idx, round(lo, 2), round(hi, 2), 0, 0.0, 0.0))
            continue
        p_mean = float(np.mean(probs[mask]))
        y_mean = float(np.mean(labels[mask]))
        w = cnt / n
        rel += w * (p_mean - y_mean) ** 2
        res += w * (y_mean - base_rate) ** 2
        ece += w * abs(p_mean - y_mean)
        bins.append(
            ReliabilityBin(
                bin_index=idx,
                lower=round(lo, 2),
                upper=round(hi, 2),
                count=cnt,
                mean_predicted=round(p_mean, 4),
                empirical_rate=round(y_mean, 4),
            )
        )

    return BrierDecomposition(
        brier_score=round(brier, 6),
        reliability=round(rel, 6),
        resolution=round(res, 6),
        uncertainty=round(uncertainty, 6),
        ece=round(ece, 6),
        bins=tuple(bins),
    )
