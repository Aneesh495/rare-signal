"""Canonical QueryDSLSpec serializer and round-trip equivalence checker."""

from __future__ import annotations

from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.models_types import QueryDSLSpec


def serialize_dsl_spec(spec: QueryDSLSpec) -> str:
    """Serialize a QueryDSLSpec into canonical explicit key-operator-value DSL syntax."""
    parts: list[str] = []
    for t in spec.type_constraints:
        parts.append(f"type:{t}")

    if spec.language and spec.language != "en":
        parts.append(f"lang:{spec.language}")

    op_symbol = {
        "eq": "=",
        "neq": "!=",
        "gt": ">",
        "gte": ">=",
        "lt": "<",
        "lte": "<=",
    }
    for q in spec.qualifiers:
        if q.field == "surface":
            val_s = f'"{q.value}"' if " " in str(q.value) else str(q.value)
            parts.append(f"{q.operator}={val_s}")
        else:
            sym = op_symbol.get(q.operator, "=")
            val_raw = str(q.value).lower() if isinstance(q.value, bool) else str(q.value)
            val_s = f'"{val_raw}"' if " " in val_raw else val_raw
            parts.append(f"{q.field}{sym}{val_s}")

    if spec.timeframe_start is not None:
        parts.append(f"year_after:{spec.timeframe_start}")
    if spec.timeframe_end is not None:
        parts.append(f"year_before:{spec.timeframe_end}")

    for s in spec.set_inclusions:
        parts.append(f"in_set:{s}")
    for s in spec.set_exclusions:
        parts.append(f"not_in_set:{s}")

    return " ".join(parts)


def verify_dsl_roundtrip(spec: QueryDSLSpec, compiler: DSLCompiler | None = None) -> bool:
    """Verify that serializing and re-compiling preserves type constraints and qualifiers."""
    comp = compiler or DSLCompiler()
    text = serialize_dsl_spec(spec)
    if not text:
        return True
    recompiled = comp.compile(text)
    if not recompiled.is_valid:
        return False
    orig_types = set(spec.type_constraints)
    new_types = set(recompiled.spec.type_constraints)
    orig_quals = {(q.field, q.operator, str(q.value).lower()) for q in spec.qualifiers}
    new_quals = {(q.field, q.operator, str(q.value).lower()) for q in recompiled.spec.qualifiers}
    return orig_types.issubset(new_types) and orig_quals.issubset(new_quals)
