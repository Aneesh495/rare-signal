"""Reciprocal Rank Fusion (RRF) hyperparameter tuner across held-out retrieval queries."""

from __future__ import annotations

import math
from itertools import groupby
from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class RRFTuningExample:
    """Single labeled retrieval query with ranked stage outputs and relevant canonical IDs."""

    query_id: str
    stage_outputs: dict[str, list[tuple[str, float]]]
    relevant_ids: frozenset[str]
    eligible_ids: frozenset[str] = frozenset()


@dataclass(frozen=True)
class RRFConfig:
    """Candidate parameter vector for multi-stage Reciprocal Rank Fusion."""

    rrf_k: float
    stage_weights: tuple[tuple[str, float], ...]
    raw_score_blend: float
    eligibility_bonus: float

    def weight_map(self) -> dict[str, float]:
        return {name: weight for name, weight in self.stage_weights}


@dataclass(frozen=True)
class RRFEvalMetrics:
    """Ranking accuracy metrics achieved under one RRF configuration."""

    config: RRFConfig
    ndcg_at_10: float
    mrr: float
    recall_at_20: float
    eligible_top10_rate: float
    composite_score: float
    tie_expected_mrr_at_20: float = 0.0
    tied_query_count: int = 0


@dataclass(frozen=True)
class RRFTuningResult:
    """Best RRF parameter configuration and top evaluated grid trials."""

    best_trial: RRFEvalMetrics
    baseline_trial: RRFEvalMetrics
    trials_evaluated: int
    top_trials: tuple[RRFEvalMetrics, ...]


def _score_rrf_items(example: RRFTuningExample, config: RRFConfig) -> list[tuple[str, float]]:
    """Retain the fused scores before the deterministic identifier tie break."""
    weights = config.weight_map()
    k_val = max(1.0, config.rrf_k)
    fused: dict[str, float] = {}

    for stage_name, ranked in example.stage_outputs.items():
        w = weights.get(stage_name, 1.0)
        if w <= 0.0:
            continue
        seen: set[str] = set()
        for rank_idx, (cid, raw_score) in enumerate(ranked):
            if cid in seen:
                continue
            seen.add(cid)
            rrf_part = w / (k_val + rank_idx + 1.0)
            raw_clamped = min(1.0, max(0.0, float(raw_score)))
            fused[cid] = fused.get(cid, 0.0) + rrf_part + config.raw_score_blend * w * raw_clamped

    if config.eligibility_bonus != 0.0 and example.eligible_ids:
        for cid in list(fused.keys()):
            if cid in example.eligible_ids:
                fused[cid] += config.eligibility_bonus
            else:
                fused[cid] -= 0.5 * config.eligibility_bonus

    return sorted(fused.items(), key=lambda item: (-item[1], item[0]))


def score_rrf_ranking(example: RRFTuningExample, config: RRFConfig, *, top_k: int = 20) -> list[str]:
    """Rank canonical IDs for one query under a candidate RRF configuration."""
    return [cid for cid, _ in _score_rrf_items(example, config)[:top_k]]


def tie_expected_rr(scored: Sequence[tuple[str, float]], relevant_ids: frozenset[str], cutoff: int) -> float:
    """Expected RR under uniform permutations within exact fused-score ties.

    Only the first tie block containing a relevant item can contribute. The
    recurrence is the probability of drawing no relevant item so far, followed
    by drawing one at the next rank. Keep the full boundary tie block even when
    it crosses the cutoff. The operational ID-based ranking is unchanged.
    """
    offset = 0
    for _, group in groupby(scored, key=lambda item: item[1]):
        items = list(group)
        if offset >= cutoff:
            return 0.0
        hits = sum(cid in relevant_ids for cid, _ in items)
        size = len(items)
        if hits:
            survival = 1.0
            terms = []
            for j in range(min(size, cutoff - offset)):
                remaining = size - j
                terms.append(survival * hits / remaining / (offset + j + 1))
                if remaining == hits:
                    break
                survival *= (remaining - hits) / remaining
            return math.fsum(terms)
        offset += size
    return 0.0


def evaluate_rrf_config(
    examples: Sequence[RRFTuningExample],
    config: RRFConfig,
) -> RRFEvalMetrics:
    """Compute MRR, NDCG@10, Recall@20, and eligibility alignment for an RRF config."""
    if not examples:
        return RRFEvalMetrics(
            config=config,
            ndcg_at_10=0.0,
            mrr=0.0,
            recall_at_20=0.0,
            eligible_top10_rate=0.0,
            composite_score=0.0,
        )

    ndcg_sum = 0.0
    mrr_sum = 0.0
    recall_sum = 0.0
    elig_top10_sum = 0.0
    tie_rr_sum = 0.0
    tied_queries = 0

    for ex in examples:
        scored = _score_rrf_items(ex, config)
        ranked = [cid for cid, _ in scored[:20]]
        rel = ex.relevant_ids
        if not rel:
            continue
        # MRR
        rr = 0.0
        for idx, cid in enumerate(ranked):
            if cid in rel:
                rr = 1.0 / float(idx + 1)
                break
        mrr_sum += rr
        tie_rr_sum += tie_expected_rr(scored, rel, 20)
        tied_queries += any(a[1] == b[1] for a, b in zip(scored[:20], scored[1:21]))

        # NDCG@10 (binary relevance)
        top10 = ranked[:10]
        dcg = 0.0
        for idx, cid in enumerate(top10):
            if cid in rel:
                dcg += 1.0 / math.log2(idx + 2.0)
        ideal_hits = min(10, len(rel))
        idcg = sum(1.0 / math.log2(i + 2.0) for i in range(ideal_hits))
        ndcg_sum += (dcg / idcg) if idcg > 0.0 else 0.0

        # Recall@20
        hits_20 = sum(1 for cid in ranked if cid in rel)
        recall_sum += hits_20 / float(len(rel))

        # Eligible rate in top 10
        if ex.eligible_ids and top10:
            elig_top10_sum += sum(1 for cid in top10 if cid in ex.eligible_ids) / float(len(top10))
        elif top10:
            elig_top10_sum += 1.0

    n = float(len(examples))
    ndcg = ndcg_sum / n
    mrr = mrr_sum / n
    rec = recall_sum / n
    elig_rate = elig_top10_sum / n
    composite = 0.45 * ndcg + 0.30 * mrr + 0.15 * rec + 0.10 * elig_rate

    return RRFEvalMetrics(
        config=config,
        ndcg_at_10=round(ndcg, 6),
        mrr=round(mrr, 6),
        recall_at_20=round(rec, 6),
        eligible_top10_rate=round(elig_rate, 6),
        composite_score=round(composite, 6),
        tie_expected_mrr_at_20=round(tie_rr_sum / n, 6),
        tied_query_count=tied_queries,
    )


def tune_rrf_hyperparameters(
    examples: Sequence[RRFTuningExample],
    *,
    k_candidates: Sequence[float] = (15.0, 30.0, 60.0),
    bounded_join_weights: Sequence[float] = (1.8, 2.4, 3.0),
    bm25_weights: Sequence[float] = (0.8, 1.1, 1.5),
    semantic_weights: Sequence[float] = (0.6, 0.9, 1.2),
    raw_blends: Sequence[float] = (0.10, 0.20),
    eligibility_bonuses: Sequence[float] = (0.45, 0.65),
) -> RRFTuningResult:
    """Grid-search RRF parameters against validation queries with baseline comparison."""
    baseline_cfg = RRFConfig(
        rrf_k=30.0,
        stage_weights=(
            ("bounded_join", 2.4),
            ("bm25", 1.1),
            ("char_ngram", 0.7),
            ("svd_semantic", 0.9),
        ),
        raw_score_blend=0.15,
        eligibility_bonus=0.65,
    )
    baseline_metrics = evaluate_rrf_config(examples, baseline_cfg)

    trials: list[RRFEvalMetrics] = []
    for k_val in k_candidates:
        for bj_w in bounded_join_weights:
            for bm_w in bm25_weights:
                for sem_w in semantic_weights:
                    for blend in raw_blends:
                        for bonus in eligibility_bonuses:
                            cfg = RRFConfig(
                                rrf_k=float(k_val),
                                stage_weights=(
                                    ("bounded_join", float(bj_w)),
                                    ("bm25", float(bm_w)),
                                    ("char_ngram", 0.7),
                                    ("svd_semantic", float(sem_w)),
                                ),
                                raw_score_blend=float(blend),
                                eligibility_bonus=float(bonus),
                            )
                            trials.append(evaluate_rrf_config(examples, cfg))

    ranked_trials = sorted(
        trials,
        key=lambda m: (-m.composite_score, -m.ndcg_at_10, -m.mrr, m.config.rrf_k),
    )
    best = ranked_trials[0] if ranked_trials else baseline_metrics
    return RRFTuningResult(
        best_trial=best,
        baseline_trial=baseline_metrics,
        trials_evaluated=len(ranked_trials),
        top_trials=tuple(ranked_trials[:5]),
    )
