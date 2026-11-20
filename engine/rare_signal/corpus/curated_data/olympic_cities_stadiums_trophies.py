"""Curated Olympic host cities, iconic stadiums, and championship trophies."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _olymp(
    cid: str,
    etype: str,
    name: str,
    country: str,
    year: int,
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
        canonical_id=f"sport_ven:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Sports & Games", "Geography"),
        aliases=tuple(recs),
        attributes={"country": country.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="olympic-cities-archive-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_olympic_cities_stadiums_entities() -> list[CanonicalEntity]:
    """Return curated Olympic host venues, trophies, and endurance races."""
    return [
        _olymp("st_moritz", "olympic_host", "St. Moritz", "Switzerland", 1928, pmw=1.8, fam=0.49, mem=0.84),
        _olymp("chamonix", "olympic_host", "Chamonix", "France", 1924, pmw=2.1, fam=0.54, mem=0.81),
        _olymp("lillehammer", "olympic_host", "Lillehammer", "Norway", 1994, pmw=1.5, fam=0.44, mem=0.86),
        _olymp("albertville", "olympic_host", "Albertville", "France", 1992, pmw=0.92, fam=0.29, mem=0.89),
        _olymp("nagano", "olympic_host", "Nagano", "Japan", 1998, pmw=2.2, fam=0.57, mem=0.79),
        _olymp("innsbruck", "olympic_host", "Innsbruck", "Austria", 1964, pmw=2.4, fam=0.59, mem=0.77),
        _olymp("cortina", "olympic_host", "Cortina d'Ampezzo", "Italy", 1956, pmw=0.84, fam=0.26, mem=0.91),
        _olymp("sapporo", "olympic_host", "Sapporo", "Japan", 1972, pmw=2.6, fam=0.61, mem=0.75),
        _olymp("sarajevo_host", "olympic_host", "Sarajevo (1984)", "Bosnia and Herzegovina", 1984, pmw=1.9, fam=0.52, mem=0.84),
        _olymp("squaw_valley", "olympic_host", "Palisades Tahoe", "United States", 1960, pmw=0.58, fam=0.21, mem=0.89, aliases=("Squaw Valley",)),
        _olymp("maracana", "stadium", "Maracana", "Brazil", 1950, pmw=2.9, fam=0.67, mem=0.74, aliases=("Maracanã",)),
        _olymp("san_siro", "stadium", "San Siro", "Italy", 1926, pmw=2.4, fam=0.59, mem=0.78),
        _olymp("camp_nou", "stadium", "Camp Nou", "Spain", 1957, pmw=4.1, fam=0.77, mem=0.56),
        _olymp("azteca", "stadium", "Estadio Azteca", "Mexico", 1966, pmw=2.1, fam=0.54, mem=0.82),
        _olymp("eden_gardens", "stadium", "Eden Gardens", "India", 1864, pmw=1.4, fam=0.39, mem=0.89),
        _olymp("lord_cricket", "stadium", "Lord's", "England", 1814, pmw=3.2, fam=0.68, mem=0.71, aliases=("Lord's Cricket Ground",)),
        _olymp("mcg", "stadium", "Melbourne Cricket Ground", "Australia", 1853, pmw=2.5, fam=0.59, mem=0.75),
        _olymp("jules_rimet", "trophy", "Jules Rimet Trophy", "France", 1930, pmw=0.78, fam=0.25, mem=0.94),
        _olymp("stanley_cup", "trophy", "Stanley Cup", "Canada", 1893, pmw=8.4, fam=0.89, mem=0.34),
        _olymp("claret_jug", "trophy", "Claret Jug", "Scotland", 1872, pmw=0.95, fam=0.31, mem=0.91),
        _olymp("the_ashes_urn", "trophy", "The Ashes Urn", "Australia/England", 1882, pmw=1.7, fam=0.47, mem=0.87),
        _olymp("borg_warner", "trophy", "Borg-Warner Trophy", "United States", 1936, pmw=0.44, fam=0.14, mem=0.93),
        _olymp("heisman", "trophy", "Heisman Trophy", "United States", 1935, pmw=4.8, fam=0.83, mem=0.41),
        _olymp("daviscup", "trophy", "Davis Cup", "International", 1900, pmw=3.9, fam=0.76, mem=0.53),
    ]
