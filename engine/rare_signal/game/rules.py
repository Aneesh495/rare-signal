"""Distinct offline research game rules and deterministic scoring."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.config import ScoringRules
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import CanonicalEntity, PromptInstance


@dataclass(frozen=True)
class AnswerEvaluation:
    """Deterministic grading result for a single submitted answer string."""

    submitted_raw: str
    resolved_canonical_id: str | None
    resolved_display_name: str | None
    accepted: bool
    timed_out: bool
    tier: int  # 0 when invalid/timeout, 1..5 when accepted
    points: int
    depth_metres: int
    is_top_editorial: bool
    reason: str


def grade_submission(
    prompt: PromptInstance,
    submitted_text: str,
    elapsed_seconds: float,
    *,
    entities_by_surface: dict[str, list[CanonicalEntity]],
    entities_by_id: dict[str, CanonicalEntity],
    evaluator: EligibilityEvaluator,
    rules: ScoringRules,
    timer_limit_seconds: float = 25.0,
) -> AnswerEvaluation:
    """Grade one timed answer under Rare Signal offline research rules."""
    if elapsed_seconds > timer_limit_seconds + 0.05:
        return AnswerEvaluation(
            submitted_raw=submitted_text,
            resolved_canonical_id=None,
            resolved_display_name=None,
            accepted=False,
            timed_out=True,
            tier=0,
            points=rules.timeout_points,
            depth_metres=0,
            is_top_editorial=False,
            reason=f"Submission exceeded {timer_limit_seconds:.1f}s clock ({elapsed_seconds:.2f}s)",
        )

    cleaned = submitted_text.strip()
    if not cleaned:
        return AnswerEvaluation(
            submitted_raw=submitted_text,
            resolved_canonical_id=None,
            resolved_display_name=None,
            accepted=False,
            timed_out=False,
            tier=0,
            points=0,
            depth_metres=0,
            is_top_editorial=False,
            reason="Empty answer submitted",
        )

    norm = evaluator.normalizer.normalize(
        cleaned,
        timeframe_start=prompt.dsl_spec.timeframe_start,
        timeframe_end=prompt.dsl_spec.timeframe_end,
    )
    if norm.script_profile.has_confusable_homoglyphs:
        return AnswerEvaluation(
            submitted_raw=submitted_text,
            resolved_canonical_id=None,
            resolved_display_name=None,
            accepted=False,
            timed_out=False,
            tier=0,
            points=0,
            depth_metres=0,
            is_top_editorial=False,
            reason="Rejected mixed-script confusable homoglyph input",
        )

    candidates: list[CanonicalEntity] = []
    for key in (norm.folded, norm.folded_no_article):
        if key:
            for ent in entities_by_surface.get(key, ()):
                if ent not in candidates:
                    candidates.append(ent)

    if norm.obsolete_resolution.matched and norm.obsolete_resolution.entry:
        obs_cid = norm.obsolete_resolution.entry.modern_canonical_id
        obs_ent = entities_by_id.get(obs_cid)
        if obs_ent and obs_ent not in candidates:
            candidates.append(obs_ent)

    if not candidates:
        return AnswerEvaluation(
            submitted_raw=submitted_text,
            resolved_canonical_id=None,
            resolved_display_name=None,
            accepted=False,
            timed_out=False,
            tier=0,
            points=0,
            depth_metres=0,
            is_top_editorial=False,
            reason=f"'{submitted_text}' did not resolve to any entity in the curated registry",
        )

    # Disambiguate colliding aliases by choosing an eligible matching entity first
    chosen: CanonicalEntity | None = None
    for ent in candidates:
        if ent.canonical_id in prompt.expected_answer_ids:
            verdict = evaluator.evaluate(ent, prompt.dsl_spec, matched_surface=cleaned)
            if verdict.is_eligible:
                chosen = ent
                break

    if chosen is None:
        # Check deterministic eligibility even if outside precomputed expected_answer_ids
        for ent in candidates:
            verdict = evaluator.evaluate(ent, prompt.dsl_spec, matched_surface=cleaned)
            if verdict.is_eligible:
                chosen = ent
                break

    if chosen is None:
        first = candidates[0]
        verdict = evaluator.evaluate(first, prompt.dsl_spec, matched_surface=cleaned)
        against = "; ".join(e.summary for e in verdict.evidence_against[:2])
        return AnswerEvaluation(
            submitted_raw=submitted_text,
            resolved_canonical_id=first.canonical_id,
            resolved_display_name=first.display_name,
            accepted=False,
            timed_out=False,
            tier=0,
            points=0,
            depth_metres=0,
            is_top_editorial=False,
            reason=f"Resolved '{first.display_name}' failed eligibility: {against}",
        )

    tier = prompt.tier_assignments.get(chosen.canonical_id, 3)
    tier = max(1, min(rules.tier_count, tier))
    pts = rules.tier_points[tier - 1]
    depth = pts * rules.depth_metres_per_point
    is_top = chosen.canonical_id in prompt.top_editorial_ids or tier == rules.tier_count
    return AnswerEvaluation(
        submitted_raw=submitted_text,
        resolved_canonical_id=chosen.canonical_id,
        resolved_display_name=chosen.display_name,
        accepted=True,
        timed_out=False,
        tier=tier,
        points=pts,
        depth_metres=depth,
        is_top_editorial=is_top,
        reason=f"Accepted as '{chosen.display_name}' ({rules.tier_labels[tier - 1]})",
    )
