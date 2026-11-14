"""Multilingual normalization, script transliteration, obsolete names, and alias canonicalization."""

from rare_signal.normalization.aliases import AliasCollisionIndex, AliasCollisionReport
from rare_signal.normalization.canonicalizer import CanonicalNormalizer, NormalizedSurface
from rare_signal.normalization.compound_splitter import (
    normalize_token_signature,
    split_compound_tokens,
)
from rare_signal.normalization.multilingual_lexicon import (
    expand_orthographic_variants,
    transliterate_to_latin,
)
from rare_signal.normalization.obsolete_names import ObsoleteNameResolver, ObsoleteResolution
from rare_signal.normalization.scripts import ScriptInspector, ScriptProfile
from rare_signal.normalization.unicode_fold import (
    fold_unicode,
    normalize_punctuation,
    normalize_roman_numerals,
    strip_diacritics,
)

__all__ = [
    "AliasCollisionIndex",
    "AliasCollisionReport",
    "CanonicalNormalizer",
    "NormalizedSurface",
    "ObsoleteNameResolver",
    "ObsoleteResolution",
    "ScriptInspector",
    "ScriptProfile",
    "expand_orthographic_variants",
    "fold_unicode",
    "normalize_punctuation",
    "normalize_roman_numerals",
    "normalize_token_signature",
    "split_compound_tokens",
    "strip_diacritics",
    "transliterate_to_latin",
]
