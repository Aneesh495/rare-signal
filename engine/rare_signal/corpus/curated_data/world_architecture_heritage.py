"""Extended world landmarks, bridges, cathedrals, observatories, and architectural styles."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _ar_ext(
    cid: str,
    etype: str,
    name: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
    year: int | None = None,
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"arch_ext:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Architecture & Landmarks",),
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.40,
        source_ref=f"unesco-wikidata-cc0-2026:{etype}",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r1",
        first_attested_year=year,
    )


def load_world_architecture_extended_entities() -> list[CanonicalEntity]:
    """Return extended world monuments, bridges, cathedrals, and architectural styles."""
    return [
        _ar_ext("taj_mahal", "landmark", "Taj Mahal", {"continent": "asia", "country": "india"}, pmw=26.0, fam=0.98, mem=0.12, year=1648),
        _ar_ext("acropolis", "landmark", "Parthenon", {"continent": "europe", "country": "greece"}, pmw=14.0, fam=0.92, mem=0.25, year=-438),
        _ar_ext("stonehenge", "landmark", "Stonehenge", {"continent": "europe", "country": "united kingdom"}, pmw=21.0, fam=0.95, mem=0.18, year=-2500),
        _ar_ext("neuschwanstein", "landmark", "Neuschwanstein", {"continent": "europe", "country": "germany"}, pmw=5.2, fam=0.69, mem=0.59, year=1886),
        _ar_ext("chartres", "landmark", "Chartres Cathedral", {"continent": "europe", "country": "france"}, pmw=3.1, fam=0.51, mem=0.74, year=1220),
        _ar_ext("mont_saint_michel", "landmark", "Mont-Saint-Michel", {"continent": "europe", "country": "france"}, pmw=4.4, fam=0.63, mem=0.66, year=708),
        _ar_ext("pont_du_gard", "landmark", "Pont du Gard", {"continent": "europe", "country": "france"}, pmw=1.8, fam=0.35, mem=0.86, year=50),
        _ar_ext("mesa_verde", "landmark", "Mesa Verde", {"continent": "north america", "country": "united states"}, pmw=4.3, fam=0.61, mem=0.67, year=1190),
        _ar_ext("tikal", "landmark", "Tikal", {"continent": "north america", "country": "guatemala"}, pmw=3.2, fam=0.49, mem=0.77, year=-400),
        _ar_ext("moai_rapa_nui", "landmark", "Rano Raraku", {"continent": "oceania", "country": "chile"}, pmw=0.8, fam=0.17, mem=0.93, year=1250),
        _ar_ext("derinkuyu", "landmark", "Derinkuyu", {"continent": "asia", "country": "turkey"}, pmw=0.9, fam=0.19, mem=0.94, year=-700),
        _ar_ext("ellora_caves", "landmark", "Ellora Caves", {"continent": "asia", "country": "india"}, pmw=1.5, fam=0.29, mem=0.89, year=600),
        _ar_ext("djenne_mosque", "landmark", "Great Mosque of Djenne", {"continent": "africa", "country": "mali"}, pmw=1.2, fam=0.24, mem=0.91, year=1907),
        _ar_ext("ait_benhaddou", "landmark", "Ait Benhaddou", {"continent": "africa", "country": "morocco"}, pmw=1.4, fam=0.27, mem=0.88, year=1600),
        _ar_ext("karakoram_highway", "landmark", "Karakoram Highway", {"continent": "asia", "country": "pakistan"}, pmw=1.1, fam=0.22, mem=0.89, year=1979),
        _ar_ext("millau_viaduct", "landmark", "Millau Viaduct", {"continent": "europe", "country": "france"}, pmw=1.6, fam=0.31, mem=0.87, year=2004),
        _ar_ext("akashi_kaikyo", "landmark", "Akashi Kaikyo Bridge", {"continent": "asia", "country": "japan"}, pmw=1.3, fam=0.26, mem=0.88, year=1998),
        _ar_ext("sydney_opera", "landmark", "Sydney Opera House", {"continent": "oceania", "country": "australia"}, pmw=16.0, fam=0.94, mem=0.21, year=1973),
        _ar_ext("gothic", "architectural_style", "Gothic", {"century": 12}, pmw=28.0, fam=0.96, mem=0.16, year=1140),
        _ar_ext("baroque", "architectural_style", "Baroque", {"century": 17}, pmw=19.0, fam=0.92, mem=0.26, year=1600),
        _ar_ext("rococo", "architectural_style", "Rococo", {"century": 18}, pmw=6.8, fam=0.76, mem=0.52, year=1730),
        _ar_ext("romanesque", "architectural_style", "Romanesque", {"century": 11}, pmw=5.9, fam=0.71, mem=0.58, year=1000),
        _ar_ext("art_deco", "architectural_style", "Art Deco", {"century": 20}, pmw=14.0, fam=0.89, mem=0.32, year=1925),
        _ar_ext("bauhaus", "architectural_style", "Bauhaus", {"century": 20}, pmw=8.4, fam=0.79, mem=0.48, year=1919),
        _ar_ext("deconstructivism", "architectural_style", "Deconstructivism", {"century": 20}, pmw=1.4, fam=0.29, mem=0.87, year=1982),
        _ar_ext("plateresque", "architectural_style", "Plateresque", {"century": 16}, pmw=0.4, fam=0.10, mem=0.94, year=1500),
        _ar_ext("mudéjar", "architectural_style", "Mudejar", {"century": 13}, pmw=0.9, fam=0.19, mem=0.91, year=1200),
        _ar_ext("palladian", "architectural_style", "Palladian", {"century": 16}, pmw=3.2, fam=0.49, mem=0.76, year=1550),
    ]
