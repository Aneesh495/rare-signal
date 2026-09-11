"""Lexical frequency, orthographic rarity, and category-level type priors."""

from __future__ import annotations

import math

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

# Approximate inverse English letter rarity weights (Scrabble-inspired empirical log-odds).
_RARE_LETTERS = frozenset({"q", "x", "z", "j", "k", "v", "w", "y"})


def compute_zipf_frequency(pmw: float) -> float:
    """Convert occurrences-per-million-words into Zipf scale [1.0..7.0]."""
    clamped = max(1e-4, pmw)
    # Zipf = log10(freq per billion) = log10(pmw * 1000)
    return round(max(0.5, min(7.5, math.log10(clamped * 1000.0))), 4)


def compute_orthographic_rarity(surface: str) -> float:
    """Estimate orthographic distinctiveness in [0, 1] from length, rare letters, and structure."""
    compact = fold_unicode(surface).replace(" ", "")
    if not compact:
        return 0.0
    rare_hits = sum(1 for ch in compact if ch in _RARE_LETTERS)
    unique_ratio = len(set(compact)) / len(compact)
    length_term = min(1.0, len(compact) / 14.0)
    score = 0.45 * min(1.0, rare_hits / 2.5) + 0.30 * length_term + 0.25 * unique_ratio
    return round(max(0.0, min(1.0, score)), 4)


def estimate_answer_availability(entity: CanonicalEntity, pool_size: int) -> float:
    """Estimate cognitive availability in [0, 1] combining familiarity and pool competition."""
    pool_penalty = 1.0 / (1.0 + math.log1p(max(1, pool_size)) * 0.45)
    raw = 0.72 * entity.contextual_familiarity + 0.28 * pool_penalty
    return round(max(0.01, min(0.99, raw)), 4)


def summarize_category_priors(entities: list[CanonicalEntity]) -> dict[str, dict[str, float]]:
    """Compute per-category baseline familiarity, Zipf frequency, and entity count."""
    buckets: dict[str, list[CanonicalEntity]] = {}
    for ent in entities:
        for cat in ent.categories:
            buckets.setdefault(cat, []).append(ent)

    summary: dict[str, dict[str, float]] = {}
    for cat, group in sorted(buckets.items()):
        n = len(group)
        mean_fam = sum(e.contextual_familiarity for e in group) / n
        mean_zipf = sum(compute_zipf_frequency(e.corpus_frequency_pmw) for e in group) / n
        mean_mem = sum(e.editorial_memorability for e in group) / n
        summary[cat] = {
            "count": float(n),
            "mean_familiarity": round(mean_fam, 4),
            "mean_zipf": round(mean_zipf, 4),
            "mean_memorability": round(mean_mem, 4),
        }
    return summary
