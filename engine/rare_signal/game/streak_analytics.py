"""Research game streak analytics, category mastery profiles, and pacing telemetry."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity


@dataclass(frozen=True)
class PromptAttemptLog:
    """Single historical research game attempt entry."""

    prompt_id: str
    category: str
    accepted: bool
    tier: int
    points: int
    elapsed_seconds: float
    is_top_editorial: bool


@dataclass(frozen=True)
class PlayerMasteryProfile:
    """Summarized streaks, category strengths, and speed-accuracy balance for a local player."""

    total_attempts: int
    acceptance_rate: float
    longest_valid_streak: int
    longest_top_tier_streak: int
    mean_elapsed_seconds: float
    strongest_category: str
    weakest_category: str
    category_mean_points: dict[str, float]


def analyze_player_mastery(attempts: Sequence[PromptAttemptLog]) -> PlayerMasteryProfile:
    """Aggregate research game streaks, latency habits, and per-domain strengths."""
    if not attempts:
        return PlayerMasteryProfile(0, 0.0, 0, 0, 0.0, "n/a", "n/a", {})

    cur_valid = 0
    best_valid = 0
    cur_top = 0
    best_top = 0
    valid_cnt = 0
    elapsed_sum = 0.0
    by_cat: dict[str, list[int]] = {}

    for att in attempts:
        elapsed_sum += max(0.0, att.elapsed_seconds)
        by_cat.setdefault(att.category, []).append(att.points)
        if att.accepted:
            valid_cnt += 1
            cur_valid += 1
            best_valid = max(best_valid, cur_valid)
        else:
            cur_valid = 0
        if att.accepted and att.is_top_editorial:
            cur_top += 1
            best_top = max(best_top, cur_top)
        else:
            cur_top = 0

    cat_means = {
        cat: round(sum(vals) / len(vals), 2)
        for cat, vals in by_cat.items()
        if vals
    }
    strongest = max(cat_means, key=lambda c: (cat_means[c], c))
    weakest = min(cat_means, key=lambda c: (cat_means[c], c))

    n = len(attempts)
    return PlayerMasteryProfile(
        total_attempts=n,
        acceptance_rate=round(valid_cnt / n, 4),
        longest_valid_streak=best_valid,
        longest_top_tier_streak=best_top,
        mean_elapsed_seconds=round(elapsed_sum / n, 3),
        strongest_category=strongest,
        weakest_category=weakest,
        category_mean_points=cat_means,
    )
