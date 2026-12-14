"""Time- and budget-aware multi-stage retrieval scheduler with anytime cache."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import time

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import QueryDSLSpec
from rare_signal.retrieval.anytime_cache import AnytimeCache
from rare_signal.retrieval.bm25 import BM25Index
from rare_signal.retrieval.bounded_join import BoundedJoinRetriever
from rare_signal.retrieval.fusion import RetrievedCandidate, fuse_retrieval_stages
from rare_signal.retrieval.ngram_index import CharNgramIndex
from rare_signal.retrieval.phonetic_index import PhoneticIndex
from rare_signal.retrieval.svd_semantic import SVDSemanticIndex
from rare_signal.retrieval.trie_autocomplete import PrefixTrieIndex


@dataclass(frozen=True)
class RetrievalResult:
    """Output from the time-bounded multi-stage retrieval scheduler."""

    candidates: tuple[RetrievedCandidate, ...]
    cache_hit: bool
    elapsed_ms: float
    budget_exhausted: bool
    stages_executed: tuple[str, ...]
    stage_timings_ms: dict[str, float]


class RetrievalScheduler:
    """Schedules bounded_join, BM25, char_ngram, and SVD retrieval within time_budget_ms."""

    def __init__(
        self,
        kb: KnowledgeBase,
        *,
        revision_id: str = "rs-corpus-2026.12.05-r1",
        cache: AnytimeCache | None = None,
    ) -> None:
        self.kb = kb
        self.revision_id = revision_id
        self.evaluator = EligibilityEvaluator(kb.normalizer)
        self.bounded_join = BoundedJoinRetriever(kb, self.evaluator)
        self.bm25 = BM25Index(kb.entities)
        self.ngram = CharNgramIndex(kb.entities)
        self.phonetic = PhoneticIndex(kb.entities)
        self.trie = PrefixTrieIndex(kb.entities)
        self.svd = SVDSemanticIndex(kb.entities)
        self.cache = cache or AnytimeCache()

    @staticmethod
    def _cache_key(spec: QueryDSLSpec, max_candidates: int) -> str:
        # Edited DSL can change eligibility without changing the displayed prompt.
        raw = json.dumps(
            [spec.to_dict(), max_candidates], sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def retrieve(
        self,
        spec: QueryDSLSpec,
        *,
        time_budget_ms: float = 180.0,
        max_candidates: int = 80,
        use_cache: bool = True,
    ) -> RetrievalResult:
        t0 = time.perf_counter()
        key = self._cache_key(spec, max_candidates) if use_cache else None
        if key is not None:
            cached = self.cache.get(key, self.revision_id)
            if cached is not None:
                elapsed = round((time.perf_counter() - t0) * 1000.0, 3)
                return RetrievalResult(
                    candidates=cached,
                    cache_hit=True,
                    elapsed_ms=elapsed,
                    budget_exhausted=False,
                    stages_executed=("anytime_cache",),
                    stage_timings_ms={"anytime_cache": elapsed},
                )

        stage_outputs: dict[str, list[tuple[str, float]]] = {}
        stage_timings: dict[str, float] = {}
        stages_run: list[str] = []
        budget_exhausted = False

        def remaining_ms() -> float:
            return time_budget_ms - (time.perf_counter() - t0) * 1000.0

        # Stage 1: Deterministic bounded join (highest precision for typed DSL constraints)
        s1 = time.perf_counter()
        stage_outputs["bounded_join"] = self.bounded_join.query(spec, max_candidates=max_candidates)
        stage_timings["bounded_join"] = round((time.perf_counter() - s1) * 1000.0, 3)
        stages_run.append("bounded_join")

        # Stage 2: BM25 lexical/attribute retrieval if time remains
        if remaining_ms() > 3.0:
            s2 = time.perf_counter()
            stage_outputs["bm25"] = self.bm25.query(spec.raw_prompt, top_k=max_candidates)
            stage_timings["bm25"] = round((time.perf_counter() - s2) * 1000.0, 3)
            stages_run.append("bm25")
        else:
            budget_exhausted = True

        # Stage 3: SVD dense semantic retrieval if time remains
        if remaining_ms() > 3.0:
            s3 = time.perf_counter()
            stage_outputs["svd_semantic"] = self.svd.query(spec.raw_prompt, top_k=max_candidates)
            stage_timings["svd_semantic"] = round((time.perf_counter() - s3) * 1000.0, 3)
            stages_run.append("svd_semantic")
        else:
            budget_exhausted = True

        # Stage 4: Character n-gram surface fallback when prompt contains short hints or few hits
        needs_ngram = not stage_outputs.get("bounded_join") or len(stage_outputs.get("bm25", ())) < 5
        if needs_ngram:
            if remaining_ms() > 3.0:
                s4 = time.perf_counter()
                ngram_hits = self.ngram.query(spec.raw_prompt, top_k=30)
                stage_outputs["char_ngram"] = [(cid, sim) for cid, _, sim in ngram_hits]
                stage_timings["char_ngram"] = round((time.perf_counter() - s4) * 1000.0, 3)
                stages_run.append("char_ngram")
            else:
                # A later, less constrained request should retry the missing stage.
                budget_exhausted = True

        fused = tuple(
            fuse_retrieval_stages(
                self.kb,
                spec,
                stage_outputs,
                evaluator=self.evaluator,
                top_k=max_candidates,
            )
        )
        if key is not None and not budget_exhausted:
            self.cache.put(key, fused, self.revision_id)

        total_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        return RetrievalResult(
            candidates=fused,
            cache_hit=False,
            elapsed_ms=total_ms,
            budget_exhausted=budget_exhausted,
            stages_executed=tuple(stages_run),
            stage_timings_ms=stage_timings,
        )

    def autocomplete(self, prefix: str, *, top_k: int = 8) -> list[tuple[str, str, float]]:
        """Fast Trie prefix + character n-gram + phonetic fallback autocomplete."""
        results: list[tuple[str, str, float]] = []
        seen: set[str] = set()
        for cid, surf in self.trie.prefix_search(prefix, limit=top_k):
            seen.add(cid)
            results.append((cid, surf, 1.0))
        if len(results) < top_k:
            for cid, surf, sim in self.ngram.query(prefix, top_k=top_k):
                if cid not in seen:
                    seen.add(cid)
                    results.append((cid, surf, sim))
        if len(results) < top_k:
            for cid, surf, sc in self.phonetic.query(prefix, top_k=top_k):
                if cid not in seen:
                    seen.add(cid)
                    results.append((cid, surf, round(sc * 0.85, 4)))
        return results[:top_k]
