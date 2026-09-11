"""Curated astronomy and space exploration entity registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _astro(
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
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=name, normalized=fold_unicode(name))] + [
        AliasRecord(surface=a, normalized=fold_unicode(a)) for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Astronomy & Space",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.34,
        source_ref="iau-nasa-snapshot-2026",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_astronomy_entities() -> list[CanonicalEntity]:
    """Return planets, moons, constellations, bright stars, and spacecraft."""
    planets = [
        _astro("planet", "mercury", "planet", "Mercury", {"order_from_sun": 1, "rocky": True}, pmw=38.0, fam=0.95, mem=0.22),
        _astro("planet", "venus", "planet", "Venus", {"order_from_sun": 2, "rocky": True}, pmw=44.0, fam=0.96, mem=0.2),
        _astro("planet", "earth", "planet", "Earth", {"order_from_sun": 3, "rocky": True}, pmw=160.0, fam=0.99, mem=0.1),
        _astro("planet", "mars", "planet", "Mars", {"order_from_sun": 4, "rocky": True}, pmw=78.0, fam=0.98, mem=0.14),
        _astro("planet", "jupiter", "planet", "Jupiter", {"order_from_sun": 5, "gas_giant": True}, pmw=52.0, fam=0.96, mem=0.19),
        _astro("planet", "saturn", "planet", "Saturn", {"order_from_sun": 6, "gas_giant": True}, pmw=46.0, fam=0.95, mem=0.21),
        _astro("planet", "uranus", "planet", "Uranus", {"order_from_sun": 7, "ice_giant": True}, pmw=24.0, fam=0.89, mem=0.31, year=1781),
        _astro("planet", "neptune", "planet", "Neptune", {"order_from_sun": 8, "ice_giant": True}, pmw=25.0, fam=0.9, mem=0.3, year=1846),
    ]

    moons = [
        _astro("moon", "luna", "natural_satellite", "Moon", {"parent_planet": "earth"}, pmw=140.0, fam=0.99, mem=0.1, aliases=("Luna",)),
        _astro("moon", "phobos", "natural_satellite", "Phobos", {"parent_planet": "mars"}, pmw=4.1, fam=0.52, mem=0.69, year=1877),
        _astro("moon", "deimos", "natural_satellite", "Deimos", {"parent_planet": "mars"}, pmw=2.8, fam=0.41, mem=0.77, year=1877),
        _astro("moon", "io", "natural_satellite", "Io", {"parent_planet": "jupiter"}, pmw=6.2, fam=0.58, mem=0.68, year=1610),
        _astro("moon", "europa", "natural_satellite", "Europa", {"parent_planet": "jupiter"}, pmw=12.0, fam=0.73, mem=0.51, year=1610),
        _astro("moon", "ganymede", "natural_satellite", "Ganymede", {"parent_planet": "jupiter"}, pmw=5.4, fam=0.57, mem=0.66, year=1610),
        _astro("moon", "callisto", "natural_satellite", "Callisto", {"parent_planet": "jupiter"}, pmw=4.2, fam=0.5, mem=0.72, year=1610),
        _astro("moon", "amalthea", "natural_satellite", "Amalthea", {"parent_planet": "jupiter"}, pmw=0.9, fam=0.18, mem=0.91, year=1892),
        _astro("moon", "titan", "natural_satellite", "Titan", {"parent_planet": "saturn"}, pmw=15.0, fam=0.77, mem=0.46, year=1655),
        _astro("moon", "enceladus", "natural_satellite", "Enceladus", {"parent_planet": "saturn"}, pmw=3.7, fam=0.46, mem=0.79, year=1789),
        _astro("moon", "mimas", "natural_satellite", "Mimas", {"parent_planet": "saturn"}, pmw=2.1, fam=0.34, mem=0.84, year=1789),
        _astro("moon", "iapetus", "natural_satellite", "Iapetus", {"parent_planet": "saturn"}, pmw=1.4, fam=0.25, mem=0.89, year=1671),
        _astro("moon", "rhea", "natural_satellite", "Rhea", {"parent_planet": "saturn"}, pmw=1.9, fam=0.31, mem=0.81, year=1672),
        _astro("moon", "hyperion", "natural_satellite", "Hyperion", {"parent_planet": "saturn"}, pmw=2.2, fam=0.35, mem=0.8),
        _astro("moon", "miranda", "natural_satellite", "Miranda", {"parent_planet": "uranus"}, pmw=1.6, fam=0.27, mem=0.85, year=1948),
        _astro("moon", "titania", "natural_satellite", "Titania", {"parent_planet": "uranus"}, pmw=1.5, fam=0.26, mem=0.84, year=1787),
        _astro("moon", "oberon", "natural_satellite", "Oberon", {"parent_planet": "uranus"}, pmw=1.4, fam=0.25, mem=0.85, year=1787),
        _astro("moon", "umbriel", "natural_satellite", "Umbriel", {"parent_planet": "uranus"}, pmw=0.9, fam=0.17, mem=0.92, year=1851),
        _astro("moon", "ariel", "natural_satellite", "Ariel", {"parent_planet": "uranus"}, pmw=1.8, fam=0.29, mem=0.82, year=1851),
        _astro("moon", "triton", "natural_satellite", "Triton", {"parent_planet": "neptune"}, pmw=4.4, fam=0.51, mem=0.71, year=1846),
        _astro("moon", "nereid", "natural_satellite", "Nereid", {"parent_planet": "neptune"}, pmw=0.8, fam=0.16, mem=0.92, year=1949),
        _astro("moon", "charon", "natural_satellite", "Charon", {"parent_planet": "pluto"}, pmw=3.9, fam=0.49, mem=0.75, year=1978),
    ]

    constellations = [
        _astro("constellation", "orion", "constellation", "Orion", {"hemisphere": "equatorial", "zodiac": False}, pmw=14.0, fam=0.83, mem=0.38),
        _astro("constellation", "ursa_major", "constellation", "Ursa Major", {"hemisphere": "northern", "zodiac": False}, pmw=6.8, fam=0.64, mem=0.54),
        _astro("constellation", "cassiopeia", "constellation", "Cassiopeia", {"hemisphere": "northern", "zodiac": False}, pmw=5.1, fam=0.55, mem=0.66),
        _astro("constellation", "cygnus", "constellation", "Cygnus", {"hemisphere": "northern", "zodiac": False}, pmw=3.2, fam=0.42, mem=0.74),
        _astro("constellation", "lyra", "constellation", "Lyra", {"hemisphere": "northern", "zodiac": False}, pmw=3.5, fam=0.45, mem=0.72),
        _astro("constellation", "andromeda", "constellation", "Andromeda", {"hemisphere": "northern", "zodiac": False}, pmw=11.0, fam=0.75, mem=0.47),
        _astro("constellation", "draco", "constellation", "Draco", {"hemisphere": "northern", "zodiac": False}, pmw=4.1, fam=0.49, mem=0.69),
        _astro("constellation", "bootes", "constellation", "Bootes", {"hemisphere": "northern", "zodiac": False}, pmw=1.2, fam=0.22, mem=0.89),
        _astro("constellation", "centaurus", "constellation", "Centaurus", {"hemisphere": "southern", "zodiac": False}, pmw=4.8, fam=0.52, mem=0.67),
        _astro("constellation", "crux", "constellation", "Crux", {"hemisphere": "southern", "zodiac": False}, pmw=2.1, fam=0.33, mem=0.84),
        _astro("constellation", "hydra", "constellation", "Hydra", {"hemisphere": "southern", "zodiac": False}, pmw=5.4, fam=0.54, mem=0.64),
        _astro("constellation", "phoenix", "constellation", "Phoenix", {"hemisphere": "southern", "zodiac": False}, pmw=7.2, fam=0.56, mem=0.61),
        _astro("constellation", "tucana", "constellation", "Tucana", {"hemisphere": "southern", "zodiac": False}, pmw=0.9, fam=0.17, mem=0.91),
        _astro("constellation", "horologium", "constellation", "Horologium", {"hemisphere": "southern", "zodiac": False}, pmw=0.5, fam=0.11, mem=0.94),
        _astro("constellation", "scorpius", "constellation", "Scorpius", {"hemisphere": "southern", "zodiac": True}, pmw=6.2, fam=0.66, mem=0.53),
        _astro("constellation", "aquarius", "constellation", "Aquarius", {"hemisphere": "equatorial", "zodiac": True}, pmw=9.4, fam=0.74, mem=0.45),
        _astro("constellation", "ophiuchus", "constellation", "Ophiuchus", {"hemisphere": "equatorial", "zodiac": False}, pmw=1.7, fam=0.29, mem=0.9),
    ]

    stars_spacecraft = [
        _astro("star", "sirius", "star", "Sirius", {"constellation": "canis major"}, pmw=16.0, fam=0.81, mem=0.42),
        _astro("star", "betelgeuse", "star", "Betelgeuse", {"constellation": "orion"}, pmw=9.8, fam=0.72, mem=0.53),
        _astro("star", "rigel", "star", "Rigel", {"constellation": "orion"}, pmw=4.3, fam=0.49, mem=0.71),
        _astro("star", "vega", "star", "Vega", {"constellation": "lyra"}, pmw=8.1, fam=0.64, mem=0.56),
        _astro("star", "aldebaran", "star", "Aldebaran", {"constellation": "taurus"}, pmw=2.4, fam=0.36, mem=0.81),
        _astro("star", "altair", "star", "Altair", {"constellation": "aquila"}, pmw=3.1, fam=0.41, mem=0.76),
        _astro("star", "fomalhaut", "star", "Fomalhaut", {"constellation": "piscis austrinus"}, pmw=1.2, fam=0.21, mem=0.91),
        _astro("star", "canopus", "star", "Canopus", {"constellation": "carina"}, pmw=2.1, fam=0.32, mem=0.84),
        _astro("spacecraft", "voyager_1", "spacecraft", "Voyager 1", {"agency": "nasa"}, pmw=12.0, fam=0.79, mem=0.45, year=1977),
        _astro("spacecraft", "cassini", "spacecraft", "Cassini", {"agency": "nasa"}, pmw=7.8, fam=0.63, mem=0.61, year=1997),
        _astro("spacecraft", "rosetta", "spacecraft", "Rosetta", {"agency": "esa"}, pmw=5.1, fam=0.53, mem=0.69, year=2004),
        _astro("spacecraft", "bepicolombo", "spacecraft", "BepiColombo", {"agency": "esa"}, pmw=1.1, fam=0.2, mem=0.92, year=2018),
    ]

    return planets + moons + constellations + stars_spacecraft
