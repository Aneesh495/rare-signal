"""Export a bounded public replay from the actual Rare Signal CLI."""
import hashlib
import json
import math
import pathlib
import subprocess
import sys
import tempfile

ALLOWED_BY_PROMPT = {
    "Name a landlocked country in Africa ending in i": {"Burundi", "Eswatini", "Malawi", "Mali"},
    "Name a country ending in ia": {"Algeria", "Micronesia", "Mauritania", "Saint Lucia"},
}
ALLOWED = ALLOWED_BY_PROMPT["Name a landlocked country in Africa ending in i"]


def select_policy(value, allowed=ALLOWED):
    rows = []
    for rank, candidate in enumerate(value["candidates"], start=1):
        name = candidate["exact_answer_string"]
        if name not in allowed:
            continue
        probabilities = candidate["p_tier_given_accepted"]
        assert len(probabilities) == 5
        assert all(0 <= p <= 1 for p in probabilities)
        assert abs(sum(probabilities) - 1) < 1e-6
        assert 0 <= candidate["p_accepted"] <= 1
        assert 0 <= candidate["p_top_given_accepted"] <= 1
        assert math.isfinite(candidate["expected_points"])
        rows.append({
            "rank": rank,
            "name": name,
            "p_accepted": candidate["p_accepted"],
            "p_top": candidate["p_top_given_accepted"],
            "tiers": probabilities,
            "expected_points": candidate["expected_points"],
        })
    assert rows
    recommended = value["recommended_answer"]
    name = recommended["exact_answer_string"] if recommended else None
    return {
        "objective": value["objective"],
        "model": value["model_name"],
        "recommendation": name if name in allowed else None,
        "unknown_prediction": value["unknown_prediction"],
        "rows": rows,
    }


def capture(source):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, "-m", "rare_signal.cli", "demo", "--profile", "fast", "--out", tmp],
            check=True,
        )
        original = (pathlib.Path(tmp) / "demo_output.json").read_bytes()
    data = json.loads(original)
    prompt = data["prompt"]
    assert prompt["prompt_text"] in ALLOWED_BY_PROMPT
    allowed = ALLOWED_BY_PROMPT[prompt["prompt_text"]]
    assert prompt["category"] == "Geography"
    top = select_policy(data["ranked_top_tier_mode"], allowed)
    expected = select_policy(data["ranked_expected_points_mode"], allowed)
    assert top["objective"] == "top_tier" and expected["objective"] == "expected_points"
    sealed = data["blind_submission_pre_reveal"]
    after = data["post_reveal_round"]
    assert after["completed"] and len(after["prompts"]) == 1
    revealed = after["prompts"][0]
    ev = revealed["evaluation"]
    adj = data["independent_adjudication_event"]
    assert sealed["labels_revealed"] is False and sealed["evaluation"] is None
    assert revealed["labels_revealed"] is True
    assert sealed["sealed_commitment_hash"] == revealed["sealed_commitment_hash"]
    assert sealed["decision_timestamp_utc"] == revealed["decision_timestamp_utc"]
    assert sealed["decision_timestamp_utc"] <= revealed["reveal_timestamp_utc"]
    assert revealed["reveal_timestamp_utc"] <= adj["timestamp_utc"]
    assert ev["resolved_display_name"] in allowed
    assert ev["resolved_canonical_id"] == adj["canonical_id"]
    assert adj["action"] == "override_tier" and adj["new_tier"] == ev["tier"]
    assert ev["accepted"] and not ev["timed_out"]
    assert after["total_points"] == ev["points"]
    assert after["total_depth_metres"] == ev["depth_metres"]
    return {
        "source_commit": source,
        "native_output_sha256": hashlib.sha256(original).hexdigest(),
        "prompt": prompt["prompt_text"],
        "rankings": {"top_tier": top, "expected_points": expected},
        "round": {
            "commitment": sealed["sealed_commitment_hash"],
            "decision": sealed["decision_timestamp_utc"],
            "reveal": revealed["reveal_timestamp_utc"],
            "submitted": ev["resolved_display_name"],
            "elapsed_seconds": 6.4,
            "before_tier": adj["prev_tier"],
            "after_tier": adj["new_tier"],
            "after_points": ev["points"],
            "after_depth_metres": ev["depth_metres"],
            "adjudication": adj["timestamp_utc"],
        },
    }


if __name__ == "__main__":
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    out = pathlib.Path(sys.argv[1])
    out.write_text(json.dumps(capture(source), indent=2, allow_nan=False) + "\n")
