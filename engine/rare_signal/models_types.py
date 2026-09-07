"""Core typed domain contracts shared across retrieval, ranking, policy, game, and verification."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class ObjectiveMode(str, Enum):
    """Explicitly separates the three scoring and rarity optimization targets."""

    TOP_TIER = "top_tier"
    EXPECTED_POINTS = "expected_points"
    COHORT_RARITY = "cohort_rarity"


class AdjudicationRole(str, Enum):
    """Role-based authority for answer adjudication and reversible overrides."""

    CURATOR = "curator"
    REVIEWER = "reviewer"
    AUDITOR = "auditor"


class AdjudicationAction(str, Enum):
    """Supported reversible adjudication transitions."""

    ACCEPT = "accept"
    REJECT = "reject"
    OVERRIDE_TIER = "override_tier"
    REVERT = "revert"


class ObservationSource(str, Enum):
    """Strictly separates local research game telemetry from external authorized records."""

    LOCAL_RESEARCH_GAME = "local_research_game"
    AUTHORIZED_KRILLION = "authorized_krillion"
    BENCHMARK_ANNOTATION = "benchmark_annotation"


class EpistemicStatus(str, Enum):
    """Distinguishes exact proofs, measured outcomes, conditional estimates, and unknowns."""

    EXACT_PROOF = "exact_proof"
    MEASURED_OUTCOME = "measured_outcome"
    CONDITIONAL_ESTIMATE = "conditional_estimate"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class EvidenceItem:
    """Structured justification supporting or opposing candidate eligibility."""

    rule_id: str
    direction: str  # "for" or "against"
    summary: str
    source_ref: str
    weight: float
    epistemic_status: EpistemicStatus = EpistemicStatus.EXACT_PROOF

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["epistemic_status"] = self.epistemic_status.value
        return payload


@dataclass(frozen=True)
class AliasRecord:
    """Canonicalized alias entry with script, era, and collision metadata."""

    surface: str
    normalized: str
    language: str = "en"
    script: str = "Latin"
    is_obsolete: bool = False
    valid_until_year: int | None = None
    canonical_redirect_surface: str | None = None
    collision_group: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanonicalEntity:
    """Canonical entity record with provenance, lexical priors, and domain attributes."""

    canonical_id: str
    display_name: str
    normalized_name: str
    entity_type: str
    categories: tuple[str, ...]
    aliases: tuple[AliasRecord, ...]
    attributes: dict[str, Any]
    corpus_frequency_pmw: float  # occurrences per million words
    contextual_familiarity: float  # 0.0 (obscure) to 1.0 (universal)
    editorial_memorability: float  # 0.0 to 1.0 (clever/satisfying human answer)
    type_rarity: float  # 0.0 to 1.0
    source_ref: str
    source_license: str
    revision_id: str
    first_attested_year: int | None = None
    last_attested_year: int | None = None
    language: str = "en"

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["aliases"] = [a.to_dict() for a in self.aliases]
        return d


@dataclass(frozen=True)
class ConstraintSpec:
    """Single typed predicate extracted into the Query DSL."""

    field: str
    operator: str
    value: Any
    negated: bool = False
    confidence: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class QueryDSLSpec:
    """Typed structured representation of a trivia prompt."""

    raw_prompt: str
    language: str
    type_constraints: tuple[str, ...]
    qualifiers: tuple[ConstraintSpec, ...]
    timeframe_start: int | None
    timeframe_end: int | None
    set_inclusions: tuple[str, ...]
    set_exclusions: tuple[str, ...]
    answer_format: str
    parse_confidence: float
    grammar_rule_id: str
    ambiguity_notes: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["qualifiers"] = [q.to_dict() for q in self.qualifiers]
        return d


@dataclass(frozen=True)
class AnnotatorJudgment:
    """Single independent annotator evaluation for inter-annotator agreement."""

    annotator_id: str
    accepted: bool
    tier: int  # 1..5 when accepted, 0 when rejected
    is_top_editorial: bool
    rationale: str
    timestamp_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PromptInstance:
    """Annotated prompt instance with family grouping and cohort/volunteered telemetry."""

    prompt_id: str
    family_id: str
    category: str
    prompt_text: str
    language: str
    dsl_spec: QueryDSLSpec
    split: str  # "train", "val", "test", "untouched_holdout"
    revision_id: str
    created_at_utc: str
    expected_answer_ids: tuple[str, ...]
    top_editorial_ids: tuple[str, ...]
    tier_assignments: dict[str, int]  # canonical_id -> tier 1..5
    annotator_judgments: dict[str, tuple[AnnotatorJudgment, ...]]
    cohort_response_counts: dict[str, int]  # representative cohort counts
    volunteered_attempt_counts: dict[str, int]  # biased volunteered attempt counts
    is_ambiguous: bool = False
    is_multilingual_challenge: bool = False
    has_zero_valid_answers: bool = False

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["dsl_spec"] = self.dsl_spec.to_dict()
        d["annotator_judgments"] = {
            k: [j.to_dict() for j in v] for k, v in self.annotator_judgments.items()
        }
        return d


@dataclass(frozen=True)
class CandidateProbabilityEstimate:
    """Calibrated component probabilities, intervals, and provenance for a candidate."""

    canonical_id: str
    exact_answer_string: str
    matched_surface: str
    aliases: tuple[str, ...]
    p_accepted: float
    p_accepted_ci: tuple[float, float]
    p_tier_given_accepted: tuple[float, ...]  # length 5, sums to 1.0
    p_top_given_accepted: float
    p_top_ci: tuple[float, float]
    expected_points: float
    expected_depth_metres: int
    cvar_points: float
    cohort_rarity_score: float
    policy_utility: float
    retrieval_score: float
    retrieval_stages: tuple[str, ...]
    evidence_for: tuple[EvidenceItem, ...]
    evidence_against: tuple[EvidenceItem, ...]
    decision_timestamp_utc: str
    revision_id: str
    epistemic_status: EpistemicStatus = EpistemicStatus.CONDITIONAL_ESTIMATE

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["evidence_for"] = [e.to_dict() for e in self.evidence_for]
        d["evidence_against"] = [e.to_dict() for e in self.evidence_against]
        d["epistemic_status"] = self.epistemic_status.value
        return d


@dataclass(frozen=True)
class PolicyRequest:
    """Parameters governing candidate ranking and time-bounded decision selection."""

    prompt_text: str
    objective: ObjectiveMode = ObjectiveMode.EXPECTED_POINTS
    risk_aversion: float = 0.0  # 0.0 = risk-neutral, >0 penalizes variance/rejection
    min_p_accepted: float = 0.35
    time_budget_ms: float = 180.0
    cohort_name: str = "general_trivia_2026"
    use_cache: bool = True
    model_name: str = "calibrated_joint"
    seed: int = 101


@dataclass(frozen=True)
class PolicyResponse:
    """Complete ranked output returned by the engine for manual or batch prompts."""

    request_id: str
    prompt_text: str
    dsl_spec: QueryDSLSpec
    objective: ObjectiveMode
    model_name: str
    decision_timestamp_utc: str
    elapsed_ms: float
    cache_hit: bool
    unknown_prediction: bool
    unknown_reason: str | None
    candidates: tuple[CandidateProbabilityEstimate, ...]
    recommended_answer: CandidateProbabilityEstimate | None
    revision_id: str
    stage_timings_ms: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["dsl_spec"] = self.dsl_spec.to_dict()
        d["objective"] = self.objective.value
        d["candidates"] = [c.to_dict() for c in self.candidates]
        d["recommended_answer"] = (
            self.recommended_answer.to_dict() if self.recommended_answer else None
        )
        return d
