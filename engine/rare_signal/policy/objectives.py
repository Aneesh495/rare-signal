"""Separate decision objective evaluators: top_tier, expected_points, cohort_rarity."""

from __future__ import annotations

import math

import numpy as np

from rare_signal.config import ScoringRules
from rare_signal.models_types import ObjectiveMode


def compute_expected_points(
    p_accepted: float,
    p_tier_given_accepted: tuple[float, ...],
    rules: ScoringRules,
) -> float:
    """Compute exact expected points E[S] = P(accepted) * sum_k P(tier=k | accepted) * pts_k."""
    cond_pts = sum(p * pts for p, pts in zip(p_tier_given_accepted, rules.tier_points))
    return round(p_accepted * cond_pts, 4)


def compute_cvar_points(
    p_accepted: float,
    p_tier_given_accepted: tuple[float, ...],
    rules: ScoringRules,
    *,
    alpha: float = 0.25,
) -> float:
    """Compute Conditional Value-at-Risk (average of worst alpha fraction of outcome distribution)."""
    outcomes: list[tuple[float, float]] = [(0.0, max(0.0, 1.0 - p_accepted))]
    for p_t, pts in zip(p_tier_given_accepted, rules.tier_points):
        outcomes.append((float(pts), max(0.0, p_accepted * p_t)))
    outcomes.sort(key=lambda x: x[0])

    rem = alpha
    weighted_sum = 0.0
    for val, prob in outcomes:
        take = min(rem, prob)
        weighted_sum += val * take
        rem -= take
        if rem <= 1e-9:
            break
    return round(weighted_sum / max(1e-9, alpha), 4)


def compute_points_std(
    p_accepted: float,
    p_tier_given_accepted: tuple[float, ...],
    rules: ScoringRules,
) -> float:
    """Standard deviation of the random score outcome."""
    exp_pts = compute_expected_points(p_accepted, p_tier_given_accepted, rules)
    second_moment = p_accepted * sum(
        p * (pts**2) for p, pts in zip(p_tier_given_accepted, rules.tier_points)
    )
    var = max(0.0, second_moment - exp_pts**2)
    return round(math.sqrt(var), 4)


def compute_cohort_rarity_score(
    p_accepted: float,
    contextual_familiarity: float,
    cohort_name: str,
) -> float:
    """Estimate valid cohort rarity (1 - adjusted familiarity) distinct from editorial taste."""
    # Cohort calibration shift: specialist trivia cohorts know slightly more mid-tier items
    cohort_shift = 0.08 if "expert" in cohort_name.lower() else 0.0
    adj_fam = min(0.99, max(0.01, contextual_familiarity + cohort_shift))
    return round(p_accepted * (1.0 - adj_fam), 4)


def evaluate_policy_utility(
    *,
    objective: ObjectiveMode,
    p_accepted: float,
    p_tier_given_accepted: tuple[float, ...],
    p_top_given_accepted: float,
    contextual_familiarity: float,
    cohort_name: str,
    risk_aversion: float,
    rules: ScoringRules,
) -> tuple[float, float, float, float]:
    """Return (utility, expected_points, cvar_points, cohort_rarity_score)."""
    exp_pts = compute_expected_points(p_accepted, p_tier_given_accepted, rules)
    cvar = compute_cvar_points(p_accepted, p_tier_given_accepted, rules)
    std_pts = compute_points_std(p_accepted, p_tier_given_accepted, rules)
    cohort_rar = compute_cohort_rarity_score(p_accepted, contextual_familiarity, cohort_name)

    if objective == ObjectiveMode.TOP_TIER:
        raw_util = p_accepted * p_top_given_accepted * 100.0
        utility = raw_util - risk_aversion * (1.0 - p_accepted) * 40.0
    elif objective == ObjectiveMode.COHORT_RARITY:
        raw_util = cohort_rar * 100.0
        utility = raw_util - risk_aversion * (1.0 - p_accepted) * 35.0
    else:
        utility = exp_pts - risk_aversion * (0.4 * std_pts + 0.6 * max(0.0, exp_pts - cvar))

    return round(float(utility), 4), exp_pts, cvar, cohort_rar
