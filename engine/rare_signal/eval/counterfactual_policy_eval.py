"""Doubly-Robust (DR) Inverse Propensity Weighted counterfactual policy evaluator.

Combines direct outcome regression predictions r_hat(x, a) with propensity-corrected
residuals on logged actions to evaluate candidate ranker policies with reduced variance.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class LoggedActionSample:
    """Historical logged decision tuple for off-policy evaluation."""

    prompt_id: str
    chosen_action_id: str
    logging_propensity: float
    realized_reward: float
    target_action_id: str
    direct_reward_logged: float
    direct_reward_target: float


@dataclass(frozen=True)
class CounterfactualEvalSummary:
    """IPS, Self-Normalized IPS (SNIPS), and Doubly-Robust policy value estimates."""

    n_samples: int
    ips_value: float
    snips_value: float
    dr_value: float
    dr_std_error: float
    dr_ci_lower: float
    dr_ci_upper: float
    effective_sample_size: float


def evaluate_doubly_robust(
    samples: Sequence[LoggedActionSample],
    *,
    propensity_clip: float = 0.05,
) -> CounterfactualEvalSummary:
    """Evaluate target policy expected reward from biased logged trivia rounds."""
    n = len(samples)
    if n == 0:
        return CounterfactualEvalSummary(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    ips_terms: list[float] = []
    weights: list[float] = []
    dr_terms: list[float] = []

    for s in samples:
        prop = max(propensity_clip, min(1.0, float(s.logging_propensity)))
        match = 1.0 if s.chosen_action_id == s.target_action_id else 0.0
        w = match / prop
        weights.append(w)
        ips_terms.append(w * s.realized_reward)
        dr_terms.append(
            s.direct_reward_target + w * (s.realized_reward - s.direct_reward_logged)
        )

    ips = sum(ips_terms) / n
    sum_w = sum(weights)
    snips = (sum(ips_terms) / sum_w) if sum_w > 1e-9 else 0.0
    dr = sum(dr_terms) / n
    var_dr = sum((v - dr) ** 2 for v in dr_terms) / max(1, n - 1) if n > 1 else 0.0
    se = math.sqrt(max(0.0, var_dr) / n)
    sum_w2 = sum(w * w for w in weights)
    ess = (sum_w * sum_w / sum_w2) if sum_w2 > 1e-9 else 0.0

    return CounterfactualEvalSummary(
        n_samples=n,
        ips_value=round(ips, 4),
        snips_value=round(snips, 4),
        dr_value=round(dr, 4),
        dr_std_error=round(se, 4),
        dr_ci_lower=round(dr - 1.96 * se, 4),
        dr_ci_upper=round(dr + 1.96 * se, 4),
        effective_sample_size=round(ess, 2),
    )
