"""Cohort prior-shift simulator modeling rarity across distinct trivia player cohorts."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class CohortProfile:
    """Characterizes familiarity baseline and skew of a stated player cohort."""

    cohort_id: str
    label: str
    familiarity_shift: float
    rarity_slope: float


COHORT_PROFILES: dict[str, CohortProfile] = {
    "novice_public": CohortProfile(
        cohort_id="novice_public",
        label="General Public / Casual Players",
        familiarity_shift=-0.10,
        rarity_slope=0.90,
    ),
    "general_trivia_2026": CohortProfile(
        cohort_id="general_trivia_2026",
        label="Daily Trivia Cohort (Baseline)",
        familiarity_shift=0.00,
        rarity_slope=1.00,
    ),
    "olympiad_experts": CohortProfile(
        cohort_id="olympiad_experts",
        label="Competitive Quiz / Olympiad Cohort",
        familiarity_shift=0.14,
        rarity_slope=1.22,
    ),
}


def adjust_tier_distribution_for_cohort(
    p_tier_given_accepted: tuple[float, ...],
    contextual_familiarity: float,
    cohort_id: str,
) -> tuple[float, ...]:
    """Tilt ordinal tier probabilities under a stated cohort familiarity shift."""
    prof = COHORT_PROFILES.get(cohort_id, COHORT_PROFILES["general_trivia_2026"])
    if prof.familiarity_shift == 0.0 and prof.rarity_slope == 1.0:
        return p_tier_given_accepted

    # Expert cohorts know mid-tier facts much better, shifting density down for medium-familiarity items
    shift = -prof.familiarity_shift * (1.2 - contextual_familiarity) * 2.5
    tier_indices = np.array([-2.0, -1.0, 0.0, 1.0, 2.0], dtype=np.float64)
    probs = np.array(p_tier_given_accepted, dtype=np.float64)
    tilted = probs * np.exp(shift * tier_indices * prof.rarity_slope * 0.35)
    s = float(np.sum(tilted))
    if s <= 0:
        return p_tier_given_accepted
    tilted /= s
    return tuple(round(float(x), 4) for x in tilted)
