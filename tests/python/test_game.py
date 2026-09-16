"""Unit tests for research game rules, blind mode, reversible adjudication, and observations."""

import pytest

from rare_signal.config import EngineConfig
from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.game import ResearchGameManager
from rare_signal.models_types import AdjudicationAction, AdjudicationRole


def test_blind_mode_timing_and_reversible_adjudication() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    cfg = EngineConfig.from_repo(profile="fast")
    mgr = ResearchGameManager(kb, prompts, cfg)

    sample = [p for p in prompts if p.category == "Geography" and not p.has_zero_valid_answers][:2]
    rnd = mgr.start_round(blind_mode=True, prompt_ids=[p.prompt_id for p in sample])

    # Premature reveal before decisions must fail
    with pytest.raises(RuntimeError):
        mgr.reveal_round(rnd.round_id)

    p0, p1 = sample[0], sample[1]
    ans0 = kb.by_id[p0.expected_answer_ids[0]].display_name
    sub0 = mgr.submit_answer(rnd.round_id, p0.prompt_id, ans0, elapsed_seconds=4.2)
    assert sub0["labels_revealed"] is False
    assert sub0["evaluation"] is None

    # Timeout on second prompt yields 0 pts upon reveal
    mgr.submit_answer(rnd.round_id, p1.prompt_id, "Any", elapsed_seconds=27.5)

    revealed = mgr.reveal_round(rnd.round_id)
    assert revealed.completed is True
    assert revealed.evaluations[p0.prompt_id].accepted is True
    assert revealed.evaluations[p1.prompt_id].timed_out is True
    assert revealed.evaluations[p1.prompt_id].points == 0

    # Role-based adjudication + reversal
    cid0 = revealed.evaluations[p0.prompt_id].resolved_canonical_id
    assert cid0 is not None
    with pytest.raises(PermissionError):
        # Auditor can only revert, not override tier
        mgr.adjudicate_prompt_answer(
            round_id=rnd.round_id,
            prompt_id=p0.prompt_id,
            canonical_id=cid0,
            actor_role=AdjudicationRole.AUDITOR,
            actor_id="aud-1",
            action=AdjudicationAction.OVERRIDE_TIER,
            rationale="Unauthorized attempt",
            new_tier=5,
        )

    orig_tier = revealed.evaluations[p0.prompt_id].tier
    ev_override = mgr.adjudicate_prompt_answer(
        round_id=rnd.round_id,
        prompt_id=p0.prompt_id,
        canonical_id=cid0,
        actor_role=AdjudicationRole.CURATOR,
        actor_id="cur-1",
        action=AdjudicationAction.OVERRIDE_TIER,
        rationale="Editorial promotion for testing",
        new_tier=5,
    )
    assert revealed.evaluations[p0.prompt_id].tier == 5

    mgr.adjudicate_prompt_answer(
        round_id=rnd.round_id,
        prompt_id=p0.prompt_id,
        canonical_id=cid0,
        actor_role=AdjudicationRole.AUDITOR,
        actor_id="aud-1",
        action=AdjudicationAction.REVERT,
        rationale="Revert editorial test promotion",
        target_revert_event_id=ev_override.event_id,
    )
    assert revealed.evaluations[p0.prompt_id].tier == orig_tier


def test_observation_isolation_keeps_external_unverified() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    cfg = EngineConfig.from_repo(profile="fast")
    mgr = ResearchGameManager(kb, prompts, cfg)

    mgr.observations.record_local_round_score(420)
    mgr.observations.add_authorized_observation(
        prompt_text="Name a country ending in ia",
        submitted_answer="Estonia",
        observed_tier=3,
        observed_points=50,
        is_representative_ground_truth=False,
    )
    summary = mgr.observations.summary()
    assert summary.local_game_rounds == 1
    assert summary.authorized_external_count == 1
    assert summary.official_krillion_accuracy_status == "unverified"
