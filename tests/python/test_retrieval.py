"""Unit tests for multi-stage retrieval, SVD embeddings, anytime cache, and budget scheduler."""

from rare_signal.corpus import KnowledgeBase
from rare_signal.dsl import DSLCompiler
from rare_signal.retrieval import AnytimeCache, RetrievalScheduler


def test_retrieval_scheduler_stages_and_cache_hit() -> None:
    kb = KnowledgeBase.build_curated()
    scheduler = RetrievalScheduler(kb)
    compiler = DSLCompiler()
    comp = compiler.compile("Name a landlocked country in Europe ending in a")

    first = scheduler.retrieve(comp.spec, time_budget_ms=250.0, use_cache=True)
    assert first.cache_hit is False
    assert "bounded_join" in first.stages_executed
    eligible_ids = [c.entity.canonical_id for c in first.candidates if c.verdict.is_eligible]
    assert "country:andorra" in eligible_ids
    assert "country:moldova" in eligible_ids
    assert "country:austria" in eligible_ids
    # No duplicate canonical IDs (aliases never double-counted)
    all_ids = [c.entity.canonical_id for c in first.candidates]
    assert len(all_ids) == len(set(all_ids))

    second = scheduler.retrieve(comp.spec, time_budget_ms=250.0, use_cache=True)
    assert second.cache_hit is True
    assert second.stages_executed == ("anytime_cache",)
    assert second.elapsed_ms <= first.elapsed_ms + 1.0


def test_anytime_cache_bounded_eviction_and_revision_invalidation() -> None:
    cache = AnytimeCache(max_entries=2, max_bytes=16384, ttl_seconds=60.0)
    cache.put("k1", "v1", "rev1")
    cache.put("k2", "v2", "rev1")
    assert cache.get("k1", "rev1") == "v1"
    # Inserting k3 must evict k2 (since k1 was recently accessed)
    cache.put("k3", "v3", "rev1")
    assert cache.get("k2", "rev1") is None
    assert cache.get("k1", "rev1") == "v1"
    # Mismatched revision must miss and expire
    assert cache.get("k1", "rev2") is None
    stats = cache.stats()
    assert stats.evictions >= 1
    assert stats.expirations >= 1


def test_autocomplete_and_tight_budget_truncation() -> None:
    kb = KnowledgeBase.build_curated()
    scheduler = RetrievalScheduler(kb)
    ac = scheduler.autocomplete("ouag")
    assert any(cid == "capital:ouagadougou" for cid, _, _ in ac)

    compiler = DSLCompiler()
    comp = compiler.compile("Name a chemical element ending in um")
    # Extremely tight budget triggers budget_exhausted cleanly without crashing
    tight = scheduler.retrieve(comp.spec, time_budget_ms=0.01, use_cache=False)
    assert "bounded_join" in tight.stages_executed
    assert tight.budget_exhausted is True
