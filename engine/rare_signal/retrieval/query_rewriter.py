"""Multilingual and historical query expansion for retrieval robustness."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.normalization.unicode_fold import fold_unicode

_QUERY_SYNONYMS: dict[str, tuple[str, ...]] = {
    "pays": ("country", "nation"),
    "pais": ("country", "nation"),
    "land": ("country", "nation"),
    "langue": ("language",),
    "idioma": ("language",),
    "fleuve": ("river",),
    "rio": ("river",),
    "montagne": ("mountain",),
    "montana": ("mountain",),
    "monarch": ("ruler", "king", "queen"),
    "gemstone": ("mineral",),
    "noble gas": ("noble_gas", "element"),
    "halogen": ("halogen", "element"),
}


@dataclass(frozen=True)
class RewrittenQuery:
    """Expanded retrieval query preserving original prompt and canonical search terms."""

    original_prompt: str
    folded_prompt: str
    expanded_terms: tuple[str, ...]
    combined_query_text: str


def rewrite_query_for_retrieval(prompt_text: str) -> RewrittenQuery:
    """Expand multilingual and taxonomic prompt keywords for BM25/SVD recall."""
    folded = fold_unicode(prompt_text, fold_roman=False)
    expansions: list[str] = []
    for src, targets in _QUERY_SYNONYMS.items():
        if src in folded:
            for t in targets:
                if t not in folded and t not in expansions:
                    expansions.append(t)

    combined = f"{folded} {' '.join(expansions)}".strip()
    return RewrittenQuery(
        original_prompt=prompt_text,
        folded_prompt=folded,
        expanded_terms=tuple(expansions),
        combined_query_text=combined,
    )
