"""Cross-script transliteration, orthography variants, and homophone folding rules.

Handles Cyrillic/Greek romanization, Germanic umlaut/eszett expansions, Romance
accent equivalence, and common trivia spelling divergences without distorting
distinct canonical forms.
"""

from __future__ import annotations

import unicodedata

from rare_signal.normalization.unicode_fold import fold_unicode

_CYRILLIC_TO_LATIN: dict[str, str] = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}

_GREEK_TO_LATIN: dict[str, str] = {
    "α": "a", "β": "b", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "e",
    "θ": "th", "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x",
    "ο": "o", "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y",
    "φ": "ph", "χ": "ch", "ψ": "ps", "ω": "o",
}

_ORTHOGRAPHIC_DIGRAPHS: tuple[tuple[str, str], ...] = (
    ("ae", "a"),
    ("oe", "o"),
    ("ue", "u"),
    ("ph", "f"),
    ("kh", "k"),
    ("qu", "k"),
    ("tz", "z"),
    ("ts", "z"),
    ("ck", "k"),
)


def transliterate_to_latin(text: str) -> str:
    """Romanize basic Cyrillic and Greek surfaces before standard Unicode folding."""
    decomposed = "".join(
        ch for ch in unicodedata.normalize("NFD", text.casefold()) if unicodedata.category(ch) != "Mn"
    )
    out: list[str] = []
    for ch in decomposed:
        if ch in _CYRILLIC_TO_LATIN:
            out.append(_CYRILLIC_TO_LATIN[ch])
        elif ch in _GREEK_TO_LATIN:
            out.append(_GREEK_TO_LATIN[ch])
        else:
            out.append(ch)
    return fold_unicode("".join(out))


def expand_orthographic_variants(surface: str) -> tuple[str, ...]:
    """Generate deterministic transliteration and Anglo/European spelling variants."""
    base = transliterate_to_latin(surface)
    variants: list[str] = []
    if base:
        variants.append(base)
    compact = base.replace("-", " ").strip()
    if compact and compact not in variants:
        variants.append(compact)
    for src, dst in _ORTHOGRAPHIC_DIGRAPHS:
        if src in base:
            alt = base.replace(src, dst)
            if alt not in variants:
                variants.append(alt)
    return tuple(variants)
