"""BM25F saturation and length-normalization parameter tuner over held-out prompts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity, PromptInstance
from rare_signal.retrieval.bm25_fielded import BM25FIndex


@dataclass(frozen=True)
class FieldedBM25TuningTrial:
    """Validation retrieval score for a single (k1, b) BM25F configuration."""

    k1: float
    b: float
    recall_at_20: float
    mrr: float


def tune_fielded_bm25_weights(
    entities: Sequence[CanonicalEntity],
    val_prompts: Sequence[PromptInstance],
    *,
    grid: Sequence[tuple[float, float]] = (
        (1.2, 0.65),
        (1.4, 0.70),
        (1.6, 0.75),
        (0.9, 0.50),
    ),
) -> list[FieldedBM25TuningTrial]:
    """Grid-search (k1, b) saturation and length-normalization parameters on validation prompts."""
    active_prompts = [p for p in val_prompts if not p.has_zero_valid_answers and p.expected_answer_ids]
    if not active_prompts:
        return []

    trials: list[FieldedBM25TuningTrial] = []
    for k1, b_val in grid:
        idx = BM25FIndex(list(entities), k1=k1, b=b_val)
        hits20 = 0
        rr_sum = 0.0
        for pr in active_prompts:
            expected = set(pr.expected_answer_ids)
            res = idx.query(pr.prompt_text, top_k=20)
            cids = [cid for cid, _ in res]
            if any(c in expected for c in cids):
                hits20 += 1
            for rank, c in enumerate(cids, start=1):
                if c in expected:
                    rr_sum += 1.0 / rank
                    break
        n = len(active_prompts)
        trials.append(
            FieldedBM25TuningTrial(
                k1=k1,
                b=b_val,
                recall_at_20=round(hits20 / n, 4),
                mrr=round(rr_sum / n, 4),
            )
        )
    trials.sort(key=lambda t: (-t.mrr, -t.recall_at_20))
    return trials
