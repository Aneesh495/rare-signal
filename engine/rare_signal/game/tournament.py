"""Multi-round head-to-head tournament simulator comparing strategy agents under time budgets."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.game.session import ResearchGameManager
from rare_signal.models_types import ObjectiveMode, PolicyRequest, PromptInstance
from rare_signal.policy.timed_policy import RareSignalPolicyEngine


@dataclass(frozen=True)
class TournamentStanding:
    """Aggregated performance of one ranking strategy across simulated 7-prompt rounds."""

    model_name: str
    objective: str
    rounds_played: int
    mean_round_points: float
    mean_depth_metres: int
    top_tier_hits: int
    abstentions: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def run_strategy_tournament(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    engine: RareSignalPolicyEngine,
    config: EngineConfig,
    *,
    num_rounds: int = 5,
    seed: int = 101,
) -> list[TournamentStanding]:
    """Play identical 7-prompt rounds across strategies and compare realized depth."""
    mgr = ResearchGameManager(kb, prompts, config)
    rounds = [
        mgr.start_round(num_prompts=7, blind_mode=False, seed=seed + r)
        for r in range(num_rounds)
    ]

    competitors = [
        ("calibrated_joint", ObjectiveMode.EXPECTED_POINTS),
        ("calibrated_joint", ObjectiveMode.TOP_TIER),
        ("curated_heuristics", ObjectiveMode.EXPECTED_POINTS),
        ("popularity", ObjectiveMode.EXPECTED_POINTS),
        ("raw_frequency", ObjectiveMode.EXPECTED_POINTS),
    ]

    standings: list[TournamentStanding] = []
    for model_name, obj in competitors:
        total_pts = 0
        top_hits = 0
        abstains = 0
        for r_idx, rnd in enumerate(rounds):
            sim_mgr = ResearchGameManager(kb, prompts, config)
            sim_rnd = sim_mgr.start_round(
                blind_mode=False,
                prompt_ids=[p.prompt_id for p in rnd.prompts],
            )
            for p in sim_rnd.prompts:
                rec = engine.recommend(
                    PolicyRequest(
                        prompt_text=p.prompt_text,
                        objective=obj,
                        model_name=model_name,
                        seed=seed,
                    )
                )
                if rec.recommended_answer is None:
                    abstains += 1
                    sim_mgr.submit_answer(sim_rnd.round_id, p.prompt_id, "", elapsed_seconds=4.0)
                else:
                    ans = rec.recommended_answer.matched_surface
                    sim_mgr.submit_answer(
                        sim_rnd.round_id,
                        p.prompt_id,
                        ans,
                        elapsed_seconds=min(24.0, 2.5 + rec.elapsed_ms / 1000.0 + r_idx * 0.2),
                    )
            total_pts += sim_rnd.total_points()
            top_hits += sum(1 for ev in sim_rnd.evaluations.values() if ev.is_top_editorial)

        mean_pts = round(total_pts / max(1, num_rounds), 2)
        standings.append(
            TournamentStanding(
                model_name=model_name,
                objective=obj.value,
                rounds_played=num_rounds,
                mean_round_points=mean_pts,
                mean_depth_metres=int(round(mean_pts * config.scoring.depth_metres_per_point)),
                top_tier_hits=top_hits,
                abstentions=abstains,
            )
        )

    standings.sort(key=lambda s: (-s.mean_round_points, -s.top_tier_hits))
    return standings
