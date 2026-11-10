"""Tests for corpus export/diff, EM hierarchical shrinkage, seed concordance, streak analytics, and fuzzy recovery."""

from __future__ import annotations

from rare_signal.corpus import (
    KnowledgeBase,
    build_annotated_prompt_pack,
    diff_entity_snapshots,
    diff_prompt_packs,
    export_annotated_pack_jsonl,
    export_entities_csv,
    export_entities_jsonl,
)
from rare_signal.eval import compute_seed_concordance
from rare_signal.game import PromptAttemptLog, analyze_player_mastery
from rare_signal.probabilistic import fit_hierarchical_em
from rare_signal.retrieval import damerau_levenshtein, recover_fuzzy_candidates


def test_corpus_exporter_and_diff_reports(tmp_path) -> None:
    kb = KnowledgeBase.build_curated()
    subset = kb.entities[:100]
    m_jsonl = export_entities_jsonl(subset, tmp_path / "ents.jsonl")
    m_csv = export_entities_csv(subset, tmp_path / "ents.csv")
    assert m_jsonl.record_count == 100
    assert m_csv.record_count == 100
    assert len(m_jsonl.sha256) == 64

    prompts = build_annotated_prompt_pack(kb)
    m_p = export_annotated_pack_jsonl(prompts[:50], tmp_path / "prompts.jsonl")
    assert m_p.record_count == 50

    edelta = diff_entity_snapshots(kb.entities[:80], kb.entities[:100])
    assert len(edelta.added_ids) == 20
    pdelta = diff_prompt_packs(prompts[:40], prompts[:50])
    assert len(pdelta.added_prompts) == 10


def test_em_hierarchical_and_seed_concordance() -> None:
    groups = {
        "Geography": [0.85, 0.88, 0.90, 0.87, 0.91],
        "Science": [0.70, 0.72, 0.75, 0.71, 0.73],
        "TinyNiche": [0.40, 0.45],
    }
    est = fit_hierarchical_em(groups)
    assert est.between_category_var > 0.0
    # TinyNiche (N=2) should shrink more toward grand_mean than Geography (N=5)
    assert est.shrinkage_weights["Geography"] >= est.shrinkage_weights["TinyNiche"]

    stab = compute_seed_concordance(
        101,
        202,
        [["a", "b", "c", "d"], ["x", "y", "z", "w"]],
        [["a", "b", "c", "d"], ["x", "z", "y", "w"]],
    )
    assert stab.top1_agreement_rate == 1.0
    assert stab.mean_kendall_tau > 0.5


def test_player_mastery_and_fuzzy_typo_recovery() -> None:
    logs = [
        PromptAttemptLog("p1", "Geography", True, 5, 100, 7.2, True),
        PromptAttemptLog("p2", "Geography", True, 4, 75, 9.1, False),
        PromptAttemptLog("p3", "Astronomy", False, 0, 0, 25.0, False),
        PromptAttemptLog("p4", "Astronomy", True, 5, 100, 11.4, True),
    ]
    prof = analyze_player_mastery(logs)
    assert prof.longest_valid_streak == 2
    assert prof.strongest_category == "Geography"

    assert damerau_levenshtein("mauritinia", "mauritania") == 1
    assert damerau_levenshtein("ytterbuim", "ytterbium") == 1  # transposition = 1 step
    kb = KnowledgeBase.build_curated()
    hits = recover_fuzzy_candidates("Mauritinia", kb.entities, max_distance=2, top_k=5)
    assert any(h.display_name == "Mauritania" for h in hits)
