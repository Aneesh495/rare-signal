"""Semantic hint extractor for numeric thresholds, superlatives, and era ranges."""

from __future__ import annotations

from dataclasses import dataclass
import re

_BETWEEN_YEARS_RE = re.compile(r"\bbetween\s+(\d{3,4})\s+and\s+(\d{3,4})\b", re.IGNORECASE)
_ELEV_GT_RE = re.compile(r"\b(?:above|over|higher\s+than)\s+(\d{3,5})\s*(?:m|meters|metres)\b", re.IGNORECASE)
_DEPTH_GT_RE = re.compile(r"\bdeeper\s+than\s+(\d{2,5})\s*(?:m|meters|metres)\b", re.IGNORECASE)


@dataclass(frozen=True)
class SemanticHintBundle:
    """Additional numeric and temporal cues extracted from natural-language trivia prompts."""

    year_range: tuple[int, int] | None
    min_elevation_m: int | None
    min_depth_m: int | None
    superlative_cues: tuple[str, ...]


def extract_semantic_hints(prompt_text: str) -> SemanticHintBundle:
    """Extract numeric ranges, elevation/depth bounds, and superlative phrasing."""
    yr_range: tuple[int, int] | None = None
    m_yr = _BETWEEN_YEARS_RE.search(prompt_text)
    if m_yr:
        y1, y2 = int(m_yr.group(1)), int(m_yr.group(2))
        yr_range = (min(y1, y2), max(y1, y2))

    min_elev: int | None = None
    m_el = _ELEV_GT_RE.search(prompt_text)
    if m_el:
        min_elev = int(m_el.group(1))

    min_depth: int | None = None
    m_dp = _DEPTH_GT_RE.search(prompt_text)
    if m_dp:
        min_depth = int(m_dp.group(1))

    cues: list[str] = []
    low = prompt_text.casefold()
    for word in ("highest", "deepest", "oldest", "longest", "smallest", "largest", "only", "first"):
        if re.search(rf"\b{word}\b", low):
            cues.append(word)

    return SemanticHintBundle(
        year_range=yr_range,
        min_elevation_m=min_elev,
        min_depth_m=min_depth,
        superlative_cues=tuple(cues),
    )
