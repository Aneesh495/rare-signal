"""Curated US states and major subnational territories registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _us_state(
    cid: str,
    name: str,
    capital: str,
    code: str,
    admitted_year: int,
    *,
    coastal: bool,
    pmw: float,
    fam: float,
    mem: float,
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"us_state:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type="sovereign_or_subnational",
        categories=("Geography",),
        aliases=(
            AliasRecord(surface=name, normalized=fold_unicode(name), language="en"),
            AliasRecord(surface=code, normalized=fold_unicode(code), language="en"),
        ),
        attributes={
            "country": "united states",
            "continent": "north america",
            "subnational": True,
            "capital": capital.lower(),
            "postal_code": code.lower(),
            "landlocked": not coastal,
            "coastal": coastal,
        },
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.26,
        source_ref="us-census-wikidata-2026:states",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=admitted_year,
    )


def load_us_states_entities() -> list[CanonicalEntity]:
    """Return US states with postal codes, capitals, and admission years (avoiding Georgia duplicate)."""
    return [
        _us_state("alabama", "Alabama", "Montgomery", "AL", 1819, coastal=True, pmw=34.0, fam=0.94, mem=0.22),
        _us_state("alaska", "Alaska", "Juneau", "AK", 1959, coastal=True, pmw=38.0, fam=0.96, mem=0.20),
        _us_state("arizona", "Arizona", "Phoenix", "AZ", 1912, coastal=False, pmw=44.0, fam=0.95, mem=0.21),
        _us_state("arkansas", "Arkansas", "Little Rock", "AR", 1836, coastal=False, pmw=24.0, fam=0.90, mem=0.30),
        _us_state("california", "California", "Sacramento", "CA", 1850, coastal=True, pmw=145.0, fam=0.99, mem=0.08),
        _us_state("colorado", "Colorado", "Denver", "CO", 1876, coastal=False, pmw=52.0, fam=0.96, mem=0.18),
        _us_state("connecticut", "Connecticut", "Hartford", "CT", 1788, coastal=True, pmw=29.0, fam=0.91, mem=0.29),
        _us_state("delaware", "Delaware", "Dover", "DE", 1787, coastal=True, pmw=21.0, fam=0.88, mem=0.35),
        _us_state("florida", "Florida", "Tallahassee", "FL", 1845, coastal=True, pmw=112.0, fam=0.99, mem=0.10),
        _us_state("hawaii", "Hawaii", "Honolulu", "HI", 1959, coastal=True, pmw=48.0, fam=0.97, mem=0.18),
        _us_state("idaho", "Idaho", "Boise", "ID", 1890, coastal=False, pmw=19.0, fam=0.87, mem=0.38),
        _us_state("illinois", "Illinois", "Springfield", "IL", 1818, coastal=False, pmw=56.0, fam=0.95, mem=0.20),
        _us_state("indiana", "Indiana", "Indianapolis", "IN", 1816, coastal=False, pmw=36.0, fam=0.93, mem=0.25),
        _us_state("iowa", "Iowa", "Des Moines", "IA", 1846, coastal=False, pmw=28.0, fam=0.91, mem=0.31),
        _us_state("kansas", "Kansas", "Topeka", "KS", 1861, coastal=False, pmw=31.0, fam=0.92, mem=0.27),
        _us_state("kentucky", "Kentucky", "Frankfort", "KY", 1792, coastal=False, pmw=32.0, fam=0.93, mem=0.25),
        _us_state("louisiana", "Louisiana", "Baton Rouge", "LA", 1812, coastal=True, pmw=37.0, fam=0.94, mem=0.24),
        _us_state("maine", "Maine", "Augusta", "ME", 1820, coastal=True, pmw=35.0, fam=0.93, mem=0.26),
        _us_state("maryland", "Maryland", "Annapolis", "MD", 1788, coastal=True, pmw=41.0, fam=0.94, mem=0.23),
        _us_state("massachusetts", "Massachusetts", "Boston", "MA", 1788, coastal=True, pmw=58.0, fam=0.96, mem=0.19),
        _us_state("michigan", "Michigan", "Lansing", "MI", 1837, coastal=False, pmw=54.0, fam=0.96, mem=0.19),
        _us_state("minnesota", "Minnesota", "Saint Paul", "MN", 1858, coastal=False, pmw=44.0, fam=0.95, mem=0.22),
        _us_state("mississippi", "Mississippi", "Jackson", "MS", 1817, coastal=True, pmw=29.0, fam=0.93, mem=0.28),
        _us_state("missouri", "Missouri", "Jefferson City", "MO", 1821, coastal=False, pmw=35.0, fam=0.93, mem=0.25),
        _us_state("montana", "Montana", "Helena", "MT", 1889, coastal=False, pmw=27.0, fam=0.91, mem=0.31),
        _us_state("nebraska", "Nebraska", "Lincoln", "NE", 1867, coastal=False, pmw=19.0, fam=0.87, mem=0.38),
        _us_state("nevada", "Nevada", "Carson City", "NV", 1864, coastal=False, pmw=33.0, fam=0.94, mem=0.25),
        _us_state("new_hampshire", "New Hampshire", "Concord", "NH", 1788, coastal=True, pmw=22.0, fam=0.89, mem=0.33),
        _us_state("new_jersey", "New Jersey", "Trenton", "NJ", 1787, coastal=True, pmw=62.0, fam=0.97, mem=0.16),
        _us_state("new_mexico", "New Mexico", "Santa Fe", "NM", 1912, coastal=False, pmw=31.0, fam=0.92, mem=0.27),
        _us_state("new_york", "New York", "Albany", "NY", 1788, coastal=True, pmw=195.0, fam=0.99, mem=0.07),
        _us_state("north_carolina", "North Carolina", "Raleigh", "NC", 1789, coastal=True, pmw=49.0, fam=0.96, mem=0.20),
        _us_state("north_dakota", "North Dakota", "Bismarck", "ND", 1889, coastal=False, pmw=14.0, fam=0.84, mem=0.44),
        _us_state("ohio", "Ohio", "Columbus", "OH", 1803, coastal=False, pmw=68.0, fam=0.97, mem=0.16),
        _us_state("oklahoma", "Oklahoma", "Oklahoma City", "OK", 1907, coastal=False, pmw=31.0, fam=0.92, mem=0.28),
        _us_state("oregon", "Oregon", "Salem", "OR", 1859, coastal=True, pmw=46.0, fam=0.95, mem=0.21),
        _us_state("pennsylvania", "Pennsylvania", "Harrisburg", "PA", 1787, coastal=False, pmw=72.0, fam=0.97, mem=0.15),
        _us_state("rhode_island", "Rhode Island", "Providence", "RI", 1790, coastal=True, pmw=18.0, fam=0.87, mem=0.37),
        _us_state("south_carolina", "South Carolina", "Columbia", "SC", 1788, coastal=True, pmw=34.0, fam=0.93, mem=0.25),
        _us_state("south_dakota", "South Dakota", "Pierre", "SD", 1889, coastal=False, pmw=14.0, fam=0.84, mem=0.45),
        _us_state("tennessee", "Tennessee", "Nashville", "TN", 1796, coastal=False, pmw=42.0, fam=0.95, mem=0.22),
        _us_state("texas", "Texas", "Austin", "TX", 1845, coastal=True, pmw=155.0, fam=0.99, mem=0.08),
        _us_state("utah", "Utah", "Salt Lake City", "UT", 1896, coastal=False, pmw=33.0, fam=0.93, mem=0.25),
        _us_state("virginia", "Virginia", "Richmond", "VA", 1788, coastal=True, pmw=74.0, fam=0.97, mem=0.15),
        _us_state("washington", "Washington", "Olympia", "WA", 1889, coastal=True, pmw=128.0, fam=0.98, mem=0.12),
        _us_state("west_virginia", "West Virginia", "Charleston", "WV", 1863, coastal=False, pmw=17.0, fam=0.86, mem=0.39),
        _us_state("wisconsin", "Wisconsin", "Madison", "WI", 1848, coastal=False, pmw=41.0, fam=0.94, mem=0.24),
    ]
