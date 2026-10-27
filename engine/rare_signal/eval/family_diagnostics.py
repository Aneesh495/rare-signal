"""Difficulty stratification, family transfer variance, and valid-pool sparsity diagnostics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import PolicyResponse, PromptInstance


@dataclass(frozen=True)
class PoolBucketStats:
    """Performance metrics grouped by valid-answer pool size bucket."""

    bucket_label: str
    prompt_count: int
    top1_acceptance_rate: float
    top_editorial_hit_rate: float
    mean_expected_points: float
    abstention_rate: float


@dataclass(frozen=True)
class CategoryVarianceSummary:
    """Spread and family-level generalization stability within a single trivia category."""

    category: str
    family_count: int
    prompt_count: int
    mean_top_editorial_rate: float
    family_std_top_editorial: float
    worst_family_id: str
    best_family_id: str


def _pool_bucket_label(size: int) -> str:
    if size == 0:
        return "0_impossible"
    if size <= 3:
        return "1_3_razor_thin"
    if size <= 10:
        return "4_10_tight"
    if size <= 25:
        return "11_25_moderate"
    return "26_plus_open"


def stratify_by_valid_pool_size(
    prompts: Sequence[PromptInstance],
    responses: Sequence[PolicyResponse],
) -> list[PoolBucketStats]:
    """Group prompt-response outcomes by valid answer pool cardinality."""
    buckets: dict[str, list[tuple[PromptInstance, PolicyResponse]]] = {}
    for prompt, resp in zip(prompts, responses):
        label = _pool_bucket_label(len(prompt.expected_answer_ids))
        buckets.setdefault(label, []).append((prompt, resp))

    ordered_labels = [
        "0_impossible",
        "1_3_razor_thin",
        "4_10_tight",
        "11_25_moderate",
        "26_plus_open",
    ]
    out: list[PoolBucketStats] = []
    for label in ordered_labels:
        items = buckets.get(label, [])
        if not items:
            continue
        n = len(items)
        acc = 0
        top_ed = 0
        pts_sum = 0.0
        abstain = 0
        for prompt, resp in items:
            rec = resp.recommended_answer
            if resp.unknown_prediction or rec is None:
                abstain += 1
                continue
            cid = rec.canonical_id
            if cid in prompt.expected_answer_ids:
                acc += 1
                tier = prompt.tier_assignments.get(cid, 1)
                pts_table = (10, 25, 50, 75, 100)
                pts_sum += pts_table[max(0, min(4, tier - 1))]
            if cid in prompt.top_editorial_ids:
                top_ed += 1

        out.append(
            PoolBucketStats(
                bucket_label=label,
                prompt_count=n,
                top1_acceptance_rate=round(acc / n, 4),
                top_editorial_hit_rate=round(top_ed / n, 4),
                mean_expected_points=round(pts_sum / n, 3),
                abstention_rate=round(abstain / n, 4),
            )
        )
    return out


def analyze_category_family_variance(
    prompts: Sequence[PromptInstance],
    responses: Sequence[PolicyResponse],
) -> list[CategoryVarianceSummary]:
    """Compute per-category inter-family dispersion to spot brittle prompt phrasings."""
    by_cat_fam: dict[str, dict[str, list[float]]] = {}
    prompt_counts: dict[str, int] = {}

    for prompt, resp in zip(prompts, responses):
        cat = prompt.category
        prompt_counts[cat] = prompt_counts.get(cat, 0) + 1
        rec = resp.recommended_answer
        hit = 1.0 if (not resp.unknown_prediction and rec is not None and rec.canonical_id in prompt.top_editorial_ids) else 0.0
        by_cat_fam.setdefault(cat, {}).setdefault(prompt.family_id, []).append(hit)

    summaries: list[CategoryVarianceSummary] = []
    for cat in sorted(by_cat_fam):
        fam_scores = {
            fid: (sum(vals) / len(vals)) for fid, vals in by_cat_fam[cat].items() if vals
        }
        if not fam_scores:
            continue
        vals = list(fam_scores.values())
        mean_rate = sum(vals) / len(vals)
        var = sum((v - mean_rate) ** 2 for v in vals) / len(vals)
        std = var ** 0.5
        worst_fid = min(fam_scores, key=lambda k: (fam_scores[k], k))
        best_fid = max(fam_scores, key=lambda k: (fam_scores[k], k))
        summaries.append(
            CategoryVarianceSummary(
                category=cat,
                family_count=len(fam_scores),
                prompt_count=prompt_counts[cat],
                mean_top_editorial_rate=round(mean_rate, 4),
                family_std_top_editorial=round(std, 4),
                worst_family_id=worst_fid,
                best_family_id=best_fid,
            )
        )
    return summaries
