"""Extended geographic entities: lakes, deserts, straits, volcanoes, and subnational states."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _gx(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
    continent: str,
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
        categories=("Geography",),
        aliases=tuple(alias_recs),
        attributes={"continent": continent.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.39,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_geography_extended_entities() -> list[CanonicalEntity]:
    """Return extended geographic features, lakes, deserts, volcanoes, and subnational states."""
    lakes = [
        _gx("lake", "baikal", "lake", "Lake Baikal", "Asia", {"freshwater": True, "max_depth_m": 1642}, pmw=4.1, fam=0.59, mem=0.73, aliases=("Baikal",)),
        _gx("lake", "tanganyika", "lake", "Lake Tanganyika", "Africa", {"freshwater": True, "max_depth_m": 1470}, pmw=2.3, fam=0.41, mem=0.81, aliases=("Tanganyika",)),
        _gx("lake", "titicaca", "lake", "Lake Titicaca", "South America", {"freshwater": True, "max_depth_m": 281}, pmw=4.8, fam=0.65, mem=0.68, aliases=("Titicaca",)),
        _gx("lake", "caspian_sea", "lake", "Caspian Sea", "Asia", {"freshwater": False, "max_depth_m": 1025}, pmw=7.2, fam=0.76, mem=0.52),
        _gx("lake", "superior", "lake", "Lake Superior", "North America", {"freshwater": True, "max_depth_m": 406}, pmw=11.0, fam=0.88, mem=0.32),
        _gx("lake", "vostok", "lake", "Lake Vostok", "Antarctica", {"freshwater": True, "subglacial": True}, pmw=1.2, fam=0.25, mem=0.91, year=1996),
        _gx("lake", "maracaibo", "lake", "Lake Maracaibo", "South America", {"freshwater": False}, pmw=1.8, fam=0.33, mem=0.84),
        _gx("lake", "balaton", "lake", "Lake Balaton", "Europe", {"freshwater": True}, pmw=1.5, fam=0.29, mem=0.85),
        _gx("lake", "ladoga", "lake", "Lake Ladoga", "Europe", {"freshwater": True}, pmw=1.4, fam=0.27, mem=0.86),
        _gx("lake", "issyk_kul", "lake", "Issyk-Kul", "Asia", {"freshwater": False}, pmw=0.6, fam=0.14, mem=0.93),
    ]

    deserts_volcanoes = [
        _gx("desert", "sahara", "desert", "Sahara", "Africa", {"arid": True}, pmw=26.0, fam=0.97, mem=0.14),
        _gx("desert", "atacama", "desert", "Atacama Desert", "South America", {"arid": True}, pmw=4.9, fam=0.63, mem=0.69, aliases=("Atacama",)),
        _gx("desert", "namib", "desert", "Namib Desert", "Africa", {"arid": True}, pmw=2.4, fam=0.42, mem=0.82, aliases=("Namib",)),
        _gx("desert", "gobi", "desert", "Gobi Desert", "Asia", {"arid": True}, pmw=9.8, fam=0.84, mem=0.41, aliases=("Gobi",)),
        _gx("desert", "taklamakan", "desert", "Taklamakan Desert", "Asia", {"arid": True}, pmw=1.3, fam=0.26, mem=0.89),
        _gx("desert", "kalahari", "desert", "Kalahari Desert", "Africa", {"arid": True}, pmw=5.2, fam=0.67, mem=0.61),
        _gx("desert", "karakum", "desert", "Karakum Desert", "Asia", {"arid": True}, pmw=0.9, fam=0.19, mem=0.91),
        _gx("volcano", "vesuvius", "mountain", "Mount Vesuvius", "Europe", {"volcanic": True, "elevation_m": 1281}, pmw=11.0, fam=0.88, mem=0.35, aliases=("Vesuvius",)),
        _gx("volcano", "krakatoa", "mountain", "Krakatoa", "Asia", {"volcanic": True, "elevation_m": 813}, pmw=6.2, fam=0.76, mem=0.56),
        _gx("volcano", "cotopaxi", "mountain", "Cotopaxi", "South America", {"volcanic": True, "elevation_m": 5897}, pmw=1.9, fam=0.35, mem=0.86),
        _gx("volcano", "eyjafjallajokull", "mountain", "Eyjafjallajokull", "Europe", {"volcanic": True, "elevation_m": 1651}, pmw=2.4, fam=0.44, mem=0.90),
        _gx("volcano", "nyiragongo", "mountain", "Mount Nyiragongo", "Africa", {"volcanic": True, "elevation_m": 3470}, pmw=0.8, fam=0.17, mem=0.92),
    ]

    straits_rivers_cities = [
        _gx("strait", "bosporus", "sea_or_ocean", "Bosporus", "Europe", {"strait": True}, pmw=3.2, fam=0.53, mem=0.77, aliases=("Bosphorus",)),
        _gx("strait", "malacca", "sea_or_ocean", "Strait of Malacca", "Asia", {"strait": True}, pmw=2.7, fam=0.45, mem=0.81),
        _gx("strait", "hormuz", "sea_or_ocean", "Strait of Hormuz", "Asia", {"strait": True}, pmw=6.4, fam=0.69, mem=0.56),
        _gx("strait", "drake_passage", "sea_or_ocean", "Drake Passage", "South America", {"strait": True}, pmw=2.1, fam=0.38, mem=0.85),
        _gx("strait", "bering_strait", "sea_or_ocean", "Bering Strait", "North America", {"strait": True}, pmw=6.8, fam=0.78, mem=0.48),
        _gx("strait", "gibraltar", "sea_or_ocean", "Strait of Gibraltar", "Europe", {"strait": True}, pmw=8.1, fam=0.83, mem=0.43),
        _gx("city", "samarkand", "city", "Samarkand", "Asia", {"country": "uzbekistan"}, pmw=2.6, fam=0.45, mem=0.85),
        _gx("city", "timbuktu", "city", "Timbuktu", "Africa", {"country": "mali"}, pmw=5.9, fam=0.77, mem=0.57),
        _gx("city", "cusco", "city", "Cusco", "South America", {"country": "peru"}, pmw=4.3, fam=0.64, mem=0.68, aliases=("Cuzco",)),
        _gx("city", "fez", "city", "Fez", "Africa", {"country": "morocco"}, pmw=5.1, fam=0.69, mem=0.64, aliases=("Fes",)),
        _gx("city", "dubrovnik", "city", "Dubrovnik", "Europe", {"country": "croatia"}, pmw=4.8, fam=0.68, mem=0.63, aliases=("Ragusa",)),
        _gx("city", "tallinn_old", "city", "Tartu", "Europe", {"country": "estonia"}, pmw=1.1, fam=0.22, mem=0.89),
        _gx("city", "luang_prabang", "city", "Luang Prabang", "Asia", {"country": "laos"}, pmw=1.5, fam=0.28, mem=0.88),
        _gx("state", "georgia_us", "sovereign_or_subnational", "Georgia", "North America", {"country": "united states", "subnational": True}, pmw=34.0, fam=0.92, mem=0.28),
        _gx("state", "wyoming", "sovereign_or_subnational", "Wyoming", "North America", {"country": "united states", "subnational": True}, pmw=14.0, fam=0.84, mem=0.41),
        _gx("state", "vermont", "sovereign_or_subnational", "Vermont", "North America", {"country": "united states", "subnational": True}, pmw=18.0, fam=0.87, mem=0.36),
    ]

    return lakes + deserts_volcanoes + straits_rivers_cities
