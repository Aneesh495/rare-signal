"""Conservative risk constraints and unknown/impossible-prompt abstention rules."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import CandidateProbabilityEstimate, QueryDSLSpec


@dataclass(frozen=True)
class RiskGateDecision:
    """Determines whether any candidate clears safety thresholds or if engine must abstain."""

    abstain_unknown: bool
    reason: str | None
    selected_candidate: CandidateProbabilityEstimate | None


def apply_risk_and_unknown_gate(
    spec: QueryDSLSpec,
    ranked_candidates: tuple[CandidateProbabilityEstimate, ...],
    *,
    min_p_accepted: float,
    contradictions: tuple[str, ...] = (),
) -> RiskGateDecision:
    """Abstain cleanly when constraints contradict or no candidate meets min_p_accepted."""
    if contradictions:
        return RiskGateDecision(
            abstain_unknown=True,
            reason=f"Contradictory prompt constraints: {'; '.join(contradictions)}",
            selected_candidate=None,
        )

    if not ranked_candidates:
        return RiskGateDecision(
            abstain_unknown=True,
            reason="No candidate entities retrieved within time/corpus scope",
            selected_candidate=None,
        )

    # Check if any candidate passed deterministic eligibility or clears calibrated acceptance bar
    feasible = [
        c
        for c in ranked_candidates
        if c.p_accepted >= min_p_accepted and len(c.evidence_against) == 0
    ]
    if not feasible:
        # Fallback check for partial matches clearing min_p_accepted
        soft_feasible = [c for c in ranked_candidates if c.p_accepted >= min_p_accepted]
        if not soft_feasible:
            top_p = ranked_candidates[0].p_accepted
            return RiskGateDecision(
                abstain_unknown=True,
                reason=(
                    f"Best candidate p_accepted={top_p:.3f} falls below conservative "
                    f"threshold min_p_accepted={min_p_accepted:.3f}"
                ),
                selected_candidate=None,
            )
        feasible = soft_feasible

    return RiskGateDecision(
        abstain_unknown=False,
        reason=None,
        selected_candidate=feasible[0],
    )
