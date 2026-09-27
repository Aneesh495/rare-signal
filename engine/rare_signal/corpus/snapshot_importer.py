"""Licensed snapshot importer for Wikidata JSONL extracts and offline prompt packs."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode

ALLOWED_LICENSES: frozenset[str] = frozenset({
    "CC0-1.0",
    "CC-BY-4.0",
    "CC-BY-SA-4.0",
    "PDDL-1.0",
    "PUBLIC-DOMAIN",
})


@dataclass(frozen=True)
class SnapshotImportResult:
    """Bounded import statistics and rejected-record reasons."""

    imported_count: int
    rejected_count: int
    rejected_reasons: tuple[str, ...]
    entities: tuple[CanonicalEntity, ...]


def import_licensed_entity_jsonl(
    path: Path,
    *,
    max_file_bytes: int = 50 * 1024 * 1024,
    max_records: int = 50000,
    revision_id: str = "external-snapshot-r1",
) -> SnapshotImportResult:
    """Load and license-check an offline Wikidata/Wikipedia JSONL entity snapshot."""
    if not path.is_file():
        raise FileNotFoundError(f"Snapshot file not found: {path}")
    size = path.stat().st_size
    if size > max_file_bytes:
        raise ValueError(f"Snapshot exceeds max_file_bytes ({size} > {max_file_bytes})")

    entities: list[CanonicalEntity] = []
    reasons: list[str] = []
    rejected = 0

    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            if len(entities) >= max_records:
                break
            line = raw_line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as exc:
                rejected += 1
                reasons.append(f"line {line_no}: invalid JSON ({exc})")
                continue

            lic = str(rec.get("source_license", "")).strip()
            if lic not in ALLOWED_LICENSES:
                rejected += 1
                reasons.append(f"line {line_no}: disallowed or missing license '{lic}'")
                continue

            cid = str(rec.get("canonical_id", "")).strip()
            name = str(rec.get("display_name", "")).strip()
            etype = str(rec.get("entity_type", "")).strip()
            if not cid or not name or not etype:
                rejected += 1
                reasons.append(f"line {line_no}: missing required canonical_id/display_name/entity_type")
                continue

            raw_aliases = rec.get("aliases", [name])
            aliases = tuple(
                AliasRecord(
                    surface=str(a),
                    normalized=fold_unicode(str(a)),
                    language=str(rec.get("language", "en")),
                )
                for a in raw_aliases
                if str(a).strip()
            )
            cats = tuple(str(c) for c in rec.get("categories", ["General"]) if str(c).strip())
            entities.append(
                CanonicalEntity(
                    canonical_id=cid,
                    display_name=name,
                    normalized_name=fold_unicode(name),
                    entity_type=etype,
                    categories=cats or ("General",),
                    aliases=aliases or (AliasRecord(surface=name, normalized=fold_unicode(name)),),
                    attributes=dict(rec.get("attributes", {})),
                    corpus_frequency_pmw=float(rec.get("corpus_frequency_pmw", 2.0)),
                    contextual_familiarity=float(rec.get("contextual_familiarity", 0.35)),
                    editorial_memorability=float(rec.get("editorial_memorability", 0.65)),
                    type_rarity=float(rec.get("type_rarity", 0.40)),
                    source_ref=str(rec.get("source_ref", f"snapshot:{path.name}")),
                    source_license=lic,
                    revision_id=str(rec.get("revision_id", revision_id)),
                    first_attested_year=rec.get("first_attested_year"),
                    last_attested_year=rec.get("last_attested_year"),
                    language=str(rec.get("language", "en")),
                )
            )

    return SnapshotImportResult(
        imported_count=len(entities),
        rejected_count=rejected,
        rejected_reasons=tuple(reasons[:25]),
        entities=tuple(entities),
    )
