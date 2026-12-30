"""Character n-gram index for typo-tolerant surface and prefix lookup."""

from __future__ import annotations

import math

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _char_ngrams(text: str, n: int = 3) -> set[str]:
    padded = f"^{text}$"
    if len(padded) < n:
        return {padded}
    return {padded[i : i + n] for i in range(len(padded) - n + 1)}


class CharNgramIndex:
    """Character trigram similarity index across canonical names and aliases."""

    def __init__(self, entities: list[CanonicalEntity], *, n: int = 3) -> None:
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ValueError("n must be a positive integer")
        self.n = n
        self._inverted: dict[str, list[tuple[str, str, set[str]]]] = {}
        self._surfaces: list[tuple[str, str, set[str]]] = []

        for ent in entities:
            seen_surfs: set[str] = set()
            for alias in ent.aliases:
                norm = alias.normalized
                if not norm or norm in seen_surfs:
                    continue
                seen_surfs.add(norm)
                grams = _char_ngrams(norm, n=self.n)
                rec = (ent.canonical_id, alias.surface, grams)
                self._surfaces.append(rec)
                for g in grams:
                    self._inverted.setdefault(g, []).append(rec)

    def query(self, surface_text: str, *, top_k: int = 40) -> list[tuple[str, str, float]]:
        """Return (canonical_id, matched_surface, similarity) sorted descending."""
        if top_k <= 0:
            return []
        folded = fold_unicode(surface_text, fold_roman=False)
        if not folded:
            return []
        q_grams = _char_ngrams(folded, n=self.n)
        if not q_grams:
            return []

        candidates: dict[tuple[str, str], set[str]] = {}
        for g in q_grams:
            for cid, raw_surf, grams in self._inverted.get(g, ()):
                candidates[(cid, raw_surf)] = grams

        scored: dict[str, tuple[str, float]] = {}
        for (cid, raw_surf), d_grams in candidates.items():
            inter = len(q_grams & d_grams)
            if inter == 0:
                continue
            cosine = inter / math.sqrt(len(q_grams) * len(d_grams))
            # Prefix boost for interactive autocomplete
            norm_s = fold_unicode(raw_surf, fold_roman=False)
            if norm_s.startswith(folded):
                cosine = min(1.0, cosine + 0.25)
            prev = scored.get(cid)
            # Compare unrounded scores; rounded comparisons make otherwise
            # equal aliases depend on hash iteration and insertion order.
            if (prev is None or cosine > prev[1]
                    or (cosine == prev[1] and raw_surf < prev[0])):
                scored[cid] = (raw_surf, cosine)

        ranked = [
            (cid, surf, round(sim, 6)) for cid, (surf, sim) in scored.items()
        ]
        ranked.sort(key=lambda x: (-x[2], x[0]))
        return ranked[:top_k]
