"""Curated classical rhetoric figures, prosody meters, grammatical cases, and phonetic terms."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ling(
    cid: str,
    etype: str,
    name: str,
    subfield: str,
    origin: str,
    *,
    pmw: float,
    fam: float,
    mem: float,
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    recs = [AliasRecord(surface=name, normalized=fold_unicode(name), language="en")] + [
        AliasRecord(surface=a, normalized=fold_unicode(a), language="en") for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"ling_rhet:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Language & Linguistics", "Literature & Mythology"),
        aliases=tuple(recs),
        attributes={"subfield": subfield.lower(), "origin": origin.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="silva-rhetoricae-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_linguistics_rhetoric_prosody_entities() -> list[CanonicalEntity]:
    """Return curated rhetorical devices, poetic meters, and linguistic morphology terms."""
    return [
        _ling("chiasmus", "rhetorical_figure", "Chiasmus", "syntax", "Greek", pmw=0.92, fam=0.29, mem=0.94),
        _ling("synecdoche", "rhetorical_figure", "Synecdoche", "trope", "Greek", pmw=1.6, fam=0.45, mem=0.89),
        _ling("metonymy", "rhetorical_figure", "Metonymy", "trope", "Greek", pmw=1.9, fam=0.51, mem=0.85),
        _ling("litotes", "rhetorical_figure", "Litotes", "irony", "Greek", pmw=0.78, fam=0.25, mem=0.95),
        _ling("zeugma", "rhetorical_figure", "Zeugma", "grammar", "Greek", pmw=0.49, fam=0.16, mem=0.96),
        _ling("asyndeton", "rhetorical_figure", "Asyndeton", "conjunction", "Greek", pmw=0.56, fam=0.18, mem=0.93),
        _ling("polysyndeton", "rhetorical_figure", "Polysyndeton", "conjunction", "Greek", pmw=0.44, fam=0.14, mem=0.94),
        _ling("anaphora_rhet", "rhetorical_figure", "Anaphora", "repetition", "Greek", pmw=1.8, fam=0.49, mem=0.84),
        _ling("epistrophe", "rhetorical_figure", "Epistrophe", "repetition", "Greek", pmw=0.39, fam=0.12, mem=0.94),
        _ling("hendiadys", "rhetorical_figure", "Hendiadys", "coordination", "Greek", pmw=0.26, fam=0.08, mem=0.97),
        _ling("aposiopesis", "rhetorical_figure", "Aposiopesis", "ellipsis", "Greek", pmw=0.22, fam=0.07, mem=0.96),
        _ling("catachresis", "rhetorical_figure", "Catachresis", "metaphor", "Greek", pmw=0.34, fam=0.11, mem=0.95),
        _ling("iambic_pentameter", "poetic_meter", "Iambic Pentameter", "accentual_syllabic", "English", pmw=3.2, fam=0.74, mem=0.61),
        _ling("dactylic_hexameter", "poetic_meter", "Dactylic Hexameter", "quantitative", "Greek", pmw=0.95, fam=0.31, mem=0.91),
        _ling("trochaic_tetrameter", "poetic_meter", "Trochaic Tetrameter", "accentual_syllabic", "Finnish", pmw=0.42, fam=0.14, mem=0.93),
        _ling("spondee", "poetic_meter", "Spondee", "foot", "Greek", pmw=0.51, fam=0.17, mem=0.92),
        _ling("anapest", "poetic_meter", "Anapest", "foot", "Greek", pmw=0.58, fam=0.19, mem=0.91),
        _ling("ergative_case", "grammatical_case", "Ergative Case", "morphosyntax", "Basque", pmw=0.74, fam=0.23, mem=0.92),
        _ling("ablative_case", "grammatical_case", "Ablative Case", "morphology", "Latin", pmw=1.5, fam=0.43, mem=0.84),
        _ling("vocative_case", "grammatical_case", "Vocative Case", "morphology", "Latin", pmw=1.1, fam=0.34, mem=0.88),
        _ling("locative_case", "grammatical_case", "Locative Case", "morphology", "Sanskrit", pmw=0.91, fam=0.29, mem=0.89),
        _ling("instrumental_case", "grammatical_case", "Instrumental Case", "morphology", "Slavic", pmw=1.2, fam=0.37, mem=0.85),
    ]
