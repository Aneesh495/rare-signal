"""Unified normalization and canonical deduplication entry point."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.normalization.aliases import AliasCollisionIndex, AliasCollisionReport
from rare_signal.normalization.obsolete_names import ObsoleteNameResolver, ObsoleteResolution
from rare_signal.normalization.scripts import ScriptInspector, ScriptProfile
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class NormalizedSurface:
    """Complete normalized surface bundle with script, obsolete, and collision telemetry."""

    raw: str
    folded: str
    folded_no_article: str
    script_profile: ScriptProfile
    obsolete_resolution: ObsoleteResolution
    collision_report: AliasCollisionReport


class CanonicalNormalizer:
    """Normalizes arbitrary user/corpus strings into canonical lookup keys."""

    def __init__(
        self,
        collision_index: AliasCollisionIndex | None = None,
        obsolete_resolver: ObsoleteNameResolver | None = None,
        script_inspector: ScriptInspector | None = None,
    ) -> None:
        self.collisions = collision_index or AliasCollisionIndex()
        self.obsolete = obsolete_resolver or ObsoleteNameResolver()
        self.scripts = script_inspector or ScriptInspector()

    def normalize(
        self,
        raw_text: str,
        *,
        timeframe_start: int | None = None,
        timeframe_end: int | None = None,
        allow_obsolete: bool = True,
    ) -> NormalizedSurface:
        profile = self.scripts.inspect(raw_text)
        latin_basis = (
            profile.transliterated_latin
            if profile.primary_script != "Latin"
            else raw_text
        )
        folded = fold_unicode(latin_basis, strip_leading_article=False, fold_roman=True)
        folded_no_article = fold_unicode(
            latin_basis, strip_leading_article=True, fold_roman=True
        )
        obs = self.obsolete.resolve(
            folded_no_article or folded,
            timeframe_start=timeframe_start,
            timeframe_end=timeframe_end,
            allow_obsolete=allow_obsolete,
        )
        collision = self.collisions.inspect(folded_no_article or folded)
        return NormalizedSurface(
            raw=raw_text,
            folded=folded,
            folded_no_article=folded_no_article,
            script_profile=profile,
            obsolete_resolution=obs,
            collision_report=collision,
        )

    @staticmethod
    def deduplicate_by_canonical_id(items: list[tuple[str, float]]) -> list[tuple[str, float]]:
        """Keep the highest-scoring occurrence per canonical_id to prevent alias double-counting."""
        best: dict[str, float] = {}
        for cid, score in items:
            if cid not in best or score > best[cid]:
                best[cid] = score
        return sorted(best.items(), key=lambda kv: (-kv[1], kv[0]))
