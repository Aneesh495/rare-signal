"""Corpus and prompt-pack revision diff reporter tracking growth and drift."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity, PromptInstance


@dataclass(frozen=True)
class EntityRevisionDelta:
    """Summarizes changes between two KnowledgeBase snapshots."""

    added_ids: tuple[str, ...]
    removed_ids: tuple[str, ...]
    modified_prior_ids: tuple[str, ...]
    added_alias_surfaces: int
    total_before: int
    total_after: int


@dataclass(frozen=True)
class PromptPackDelta:
    """Summarizes split membership, new families, and valid-set drift across prompt packs."""

    added_prompts: tuple[str, ...]
    removed_prompts: tuple[str, ...]
    split_reassignments: tuple[str, ...]
    valid_pool_shifts: int


def diff_entity_snapshots(
    before: Sequence[CanonicalEntity],
    after: Sequence[CanonicalEntity],
) -> EntityRevisionDelta:
    """Compute exact entity additions, removals, prior changes, and alias expansion."""
    map_b = {e.canonical_id: e for e in before}
    map_a = {e.canonical_id: e for e in after}
    ids_b = set(map_b)
    ids_a = set(map_a)

    added = tuple(sorted(ids_a - ids_b))
    removed = tuple(sorted(ids_b - ids_a))
    modified_priors: list[str] = []
    alias_delta = 0

    for cid in sorted(ids_a & ids_b):
        eb = map_b[cid]
        ea = map_a[cid]
        if (
            abs(eb.corpus_frequency_pmw - ea.corpus_frequency_pmw) > 1e-6
            or abs(eb.contextual_familiarity - ea.contextual_familiarity) > 1e-6
            or abs(eb.editorial_memorability - ea.editorial_memorability) > 1e-6
        ):
            modified_priors.append(cid)
        alias_delta += max(0, len(ea.aliases) - len(eb.aliases))

    for cid in added:
        alias_delta += len(map_a[cid].aliases)

    return EntityRevisionDelta(
        added_ids=added,
        removed_ids=removed,
        modified_prior_ids=tuple(modified_priors),
        added_alias_surfaces=alias_delta,
        total_before=len(before),
        total_after=len(after),
    )


def diff_prompt_packs(
    before: Sequence[PromptInstance],
    after: Sequence[PromptInstance],
) -> PromptPackDelta:
    """Compare two prompt packs and flag any split reassignments (potential leakage risk)."""
    map_b = {p.prompt_id: p for p in before}
    map_a = {p.prompt_id: p for p in after}
    added = tuple(sorted(set(map_a) - set(map_b)))
    removed = tuple(sorted(set(map_b) - set(map_a)))
    reassigned: list[str] = []
    pool_shifts = 0

    for pid in sorted(set(map_a) & set(map_b)):
        pb = map_b[pid]
        pa = map_a[pid]
        if pb.split != pa.split:
            reassigned.append(pid)
        if set(pb.expected_answer_ids) != set(pa.expected_answer_ids):
            pool_shifts += 1

    return PromptPackDelta(
        added_prompts=added,
        removed_prompts=removed,
        split_reassignments=tuple(reassigned),
        valid_pool_shifts=pool_shifts,
    )
