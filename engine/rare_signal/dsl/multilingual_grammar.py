"""Cross-lingual weighted trivia grammar templates for Romance and Germanic prompts.

Normalizes natural-language prompts in French, Spanish, German, Italian, and Portuguese
into typed entity constraints, continent qualifiers, and lexical affix predicates.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rare_signal.normalization.unicode_fold import strip_diacritics

_MULTILINGUAL_ENTITY_MAP: dict[str, str] = {
    # French / Spanish / Italian / Portuguese / German entity phrases
    "pays": "country",
    "pais": "country",
    "paese": "country",
    "land": "country",
    "staat": "country",
    "capitale": "capital",
    "capital": "capital",
    "hauptstadt": "capital",
    "ville": "city",
    "ciudad": "city",
    "stadt": "city",
    "citta": "city",
    "element chimique": "chemical_element",
    "elemento quimico": "chemical_element",
    "chemisches element": "chemical_element",
    "elemento chimico": "chemical_element",
    "planete": "planet",
    "planeta": "planet",
    "pianeta": "planet",
    "riviere": "river",
    "fleuve": "river",
    "rio": "river",
    "fluss": "river",
    "fiume": "river",
    "montagne": "mountain_peak",
    "montana": "mountain_peak",
    "berg": "mountain_peak",
    "langue": "language",
    "idioma": "language",
    "lingua": "language",
    "sprache": "language",
}

_CONTINENT_PHRASES: dict[str, str] = {
    "afrique": "africa",
    "africa": "africa",
    "afrika": "africa",
    "europe": "europe",
    "europa": "europe",
    "asie": "asia",
    "asia": "asia",
    "asien": "asia",
    "oceanie": "oceania",
    "oceania": "oceania",
    "ozeanien": "oceania",
    "amerique": "north america",
}

_START_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:commence|commencant|empieza|comienza|comeca|inizia|beginnt)\s+(?:par|con|com|mit)\s+(?:la\s+lettre\s+)?([a-z]{1,4})\b", re.I),
)

_END_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:se termine|finit|termina|endet|finisce)\s+(?:par|en|con|em|mit)\s+([a-z]{1,5})\b", re.I),
)


@dataclass(frozen=True)
class MultilingualParseHint:
    """Extracted cross-lingual prompt cues mapped into canonical DSL terms."""

    detected_language: str
    entity_types: tuple[str, ...]
    continent: str | None
    starts_with: str | None
    ends_with: str | None
    rule_weight: float


def detect_multilingual_cues(prompt_text: str) -> MultilingualParseHint:
    """Extract canonical entity type, region, and affix constraints from non-English prompts."""
    folded = strip_diacritics(prompt_text).casefold().strip()
    lang = "en"
    if any(w in folded for w in ("nomme", "nommer", "pays", "qui commence", "se termine")):
        lang = "fr"
    elif any(w in folded for w in ("nombra", "pais", "empieza", "termina en")):
        lang = "es"
    elif any(w in folded for w in ("nenne", "land", "hauptstadt", "beginnt mit", "endet mit")):
        lang = "de"
    elif any(w in folded for w in ("nomina", "paese", "inizia con", "finisce con")):
        lang = "it"
    elif any(w in folded for w in ("nomeia", "comeca com", "termina com")):
        lang = "pt"

    matched_types: list[str] = []
    # Check longest phrases first to prefer "element chimique" over substrings
    for phrase in sorted(_MULTILINGUAL_ENTITY_MAP, key=len, reverse=True):
        if re.search(rf"\b{re.escape(phrase)}\b", folded):
            etype = _MULTILINGUAL_ENTITY_MAP[phrase]
            if etype not in matched_types:
                matched_types.append(etype)

    continent: str | None = None
    for phrase, norm_c in _CONTINENT_PHRASES.items():
        if re.search(rf"\b{re.escape(phrase)}\b", folded):
            continent = norm_c
            break

    starts_with: str | None = None
    for pat in _START_PATTERNS:
        m = pat.search(folded)
        if m:
            starts_with = m.group(1).lower()
            break

    ends_with: str | None = None
    for pat in _END_PATTERNS:
        m = pat.search(folded)
        if m:
            ends_with = m.group(1).lower()
            break

    weight = 0.78 if (lang != "en" and (matched_types or starts_with or ends_with)) else 0.30
    return MultilingualParseHint(
        detected_language=lang,
        entity_types=tuple(matched_types),
        continent=continent,
        starts_with=starts_with,
        ends_with=ends_with,
        rule_weight=weight,
    )
