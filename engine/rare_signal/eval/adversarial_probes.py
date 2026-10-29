"""Adversarial robustness probes for homoglyphs, obsolete aliases, contradictions, and empty sets."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.eligibility.evaluator import EligibilityEvaluator


@dataclass(frozen=True)
class AdversarialProbeCase:
    """Single adversarial probe scenario checking normalization/DSL/eligibility invariants."""

    probe_id: str
    category: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class AdversarialProbeReport:
    """Aggregate pass/fail ledger across adversarial security and robustness checks."""

    total_probes: int
    passed_probes: int
    all_passed: bool
    cases: tuple[AdversarialProbeCase, ...]


def run_adversarial_probes(kb: KnowledgeBase) -> AdversarialProbeReport:
    """Execute deterministic adversarial probes covering spoofs, obsoletes, collisions, and traps."""
    compiler = DSLCompiler()
    evaluator = EligibilityEvaluator(kb.normalizer)
    cases: list[AdversarialProbeCase] = []

    # 1. Cyrillic/Latin mixed-script homoglyph check ("Mаuritania" with Cyrillic 'а')
    spoof = kb.normalizer.normalize("M\u0430uritania")
    cases.append(
        AdversarialProbeCase(
            probe_id="adv_homoglyph_spoof",
            category="unicode_spoof",
            passed=bool(spoof.script_profile.has_confusable_homoglyphs),
            detail=f"folded={spoof.folded}, homoglyphs={spoof.script_profile.has_confusable_homoglyphs}",
        )
    )

    # 2. Obsolete name resolution (Ceylon -> Sri Lanka, Siam -> Thailand)
    obs_ceylon = kb.normalizer.normalize("Ceylon")
    obs_siam = kb.normalizer.normalize("Siam")
    ok_obs = obs_ceylon.obsolete_resolution.matched and obs_siam.obsolete_resolution.matched
    ceylon_mod = obs_ceylon.obsolete_resolution.entry.modern_display_name if obs_ceylon.obsolete_resolution.entry else None
    siam_mod = obs_siam.obsolete_resolution.entry.modern_display_name if obs_siam.obsolete_resolution.entry else None
    cases.append(
        AdversarialProbeCase(
            probe_id="adv_obsolete_country_redirect",
            category="obsolete_aliases",
            passed=ok_obs,
            detail=f"ceylon={ceylon_mod}, siam={siam_mod}",
        )
    )

    # 3. Homonym collision detection ("Quetzal" matches both bird and currency)
    q_norm = kb.normalizer.normalize("Quetzal")
    cases.append(
        AdversarialProbeCase(
            probe_id="adv_homonym_collision_quetzal",
            category="alias_collision",
            passed=q_norm.collision_report.is_collision and len(q_norm.collision_report.candidate_ids) >= 2,
            detail=f"collision_ids={q_norm.collision_report.candidate_ids}",
        )
    )

    # 4. Contradictory DSL numeric constraints ("length_min=10 length_max=4")
    contrad = compiler.compile("type:country length_min=10 length_max=4")
    cases.append(
        AdversarialProbeCase(
            probe_id="adv_contradictory_dsl_bounds",
            category="dsl_contradiction",
            passed=(not contrad.is_valid) or len(contrad.program.contradictions) > 0,
            detail=f"is_valid={contrad.is_valid}, contradictions={contrad.program.contradictions}",
        )
    )

    # 5. Impossible zero-valid country set ("landlocked country in Oceania")
    imp_spec = compiler.compile("Name a landlocked country in Oceania").spec
    imp_matches = [
        e.canonical_id
        for e in kb.by_type.get("country", ())
        if evaluator.evaluate(e, imp_spec).is_eligible
    ]
    cases.append(
        AdversarialProbeCase(
            probe_id="adv_zero_valid_oceania_landlocked",
            category="empty_valid_set",
            passed=(len(imp_matches) == 0),
            detail=f"eligible_count={len(imp_matches)}",
        )
    )

    passed_count = sum(1 for c in cases if c.passed)
    return AdversarialProbeReport(
        total_probes=len(cases),
        passed_probes=passed_count,
        all_passed=(passed_count == len(cases)),
        cases=tuple(cases),
    )
