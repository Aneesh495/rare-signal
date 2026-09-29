"""SQLite checkpoint store for durable game rounds, adjudication events, and external observations."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3

from rare_signal.corpus.schema import SCHEMA_SQL
from rare_signal.game.adjudication import AdjudicationEvent
from rare_signal.game.observations import ExternalObservation
from rare_signal.game.session import ActiveRoundState


class GameCheckpointStore:
    """Persists game rounds, adjudication events, and external observations to SQLite."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.executescript(SCHEMA_SQL)
        finally:
            conn.close()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        return conn

    def save_round(self, round_state: ActiveRoundState, ruleset_version: str) -> None:
        payload = json.dumps(round_state.to_public_dict(), sort_keys=True)
        conn = self._conn()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO game_rounds(
                        round_id, observation_source, blind_mode,
                        ruleset_version, created_at_utc, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(round_id) DO UPDATE SET payload_json=excluded.payload_json
                    """,
                    (
                        round_state.round_id,
                        "local_research_game",
                        int(round_state.blind_mode),
                        ruleset_version,
                        round_state.created_at_utc,
                        payload,
                    ),
                )
        finally:
            conn.close()

    def save_adjudication_event(self, ev: AdjudicationEvent) -> None:
        conn = self._conn()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO adjudication_events(
                        event_id, prompt_id, canonical_id, actor_role, actor_id,
                        action, prev_accepted, new_accepted, prev_tier, new_tier,
                        rationale, reverted_event_id, timestamp_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(event_id) DO NOTHING
                    """,
                    (
                        ev.event_id,
                        ev.prompt_id,
                        ev.canonical_id,
                        ev.actor_role.value,
                        ev.actor_id,
                        ev.action.value,
                        int(ev.prev_accepted),
                        int(ev.new_accepted),
                        ev.prev_tier,
                        ev.new_tier,
                        ev.rationale,
                        ev.reverted_event_id,
                        ev.timestamp_utc,
                    ),
                )
        finally:
            conn.close()

    def save_external_observation(self, obs: ExternalObservation) -> None:
        conn = self._conn()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO external_observations(
                        obs_id, source_label, prompt_text, submitted_answer,
                        observed_tier, observed_points, is_verified_representative,
                        provenance_note, observed_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(obs_id) DO NOTHING
                    """,
                    (
                        obs.obs_id,
                        obs.source.value,
                        obs.prompt_text,
                        obs.submitted_answer,
                        obs.observed_tier,
                        obs.observed_points,
                        int(obs.is_representative_ground_truth),
                        obs.provenance_note,
                        obs.observed_at_utc,
                    ),
                )
        finally:
            conn.close()

    def load_saved_round_ids(self) -> list[str]:
        conn = self._conn()
        try:
            rows = conn.execute("SELECT round_id FROM game_rounds ORDER BY created_at_utc DESC").fetchall()
            return [str(r["round_id"]) for r in rows]
        finally:
            conn.close()
