"""Human-readable Query DSL contradiction diagnostic and constraint relaxation suggester."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.dsl.ast_nodes import AttributeQualifier, DSLProgram, LexicalQualifier


@dataclass(frozen=True)
class DSLConflictDiagnostic:
    """Single detected satisfiability contradiction in a parsed Query DSL program."""

    conflict_code: str
    severity: str
    involved_clauses: tuple[str, ...]
    explanation: str
    suggested_relaxations: tuple[str, ...]


@dataclass(frozen=True)
class ContradictionReport:
    """Full conflict inspection report with actionable relaxation recommendations."""

    has_contradiction: bool
    conflict_count: int
    diagnostics: tuple[DSLConflictDiagnostic, ...]
    relaxed_hint_summary: str


def explain_dsl_contradictions(program: DSLProgram) -> ContradictionReport:
    """Inspect AST clauses for algebraic, lexical, temporal, and set-membership conflicts."""
    diagnostics: list[DSLConflictDiagnostic] = []
    primary = program.primary

    diagnostics.extend(_check_length_conflicts(primary.lexical))
    diagnostics.extend(_check_substring_conflicts(primary.lexical))
    diagnostics.extend(_check_numeric_attribute_conflicts(primary.attributes))
    diagnostics.extend(_check_timeframe_conflicts(primary.timeframe))
    diagnostics.extend(_check_set_membership_conflicts(primary.sets))
    diagnostics.extend(_check_type_conflicts(primary.types))

    if not diagnostics and program.contradictions:
        for raw_msg in program.contradictions:
            diagnostics.append(
                DSLConflictDiagnostic(
                    conflict_code="PARSER_DETECTED_CONFLICT",
                    severity="error",
                    involved_clauses=("parser_ast",),
                    explanation=raw_msg,
                    suggested_relaxations=("Remove one mutually exclusive constraint clause.",),
                )
            )

    if diagnostics:
        summary = "; ".join(diag.suggested_relaxations[0] for diag in diagnostics if diag.suggested_relaxations)
    else:
        summary = "No satisfiability contradictions detected across parsed DSL clauses."

    return ContradictionReport(
        has_contradiction=len(diagnostics) > 0,
        conflict_count=len(diagnostics),
        diagnostics=tuple(diagnostics),
        relaxed_hint_summary=summary,
    )


def _check_length_conflicts(lexical: tuple[LexicalQualifier, ...]) -> list[DSLConflictDiagnostic]:
    out: list[DSLConflictDiagnostic] = []
    exact_vals: list[int] = []
    min_val: int | None = None
    max_val: int | None = None

    for q in lexical:
        if q.negated:
            continue
        if q.operator == "length_exact" and isinstance(q.value, int):
            exact_vals.append(q.value)
        elif q.operator == "length_min" and isinstance(q.value, int):
            min_val = q.value if min_val is None else max(min_val, q.value)
        elif q.operator == "length_max" and isinstance(q.value, int):
            max_val = q.value if max_val is None else min(max_val, q.value)

    if len(set(exact_vals)) > 1:
        out.append(
            DSLConflictDiagnostic(
                conflict_code="MULTIPLE_EXACT_LENGTHS",
                severity="error",
                involved_clauses=tuple(f"length_exact={v}" for v in sorted(set(exact_vals))),
                explanation=f"Conflicting exact length constraints require both {sorted(set(exact_vals))}.",
                suggested_relaxations=(
                    f"Replace multiple exact lengths with range length_min={min(exact_vals)} length_max={max(exact_vals)}.",
                ),
            )
        )
    if min_val is not None and max_val is not None and min_val > max_val:
        out.append(
            DSLConflictDiagnostic(
                conflict_code="INVERTED_LENGTH_RANGE",
                severity="error",
                involved_clauses=(f"length_min={min_val}", f"length_max={max_val}"),
                explanation=f"Minimum length ({min_val}) exceeds maximum length ({max_val}).",
                suggested_relaxations=(
                    f"Widen upper bound to length_max={min_val + 4} or lower length_min={max(1, max_val - 4)}.",
                ),
            )
        )
    for ex in exact_vals:
        if min_val is not None and ex < min_val:
            out.append(
                DSLConflictDiagnostic(
                    conflict_code="EXACT_BELOW_MIN_LENGTH",
                    severity="error",
                    involved_clauses=(f"length_exact={ex}", f"length_min={min_val}"),
                    explanation=f"Exact length {ex} is shorter than minimum length {min_val}.",
                    suggested_relaxations=(f"Drop length_exact={ex} or lower length_min to {ex}.",),
                )
            )
        if max_val is not None and ex > max_val:
            out.append(
                DSLConflictDiagnostic(
                    conflict_code="EXACT_ABOVE_MAX_LENGTH",
                    severity="error",
                    involved_clauses=(f"length_exact={ex}", f"length_max={max_val}"),
                    explanation=f"Exact length {ex} exceeds maximum length {max_val}.",
                    suggested_relaxations=(f"Raise length_max to {ex} or drop length_exact={ex}.",),
                )
            )
    return out


def _check_substring_conflicts(lexical: tuple[LexicalQualifier, ...]) -> list[DSLConflictDiagnostic]:
    out: list[DSLConflictDiagnostic] = []
    starts = [str(q.value).casefold() for q in lexical if q.operator == "starts_with" and not q.negated]
    ends = [str(q.value).casefold() for q in lexical if q.operator == "ends_with" and not q.negated]
    must_contain = [str(q.value).casefold() for q in lexical if q.operator == "contains" and not q.negated]
    must_exclude = [str(q.value).casefold() for q in lexical if q.operator == "not_contains" and not q.negated]
    must_exclude.extend(str(q.value).casefold() for q in lexical if q.operator == "contains" and q.negated)

    for s in starts:
        for other in starts:
            if s != other and not (s.startswith(other) or other.startswith(s)):
                out.append(
                    DSLConflictDiagnostic(
                        conflict_code="INCOMPATIBLE_PREFIXES",
                        severity="error",
                        involved_clauses=(f"starts_with={s}", f"starts_with={other}"),
                        explanation=f"A surface string cannot start with both '{s}' and '{other}'.",
                        suggested_relaxations=(f"Use OR syntax or remove one prefix ('{s}' vs '{other}').",),
                    )
                )
                return out

    for e in ends:
        for other in ends:
            if e != other and not (e.endswith(other) or other.endswith(e)):
                out.append(
                    DSLConflictDiagnostic(
                        conflict_code="INCOMPATIBLE_SUFFIXES",
                        severity="error",
                        involved_clauses=(f"ends_with={e}", f"ends_with={other}"),
                        explanation=f"A surface string cannot end with both '{e}' and '{other}'.",
                        suggested_relaxations=(f"Keep only one suffix requirement ('{e}' or '{other}').",),
                    )
                )
                return out

    required_tokens = starts + ends + must_contain
    for exc in must_exclude:
        for req in required_tokens:
            if exc and exc in req:
                out.append(
                    DSLConflictDiagnostic(
                        conflict_code="INCLUDED_FRAGMENT_EXCLUDED",
                        severity="error",
                        involved_clauses=(f"requires:{req}", f"not_contains={exc}"),
                        explanation=f"Required fragment '{req}' contains forbidden substring '{exc}'.",
                        suggested_relaxations=(f"Remove not_contains={exc} or relax fragment '{req}'.",),
                    )
                )
    return out


def _check_numeric_attribute_conflicts(
    attributes: tuple[AttributeQualifier, ...],
) -> list[DSLConflictDiagnostic]:
    out: list[DSLConflictDiagnostic] = []
    by_field: dict[str, list[AttributeQualifier]] = {}
    for attr in attributes:
        by_field.setdefault(attr.field, []).append(attr)

    for field_name, clauses in by_field.items():
        eq_vals: list[str] = []
        lo_bound: float | None = None
        hi_bound: float | None = None
        for c in clauses:
            if c.operator == "eq":
                eq_vals.append(str(c.value).casefold())
            if isinstance(c.value, (int, float)) and not isinstance(c.value, bool):
                num = float(c.value)
                if c.operator in ("gt", "gte"):
                    lo_bound = num if lo_bound is None else max(lo_bound, num)
                elif c.operator in ("lt", "lte"):
                    hi_bound = num if hi_bound is None else min(hi_bound, num)
        if len(set(eq_vals)) > 1:
            out.append(
                DSLConflictDiagnostic(
                    conflict_code="CONFLICTING_ATTRIBUTE_EQUALITY",
                    severity="error",
                    involved_clauses=tuple(f"{field_name}={v}" for v in sorted(set(eq_vals))),
                    explanation=f"Attribute '{field_name}' cannot simultaneously equal {sorted(set(eq_vals))}.",
                    suggested_relaxations=(f"Replace equality with set membership {field_name} in (...).",),
                )
            )
        if lo_bound is not None and hi_bound is not None and lo_bound > hi_bound:
            out.append(
                DSLConflictDiagnostic(
                    conflict_code="EMPTY_NUMERIC_INTERVAL",
                    severity="error",
                    involved_clauses=(f"{field_name}>={lo_bound}", f"{field_name}<={hi_bound}"),
                    explanation=f"Attribute interval [{lo_bound}, {hi_bound}] for '{field_name}' is empty.",
                    suggested_relaxations=(f"Swap or widen numeric interval for '{field_name}'.",),
                )
            )
    return out


def _check_timeframe_conflicts(tf: object) -> list[DSLConflictDiagnostic]:
    if tf is None or tf.start_year is None or tf.end_year is None:  # type: ignore[attr-defined]
        return []
    if tf.start_year > tf.end_year:  # type: ignore[attr-defined]
        return [
            DSLConflictDiagnostic(
                conflict_code="INVERTED_TIMEFRAME",
                severity="error",
                involved_clauses=(f"start_year={tf.start_year}", f"end_year={tf.end_year}"),  # type: ignore[attr-defined]
                explanation=f"Start year {tf.start_year} is later than end year {tf.end_year}.",  # type: ignore[attr-defined]
                suggested_relaxations=(f"Normalize timeframe window to {tf.end_year}..{tf.start_year}.",),  # type: ignore[attr-defined]
            )
        ]
    return []


def _check_set_membership_conflicts(sets: tuple[object, ...]) -> list[DSLConflictDiagnostic]:
    included = {s.set_name.casefold() for s in sets if s.include}  # type: ignore[attr-defined]
    excluded = {s.set_name.casefold() for s in sets if not s.include}  # type: ignore[attr-defined]
    both = sorted(included & excluded)
    if not both:
        return []
    return [
        DSLConflictDiagnostic(
            conflict_code="SET_INCLUDE_EXCLUDE_CLASH",
            severity="error",
            involved_clauses=tuple(f"set:{name}" for name in both),
            explanation=f"Sets {both} are both required and excluded.",
            suggested_relaxations=(f"Decide whether set '{both[0]}' should be included or excluded.",),
        )
    ]


def _check_type_conflicts(entity_types: tuple[object, ...]) -> list[DSLConflictDiagnostic]:
    distinct_types = sorted({t.entity_type.casefold() for t in entity_types if t.entity_type})  # type: ignore[attr-defined]
    if len(distinct_types) <= 1:
        return []
    return [
        DSLConflictDiagnostic(
            conflict_code="MULTIPLE_ENTITY_TYPES",
            severity="warning",
            involved_clauses=tuple(f"type:{t}" for t in distinct_types),
            explanation=f"Prompt combines multiple target entity types ({distinct_types}); intersection may be sparse.",
            suggested_relaxations=(f"Focus on primary type:{distinct_types[0]} and move secondary traits to attributes.",),
        )
    ]
