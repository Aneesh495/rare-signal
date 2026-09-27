"""Tests for KnowledgeBase, EligibilityEvaluator, ProposerEligibilityGate, and 1,000+ prompt corpus."""

from pathlib import Path

from rare_signal.corpus import (
    KnowledgeBase,
    build_annotated_prompt_pack,
    export_prompts_jsonl,
    import_evaluation_pack_jsonl,
    import_licensed_entity_jsonl,
    load_entities_from_sqlite,
    load_prompts_from_sqlite,
    save_corpus_atomic,
    validate_corpus,
)
from rare_signal.dsl import DSLCompiler
from rare_signal.eligibility import (
    EligibilityEvaluator,
    ProposerCandidate,
    ProposerEligibilityGate,
)


def test_knowledge_base_and_eligibility_proposer_gate() -> None:
    kb = KnowledgeBase.build_curated()
    assert len(kb.entities) >= 350
    assert len(kb.categories()) >= 12

    compiler = DSLCompiler()
    comp = compiler.compile("Name a landlocked country in Africa ending in i")
    evaluator = EligibilityEvaluator(kb.normalizer)
    burundi = kb.by_id["country:burundi"]
    verdict = evaluator.evaluate(burundi, comp.spec)
    assert verdict.is_eligible is True
    assert len(verdict.evidence_for) >= 3

    gate = ProposerEligibilityGate(kb.by_surface, evaluator)
    ok_res = gate.validate(ProposerCandidate("Burundi", "mock_llm", 0.9), comp.spec)
    assert ok_res.accepted_by_gate is True
    bad_res = gate.validate(ProposerCandidate("Wakanda", "mock_llm", 0.99), comp.spec)
    assert bad_res.accepted_by_gate is False


def test_build_and_validate_corpus_over_1000_prompts(tmp_path: Path) -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    report = validate_corpus(kb, prompts, min_prompts=1000, min_categories=8)
    assert report.passed is True, f"Errors: {report.errors}"
    assert report.prompt_count >= 1000
    assert report.category_count >= 10
    assert report.cross_split_family_leaks == 0
    assert report.zero_valid_prompt_count >= 5
    assert report.multilingual_prompt_count >= 20

    db_file = tmp_path / "test_corpus.sqlite"
    save_corpus_atomic(
        db_file,
        kb.entities,
        prompts,
        revision_id="test-rev-1",
        corpus_digest=kb.digest(),
    )
    loaded_ents = load_entities_from_sqlite(db_file)
    loaded_prompts = load_prompts_from_sqlite(db_file)
    assert len(loaded_ents) == len(kb.entities)
    assert len(loaded_prompts) == len(prompts)


def test_snapshot_importer_license_gate_and_pack_roundtrip(tmp_path: Path) -> None:
    snap = tmp_path / "snap.jsonl"
    snap.write_text(
        '{"canonical_id":"mineral:azurite","display_name":"Azurite","entity_type":"mineral","source_license":"CC0-1.0"}\n'
        '{"canonical_id":"bad:1","display_name":"Blocked","entity_type":"mineral","source_license":"ALL-RIGHTS-RESERVED"}\n',
        encoding="utf-8",
    )
    res = import_licensed_entity_jsonl(snap)
    assert res.imported_count == 1
    assert res.rejected_count == 1
    assert res.entities[0].canonical_id == "mineral:azurite"

    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")[:10]
    pack_file = tmp_path / "pack.jsonl"
    stats = export_prompts_jsonl(prompts, pack_file)
    assert stats.prompt_count == 10
    reloaded = import_evaluation_pack_jsonl(pack_file, kb)
    assert len(reloaded) == 10
