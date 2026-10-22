"""Anytime time-budget allocation across the 25s Krillion prompt clock.

Partitions retrieval, normalization, and probabilistic scoring latency across the
stages of a live round while leaving a guaranteed commit safety margin before deadline.
"""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.config import ResourceBudget


@dataclass(frozen=True)
class StageBudgetPlan:
    """Allocated millisecond budgets per pipeline phase for one prompt."""

    prompt_id: str
    total_budget_ms: float
    dsl_parse_ms: float
    retrieval_ms: float
    eligibility_ms: float
    scoring_ms: float
    commit_reserve_ms: float
    degraded_mode: bool


class TimedRiskBudgetAllocator:
    """Computes adaptive millisecond compute budgets under wall-clock pressure."""

    def __init__(
        self,
        *,
        hard_deadline_s: float = ResourceBudget().round_timer_seconds,
        commit_reserve_ms: float = 1200.0,
    ) -> None:
        self.hard_deadline_ms = hard_deadline_s * 1000.0
        self.commit_reserve_ms = commit_reserve_ms

    def allocate_prompt_budget(
        self,
        prompt_id: str,
        *,
        elapsed_in_prompt_ms: float,
        estimated_pool_size: int,
        is_ambiguous: bool = False,
    ) -> StageBudgetPlan:
        """Allocate remaining compute budget across DSL, retrieval, eligibility, and scoring."""
        remaining_ms = max(0.0, self.hard_deadline_ms - elapsed_in_prompt_ms - self.commit_reserve_ms)
        if remaining_ms <= 60.0:
            # Ultra-tight fallback: bounded cache + deterministic gate only
            return StageBudgetPlan(
                prompt_id=prompt_id,
                total_budget_ms=round(remaining_ms, 2),
                dsl_parse_ms=10.0,
                retrieval_ms=20.0,
                eligibility_ms=15.0,
                scoring_ms=15.0,
                commit_reserve_ms=self.commit_reserve_ms,
                degraded_mode=True,
            )

        # Ambiguous prompts or large candidate pools bias budget toward retrieval + disambiguation
        parse_share = 0.14 if is_ambiguous else 0.08
        ret_share = 0.44 if estimated_pool_size > 150 else 0.34
        elig_share = 0.24
        score_share = max(0.10, 1.0 - parse_share - ret_share - elig_share)

        capped_compute = min(remaining_ms, 650.0)
        return StageBudgetPlan(
            prompt_id=prompt_id,
            total_budget_ms=round(capped_compute, 2),
            dsl_parse_ms=round(capped_compute * parse_share, 2),
            retrieval_ms=round(capped_compute * ret_share, 2),
            eligibility_ms=round(capped_compute * elig_share, 2),
            scoring_ms=round(capped_compute * score_share, 2),
            commit_reserve_ms=self.commit_reserve_ms,
            degraded_mode=False,
        )
