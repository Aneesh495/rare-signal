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


def test_budget_skipped_fallback_does_not_enter_shared_cache(monkeypatch) -> None:
    import rare_signal.retrieval.scheduler as scheduler_module

    scheduler = RetrievalScheduler(KnowledgeBase.build_curated())
    spec = DSLCompiler().compile("Name a landlocked country in Europe ending in a").spec
    clock = [0.0]
    monkeypatch.setattr(scheduler_module.time, "perf_counter", lambda: clock[0])
    monkeypatch.setattr(scheduler.bm25, "query", lambda *args, **kwargs: [])
    original_svd = scheduler.svd.query

    def slower_svd(*args, **kwargs):
        result = original_svd(*args, **kwargs)
        clock[0] += 0.060
        return result

    monkeypatch.setattr(scheduler.svd, "query", slower_svd)
    partial = scheduler.retrieve(spec, time_budget_ms=50)
    assert partial.stages_executed == ("bounded_join", "bm25", "svd_semantic")
    assert partial.budget_exhausted
    assert not partial.cache_hit

    complete = scheduler.retrieve(spec, time_budget_ms=250)
    assert "char_ngram" in complete.stages_executed
    assert not complete.cache_hit
    assert not complete.budget_exhausted
    assert scheduler.retrieve(spec, time_budget_ms=250).cache_hit


def test_cache_distinguishes_edited_constraints_for_same_prompt() -> None:
    from dataclasses import replace

    scheduler = RetrievalScheduler(KnowledgeBase.build_curated())
    spec = DSLCompiler().compile("Name a landlocked country in Europe ending in a").spec
    revised = replace(spec, type_constraints=("chemical_element",))

    original = scheduler.retrieve(spec, time_budget_ms=10_000)
    fresh = scheduler.retrieve(revised, time_budget_ms=10_000, use_cache=False)
    assert fresh.candidates != original.candidates

    edited = scheduler.retrieve(revised, time_budget_ms=10_000)
    assert not edited.cache_hit
    assert edited.candidates == fresh.candidates
    assert scheduler.retrieve(revised, time_budget_ms=10_000).cache_hit
    assert scheduler.retrieve(spec, time_budget_ms=10_000).candidates == original.candidates
