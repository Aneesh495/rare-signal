"""Tests for LSH duplicate detection, Weibull latency survival, DR policy eval, slice audits, and lint."""

from __future__ import annotations

from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.eval import (
    LoggedActionSample,
    evaluate_doubly_robust,
    evaluate_robustness_slices,
)
from rare_signal.game import lint_curated_pack
from rare_signal.normalization import normalize_token_signature, split_compound_tokens
from rare_signal.probabilistic import WeibullLatencySurvivalModel
from rare_signal.retrieval import LSHDuplicateIndex


def test_lsh_duplicate_index_catches_near_duplicates() -> None:
    idx = LSHDuplicateIndex(num_perm=32, bands=8)
    idx.add("a", "Mount Kilimanjaro")
    idx.add("b", "Kilimanjaro Mountain")
    idx.add("c", "Mount Kilimanjaro Peak")
    idx.add("d", "Borneo")
    pairs = idx.find_near_duplicates(threshold=0.55)
    assert any({p.id_a, p.id_b} == {"a", "c"} for p in pairs)
    assert all(p.id_a != "d" and p.id_b != "d" for p in pairs)


def test_weibull_latency_survival_model_and_compound_splitter() -> None:
    surv = WeibullLatencySurvivalModel()
    fast_pick = surv.predict_completion("id1", "Nauru", contextual_familiarity=0.75, elapsed_so_far_s=1.0)
    slow_pick = surv.predict_completion(
        "id2",
        "Sri Jayawardenepura Kotte",
        contextual_familiarity=0.14,
        elapsed_so_far_s=15.0,
        is_ambiguous_prompt=True,
    )
    assert fast_pick.p_complete_before_deadline > slow_pick.p_complete_before_deadline

    assert split_compound_tokens("Jean-Luc Picard", keep_particles=True) == ("jean", "luc", "picard")
    assert normalize_token_signature("Republic of the Congo") == normalize_token_signature("Congo Republic")


def test_counterfactual_dr_slices_and_pack_lint() -> None:
    samples = [
        LoggedActionSample("p1", "a", 0.5, 100.0, "a", 85.0, 85.0),
        LoggedActionSample("p2", "b", 0.5, 25.0, "a", 30.0, 90.0),
        LoggedActionSample("p3", "a", 0.4, 75.0, "a", 70.0, 70.0),
        LoggedActionSample("p4", "c", 0.6, 10.0, "c", 15.0, 80.0),
    ]
    dr = evaluate_doubly_robust(samples)
    assert dr.effective_sample_size > 0
    assert dr.dr_ci_lower <= dr.dr_value <= dr.dr_ci_upper

    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb)
    lint = lint_curated_pack(kb.entities, prompts)
    assert lint.passed, f"Unexpected pack lint errors: {lint.findings}"
    assert len(evaluate_robustness_slices(prompts[:20], [])) == 0
