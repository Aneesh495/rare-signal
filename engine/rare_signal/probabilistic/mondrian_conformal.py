"""Category-conditioned Mondrian split conformal prediction sets for ordinal rarity tiers.

Uses exact finite-sample ranks per category under exchangeability. Sparse or
unknown categories return the full bounded tier set instead of borrowing an
unverified category-conditional guarantee.
"""

from __future__ import annotations

import math
from fractions import Fraction
from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class ConformalTierSet:
    """Distribution-free prediction set over tiers 1..5 for a single candidate."""

    canonical_id: str
    category: str
    allowed_tiers: tuple[int, ...]
    cumulative_mass: float
    quantile_threshold: float
    marginal_alpha: float


@dataclass(frozen=True)
class CategoryConformalCalibration:
    """Calibrated nonconformity quantile and empirical finite-sample coverage for a category."""

    category: str
    calibration_count: int
    score_quantile: float
    empirical_coverage: float
    mean_set_size: float
    calibration_mode: str = "category-rank"


class MondrianConformalTierPredictor:
    """Mondrian split-conformal predictor partitioned by prompt category."""

    def __init__(self, *, alpha: float = 0.10, min_category_samples: int = 12) -> None:
        if not math.isfinite(alpha) or not 0 < alpha < 1:
            raise ValueError("alpha must be finite and in (0,1)")
        if isinstance(min_category_samples, bool) or not isinstance(min_category_samples, int) or min_category_samples < 1:
            raise ValueError("min_category_samples must be a positive integer")
        self.alpha = alpha
        self.min_category_samples = min_category_samples
        self.global_quantile: float = 1.0
        self.category_quantiles: dict[str, float] = {}
        self.category_stats: dict[str, CategoryConformalCalibration] = {}

    @staticmethod
    def _nonconformity_scores(tier_probs: np.ndarray, true_tiers_1based: np.ndarray) -> np.ndarray:
        """Compute Adaptive Prediction Sets (APS-style) nonconformity score 1 - P(true_tier)."""
        scores = np.empty(len(true_tiers_1based), dtype=np.float64)
        for i, t in enumerate(true_tiers_1based):
            idx = max(0, min(tier_probs.shape[1] - 1, int(t) - 1))
            scores[i] = 1.0 - float(tier_probs[i, idx])
        return scores

    @staticmethod
    def _finite_sample_quantile(scores: np.ndarray, alpha: float) -> float:
        values = np.asarray(scores, dtype=np.float64)
        if values.ndim != 1 or not np.isfinite(values).all() or np.any((values < 0) | (values > 1)):
            raise ValueError("nonconformity scores must be finite in [0,1]")
        if not math.isfinite(alpha) or not 0 < alpha < 1:
            raise ValueError("alpha must be finite and in (0,1)")
        n = len(values)
        rank = math.ceil((n + 1) * (1 - Fraction(str(alpha))))
        return 1.0 if rank > n else float(np.partition(values, rank - 1)[rank - 1])

    def fit(
        self,
        cal_probs: np.ndarray,
        cal_tiers_1based: np.ndarray,
        cal_categories: Sequence[str],
    ) -> dict[str, CategoryConformalCalibration]:
        """Calibrate nonconformity cutoffs globally and per category on held-out split."""
        if len(cal_tiers_1based) == 0:
            self.global_quantile = 1.0
            self.category_quantiles.clear()
            self.category_stats.clear()
            return {}

        all_scores = self._nonconformity_scores(cal_probs, cal_tiers_1based)
        self.global_quantile = self._finite_sample_quantile(all_scores, self.alpha)

        by_cat: dict[str, list[int]] = {}
        for idx, cat in enumerate(cal_categories):
            by_cat.setdefault(cat, []).append(idx)

        self.category_quantiles.clear()
        self.category_stats.clear()
        for cat, indices in sorted(by_cat.items()):
            sub_scores = all_scores[indices]
            rank = math.ceil((len(indices) + 1) * (1 - Fraction(str(self.alpha))))
            if len(indices) < self.min_category_samples:
                q_cat, mode = 1.0, "full-set-scarce"
            elif rank > len(indices):
                q_cat, mode = 1.0, "full-set-rank-unsupported"
            else:
                q_cat, mode = self._finite_sample_quantile(sub_scores, self.alpha), "category-rank"
            self.category_quantiles[cat] = q_cat

            # Measure empirical in-sample calibration coverage & average set cardinality
            covered = 0
            set_sizes = 0
            for idx in indices:
                pset = self.predict_set(f"cal_{idx}", cat, cal_probs[idx])
                set_sizes += len(pset.allowed_tiers)
                if int(cal_tiers_1based[idx]) in pset.allowed_tiers:
                    covered += 1
            n_cat = len(indices)
            self.category_stats[cat] = CategoryConformalCalibration(
                category=cat,
                calibration_count=n_cat,
                score_quantile=round(q_cat, 6),
                empirical_coverage=round(covered / n_cat, 4),
                mean_set_size=round(set_sizes / n_cat, 3),
                calibration_mode=mode,
            )
        return dict(self.category_stats)

    def predict_set(
        self,
        canonical_id: str,
        category: str,
        tier_probs_1d: Sequence[float] | np.ndarray,
    ) -> ConformalTierSet:
        """Construct the minimal conformal tier subset satisfying nonconformity threshold."""
        q_thr = self.category_quantiles.get(category, 1.0)
        p = np.asarray(tier_probs_1d, dtype=np.float64)
        tiers = [t + 1 for t in range(len(p)) if (1.0 - float(p[t])) <= q_thr + 1e-9]
        if not tiers and len(p) > 0:
            # Guarantee non-empty set via ArgMax fallback
            tiers = [int(np.argmax(p)) + 1]
        mass = float(sum(float(p[t - 1]) for t in tiers))
        return ConformalTierSet(
            canonical_id=canonical_id,
            category=category,
            allowed_tiers=tuple(tiers),
            cumulative_mass=round(min(1.0, mass), 6),
            quantile_threshold=round(q_thr, 6),
            marginal_alpha=self.alpha,
        )
