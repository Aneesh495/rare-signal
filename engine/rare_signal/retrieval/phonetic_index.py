"""Phonetic inverted index for recovering misspelled or spoken trivia submissions."""

from __future__ import annotations

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.phonetic import phonetic_key, soundex_word


class PhoneticIndex:
    """Maps Soundex and phonetic skeleton keys to canonical entity candidates."""

    def __init__(self, entities: list[CanonicalEntity]) -> None:
        self._by_phonetic: dict[str, list[tuple[str, str]]] = {}
        self._by_soundex: dict[str, list[tuple[str, str]]] = {}

        for ent in entities:
            for alias in ent.aliases:
                pk = phonetic_key(alias.surface)
                if pk:
                    self._by_phonetic.setdefault(pk, []).append((ent.canonical_id, alias.surface))
                first_tok = alias.normalized.split()[0] if alias.normalized else ""
                sx = soundex_word(first_tok)
                if sx:
                    self._by_soundex.setdefault(sx, []).append((ent.canonical_id, alias.surface))

    def query(self, surface_text: str, *, top_k: int = 10) -> list[tuple[str, str, float]]:
        """Return (canonical_id, matched_surface, phonetic_score) matches."""
        pk = phonetic_key(surface_text)
        first_tok = surface_text.strip().split()[0] if surface_text.strip() else ""
        sx = soundex_word(first_tok)

        scores: dict[str, tuple[str, float]] = {}
        for cid, surf in self._by_phonetic.get(pk, ()):
            scores[cid] = (surf, 0.92)
        for cid, surf in self._by_soundex.get(sx, ()):
            if cid not in scores:
                scores[cid] = (surf, 0.72)

        ranked = [(cid, surf, sc) for cid, (surf, sc) in scores.items()]
        ranked.sort(key=lambda x: (-x[2], x[0]))
        return ranked[:top_k]
