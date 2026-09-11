"""Deterministic gate validating candidates suggested by external or generative proposers."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.eligibility.evaluator import EligibilityEvaluator, EligibilityVerdict
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class ProposerCandidate:
    """Candidate hypothesis emitted by an optional generative proposer."""

    proposed_surface: str
    proposer_name: str
    proposer_score: float


@dataclass(frozen=True)
class GatedProposerResult:
    """Outcome of passing a proposer candidate through deterministic validation."""

    proposed_surface: str
    accepted_by_gate: bool
    canonical_entity: CanonicalEntity | None
    verdict: EligibilityVerdict | None
    rejection_reason: str | None


class ProposerEligibilityGate:
    """Ensures no generative proposer guess enters ranked answers without deterministic validation."""

    def __init__(
        self,
        entities_by_surface: dict[str, list[CanonicalEntity]],
        evaluator: EligibilityEvaluator | None = None,
    ) -> None:
        self._by_surface = entities_by_surface
        self._evaluator = evaluator or EligibilityEvaluator()

    def validate(
        self,
        proposer_candidate: ProposerCandidate,
        spec: QueryDSLSpec,
    ) -> GatedProposerResult:
        folded = fold_unicode(proposer_candidate.proposed_surface)
        matches = self._by_surface.get(folded, [])
        if not matches:
            return GatedProposerResult(
                proposed_surface=proposer_candidate.proposed_surface,
                accepted_by_gate=False,
                canonical_entity=None,
                verdict=None,
                rejection_reason="Proposed string does not resolve to any verified canonical entity in corpus",
            )

        # Evaluate each disambiguated entity sharing this surface and take the best eligible one
        best_entity: CanonicalEntity | None = None
        best_verdict: EligibilityVerdict | None = None
        for entity in matches:
            verdict = self._evaluator.evaluate(
                entity, spec, matched_surface=proposer_candidate.proposed_surface
            )
            if verdict.is_eligible:
                return GatedProposerResult(
                    proposed_surface=proposer_candidate.proposed_surface,
                    accepted_by_gate=True,
                    canonical_entity=entity,
                    verdict=verdict,
                    rejection_reason=None,
                )
            if best_verdict is None or verdict.deterministic_score > best_verdict.deterministic_score:
                best_entity = entity
                best_verdict = verdict

        return GatedProposerResult(
            proposed_surface=proposer_candidate.proposed_surface,
            accepted_by_gate=False,
            canonical_entity=best_entity,
            verdict=best_verdict,
            rejection_reason="Failed deterministic DSL eligibility predicates",
        )
