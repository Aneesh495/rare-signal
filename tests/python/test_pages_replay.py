import pytest
from rare_signal.pages_replay import select_policy


def row(name, probabilities=None):
    return {
        "exact_answer_string": name,
        "p_tier_given_accepted": probabilities or [0.2] * 5,
        "p_accepted": 0.8,
        "p_top_given_accepted": 0.2,
        "expected_points": 3.5,
        "evidence_for": [{"summary": "not selected for publication"}],
    }


def policy(candidates):
    return {
        "objective": "top_tier",
        "model_name": "calibrated_joint",
        "recommended_answer": candidates[0],
        "unknown_prediction": False,
        "candidates": candidates,
    }


def test_subset_preserves_original_rank_and_omits_raw_evidence():
    selected = select_policy(policy([row("Excluded"), row("Mali"), row("Burundi")]))
    assert selected["recommendation"] is None
    assert [entry["rank"] for entry in selected["rows"]] == [2, 3]
    assert [entry["name"] for entry in selected["rows"]] == ["Mali", "Burundi"]
    assert "evidence_for" not in selected["rows"][0]


def test_invalid_probabilities_fail_closed():
    with pytest.raises(AssertionError):
        select_policy(policy([row("Mali", [0.9] * 5)]))


def test_actual_fast_profile_fallback_keeps_country_only_subset():
    from rare_signal.pages_replay import ALLOWED_BY_PROMPT

    allowed = ALLOWED_BY_PROMPT["Name a country ending in ia"]
    selected = select_policy(policy([row("Micronesia"), row("Mali"), row("Algeria")]), allowed)
    assert [entry["rank"] for entry in selected["rows"]] == [1, 3]
    assert selected["recommendation"] == "Micronesia"
