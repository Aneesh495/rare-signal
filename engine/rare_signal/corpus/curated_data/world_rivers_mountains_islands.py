"""Extended curated rivers, mountain peaks, and islands with indigenous and historical aliases."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _geo_item(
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
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=name, normalized=fold_unicode(name), language="en")] + [
        AliasRecord(surface=a, normalized=fold_unicode(a), language="en") for a in aliases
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
        type_rarity=0.38,
        source_ref=f"wikidata-cc0-snapshot-2026:{etype}_ext",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_world_rivers_mountains_islands_entities() -> list[CanonicalEntity]:
    """Return extended world rivers, mountain peaks, and islands."""
    rivers = [
        _geo_item("geo_river", "yangtze", "river", "Yangtze", "Asia", {"length_km": 6300}, pmw=9.8, fam=0.81, mem=0.45, aliases=("Chang Jiang",)),
        _geo_item("geo_river", "yellow_river", "river", "Yellow River", "Asia", {"length_km": 5464}, pmw=8.4, fam=0.77, mem=0.49, aliases=("Huang He",)),
        _geo_item("geo_river", "rhine", "river", "Rhine", "Europe", {"length_km": 1233}, pmw=16.0, fam=0.86, mem=0.36, aliases=("Rhein",)),
        _geo_item("geo_river", "seine", "river", "Seine", "Europe", {"length_km": 777}, pmw=14.0, fam=0.84, mem=0.39),
        _geo_item("geo_river", "thames", "river", "Thames", "Europe", {"length_km": 346}, pmw=24.0, fam=0.92, mem=0.25),
        _geo_item("geo_river", "tigris", "river", "Tigris", "Asia", {"length_km": 1750}, pmw=8.9, fam=0.79, mem=0.48),
        _geo_item("geo_river", "euphrates", "river", "Euphrates", "Asia", {"length_km": 2800}, pmw=11.0, fam=0.83, mem=0.42),
        _geo_item("geo_river", "indus", "river", "Indus", "Asia", {"length_km": 3180}, pmw=9.4, fam=0.78, mem=0.47),
        _geo_item("geo_river", "ganges", "river", "Ganges", "Asia", {"length_km": 2525}, pmw=13.0, fam=0.87, mem=0.35, aliases=("Ganga",)),
        _geo_item("geo_river", "brahmaputra", "river", "Brahmaputra", "Asia", {"length_km": 3969}, pmw=2.4, fam=0.41, mem=0.84),
        _geo_item("geo_river", "mississippi", "river", "Mississippi", "North America", {"length_km": 3766}, pmw=34.0, fam=0.96, mem=0.18),
        _geo_item("geo_river", "missouri", "river", "Missouri River", "North America", {"length_km": 3767}, pmw=16.0, fam=0.88, mem=0.32),
        _geo_item("geo_river", "yukon", "river", "Yukon River", "North America", {"length_km": 3185}, pmw=5.8, fam=0.69, mem=0.58),
        _geo_item("geo_river", "mackenzie", "river", "Mackenzie River", "North America", {"length_km": 1738}, pmw=3.2, fam=0.49, mem=0.73),
        _geo_item("geo_river", "parana", "river", "Parana", "South America", {"length_km": 4880}, pmw=2.9, fam=0.45, mem=0.77),
        _geo_item("geo_river", "sao_francisco", "river", "Sao Francisco", "South America", {"length_km": 2914}, pmw=1.8, fam=0.31, mem=0.84),
        _geo_item("geo_river", "limpopo", "river", "Limpopo", "Africa", {"length_km": 1750}, pmw=1.9, fam=0.34, mem=0.88),
        _geo_item("geo_river", "orange", "river", "Orange River", "Africa", {"length_km": 2432}, pmw=2.6, fam=0.43, mem=0.79),
        _geo_item("geo_river", "murray", "river", "Murray River", "Oceania", {"length_km": 2508}, pmw=3.5, fam=0.52, mem=0.71),
        _geo_item("geo_river", "waikato", "river", "Waikato", "Oceania", {"length_km": 425}, pmw=1.2, fam=0.23, mem=0.90),
    ]

    peaks = [
        _geo_item("geo_peak", "mont_blanc", "mountain", "Mont Blanc", "Europe", {"elevation_m": 4808}, pmw=7.8, fam=0.79, mem=0.49, aliases=("Monte Bianco",)),
        _geo_item("geo_peak", "fuji", "mountain", "Mount Fuji", "Asia", {"elevation_m": 3776}, pmw=18.0, fam=0.94, mem=0.22, aliases=("Fujiyama",)),
        _geo_item("geo_peak", "aoraki", "mountain", "Aoraki", "Oceania", {"elevation_m": 3724}, pmw=1.8, fam=0.34, mem=0.88, aliases=("Mount Cook",)),
        _geo_item("geo_peak", "logan", "mountain", "Mount Logan", "North America", {"elevation_m": 5959}, pmw=2.1, fam=0.39, mem=0.83),
        _geo_item("geo_peak", "orizaba", "mountain", "Pico de Orizaba", "North America", {"elevation_m": 5636}, pmw=1.4, fam=0.28, mem=0.88, aliases=("Citlaltepetl",)),
        _geo_item("geo_peak", "huascaran", "mountain", "Huascaran", "South America", {"elevation_m": 6768}, pmw=1.1, fam=0.22, mem=0.91),
        _geo_item("geo_peak", "chimborazo", "mountain", "Chimborazo", "South America", {"elevation_m": 6263}, pmw=2.4, fam=0.42, mem=0.85),
        _geo_item("geo_peak", "lhotse", "mountain", "Lhotse", "Asia", {"elevation_m": 8516}, pmw=1.5, fam=0.29, mem=0.86),
        _geo_item("geo_peak", "makalu", "mountain", "Makalu", "Asia", {"elevation_m": 8485}, pmw=1.1, fam=0.23, mem=0.89),
        _geo_item("geo_peak", "nanga_parbat", "mountain", "Nanga Parbat", "Asia", {"elevation_m": 8126}, pmw=1.6, fam=0.31, mem=0.87),
        _geo_item("geo_peak", "kenya_mt", "mountain", "Mount Kenya", "Africa", {"elevation_m": 5199}, pmw=3.2, fam=0.51, mem=0.72),
        _geo_item("geo_peak", "toubkal", "mountain", "Mount Toubkal", "Africa", {"elevation_m": 4167}, pmw=1.3, fam=0.25, mem=0.89),
        _geo_item("geo_peak", "olympus", "mountain", "Mount Olympus", "Europe", {"elevation_m": 2917}, pmw=14.0, fam=0.89, mem=0.31),
        _geo_item("geo_peak", "etna", "mountain", "Mount Etna", "Europe", {"elevation_m": 3357}, pmw=8.4, fam=0.78, mem=0.48),
        _geo_item("geo_peak", "puncak_jaya", "mountain", "Puncak Jaya", "Oceania", {"elevation_m": 4884}, pmw=1.0, fam=0.20, mem=0.92, aliases=("Carstensz Pyramid",)),
    ]

    islands = [
        _geo_item("geo_island", "greenland", "island", "Greenland", "North America", {"area_km2": 2166086}, pmw=29.0, fam=0.95, mem=0.21, aliases=("Kalaallit Nunaat",)),
        _geo_item("geo_island", "new_guinea", "island", "New Guinea", "Oceania", {"area_km2": 785753}, pmw=11.0, fam=0.77, mem=0.49),
        _geo_item("geo_island", "honshu", "island", "Honshu", "Asia", {"area_km2": 227960}, pmw=4.1, fam=0.58, mem=0.69),
        _geo_item("geo_island", "hokkaido", "island", "Hokkaido", "Asia", {"area_km2": 83424}, pmw=5.9, fam=0.69, mem=0.58),
        _geo_item("geo_island", "luzon", "island", "Luzon", "Asia", {"area_km2": 109965}, pmw=3.2, fam=0.48, mem=0.76),
        _geo_item("geo_island", "sulawesi", "island", "Sulawesi", "Asia", {"area_km2": 180681}, pmw=2.4, fam=0.41, mem=0.82, aliases=("Celebes",)),
        _geo_item("geo_island", "sicily", "island", "Sicily", "Europe", {"area_km2": 25711}, pmw=22.0, fam=0.92, mem=0.26, aliases=("Sicilia",)),
        _geo_item("geo_island", "crete", "island", "Crete", "Europe", {"area_km2": 8450}, pmw=14.0, fam=0.85, mem=0.38, aliases=("Kriti",)),
        _geo_item("geo_island", "gotland", "island", "Gotland", "Europe", {"area_km2": 3183}, pmw=1.8, fam=0.33, mem=0.86),
        _geo_item("geo_island", "tierra_del_fuego", "island", "Tierra del Fuego", "South America", {"area_km2": 47992}, pmw=3.9, fam=0.59, mem=0.70),
        _geo_item("geo_island", "marajo", "island", "Marajo", "South America", {"area_km2": 40100}, pmw=0.6, fam=0.13, mem=0.93),
        _geo_item("geo_island", "zanzibar_isl", "island", "Unguja", "Africa", {"area_km2": 1666}, pmw=0.7, fam=0.15, mem=0.92, aliases=("Zanzibar Island",)),
        _geo_item("geo_island", "reunion", "island", "Reunion", "Africa", {"area_km2": 2511}, pmw=4.1, fam=0.51, mem=0.72),
        _geo_item("geo_island", "oahu", "island", "Oahu", "Oceania", {"area_km2": 1545}, pmw=8.5, fam=0.79, mem=0.45),
        _geo_item("geo_island", "kauai", "island", "Kauai", "Oceania", {"area_km2": 1456}, pmw=5.1, fam=0.66, mem=0.59),
    ]

    return rivers + peaks + islands
