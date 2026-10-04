"""Extended astronomy catalog: bright stars, constellations, exoplanets, and nebulae."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ac(
    prefix: str,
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
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Astronomy & Space",),
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref="iau-simbad-cc0-2026",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_astronomy_catalog_entities() -> list[CanonicalEntity]:
    """Return extended stars, constellations, and moons."""
    return [
        _ac("star", "polaris", "star", "Polaris", {"constellation": "ursa minor"}, pmw=11.0, fam=0.88, mem=0.31),
        _ac("star", "procyon", "star", "Procyon", {"constellation": "canis minor"}, pmw=2.1, fam=0.35, mem=0.82),
        _ac("star", "achernar", "star", "Achernar", {"constellation": "eridanus"}, pmw=0.9, fam=0.18, mem=0.91),
        _ac("star", "antares", "star", "Antares", {"constellation": "scorpius"}, pmw=4.3, fam=0.56, mem=0.67),
        _ac("star", "spica", "star", "Spica", {"constellation": "virgo"}, pmw=3.8, fam=0.51, mem=0.71),
        _ac("star", "pollux", "star", "Pollux", {"constellation": "gemini"}, pmw=3.2, fam=0.48, mem=0.72),
        _ac("star", "deneb", "star", "Deneb", {"constellation": "cygnus"}, pmw=2.7, fam=0.43, mem=0.77),
        _ac("star", "regulus", "star", "Regulus", {"constellation": "leo"}, pmw=3.5, fam=0.49, mem=0.70),
        _ac("star", "fomalhaut_b", "star", "Proxima Centauri", {"constellation": "centaurus"}, pmw=8.4, fam=0.79, mem=0.46, year=1915),
        _ac("star", "bellatrix", "star", "Bellatrix", {"constellation": "orion"}, pmw=4.8, fam=0.61, mem=0.64),
        _ac("star", "capella", "star", "Capella", {"constellation": "auriga"}, pmw=4.1, fam=0.53, mem=0.69),
        _ac("star", "arcturus", "star", "Arcturus", {"constellation": "bootes"}, pmw=5.2, fam=0.64, mem=0.60),
        _ac("constellation", "perseus", "constellation", "Perseus", {"hemisphere": "northern", "zodiac": False}, pmw=8.9, fam=0.76, mem=0.46),
        _ac("constellation", "pegasus", "constellation", "Pegasus", {"hemisphere": "northern", "zodiac": False}, pmw=14.0, fam=0.89, mem=0.29),
        _ac("constellation", "aquila", "constellation", "Aquila", {"hemisphere": "equatorial", "zodiac": False}, pmw=3.4, fam=0.45, mem=0.74),
        _ac("constellation", "auriga", "constellation", "Auriga", {"hemisphere": "northern", "zodiac": False}, pmw=2.2, fam=0.34, mem=0.82),
        _ac("constellation", "carina", "constellation", "Carina", {"hemisphere": "southern", "zodiac": False}, pmw=3.1, fam=0.41, mem=0.78),
        _ac("constellation", "eridanus", "constellation", "Eridanus", {"hemisphere": "southern", "zodiac": False}, pmw=1.8, fam=0.29, mem=0.86),
        _ac("constellation", "fornax", "constellation", "Fornax", {"hemisphere": "southern", "zodiac": False}, pmw=0.9, fam=0.18, mem=0.91),
        _ac("constellation", "lacerta", "constellation", "Lacerta", {"hemisphere": "northern", "zodiac": False}, pmw=0.7, fam=0.15, mem=0.92),
        _ac("constellation", "monoceros", "constellation", "Monoceros", {"hemisphere": "equatorial", "zodiac": False}, pmw=1.3, fam=0.24, mem=0.88),
        _ac("constellation", "pavo", "constellation", "Pavo", {"hemisphere": "southern", "zodiac": False}, pmw=0.8, fam=0.16, mem=0.91),
        _ac("constellation", "triangulum", "constellation", "Triangulum", {"hemisphere": "northern", "zodiac": False}, pmw=1.9, fam=0.31, mem=0.84),
        _ac("constellation", "vulpecula", "constellation", "Vulpecula", {"hemisphere": "northern", "zodiac": False}, pmw=0.6, fam=0.13, mem=0.93),
        _ac("moon", "dione", "natural_satellite", "Dione", {"parent_planet": "saturn"}, pmw=1.7, fam=0.29, mem=0.83, year=1684),
        _ac("moon", "tethys", "natural_satellite", "Tethys", {"parent_planet": "saturn"}, pmw=1.6, fam=0.28, mem=0.84, year=1684),
        _ac("moon", "phoebe", "natural_satellite", "Phoebe", {"parent_planet": "saturn"}, pmw=4.1, fam=0.51, mem=0.68, year=1899),
        _ac("moon", "proteus", "natural_satellite", "Proteus", {"parent_planet": "neptune"}, pmw=1.4, fam=0.25, mem=0.86, year=1989),
        _ac("moon", "puck", "natural_satellite", "Puck", {"parent_planet": "uranus"}, pmw=3.2, fam=0.45, mem=0.74, year=1985),
    ]
