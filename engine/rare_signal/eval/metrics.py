"""Evaluation metrics for ranking, calibration, uncertainty intervals, and unknown prediction."""

from __future__ import annotations

from dataclasses import dataclass
from math import comb, fsum

import numpy as np

from rare_signal.config import ScoringRules
from rare_signal.models_types import PolicyResponse, PromptInstance
from rare_signal.probabilistic.calibration import compute_ece_and_brier, compute_ordinal_rps
from rare_signal.probabilistic.uncertainty import empirical_interval_coverage


@dataclass(frozen=True)
class ModelEvaluationSummary:
    """Comprehensive evaluation metrics for one model on a prompt partition."""

    model_name: str
    prompts_evaluated: int
    mean_expected_score: float
    mean_realized_score: float
    validity_precision: float
    top_recall_at_1: float
    top_recall_at_3: float
    top_recall_at_5: float
    acceptance_ece: float
    acceptance_brier: float
    ordinal_rps: float
    interval_coverage_90: float
    unknown_prediction_accuracy: float
    per_category_realized_score: dict[str, float]
    top_recall_tie_sensitivity: dict[str, dict[str, float]]
    category_composition: dict


def editorial_cutoff_ties(candidates, relevant, k):
    """Hit-at-k sensitivity for a contiguous equal-utility/acceptance cutoff block.

    Keep the actual policy order outside the block. The uniform expectation
    describes random tie-breaking, not a calibrated probability of correctness.
    """
    if k < 1:
        raise ValueError("k must be positive")
    if not candidates:
        return dict(minimum=0, maximum=0, uniform_expected=0.0)
    k = min(k, len(candidates))
    key = lambda c: (c.policy_utility, c.p_accepted)
    cutoff = key(candidates[k-1])
    lo, hi = k-1, k
    while lo and key(candidates[lo-1]) == cutoff:
        lo -= 1
    while hi < len(candidates) and key(candidates[hi]) == cutoff:
        hi += 1
    if any(c.canonical_id in relevant for c in candidates[:lo]):
        return dict(minimum=1, maximum=1, uniform_expected=1.0)
    takes, count = k-lo, hi-lo
    hits = sum(c.canonical_id in relevant for c in candidates[lo:hi])
    misses = count-hits
    return dict(minimum=int(takes > misses), maximum=int(hits > 0),
                uniform_expected=1.0-comb(misses,takes)/comb(count,takes))


def category_composition(scores):
    """Report prompt-weighted and equal-category scores on observed support.

    Equal weighting standardizes the mixture of supported prompt categories;
    it does not extrapolate to missing categories or change model predictions.
    """
    total = 0
    sums = []
    categories = {}
    means = []
    for category, values in sorted(scores.items()):
        count = len(values)
        subtotal = fsum(values)
        mean = subtotal / count if count else None
        categories[category] = {"support": count, "mean": mean}
        if count:
            total += count
            sums.append(subtotal)
            means.append(mean)
    return {"categories": categories,
            "prompt_weighted_score": fsum(sums) / total if total else None,
            "category_equal_score": fsum(means) / len(means) if means else None,
            "supported_categories": len(means)}


def score_policy_responses(
    model_name: str,
    prompts: list[PromptInstance],
    responses: list[PolicyResponse],
    rules: ScoringRules,
) -> ModelEvaluationSummary:
    """Compute realized score, validity, top recall, calibration, and unknown metrics."""
    if len(prompts) != len(responses):
        raise ValueError("Prompt and response counts must match")
    exp_scores: list[float] = []
    real_scores: list[float] = []
    valid_hits: list[float] = []
    top_at_1: list[float] = []
    top_at_3: list[float] = []
    top_at_5: list[float] = []
    tied = {k: [] for k in (1, 3, 5)}

    p_acc_all: list[float] = []
    y_acc_all: list[float] = []
    p_acc_intervals: list[tuple[float, float]] = []
    p_tier_acc: list[np.ndarray] = []
    y_tier_acc: list[int] = []

    unknown_correct: list[float] = []
    cat_scores: dict[str, list[float]] = {}

    for prompt, resp in zip(prompts, responses, strict=True):
        if prompt.has_zero_valid_answers:
            unknown_correct.append(1.0 if resp.unknown_prediction else 0.0)
            continue
        unknown_correct.append(1.0 if not resp.unknown_prediction else 0.0)

        rec = resp.recommended_answer
        if rec is None:
            exp_scores.append(0.0)
            real_scores.append(0.0)
            valid_hits.append(0.0)
            top_at_1.append(0.0)
            top_at_3.append(0.0)
            top_at_5.append(0.0)
            cat_scores.setdefault(prompt.category, []).append(0.0)
        else:
            exp_scores.append(rec.expected_points)
            is_valid = rec.canonical_id in prompt.expected_answer_ids
            valid_hits.append(1.0 if is_valid else 0.0)
            if is_valid:
                tier = prompt.tier_assignments.get(rec.canonical_id, 3)
                pts = float(rules.tier_points[tier - 1])
            else:
                pts = 0.0
            real_scores.append(pts)
            cat_scores.setdefault(prompt.category, []).append(pts)

            ranked_ids = [c.canonical_id for c in resp.candidates]
            top_set = set(prompt.top_editorial_ids)
            top_at_1.append(1.0 if ranked_ids[:1] and ranked_ids[0] in top_set else 0.0)
            top_at_3.append(1.0 if any(cid in top_set for cid in ranked_ids[:3]) else 0.0)
            top_at_5.append(1.0 if any(cid in top_set for cid in ranked_ids[:5]) else 0.0)

        for k in tied:
            tied[k].append(editorial_cutoff_ties(resp.candidates if rec is not None else (),
                                                  set(prompt.top_editorial_ids), k))

        # Collect candidate-level calibration observations
        for cand in resp.candidates[:12]:
            is_v = 1.0 if cand.canonical_id in prompt.expected_answer_ids else 0.0
            p_acc_all.append(cand.p_accepted)
            y_acc_all.append(is_v)
            p_acc_intervals.append(cand.p_accepted_ci)
            if is_v > 0.5:
                p_tier_acc.append(np.array(cand.p_tier_given_accepted, dtype=np.float64))
                y_tier_acc.append(max(0, min(4, prompt.tier_assignments.get(cand.canonical_id, 3) - 1)))

    p_acc_arr = np.array(p_acc_all, dtype=np.float64)
    y_acc_arr = np.array(y_acc_all, dtype=np.float64)
    ece, brier = compute_ece_and_brier(p_acc_arr, y_acc_arr)
    cov = empirical_interval_coverage(p_acc_intervals, y_acc_arr)
    rps = (
        compute_ordinal_rps(np.vstack(p_tier_acc), np.array(y_tier_acc, dtype=np.int64))
        if p_tier_acc
        else 0.0
    )

    per_cat = {
        cat: round(sum(vals) / max(1, len(vals)), 2)
        for cat, vals in sorted(cat_scores.items())
    }

    return ModelEvaluationSummary(
        model_name=model_name,
        prompts_evaluated=len(prompts),
        mean_expected_score=round(sum(exp_scores) / max(1, len(exp_scores)), 2),
        mean_realized_score=round(sum(real_scores) / max(1, len(real_scores)), 2),
        validity_precision=round(sum(valid_hits) / max(1, len(valid_hits)), 4),
        top_recall_at_1=round(sum(top_at_1) / max(1, len(top_at_1)), 4),
        top_recall_at_3=round(sum(top_at_3) / max(1, len(top_at_3)), 4),
        top_recall_at_5=round(sum(top_at_5) / max(1, len(top_at_5)), 4),
        acceptance_ece=ece,
        acceptance_brier=brier,
        ordinal_rps=rps,
        interval_coverage_90=cov,
        unknown_prediction_accuracy=round(sum(unknown_correct) / max(1, len(unknown_correct)), 4),
        per_category_realized_score=per_cat,
        category_composition=category_composition(cat_scores),
        top_recall_tie_sensitivity={
            str(k): {field: round(sum(item[field] for item in entries)/max(len(entries),1),4)
                     for field in ("minimum","maximum","uniform_expected")}
            for k, entries in tied.items()
        },
    )
