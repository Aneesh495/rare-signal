"""Reproducible CSV, JSONL, and manifest-checksummed export utilities for KnowledgeBase packs."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from rare_signal.models_types import CanonicalEntity, PromptInstance


@dataclass(frozen=True)
class ExportManifest:
    """Integrity metadata for an exported corpus or prompt pack artifact."""

    output_path: str
    format_name: str
    record_count: int
    byte_size: int
    sha256: str


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def export_entities_jsonl(
    entities: Sequence[CanonicalEntity],
    output_path: Path,
    *,
    category_filter: str | None = None,
) -> ExportManifest:
    """Serialize CanonicalEntity records cleanly to UTF-8 JSON Lines."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output_path.open("w", encoding="utf-8") as fh:
        for ent in sorted(entities, key=lambda e: e.canonical_id):
            if category_filter and category_filter not in ent.categories:
                continue
            fh.write(json.dumps(ent.to_dict(), sort_keys=True, ensure_ascii=False) + "\n")
            count += 1
    return ExportManifest(
        output_path=str(output_path),
        format_name="jsonl",
        record_count=count,
        byte_size=output_path.stat().st_size,
        sha256=_file_sha256(output_path),
    )


def export_entities_csv(
    entities: Sequence[CanonicalEntity],
    output_path: Path,
) -> ExportManifest:
    """Export flat inspection summary CSV covering canonical ID, type, priors, and aliases."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "canonical_id",
        "display_name",
        "entity_type",
        "categories",
        "corpus_frequency_pmw",
        "contextual_familiarity",
        "editorial_memorability",
        "alias_count",
        "revision_id",
    ]
    count = 0
    with output_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for ent in sorted(entities, key=lambda e: e.canonical_id):
            writer.writerow(
                {
                    "canonical_id": ent.canonical_id,
                    "display_name": ent.display_name,
                    "entity_type": ent.entity_type,
                    "categories": "|".join(ent.categories),
                    "corpus_frequency_pmw": ent.corpus_frequency_pmw,
                    "contextual_familiarity": ent.contextual_familiarity,
                    "editorial_memorability": ent.editorial_memorability,
                    "alias_count": len(ent.aliases),
                    "revision_id": ent.revision_id,
                }
            )
            count += 1
    return ExportManifest(
        output_path=str(output_path),
        format_name="csv",
        record_count=count,
        byte_size=output_path.stat().st_size,
        sha256=_file_sha256(output_path),
    )


def export_annotated_pack_jsonl(
    prompts: Sequence[PromptInstance],
    output_path: Path,
    *,
    split_filter: str | None = None,
) -> ExportManifest:
    """Export annotated prompt instances sorted by prompt_id with SHA-256 verification."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output_path.open("w", encoding="utf-8") as fh:
        for pr in sorted(prompts, key=lambda p: p.prompt_id):
            if split_filter and pr.split != split_filter:
                continue
            fh.write(json.dumps(pr.to_dict(), sort_keys=True, ensure_ascii=False) + "\n")
            count += 1
    return ExportManifest(
        output_path=str(output_path),
        format_name="prompts_jsonl",
        record_count=count,
        byte_size=output_path.stat().st_size,
        sha256=_file_sha256(output_path),
    )
