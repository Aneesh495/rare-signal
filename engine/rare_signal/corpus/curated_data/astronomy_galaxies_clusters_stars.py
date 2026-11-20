"""Curated galaxies, globular clusters, variable stars, pulsars, and radio sources."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _gal(
    cid: str,
    etype: str,
    name: str,
    constellation: str,
    distance_ly: float,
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
        canonical_id=f"astro_gal:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Astronomy & Space",),
        aliases=tuple(recs),
        attributes={"constellation": constellation.lower(), "distance_ly": distance_ly},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="simbad-cds-2026:deep_sky",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_astronomy_galaxies_stars_entities() -> list[CanonicalEntity]:
    """Return curated galaxies, bright stars, pulsars, and globular clusters."""
    return [
        _gal("triangulum", "galaxy", "Triangulum Galaxy", "Triangulum", 2730000.0, pmw=1.3, fam=0.39, mem=0.87, aliases=("M33",)),
        _gal("sombrero_galaxy", "galaxy", "Sombrero Galaxy", "Virgo", 29300000.0, pmw=1.1, fam=0.35, mem=0.90, aliases=("M104",)),
        _gal("whirlpool_galaxy", "galaxy", "Whirlpool Galaxy", "Canes Venatici", 23000000.0, pmw=1.4, fam=0.42, mem=0.86, aliases=("M51",)),
        _gal("centaurus_a", "galaxy", "Centaurus A", "Centaurus", 12000000.0, pmw=0.88, fam=0.26, mem=0.91, aliases=("NGC 5128",)),
        _gal("hoags_object", "galaxy", "Hoag's Object", "Serpens", 612800000.0, pmw=0.34, fam=0.11, mem=0.96),
        _gal("large_magellanic", "galaxy", "Large Magellanic Cloud", "Dorado", 163000.0, pmw=2.4, fam=0.61, mem=0.77, aliases=("LMC",)),
        _gal("sagittarius_a_star", "black_hole", "Sagittarius A*", "Sagittarius", 26670.0, pmw=2.9, fam=0.64, mem=0.81),
        _gal("m87_star", "black_hole", "M87*", "Virgo", 53500000.0, pmw=1.8, fam=0.48, mem=0.85, aliases=("Powehi",)),
        _gal("cygnus_x1", "black_hole", "Cygnus X-1", "Cygnus", 7200.0, pmw=1.6, fam=0.44, mem=0.87),
        _gal("ton_618", "quasar", "TON 618", "Canes Venatici", 10400000000.0, pmw=0.49, fam=0.16, mem=0.95),
        _gal("3c_273", "quasar", "3C 273", "Virgo", 2440000000.0, pmw=0.58, fam=0.18, mem=0.94),
        _gal("aldebaran", "star", "Aldebaran", "Taurus", 65.3, pmw=2.6, fam=0.63, mem=0.79),
        _gal("fomalhaut", "star", "Fomalhaut", "Piscis Austrinus", 25.1, pmw=1.2, fam=0.35, mem=0.91),
        _gal("achernar", "star", "Achernar", "Eridanus", 139.0, pmw=0.74, fam=0.22, mem=0.92),
        _gal("canopus", "star", "Canopus", "Carina", 310.0, pmw=2.1, fam=0.54, mem=0.84),
        _gal("altair_star", "star", "Altair", "Aquila", 16.7, pmw=2.8, fam=0.66, mem=0.76),
        _gal("deneb", "star", "Deneb", "Cygnus", 2615.0, pmw=1.9, fam=0.52, mem=0.84),
        _gal("antares", "star", "Antares", "Scorpius", 550.0, pmw=2.7, fam=0.64, mem=0.78),
        _gal("procyon", "star", "Procyon", "Canis Minor", 11.46, pmw=1.4, fam=0.41, mem=0.87),
        _gal("omega_centauri", "star_cluster", "Omega Centauri", "Centaurus", 15800.0, pmw=0.81, fam=0.25, mem=0.91, aliases=("NGC 5139",)),
        _gal("pleiades", "star_cluster", "Pleiades", "Taurus", 444.0, pmw=3.8, fam=0.79, mem=0.61, aliases=("Messier 45", "Seven Sisters")),
        _gal("crab_pulsar", "pulsar", "Crab Pulsar", "Taurus", 6500.0, pmw=0.56, fam=0.17, mem=0.93, aliases=("PSR B0531+21",)),
    ]
