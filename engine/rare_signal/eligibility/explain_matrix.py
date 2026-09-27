"""Candidate-by-constraint satisfaction matrix for auditing eligibility decisions."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec


@dataclass(frozen=True)
class ConstraintSatisfactionRow:
    """Row representing one entity's pass/fail breakdown across each DSL rule."""

    canonical_id: str
    display_name: str
    is_eligible: bool
    deterministic_score: float
    rule_statuses: dict[str, bool]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def build_eligibility_matrix(
    spec: QueryDSLSpec,
    entities: list[CanonicalEntity],
    evaluator: EligibilityEvaluator,
    *,
    limit: int = 30,
) -> list[ConstraintSatisfactionRow]:
    """Evaluate a slice of entities and tabulate per-rule pass/fail booleans."""
    rows: list[ConstraintSatisfactionRow] = []
    for ent in entities[:limit]:
        verdict = evaluator.evaluate(ent, spec)
        statuses: dict[str, bool] = {}
        for ev in verdict.evidence_for:
            statuses[ev.rule_id] = True
        for ev in verdict.evidence_against:
            statuses[ev.rule_id] = False
        rows.append(
            ConstraintSatisfactionRow(
                canonical_id=ent.canonical_id,
                display_name=ent.display_name,
                is_eligible=verdict.is_eligible,
                deterministic_score=verdict.deterministic_score,
                rule_statuses=statuses,
            )
        )
    rows.sort(key=lambda r: (-int(r.is_eligible), -r.deterministic_score, r.canonical_id))
    return rows
