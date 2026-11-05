"""Curated monuments, ancient wonders, observatories, canals, and UNESCO cultural sites."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _mon_item(
    cid: str,
    etype: str,
    name: str,
    country: str,
    era_year: int,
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
        canonical_id=f"landmark_w:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("History & Politics", "Geography"),
        aliases=tuple(recs),
        attributes={"country": country.lower(), "year": era_year},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="unesco-whc-2026:monuments",
        source_license="CC-BY-3.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_world_museums_monuments_entities() -> list[CanonicalEntity]:
    """Return curated landmarks, ancient archaeological wonders, canals, and museums."""
    return [
        _mon_item("petra", "landmark", "Petra", "Jordan", -312, pmw=6.8, fam=0.82, mem=0.45),
        _mon_item("angkor_wat", "landmark", "Angkor Wat", "Cambodia", 1150, pmw=5.4, fam=0.79, mem=0.51),
        _mon_item("lalibela", "landmark", "Lalibela", "Ethiopia", 1200, pmw=0.92, fam=0.25, mem=0.94),
        _mon_item("gobekli_tepe", "landmark", "Gobekli Tepe", "Turkey", -9500, pmw=1.4, fam=0.38, mem=0.93, aliases=("Göbekli Tepe",)),
        _mon_item("nan_madol", "landmark", "Nan Madol", "Micronesia", 1180, pmw=0.21, fam=0.08, mem=0.97),
        _mon_item("sigiriya", "landmark", "Sigiriya", "Sri Lanka", 477, pmw=0.88, fam=0.24, mem=0.92),
        _mon_item("mesa_verde", "landmark", "Mesa Verde", "United States", 1200, pmw=2.1, fam=0.53, mem=0.77),
        _mon_item("chichen_itza", "landmark", "Chichen Itza", "Mexico", 600, pmw=4.3, fam=0.77, mem=0.52, aliases=("Chichén Itzá",)),
        _mon_item("mohenjo_daro", "landmark", "Mohenjo-daro", "Pakistan", -2500, pmw=1.5, fam=0.41, mem=0.89),
        _mon_item("great_zimbabwe", "landmark", "Great Zimbabwe", "Zimbabwe", 1100, pmw=1.1, fam=0.33, mem=0.91),
        _mon_item("skara_brae", "landmark", "Skara Brae", "Scotland", -3180, pmw=0.72, fam=0.22, mem=0.93),
        _mon_item("newgrange", "landmark", "Newgrange", "Ireland", -3200, pmw=0.86, fam=0.26, mem=0.90),
        _mon_item("palmyra", "landmark", "Palmyra", "Syria", 100, pmw=3.2, fam=0.59, mem=0.74),
        _mon_item("persepolis", "landmark", "Persepolis", "Iran", -515, pmw=2.7, fam=0.56, mem=0.78),
        _mon_item("teotihuacan", "landmark", "Teotihuacan", "Mexico", 100, pmw=2.3, fam=0.54, mem=0.82),
        _mon_item("samarkand_registan", "landmark", "Registan", "Uzbekistan", 1420, pmw=0.69, fam=0.20, mem=0.93),
        _mon_item("derinkuyu", "landmark", "Derinkuyu", "Turkey", -700, pmw=0.48, fam=0.16, mem=0.95),
        _mon_item("ajanta_caves", "landmark", "Ajanta Caves", "India", -150, pmw=0.91, fam=0.27, mem=0.91),
        _mon_item("borobudur", "landmark", "Borobudur", "Indonesia", 825, pmw=1.6, fam=0.42, mem=0.88),
        _mon_item("timbuktu_sankore", "landmark", "Sankore Madrasah", "Mali", 1327, pmw=0.35, fam=0.11, mem=0.95),
        _mon_item("kiel_canal", "canal", "Kiel Canal", "Germany", 1895, pmw=0.84, fam=0.23, mem=0.89),
        _mon_item("corinth_canal", "canal", "Corinth Canal", "Greece", 1893, pmw=0.76, fam=0.22, mem=0.90),
        _mon_item("suez_canal", "canal", "Suez Canal", "Egypt", 1869, pmw=10.2, fam=0.91, mem=0.28),
        _mon_item("panama_canal", "canal", "Panama Canal", "Panama", 1914, pmw=12.8, fam=0.94, mem=0.24),
        _mon_item("erie_canal", "canal", "Erie Canal", "United States", 1825, pmw=3.4, fam=0.69, mem=0.58),
        _mon_item("grand_canal_china", "canal", "Grand Canal", "China", 609, pmw=2.8, fam=0.58, mem=0.74),
        _mon_item("uffizi", "museum", "Uffizi Gallery", "Italy", 1581, pmw=2.4, fam=0.59, mem=0.76, aliases=("Uffizi",)),
        _mon_item("prado", "museum", "Museo del Prado", "Spain", 1819, pmw=3.1, fam=0.64, mem=0.71, aliases=("Prado",)),
        _mon_item("rijksmuseum", "museum", "Rijksmuseum", "Netherlands", 1800, pmw=2.6, fam=0.57, mem=0.79),
        _mon_item("hermitage", "museum", "State Hermitage", "Russia", 1764, pmw=3.7, fam=0.69, mem=0.64, aliases=("Hermitage Museum",)),
        _mon_item("topkapı", "landmark", "Topkapi Palace", "Turkey", 1465, pmw=1.8, fam=0.45, mem=0.84),
        _mon_item("alma_observatory", "observatory", "ALMA Observatory", "Chile", 2011, pmw=1.3, fam=0.31, mem=0.90),
        _mon_item("greenwich_obs", "observatory", "Royal Observatory Greenwich", "United Kingdom", 1675, pmw=2.9, fam=0.66, mem=0.67),
        _mon_item("paranal", "observatory", "Paranal Observatory", "Chile", 1998, pmw=0.61, fam=0.17, mem=0.91),
        _mon_item("mauna_kea", "observatory", "Mauna Kea Observatories", "United States", 1967, pmw=1.7, fam=0.44, mem=0.84),
        _mon_item("jantar_mantar", "observatory", "Jantar Mantar", "India", 1734, pmw=0.78, fam=0.22, mem=0.93),
    ]
