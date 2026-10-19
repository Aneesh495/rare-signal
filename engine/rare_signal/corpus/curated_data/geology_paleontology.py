"""Curated geological eras, rock formations, fossils, and global paleontological sites."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _geo_deep(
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
        categories=("Science & Chemistry", "Biology & Medicine"),
        aliases=tuple(recs),
        attributes={"continent": continent.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.49,
        source_ref=f"ics-stratigraphic-2026:{etype}",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_geology_paleontology_entities() -> list[CanonicalEntity]:
    """Return curated geological intervals, fossil taxa, and fossil formations."""
    entries = [
        _geo_deep("geol_era", "cambrian", "geological_period", "Cambrian", "global", {"ma_start": 538.8}, pmw=6.2, fam=0.72, mem=0.62),
        _geo_deep("geol_era", "ordovician", "geological_period", "Ordovician", "global", {"ma_start": 485.4}, pmw=1.8, fam=0.38, mem=0.81),
        _geo_deep("geol_era", "silurian", "geological_period", "Silurian", "global", {"ma_start": 443.8}, pmw=1.7, fam=0.36, mem=0.83),
        _geo_deep("geol_era", "devonian", "geological_period", "Devonian", "global", {"ma_start": 419.2}, pmw=2.4, fam=0.45, mem=0.78),
        _geo_deep("geol_era", "carboniferous", "geological_period", "Carboniferous", "global", {"ma_start": 358.9}, pmw=3.1, fam=0.53, mem=0.73),
        _geo_deep("geol_era", "permian", "geological_period", "Permian", "global", {"ma_start": 298.9}, pmw=4.3, fam=0.61, mem=0.68),
        _geo_deep("geol_era", "triassic", "geological_period", "Triassic", "global", {"ma_start": 251.9}, pmw=7.9, fam=0.80, mem=0.48),
        _geo_deep("geol_era", "jurassic", "geological_period", "Jurassic", "global", {"ma_start": 201.4}, pmw=19.2, fam=0.95, mem=0.22),
        _geo_deep("geol_era", "cretaceous", "geological_period", "Cretaceous", "global", {"ma_start": 145.0}, pmw=10.5, fam=0.86, mem=0.41),
        _geo_deep("geol_era", "paleogene", "geological_period", "Paleogene", "global", {"ma_start": 66.0}, pmw=1.3, fam=0.28, mem=0.86, aliases=("Palaeogene",)),
        _geo_deep("geol_era", "neogene", "geological_period", "Neogene", "global", {"ma_start": 23.0}, pmw=1.2, fam=0.25, mem=0.88),
        _geo_deep("geol_era", "pleistocene", "geological_period", "Pleistocene", "global", {"ma_start": 2.58}, pmw=6.1, fam=0.69, mem=0.65),
        _geo_deep("geol_era", "holocene", "geological_period", "Holocene", "global", {"ma_start": 0.0117}, pmw=5.4, fam=0.64, mem=0.66),
        _geo_deep("geol_era", "ediacaran", "geological_period", "Ediacaran", "global", {"ma_start": 635.0}, pmw=0.62, fam=0.14, mem=0.94),
        _geo_deep("geol_era", "cryogenian", "geological_period", "Cryogenian", "global", {"ma_start": 720.0}, pmw=0.35, fam=0.11, mem=0.95),
        _geo_deep("geol_era", "tonian", "geological_period", "Tonian", "global", {"ma_start": 1000.0}, pmw=0.19, fam=0.07, mem=0.91),
        _geo_deep("geol_era", "stenian", "geological_period", "Stenian", "global", {"ma_start": 1200.0}, pmw=0.14, fam=0.06, mem=0.89),
        _geo_deep("geol_era", "ectasian", "geological_period", "Ectasian", "global", {"ma_start": 1400.0}, pmw=0.11, fam=0.05, mem=0.88),
        _geo_deep("geol_era", "calymmian", "geological_period", "Calymmian", "global", {"ma_start": 1600.0}, pmw=0.09, fam=0.04, mem=0.87),
        _geo_deep("geol_era", "orosirian", "geological_period", "Orosirian", "global", {"ma_start": 2050.0}, pmw=0.12, fam=0.05, mem=0.90),
        _geo_deep("geol_era", "rhyacian", "geological_period", "Rhyacian", "global", {"ma_start": 2300.0}, pmw=0.08, fam=0.04, mem=0.88),
        _geo_deep("geol_era", "siderian", "geological_period", "Siderian", "global", {"ma_start": 2500.0}, pmw=0.15, fam=0.06, mem=0.91),
        _geo_deep("geol_fossil", "trilobite", "fossil_taxon", "Trilobite", "global", {"group": "arthropod"}, pmw=3.2, fam=0.66, mem=0.72),
        _geo_deep("geol_fossil", "ammonite", "fossil_taxon", "Ammonite", "global", {"group": "cephalopod"}, pmw=2.8, fam=0.58, mem=0.77),
        _geo_deep("geol_fossil", "archaeopteryx", "fossil_taxon", "Archaeopteryx", "Europe", {"group": "theropod"}, pmw=2.5, fam=0.59, mem=0.84),
        _geo_deep("geol_fossil", "tiktaalik", "fossil_taxon", "Tiktaalik", "North America", {"group": "tetrapodomorph"}, pmw=0.71, fam=0.19, mem=0.94),
        _geo_deep("geol_fossil", "anomalocaris", "fossil_taxon", "Anomalocaris", "North America", {"group": "radiodont"}, pmw=0.49, fam=0.16, mem=0.95),
        _geo_deep("geol_fossil", "hallucigenia", "fossil_taxon", "Hallucigenia", "North America", {"group": "lobopodian"}, pmw=0.55, fam=0.18, mem=0.97),
        _geo_deep("geol_fossil", "opabinia", "fossil_taxon", "Opabinia", "North America", {"group": "stem_arthropod"}, pmw=0.33, fam=0.11, mem=0.96),
        _geo_deep("geol_fossil", "coelacanth", "fossil_taxon", "Coelacanth", "Africa", {"group": "lobe_finned_fish"}, pmw=1.4, fam=0.41, mem=0.89),
        _geo_deep("geol_fossil", "plesiosaur", "fossil_taxon", "Plesiosaur", "Europe", {"group": "sauropterygian"}, pmw=2.1, fam=0.63, mem=0.66),
        _geo_deep("geol_fossil", "quetzalcoatlus", "fossil_taxon", "Quetzalcoatlus", "North America", {"group": "pterosaur"}, pmw=0.64, fam=0.22, mem=0.93),
        _geo_deep("geol_fossil", "therizinosaurus", "fossil_taxon", "Therizinosaurus", "Asia", {"group": "theropod"}, pmw=0.58, fam=0.19, mem=0.91),
        _geo_deep("geol_fossil", "diplodocus", "fossil_taxon", "Diplodocus", "North America", {"group": "sauropod"}, pmw=2.4, fam=0.68, mem=0.61),
        _geo_deep("geol_fossil", "ichthyosaur", "fossil_taxon", "Ichthyosaur", "Europe", {"group": "marine_reptile"}, pmw=1.5, fam=0.39, mem=0.83),
        _geo_deep("geol_fossil", "meganeura", "fossil_taxon", "Meganeura", "Europe", {"group": "griffinfly"}, pmw=0.29, fam=0.10, mem=0.95),
        _geo_deep("geol_fossil", "dunkleosteus", "fossil_taxon", "Dunkleosteus", "North America", {"group": "placoderm"}, pmw=0.44, fam=0.15, mem=0.94),
        _geo_deep("geol_fossil", "paraceratherium", "fossil_taxon", "Paraceratherium", "Asia", {"group": "indricothere"}, pmw=0.21, fam=0.08, mem=0.92, aliases=("Indricotherium", "Baluchitherium")),
        _geo_deep("geol_site", "burgess_shale", "fossil_formation", "Burgess Shale", "North America", {"age_ma": 508}, pmw=0.92, fam=0.26, mem=0.91),
        _geo_deep("geol_site", "solnhofen", "fossil_formation", "Solnhofen Limestone", "Europe", {"age_ma": 150}, pmw=0.38, fam=0.14, mem=0.88),
        _geo_deep("geol_site", "messer_pit", "fossil_formation", "Messel Pit", "Europe", {"age_ma": 47}, pmw=0.27, fam=0.09, mem=0.89),
        _geo_deep("geol_site", "chengjiang", "fossil_formation", "Chengjiang Biota", "Asia", {"age_ma": 518}, pmw=0.25, fam=0.09, mem=0.90),
        _geo_deep("geol_site", "ediacara_hills", "fossil_formation", "Ediacara Hills", "Oceania", {"age_ma": 555}, pmw=0.24, fam=0.08, mem=0.91),
    ]
    return entries
