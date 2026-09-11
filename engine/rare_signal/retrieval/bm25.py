"""BM25 inverted index over canonical entities, aliases, and attribute descriptors."""

from __future__ import annotations

import math
import re

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

_WORD_RE = re.compile(r"[a-z0-9]+")


def _entity_doc_tokens(entity: CanonicalEntity) -> list[str]:
    parts: list[str] = [
        entity.display_name,
        entity.entity_type.replace("_", " "),
        " ".join(entity.categories),
    ]
    for alias in entity.aliases:
        parts.append(alias.surface)
    for k, v in entity.attributes.items():
        parts.append(f"{k.replace('_', ' ')} {v}")
    folded = fold_unicode(" ".join(parts), fold_roman=False)
    return _WORD_RE.findall(folded)


class BM25Index:
    """In-memory Okapi BM25 index over CanonicalEntity records."""

    def __init__(
        self,
        entities: list[CanonicalEntity],
        *,
        k1: float = 1.5,
        b: float = 0.75,
    ) -> None:
        self.k1 = k1
        self.b = b
        self._entities = list(entities)
        self._doc_len: list[int] = []
        self._tf: list[dict[str, int]] = []
        self._df: dict[str, int] = {}

        for ent in self._entities:
            toks = _entity_doc_tokens(ent)
            self._doc_len.append(len(toks))
            tf_map: dict[str, int] = {}
            for tok in toks:
                tf_map[tok] = tf_map.get(tok, 0) + 1
            self._tf.append(tf_map)
            for tok in tf_map:
                self._df[tok] = self._df.get(tok, 0) + 1

        n = len(self._entities)
        self._avgdl = (sum(self._doc_len) / n) if n > 0 else 1.0
        self._idf: dict[str, float] = {
            tok: math.log(1.0 + (n - df + 0.5) / (df + 0.5))
            for tok, df in self._df.items()
        }

    def query(self, query_text: str, *, top_k: int = 100) -> list[tuple[str, float]]:
        """Score entities against query_text and return (canonical_id, score) pairs."""
        q_tokens = _WORD_RE.findall(fold_unicode(query_text, fold_roman=False))
        if not q_tokens:
            return []
        scores: list[tuple[str, float]] = []
        for idx, ent in enumerate(self._entities):
            tf_map = self._tf[idx]
            dl = self._doc_len[idx]
            norm_dl = 1.0 - self.b + self.b * (dl / self._avgdl)
            s = 0.0
            for qt in q_tokens:
                tf = tf_map.get(qt, 0)
                if tf == 0:
                    continue
                idf = self._idf.get(qt, 0.0)
                s += idf * (tf * (self.k1 + 1.0)) / (tf + self.k1 * norm_dl)
            if s > 0.0:
                scores.append((ent.canonical_id, round(s, 6)))
        scores.sort(key=lambda kv: (-kv[1], kv[0]))
        return scores[:top_k]
