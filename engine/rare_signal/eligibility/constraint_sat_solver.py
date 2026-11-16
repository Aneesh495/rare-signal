"""Arc-consistency constraint propagation solver narrowing DSL intervals before search."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import QueryDSLSpec


@dataclass(frozen=True)
class NarrowedConstraintDomain:
    """Propagated feasible ranges over length, prefix, suffix, and year bounds."""

    feasible: bool
    min_length: int
    max_length: int
    required_prefix: str | None
    required_suffix: str | None
    year_min: int | None
    year_max: int | None
    excluded_substrings: tuple[str, ...]
    conflict_reason: str | None


def propagate_dsl_constraints(spec: QueryDSLSpec) -> NarrowedConstraintDomain:
    """Perform AC-3 style domain narrowing across string-length, affix, and year clauses."""
    min_len = 1
    max_len = 128
    prefix: str | None = None
    suffix: str | None = None
    year_min = spec.timeframe_start
    year_max = spec.timeframe_end
    excluded: list[str] = []

    for q in spec.qualifiers:
        if q.field == "surface":
            val = str(q.value).casefold()
            if q.operator == "length_min" and val.isdigit():
                min_len = max(min_len, int(val))
            elif q.operator == "length_max" and val.isdigit():
                max_len = min(max_len, int(val))
            elif q.operator == "length_exact" and val.isdigit():
                ex = int(val)
                min_len = max(min_len, ex)
                max_len = min(max_len, ex)
            elif q.operator == "starts_with" and not q.negated:
                if prefix is None or (len(val) > len(prefix) and val.startswith(prefix)):
                    prefix = val
                elif not prefix.startswith(val):
                    return NarrowedConstraintDomain(
                        False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
                        f"Conflicting prefixes '{prefix}' vs '{val}'"
                    )
            elif q.operator == "ends_with" and not q.negated:
                if suffix is None or (len(val) > len(suffix) and val.endswith(suffix)):
                    suffix = val
                elif not suffix.endswith(val):
                    return NarrowedConstraintDomain(
                        False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
                        f"Conflicting suffixes '{suffix}' vs '{val}'"
                    )
            elif q.operator == "not_contains" or (q.operator == "contains" and q.negated):
                excluded.append(val)

    if prefix is not None:
        min_len = max(min_len, len(prefix))
    if suffix is not None:
        min_len = max(min_len, len(suffix))
    if min_len > max_len:
        return NarrowedConstraintDomain(
            False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
            f"Empty length domain [{min_len}, {max_len}]"
        )
    if year_min is not None and year_max is not None and year_min > year_max:
        return NarrowedConstraintDomain(
            False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
            f"Empty timeframe domain [{year_min}, {year_max}]"
        )

    # Check if an excluded character conflicts directly with required prefix/suffix
    for ex_sub in excluded:
        if prefix and ex_sub in prefix:
            return NarrowedConstraintDomain(
                False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
                f"Required prefix '{prefix}' contains forbidden '{ex_sub}'"
            )
        if suffix and ex_sub in suffix:
            return NarrowedConstraintDomain(
                False, min_len, max_len, prefix, suffix, year_min, year_max, tuple(excluded),
                f"Required suffix '{suffix}' contains forbidden '{ex_sub}'"
            )

    return NarrowedConstraintDomain(
        True, min_len, max_len, prefix, suffix, year_min, year_max, tuple(sorted(set(excluded))), None
    )
