"""Adversarial stress suite: multilingual prompts, homoglyphs, obsolete names, contradictions."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.game.rules import grade_submission
from rare_signal.models_types import ObjectiveMode, PolicyRequest, PromptInstance
from rare_signal.policy.timed_policy import RareSignalPolicyEngine


@dataclass(frozen=True)
class AdversarialCaseResult:
    """Outcome of a single adversarial challenge test."""

    case_id: str
    description: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class AdversarialSuiteReport:
    """Rollup of all adversarial stress tests."""

    all_passed: bool
    passed_count: int
    total_count: int
    cases: tuple[AdversarialCaseResult, ...]

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["cases"] = [asdict(c) for c in self.cases]
        return d


def run_adversarial_suite(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    engine: RareSignalPolicyEngine,
    config: EngineConfig,
) -> AdversarialSuiteReport:
    """Execute deterministic adversarial tests covering multilingual, homoglyph, and obsolete inputs."""
    cases: list[AdversarialCaseResult] = []
    evaluator = EligibilityEvaluator(kb.normalizer)

    # 1. Contradictory prompt must trigger unknown_prediction=True
    c1 = engine.recommend(
        PolicyRequest(prompt_text="Name a country starting with A and starting with Z")
    )
    cases.append(
        AdversarialCaseResult(
            case_id="adv_contradiction",
            description="Contradictory starts_with A and Z must abstain cleanly",
            passed=(c1.unknown_prediction is True and c1.recommended_answer is None),
            detail=f"unknown={c1.unknown_prediction}, reason={c1.unknown_reason}",
        )
    )

    # 2. Multilingual French prompt must return valid country ending in ia
    c2 = engine.recommend(
        PolicyRequest(prompt_text="Nommer un pays qui se termine par ia", objective=ObjectiveMode.EXPECTED_POINTS)
    )
    ok2 = (
        not c2.unknown_prediction
        and c2.recommended_answer is not None
        and c2.dsl_spec.language == "fr"
        and c2.recommended_answer.exact_answer_string.lower().endswith("ia")
    )
    cases.append(
        AdversarialCaseResult(
            case_id="adv_french_prompt",
            description="French prompt dispatches language='fr' and returns valid '-ia' country",
            passed=ok2,
            detail=f"lang={c2.dsl_spec.language}, pick={c2.recommended_answer.exact_answer_string if c2.recommended_answer else None}",
        )
    )

    # 3. Homoglyph spoofing attack must be rejected by game grader
    sample_p = next(p for p in prompts if p.category == "Astronomy & Space" and not p.has_zero_valid_answers)
    spoof_eval = grade_submission(
        sample_p,
        "M\u0430rs",  # Cyrillic 'a'
        elapsed_seconds=4.0,
        entities_by_surface=kb.by_surface,
        entities_by_id=kb.by_id,
        evaluator=evaluator,
        rules=config.scoring,
    )
    cases.append(
        AdversarialCaseResult(
            case_id="adv_homoglyph_spoof",
            description="Mixed Latin/Cyrillic homoglyph answer rejected cleanly",
            passed=(spoof_eval.accepted is False and "homoglyph" in spoof_eval.reason.lower()),
            detail=spoof_eval.reason,
        )
    )

    # 4. Obsolete name time-bound check: Ceylon valid pre-1972, rejected post-1990
    obs_ok = kb.normalizer.normalize("Ceylon", timeframe_start=1950, timeframe_end=1970)
    obs_bad = kb.normalizer.normalize("Ceylon", timeframe_start=1995, timeframe_end=2020)
    cases.append(
        AdversarialCaseResult(
            case_id="adv_obsolete_timeframe",
            description="Historical alias 'Ceylon' accepted pre-1972 and rejected post-1995",
            passed=(obs_ok.obsolete_resolution.valid_for_timeframe and not obs_bad.obsolete_resolution.valid_for_timeframe),
            detail=f"pre1970={obs_ok.obsolete_resolution.valid_for_timeframe}, post1995={obs_bad.obsolete_resolution.valid_for_timeframe}",
        )
    )

    # 5. Diacritic & punctuation folding in game grading
    country_p = next(
        (p for p in prompts if "country:ivory_coast" in p.expected_answer_ids),
        sample_p,
    )
    diac_eval = grade_submission(
        country_p,
        "Côte d’Ivoire" if "country:ivory_coast" in country_p.expected_answer_ids else kb.by_id[country_p.expected_answer_ids[0]].display_name,
        elapsed_seconds=5.0,
        entities_by_surface=kb.by_surface,
        entities_by_id=kb.by_id,
        evaluator=evaluator,
        rules=config.scoring,
    )
    cases.append(
        AdversarialCaseResult(
            case_id="adv_diacritic_smart_apostrophe",
            description="Unicode diacritic + smart apostrophe accepted deterministically",
            passed=(diac_eval.accepted is True),
            detail=diac_eval.reason,
        )
    )

    passed_c = sum(1 for c in cases if c.passed)
    return AdversarialSuiteReport(
        all_passed=(passed_c == len(cases)),
        passed_count=passed_c,
        total_count=len(cases),
        cases=tuple(cases),
    )
