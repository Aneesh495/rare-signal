"""Multi-label trivia prompt intent classifier separating structural query modes."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import QueryDSLSpec


@dataclass(frozen=True)
class QueryIntentProfile:
    """Intent flags guiding retrieval stage allocation and proposer gating."""

    is_lexical_constrained: bool
    is_temporal_bounded: bool
    is_attribute_filtered: bool
    is_negative_exclusion: bool
    is_cross_lingual: bool
    difficulty_tier_hint: str  # "open", "filtered", "tight", "zero_risk"
    recommended_stage_order: tuple[str, ...]


def classify_query_intent(spec: QueryDSLSpec) -> QueryIntentProfile:
    """Determine retrieval strategy and difficulty band from parsed QueryDSLSpec."""
    has_lex = any(q.field == "surface" for q in spec.qualifiers)
    has_neg = any(q.negated for q in spec.qualifiers)
    has_attr = any(q.field != "surface" for q in spec.qualifiers)
    has_temp = (spec.timeframe_start is not None) or (spec.timeframe_end is not None)
    is_cross = spec.language != "en"

    constraint_count = len(spec.qualifiers) + (1 if has_temp else 0) + (1 if spec.type_constraints else 0)
    if constraint_count >= 4 or has_neg:
        diff = "zero_risk"
        stages = ("bounded_join", "inverted_attr", "bm25_fielded", "char_ngram")
    elif has_lex and has_attr:
        diff = "tight"
        stages = ("bounded_join", "inverted_attr", "trie_autocomplete", "bm25")
    elif has_lex:
        diff = "lexical_tight"
        stages = ("bounded_join", "trie_autocomplete", "inverted_attr", "bm25")
    elif has_attr or has_temp:
        diff = "filtered"
        stages = ("bounded_join", "bm25_fielded", "svd_semantic", "char_ngram")
    else:
        diff = "open"
        stages = ("bm25_fielded", "svd_semantic", "char_ngram", "phonetic_index")

    return QueryIntentProfile(
        is_lexical_constrained=has_lex,
        is_temporal_bounded=has_temp,
        is_attribute_filtered=has_attr,
        is_negative_exclusion=has_neg,
        is_cross_lingual=is_cross,
        difficulty_tier_hint=diff,
        recommended_stage_order=stages,
    )
