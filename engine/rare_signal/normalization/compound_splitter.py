"""Compound word, CamelCase, hyphenated, and particle-aware trivia tokenizer."""

from __future__ import annotations

import re

from rare_signal.normalization.unicode_fold import fold_unicode

_CAMEL_RE = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_STOP_PARTICLES = frozenset({"of", "the", "and", "de", "del", "la", "el", "von", "van", "al", "bin"})


def split_compound_tokens(surface: str, *, keep_particles: bool = True) -> tuple[str, ...]:
    """Decompose CamelCase, hyphenated, and apostrophe-linked entity surfaces."""
    expanded = _CAMEL_RE.sub(" ", surface.strip())
    expanded = expanded.replace("-", " ").replace("'", " ").replace("/", " ")
    folded = fold_unicode(expanded)
    tokens = [tok for tok in folded.split() if tok]
    if not keep_particles:
        filtered = [t for t in tokens if t not in _STOP_PARTICLES]
        if filtered:
            return tuple(filtered)
    return tuple(tokens)


def normalize_token_signature(surface: str) -> str:
    """Return sorted order-invariant token signature excluding stop particles."""
    toks = split_compound_tokens(surface, keep_particles=False)
    return " ".join(sorted(set(toks)))
