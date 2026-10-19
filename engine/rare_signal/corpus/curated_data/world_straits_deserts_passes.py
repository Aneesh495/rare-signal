"""Curated global rivers, straits, deserts, and alpine passes."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _water_item(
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
    recs = [AliasRecord(surface=name, normalized=fold_unicode(name), language="en")] + [
        AliasRecord(surface=a, normalized=fold_unicode(a), language="en") for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography",),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.44,
        source_ref="natural-earth-2026:water_terrain",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_world_straits_deserts_passes_entities() -> list[CanonicalEntity]:
    """Return curated straits, deserts, plateaus, and mountain passes."""
    return [
        _water_item("geo_strait", "bosporus", "strait", "Bosporus", "Europe", {"connects": "Black Sea"}, pmw=1.8, fam=0.48, mem=0.85, aliases=("Bosphorus",)),
        _water_item("geo_strait", "dardanelles", "strait", "Dardanelles", "Europe", {"connects": "Aegean"}, pmw=1.3, fam=0.39, mem=0.87, aliases=("Hellespont",)),
        _water_item("geo_strait", "hormuz", "strait", "Strait of Hormuz", "Asia", {"connects": "Persian Gulf"}, pmw=4.4, fam=0.69, mem=0.66),
        _water_item("geo_strait", "malacca", "strait", "Strait of Malacca", "Asia", {"connects": "Andaman Sea"}, pmw=2.9, fam=0.58, mem=0.77),
        _water_item("geo_strait", "gibraltar", "strait", "Strait of Gibraltar", "Europe", {"connects": "Atlantic"}, pmw=4.1, fam=0.74, mem=0.61),
        _water_item("geo_strait", "bering", "strait", "Bering Strait", "North America", {"connects": "Arctic"}, pmw=3.3, fam=0.71, mem=0.65),
        _water_item("geo_strait", "magellan", "strait", "Strait of Magellan", "South America", {"connects": "Pacific"}, pmw=2.2, fam=0.57, mem=0.79),
        _water_item("geo_strait", "drake_passage", "strait", "Drake Passage", "South America", {"connects": "Southern Ocean"}, pmw=1.4, fam=0.42, mem=0.88),
        _water_item("geo_strait", "bab_el_mandeb", "strait", "Bab-el-Mandeb", "Africa", {"connects": "Red Sea"}, pmw=0.91, fam=0.25, mem=0.92),
        _water_item("geo_strait", "oresund", "strait", "Oresund", "Europe", {"connects": "Baltic Sea"}, pmw=0.84, fam=0.24, mem=0.89, aliases=("Øresund",)),
        _water_item("geo_strait", "bass_strait", "strait", "Bass Strait", "Oceania", {"connects": "Tasman Sea"}, pmw=1.2, fam=0.31, mem=0.86),
        _water_item("geo_strait", "sunda", "strait", "Sunda Strait", "Asia", {"connects": "Java Sea"}, pmw=0.68, fam=0.21, mem=0.88),
        _water_item("geo_strait", "palk", "strait", "Palk Strait", "Asia", {"connects": "Bay of Bengal"}, pmw=0.54, fam=0.18, mem=0.91),
        _water_item("geo_strait", "mozambique_channel", "strait", "Mozambique Channel", "Africa", {"connects": "Indian Ocean"}, pmw=0.62, fam=0.19, mem=0.89),
        _water_item("geo_strait", "torres", "strait", "Torres Strait", "Oceania", {"connects": "Coral Sea"}, pmw=0.95, fam=0.28, mem=0.87),
        _water_item("geo_desert", "atacama", "desert", "Atacama", "South America", {"type": "coastal"}, pmw=2.4, fam=0.61, mem=0.81),
        _water_item("geo_desert", "taklamakan", "desert", "Taklamakan", "Asia", {"type": "rain_shadow"}, pmw=0.67, fam=0.22, mem=0.93),
        _water_item("geo_desert", "kalahari", "desert", "Kalahari", "Africa", {"type": "subtropical"}, pmw=3.1, fam=0.67, mem=0.71),
        _water_item("geo_desert", "namib", "desert", "Namib", "Africa", {"type": "coastal"}, pmw=1.8, fam=0.46, mem=0.85),
        _water_item("geo_desert", "rub_al_khali", "desert", "Rub' al Khali", "Asia", {"type": "erg"}, pmw=0.59, fam=0.19, mem=0.94, aliases=("Empty Quarter",)),
        _water_item("geo_desert", "karakum", "desert", "Karakum", "Asia", {"type": "sand"}, pmw=0.38, fam=0.12, mem=0.92),
        _water_item("geo_desert", "kyzylkum", "desert", "Kyzylkum", "Asia", {"type": "sand"}, pmw=0.31, fam=0.10, mem=0.93),
        _water_item("geo_desert", "thar", "desert", "Thar Desert", "Asia", {"type": "subtropical"}, pmw=2.1, fam=0.52, mem=0.77, aliases=("Great Indian Desert",)),
        _water_item("geo_desert", "sonoran", "desert", "Sonoran Desert", "North America", {"type": "subtropical"}, pmw=3.2, fam=0.68, mem=0.66),
        _water_item("geo_desert", "chihuahuan", "desert", "Chihuahuan Desert", "North America", {"type": "high_desert"}, pmw=1.1, fam=0.34, mem=0.84),
        _water_item("geo_desert", "patagonian", "desert", "Patagonian Desert", "South America", {"type": "rain_shadow"}, pmw=1.5, fam=0.41, mem=0.82),
        _water_item("geo_desert", "danakil", "desert", "Danakil Depression", "Africa", {"type": "tectonic"}, pmw=0.41, fam=0.14, mem=0.95),
        _water_item("geo_desert", "simpson", "desert", "Simpson Desert", "Oceania", {"type": "dunefield"}, pmw=0.92, fam=0.25, mem=0.87),
        _water_item("geo_pass", "khyber", "mountain_pass", "Khyber Pass", "Asia", {"elevation_m": 1070}, pmw=1.7, fam=0.44, mem=0.86),
        _water_item("geo_pass", "brenner", "mountain_pass", "Brenner Pass", "Europe", {"elevation_m": 1370}, pmw=0.72, fam=0.22, mem=0.88),
        _water_item("geo_pass", "khunjerab", "mountain_pass", "Khunjerab Pass", "Asia", {"elevation_m": 4693}, pmw=0.24, fam=0.08, mem=0.95),
        _water_item("geo_pass", "stelvio", "mountain_pass", "Stelvio Pass", "Europe", {"elevation_m": 2757}, pmw=0.65, fam=0.21, mem=0.89),
        _water_item("geo_pass", "nathu_la", "mountain_pass", "Nathu La", "Asia", {"elevation_m": 4310}, pmw=0.48, fam=0.15, mem=0.92),
        _water_item("geo_pass", "st_gotthard", "mountain_pass", "Gotthard Pass", "Europe", {"elevation_m": 2106}, pmw=0.79, fam=0.24, mem=0.88),
        _water_item("geo_pass", "donner", "mountain_pass", "Donner Pass", "North America", {"elevation_m": 2151}, pmw=1.6, fam=0.49, mem=0.81),
        _water_item("geo_pass", "salang", "mountain_pass", "Salang Pass", "Asia", {"elevation_m": 3878}, pmw=0.29, fam=0.09, mem=0.93),
    ]
