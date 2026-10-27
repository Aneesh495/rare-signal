"""Application state container and typed JSON API handlers for Rare Signal."""

from __future__ import annotations

from dataclasses import asdict
import json
import time
from typing import Any
import uuid

from rare_signal.api.dto import parse_adjudication_dto, parse_policy_request_dto
from rare_signal.api.middleware import ApiTelemetryCollector, TokenBucketLimiter
from rare_signal.api.routes_extended import (
    handle_compare_objectives,
    handle_constraint_matrix,
    handle_disambiguate_surface,
    handle_entity_lookup,
    handle_tournament,
)
from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.lexical_priors import summarize_category_priors
from rare_signal.corpus.validator import validate_corpus
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.eval.evaluate_rarity import RarityEvaluationReport, run_rarity_evaluation
from rare_signal.eval.splits import partition_by_split
from rare_signal.game.checkpoint_store import GameCheckpointStore
from rare_signal.game.session import ResearchGameManager
from rare_signal.models_types import (
    AdjudicationAction,
    AdjudicationRole,
    ObjectiveMode,
    PolicyRequest,
    PromptInstance,
)
from rare_signal.normalization.unicode_fold import fold_unicode
from rare_signal.policy.timed_policy import RareSignalPolicyEngine
from rare_signal.probabilistic.agreement import compute_annotator_agreement
from rare_signal.probabilistic.training import TrainedModelSuite, fit_model_suite_for_seed


class AppRuntime:
    """Holds initialized KnowledgeBase, trained ranker suites, policy engine, and game manager."""

    def __init__(
        self,
        kb: KnowledgeBase,
        prompts: list[PromptInstance],
        config: EngineConfig,
        *,
        suites: dict[int, TrainedModelSuite] | None = None,
    ) -> None:
        self.kb = kb
        self.prompts = list(prompts)
        self.config = config
        self.compiler = DSLCompiler()
        self.evaluator = EligibilityEvaluator(kb.normalizer)

        parts = partition_by_split(self.prompts)
        if suites is None:
            seed = config.training_seeds[0]
            suite = fit_model_suite_for_seed(kb, parts.train, parts.val, seed=seed)
            suites = {seed: suite}
        self.suites = suites
        self.policy_engine = RareSignalPolicyEngine(kb, config, suites_by_seed=self.suites)
        self.game_manager = ResearchGameManager(kb, self.prompts, config)
        self.checkpoint_store = GameCheckpointStore(config.db_path)
        self.telemetry = ApiTelemetryCollector()
        self.rate_limiter = TokenBucketLimiter()
        self._cached_eval_summary: RarityEvaluationReport | None = None

    def get_eval_summary(self) -> dict[str, object]:
        if self._cached_eval_summary is None:
            report, _ = run_rarity_evaluation(
                self.kb,
                self.prompts,
                self.config,
                eval_limit=60 if self.config.profile == "fast" else None,
            )
            self._cached_eval_summary = report
        return {
            "evaluation": self._cached_eval_summary.to_dict(),
            "category_priors": summarize_category_priors(self.kb.entities),
        }


def dispatch_api_request(
    runtime: AppRuntime,
    method: str,
    path: str,
    query_params: dict[str, list[str]],
    body: dict[str, Any] | None,
) -> tuple[int, dict[str, Any]]:
    """Pure request router returning (http_status, json_payload) with latency recording."""
    t0 = time.perf_counter()
    status, resp_payload = _dispatch_inner(runtime, method, path, query_params, body)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    runtime.telemetry.record(f"{method} {path}", status, elapsed_ms)
    return status, resp_payload


def _dispatch_inner(
    runtime: AppRuntime,
    method: str,
    path: str,
    query_params: dict[str, list[str]],
    body: dict[str, Any] | None,
) -> tuple[int, dict[str, Any]]:
    try:
        if method == "GET" and path == "/api/health":
            return 200, {
                "status": "ok",
                "corpus_revision": runtime.config.corpus_revision,
                "ruleset_version": runtime.config.ruleset_version,
                "entity_count": len(runtime.kb.entities),
                "prompt_count": len(runtime.prompts),
            }

        if method == "GET" and path == "/api/state/overview":
            corp = validate_corpus(runtime.kb, runtime.prompts)
            cstats = runtime.policy_engine.scheduler.cache.stats()
            obs = runtime.game_manager.observations.summary()
            return 200, {
                "corpus": asdict(corp),
                "cache": asdict(cstats),
                "observations": asdict(obs),
                "scoring_rules": asdict(runtime.config.scoring),
                "models_available": [
                    "calibrated_joint",
                    "ordinal_hierarchical",
                    "eb_hierarchical",
                    "curated_heuristics",
                    "valid_first",
                    "popularity",
                    "raw_frequency",
                ],
            }

        if method == "POST" and path == "/api/recommend":
            payload = body or {}
            req = parse_policy_request_dto(payload, runtime.config.training_seeds[0])
            resp = runtime.policy_engine.recommend(req)
            return 200, resp.to_dict()

        if method == "GET" and path == "/api/autocomplete":
            q = (query_params.get("q") or [""])[0].strip()
            hits = runtime.policy_engine.scheduler.autocomplete(q, top_k=8) if q else []
            return 200, {
                "query": q,
                "suggestions": [
                    {"canonical_id": cid, "surface": surf, "score": sim}
                    for cid, surf, sim in hits
                ],
            }

        if method == "POST" and path == "/api/dsl/parse":
            payload = body or {}
            prompt_text = str(payload.get("prompt_text", "")).strip()
            if not prompt_text:
                return 400, {"error": "prompt_text is required"}
            comp = runtime.compiler.compile(prompt_text)
            return 200, {
                "is_valid": comp.is_valid,
                "spec": comp.spec.to_dict(),
                "contradictions": list(comp.program.contradictions),
                "alternatives": [
                    {
                        "grammar_rule_id": a.grammar_rule_id,
                        "total_weight": a.total_weight,
                        "types": [t.entity_type for t in a.types],
                        "notes": list(a.notes),
                    }
                    for a in comp.program.alternatives
                ],
            }

        if method == "POST" and path == "/api/game/start":
            payload = body or {}
            num_prompts = max(1, min(10, int(payload.get("num_prompts", 7))))
            category = payload.get("category")
            blind_mode = bool(payload.get("blind_mode", True))
            seed = payload.get("seed")
            rnd = runtime.game_manager.start_round(
                num_prompts=num_prompts,
                category=str(category) if category else None,
                blind_mode=blind_mode,
                seed=int(seed) if seed is not None else None,
            )
            return 200, rnd.to_public_dict()

        if method == "POST" and path == "/api/game/submit":
            payload = body or {}
            round_id = str(payload.get("round_id", ""))
            prompt_id = str(payload.get("prompt_id", ""))
            answer_text = str(payload.get("answer_text", ""))
            elapsed_seconds = float(payload.get("elapsed_seconds", 0.0))
            res = runtime.game_manager.submit_answer(
                round_id, prompt_id, answer_text, elapsed_seconds
            )
            return 200, res

        if method == "POST" and path == "/api/game/reveal":
            payload = body or {}
            round_id = str(payload.get("round_id", ""))
            rnd = runtime.game_manager.reveal_round(round_id)
            return 200, rnd.to_public_dict()

        if method == "POST" and path == "/api/adjudicate":
            payload = body or {}
            dto = parse_adjudication_dto(payload)
            ev = runtime.game_manager.adjudicate_prompt_answer(**dto)
            runtime.checkpoint_store.save_adjudication_event(ev)
            return 200, {
                "event": ev.to_dict(),
                "total_events": len(runtime.game_manager.ledger.events),
            }

        if method == "GET" and path == "/api/adjudicate/events":
            return 200, {
                "events": [e.to_dict() for e in reversed(runtime.game_manager.ledger.events)]
            }

        if method == "GET" and path == "/api/dataset/prompts":
            cat = (query_params.get("category") or [""])[0]
            split = (query_params.get("split") or [""])[0]
            search = (query_params.get("q") or [""])[0].strip().lower()
            limit = min(100, int((query_params.get("limit") or ["40"])[0]))
            filtered = []
            for p in runtime.game_manager.prompts:
                if cat and cat != "All" and p.category != cat:
                    continue
                if split and split != "All" and p.split != split:
                    continue
                if search and search not in p.prompt_text.lower():
                    continue
                filtered.append({
                    "prompt_id": p.prompt_id,
                    "family_id": p.family_id,
                    "category": p.category,
                    "prompt_text": p.prompt_text,
                    "language": p.language,
                    "split": p.split,
                    "eligible_count": len(p.expected_answer_ids),
                    "top_editorial_names": [
                        runtime.kb.by_id[cid].display_name
                        for cid in p.top_editorial_ids
                        if cid in runtime.kb.by_id
                    ],
                    "has_zero_valid_answers": p.has_zero_valid_answers,
                    "is_ambiguous": p.is_ambiguous,
                })
                if len(filtered) >= limit:
                    break
            return 200, {"prompts": filtered, "total_corpus": len(runtime.game_manager.prompts)}

        if method == "POST" and path == "/api/dataset/check":
            payload = body or {}
            prompt_text = str(payload.get("prompt_text", "")).strip()
            candidate_text = str(payload.get("candidate_text", "")).strip()
            if not prompt_text:
                return 400, {"error": "prompt_text is required"}
            comp = runtime.compiler.compile(prompt_text)
            norm = runtime.kb.normalizer.normalize(candidate_text) if candidate_text else None
            resolved_entities = (
                runtime.kb.by_surface.get(norm.folded_no_article or norm.folded, [])
                if norm
                else []
            )
            checks = []
            for ent in resolved_entities:
                verdict = runtime.evaluator.evaluate(
                    ent, comp.spec, matched_surface=candidate_text
                )
                checks.append({
                    "canonical_id": ent.canonical_id,
                    "display_name": ent.display_name,
                    "entity_type": ent.entity_type,
                    "is_eligible": verdict.is_eligible,
                    "deterministic_score": verdict.deterministic_score,
                    "evidence_for": [e.to_dict() for e in verdict.evidence_for],
                    "evidence_against": [e.to_dict() for e in verdict.evidence_against],
                })
            return 200, {
                "dsl_valid": comp.is_valid,
                "dsl_spec": comp.spec.to_dict(),
                "contradictions": list(comp.program.contradictions),
                "normalization": {
                    "folded": norm.folded if norm else "",
                    "has_confusable_homoglyphs": norm.script_profile.has_confusable_homoglyphs if norm else False,
                    "obsolete_matched": norm.obsolete_resolution.matched if norm else False,
                    "obsolete_caveat": norm.obsolete_resolution.caveat if norm else None,
                    "alias_collision": norm.collision_report.is_collision if norm else False,
                    "collision_ids": list(norm.collision_report.candidate_ids) if norm else [],
                },
                "entity_checks": checks,
            }

        if method == "POST" and path == "/api/dataset/import":
            payload = body or {}
            prompt_text = str(payload.get("prompt_text", "")).strip()
            category = str(payload.get("category", "Geography")).strip()
            if not prompt_text:
                return 400, {"error": "prompt_text is required"}
            comp = runtime.compiler.compile(prompt_text)
            # Compute deterministic eligible entities
            eligible_ids: list[str] = []
            tier_map: dict[str, int] = {}
            for ent in runtime.kb.entities:
                v = runtime.evaluator.evaluate(ent, comp.spec)
                if v.is_eligible:
                    eligible_ids.append(ent.canonical_id)
                    tier_map[ent.canonical_id] = max(
                        1, min(5, int(round(1.0 + 4.0 * (1.0 - ent.contextual_familiarity))))
                    )
            new_p = PromptInstance(
                prompt_id=f"custom-{uuid.uuid4().hex[:8]}",
                family_id=f"custom_fam_{fold_unicode(prompt_text).replace(' ', '_')[:24]}",
                category=category,
                prompt_text=prompt_text,
                language=comp.spec.language,
                dsl_spec=comp.spec,
                split="custom_imported",
                revision_id=runtime.config.corpus_revision,
                created_at_utc="2026-12-05T00:00:00+00:00",
                expected_answer_ids=tuple(eligible_ids),
                top_editorial_ids=tuple(eligible_ids[:1]),
                tier_assignments=tier_map,
                annotator_judgments={},
                cohort_response_counts={},
                volunteered_attempt_counts={},
                has_zero_valid_answers=(len(eligible_ids) == 0),
            )
            runtime.game_manager.add_custom_prompt(new_p)
            runtime.prompts.append(new_p)
            return 200, {
                "imported_prompt_id": new_p.prompt_id,
                "eligible_count": len(eligible_ids),
                "category": category,
            }

        if method == "GET" and path == "/api/observations":
            return 200, {
                "summary": asdict(runtime.game_manager.observations.summary()),
                "external_observations": [
                    o.to_dict() for o in runtime.game_manager.observations.external_observations
                ],
            }

        if method == "POST" and path == "/api/observations":
            payload = body or {}
            prompt_text = str(payload.get("prompt_text", "")).strip()
            submitted_answer = str(payload.get("submitted_answer", "")).strip()
            if not prompt_text or not submitted_answer:
                return 400, {"error": "prompt_text and submitted_answer are required"}
            obs = runtime.game_manager.observations.add_authorized_observation(
                prompt_text=prompt_text,
                submitted_answer=submitted_answer,
                observed_tier=int(payload["observed_tier"]) if payload.get("observed_tier") is not None else None,
                observed_points=int(payload["observed_points"]) if payload.get("observed_points") is not None else None,
                is_representative_ground_truth=bool(payload.get("is_representative_ground_truth", False)),
                provenance_note=str(payload.get("provenance_note", "Manually entered observation")),
            )
            return 200, {
                "observation": obs.to_dict(),
                "summary": asdict(runtime.game_manager.observations.summary()),
            }

        if method == "GET" and path == "/api/eval/summary":
            return 200, runtime.get_eval_summary()

        if method == "POST" and path == "/api/compare-objectives":
            return handle_compare_objectives(
                runtime.policy_engine, body or {}, runtime.config.training_seeds[0]
            )

        if method == "POST" and path == "/api/matrix":
            return handle_constraint_matrix(runtime.kb, runtime.evaluator, body or {})

        if method == "GET" and path == "/api/entity":
            cid = (query_params.get("canonical_id") or [""])[0].strip()
            return handle_entity_lookup(runtime.kb, cid)

        if method == "GET" and path == "/api/tournament":
            return handle_tournament(
                runtime.kb,
                [p for p in runtime.prompts if p.split == "test"],
                runtime.policy_engine,
                runtime.config,
            )

        if method == "GET" and path == "/api/retrieval/disambiguate":
            surf = (query_params.get("surface") or [""])[0]
            return handle_disambiguate_surface(runtime.kb, surf)

        if method == "GET" and path == "/api/diagnostics/telemetry":
            return 200, {
                "routes": [asdict(s) for s in runtime.telemetry.snapshot()],
            }

        return 404, {"error": f"Unknown route {method} {path}"}
    except KeyError as exc:
        return 404, {"error": str(exc)}
    except PermissionError as exc:
        return 403, {"error": str(exc)}
    except (ValueError, RuntimeError, json.JSONDecodeError) as exc:
        return 400, {"error": str(exc)}
