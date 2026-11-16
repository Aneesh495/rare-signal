"""Deterministic eligibility validation and generative-proposer gating."""

from rare_signal.eligibility.constraint_sat_solver import (
    NarrowedConstraintDomain,
    propagate_dsl_constraints,
)
from rare_signal.eligibility.domain_rules import evaluate_attribute_constraint, evaluate_type_constraint
from rare_signal.eligibility.evaluator import EligibilityEvaluator, EligibilityVerdict
from rare_signal.eligibility.lexical_rules import count_syllables, evaluate_lexical_constraint
from rare_signal.eligibility.proof_certificate import (
    EligibilityProofCertificate,
    compute_certificate_digest,
    issue_proof_certificate,
)
from rare_signal.eligibility.proposer_gate import ProposerCandidate, ProposerEligibilityGate
from rare_signal.eligibility.temporal_rules import evaluate_timeframe

__all__ = [
    "EligibilityEvaluator",
    "EligibilityProofCertificate",
    "EligibilityVerdict",
    "NarrowedConstraintDomain",
    "ProposerCandidate",
    "ProposerEligibilityGate",
    "compute_certificate_digest",
    "count_syllables",
    "evaluate_attribute_constraint",
    "evaluate_lexical_constraint",
    "evaluate_timeframe",
    "evaluate_type_constraint",
    "issue_proof_certificate",
    "propagate_dsl_constraints",
]
