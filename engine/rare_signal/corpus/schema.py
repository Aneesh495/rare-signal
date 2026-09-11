"""SQLite schema, provenance registry, and checksum utilities for Rare Signal."""

from __future__ import annotations

import hashlib
import json
from typing import Any

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS entities (
    canonical_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    categories_json TEXT NOT NULL,
    aliases_json TEXT NOT NULL,
    attributes_json TEXT NOT NULL,
    corpus_frequency_pmw REAL NOT NULL,
    contextual_familiarity REAL NOT NULL,
    editorial_memorability REAL NOT NULL,
    type_rarity REAL NOT NULL,
    source_ref TEXT NOT NULL,
    source_license TEXT NOT NULL,
    revision_id TEXT NOT NULL,
    first_attested_year INTEGER,
    last_attested_year INTEGER,
    language TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(entity_type);
CREATE INDEX IF NOT EXISTS idx_entities_norm ON entities(normalized_name);

CREATE TABLE IF NOT EXISTS prompts (
    prompt_id TEXT PRIMARY KEY,
    family_id TEXT NOT NULL,
    category TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    language TEXT NOT NULL,
    dsl_spec_json TEXT NOT NULL,
    split TEXT NOT NULL,
    revision_id TEXT NOT NULL,
    created_at_utc TEXT NOT NULL,
    expected_answer_ids_json TEXT NOT NULL,
    top_editorial_ids_json TEXT NOT NULL,
    tier_assignments_json TEXT NOT NULL,
    annotator_judgments_json TEXT NOT NULL,
    cohort_response_counts_json TEXT NOT NULL,
    volunteered_attempt_counts_json TEXT NOT NULL,
    is_ambiguous INTEGER NOT NULL,
    is_multilingual_challenge INTEGER NOT NULL,
    has_zero_valid_answers INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_prompts_split ON prompts(split);
CREATE INDEX IF NOT EXISTS idx_prompts_family ON prompts(family_id);
CREATE INDEX IF NOT EXISTS idx_prompts_category ON prompts(category);

CREATE TABLE IF NOT EXISTS adjudication_events (
    event_id TEXT PRIMARY KEY,
    prompt_id TEXT NOT NULL,
    canonical_id TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    prev_accepted INTEGER,
    new_accepted INTEGER,
    prev_tier INTEGER,
    new_tier INTEGER,
    rationale TEXT NOT NULL,
    reverted_event_id TEXT,
    timestamp_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS game_rounds (
    round_id TEXT PRIMARY KEY,
    observation_source TEXT NOT NULL,
    blind_mode INTEGER NOT NULL,
    ruleset_version TEXT NOT NULL,
    created_at_utc TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS external_observations (
    obs_id TEXT PRIMARY KEY,
    source_label TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    submitted_answer TEXT NOT NULL,
    observed_tier INTEGER,
    observed_points INTEGER,
    is_verified_representative INTEGER NOT NULL,
    provenance_note TEXT NOT NULL,
    observed_at_utc TEXT NOT NULL
);
"""


def canonical_json_bytes(obj: Any) -> bytes:
    """Deterministic UTF-8 JSON encoding with sorted keys for hashing and verification."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
