"""Weibull survival latency model estimating P(submit before 25s | complexity, surface_len).

Models typing and recall hazard rates across the 25-second Krillion prompt window so
risk-aware policies can down-weight verbose or typo-prone deep-cut answers near timeout.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from rare_signal.config import ResourceBudget


@dataclass(frozen=True)
class SurvivalCompletionEstimate:
    """Estimated survival and timeout probabilities over remaining round clock."""

    canonical_id: str
    expected_completion_s: float
    p_complete_before_deadline: float
    typing_seconds_est: float
    recall_lag_seconds_est: float
    effective_risk_multiplier: float


class WeibullLatencySurvivalModel:
    """Parametric Weibull survival estimator over human typing + recall latency."""

    def __init__(
        self,
        *,
        hard_deadline_s: float = ResourceBudget().round_timer_seconds,
        chars_per_second: float = 5.5,
        shape_k: float = 1.65,
    ) -> None:
        self.hard_deadline_s = hard_deadline_s
        self.chars_per_second = chars_per_second
        self.shape_k = shape_k

    def predict_completion(
        self,
        canonical_id: str,
        display_name: str,
        *,
        contextual_familiarity: float,
        elapsed_so_far_s: float = 0.0,
        is_ambiguous_prompt: bool = False,
    ) -> SurvivalCompletionEstimate:
        """Compute conditional survival probability P(T <= deadline | T > elapsed)."""
        char_count = max(3, len(display_name.strip()))
        typing_est = 1.1 + char_count / self.chars_per_second

        # Lower familiarity or ambiguous phrasing elevates mental search lag
        unfam = max(0.0, min(1.0, 1.0 - contextual_familiarity))
        recall_lag = 2.2 + 8.5 * (unfam**1.4) + (2.1 if is_ambiguous_prompt else 0.0)
        scale_lam = max(2.0, typing_est + recall_lag)

        remaining = max(0.05, self.hard_deadline_s - elapsed_so_far_s)
        # P(completion within remaining time under Weibull hazard scaled at scale_lam)
        exponent = -((remaining / scale_lam) ** self.shape_k)
        p_within = 1.0 - math.exp(exponent)
        expected_total = scale_lam * math.gamma(1.0 + 1.0 / self.shape_k)
        return SurvivalCompletionEstimate(
            canonical_id=canonical_id,
            expected_completion_s=round(expected_total, 3),
            p_complete_before_deadline=round(max(0.0, min(1.0, p_within)), 5),
            typing_seconds_est=round(typing_est, 3),
            recall_lag_seconds_est=round(recall_lag, 3),
            effective_risk_multiplier=round(max(0.05, p_within), 5),
        )
