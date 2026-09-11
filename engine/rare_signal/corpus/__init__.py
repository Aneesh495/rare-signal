"""Curated knowledge base, lexical priors, prompt pack builder, and SQLite persistence."""

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.lexical_priors import (
    compute_orthographic_rarity,
    compute_zipf_frequency,
    estimate_answer_availability,
    summarize_category_priors,
)
from rare_signal.corpus.pack_builder import build_annotated_prompt_pack
from rare_signal.corpus.schema import canonical_json_bytes, sha256_hex
from rare_signal.corpus.sqlite_store import (
    load_entities_from_sqlite,
    load_prompts_from_sqlite,
    save_corpus_atomic,
)
from rare_signal.corpus.validator import CorpusValidationReport, validate_corpus

__all__ = [
    "CorpusValidationReport",
    "KnowledgeBase",
    "build_annotated_prompt_pack",
    "canonical_json_bytes",
    "compute_orthographic_rarity",
    "compute_zipf_frequency",
    "estimate_answer_availability",
    "load_entities_from_sqlite",
    "load_prompts_from_sqlite",
    "save_corpus_atomic",
    "sha256_hex",
    "summarize_category_priors",
    "validate_corpus",
]
