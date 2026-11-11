"""Curated civil engineering marvels, suspension bridges, dams, tunnels, and lighthouses."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _eng(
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
        canonical_id=f"eng_struct:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography", "History & Politics"),
        aliases=tuple(recs),
        attributes={"country": country.lower(), "year": year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="ice-civil-archive-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_world_bridges_dams_tunnels_entities() -> list[CanonicalEntity]:
    """Return curated notable bridges, hydroelectric dams, tunnels, and lighthouses."""
    return [
        _eng("akashi_kaikyo", "bridge", "Akashi Kaikyo Bridge", "Japan", 1998, pmw=0.94, fam=0.28, mem=0.92, aliases=("Pearl Bridge",)),
        _eng("millau_viaduct", "bridge", "Millau Viaduct", "France", 2004, pmw=1.4, fam=0.39, mem=0.91),
        _eng("forths_bridge", "bridge", "Forth Bridge", "Scotland", 1890, pmw=1.8, fam=0.48, mem=0.84),
        _eng("golden_gate", "bridge", "Golden Gate Bridge", "United States", 1937, pmw=9.4, fam=0.93, mem=0.24),
        _eng("pont_du_gard", "bridge", "Pont du Gard", "France", 50, pmw=1.5, fam=0.43, mem=0.89),
        _eng("rialto_bridge", "bridge", "Rialto Bridge", "Italy", 1591, pmw=2.1, fam=0.56, mem=0.77),
        _eng("charles_bridge", "bridge", "Charles Bridge", "Czechia", 1402, pmw=1.9, fam=0.52, mem=0.81),
        _eng("clifton_suspension", "bridge", "Clifton Suspension Bridge", "England", 1864, pmw=0.88, fam=0.26, mem=0.88),
        _eng("stari_most", "bridge", "Stari Most", "Bosnia and Herzegovina", 1566, pmw=0.74, fam=0.22, mem=0.93),
        _eng("khaju_bridge", "bridge", "Khaju Bridge", "Iran", 1650, pmw=0.31, fam=0.10, mem=0.94),
        _eng("canakkale_1915", "bridge", "1915 Canakkale Bridge", "Turkey", 2022, pmw=0.45, fam=0.14, mem=0.93),
        _eng("itaipu_dam", "dam", "Itaipu Dam", "Brazil/Paraguay", 1984, pmw=1.6, fam=0.43, mem=0.89),
        _eng("three_gorges", "dam", "Three Gorges Dam", "China", 2006, pmw=3.8, fam=0.74, mem=0.59),
        _eng("aswan_high", "dam", "Aswan High Dam", "Egypt", 1970, pmw=2.7, fam=0.63, mem=0.72),
        _eng("hoover_dam", "dam", "Hoover Dam", "United States", 1936, pmw=6.8, fam=0.87, mem=0.38),
        _eng("kariba_dam", "dam", "Kariba Dam", "Zambia/Zimbabwe", 1959, pmw=0.62, fam=0.19, mem=0.90),
        _eng("gotthard_base", "tunnel", "Gotthard Base Tunnel", "Switzerland", 2016, pmw=1.5, fam=0.41, mem=0.90),
        _eng("seikan_tunnel", "tunnel", "Seikan Tunnel", "Japan", 1988, pmw=0.89, fam=0.27, mem=0.92),
        _eng("channel_tunnel", "tunnel", "Channel Tunnel", "UK/France", 1994, pmw=4.8, fam=0.81, mem=0.49, aliases=("Chunnel",)),
        _eng("laerdal_tunnel", "tunnel", "Laerdal Tunnel", "Norway", 2000, pmw=0.42, fam=0.13, mem=0.94, aliases=("Lærdal Tunnel",)),
        _eng("pharos_alexandria", "lighthouse", "Lighthouse of Alexandria", "Egypt", -280, pmw=3.9, fam=0.79, mem=0.64, aliases=("Pharos",)),
        _eng("tower_of_hercules", "lighthouse", "Tower of Hercules", "Spain", 110, pmw=0.78, fam=0.24, mem=0.93),
        _eng("eddystone", "lighthouse", "Eddystone Lighthouse", "United Kingdom", 1698, pmw=0.65, fam=0.20, mem=0.90),
    ]
