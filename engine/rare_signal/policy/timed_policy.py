"""End-to-end timed decision policy engine combining DSL, retrieval, ranking, and risk gates."""

from __future__ import annotations

from datetime import datetime, timezone
import uuid

import numpy as np

from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.models_types import (
    CandidateProbabilityEstimate,
    EpistemicStatus,
    PolicyRequest,
    PolicyResponse,
)
from rare_signal.policy.objectives import evaluate_policy_utility
from rare_signal.policy.risk_constraints import apply_risk_and_unknown_gate
from rare_signal.probabilistic.baselines import BaselineRanker, ComponentPredictions
from rare_signal.probabilistic.cohort_shift import adjust_tier_distribution_for_cohort
from rare_signal.probabilistic.features import extract_candidate_features
from rare_signal.probabilistic.training import TrainedModelSuite
from rare_signal.probabilistic.uncertainty import compute_credible_interval
from rare_signal.retrieval.scheduler import RetrievalScheduler


class RareSignalPolicyEngine:
    """Serves calibrated candidate rankings and optimal policy picks under time/risk bounds."""

    def __init__(
        self,
        kb: KnowledgeBase,
        config: EngineConfig,
        *,
        suites_by_seed: dict[int, TrainedModelSuite] | None = None,
        scheduler: RetrievalScheduler | None = None,
    ) -> None:
        self.kb = kb
        self.config = config
        self.compiler = DSLCompiler()
        self.scheduler = scheduler or RetrievalScheduler(
            kb, revision_id=config.corpus_revision
        )
        self.suites_by_seed = suites_by_seed or {}
        self.collision_surfaces = {
            r.normalized_surface for r in kb.collision_index.all_collisions()
        }
        name_to_cids: dict[str, set[str]] = {}
        for ent in kb.entities:
            name_to_cids.setdefault(ent.normalized_name, set()).add(ent.canonical_id)
        self._homonym_display_names = {
            norm for norm, cids in name_to_cids.items() if len(cids) > 1
        }

    def _predict_components(
        self,
        model_name: str,
        seed: int,
        features: np.ndarray,
        categories: list[str],
    ) -> ComponentPredictions:
        if model_name in BaselineRanker.SUPPORTED_MODELS:
            return BaselineRanker(model_name).predict(features)

        suite = self.suites_by_seed.get(seed)
        if suite is None and self.suites_by_seed:
            suite = next(iter(self.suites_by_seed.values()))
        if suite is None:
            # Safe fallback to curated_heuristics if no trained suite loaded
            return BaselineRanker("curated_heuristics").predict(features)

        if model_name == "eb_hierarchical":
            return suite.eb_ranker.predict(features, categories)
        if model_name == "ordinal_hierarchical":
            return suite.ordinal_ranker.predict(features, categories)
        if model_name == "calibrated_joint":
            return suite.joint_ranker.predict(features, categories)
        raise ValueError(f"Unsupported model_name '{model_name}'")

    def recommend(self, request: PolicyRequest) -> PolicyResponse:
        comp = self.compiler.compile(request.prompt_text)
        ret = self.scheduler.retrieve(
            comp.spec,
            time_budget_ms=request.time_budget_ms,
            max_candidates=self.config.budget.max_candidates_per_stage,
            use_cache=request.use_cache,
        )
        now_iso = datetime.now(timezone.utc).isoformat()

        if not ret.candidates or not comp.is_valid:
            gate = apply_risk_and_unknown_gate(
                comp.spec,
                (),
                min_p_accepted=request.min_p_accepted,
                contradictions=comp.program.contradictions,
            )
            return PolicyResponse(
                request_id=f"req-{uuid.uuid4().hex[:10]}",
                prompt_text=request.prompt_text,
                dsl_spec=comp.spec,
                objective=request.objective,
                model_name=request.model_name,
                decision_timestamp_utc=now_iso,
                elapsed_ms=ret.elapsed_ms,
                cache_hit=ret.cache_hit,
                unknown_prediction=gate.abstain_unknown,
                unknown_reason=gate.reason,
                candidates=(),
                recommended_answer=None,
                revision_id=self.config.corpus_revision,
                stage_timings_ms=ret.stage_timings_ms,
            )

        pool_size = max(1, sum(1 for c in ret.candidates if c.verdict.is_eligible))
        feat_rows = [
            extract_candidate_features(
                c.entity,
                comp.spec,
                c.verdict,
                pool_size=pool_size,
                is_collision=(c.entity.normalized_name in self.collision_surfaces),
            )
            for c in ret.candidates
        ]
        feat_mat = np.vstack(feat_rows)
        cats = [c.entity.categories[0] if c.entity.categories else "General" for c in ret.candidates]
        preds = self._predict_components(request.model_name, request.seed, feat_mat, cats)

        # Detect homonym display strings among returned candidates to disambiguate identically named entities
        surface_counts: dict[str, int] = {}
        for c in ret.candidates:
            k = c.entity.normalized_name
            surface_counts[k] = surface_counts.get(k, 0) + 1

        estimates: list[CandidateProbabilityEstimate] = []
        seen_cids: set[str] = set()
        for idx, cand in enumerate(ret.candidates):
            if cand.entity.canonical_id in seen_cids:
                continue
            seen_cids.add(cand.entity.canonical_id)
            p_acc = round(float(preds.p_accepted[idx]), 4)
            p_tier = tuple(round(float(x), 4) for x in preds.p_tier_given_accepted[idx])
            # Normalize tuple sum cleanly and apply stated cohort shift
            s_t = sum(p_tier)
            if s_t > 0:
                p_tier = tuple(round(x / s_t, 4) for x in p_tier)
            p_tier = adjust_tier_distribution_for_cohort(
                p_tier, cand.entity.contextual_familiarity, request.cohort_name
            )
            p_top = round(float(preds.p_top_given_accepted[idx]), 4)

            p_acc_ci = compute_credible_interval(p_acc, float(preds.p_accepted_std[idx]))
            p_top_ci = compute_credible_interval(p_top, float(preds.p_top_std[idx]))

            utility, exp_pts, cvar_pts, cohort_rar = evaluate_policy_utility(
                objective=request.objective,
                p_accepted=p_acc,
                p_tier_given_accepted=p_tier,
                p_top_given_accepted=p_top,
                contextual_familiarity=cand.entity.contextual_familiarity,
                cohort_name=request.cohort_name,
                risk_aversion=request.risk_aversion,
                rules=self.config.scoring,
            )

            is_homonym = (
                surface_counts.get(cand.entity.normalized_name, 0) > 1
                or cand.entity.normalized_name in self._homonym_display_names
            )
            exact_str = (
                f"{cand.entity.display_name} ({cand.entity.entity_type.replace('_', ' ')})"
                if is_homonym
                else cand.entity.display_name
            )

            seen_alias_ci: set[str] = set()
            deduped_aliases: list[str] = []
            for a in cand.entity.aliases:
                surf = a.surface.strip()
                ci = surf.casefold()
                if surf and ci not in seen_alias_ci:
                    seen_alias_ci.add(ci)
                    deduped_aliases.append(surf)

            estimates.append(
                CandidateProbabilityEstimate(
                    canonical_id=cand.entity.canonical_id,
                    exact_answer_string=exact_str,
                    matched_surface=cand.matched_surface,
                    aliases=tuple(deduped_aliases),
                    p_accepted=p_acc,
                    p_accepted_ci=p_acc_ci,
                    p_tier_given_accepted=p_tier,
                    p_top_given_accepted=p_top,
                    p_top_ci=p_top_ci,
                    expected_points=exp_pts,
                    expected_depth_metres=int(round(exp_pts * self.config.scoring.depth_metres_per_point)),
                    cvar_points=cvar_pts,
                    cohort_rarity_score=cohort_rar,
                    policy_utility=utility,
                    retrieval_score=cand.fused_score,
                    retrieval_stages=cand.stages,
                    evidence_for=cand.verdict.evidence_for,
                    evidence_against=cand.verdict.evidence_against,
                    decision_timestamp_utc=now_iso,
                    revision_id=self.config.corpus_revision,
                    epistemic_status=EpistemicStatus.CONDITIONAL_ESTIMATE,
                )
            )

        estimates.sort(key=lambda e: (-e.policy_utility, -e.p_accepted, e.canonical_id))
        top_estimates = tuple(estimates[: self.config.budget.max_returned_candidates])

        gate = apply_risk_and_unknown_gate(
            comp.spec,
            top_estimates,
            min_p_accepted=request.min_p_accepted,
            contradictions=comp.program.contradictions,
        )

        return PolicyResponse(
            request_id=f"req-{uuid.uuid4().hex[:10]}",
            prompt_text=request.prompt_text,
            dsl_spec=comp.spec,
            objective=request.objective,
            model_name=request.model_name,
            decision_timestamp_utc=now_iso,
            elapsed_ms=ret.elapsed_ms,
            cache_hit=ret.cache_hit,
            unknown_prediction=gate.abstain_unknown,
            unknown_reason=gate.reason,
            candidates=top_estimates,
            recommended_answer=gate.selected_candidate,
            revision_id=self.config.corpus_revision,
            stage_timings_ms=ret.stage_timings_ms,
        )
