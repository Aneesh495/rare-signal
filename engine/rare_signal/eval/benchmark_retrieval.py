"""Retrieval benchmark measuring recall@K, MRR, and cached vs uncached latency."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import time

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.models_types import PromptInstance
from rare_signal.retrieval.scheduler import RetrievalScheduler


@dataclass(frozen=True)
class RetrievalBenchmarkReport:
    """Measured retrieval quality, cache speedup, and time-budget degradation metrics."""

    prompts_benchmarked: int
    recall_at_5: float
    recall_at_20: float
    mean_reciprocal_rank: float
    uncached_p50_ms: float
    uncached_p95_ms: float
    cached_p50_ms: float
    cached_p95_ms: float
    cache_speedup_ratio: float
    tight_budget_recall_at_20: float
    cache_entries_after: int
    cache_bytes_after: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def run_retrieval_benchmark(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    *,
    limit: int = 80,
) -> RetrievalBenchmarkReport:
    """Benchmark uncached, cached, and tight-budget retrieval across test/val prompts."""
    scheduler = RetrievalScheduler(kb)
    sample = [p for p in prompts if not p.has_zero_valid_answers and p.expected_answer_ids][:limit]

    rec5: list[float] = []
    rec20: list[float] = []
    mrrs: list[float] = []
    uncached_lat: list[float] = []
    cached_lat: list[float] = []
    tight_rec20: list[float] = []

    for p in sample:
        gold = set(p.expected_answer_ids)
        t0 = time.perf_counter()
        res_uncached = scheduler.retrieve(p.dsl_spec, time_budget_ms=180.0, use_cache=True)
        uncached_lat.append((time.perf_counter() - t0) * 1000.0)

        ids = [c.entity.canonical_id for c in res_uncached.candidates]
        rec5.append(len(set(ids[:5]) & gold) / max(1, min(5, len(gold))))
        rec20.append(len(set(ids[:20]) & gold) / max(1, min(20, len(gold))))

        rr = 0.0
        for rank, cid in enumerate(ids, start=1):
            if cid in gold:
                rr = 1.0 / rank
                break
        mrrs.append(rr)

        # Cached replay
        t1 = time.perf_counter()
        res_cached = scheduler.retrieve(p.dsl_spec, time_budget_ms=180.0, use_cache=True)
        cached_lat.append((time.perf_counter() - t1) * 1000.0)
        assert res_cached.cache_hit is True

        # Tight budget probe
        res_tight = scheduler.retrieve(p.dsl_spec, time_budget_ms=1.0, use_cache=False)
        t_ids = [c.entity.canonical_id for c in res_tight.candidates]
        tight_rec20.append(len(set(t_ids[:20]) & gold) / max(1, min(20, len(gold))))

    u_p50 = float(np.percentile(uncached_lat, 50)) if uncached_lat else 0.0
    u_p95 = float(np.percentile(uncached_lat, 95)) if uncached_lat else 0.0
    c_p50 = float(np.percentile(cached_lat, 50)) if cached_lat else 0.001
    c_p95 = float(np.percentile(cached_lat, 95)) if cached_lat else 0.001
    stats = scheduler.cache.stats()

    return RetrievalBenchmarkReport(
        prompts_benchmarked=len(sample),
        recall_at_5=round(sum(rec5) / max(1, len(rec5)), 4),
        recall_at_20=round(sum(rec20) / max(1, len(rec20)), 4),
        mean_reciprocal_rank=round(sum(mrrs) / max(1, len(mrrs)), 4),
        uncached_p50_ms=round(u_p50, 3),
        uncached_p95_ms=round(u_p95, 3),
        cached_p50_ms=round(c_p50, 3),
        cached_p95_ms=round(c_p95, 3),
        cache_speedup_ratio=round(u_p50 / max(1e-4, c_p50), 2),
        tight_budget_recall_at_20=round(sum(tight_rec20) / max(1, len(tight_rec20)), 4),
        cache_entries_after=stats.entries,
        cache_bytes_after=stats.total_bytes,
    )
