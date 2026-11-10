"""Bounded Damerau-Levenshtein fuzzy matcher and keyboard typo recovery for 25s autocomplete."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def damerau_levenshtein(a: str, b: str, *, max_dist: int = 3) -> int:
    """Compute optimal string alignment Damerau-Levenshtein distance with early cutoff."""
    la, lb = len(a), len(b)
    if abs(la - lb) > max_dist:
        return max_dist + 1
    if la == 0:
        return lb
    if lb == 0:
        return la

    dp = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        dp[i][0] = i
    for j in range(lb + 1):
        dp[0][j] = j

    for i in range(1, la + 1):
        row_min = max_dist + 1
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            val = min(
                dp[i - 1][j] + 1,      # deletion
                dp[i][j - 1] + 1,      # insertion
                dp[i - 1][j - 1] + cost,  # substitution
            )
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                val = min(val, dp[i - 2][j - 2] + 1)  # adjacent transposition
            dp[i][j] = val
            if val < row_min:
                row_min = val
        if row_min > max_dist:
            return max_dist + 1
    return dp[la][lb]


@dataclass(frozen=True)
class FuzzyRecoveryHit:
    """Candidate recovered under minor spelling/transposition typos."""

    canonical_id: str
    display_name: str
    matched_surface: str
    edit_distance: int
    similarity_score: float


def recover_fuzzy_candidates(
    query: str,
    entities: Sequence[CanonicalEntity],
    *,
    max_distance: int = 2,
    top_k: int = 8,
) -> list[FuzzyRecoveryHit]:
    """Find closest canonical entity surfaces within bounded edit distance."""
    q = fold_unicode(query).strip()
    if len(q) < 3:
        return []

    hits: list[FuzzyRecoveryHit] = []
    seen: set[str] = set()
    for ent in entities:
        best_dist = max_distance + 1
        best_surf = ent.display_name
        candidates = [ent.normalized_name] + [a.normalized for a in ent.aliases if a.normalized]
        for cand in candidates:
            if abs(len(cand) - len(q)) > max_distance:
                continue
            d = damerau_levenshtein(q, cand, max_dist=max_distance)
            if d < best_dist:
                best_dist = d
                best_surf = cand
                if d == 0:
                    break
        if best_dist <= max_distance and ent.canonical_id not in seen:
            seen.add(ent.canonical_id)
            denom = max(len(q), len(best_surf), 1)
            sim = max(0.0, 1.0 - (best_dist / denom))
            hits.append(
                FuzzyRecoveryHit(
                    canonical_id=ent.canonical_id,
                    display_name=ent.display_name,
                    matched_surface=best_surf,
                    edit_distance=best_dist,
                    similarity_score=round(sim, 4),
                )
            )
    hits.sort(key=lambda h: (h.edit_distance, -h.similarity_score, h.canonical_id))
    return hits[:top_k]
