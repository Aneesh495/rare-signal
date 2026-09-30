"""Automated failure taxonomy classifying ranking and abstention errors by root cause."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.models_types import PolicyResponse, PromptInstance


@dataclass(frozen=True)
class ErrorTaxonomySummary:
    """Counts and examples across root-cause failure modes."""

    total_evaluated: int
    correct_valid_count: int
    top_tier_hits: int
    parse_miss_count: int
    retrieval_miss_count: int
    eligibility_mismatch_count: int
    editorial_taste_miss_count: int
    false_abstention_count: int
    false_attempt_on_zero_count: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def classify_error_taxonomy(
    prompts: list[PromptInstance],
    responses: list[PolicyResponse],
) -> ErrorTaxonomySummary:
    """Categorize every non-optimal prediction into an actionable root cause."""
    valid_cnt = 0
    top_hits = 0
    parse_miss = 0
    ret_miss = 0
    elig_miss = 0
    taste_miss = 0
    false_abstain = 0
    false_zero = 0

    for p, r in zip(prompts, responses):
        if p.has_zero_valid_answers:
            if not r.unknown_prediction:
                false_zero += 1
            continue

        if r.unknown_prediction or r.recommended_answer is None:
            if r.dsl_spec.parse_confidence < 0.4:
                parse_miss += 1
            elif not r.candidates:
                ret_miss += 1
            else:
                false_abstain += 1
            continue

        rec = r.recommended_answer
        if rec.canonical_id not in p.expected_answer_ids:
            elig_miss += 1
        else:
            valid_cnt += 1
            tier = p.tier_assignments.get(rec.canonical_id, 3)
            if tier == 5 or rec.canonical_id in p.top_editorial_ids:
                top_hits += 1
            else:
                taste_miss += 1

    return ErrorTaxonomySummary(
        total_evaluated=len(prompts),
        correct_valid_count=valid_cnt,
        top_tier_hits=top_hits,
        parse_miss_count=parse_miss,
        retrieval_miss_count=ret_miss,
        eligibility_mismatch_count=elig_miss,
        editorial_taste_miss_count=taste_miss,
        false_abstention_count=false_abstain,
        false_attempt_on_zero_count=false_zero,
    )
