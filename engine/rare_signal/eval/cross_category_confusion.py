"""Category-stratified calibration residuals and editorial-vs-popularity divergence audit."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class CategoryResidualEntry:
    """Signed tier residual and rank alignment statistics for one trivia category."""

    category: str
    sample_count: int
    mean_predicted_tier: float
    mean_observed_tier: float
    signed_tier_bias: float
    tier_rmse: float
    top_editorial_rate: float
    popularity_mismatch_rate: float


@dataclass(frozen=True)
class CrossCategoryConfusionReport:
    """Cross-domain summary isolating categories with systematic editorial or tier bias."""

    total_samples: int
    overall_tier_rmse: float
    most_overestimated_category: str | None
    most_underestimated_category: str | None
    entries: tuple[CategoryResidualEntry, ...]


@dataclass(frozen=True)
class CategoryEvalSample:
    """Minimal observed vs predicted tuple consumed by cross-category residual audits."""

    category: str
    predicted_expected_tier: float
    observed_tier: int
    predicted_is_top_editorial: bool
    observed_is_top_editorial: bool
    popularity_agreed_with_editorial: bool


def compute_cross_category_residuals(
    samples: Sequence[CategoryEvalSample],
) -> CrossCategoryConfusionReport:
    """Compute signed tier residuals, RMSE, and popularity mismatch rate per category."""
    if not samples:
        return CrossCategoryConfusionReport(
            total_samples=0,
            overall_tier_rmse=0.0,
            most_overestimated_category=None,
            most_underestimated_category=None,
            entries=(),
        )

    grouped: dict[str, list[CategoryEvalSample]] = {}
    sq_err_total = 0.0
    for s in samples:
        grouped.setdefault(s.category or "Uncategorized", []).append(s)
        diff = float(s.predicted_expected_tier) - float(s.observed_tier)
        sq_err_total += diff * diff

    entries: list[CategoryResidualEntry] = []
    for cat in sorted(grouped.keys()):
        bucket = grouped[cat]
        n = float(len(bucket))
        mean_pred = sum(x.predicted_expected_tier for x in bucket) / n
        mean_obs = sum(float(x.observed_tier) for x in bucket) / n
        rmse = math.sqrt(
            sum((x.predicted_expected_tier - float(x.observed_tier)) ** 2 for x in bucket) / n
        )
        top_rate = sum(1 for x in bucket if x.observed_is_top_editorial) / n
        mismatch_rate = sum(1 for x in bucket if not x.popularity_agreed_with_editorial) / n
        entries.append(
            CategoryResidualEntry(
                category=cat,
                sample_count=len(bucket),
                mean_predicted_tier=round(mean_pred, 6),
                mean_observed_tier=round(mean_obs, 6),
                signed_tier_bias=round(mean_pred - mean_obs, 6),
                tier_rmse=round(rmse, 6),
                top_editorial_rate=round(top_rate, 6),
                popularity_mismatch_rate=round(mismatch_rate, 6),
            )
        )

    over = max(entries, key=lambda e: (e.signed_tier_bias, e.category)).category
    under = min(entries, key=lambda e: (e.signed_tier_bias, e.category)).category
    overall_rmse = math.sqrt(sq_err_total / float(len(samples)))
    ordered = tuple(sorted(entries, key=lambda e: (-e.tier_rmse, e.category)))

    return CrossCategoryConfusionReport(
        total_samples=len(samples),
        overall_tier_rmse=round(overall_rmse, 6),
        most_overestimated_category=over,
        most_underestimated_category=under,
        entries=ordered,
    )
