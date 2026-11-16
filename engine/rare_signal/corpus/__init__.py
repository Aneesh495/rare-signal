"""Curated knowledge base, lexical priors, prompt pack builder, and SQLite persistence."""

from rare_signal.corpus.diff_report import (
    EntityRevisionDelta,
    PromptPackDelta,
    diff_entity_snapshots,
    diff_prompt_packs,
)
from rare_signal.corpus.exporter import (
    ExportManifest,
    export_annotated_pack_jsonl,
    export_entities_csv,
    export_entities_jsonl,
)
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.lexical_priors import (
    compute_orthographic_rarity,
    compute_zipf_frequency,
    estimate_answer_availability,
    summarize_category_priors,
)
from rare_signal.corpus.pack_builder import build_annotated_prompt_pack
from rare_signal.corpus.pack_io import (
    PackExportStats,
    export_prompts_jsonl,
    import_evaluation_pack_jsonl,
)
from rare_signal.corpus.schema import canonical_json_bytes, sha256_hex
from rare_signal.corpus.snapshot_importer import (
    ALLOWED_LICENSES,
    SnapshotImportResult,
    import_licensed_entity_jsonl,
)
from rare_signal.corpus.sqlite_store import (
    load_entities_from_sqlite,
    load_prompts_from_sqlite,
    save_corpus_atomic,
)
from rare_signal.corpus.taxonomy_hierarchy import (
    ENTITY_TAXONOMY,
    EntityTypeSpec,
    get_type_ancestors,
    list_types_for_category,
)
from rare_signal.corpus.validator import CorpusValidationReport, validate_corpus

__all__ = [
    "ALLOWED_LICENSES",
    "CorpusValidationReport",
    "ENTITY_TAXONOMY",
    "EntityRevisionDelta",
    "EntityTypeSpec",
    "ExportManifest",
    "KnowledgeBase",
    "PackExportStats",
    "PromptPackDelta",
    "SnapshotImportResult",
    "build_annotated_prompt_pack",
    "canonical_json_bytes",
    "compute_orthographic_rarity",
    "compute_zipf_frequency",
    "diff_entity_snapshots",
    "diff_prompt_packs",
    "estimate_answer_availability",
    "export_annotated_pack_jsonl",
    "export_entities_csv",
    "export_entities_jsonl",
    "export_prompts_jsonl",
    "get_type_ancestors",
    "import_evaluation_pack_jsonl",
    "import_licensed_entity_jsonl",
    "list_types_for_category",
    "load_entities_from_sqlite",
    "load_prompts_from_sqlite",
    "save_corpus_atomic",
    "sha256_hex",
    "summarize_category_priors",
    "validate_corpus",
]
