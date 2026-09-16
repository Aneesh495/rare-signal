"""Grouped paraphrase, topic-holdout, and chronological split utilities."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class PartitionedPrompts:
    """Standard grouped splits plus untouched holdout."""

    train: list[PromptInstance]
    val: list[PromptInstance]
    test: list[PromptInstance]
    untouched_holdout: list[PromptInstance]


def partition_by_split(prompts: list[PromptInstance]) -> PartitionedPrompts:
    return PartitionedPrompts(
        train=[p for p in prompts if p.split == "train"],
        val=[p for p in prompts if p.split == "val"],
        test=[p for p in prompts if p.split == "test"],
        untouched_holdout=[p for p in prompts if p.split == "untouched_holdout"],
    )


def build_topic_holdout_split(
    prompts: list[PromptInstance],
    held_out_categories: tuple[str, ...],
) -> tuple[list[PromptInstance], list[PromptInstance]]:
    """Isolate entire categories into a zero-shot topic holdout evaluation set."""
    held = set(held_out_categories)
    in_domain = [p for p in prompts if p.category not in held and p.split in ("train", "val")]
    topic_test = [p for p in prompts if p.category in held]
    return in_domain, topic_test


def build_chronological_split(
    prompts: list[PromptInstance],
    *,
    cutoff_fraction: float = 0.75,
) -> tuple[list[PromptInstance], list[PromptInstance]]:
    """Split prompts chronologically by created_at_utc while keeping paraphrase families intact."""
    family_min_ts: dict[str, str] = {}
    for p in prompts:
        prev = family_min_ts.get(p.family_id)
        if prev is None or p.created_at_utc < prev:
            family_min_ts[p.family_id] = p.created_at_utc

    ordered_fams = [
        fid for fid, _ in sorted(family_min_ts.items(), key=lambda kv: (kv[1], kv[0]))
    ]
    cut_idx = int(round(len(ordered_fams) * cutoff_fraction))
    early_fams = set(ordered_fams[:cut_idx])
    early = [p for p in prompts if p.family_id in early_fams]
    late = [p for p in prompts if p.family_id not in early_fams]
    return early, late
