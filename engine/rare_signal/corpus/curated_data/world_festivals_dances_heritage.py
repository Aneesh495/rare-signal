"""Curated UNESCO intangible cultural heritage dances, theatrical arts, and world festivals."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _her(
    cid: str,
    etype: str,
    name: str,
    continent: str,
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
        canonical_id=f"unesco_int:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Music & Arts", "History & Politics"),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), "origin": origin.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="unesco-ich-2026:heritage",
        source_license="CC-BY-3.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_world_festivals_dances_entities() -> list[CanonicalEntity]:
    """Return curated traditional dances, theatrical arts, and UNESCO festivals."""
    return [
        _her("kabuki", "theatrical_art", "Kabuki", "Asia", "Japan", pmw=2.9, fam=0.67, mem=0.77),
        _her("noh_theater", "theatrical_art", "Noh", "Asia", "Japan", pmw=1.8, fam=0.47, mem=0.88),
        _her("bunraku", "theatrical_art", "Bunraku", "Asia", "Japan", pmw=0.48, fam=0.15, mem=0.95),
        _her("wayang_kulit", "theatrical_art", "Wayang Kulit", "Asia", "Indonesia", pmw=0.62, fam=0.19, mem=0.95),
        _her("kathakali", "dance_form", "Kathakali", "Asia", "India", pmw=0.55, fam=0.17, mem=0.94),
        _her("bharatanatyam", "dance_form", "Bharatanatyam", "Asia", "India", pmw=0.92, fam=0.28, mem=0.92),
        _her("flamenco", "dance_form", "Flamenco", "Europe", "Spain", pmw=4.6, fam=0.81, mem=0.51),
        _her("fado", "musical_tradition", "Fado", "Europe", "Portugal", pmw=1.7, fam=0.45, mem=0.88),
        _her("tarantella", "dance_form", "Tarantella", "Europe", "Italy", pmw=1.2, fam=0.36, mem=0.89),
        _her("sardana", "dance_form", "Sardana", "Europe", "Catalonia", pmw=0.39, fam=0.12, mem=0.93),
        _her("csardas", "dance_form", "Csardas", "Europe", "Hungary", pmw=0.44, fam=0.14, mem=0.94, aliases=("Czardas",)),
        _her("mazurka_dance", "dance_form", "Polka", "Europe", "Bohemia", pmw=3.8, fam=0.77, mem=0.56),
        _her("gamelan", "musical_tradition", "Gamelan", "Asia", "Java/Bali", pmw=1.6, fam=0.43, mem=0.91),
        _her("kuchipudi", "dance_form", "Kuchipudi", "Asia", "India", pmw=0.34, fam=0.11, mem=0.94),
        _her("odissi", "dance_form", "Odissi", "Asia", "India", pmw=0.36, fam=0.11, mem=0.93),
        _her("haka", "dance_form", "Haka", "Oceania", "New Zealand", pmw=4.1, fam=0.79, mem=0.61),
        _her("cueca", "dance_form", "Cueca", "South America", "Chile", pmw=0.52, fam=0.16, mem=0.92),
        _her("marinera", "dance_form", "Marinera", "South America", "Peru", pmw=0.31, fam=0.10, mem=0.94),
        _her("milonga", "dance_form", "Milonga", "South America", "Argentina/Uruguay", pmw=0.88, fam=0.27, mem=0.91),
        _her("nowruz", "festival", "Nowruz", "Asia", "Iran/Central Asia", pmw=2.4, fam=0.57, mem=0.83, aliases=("Navruz",)),
        _her("intiraymi", "festival", "Inti Raymi", "South America", "Peru", pmw=0.59, fam=0.18, mem=0.94),
        _her("songkran", "festival", "Songkran", "Asia", "Thailand", pmw=1.7, fam=0.46, mem=0.86),
        _her("obon", "festival", "Obon", "Asia", "Japan", pmw=1.1, fam=0.34, mem=0.89),
        _her("up_helly_aa", "festival", "Up Helly Aa", "Europe", "Shetland", pmw=0.45, fam=0.15, mem=0.96),
        _her("timkat", "festival", "Timkat", "Africa", "Ethiopia", pmw=0.38, fam=0.12, mem=0.95),
    ]
