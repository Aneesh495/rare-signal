"""Curated deep tectonic lakes, major waterfalls, karst caves, and canyons."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _fresh(
    cid: str,
    etype: str,
    name: str,
    country: str,
    attrs: dict[str, object],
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
        canonical_id=f"geo_fw:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography",),
        aliases=tuple(recs),
        attributes={"country": country.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="hydrolakes-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_world_lakes_falls_caves_entities() -> list[CanonicalEntity]:
    """Return curated tectonic/freshwater lakes, waterfalls, caves, and canyons."""
    return [
        _fresh("baikal", "lake", "Lake Baikal", "Russia", {"max_depth_m": 1642, "freshwater": True}, pmw=2.9, fam=0.68, mem=0.81),
        _fresh("tanganyika", "lake", "Lake Tanganyika", "Tanzania", {"max_depth_m": 1470, "freshwater": True}, pmw=1.8, fam=0.51, mem=0.86),
        _fresh("vostok", "lake", "Lake Vostok", "Antarctica", {"subglacial": True, "freshwater": True}, pmw=0.72, fam=0.24, mem=0.94),
        _fresh("titicaca", "lake", "Lake Titicaca", "Peru/Bolivia", {"elevation_m": 3812, "freshwater": True}, pmw=3.1, fam=0.71, mem=0.72),
        _fresh("malawi_lake", "lake", "Lake Malawi", "Malawi", {"max_depth_m": 706, "freshwater": True}, pmw=1.4, fam=0.41, mem=0.84, aliases=("Lake Nyasa",)),
        _fresh("maracaibo", "lake", "Lake Maracaibo", "Venezuela", {"brackish": True, "freshwater": False}, pmw=1.2, fam=0.35, mem=0.88),
        _fresh("balkhash", "lake", "Lake Balkhash", "Kazakhstan", {"half_saline": True, "freshwater": False}, pmw=0.39, fam=0.12, mem=0.95),
        _fresh("issyk_kul", "lake", "Issyk-Kul", "Kyrgyzstan", {"endorheic": True, "freshwater": False}, pmw=0.34, fam=0.11, mem=0.95),
        _fresh("ladoga", "lake", "Lake Ladoga", "Russia", {"area_km2": 17700, "freshwater": True}, pmw=0.69, fam=0.22, mem=0.90),
        _fresh("onega", "lake", "Lake Onega", "Russia", {"area_km2": 9700, "freshwater": True}, pmw=0.48, fam=0.15, mem=0.91),
        _fresh("vanern", "lake", "Vanern", "Sweden", {"area_km2": 5650, "freshwater": True}, pmw=0.36, fam=0.11, mem=0.92, aliases=("Vänern",)),
        _fresh("crater_lake", "lake", "Crater Lake", "United States", {"caldera": True, "freshwater": True}, pmw=2.4, fam=0.62, mem=0.74),
        _fresh("angel_falls", "waterfall", "Angel Falls", "Venezuela", {"height_m": 979}, pmw=3.1, fam=0.73, mem=0.68, aliases=("Salto Angel",)),
        _fresh("tugela_falls", "waterfall", "Tugela Falls", "South Africa", {"height_m": 948}, pmw=0.35, fam=0.11, mem=0.95),
        _fresh("iguazu", "waterfall", "Iguazu Falls", "Argentina/Brazil", {"width_m": 2700}, pmw=2.3, fam=0.58, mem=0.81, aliases=("Iguaçu Falls",)),
        _fresh("victoria_falls", "waterfall", "Victoria Falls", "Zambia/Zimbabwe", {"width_m": 1708}, pmw=4.4, fam=0.81, mem=0.51, aliases=("Mosi-oa-Tunya",)),
        _fresh("kaieteur", "waterfall", "Kaieteur Falls", "Guyana", {"height_m": 226}, pmw=0.31, fam=0.10, mem=0.95),
        _fresh("jog_falls", "waterfall", "Jog Falls", "India", {"height_m": 253}, pmw=0.42, fam=0.13, mem=0.92),
        _fresh("dettifoss", "waterfall", "Dettifoss", "Iceland", {"power": "europe_max"}, pmw=0.49, fam=0.16, mem=0.93),
        _fresh("son_doong", "cave", "Hang Son Doong", "Vietnam", {"volume": "largest"}, pmw=0.88, fam=0.28, mem=0.94, aliases=("Son Doong",)),
        _fresh("mammoth_cave", "cave", "Mammoth Cave", "United States", {"length_km": 685}, pmw=2.1, fam=0.59, mem=0.76),
        _fresh("waitomo", "cave", "Waitomo Glowworm Caves", "New Zealand", {"bioluminescent": True}, pmw=0.64, fam=0.21, mem=0.91),
        _fresh("las_medulas", "canyon", "Barranca del Cobre", "Mexico", {"depth_m": 1879}, pmw=0.71, fam=0.23, mem=0.89, aliases=("Copper Canyon",)),
        _fresh("yarlung_tsangpo", "canyon", "Yarlung Tsangpo Grand Canyon", "China", {"depth_m": 5300}, pmw=0.39, fam=0.12, mem=0.95),
        _fresh("fish_river", "canyon", "Fish River Canyon", "Namibia", {"length_km": 160}, pmw=0.58, fam=0.18, mem=0.91),
        _fresh("colca_canyon", "canyon", "Colca Canyon", "Peru", {"depth_m": 3270}, pmw=0.74, fam=0.24, mem=0.89),
    ]
