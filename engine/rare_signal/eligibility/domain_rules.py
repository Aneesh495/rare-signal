"""Deterministic domain type and attribute rule evaluators."""

from __future__ import annotations

from rare_signal.models_types import (
    CanonicalEntity,
    ConstraintSpec,
    EpistemicStatus,
    EvidenceItem,
)

# Hierarchical compatibility between broad and narrow entity types.
_TYPE_IMPLICATIONS: dict[str, frozenset[str]] = {
    "sovereign_or_subnational": frozenset({"country", "sovereign_or_subnational"}),
    "city": frozenset({"city", "capital_city"}),
    "animal": frozenset({"animal", "bird"}),
}


def evaluate_type_constraint(
    entity: CanonicalEntity,
    required_types: tuple[str, ...],
) -> tuple[bool, EvidenceItem]:
    """Verify whether entity.entity_type satisfies any required DSL type constraint."""
    if not required_types:
        return True, EvidenceItem(
            rule_id="type:open",
            direction="for",
            summary=f"Open type query accepts '{entity.entity_type}'",
            source_ref=entity.source_ref,
            weight=0.5,
            epistemic_status=EpistemicStatus.EXACT_PROOF,
        )

    matched = False
    for req in required_types:
        allowed = _TYPE_IMPLICATIONS.get(req, frozenset({req}))
        if entity.entity_type in allowed:
            matched = True
            break

    ev = EvidenceItem(
        rule_id="type:match" if matched else "type:mismatch",
        direction="for" if matched else "against",
        summary=(
            f"Entity type '{entity.entity_type}' matches required {required_types}"
            if matched
            else f"Entity type '{entity.entity_type}' does not match required {required_types}"
        ),
        source_ref=entity.source_ref,
        weight=1.0 if matched else -1.5,
        epistemic_status=EpistemicStatus.EXACT_PROOF,
    )
    return matched, ev


def evaluate_attribute_constraint(
    entity: CanonicalEntity,
    constraint: ConstraintSpec,
) -> tuple[bool, EvidenceItem]:
    """Evaluate a domain attribute predicate against CanonicalEntity.attributes."""
    field = constraint.field
    op = constraint.operator
    expected = constraint.value

    if field not in entity.attributes:
        return False, EvidenceItem(
            rule_id=f"attr:{field}:missing",
            direction="against",
            summary=f"Entity '{entity.display_name}' lacks attribute '{field}'",
            source_ref=entity.source_ref,
            weight=-0.9,
            epistemic_status=EpistemicStatus.EXACT_PROOF,
        )

    actual = entity.attributes[field]
    passed = False
    if op == "eq":
        if isinstance(expected, bool) and isinstance(actual, bool):
            passed = actual is expected
        else:
            passed = str(actual).casefold() == str(expected).casefold()
    elif op == "neq":
        passed = str(actual).casefold() != str(expected).casefold()
    elif op == "contains":
        passed = str(expected).casefold() in str(actual).casefold()
    elif op in ("gt", "gte", "lt", "lte"):
        try:
            a_num = float(actual)
            e_num = float(expected)
            if op == "gt":
                passed = a_num > e_num
            elif op == "gte":
                passed = a_num >= e_num
            elif op == "lt":
                passed = a_num < e_num
            else:
                passed = a_num <= e_num
        except (TypeError, ValueError):
            passed = False
    elif op == "in" and isinstance(expected, (tuple, list, set)):
        passed = str(actual).casefold() in {str(x).casefold() for x in expected}

    if constraint.negated:
        passed = not passed

    ev = EvidenceItem(
        rule_id=f"attr:{field}:{op}",
        direction="for" if passed else "against",
        summary=f"{field} ({actual}) {op} {expected}: {passed}",
        source_ref=entity.source_ref,
        weight=constraint.confidence if passed else -constraint.confidence,
        epistemic_status=EpistemicStatus.EXACT_PROOF,
    )
    return passed, ev
