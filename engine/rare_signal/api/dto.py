"""Strict input validation and bounded payload sanitization for API endpoints."""

from __future__ import annotations

from typing import Any

from rare_signal.models_types import (
    AdjudicationAction,
    AdjudicationRole,
    ObjectiveMode,
    PolicyRequest,
)

MAX_PROMPT_CHARS = 512
MAX_ANSWER_CHARS = 160
MAX_RATIONALE_CHARS = 600


def parse_policy_request_dto(payload: dict[str, Any], default_seed: int) -> PolicyRequest:
    """Validate and bound POST /api/recommend payload."""
    raw_prompt = str(payload.get("prompt_text", "")).strip()
    if not raw_prompt:
        raise ValueError("prompt_text is required")
    if len(raw_prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"prompt_text exceeds {MAX_PROMPT_CHARS} characters")

    obj_str = str(payload.get("objective", "expected_points"))
    objective = ObjectiveMode(obj_str)

    risk = float(payload.get("risk_aversion", 0.0))
    if not (0.0 <= risk <= 10.0):
        raise ValueError("risk_aversion must be between 0.0 and 10.0")

    min_p = float(payload.get("min_p_accepted", 0.35))
    if not (0.0 <= min_p <= 1.0):
        raise ValueError("min_p_accepted must be between 0.0 and 1.0")

    budget_ms = float(payload.get("time_budget_ms", 180.0))
    if not (0.1 <= budget_ms <= 5000.0):
        raise ValueError("time_budget_ms must be between 0.1 and 5000.0")

    return PolicyRequest(
        prompt_text=raw_prompt,
        objective=objective,
        risk_aversion=risk,
        min_p_accepted=min_p,
        time_budget_ms=budget_ms,
        cohort_name=str(payload.get("cohort_name", "general_trivia_2026"))[:64],
        use_cache=bool(payload.get("use_cache", True)),
        model_name=str(payload.get("model_name", "calibrated_joint"))[:64],
        seed=int(payload.get("seed", default_seed)),
    )


def parse_adjudication_dto(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate and bound POST /api/adjudicate payload."""
    prompt_id = str(payload.get("prompt_id", "")).strip()
    canonical_id = str(payload.get("canonical_id", "")).strip()
    rationale = str(payload.get("rationale", "")).strip()
    if not prompt_id or not canonical_id:
        raise ValueError("prompt_id and canonical_id are required")
    if not rationale:
        raise ValueError("rationale must be non-empty")
    if len(rationale) > MAX_RATIONALE_CHARS:
        raise ValueError(f"rationale exceeds {MAX_RATIONALE_CHARS} characters")

    role = AdjudicationRole(str(payload.get("actor_role", "curator")))
    action = AdjudicationAction(str(payload.get("action", "accept")))
    new_tier = int(payload["new_tier"]) if payload.get("new_tier") is not None else None
    if new_tier is not None and not (1 <= new_tier <= 5):
        raise ValueError("new_tier must be between 1 and 5")

    return {
        "round_id": payload.get("round_id"),
        "prompt_id": prompt_id,
        "canonical_id": canonical_id,
        "actor_role": role,
        "actor_id": str(payload.get("actor_id", "local-user"))[:64],
        "action": action,
        "rationale": rationale,
        "new_tier": new_tier,
        "target_revert_event_id": payload.get("target_revert_event_id"),
    }
