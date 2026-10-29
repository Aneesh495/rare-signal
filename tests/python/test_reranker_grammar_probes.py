"""Tests for SemanticDiversityReranker, multilingual grammar cues, adversarial probes, and proof certs."""

from __future__ import annotations

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl import DSLCompiler, detect_multilingual_cues
from rare_signal.eligibility import (
    EligibilityEvaluator,
    issue_proof_certificate,
)
from rare_signal.eval import run_adversarial_probes
from rare_signal.retrieval import SemanticDiversityReranker


def test_mmr_semantic_reranker_balances_relevance_and_diversity() -> None:
    kb = KnowledgeBase.build_curated()
    spec = DSLCompiler().compile("Name a chemical element starting with Y").spec
    candidates = list(kb.by_type.get("chemical_element", ()))
    reranker = SemanticDiversityReranker(mmr_lambda=0.70)
    ranked = reranker.rerank_mmr(candidates, spec, top_k=6)
    assert len(ranked) == 6
    names = {r.display_name for r in ranked}
    assert any(n.startswith("Y") for n in names)


def test_multilingual_grammar_cues() -> None:
    fr = detect_multilingual_cues("Nomme un pays d'Afrique qui commence par B")
    assert fr.detected_language == "fr"
    assert "country" in fr.entity_types
    assert fr.continent == "africa"
    assert fr.starts_with == "b"

    de = detect_multilingual_cues("Nenne ein Land in Europa das mit A endet")
    assert de.detected_language == "de"
    assert "country" in de.entity_types
    assert de.continent == "europe"


def test_adversarial_probes_and_proof_certificate() -> None:
    kb = KnowledgeBase.build_curated()
    report = run_adversarial_probes(kb)
    assert report.all_passed, f"Adversarial probe failures: {report.cases}"

    spec = DSLCompiler().compile("Name a country in Africa starting with M").spec
    ev = EligibilityEvaluator(kb.normalizer)
    mau = kb.by_id["country:mauritania"]
    verdict = ev.evaluate(mau, spec)
    cert = issue_proof_certificate(mau, spec, verdict)
    assert cert.verdict_eligible is True
    assert cert.verify_integrity() is True
