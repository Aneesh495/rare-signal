"""Stratified finite-sample diagnostics for conformal tier prediction bands."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from rare_signal.probabilistic.mondrian_conformal import ConformalTierSet


@dataclass(frozen=True)
class ConformalSliceSummary:
    """Empirical coverage and sharpness metrics for one evaluation slice."""

    slice_name: str
    slice_value: str
    count: int
    empirical_coverage: float
    target_coverage: float
    coverage_gap: float
    mean_set_size: float
    singleton_rate: float
    empty_rate: float
    mean_cumulative_mass: float


@dataclass(frozen=True)
class ConformalBandDiagnosticReport:
    """Overall and stratified finite-sample conformal band quality summary."""

    total_samples: int
    nominal_alpha: float
    overall_coverage: float
    mean_set_size: float
    singleton_fraction: float
    worst_slice_deficit: float
    tier_conditional_coverage: dict[int, float]
    category_slices: tuple[ConformalSliceSummary, ...]
    band_slices: tuple[ConformalSliceSummary, ...]


def evaluate_conformal_slices(
    prediction_sets: Sequence[ConformalTierSet],
    true_tiers: Sequence[int],
    *,
    popularity_bands: Sequence[str] | None = None,
    alpha: float = 0.10,
) -> ConformalBandDiagnosticReport:
    """Audit empirical marginal, tier-conditional, and category-conditional conformal coverage."""
    n = min(len(prediction_sets), len(true_tiers))
    target_cov = 1.0 - max(0.0, min(1.0, alpha))
    if n == 0:
        return ConformalBandDiagnosticReport(
            total_samples=0,
            nominal_alpha=alpha,
            overall_coverage=0.0,
            mean_set_size=0.0,
            singleton_fraction=0.0,
            worst_slice_deficit=0.0,
            tier_conditional_coverage={},
            category_slices=(),
            band_slices=(),
        )

    covered = np.zeros(n, dtype=np.float64)
    sizes = np.zeros(n, dtype=np.float64)
    singletons = np.zeros(n, dtype=np.float64)
    empties = np.zeros(n, dtype=np.float64)
    masses = np.zeros(n, dtype=np.float64)
    categories: list[str] = []
    bands: list[str] = []
    tiers_arr = np.zeros(n, dtype=np.int64)

    for idx in range(n):
        pset = prediction_sets[idx]
        t = int(true_tiers[idx])
        tiers_arr[idx] = t
        allowed = pset.allowed_tiers
        covered[idx] = 1.0 if t in allowed else 0.0
        sizes[idx] = float(len(allowed))
        singletons[idx] = 1.0 if len(allowed) == 1 else 0.0
        empties[idx] = 1.0 if len(allowed) == 0 else 0.0
        masses[idx] = float(pset.cumulative_mass)
        categories.append(pset.category or "unknown")
        if popularity_bands is not None and idx < len(popularity_bands):
            bands.append(popularity_bands[idx] or "unknown")
        else:
            bands.append(_popularity_band_from_tier(t))

    tier_cov: dict[int, float] = {}
    for tier_val in (1, 2, 3, 4, 5):
        mask = tiers_arr == tier_val
        if int(np.sum(mask)) > 0:
            tier_cov[tier_val] = round(float(np.mean(covered[mask])), 6)

    cat_summaries = _summarize_group(
        slice_name="category",
        labels=categories,
        covered=covered,
        sizes=sizes,
        singletons=singletons,
        empties=empties,
        masses=masses,
        target_cov=target_cov,
    )
    band_summaries = _summarize_group(
        slice_name="popularity_band",
        labels=bands,
        covered=covered,
        sizes=sizes,
        singletons=singletons,
        empties=empties,
        masses=masses,
        target_cov=target_cov,
    )

    worst_deficit = 0.0
    for sl in list(cat_summaries) + list(band_summaries):
        if sl.count >= 5:
            worst_deficit = max(worst_deficit, target_cov - sl.empirical_coverage)

    return ConformalBandDiagnosticReport(
        total_samples=n,
        nominal_alpha=round(alpha, 4),
        overall_coverage=round(float(np.mean(covered)), 6),
        mean_set_size=round(float(np.mean(sizes)), 6),
        singleton_fraction=round(float(np.mean(singletons)), 6),
        worst_slice_deficit=round(float(worst_deficit), 6),
        tier_conditional_coverage=tier_cov,
        category_slices=cat_summaries,
        band_slices=band_summaries,
    )


def _popularity_band_from_tier(tier: int) -> str:
    if tier <= 2:
        return "surface_common"
    if tier == 3:
        return "mid_depth"
    return "deep_obscure"


def _summarize_group(
    *,
    slice_name: str,
    labels: Sequence[str],
    covered: np.ndarray,
    sizes: np.ndarray,
    singletons: np.ndarray,
    empties: np.ndarray,
    masses: np.ndarray,
    target_cov: float,
) -> tuple[ConformalSliceSummary, ...]:
    by_label: dict[str, list[int]] = {}
    for idx, label in enumerate(labels):
        by_label.setdefault(label, []).append(idx)

    summaries: list[ConformalSliceSummary] = []
    for label in sorted(by_label.keys()):
        indices = np.asarray(by_label[label], dtype=np.int64)
        emp_cov = float(np.mean(covered[indices]))
        summaries.append(
            ConformalSliceSummary(
                slice_name=slice_name,
                slice_value=label,
                count=int(len(indices)),
                empirical_coverage=round(emp_cov, 6),
                target_coverage=round(target_cov, 6),
                coverage_gap=round(emp_cov - target_cov, 6),
                mean_set_size=round(float(np.mean(sizes[indices])), 6),
                singleton_rate=round(float(np.mean(singletons[indices])), 6),
                empty_rate=round(float(np.mean(empties[indices])), 6),
                mean_cumulative_mass=round(float(np.mean(masses[indices])), 6),
            )
        )
    return tuple(summaries)
