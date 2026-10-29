"""Monte Carlo trivia cohort pressure simulator quantifying collision vs uniqueness edge.

Models heterogeneous human trivia player populations (generalists, regulars, specialists)
to quantify why optimizing raw cohort uniqueness diverges from editorial top-tier taste.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from rare_signal.models_types import CanonicalEntity


@dataclass(frozen=True)
class SimulatedCohortOutcome:
    """Empirical cohort answer share and realized collision risk for one candidate."""

    canonical_id: str
    display_name: str
    simulated_share: float
    unique_bonus_probability: float
    chalk_trap_probability: float
    editorial_alignment_score: float


class TriviaCohortSimulator:
    """Simulates N human players answering under mixed familiarity and recall time pressure."""

    def __init__(self, *, n_players: int = 500, seed: int = 101) -> None:
        self.n_players = n_players
        self.rng = np.random.default_rng(seed)

    def simulate_prompt_cohort(
        self,
        valid_candidates: Sequence[CanonicalEntity],
        *,
        specialist_fraction: float = 0.20,
    ) -> list[SimulatedCohortOutcome]:
        """Simulate player recall over valid answers using Softmax(familiarity + noise)."""
        if not valid_candidates:
            return []

        m = len(valid_candidates)
        fam = np.array([c.contextual_familiarity for c in valid_candidates], dtype=np.float64)
        mem = np.array([c.editorial_memorability for c in valid_candidates], dtype=np.float64)
        counts = np.zeros(m, dtype=np.int64)

        for p_idx in range(self.n_players):
            is_spec = p_idx < int(self.n_players * specialist_fraction)
            if is_spec:
                # Specialists balance moderate familiarity with high memorability under 25s
                logits = 2.4 * fam + 1.8 * mem + self.rng.gumbel(0.0, 0.55, size=m)
            else:
                # General cohort gravitates strongly toward chalky high-familiarity picks
                logits = 5.2 * fam + self.rng.gumbel(0.0, 0.45, size=m)
            pick = int(np.argmax(logits))
            counts[pick] += 1

        outcomes: list[SimulatedCohortOutcome] = []
        for idx, ent in enumerate(valid_candidates):
            share = float(counts[idx] / max(1, self.n_players))
            # Binomial probability that <= 1% of players match this candidate
            unique_prob = float(np.exp(-share * 18.0))
            chalk_trap = float(min(1.0, share * 2.4))
            align = float(0.60 * ent.editorial_memorability + 0.40 * (1.0 - abs(ent.contextual_familiarity - 0.25)))
            outcomes.append(
                SimulatedCohortOutcome(
                    canonical_id=ent.canonical_id,
                    display_name=ent.display_name,
                    simulated_share=round(share, 5),
                    unique_bonus_probability=round(unique_prob, 5),
                    chalk_trap_probability=round(chalk_trap, 5),
                    editorial_alignment_score=round(max(0.0, min(1.0, align)), 5),
                )
            )
        outcomes.sort(key=lambda o: (-o.unique_bonus_probability, o.canonical_id))
        return outcomes
