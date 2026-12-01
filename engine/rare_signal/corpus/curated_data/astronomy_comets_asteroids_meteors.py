"""Curated periodic comets, named asteroids, dwarf planets, and meteor showers."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ast(
    cid: str,
    etype: str,
    name: str,
    orbital_zone: str,
    discovery_year: int,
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
        canonical_id=f"minor_body:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science",),
        aliases=tuple(recs),
        attributes={"orbital_zone": orbital_zone.lower(), "discovery_year": discovery_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="iau-mpc-2026:small-bodies",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.06-r1",
    )


def load_astronomy_comets_asteroids_meteors_entities() -> list[CanonicalEntity]:
    """Return curated comets, minor planets, dwarf planets, and meteor streams."""
    return [
        _ast("halleys_comet", "comet", "Halley's Comet", "periodic", 1758, pmw=3.2, fam=0.72, mem=0.69, aliases=("1P/Halley",)),
        _ast("hale_bopp", "comet", "Comet Hale-Bopp", "oort_cloud", 1995, pmw=1.4, fam=0.43, mem=0.86, aliases=("Hale-Bopp",)),
        _ast("shoemaker_levy_9", "comet", "Shoemaker-Levy 9", "jovian", 1993, pmw=0.92, fam=0.30, mem=0.91),
        _ast("churyumov_gerasimenko", "comet", "67P/Churyumov-Gerasimenko", "jupiter_family", 1969, pmw=0.48, fam=0.15, mem=0.95),
        _ast("encke_comet", "comet", "Comet Encke", "periodic", 1786, pmw=0.44, fam=0.14, mem=0.94, aliases=("2P/Encke",)),
        _ast("hyakutake", "comet", "Comet Hyakutake", "oort_cloud", 1996, pmw=0.51, fam=0.17, mem=0.93),
        _ast("neowise", "comet", "Comet NEOWISE", "oort_cloud", 2020, pmw=1.2, fam=0.37, mem=0.88),
        _ast("borisov", "interstellar_object", "2I/Borisov", "interstellar", 2019, pmw=0.67, fam=0.22, mem=0.92),
        _ast("oumuamua", "interstellar_object", "1I/'Oumuamua", "interstellar", 2017, pmw=1.5, fam=0.44, mem=0.87, aliases=("Oumuamua",)),
        _ast("ceres", "dwarf_planet", "Ceres", "main_belt", 1801, pmw=2.9, fam=0.68, mem=0.74),
        _ast("pallas", "asteroid", "2 Pallas", "main_belt", 1802, pmw=0.78, fam=0.25, mem=0.91, aliases=("Pallas",)),
        _ast("juno_asteroid", "asteroid", "3 Juno", "main_belt", 1804, pmw=0.71, fam=0.23, mem=0.91),
        _ast("vesta", "asteroid", "4 Vesta", "main_belt", 1807, pmw=1.8, fam=0.50, mem=0.84, aliases=("Vesta",)),
        _ast("hygiea", "asteroid", "10 Hygiea", "main_belt", 1849, pmw=0.39, fam=0.12, mem=0.95),
        _ast("eros_433", "asteroid", "433 Eros", "near_earth", 1898, pmw=0.64, fam=0.20, mem=0.92),
        _ast("apophis", "asteroid", "99942 Apophis", "near_earth", 2004, pmw=1.1, fam=0.35, mem=0.88, aliases=("Apophis",)),
        _ast("bennu", "asteroid", "101955 Bennu", "near_earth", 1999, pmw=1.3, fam=0.40, mem=0.87, aliases=("Bennu",)),
        _ast("ryugu", "asteroid", "162173 Ryugu", "near_earth", 1999, pmw=0.96, fam=0.31, mem=0.89, aliases=("Ryugu",)),
        _ast("psyche_16", "asteroid", "16 Psyche", "main_belt", 1852, pmw=0.73, fam=0.24, mem=0.91),
        _ast("didymos", "asteroid", "65803 Didymos", "near_earth", 1996, pmw=0.54, fam=0.17, mem=0.94),
        _ast("dimorphos", "asteroid", "Dimorphos", "near_earth", 2003, pmw=0.69, fam=0.22, mem=0.92),
        _ast("chiron", "centaur", "2060 Chiron", "centaur", 1977, pmw=0.47, fam=0.15, mem=0.94),
        _ast("pluto", "dwarf_planet", "Pluto", "kuiper_belt", 1930, pmw=7.8, fam=0.90, mem=0.34),
        _ast("eris", "dwarf_planet", "Eris", "scattered_disc", 2005, pmw=1.9, fam=0.53, mem=0.82),
        _ast("haumea", "dwarf_planet", "Haumea", "kuiper_belt", 2004, pmw=1.1, fam=0.35, mem=0.88),
        _ast("makemake", "dwarf_planet", "Makemake", "kuiper_belt", 2005, pmw=1.0, fam=0.33, mem=0.89),
        _ast("sedna", "minor_planet", "90377 Sedna", "detached_disc", 2003, pmw=0.84, fam=0.27, mem=0.90, aliases=("Sedna",)),
        _ast("quaoar", "minor_planet", "50000 Quaoar", "kuiper_belt", 2002, pmw=0.45, fam=0.14, mem=0.94, aliases=("Quaoar",)),
        _ast("arrokoth", "minor_planet", "486958 Arrokoth", "kuiper_belt", 2014, pmw=0.57, fam=0.18, mem=0.93, aliases=("Arrokoth",)),
        _ast("perseids", "meteor_shower", "Perseids", "perseus", 36, pmw=2.5, fam=0.64, mem=0.77),
        _ast("leonids", "meteor_shower", "Leonids", "leo", 902, pmw=1.6, fam=0.46, mem=0.84),
        _ast("geminids", "meteor_shower", "Geminids", "gemini", 1862, pmw=1.8, fam=0.49, mem=0.83),
        _ast("quadrantids", "meteor_shower", "Quadrantids", "bootes", 1825, pmw=0.53, fam=0.17, mem=0.93),
        _ast("eta_aquariids", "meteor_shower", "Eta Aquariids", "aquarius", 401, pmw=0.38, fam=0.12, mem=0.95),
        _ast("orionids", "meteor_shower", "Orionids", "orion", 1864, pmw=0.79, fam=0.25, mem=0.91),
        _ast("draconids", "meteor_shower", "Draconids", "draco", 1900, pmw=0.41, fam=0.13, mem=0.94),
        _ast("taurids", "meteor_shower", "Taurids", "taurus", 1869, pmw=0.56, fam=0.18, mem=0.93),
        _ast("ursids", "meteor_shower", "Ursids", "ursa_minor", 1900, pmw=0.27, fam=0.08, mem=0.96),
        _ast("chelyabinsk", "bolide", "Chelyabinsk Meteor", "earth_crossing", 2013, pmw=1.3, fam=0.40, mem=0.87),
        _ast("tunguska_event", "bolide", "Tunguska Event", "siberia", 1908, pmw=1.7, fam=0.48, mem=0.84),
    ]
