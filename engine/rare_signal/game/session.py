"""Research game session manager orchestrating timed rounds, blind mode, and adjudication."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import random
import uuid

from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.game.adjudication import AdjudicationEvent, AdjudicationLedger
from rare_signal.game.blind_mode import (
    SealedPromptView,
    create_sealed_view,
    verify_blind_reveal_order,
)
from rare_signal.game.explanations import RoundPromptExplanation, build_prompt_explanation
from rare_signal.game.observations import ObservationRegistry
from rare_signal.game.rules import AnswerEvaluation, grade_submission
from rare_signal.models_types import (
    AdjudicationAction,
    AdjudicationRole,
    PromptInstance,
)


@dataclass
class ActiveRoundState:
    """Mutable live round state supporting timed submission, blind sealing, and reveal."""

    round_id: str
    prompts: list[PromptInstance]
    blind_mode: bool
    timer_limit_seconds: float
    created_at_utc: str
    sealed_views: dict[str, SealedPromptView]
    decision_timestamps: dict[str, str] = field(default_factory=dict)
    reveal_timestamps: dict[str, str] = field(default_factory=dict)
    evaluations: dict[str, AnswerEvaluation] = field(default_factory=dict)
    explanations: dict[str, RoundPromptExplanation] = field(default_factory=dict)
    elapsed_by_prompt: dict[str, float] = field(default_factory=dict)
    completed: bool = False

    def total_points(self) -> int:
        return sum(e.points for e in self.evaluations.values())

    def total_depth_metres(self) -> int:
        return sum(e.depth_metres for e in self.evaluations.values())

    def to_public_dict(self) -> dict[str, object]:
        prompt_items = []
        for p in self.prompts:
            revealed = (not self.blind_mode) or (p.prompt_id in self.reveal_timestamps)
            ev = self.evaluations.get(p.prompt_id)
            expl = self.explanations.get(p.prompt_id)
            sv = self.sealed_views[p.prompt_id]
            item: dict[str, object] = {
                "prompt_id": p.prompt_id,
                "category": p.category,
                "prompt_text": p.prompt_text,
                "language": p.language,
                "blind_mode": self.blind_mode,
                "labels_revealed": revealed,
                "sealed_commitment_hash": sv.sealed_commitment_hash,
                "decision_timestamp_utc": self.decision_timestamps.get(p.prompt_id),
                "reveal_timestamp_utc": self.reveal_timestamps.get(p.prompt_id),
            }
            if revealed and ev is not None:
                item["evaluation"] = asdict(ev)
                if expl is not None:
                    item["explanation"] = expl.to_dict()
                item["expected_pool_size"] = len(p.expected_answer_ids)
                item["top_editorial_ids"] = list(p.top_editorial_ids)
            prompt_items.append(item)

        return {
            "round_id": self.round_id,
            "blind_mode": self.blind_mode,
            "timer_limit_seconds": self.timer_limit_seconds,
            "created_at_utc": self.created_at_utc,
            "completed": self.completed,
            "total_points": self.total_points(),
            "total_depth_metres": self.total_depth_metres(),
            "prompts": prompt_items,
        }


class ResearchGameManager:
    """Manages distinct timed research game rounds, blind mode, packs, and reversible adjudication."""

    def __init__(
        self,
        kb: KnowledgeBase,
        prompts: list[PromptInstance],
        config: EngineConfig,
    ) -> None:
        self.kb = kb
        self.prompts = list(prompts)
        self.prompts_by_id: dict[str, PromptInstance] = {p.prompt_id: p for p in self.prompts}
        self.config = config
        self.evaluator = EligibilityEvaluator(kb.normalizer)
        self.ledger = AdjudicationLedger()
        self.observations = ObservationRegistry()
        self.rounds: dict[str, ActiveRoundState] = {}

    def start_round(
        self,
        *,
        num_prompts: int = 7,
        category: str | None = None,
        blind_mode: bool = True,
        seed: int | None = None,
        prompt_ids: list[str] | None = None,
    ) -> ActiveRoundState:
        if prompt_ids:
            chosen = [self.prompts_by_id[pid] for pid in prompt_ids if pid in self.prompts_by_id]
        else:
            pool = [
                p
                for p in self.prompts
                if not p.has_zero_valid_answers
                and (category is None or category == "All" or p.category == category)
            ]
            rng = random.Random(seed) if seed is not None else random.Random()
            chosen = rng.sample(pool, min(num_prompts, len(pool)))

        if not chosen:
            raise ValueError("No eligible prompts available to start a round")

        sealed = {p.prompt_id: create_sealed_view(p, blind_mode=blind_mode) for p in chosen}
        round_state = ActiveRoundState(
            round_id=f"rnd-{uuid.uuid4().hex[:10]}",
            prompts=chosen,
            blind_mode=blind_mode,
            timer_limit_seconds=self.config.budget.round_timer_seconds,
            created_at_utc=datetime.now(timezone.utc).isoformat(),
            sealed_views=sealed,
        )
        self.rounds[round_state.round_id] = round_state
        return round_state

    def submit_answer(
        self,
        round_id: str,
        prompt_id: str,
        submitted_text: str,
        elapsed_seconds: float,
    ) -> dict[str, object]:
        rnd = self.rounds.get(round_id)
        if rnd is None:
            raise KeyError(f"Unknown round_id '{round_id}'")
        prompt = next((p for p in rnd.prompts if p.prompt_id == prompt_id), None)
        if prompt is None:
            raise KeyError(f"Prompt '{prompt_id}' not in round '{round_id}'")

        decision_ts = datetime.now(timezone.utc).isoformat()
        ev = grade_submission(
            prompt,
            submitted_text,
            elapsed_seconds,
            entities_by_surface=self.kb.by_surface,
            entities_by_id=self.kb.by_id,
            evaluator=self.evaluator,
            rules=self.config.scoring,
            timer_limit_seconds=rnd.timer_limit_seconds,
        )
        rnd.decision_timestamps[prompt_id] = decision_ts
        rnd.elapsed_by_prompt[prompt_id] = elapsed_seconds
        rnd.evaluations[prompt_id] = ev

        # In blind mode, labels stay sealed until explicit reveal_prompt / reveal_round
        if not rnd.blind_mode:
            rnd.reveal_timestamps[prompt_id] = datetime.now(timezone.utc).isoformat()
            rnd.explanations[prompt_id] = build_prompt_explanation(
                prompt, ev, self.kb, self.config.scoring
            )

        if len(rnd.evaluations) == len(rnd.prompts) and not rnd.blind_mode:
            rnd.completed = True
            self.observations.record_local_round_score(rnd.total_points())

        return {
            "round_id": round_id,
            "prompt_id": prompt_id,
            "blind_mode": rnd.blind_mode,
            "labels_revealed": not rnd.blind_mode,
            "decision_timestamp_utc": decision_ts,
            "evaluation": asdict(ev) if not rnd.blind_mode else None,
            "sealed_commitment_hash": rnd.sealed_views[prompt_id].sealed_commitment_hash,
        }

    def reveal_round(self, round_id: str) -> ActiveRoundState:
        """Reveal blind-mode labels strictly after decisions have been committed."""
        rnd = self.rounds.get(round_id)
        if rnd is None:
            raise KeyError(f"Unknown round_id '{round_id}'")
        for p in rnd.prompts:
            pid = p.prompt_id
            if pid not in rnd.decision_timestamps:
                raise RuntimeError(
                    f"Cannot reveal blind round '{round_id}': prompt '{pid}' has no decision_timestamp_utc"
                )
            rev_ts = datetime.now(timezone.utc).isoformat()
            if not verify_blind_reveal_order(rnd.decision_timestamps[pid], rev_ts):
                raise RuntimeError("Blind reveal timestamp invariant violated")
            rnd.reveal_timestamps[pid] = rev_ts
            ev = rnd.evaluations[pid]
            rnd.explanations[pid] = build_prompt_explanation(
                p, ev, self.kb, self.config.scoring
            )
        if not rnd.completed:
            rnd.completed = True
            self.observations.record_local_round_score(rnd.total_points())
        return rnd

    def adjudicate_prompt_answer(
        self,
        *,
        round_id: str | None,
        prompt_id: str,
        canonical_id: str,
        actor_role: AdjudicationRole,
        actor_id: str,
        action: AdjudicationAction,
        rationale: str,
        new_tier: int | None = None,
        target_revert_event_id: str | None = None,
    ) -> AdjudicationEvent:
        prompt = self.prompts_by_id.get(prompt_id)
        if prompt is None:
            raise KeyError(f"Unknown prompt_id '{prompt_id}'")

        curr_acc = canonical_id in prompt.expected_answer_ids
        curr_tier = prompt.tier_assignments.get(canonical_id, 0)
        ev = self.ledger.apply(
            prompt_id=prompt_id,
            canonical_id=canonical_id,
            actor_role=actor_role,
            actor_id=actor_id,
            action=action,
            rationale=rationale,
            new_tier=new_tier,
            current_accepted=curr_acc,
            current_tier=curr_tier,
            target_revert_event_id=target_revert_event_id,
        )

        # Synchronize live round evaluation if applicable
        if round_id and round_id in self.rounds:
            rnd = self.rounds[round_id]
            prev_eval = rnd.evaluations.get(prompt_id)
            if prev_eval and prev_eval.resolved_canonical_id == canonical_id:
                pts = self.config.scoring.tier_points[ev.new_tier - 1] if ev.new_accepted and ev.new_tier > 0 else 0
                depth = pts * self.config.scoring.depth_metres_per_point
                updated_eval = AnswerEvaluation(
                    submitted_raw=prev_eval.submitted_raw,
                    resolved_canonical_id=prev_eval.resolved_canonical_id,
                    resolved_display_name=prev_eval.resolved_display_name,
                    accepted=ev.new_accepted,
                    timed_out=prev_eval.timed_out,
                    tier=ev.new_tier,
                    points=pts,
                    depth_metres=depth,
                    is_top_editorial=(ev.new_tier == self.config.scoring.tier_count),
                    reason=f"Adjudicated ({ev.action.value} by {ev.actor_role.value}): {ev.rationale}",
                )
                rnd.evaluations[prompt_id] = updated_eval
                rnd.explanations[prompt_id] = build_prompt_explanation(
                    prompt, updated_eval, self.kb, self.config.scoring
                )
        return ev

    def add_custom_prompt(self, prompt: PromptInstance) -> None:
        self.prompts.append(prompt)
        self.prompts_by_id[prompt.prompt_id] = prompt
