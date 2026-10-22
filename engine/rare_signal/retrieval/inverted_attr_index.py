"""Sub-millisecond faceted inverted index over entity types, attributes, and lexical bounds.

Supports bounded intersection for QueryDSLSpec constraints without scanning the full
entity catalog on every prompt compilation or retrieval query.
"""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.models_types import CanonicalEntity, QueryDSLSpec


@dataclass(frozen=True)
class IndexIntersectionTrace:
    """Audit record describing how each DSL clause pruned the candidate postings."""

    initial_pool: int
    clause_steps: tuple[tuple[str, int], ...]
    final_pool: int


class InvertedAttributeIndex:
    """In-memory multi-facet postings index for fast DSL constraint intersection."""

    def __init__(self, kb: KnowledgeBase) -> None:
        self.kb = kb
        self.all_ids: list[str] = [e.canonical_id for e in kb.entities]
        self.by_type: dict[str, set[str]] = {}
        self.by_category: dict[str, set[str]] = {}
        self.by_attr_eq: dict[tuple[str, str], set[str]] = {}
        self.numeric_attrs: dict[str, list[tuple[float, str]]] = {}
        self.by_start_char: dict[str, set[str]] = {}
        self.by_end_char: dict[str, set[str]] = {}
        self.by_letter_len: dict[int, set[str]] = {}

        self._build_postings(kb.entities)

    def _build_postings(self, entities: list[CanonicalEntity]) -> None:
        for ent in entities:
            cid = ent.canonical_id
            self.by_type.setdefault(ent.entity_type, set()).add(cid)
            for cat in ent.categories:
                self.by_category.setdefault(cat.casefold(), set()).add(cid)
            for k, v in ent.attributes.items():
                key = k.casefold()
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    self.numeric_attrs.setdefault(key, []).append((float(v), cid))
                self.by_attr_eq.setdefault((key, str(v).casefold()), set()).add(cid)

            surfaces = {ent.normalized_name} | {a.normalized for a in ent.aliases if not a.is_obsolete}
            for surf in surfaces:
                compact = "".join(ch for ch in surf if ch.isalnum())
                if not compact:
                    continue
                self.by_start_char.setdefault(compact[0], set()).add(cid)
                self.by_end_char.setdefault(compact[-1], set()).add(cid)
                self.by_letter_len.setdefault(len(compact), set()).add(cid)

        for key in self.numeric_attrs:
            self.numeric_attrs[key].sort(key=lambda pair: pair[0])

    def _numeric_filter(self, key: str, op: str, threshold: float) -> set[str]:
        rows = self.numeric_attrs.get(key, [])
        if op in {"<", "before", "lt"}:
            return {cid for val, cid in rows if val < threshold}
        if op in {"<=", "lte"}:
            return {cid for val, cid in rows if val <= threshold}
        if op in {">", "after", "gt"}:
            return {cid for val, cid in rows if val > threshold}
        if op in {">=", "gte"}:
            return {cid for val, cid in rows if val >= threshold}
        if op in {"=", "eq"}:
            return {cid for val, cid in rows if abs(val - threshold) < 1e-6}
        return {cid for _, cid in rows}

    def query_with_trace(
        self,
        spec: QueryDSLSpec,
        *,
        limit: int = 250,
    ) -> tuple[list[CanonicalEntity], IndexIntersectionTrace]:
        """Intersect type, lexical, timeframe, and attribute postings cleanly."""
        steps: list[tuple[str, int]] = []
        pool: set[str] | None = None

        if spec.type_constraints:
            tpool: set[str] = set()
            for et in spec.type_constraints:
                tpool |= self.by_type.get(et, set())
            pool = tpool
            steps.append((f"type:{'+'.join(spec.type_constraints)}", len(pool)))
        else:
            pool = set(self.all_ids)
            steps.append(("type:any", len(pool)))

        initial_count = len(pool)

        for q in spec.qualifiers:
            field = q.field.casefold()
            op = q.operator.casefold()
            val = str(q.value).casefold()
            matched: set[str] | None = None

            if field == "surface":
                if op == "starts_with" and len(val) >= 1:
                    matched = self.by_start_char.get(val[0], set())
                elif op == "ends_with" and len(val) >= 1:
                    matched = self.by_end_char.get(val[-1], set())
                elif op == "length_exact" and val.isdigit():
                    matched = self.by_letter_len.get(int(val), set())
                elif op == "length_min" and val.isdigit():
                    lo = int(val)
                    matched = set().union(
                        *(cids for ln, cids in self.by_letter_len.items() if ln >= lo)
                    )
                elif op == "length_max" and val.isdigit():
                    hi = int(val)
                    matched = set().union(
                        *(cids for ln, cids in self.by_letter_len.items() if ln <= hi)
                    )
            elif field in self.numeric_attrs:
                try:
                    num = float(val)
                except ValueError:
                    num = None
                if num is not None:
                    matched = self._numeric_filter(field, op, num)
            elif op in {"=", "eq", "in"}:
                matched = self.by_attr_eq.get((field, val), set())

            if matched is not None:
                if q.negated:
                    pool -= matched
                else:
                    pool &= matched
                steps.append((f"{'not_' if q.negated else ''}{field}:{op}:{val}", len(pool)))
                if not pool:
                    break

        if (spec.timeframe_start is not None or spec.timeframe_end is not None) and pool:
            start_yr, end_yr = spec.timeframe_start, spec.timeframe_end
            year_rows = self.numeric_attrs.get("year") or self.numeric_attrs.get("discovered_year") or []
            if year_rows:
                valid_years = {
                    cid
                    for yr, cid in year_rows
                    if (start_yr is None or yr >= start_yr) and (end_yr is None or yr <= end_yr)
                }
                if valid_years:
                    pool &= valid_years
                    steps.append((f"timeframe:{start_yr}..{end_yr}", len(pool)))

        entities = [self.kb.by_id[cid] for cid in sorted(pool) if cid in self.kb.by_id]
        return entities[:limit], IndexIntersectionTrace(
            initial_pool=initial_count,
            clause_steps=tuple(steps),
            final_pool=len(entities),
        )
