"""Bigram and trigram phrase collocation index with PMI boost for multi-word entity retrieval."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Sequence

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class CollocationHit:
    """Scored canonical entity match from phrase collocation indexing."""

    canonical_id: str
    matched_ngram: str
    pmi_score: float
    phrase_overlap_ratio: float


class PhraseCollocationIndex:
    """Indexes adjacent word bigrams/trigrams across entity names and aliases with pointwise MI."""

    def __init__(self, entities: Iterable[CanonicalEntity]) -> None:
        self._unigram_counts: dict[str, int] = {}
        self._ngram_to_cids: dict[str, dict[str, float]] = {}
        self._entity_token_lens: dict[str, int] = {}
        self._total_tokens = 0
        self._total_ngrams = 0
        self._build(entities)

    def _tokenize(self, text: str) -> list[str]:
        folded = fold_unicode(text)
        return [tok for tok in folded.split() if tok]

    def _build(self, entities: Iterable[CanonicalEntity]) -> None:
        raw_ngram_freq: dict[str, int] = {}
        pending: list[tuple[str, str, int]] = []

        for ent in entities:
            tokens_primary = self._tokenize(ent.display_name)
            self._entity_token_lens[ent.canonical_id] = max(1, len(tokens_primary))
            seen_surfaces: set[str] = set()
            surfaces = [ent.display_name] + [a.surface for a in ent.aliases]
            for surf in surfaces:
                toks = self._tokenize(surf)
                if not toks:
                    continue
                key_surf = " ".join(toks)
                if key_surf in seen_surfaces:
                    continue
                seen_surfaces.add(key_surf)
                weight = 1.0 if surf == ent.display_name else 0.78
                for tok in toks:
                    self._unigram_counts[tok] = self._unigram_counts.get(tok, 0) + 1
                    self._total_tokens += 1
                for n in (2, 3):
                    if len(toks) < n:
                        continue
                    for i in range(len(toks) - n + 1):
                        ng = " ".join(toks[i : i + n])
                        raw_ngram_freq[ng] = raw_ngram_freq.get(ng, 0) + 1
                        self._total_ngrams += 1
                        pending.append((ng, ent.canonical_id, max(1, len(toks))))

        denom_tok = max(1, self._total_tokens)
        denom_ng = max(1, self._total_ngrams)
        for ng, cid, surf_len in pending:
            parts = ng.split()
            p_ng = raw_ngram_freq.get(ng, 1) / float(denom_ng)
            p_indep = 1.0
            for part in parts:
                p_indep *= max(1, self._unigram_counts.get(part, 1)) / float(denom_tok)
            pmi = max(0.0, math.log2((p_ng + 1e-9) / max(1e-12, p_indep)))
            coverage = len(parts) / float(surf_len)
            score = round(0.65 * min(8.0, pmi) / 8.0 + 0.35 * coverage, 6)
            bucket = self._ngram_to_cids.setdefault(ng, {})
            if score > bucket.get(cid, -1.0):
                bucket[cid] = score

    def search(self, query: str, *, top_k: int = 40) -> list[CollocationHit]:
        """Return canonical hits ordered by collocation PMI + phrase overlap."""
        toks = self._tokenize(query)
        if len(toks) < 2:
            return []

        query_ngrams: list[str] = []
        for n in (2, 3):
            if len(toks) >= n:
                for i in range(len(toks) - n + 1):
                    query_ngrams.append(" ".join(toks[i : i + n]))

        best_per_cid: dict[str, tuple[float, str, float]] = {}
        for ng in query_ngrams:
            postings = self._ngram_to_cids.get(ng)
            if not postings:
                continue
            ng_len = len(ng.split())
            for cid, pmi_norm in postings.items():
                overlap = min(1.0, ng_len / float(self._entity_token_lens.get(cid, 1)))
                combined = pmi_norm + 0.25 * overlap
                prev = best_per_cid.get(cid)
                if prev is None or combined > prev[0]:
                    best_per_cid[cid] = (combined, ng, overlap)

        ordered = sorted(best_per_cid.items(), key=lambda kv: (-kv[1][0], kv[0]))[:top_k]
        return [
            CollocationHit(
                canonical_id=cid,
                matched_ngram=info[1],
                pmi_score=round(info[0], 6),
                phrase_overlap_ratio=round(info[2], 6),
            )
            for cid, info in ordered
        ]

    @property
    def indexed_ngram_count(self) -> int:
        return len(self._ngram_to_cids)
