"""Curated historical treaties, legal charters, and peace accords across eras."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _treaty_item(
    cid: str,
    etype: str,
    name: str,
    year: int,
    continent: str,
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
        canonical_id=f"hist_treaty:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics",),
        aliases=tuple(recs),
        attributes={"year": year, "continent": continent.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.52,
        source_ref="wikidata-cc0-snapshot-2026:treaty",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_treaties_constitutions_entities() -> list[CanonicalEntity]:
    """Return curated treaties, accords, and landmark constitutional charters."""
    return [
        _treaty_item("kadesh", "treaty", "Treaty of Kadesh", -1259, "Africa", pmw=0.42, fam=0.14, mem=0.95, aliases=("Egyptian-Hittite Peace Treaty",)),
        _treaty_item("magna_carta", "treaty", "Magna Carta", 1215, "Europe", pmw=11.4, fam=0.89, mem=0.31),
        _treaty_item("tordesillas", "treaty", "Treaty of Tordesillas", 1494, "Europe", pmw=1.9, fam=0.48, mem=0.84),
        _treaty_item("utrecht", "treaty", "Treaty of Utrecht", 1713, "Europe", pmw=1.3, fam=0.33, mem=0.81),
        _treaty_item("westphalia", "treaty", "Peace of Westphalia", 1648, "Europe", pmw=2.8, fam=0.54, mem=0.79),
        _treaty_item("augsburg", "treaty", "Peace of Augsburg", 1555, "Europe", pmw=1.1, fam=0.29, mem=0.82),
        _treaty_item("nantes", "treaty", "Edict of Nantes", 1598, "Europe", pmw=1.8, fam=0.41, mem=0.83),
        _treaty_item("verdun", "treaty", "Treaty of Verdun", 843, "Europe", pmw=0.95, fam=0.25, mem=0.86),
        _treaty_item("nerchinsk", "treaty", "Treaty of Nerchinsk", 1689, "Asia", pmw=0.28, fam=0.09, mem=0.94),
        _treaty_item("waitangi", "treaty", "Treaty of Waitangi", 1840, "Oceania", pmw=3.4, fam=0.44, mem=0.85, aliases=("Te Tiriti o Waitangi",)),
        _treaty_item("guadalupe_hidalgo", "treaty", "Treaty of Guadalupe Hidalgo", 1848, "North America", pmw=1.6, fam=0.42, mem=0.77),
        _treaty_item("ghent", "treaty", "Treaty of Ghent", 1814, "Europe", pmw=1.2, fam=0.35, mem=0.80),
        _treaty_item("paris_1783", "treaty", "Treaty of Paris 1783", 1783, "Europe", pmw=4.5, fam=0.71, mem=0.49),
        _treaty_item("vienna_1815", "treaty", "Congress of Vienna", 1815, "Europe", pmw=3.2, fam=0.58, mem=0.66),
        _treaty_item("nanking", "treaty", "Treaty of Nanking", 1842, "Asia", pmw=1.5, fam=0.37, mem=0.79, aliases=("Treaty of Nanjing",)),
        _treaty_item("portsmouth", "treaty", "Treaty of Portsmouth", 1905, "North America", pmw=0.88, fam=0.23, mem=0.85),
        _treaty_item("brest_litovsk", "treaty", "Treaty of Brest-Litovsk", 1918, "Europe", pmw=1.4, fam=0.31, mem=0.86),
        _treaty_item("versailles", "treaty", "Treaty of Versailles", 1919, "Europe", pmw=14.0, fam=0.93, mem=0.23),
        _treaty_item("rapallo", "treaty", "Treaty of Rapallo", 1922, "Europe", pmw=0.51, fam=0.14, mem=0.89),
        _treaty_item("locarno", "treaty", "Locarno Treaties", 1925, "Europe", pmw=0.69, fam=0.18, mem=0.87),
        _treaty_item("lateran", "treaty", "Lateran Treaty", 1929, "Europe", pmw=0.83, fam=0.21, mem=0.90),
        _treaty_item("montreux", "treaty", "Montreux Convention", 1936, "Europe", pmw=0.94, fam=0.20, mem=0.88),
        _treaty_item("bretton_woods", "treaty", "Bretton Woods Agreement", 1944, "North America", pmw=3.7, fam=0.53, mem=0.73),
        _treaty_item("rome_1957", "treaty", "Treaty of Rome", 1957, "Europe", pmw=4.2, fam=0.56, mem=0.67),
        _treaty_item("antarctic_1959", "treaty", "Antarctic Treaty", 1959, "Antarctica", pmw=2.3, fam=0.49, mem=0.84),
        _treaty_item("outer_space_1967", "treaty", "Outer Space Treaty", 1967, "global", pmw=1.9, fam=0.45, mem=0.86),
        _treaty_item("helsinki_1975", "treaty", "Helsinki Accords", 1975, "Europe", pmw=1.4, fam=0.34, mem=0.81),
        _treaty_item("camp_david", "treaty", "Camp David Accords", 1978, "North America", pmw=3.5, fam=0.65, mem=0.59),
        _treaty_item("montego_bay", "treaty", "Montego Bay Convention", 1982, "North America", pmw=0.46, fam=0.12, mem=0.91, aliases=("UNCLOS",)),
        _treaty_item("schengen", "treaty", "Schengen Agreement", 1985, "Europe", pmw=4.1, fam=0.67, mem=0.58),
        _treaty_item("maastricht", "treaty", "Maastricht Treaty", 1992, "Europe", pmw=3.9, fam=0.61, mem=0.64),
        _treaty_item("good_friday", "treaty", "Good Friday Agreement", 1998, "Europe", pmw=6.2, fam=0.76, mem=0.48, aliases=("Belfast Agreement",)),
        _treaty_item("kyoto_protocol", "treaty", "Kyoto Protocol", 1997, "Asia", pmw=6.8, fam=0.81, mem=0.44),
        _treaty_item("ottawa_treaty", "treaty", "Ottawa Treaty", 1997, "North America", pmw=0.79, fam=0.22, mem=0.84),
        _treaty_item("svalbard_treaty", "treaty", "Svalbard Treaty", 1920, "Europe", pmw=0.41, fam=0.13, mem=0.94),
        _treaty_item("mayflower_compact", "treaty", "Mayflower Compact", 1620, "North America", pmw=2.9, fam=0.66, mem=0.57),
        _treaty_item("kouroukan_fouga", "treaty", "Kouroukan Fouga", 1236, "Africa", pmw=0.15, fam=0.05, mem=0.96, aliases=("Manden Charter",)),
        _treaty_item("iroquois_great_law", "treaty", "Great Law of Peace", 1451, "North America", pmw=0.39, fam=0.12, mem=0.93, aliases=("Kaianerehko:wa",)),
        _treaty_item("copenhagen_criteria", "treaty", "Copenhagen Criteria", 1993, "Europe", pmw=0.62, fam=0.16, mem=0.85),
        _treaty_item("lausanne", "treaty", "Treaty of Lausanne", 1923, "Europe", pmw=2.1, fam=0.38, mem=0.79),
    ]
