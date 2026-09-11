"""Deterministic temporal and historical-era eligibility checks."""

from __future__ import annotations

from rare_signal.models_types import CanonicalEntity, EpistemicStatus, EvidenceItem


def evaluate_timeframe(
    entity: CanonicalEntity,
    timeframe_start: int | None,
    timeframe_end: int | None,
) -> tuple[bool, EvidenceItem]:
    """Check whether entity attestation/discovery year overlaps requested timeframe."""
    if timeframe_start is None and timeframe_end is None:
        return True, EvidenceItem(
            rule_id="time:unconstrained",
            direction="for",
            summary="No temporal restriction specified",
            source_ref=entity.source_ref,
            weight=0.2,
            epistemic_status=EpistemicStatus.EXACT_PROOF,
        )

    yr = entity.first_attested_year
    if yr is None:
        return False, EvidenceItem(
            rule_id="time:unknown_year",
            direction="against",
            summary=f"Entity '{entity.display_name}' has no attested year for timeframe [{timeframe_start}, {timeframe_end}]",
            source_ref=entity.source_ref,
            weight=-0.5,
            epistemic_status=EpistemicStatus.UNKNOWN,
        )

    passed = True
    if timeframe_start is not None and yr < timeframe_start:
        passed = False
    if timeframe_end is not None and yr > timeframe_end:
        passed = False

    ev = EvidenceItem(
        rule_id="time:interval",
        direction="for" if passed else "against",
        summary=f"Entity attested year {yr} within [{timeframe_start}, {timeframe_end}]: {passed}",
        source_ref=entity.source_ref,
        weight=0.9 if passed else -1.1,
        epistemic_status=EpistemicStatus.EXACT_PROOF,
    )
    return passed, ev
