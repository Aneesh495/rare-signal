"""Offline research game, blind mode, reversible adjudication, and observation isolation."""

from rare_signal.game.adjudication import AdjudicatedState, AdjudicationEvent, AdjudicationLedger
from rare_signal.game.blind_mode import (
    SealedPromptView,
    compute_label_commitment_hash,
    create_sealed_view,
    verify_blind_reveal_order,
)
from rare_signal.game.cohort_simulator import SimulatedCohortOutcome, TriviaCohortSimulator
from rare_signal.game.explanations import RoundPromptExplanation, build_prompt_explanation
from rare_signal.game.observations import ExternalObservation, ObservationRegistry, ObservationSummary
from rare_signal.game.replay_auditor import ReplayAuditReport, ReplayAuditor, ReplayViolation
from rare_signal.game.rules import AnswerEvaluation, grade_submission
from rare_signal.game.session import ActiveRoundState, ResearchGameManager
from rare_signal.game.streak_analytics import (
    PlayerMasteryProfile,
    PromptAttemptLog,
    analyze_player_mastery,
)

__all__ = [
    "ActiveRoundState",
    "AdjudicatedState",
    "AdjudicationEvent",
    "AdjudicationLedger",
    "AnswerEvaluation",
    "ExternalObservation",
    "ObservationRegistry",
    "ObservationSummary",
    "PlayerMasteryProfile",
    "PromptAttemptLog",
    "ReplayAuditReport",
    "ReplayAuditor",
    "ReplayViolation",
    "ResearchGameManager",
    "RoundPromptExplanation",
    "SealedPromptView",
    "SimulatedCohortOutcome",
    "TriviaCohortSimulator",
    "analyze_player_mastery",
    "build_prompt_explanation",
    "compute_label_commitment_hash",
    "create_sealed_view",
    "grade_submission",
    "verify_blind_reveal_order",
]
