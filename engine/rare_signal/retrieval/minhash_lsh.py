"""MinHash signature and Locality-Sensitive Hashing (LSH) near-duplicate entity/prompt detector."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Sequence

from rare_signal.normalization.unicode_fold import fold_unicode


def _shingles(text: str, *, k: int = 3) -> set[str]:
    norm = fold_unicode(text).replace(" ", "_")
    if len(norm) < k:
        return {norm} if norm else set()
    return {norm[i : i + k] for i in range(len(norm) - k + 1)}


def compute_minhash_signature(text: str, *, num_perm: int = 32) -> tuple[int, ...]:
    """Compute a deterministic salted MinHash signature over character k-shingles."""
    shingles = _shingles(text)
    if not shingles:
        return (0,) * num_perm
    sig: list[int] = []
    for perm_idx in range(num_perm):
        salt = f"rs_mh_{perm_idx}:".encode("utf-8")
        min_val = None
        for sh in shingles:
            h = int.from_bytes(hashlib.blake2b(salt + sh.encode("utf-8"), digest_size=8).digest(), "big")
            if min_val is None or h < min_val:
                min_val = h
        sig.append(min_val or 0)
    return tuple(sig)


def jaccard_minhash_estimate(sig_a: Sequence[int], sig_b: Sequence[int]) -> float:
    """Estimate Jaccard similarity from two aligned MinHash signatures."""
    if not sig_a or len(sig_a) != len(sig_b):
        return 0.0
    matches = sum(1 for a, b in zip(sig_a, sig_b) if a == b)
    return round(matches / len(sig_a), 4)


@dataclass(frozen=True)
class NearDuplicatePair:
    """Pair of distinct records exhibiting high lexical shingle overlap."""

    id_a: str
    id_b: str
    surface_a: str
    surface_b: str
    estimated_jaccard: float


class LSHDuplicateIndex:
    """Banded Locality-Sensitive Hashing index to catch near-duplicate surfaces."""

    def __init__(self, *, num_perm: int = 32, bands: int = 8) -> None:
        if num_perm % bands != 0:
            raise ValueError("num_perm must be divisible by bands")
        self.num_perm = num_perm
        self.bands = bands
        self.rows_per_band = num_perm // bands
        self._signatures: dict[str, tuple[str, tuple[int, ...]]] = {}
        self._buckets: dict[tuple[int, tuple[int, ...]], list[str]] = {}

    def add(self, item_id: str, surface: str) -> None:
        sig = compute_minhash_signature(surface, num_perm=self.num_perm)
        self._signatures[item_id] = (surface, sig)
        for b in range(self.bands):
            start = b * self.rows_per_band
            band_key = (b, sig[start : start + self.rows_per_band])
            self._buckets.setdefault(band_key, []).append(item_id)

    def find_near_duplicates(self, *, threshold: float = 0.70, limit: int = 40) -> list[NearDuplicatePair]:
        """Return candidate near-duplicate pairs exceeding Jaccard threshold."""
        seen_pairs: set[tuple[str, str]] = set()
        results: list[NearDuplicatePair] = []
        for ids in self._buckets.values():
            if len(ids) < 2:
                continue
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    a, b = sorted((ids[i], ids[j]))
                    if (a, b) in seen_pairs:
                        continue
                    seen_pairs.add((a, b))
                    surf_a, sig_a = self._signatures[a]
                    surf_b, sig_b = self._signatures[b]
                    sim = jaccard_minhash_estimate(sig_a, sig_b)
                    if sim >= threshold:
                        results.append(
                            NearDuplicatePair(
                                id_a=a,
                                id_b=b,
                                surface_a=surf_a,
                                surface_b=surf_b,
                                estimated_jaccard=sim,
                            )
                        )
        results.sort(key=lambda r: (-r.estimated_jaccard, r.id_a, r.id_b))
        return results[:limit]
