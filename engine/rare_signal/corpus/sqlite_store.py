"""Atomic SQLite persistence and loading for entities, prompts, and game telemetry."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sqlite3
import tempfile

from rare_signal.corpus.schema import SCHEMA_SQL
from rare_signal.models_types import (
    AliasRecord,
    AnnotatorJudgment,
    CanonicalEntity,
    ConstraintSpec,
    PromptInstance,
    QueryDSLSpec,
)


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn


def save_corpus_atomic(
    db_path: Path,
    entities: list[CanonicalEntity],
    prompts: list[PromptInstance],
    *,
    revision_id: str,
    corpus_digest: str,
) -> None:
    """Write the complete corpus atomically using a temporary SQLite file and os.replace."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".rare_signal_", suffix=".sqlite", dir=str(db_path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        conn = _connect(tmp_path)
        try:
            conn.executescript(SCHEMA_SQL)
            with conn:
                conn.executemany(
                    """
                    INSERT INTO metadata(key, value) VALUES (?, ?)
                    ON CONFLICT(key) DO UPDATE SET value=excluded.value
                    """,
                    [
                        ("revision_id", revision_id),
                        ("corpus_digest", corpus_digest),
                        ("entity_count", str(len(entities))),
                        ("prompt_count", str(len(prompts))),
                    ],
                )
                conn.executemany(
                    """
                    INSERT INTO entities(
                        canonical_id, display_name, normalized_name, entity_type,
                        categories_json, aliases_json, attributes_json,
                        corpus_frequency_pmw, contextual_familiarity,
                        editorial_memorability, type_rarity, source_ref,
                        source_license, revision_id, first_attested_year,
                        last_attested_year, language
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            e.canonical_id,
                            e.display_name,
                            e.normalized_name,
                            e.entity_type,
                            json.dumps(list(e.categories)),
                            json.dumps([a.to_dict() for a in e.aliases]),
                            json.dumps(e.attributes, sort_keys=True),
                            e.corpus_frequency_pmw,
                            e.contextual_familiarity,
                            e.editorial_memorability,
                            e.type_rarity,
                            e.source_ref,
                            e.source_license,
                            e.revision_id,
                            e.first_attested_year,
                            e.last_attested_year,
                            e.language,
                        )
                        for e in entities
                    ],
                )
                conn.executemany(
                    """
                    INSERT INTO prompts(
                        prompt_id, family_id, category, prompt_text, language,
                        dsl_spec_json, split, revision_id, created_at_utc,
                        expected_answer_ids_json, top_editorial_ids_json,
                        tier_assignments_json, annotator_judgments_json,
                        cohort_response_counts_json, volunteered_attempt_counts_json,
                        is_ambiguous, is_multilingual_challenge, has_zero_valid_answers
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            p.prompt_id,
                            p.family_id,
                            p.category,
                            p.prompt_text,
                            p.language,
                            json.dumps(p.dsl_spec.to_dict(), sort_keys=True),
                            p.split,
                            p.revision_id,
                            p.created_at_utc,
                            json.dumps(list(p.expected_answer_ids)),
                            json.dumps(list(p.top_editorial_ids)),
                            json.dumps(p.tier_assignments, sort_keys=True),
                            json.dumps(
                                {
                                    k: [j.to_dict() for j in v]
                                    for k, v in p.annotator_judgments.items()
                                },
                                sort_keys=True,
                            ),
                            json.dumps(p.cohort_response_counts, sort_keys=True),
                            json.dumps(p.volunteered_attempt_counts, sort_keys=True),
                            int(p.is_ambiguous),
                            int(p.is_multilingual_challenge),
                            int(p.has_zero_valid_answers),
                        )
                        for p in prompts
                    ],
                )
        finally:
            conn.close()
        os.replace(tmp_path, db_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def load_entities_from_sqlite(db_path: Path) -> list[CanonicalEntity]:
    """Load all canonical entities from the SQLite corpus."""
    conn = _connect(db_path)
    try:
        rows = conn.execute("SELECT * FROM entities ORDER BY canonical_id").fetchall()
        entities: list[CanonicalEntity] = []
        for r in rows:
            aliases = tuple(AliasRecord(**a) for a in json.loads(r["aliases_json"]))
            entities.append(
                CanonicalEntity(
                    canonical_id=r["canonical_id"],
                    display_name=r["display_name"],
                    normalized_name=r["normalized_name"],
                    entity_type=r["entity_type"],
                    categories=tuple(json.loads(r["categories_json"])),
                    aliases=aliases,
                    attributes=json.loads(r["attributes_json"]),
                    corpus_frequency_pmw=float(r["corpus_frequency_pmw"]),
                    contextual_familiarity=float(r["contextual_familiarity"]),
                    editorial_memorability=float(r["editorial_memorability"]),
                    type_rarity=float(r["type_rarity"]),
                    source_ref=r["source_ref"],
                    source_license=r["source_license"],
                    revision_id=r["revision_id"],
                    first_attested_year=r["first_attested_year"],
                    last_attested_year=r["last_attested_year"],
                    language=r["language"],
                )
            )
        return entities
    finally:
        conn.close()


def load_prompts_from_sqlite(db_path: Path) -> list[PromptInstance]:
    """Load all annotated prompt instances from the SQLite corpus."""
    conn = _connect(db_path)
    try:
        rows = conn.execute("SELECT * FROM prompts ORDER BY prompt_id").fetchall()
        prompts: list[PromptInstance] = []
        for r in rows:
            dsl_raw = json.loads(r["dsl_spec_json"])
            dsl_spec = QueryDSLSpec(
                raw_prompt=dsl_raw["raw_prompt"],
                language=dsl_raw["language"],
                type_constraints=tuple(dsl_raw["type_constraints"]),
                qualifiers=tuple(ConstraintSpec(**q) for q in dsl_raw["qualifiers"]),
                timeframe_start=dsl_raw["timeframe_start"],
                timeframe_end=dsl_raw["timeframe_end"],
                set_inclusions=tuple(dsl_raw["set_inclusions"]),
                set_exclusions=tuple(dsl_raw["set_exclusions"]),
                answer_format=dsl_raw["answer_format"],
                parse_confidence=float(dsl_raw["parse_confidence"]),
                grammar_rule_id=dsl_raw["grammar_rule_id"],
                ambiguity_notes=tuple(dsl_raw.get("ambiguity_notes", ())),
            )
            judgments_raw = json.loads(r["annotator_judgments_json"])
            judgments = {
                cid: tuple(AnnotatorJudgment(**j) for j in jlist)
                for cid, jlist in judgments_raw.items()
            }
            prompts.append(
                PromptInstance(
                    prompt_id=r["prompt_id"],
                    family_id=r["family_id"],
                    category=r["category"],
                    prompt_text=r["prompt_text"],
                    language=r["language"],
                    dsl_spec=dsl_spec,
                    split=r["split"],
                    revision_id=r["revision_id"],
                    created_at_utc=r["created_at_utc"],
                    expected_answer_ids=tuple(json.loads(r["expected_answer_ids_json"])),
                    top_editorial_ids=tuple(json.loads(r["top_editorial_ids_json"])),
                    tier_assignments=json.loads(r["tier_assignments_json"]),
                    annotator_judgments=judgments,
                    cohort_response_counts=json.loads(r["cohort_response_counts_json"]),
                    volunteered_attempt_counts=json.loads(r["volunteered_attempt_counts_json"]),
                    is_ambiguous=bool(r["is_ambiguous"]),
                    is_multilingual_challenge=bool(r["is_multilingual_challenge"]),
                    has_zero_valid_answers=bool(r["has_zero_valid_answers"]),
                )
            )
        return prompts
    finally:
        conn.close()
