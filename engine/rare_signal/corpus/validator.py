"""Independent corpus integrity, category coverage, and split-isolation validator."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class CorpusValidationReport:
    """Validation metrics confirming Gate 2 corpus and split invariants."""

    passed: bool
    entity_count: int
    prompt_count: int
    category_count: int
    categories: tuple[str, ...]
    split_counts: dict[str, int]
    cross_split_family_leaks: int
    zero_valid_prompt_count: int
    multilingual_prompt_count: int
    ambiguous_prompt_count: int
    errors: tuple[str, ...]


def validate_corpus(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    *,
    min_prompts: int = 1000,
    min_categories: int = 8,
) -> CorpusValidationReport:
    """Verify corpus scale, category diversity, entity referential integrity, and family isolation."""
    errors: list[str] = []
    cats = sorted({p.category for p in prompts})
    split_counts: dict[str, int] = {}
    family_splits: dict[str, set[str]] = {}

    zero_count = 0
    multi_count = 0
    amb_count = 0

    for p in prompts:
        split_counts[p.split] = split_counts.get(p.split, 0) + 1
        family_splits.setdefault(p.family_id, set()).add(p.split)
        if p.has_zero_valid_answers:
            zero_count += 1
        if p.is_multilingual_challenge:
            multi_count += 1
        if p.is_ambiguous:
            amb_count += 1
        for cid in p.expected_answer_ids:
            if cid not in kb.by_id:
                errors.append(f"Prompt {p.prompt_id} references unknown canonical_id {cid}")
                break

    leaks = [fid for fid, splits in family_splits.items() if len(splits) > 1]
    if leaks:
        errors.append(f"Detected {len(leaks)} paraphrase families spanning multiple splits: {leaks[:5]}")
    if len(prompts) < min_prompts:
        errors.append(f"Prompt count {len(prompts)} below required minimum {min_prompts}")
    if len(cats) < min_categories:
        errors.append(f"Category count {len(cats)} below required minimum {min_categories}")

    return CorpusValidationReport(
        passed=(len(errors) == 0),
        entity_count=len(kb.entities),
        prompt_count=len(prompts),
        category_count=len(cats),
        categories=tuple(cats),
        split_counts=split_counts,
        cross_split_family_leaks=len(leaks),
        zero_valid_prompt_count=zero_count,
        multilingual_prompt_count=multi_count,
        ambiguous_prompt_count=amb_count,
        errors=tuple(errors),
    )
