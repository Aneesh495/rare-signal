"""Ambiguity hypothesis analysis and disambiguation scoring for multi-parse prompts."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.dsl.ast_nodes import DSLProgram, ParseCandidate


@dataclass(frozen=True)
class AmbiguityAssessment:
    """Quantifies parse ambiguity entropy and recommends disambiguation strategy."""

    is_ambiguous: bool
    hypothesis_count: int
    entropy_bits: float
    primary_rule_id: str
    alternative_types: tuple[str, ...]
    recommendation: str


def assess_prompt_ambiguity(program: DSLProgram) -> AmbiguityAssessment:
    """Compute ambiguity entropy across primary and alternative ParseCandidates."""
    hyps: list[ParseCandidate] = [program.primary, *program.alternatives]
    weights = [max(1e-4, h.total_weight) for h in hyps]
    total = sum(weights)
    probs = [w / total for w in weights]

    import math

    entropy = -sum(p * math.log2(p) for p in probs if p > 0.0)
    alt_types = tuple(
        t.entity_type
        for alt in program.alternatives
        for t in alt.types
    )
    is_amb = len(hyps) > 1 or len(program.primary.notes) > 0
    if not is_amb:
        rec = "Unambiguous typed parse; execute primary constraints."
    elif alt_types:
        rec = (
            f"Prompt allows multiple entity types ({', '.join(alt_types)}); "
            "retrieve union and rank with type-specific priors."
        )
    else:
        rec = "Open or under-specified entity type; broaden retrieval across all curated types."

    return AmbiguityAssessment(
        is_ambiguous=is_amb,
        hypothesis_count=len(hyps),
        entropy_bits=round(entropy, 4),
        primary_rule_id=program.primary.grammar_rule_id,
        alternative_types=alt_types,
        recommendation=rec,
    )
