"""Field-weighted BM25F scorer over entity display names, aliases, types, and attributes."""

from __future__ import annotations

import math
import re

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

_WORD_RE = re.compile(r"[a-z0-9]+")

_FIELD_WEIGHTS: dict[str, float] = {
    "display_name": 3.0,
    "aliases": 2.2,
    "entity_type": 1.6,
    "attributes": 1.0,
}


class BM25FIndex:
    """Multi-field BM25F retriever preserving separate field length normalizations."""

    def __init__(self, entities: list[CanonicalEntity], *, k1: float = 1.4, b: float = 0.70) -> None:
        self.k1 = k1
        self.b = b
        self._entities = list(entities)
        self._field_tfs: list[dict[str, dict[str, int]]] = []
        self._field_lens: list[dict[str, int]] = []
        self._df: dict[str, int] = {}

        totals: dict[str, int] = {f: 0 for f in _FIELD_WEIGHTS}
        for ent in self._entities:
            fields_raw = {
                "display_name": ent.display_name,
                "aliases": " ".join(a.surface for a in ent.aliases),
                "entity_type": f"{ent.entity_type.replace('_', ' ')} {' '.join(ent.categories)}",
                "attributes": " ".join(f"{k.replace('_', ' ')} {v}" for k, v in ent.attributes.items()),
            }
            per_field_tf: dict[str, dict[str, int]] = {}
            per_field_len: dict[str, int] = {}
            doc_terms: set[str] = set()
            for fname, txt in fields_raw.items():
                toks = _WORD_RE.findall(fold_unicode(txt, fold_roman=False))
                per_field_len[fname] = len(toks)
                totals[fname] += len(toks)
                tf_m: dict[str, int] = {}
                for t in toks:
                    tf_m[t] = tf_m.get(t, 0) + 1
                    doc_terms.add(t)
                per_field_tf[fname] = tf_m
            self._field_tfs.append(per_field_tf)
            self._field_lens.append(per_field_len)
            for t in doc_terms:
                self._df[t] = self._df.get(t, 0) + 1

        n = max(1, len(self._entities))
        self._avg_len = {f: max(1.0, totals[f] / n) for f in _FIELD_WEIGHTS}
        self._idf = {
            t: math.log(1.0 + (n - df + 0.5) / (df + 0.5))
            for t, df in self._df.items()
        }

    def query(self, query_text: str, *, top_k: int = 80) -> list[tuple[str, float]]:
        q_toks = _WORD_RE.findall(fold_unicode(query_text, fold_roman=False))
        if not q_toks:
            return []
        scores: list[tuple[str, float]] = []
        for idx, ent in enumerate(self._entities):
            ftf = self._field_tfs[idx]
            flen = self._field_lens[idx]
            doc_score = 0.0
            for qt in q_toks:
                idf = self._idf.get(qt, 0.0)
                if idf <= 0.0:
                    continue
                pseudo_tf = 0.0
                for fname, fw in _FIELD_WEIGHTS.items():
                    tf_val = ftf[fname].get(qt, 0)
                    if tf_val > 0:
                        norm = 1.0 - self.b + self.b * (flen[fname] / self._avg_len[fname])
                        pseudo_tf += fw * (tf_val / max(0.25, norm))
                if pseudo_tf > 0.0:
                    doc_score += idf * (pseudo_tf / (self.k1 + pseudo_tf))
            if doc_score > 0.0:
                scores.append((ent.canonical_id, round(doc_score, 6)))
        scores.sort(key=lambda kv: (-kv[1], kv[0]))
        return scores[:top_k]
