"""Positional bigram phrase and token proximity retriever for multi-word entity names."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

_TOK_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class PhraseMatchHit:
    """Multi-word phrase or proximity hit with matched bigram overlap."""

    canonical_id: str
    display_name: str
    exact_bigram_matches: int
    unigram_overlap: int
    phrase_score: float


class PhraseProximityIndex:
    """Inverted bigram and proximity index complementing bag-of-words BM25."""

    def __init__(self, entities: Sequence[CanonicalEntity]) -> None:
        self._entities = list(entities)
        self._unigrams: dict[str, set[int]] = {}
        self._bigrams: dict[tuple[str, str], set[int]] = {}
        self._doc_unigram_len: list[int] = []

        for idx, ent in enumerate(self._entities):
            surfaces = [ent.display_name] + [a.surface for a in ent.aliases]
            all_toks: set[str] = set()
            for surf in surfaces:
                toks = _TOK_RE.findall(fold_unicode(surf, fold_roman=False))
                for t in toks:
                    all_toks.add(t)
                    self._unigrams.setdefault(t, set()).add(idx)
                for i in range(len(toks) - 1):
                    bg = (toks[i], toks[i + 1])
                    self._bigrams.setdefault(bg, set()).add(idx)
            self._doc_unigram_len.append(max(1, len(all_toks)))

    def search(self, query_text: str, *, top_k: int = 25) -> list[PhraseMatchHit]:
        """Score entities by exact bigram phrase bonus plus normalized unigram recall."""
        q_toks = _TOK_RE.findall(fold_unicode(query_text, fold_roman=False))
        if not q_toks:
            return []
        q_bigrams = [(q_toks[i], q_toks[i + 1]) for i in range(len(q_toks) - 1)]

        uni_hits: dict[int, int] = {}
        for qt in set(q_toks):
            for idx in self._unigrams.get(qt, ()):
                uni_hits[idx] = uni_hits.get(idx, 0) + 1

        bi_hits: dict[int, int] = {}
        for qb in q_bigrams:
            for idx in self._bigrams.get(qb, ()):
                bi_hits[idx] = bi_hits.get(idx, 0) + 1

        cand_indices = set(uni_hits) | set(bi_hits)
        scored: list[PhraseMatchHit] = []
        for idx in cand_indices:
            ent = self._entities[idx]
            u_cnt = uni_hits.get(idx, 0)
            b_cnt = bi_hits.get(idx, 0)
            norm_len = self._doc_unigram_len[idx] ** 0.35
            score = (u_cnt * 1.0 + b_cnt * 2.8) / max(1.0, norm_len)
            scored.append(
                PhraseMatchHit(
                    canonical_id=ent.canonical_id,
                    display_name=ent.display_name,
                    exact_bigram_matches=b_cnt,
                    unigram_overlap=u_cnt,
                    phrase_score=round(score, 6),
                )
            )
        scored.sort(key=lambda h: (-h.phrase_score, h.canonical_id))
        return scored[:top_k]
