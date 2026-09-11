"""Unified deterministic eligibility evaluator producing structured evidence for/against."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.eligibility.domain_rules import (
    evaluate_attribute_constraint,
    evaluate_type_constraint,
)
from rare_signal.eligibility.lexical_rules import evaluate_lexical_constraint
from rare_signal.eligibility.temporal_rules import evaluate_timeframe
from rare_signal.models_types import (
    CanonicalEntity,
    EpistemicStatus,
    EvidenceItem,
    QueryDSLSpec,
)
from rare_signal.normalization.canonicalizer import CanonicalNormalizer


@dataclass(frozen=True)
class EligibilityVerdict:
    """Deterministic eligibility outcome with supporting and opposing evidence."""

    canonical_id: str
    is_eligible: bool
    deterministic_score: float
    evidence_for: tuple[EvidenceItem, ...]
    evidence_against: tuple[EvidenceItem, ...]


class EligibilityEvaluator:
    """Evaluates a CanonicalEntity against a compiled QueryDSLSpec."""

    def __init__(self, normalizer: CanonicalNormalizer | None = None) -> None:
        self.normalizer = normalizer or CanonicalNormalizer()

    def evaluate(
        self,
        entity: CanonicalEntity,
        spec: QueryDSLSpec,
        *,
        matched_surface: str | None = None,
    ) -> EligibilityVerdict:
        ev_for: list[EvidenceItem] = []
        ev_against: list[EvidenceItem] = []

        # 1. Entity type check
        type_ok, type_ev = evaluate_type_constraint(entity, spec.type_constraints)
        (ev_for if type_ok else ev_against).append(type_ev)

        # 2. Qualifier checks (lexical + domain attributes)
        all_quals_ok = True
        for qual in spec.qualifiers:
            if qual.field == "surface":
                surface_to_check = matched_surface or entity.display_name
                ok, ev = evaluate_lexical_constraint(
                    surface_to_check, qual, entity.source_ref
                )
                # Also check canonical display_name if an alias was supplied
                if not ok and matched_surface and matched_surface != entity.display_name:
                    ok_disp, ev_disp = evaluate_lexical_constraint(
                        entity.display_name, qual, entity.source_ref
                    )
                    if ok_disp:
                        ok = True
                        ev = ev_disp
            else:
                ok, ev = evaluate_attribute_constraint(entity, qual)
            (ev_for if ok else ev_against).append(ev)
            if not ok:
                all_quals_ok = False

        # 3. Timeframe check
        time_ok, time_ev = evaluate_timeframe(
            entity, spec.timeframe_start, spec.timeframe_end
        )
        if spec.timeframe_start is not None or spec.timeframe_end is not None:
            (ev_for if time_ok else ev_against).append(time_ev)

        # 4. Set inclusions / exclusions
        sets_ok = True
        entity_sets = {c.lower() for c in entity.categories} | {
            f"{k}:{str(v).lower()}" for k, v in entity.attributes.items()
        }
        for req_set in spec.set_inclusions:
            if req_set.lower() in entity_sets:
                ev_for.append(
                    EvidenceItem(
                        rule_id="set:include",
                        direction="for",
                        summary=f"Member of required set '{req_set}'",
                        source_ref=entity.source_ref,
                        weight=0.8,
                        epistemic_status=EpistemicStatus.EXACT_PROOF,
                    )
                )
            else:
                sets_ok = False
                ev_against.append(
                    EvidenceItem(
                        rule_id="set:missing",
                        direction="against",
                        summary=f"Not in required set '{req_set}'",
                        source_ref=entity.source_ref,
                        weight=-0.9,
                        epistemic_status=EpistemicStatus.EXACT_PROOF,
                    )
                )
        for ex_set in spec.set_exclusions:
            if ex_set.lower() in entity_sets:
                sets_ok = False
                ev_against.append(
                    EvidenceItem(
                        rule_id="set:excluded",
                        direction="against",
                        summary=f"Excluded by set '{ex_set}'",
                        source_ref=entity.source_ref,
                        weight=-1.2,
                        epistemic_status=EpistemicStatus.EXACT_PROOF,
                    )
                )

        # 5. Alias collision or obsolete-name caveat if matched_surface supplied
        if matched_surface:
            norm = self.normalizer.normalize(
                matched_surface,
                timeframe_start=spec.timeframe_start,
                timeframe_end=spec.timeframe_end,
            )
            if norm.script_profile.has_confusable_homoglyphs:
                ev_against.append(
                    EvidenceItem(
                        rule_id="norm:homoglyph",
                        direction="against",
                        summary="Mixed-script confusable homoglyphs detected in submitted surface",
                        source_ref="normalizer:scripts",
                        weight=-0.8,
                        epistemic_status=EpistemicStatus.EXACT_PROOF,
                    )
                )
            if norm.obsolete_resolution.matched and norm.obsolete_resolution.caveat:
                if norm.obsolete_resolution.valid_for_timeframe:
                    ev_for.append(
                        EvidenceItem(
                            rule_id="norm:obsolete_alias",
                            direction="for",
                            summary=norm.obsolete_resolution.caveat,
                            source_ref="normalizer:obsolete",
                            weight=0.3,
                            epistemic_status=EpistemicStatus.EXACT_PROOF,
                        )
                    )
                else:
                    all_quals_ok = False
                    ev_against.append(
                        EvidenceItem(
                            rule_id="norm:obsolete_timeframe_mismatch",
                            direction="against",
                            summary=norm.obsolete_resolution.caveat,
                            source_ref="normalizer:obsolete",
                            weight=-1.0,
                            epistemic_status=EpistemicStatus.EXACT_PROOF,
                        )
                    )

        is_eligible = type_ok and all_quals_ok and time_ok and sets_ok
        total_w = sum(e.weight for e in ev_for) + sum(e.weight for e in ev_against)
        det_score = max(0.0, min(1.0, 0.5 + 0.25 * total_w)) if is_eligible else max(0.0, min(0.35, 0.2 + 0.1 * total_w))

        return EligibilityVerdict(
            canonical_id=entity.canonical_id,
            is_eligible=is_eligible,
            deterministic_score=round(det_score, 4),
            evidence_for=tuple(ev_for),
            evidence_against=tuple(ev_against),
        )
