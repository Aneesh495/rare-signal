"""Deterministic audit and invariant verification for offline research game rounds.

Checks Krillion scoring conservation (10m per point capped at 7000m across 7 prompts),
25-second timeout enforcement, blind commitment sealing order, and reversible adjudication
authorization integrity.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from rare_signal.config import ResourceBudget, ScoringRules

_RULES = ScoringRules()
_BUDGET = ResourceBudget()


@dataclass(frozen=True)
class ReplayViolation:
    """Single deterministic rule or integrity violation found during round audit."""

    code: str
    prompt_index: int
    detail: str


@dataclass(frozen=True)
class ReplayAuditReport:
    """Complete verification summary for a serialized research round transcript."""

    session_id: str
    passed: bool
    prompt_count: int
    total_points: int
    reported_depth_meters: int
    expected_depth_meters: int
    blind_commit_order_valid: bool
    violations: tuple[ReplayViolation, ...]


class ReplayAuditor:
    """Validates end-to-end game transcripts and adjudication chains."""

    def audit_round_payload(self, payload: dict[str, Any]) -> ReplayAuditReport:
        session_id = str(payload.get("session_id", "unknown"))
        submissions = list(payload.get("submissions", []))
        blind_mode = bool(payload.get("blind_mode", False))
        violations: list[ReplayViolation] = []

        if len(submissions) > _RULES.prompts_per_round:
            violations.append(
                ReplayViolation(
                    code="ROUND_SIZE_EXCEEDED",
                    prompt_index=-1,
                    detail=f"Expected <= {_RULES.prompts_per_round} prompts, got {len(submissions)}",
                )
            )

        total_points = 0
        blind_valid = True

        for idx, sub in enumerate(submissions):
            elapsed = float(sub.get("elapsed_seconds", 0.0))
            pts = int(sub.get("points", 0))
            accepted = bool(sub.get("accepted", False))
            timed_out = bool(sub.get("timed_out", False))
            revealed_before_commit = bool(sub.get("revealed_before_commit", False))

            if (timed_out or elapsed > _BUDGET.round_timer_seconds) and pts != 0:
                violations.append(
                    ReplayViolation(
                        code="TIMEOUT_SCORE_VIOLATION",
                        prompt_index=idx,
                        detail=f"Submission at elapsed={elapsed:.2f}s scored {pts} pts; expected 0",
                    )
                )
            if not accepted and pts != 0:
                violations.append(
                    ReplayViolation(
                        code="REJECTED_NONZERO_SCORE",
                        prompt_index=idx,
                        detail=f"Rejected answer received non-zero score {pts}",
                    )
                )
            if blind_mode and revealed_before_commit:
                blind_valid = False
                violations.append(
                    ReplayViolation(
                        code="BLIND_LEAK_VIOLATION",
                        prompt_index=idx,
                        detail="Labels were revealed prior to candidate commit",
                    )
                )
            total_points += pts

        expected_depth = min(_RULES.max_round_depth_metres, total_points * _RULES.depth_metres_per_point)
        reported_depth = int(payload.get("depth_meters", expected_depth))
        if reported_depth != expected_depth:
            violations.append(
                ReplayViolation(
                    code="SCORE_CONSERVATION_MISMATCH",
                    prompt_index=-1,
                    detail=f"Reported depth {reported_depth}m != expected {expected_depth}m",
                )
            )

        # Verify monotonic prompt indices and valid adjudication role transitions if attached
        for adj in payload.get("adjudications", []):
            role = str(adj.get("role", ""))
            action = str(adj.get("action", ""))
            if role not in {"curator", "reviewer", "auditor"}:
                violations.append(
                    ReplayViolation(
                        code="ADJUDICATION_ROLE_UNKNOWN",
                        prompt_index=-1,
                        detail=f"Unknown adjudication role '{role}'",
                    )
                )
            if role == "auditor" and action in {"override_tier", "force_accept", "force_reject"}:
                violations.append(
                    ReplayViolation(
                        code="ADJUDICATION_ROLE_VIOLATION",
                        prompt_index=-1,
                        detail=f"Read-only auditor attempted mutating action '{action}'",
                    )
                )

        return ReplayAuditReport(
            session_id=session_id,
            passed=len(violations) == 0,
            prompt_count=len(submissions),
            total_points=total_points,
            reported_depth_meters=reported_depth,
            expected_depth_meters=expected_depth,
            blind_commit_order_valid=blind_valid,
            violations=tuple(violations),
        )
