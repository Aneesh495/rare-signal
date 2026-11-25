"""Curated intergovernmental agencies, scientific treaties, and international courts."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _org(
    cid: str,
    etype: str,
    name: str,
    hq_city: str,
    founded_year: int,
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
        canonical_id=f"dipl_org:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics", "Geography"),
        aliases=tuple(recs),
        attributes={"headquarters": hq_city.lower(), "year": founded_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.48,
        source_ref="un-yearbook-2026",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r6",
    )


def load_world_diplomacy_organizations_entities() -> list[CanonicalEntity]:
    """Return curated specialized international agencies, labs, and judicial bodies."""
    return [
        _org("cern_lab", "international_org", "CERN", "Geneva", 1954, pmw=6.8, fam=0.87, mem=0.41),
        _org("iter_fusion", "international_org", "ITER", "Cadarache", 2007, pmw=2.1, fam=0.51, mem=0.83),
        _org("eso_org", "international_org", "European Southern Observatory", "Garching", 1962, pmw=1.8, fam=0.45, mem=0.86, aliases=("ESO",)),
        _org("icj_hague", "international_org", "International Court of Justice", "The Hague", 1945, pmw=4.4, fam=0.77, mem=0.54, aliases=("ICJ",)),
        _org("icc_hague", "international_org", "International Criminal Court", "The Hague", 2002, pmw=5.2, fam=0.81, mem=0.47, aliases=("ICC",)),
        _org("itu_geneva", "international_org", "International Telecommunication Union", "Geneva", 1865, pmw=1.9, fam=0.46, mem=0.84, aliases=("ITU",)),
        _org("upu_bern", "international_org", "Universal Postal Union", "Bern", 1874, pmw=0.69, fam=0.22, mem=0.93, aliases=("UPU",)),
        _org("iaea_vienna", "international_org", "International Atomic Energy Agency", "Vienna", 1957, pmw=5.6, fam=0.83, mem=0.44, aliases=("IAEA",)),
        _org("wipo_geneva", "international_org", "World Intellectual Property Organization", "Geneva", 1967, pmw=1.5, fam=0.41, mem=0.86, aliases=("WIPO",)),
        _org("opcw_hague", "international_org", "OPCW", "The Hague", 1997, pmw=1.7, fam=0.43, mem=0.87),
        _org("fao_rome", "international_org", "Food and Agriculture Organization", "Rome", 1945, pmw=3.8, fam=0.72, mem=0.61, aliases=("FAO",)),
        _org("imo_london", "international_org", "International Maritime Organization", "London", 1948, pmw=1.4, fam=0.39, mem=0.86, aliases=("IMO",)),
        _org("icao_montreal", "international_org", "International Civil Aviation Organization", "Montreal", 1944, pmw=1.6, fam=0.43, mem=0.84, aliases=("ICAO",)),
        _org("bipm_sevres", "international_org", "International Bureau of Weights and Measures", "Sevres", 1875, pmw=0.58, fam=0.19, mem=0.94, aliases=("BIPM",)),
        _org("nordic_council", "international_org", "Nordic Council", "Copenhagen", 1952, pmw=0.88, fam=0.27, mem=0.88),
        _org("african_union", "international_org", "African Union", "Addis Ababa", 2002, pmw=4.9, fam=0.79, mem=0.51, aliases=("AU",)),
        _org("caricom", "international_org", "CARICOM", "Georgetown", 1973, pmw=0.94, fam=0.29, mem=0.90),
        _org("mercosur", "international_org", "Mercosur", "Montevideo", 1991, pmw=2.4, fam=0.57, mem=0.79),
        _org("asean", "international_org", "ASEAN", "Jakarta", 1967, pmw=6.2, fam=0.84, mem=0.43),
        _org("arctic_council", "international_org", "Arctic Council", "Tromso", 1996, pmw=1.3, fam=0.37, mem=0.89),
    ]
