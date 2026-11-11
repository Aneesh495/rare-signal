"""Curated active/historic volcanoes, calderas, glaciers, and oceanic trenches."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _volc(
    cid: str,
    etype: str,
    name: str,
    region: str,
    metric_val: int,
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
        canonical_id=f"geo_tect:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Geography", "Science & Chemistry"),
        aliases=tuple(recs),
        attributes={"region": region.lower(), "elevation_or_depth_m": metric_val},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="smithsonian-gvp-2026:volcanoes",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r4",
    )


def load_world_volcanoes_tectonics_entities() -> list[CanonicalEntity]:
    """Return curated volcanoes, oceanic trenches, and major glaciers."""
    return [
        _volc("krakatoa", "volcano", "Krakatoa", "Indonesia", 813, pmw=3.2, fam=0.73, mem=0.69, aliases=("Krakatau",)),
        _volc("tambora", "volcano", "Mount Tambora", "Indonesia", 2850, pmw=0.95, fam=0.31, mem=0.93),
        _volc("eyjafjallajokull", "volcano", "Eyjafjallajokull", "Iceland", 1651, pmw=1.4, fam=0.41, mem=0.96, aliases=("Eyjafjallajökull",)),
        _volc("cotopaxi", "volcano", "Cotopaxi", "Ecuador", 5897, pmw=1.1, fam=0.33, mem=0.91),
        _volc("popocatepetl", "volcano", "Popocatepetl", "Mexico", 5426, pmw=1.3, fam=0.38, mem=0.93, aliases=("Popocatépetl",)),
        _volc("erebus", "volcano", "Mount Erebus", "Antarctica", 3794, pmw=0.92, fam=0.29, mem=0.94),
        _volc("stromboli", "volcano", "Stromboli", "Italy", 924, pmw=1.7, fam=0.46, mem=0.87),
        _volc("etna", "volcano", "Mount Etna", "Italy", 3357, pmw=3.8, fam=0.76, mem=0.58),
        _volc("vesuvius", "volcano", "Mount Vesuvius", "Italy", 1281, pmw=6.2, fam=0.89, mem=0.36),
        _volc("pinatubo", "volcano", "Mount Pinatubo", "Philippines", 1486, pmw=1.8, fam=0.49, mem=0.85),
        _volc("mauna_loa", "volcano", "Mauna Loa", "Hawaii", 4169, pmw=2.4, fam=0.63, mem=0.74),
        _volc("kilauea", "volcano", "Kilauea", "Hawaii", 1247, pmw=2.1, fam=0.59, mem=0.77),
        _volc("nyiragongo", "volcano", "Mount Nyiragongo", "DR Congo", 3470, pmw=0.54, fam=0.17, mem=0.94),
        _volc("sakurajima", "volcano", "Sakurajima", "Japan", 1117, pmw=0.68, fam=0.21, mem=0.91),
        _volc("heklavolcano", "volcano", "Hekla", "Iceland", 1491, pmw=0.74, fam=0.22, mem=0.90),
        _volc("olympus_mons", "volcano", "Olympus Mons", "Mars", 21900, pmw=2.2, fam=0.58, mem=0.84),
        _volc("mariana_trench", "ocean_trench", "Mariana Trench", "Pacific", -10984, pmw=4.6, fam=0.81, mem=0.48),
        _volc("tonga_trench", "ocean_trench", "Tonga Trench", "Pacific", -10882, pmw=0.49, fam=0.15, mem=0.92),
        _volc("puerto_rico_trench", "ocean_trench", "Puerto Rico Trench", "Atlantic", -8376, pmw=0.62, fam=0.19, mem=0.90),
        _volc("java_trench", "ocean_trench", "Java Trench", "Indian", -7290, pmw=0.58, fam=0.18, mem=0.91, aliases=("Sunda Trench",)),
        _volc("kuril_trench", "ocean_trench", "Kuril-Kamchatka Trench", "Pacific", -10542, pmw=0.27, fam=0.09, mem=0.94),
        _volc("atacama_trench", "ocean_trench", "Peru-Chile Trench", "Pacific", -8065, pmw=0.35, fam=0.11, mem=0.93),
        _volc("lambert_glacier", "glacier", "Lambert Glacier", "Antarctica", 100, pmw=0.38, fam=0.12, mem=0.94),
        _volc("vatnajokull", "glacier", "Vatnajokull", "Iceland", 2110, pmw=0.79, fam=0.24, mem=0.93, aliases=("Vatnajökull",)),
        _volc("siachen", "glacier", "Siachen Glacier", "Karakoram", 5753, pmw=0.91, fam=0.26, mem=0.91),
        _volc("aletsch", "glacier", "Aletsch Glacier", "Switzerland", 4158, pmw=0.44, fam=0.14, mem=0.92),
        _volc("athabasca", "glacier", "Athabasca Glacier", "Canada", 2700, pmw=0.52, fam=0.17, mem=0.89),
    ]
