"""Tests for InvertedAttributeIndex, AliasResolutionGraph, ReplayAuditor, and TimedRiskBudgetAllocator."""

from __future__ import annotations

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.game import ReplayAuditor
from rare_signal.policy import TimedRiskBudgetAllocator
from rare_signal.retrieval import AliasResolutionGraph, InvertedAttributeIndex


def test_inverted_attribute_index_prunes_accurately() -> None:
    kb = KnowledgeBase.build_curated()
    idx = InvertedAttributeIndex(kb)
    spec = DSLCompiler().compile("Name a chemical element starting with Y").spec
    hits, trace = idx.query_with_trace(spec, limit=50)
    names = {h.display_name for h in hits}
    assert "Yttrium" in names or "Ytterbium" in names
    assert trace.final_pool <= trace.initial_pool
    assert len(trace.clause_steps) >= 2


def test_alias_resolution_graph_detects_collisions_and_redirects() -> None:
    kb = KnowledgeBase.build_curated()
    graph = AliasResolutionGraph(kb)
    collisions = graph.list_collisions(limit=2000)
    assert any(surf == "quetzal" for surf, _ in collisions)
    qrep = graph.resolve_surface("Quetzal")
    assert qrep.is_ambiguous
    assert len(qrep.matched_entities) >= 2
    assert graph.share_canonical_identity("Siam", "Thailand")


def test_replay_auditor_catches_violations_and_validates_clean_round() -> None:
    auditor = ReplayAuditor()
    clean = auditor.audit_round_payload(
        {
            "session_id": "s1",
            "blind_mode": True,
            "depth_meters": 1750,
            "submissions": [
                {"elapsed_seconds": 8.0, "points": 100, "accepted": True, "timed_out": False, "revealed_before_commit": False},
                {"elapsed_seconds": 12.0, "points": 75, "accepted": True, "timed_out": False, "revealed_before_commit": False},
                {"elapsed_seconds": 25.0, "points": 0, "accepted": False, "timed_out": True, "revealed_before_commit": False},
            ],
            "adjudications": [{"role": "curator", "action": "override_tier"}],
        }
    )
    assert clean.passed
    assert clean.expected_depth_meters == 1750

    dirty = auditor.audit_round_payload(
        {
            "session_id": "s2",
            "blind_mode": True,
            "depth_meters": 2000,
            "submissions": [
                {"elapsed_seconds": 26.2, "points": 100, "accepted": True, "timed_out": True, "revealed_before_commit": True},
            ],
            "adjudications": [{"role": "auditor", "action": "override_tier"}],
        }
    )
    assert not dirty.passed
    codes = {v.code for v in dirty.violations}
    assert "TIMEOUT_SCORE_VIOLATION" in codes
    assert "BLIND_LEAK_VIOLATION" in codes
    assert "SCORE_CONSERVATION_MISMATCH" in codes
    assert "ADJUDICATION_ROLE_VIOLATION" in codes


def test_timed_risk_budget_degrades_gracefully_near_deadline() -> None:
    alloc = TimedRiskBudgetAllocator()
    normal = alloc.allocate_prompt_budget("p1", elapsed_in_prompt_ms=2500.0, estimated_pool_size=220, is_ambiguous=True)
    assert not normal.degraded_mode
    assert normal.retrieval_ms > normal.dsl_parse_ms

    tight = alloc.allocate_prompt_budget("p2", elapsed_in_prompt_ms=23950.0, estimated_pool_size=220, is_ambiguous=True)
    assert tight.degraded_mode
