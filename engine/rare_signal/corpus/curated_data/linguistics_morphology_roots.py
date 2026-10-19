"""Curated linguistic terms, writing systems, language isolates, and rare morphological roots."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _lg(
    cid: str,
    etype: str,
    name: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
    year: int | None = None,
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"ling_term:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Language & Linguistics",),
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.43,
        source_ref="glottolog-wikidata-cc-by-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_linguistics_morphology_entities() -> list[CanonicalEntity]:
    """Return extended world languages, isolates, writing systems, and linguistic words."""
    return [
        _lg("korean", "language", "Korean", {"isolate": True, "continent": "asia"}, pmw=42.0, fam=0.96, mem=0.18),
        _lg("japanese_lang", "language", "Japanese", {"family": "japonic", "continent": "asia"}, pmw=76.0, fam=0.98, mem=0.12),
        _lg("finnish", "language", "Finnish", {"family": "uralic", "continent": "europe"}, pmw=16.0, fam=0.86, mem=0.36),
        _lg("welsh", "language", "Welsh", {"family": "celtic", "continent": "europe"}, pmw=22.0, fam=0.89, mem=0.31),
        _lg("breton", "language", "Breton", {"family": "celtic", "continent": "europe"}, pmw=2.4, fam=0.39, mem=0.81),
        _lg("occitan", "language", "Occitan", {"family": "romance", "continent": "europe"}, pmw=1.8, fam=0.32, mem=0.84),
        _lg("romansh", "language", "Romansh", {"family": "romance", "continent": "europe"}, pmw=1.2, fam=0.24, mem=0.89),
        _lg("galician", "language", "Galician", {"family": "romance", "continent": "europe"}, pmw=2.8, fam=0.43, mem=0.77),
        _lg("swahili", "language", "Swahili", {"family": "bantu", "continent": "africa"}, pmw=11.0, fam=0.83, mem=0.41),
        _lg("yoruba", "language", "Yoruba", {"family": "niger_congo", "continent": "africa"}, pmw=4.1, fam=0.56, mem=0.69),
        _lg("xhosa", "language", "Xhosa", {"family": "bantu", "continent": "africa"}, pmw=3.2, fam=0.49, mem=0.76),
        _lg("guaraní", "language", "Guarani", {"family": "tupian", "continent": "south america"}, pmw=2.1, fam=0.36, mem=0.83),
        _lg("aymara", "language", "Aymara", {"family": "aymaran", "continent": "south america"}, pmw=1.3, fam=0.25, mem=0.88),
        _lg("nahuatl", "language", "Nahuatl", {"family": "uto_aztecan", "continent": "north america"}, pmw=3.4, fam=0.51, mem=0.74),
        _lg("cherokee", "language", "Cherokee", {"family": "iroquoian", "continent": "north america"}, pmw=9.8, fam=0.79, mem=0.45),
        _lg("inuktitut", "language", "Inuktitut", {"family": "eskimo_aleut", "continent": "north america"}, pmw=1.9, fam=0.34, mem=0.86),
        _lg("ket", "language", "Ket", {"family": "yeniseian", "continent": "asia"}, pmw=0.3, fam=0.08, mem=0.94),
        _lg("nivkh", "language", "Nivkh", {"isolate": True, "continent": "asia"}, pmw=0.4, fam=0.09, mem=0.95),
        _lg("hadza", "language", "Hadza", {"isolate": True, "continent": "africa"}, pmw=0.5, fam=0.11, mem=0.94),
        _lg("sandawe", "language", "Sandawe", {"isolate": True, "continent": "africa"}, pmw=0.4, fam=0.09, mem=0.93),
        _lg("devanagari", "writing_system", "Devanagari", {"continent": "asia"}, pmw=2.9, fam=0.46, mem=0.78, year=1000),
        _lg("hiragana", "writing_system", "Hiragana", {"continent": "asia"}, pmw=4.1, fam=0.59, mem=0.69, year=800),
        _lg("katakana", "writing_system", "Katakana", {"continent": "asia"}, pmw=3.8, fam=0.56, mem=0.71, year=800),
        _lg("geez", "writing_system", "Ge'ez", {"continent": "africa"}, pmw=1.1, fam=0.22, mem=0.90, year=400),
        _lg("ogham", "writing_system", "Ogham", {"continent": "europe"}, pmw=1.3, fam=0.26, mem=0.89, year=400),
        _lg("linear_b", "writing_system", "Linear B", {"continent": "europe"}, pmw=1.8, fam=0.33, mem=0.88, year=-1450),
        _lg("cuneiform", "writing_system", "Cuneiform", {"continent": "asia"}, pmw=5.1, fam=0.69, mem=0.59, year=-3200),
    ]
