"""Strict separation of local game telemetry from authorized external Krillion observations."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import uuid

from rare_signal.models_types import ObservationSource


@dataclass(frozen=True)
class ExternalObservation:
    """Manually recorded or rights-cleared observation from external Krillion play."""

    obs_id: str
    source: ObservationSource
    prompt_text: str
    submitted_answer: str
    observed_tier: int | None
    observed_points: int | None
    is_representative_ground_truth: bool
    provenance_note: str
    observed_at_utc: str

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["source"] = self.source.value
        return d


@dataclass(frozen=True)
class ObservationSummary:
    """Honest separated telemetry rollup keeping official external accuracy unverified unless proven."""

    local_game_rounds: int
    local_game_mean_points: float
    authorized_external_count: int
    representative_external_count: int
    official_krillion_accuracy_status: str
    status_explanation: str


class ObservationRegistry:
    """Maintains separate buckets for local research game scores and authorized external observations."""

    def __init__(self) -> None:
        self.local_scores: list[int] = []
        self.external_observations: list[ExternalObservation] = []

    def record_local_round_score(self, total_points: int) -> None:
        self.local_scores.append(total_points)

    def add_authorized_observation(
        self,
        *,
        prompt_text: str,
        submitted_answer: str,
        observed_tier: int | None = None,
        observed_points: int | None = None,
        is_representative_ground_truth: bool = False,
        provenance_note: str = "Manual user-authorized observation",
    ) -> ExternalObservation:
        obs = ExternalObservation(
            obs_id=f"obs-{uuid.uuid4().hex[:10]}",
            source=ObservationSource.AUTHORIZED_KRILLION,
            prompt_text=prompt_text,
            submitted_answer=submitted_answer,
            observed_tier=observed_tier,
            observed_points=observed_points,
            is_representative_ground_truth=is_representative_ground_truth,
            provenance_note=provenance_note,
            observed_at_utc=datetime.now(timezone.utc).isoformat(),
        )
        self.external_observations.append(obs)
        return obs

    def summary(self) -> ObservationSummary:
        n_local = len(self.local_scores)
        mean_local = round(sum(self.local_scores) / n_local, 2) if n_local > 0 else 0.0
        n_ext = len(self.external_observations)
        n_rep = sum(1 for o in self.external_observations if o.is_representative_ground_truth)

        if n_rep >= 100:
            status = "verified_on_authorized_sample"
            note = f"Evaluated on {n_rep} representative authorized external observations."
        else:
            status = "unverified"
            note = (
                "Official external krillion.io accuracy remains unverified: no documented "
                "public play API or representative ground-truth sample is available "
                f"(representative_external_count={n_rep}, required>=100)."
            )

        return ObservationSummary(
            local_game_rounds=n_local,
            local_game_mean_points=mean_local,
            authorized_external_count=n_ext,
            representative_external_count=n_rep,
            official_krillion_accuracy_status=status,
            status_explanation=note,
        )
