"""Fine-grained evaluation slicing across language, ambiguity, constraint hop count, and answer length."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import PolicyResponse, PromptInstance


@dataclass(frozen=True)
class SliceMetricRow:
    """Acceptance, Top-Editorial recall, and mean points on a structured prompt slice."""

    slice_name: str
    prompt_count: int
    acceptance_rate: float
    top_editorial_rate: float
    mean_points: float
    abstention_rate: float


def _score_slice(name: str, pairs: Sequence[tuple[PromptInstance, PolicyResponse]]) -> SliceMetricRow:
    n = len(pairs)
    if n == 0:
        return SliceMetricRow(name, 0, 0.0, 0.0, 0.0, 0.0)
    acc = 0
    top_ed = 0
    pts_sum = 0.0
    abst = 0
    pts_table = (10, 25, 50, 75, 100)
    for pr, resp in pairs:
        rec = resp.recommended_answer
        if resp.unknown_prediction or rec is None:
            abst += 1
            continue
        cid = rec.canonical_id
        if cid in pr.expected_answer_ids:
            acc += 1
            tier = pr.tier_assignments.get(cid, 1)
            pts_sum += pts_table[max(0, min(4, tier - 1))]
        if cid in pr.top_editorial_ids:
            top_ed += 1
    return SliceMetricRow(
        slice_name=name,
        prompt_count=n,
        acceptance_rate=round(acc / n, 4),
        top_editorial_rate=round(top_ed / n, 4),
        mean_points=round(pts_sum / n, 3),
        abstention_rate=round(abst / n, 4),
    )


def evaluate_robustness_slices(
    prompts: Sequence[PromptInstance],
    responses: Sequence[PolicyResponse],
) -> list[SliceMetricRow]:
    """Slice evaluation outcomes by constraint count, multilingual status, and ambiguity."""
    paired = list(zip(prompts, responses))
    buckets: dict[str, list[tuple[PromptInstance, PolicyResponse]]] = {
        "single_qualifier": [],
        "multi_qualifier": [],
        "multilingual": [],
        "ambiguous_prompts": [],
        "zero_valid_traps": [],
    }
    for pr, resp in paired:
        q_count = len(pr.dsl_spec.qualifiers)
        if q_count <= 1:
            buckets["single_qualifier"].append((pr, resp))
        else:
            buckets["multi_qualifier"].append((pr, resp))
        if pr.is_multilingual_challenge or pr.language != "en":
            buckets["multilingual"].append((pr, resp))
        if pr.is_ambiguous:
            buckets["ambiguous_prompts"].append((pr, resp))
        if pr.has_zero_valid_answers:
            buckets["zero_valid_traps"].append((pr, resp))

    return [_score_slice(k, v) for k, v in buckets.items() if v]
