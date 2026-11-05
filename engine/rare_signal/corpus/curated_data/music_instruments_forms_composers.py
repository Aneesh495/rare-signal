"""Curated world musical instruments, modal systems, Baroque/Romantic forms, and pioneers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _mus_item(
    cid: str,
    etype: str,
    name: str,
    family: str,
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
        canonical_id=f"mus_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts",),
        aliases=tuple(recs),
        attributes={"family": family.lower(), "origin": origin.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="mimo-organology-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_music_instruments_forms_entities() -> list[CanonicalEntity]:
    """Return curated world instruments, Baroque forms, and modal scales."""
    return [
        _mus_item("theremin", "musical_instrument", "Theremin", "electronic", "Russia", pmw=2.4, fam=0.57, mem=0.91),
        _mus_item("hurdy_gurdy", "musical_instrument", "Hurdy-gurdy", "chordophone", "Europe", pmw=1.1, fam=0.33, mem=0.93),
        _mus_item("nyckelharpa", "musical_instrument", "Nyckelharpa", "chordophone", "Sweden", pmw=0.22, fam=0.07, mem=0.96),
        _mus_item("kalimba", "musical_instrument", "Kalimba", "lamellophone", "Southern Africa", pmw=1.8, fam=0.44, mem=0.88, aliases=("Mbira",)),
        _mus_item("duduk", "musical_instrument", "Duduk", "woodwind", "Armenia", pmw=0.61, fam=0.19, mem=0.94),
        _mus_item("erhu", "musical_instrument", "Erhu", "chordophone", "China", pmw=1.2, fam=0.34, mem=0.90),
        _mus_item("shamisen", "musical_instrument", "Shamisen", "chordophone", "Japan", pmw=1.4, fam=0.38, mem=0.89),
        _mus_item("koto", "musical_instrument", "Koto", "chordophone", "Japan", pmw=1.9, fam=0.46, mem=0.86),
        _mus_item("kora", "musical_instrument", "Kora", "chordophone", "West Africa", pmw=0.89, fam=0.25, mem=0.92),
        _mus_item("balafon", "musical_instrument", "Balafon", "idiophone", "West Africa", pmw=0.43, fam=0.14, mem=0.94),
        _mus_item("oud", "musical_instrument", "Oud", "chordophone", "Middle East", pmw=1.6, fam=0.41, mem=0.88),
        _mus_item("qanon", "musical_instrument", "Qanun", "chordophone", "Middle East", pmw=0.39, fam=0.12, mem=0.94, aliases=("Kanun",)),
        _mus_item("sitar", "musical_instrument", "Sitar", "chordophone", "India", pmw=4.3, fam=0.78, mem=0.58),
        _mus_item("sarangi", "musical_instrument", "Sarangi", "chordophone", "India", pmw=0.46, fam=0.14, mem=0.93),
        _mus_item("santoor", "musical_instrument", "Santoor", "chordophone", "Kashmir", pmw=0.52, fam=0.16, mem=0.91, aliases=("Santur",)),
        _mus_item("didgeridoo", "musical_instrument", "Didgeridoo", "aerophone", "Australia", pmw=3.2, fam=0.73, mem=0.66),
        _mus_item("bandoneon", "musical_instrument", "Bandoneon", "free_reed", "Germany", pmw=0.77, fam=0.24, mem=0.92, aliases=("Bandoneón",)),
        _mus_item("serpent", "musical_instrument", "Serpent", "brass", "France", pmw=0.65, fam=0.17, mem=0.94),
        _mus_item("glass_harmonica", "musical_instrument", "Glass Armonica", "idiophone", "United States", pmw=0.58, fam=0.21, mem=0.95, aliases=("Glass Harmonica",)),
        _mus_item("ondes_martenot", "musical_instrument", "Ondes Martenot", "electronic", "France", pmw=0.34, fam=0.11, mem=0.96),
        _mus_item("berimbau", "musical_instrument", "Berimbau", "chordophone", "Brazil", pmw=0.61, fam=0.20, mem=0.92),
        _mus_item("steelpan", "musical_instrument", "Steelpan", "idiophone", "Trinidad and Tobago", pmw=1.5, fam=0.49, mem=0.84, aliases=("Steel Drum",)),
        _mus_item("harpsichord", "musical_instrument", "Harpsichord", "keyboard", "Europe", pmw=3.9, fam=0.76, mem=0.59),
        _mus_item("celesta", "musical_instrument", "Celesta", "idiophone", "France", pmw=1.2, fam=0.39, mem=0.89),
        _mus_item("sousaphone", "musical_instrument", "Sousaphone", "brass", "United States", pmw=1.4, fam=0.52, mem=0.81),
        _mus_item("fugue", "musical_form", "Fugue", "baroque", "Europe", pmw=3.1, fam=0.65, mem=0.76),
        _mus_item("chaconne", "musical_form", "Chaconne", "baroque", "Spain", pmw=0.62, fam=0.19, mem=0.92),
        _mus_item("passacaglia", "musical_form", "Passacaglia", "baroque", "Spain", pmw=0.55, fam=0.17, mem=0.93),
        _mus_item("toccata", "musical_form", "Toccata", "renaissance", "Italy", pmw=1.7, fam=0.45, mem=0.85),
        _mus_item("rondo", "musical_form", "Rondo", "classical", "Europe", pmw=2.1, fam=0.51, mem=0.78),
        _mus_item("mazurka", "musical_form", "Mazurka", "romantic", "Poland", pmw=1.3, fam=0.37, mem=0.87),
        _mus_item("polonaise", "musical_form", "Polonaise", "romantic", "Poland", pmw=1.4, fam=0.39, mem=0.86),
        _mus_item("nocturne", "musical_form", "Nocturne", "romantic", "Europe", pmw=2.9, fam=0.63, mem=0.74),
        _mus_item("phrygian_mode", "musical_scale", "Phrygian Mode", "diatonic", "Greece", pmw=0.72, fam=0.22, mem=0.91),
        _mus_item("mixolydian", "musical_scale", "Mixolydian Mode", "diatonic", "Greece", pmw=0.68, fam=0.21, mem=0.91),
        _mus_item("lydian_mode", "musical_scale", "Lydian Mode", "diatonic", "Greece", pmw=0.74, fam=0.23, mem=0.90),
    ]
