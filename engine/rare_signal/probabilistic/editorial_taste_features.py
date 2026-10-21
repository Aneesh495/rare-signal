"""Domain-aware editorial taste decomposition ("fun factor") for rare-signal ranking.

Separates pure statistical obscurity from qualities that human trivia editors
reward as Top Editorial Tier answers: phonological memorability, semantic surprise
among valid candidates, geographic/temporal distinctiveness, and false-friend traps.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from rare_signal.models_types import CanonicalEntity, PromptInstance
from rare_signal.normalization.unicode_fold import fold_unicode

_VOWELS = frozenset("aeiouy")


@dataclass(frozen=True)
class EditorialTasteBreakdown:
    """Interpretable sub-scores explaining why an entity is or is not editorially rewarding."""

    canonical_id: str
    phonological_cadence: float
    lexical_distinctiveness: float
    sweet_spot_proximity: float
    metadata_richness: float
    over_obscure_penalty: float
    false_friend_trap_risk: float
    composite_taste_score: float


def compute_phonological_cadence(surface: str) -> float:
    """Score rhythmic syllable alternation and consonant-vowel balance on [0, 1]."""
    norm = fold_unicode(surface)
    alpha = [ch for ch in norm if ch.isalpha()]
    if len(alpha) < 3:
        return 0.25

    transitions = 0
    vowel_count = 0
    for idx, ch in enumerate(alpha):
        is_v = ch in _VOWELS
        if is_v:
            vowel_count += 1
        if idx > 0 and (alpha[idx - 1] in _VOWELS) != is_v:
            transitions += 1

    transition_rate = transitions / max(1, len(alpha) - 1)
    vowel_ratio = vowel_count / len(alpha)
    unique_ratio = len(set(alpha)) / len(alpha)
    # Ideal human-memorable answer balances transition rhythm (~0.7) and ~0.4 vowels
    rhythm = max(0.0, 1.0 - abs(transition_rate - 0.72) * 1.4)
    balance = max(0.0, 1.0 - abs(vowel_ratio - 0.40) * 2.0)
    score = 0.45 * rhythm + 0.30 * balance + 0.25 * min(1.0, unique_ratio * 1.15)
    return round(max(0.0, min(1.0, score)), 6)


def compute_lexical_distinctiveness(entity: CanonicalEntity) -> float:
    """Reward evocative, non-generic single-word or concise multi-word surfaces."""
    words = [w for w in entity.normalized_name.split() if w]
    if not words:
        return 0.0
    char_len = len(entity.normalized_name.replace(" ", ""))
    # Crisp length sweet spot (6..14 letters) scores highest editorially
    len_score = math.exp(-((char_len - 9.0) ** 2) / (2.0 * 4.5**2))
    # Fewer generic filler tokens -> cleaner trivia surface
    generic_penalty = sum(1 for w in words if w in {"new", "south", "north", "great", "little", "saint", "the"})
    pen = min(0.35, 0.14 * generic_penalty)
    rare_letters = sum(1 for ch in entity.normalized_name if ch in {"q", "x", "z", "j", "k", "v"})
    rare_bonus = min(0.22, 0.08 * rare_letters)
    return round(max(0.0, min(1.0, 0.78 * len_score + rare_bonus - pen)), 6)


def compute_metadata_richness(entity: CanonicalEntity) -> float:
    """Estimate narrative anchor richness from structured attributes and verifiable aliases."""
    attr_score = min(1.0, len(entity.attributes) / 4.0)
    alias_diversity = min(1.0, len({a.language for a in entity.aliases}) / 3.0)
    clean_aliases = min(1.0, sum(1 for a in entity.aliases if not a.is_obsolete) / 3.0)
    return round(0.45 * attr_score + 0.30 * alias_diversity + 0.25 * clean_aliases, 6)


def analyze_editorial_taste(
    entity: CanonicalEntity,
    prompt: PromptInstance,
    *,
    is_collision: bool = False,
) -> EditorialTasteBreakdown:
    """Decompose an entity's editorial taste profile for a prompt context."""
    cadence = compute_phonological_cadence(entity.display_name)
    distinct = compute_lexical_distinctiveness(entity)
    richness = compute_metadata_richness(entity)

    # Sweet-spot editorial recognition: neither chalky (fam > 0.78) nor ungrounded noise (fam < 0.05)
    fam = entity.contextual_familiarity
    sweet = math.exp(-((fam - 0.25) ** 2) / (2.0 * 0.16**2))
    over_obscure = max(0.0, (0.09 - fam) / 0.09) if fam < 0.09 else 0.0

    # Trap risk rises when alias collisions exist or archaic obsolete names dominate
    has_obsolete = any(a.is_obsolete for a in entity.aliases)
    trap_risk = 0.0
    if is_collision:
        trap_risk += 0.45
    if has_obsolete:
        trap_risk += 0.25
    if entity.corpus_frequency_pmw < 0.08:
        trap_risk += 0.20
    trap_risk = min(1.0, trap_risk)

    # Multi-qualifier prompts boost narrative metadata richness slightly
    is_multi_hop = len(prompt.dsl_spec.qualifiers) >= 2
    cat_weight = 0.24 if is_multi_hop else 0.18
    composite = (
        0.30 * sweet
        + 0.24 * entity.editorial_memorability
        + 0.18 * cadence
        + 0.14 * distinct
        + cat_weight * richness
        - 0.28 * over_obscure
        - 0.22 * trap_risk
    )
    composite_clamped = max(0.0, min(1.0, composite))
    return EditorialTasteBreakdown(
        canonical_id=entity.canonical_id,
        phonological_cadence=cadence,
        lexical_distinctiveness=distinct,
        sweet_spot_proximity=round(sweet, 6),
        metadata_richness=richness,
        over_obscure_penalty=round(over_obscure, 6),
        false_friend_trap_risk=round(trap_risk, 6),
        composite_taste_score=round(composite_clamped, 6),
    )


def rank_by_editorial_taste(
    entities: list[CanonicalEntity],
    prompt: PromptInstance,
    *,
    collision_ids: set[str] | None = None,
) -> list[EditorialTasteBreakdown]:
    """Score and sort candidate entities descending by composite editorial taste."""
    cids = collision_ids or set()
    items = [
        analyze_editorial_taste(ent, prompt, is_collision=(ent.canonical_id in cids))
        for ent in entities
    ]
    items.sort(key=lambda b: (-b.composite_taste_score, b.canonical_id))
    return items
