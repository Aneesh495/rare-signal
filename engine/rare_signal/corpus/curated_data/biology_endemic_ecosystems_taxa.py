"""Curated endemic fauna, extremophile organisms, keystone plant genera, and global biomes."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _bio_item(
    cid: str,
    etype: str,
    name: str,
    biome_or_region: str,
    taxon: str,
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
        canonical_id=f"bio_eco:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Biology & Nature",),
        aliases=tuple(recs),
        attributes={"region": biome_or_region.lower(), "taxon": taxon.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.47,
        source_ref="gbif-catalogueoflife-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r3",
    )


def load_biology_endemic_ecosystems_entities() -> list[CanonicalEntity]:
    """Return curated endemic island/continental fauna, extremophiles, and biomes."""
    return [
        _bio_item("kakapo", "endemic_fauna", "Kakapo", "New Zealand", "Strigops habroptilus", pmw=1.1, fam=0.33, mem=0.95, aliases=("Kākāpō",)),
        _bio_item("takahe", "endemic_fauna", "Takahe", "New Zealand", "Porphyrio hochstetteri", pmw=0.38, fam=0.13, mem=0.94, aliases=("Takahē",)),
        _bio_item("tuatara", "endemic_fauna", "Tuatara", "New Zealand", "Sphenodon punctatus", pmw=0.92, fam=0.29, mem=0.95),
        _bio_item("fossa", "endemic_fauna", "Fossa", "Madagascar", "Cryptoprocta ferox", pmw=1.2, fam=0.36, mem=0.91),
        _bio_item("indri", "endemic_fauna", "Indri", "Madagascar", "Indri indri", pmw=0.44, fam=0.14, mem=0.94),
        _bio_item("aye_aye", "endemic_fauna", "Aye-aye", "Madagascar", "Daubentonia madagascariensis", pmw=1.4, fam=0.42, mem=0.92),
        _bio_item("tenrec", "endemic_fauna", "Streaked Tenrec", "Madagascar", "Hemicentetes", pmw=0.31, fam=0.10, mem=0.94),
        _bio_item("quokka", "endemic_fauna", "Quokka", "Australia", "Setonix brachyurus", pmw=1.8, fam=0.51, mem=0.89),
        _bio_item("echidna", "endemic_fauna", "Echidna", "Australia", "Tachyglossidae", pmw=2.2, fam=0.59, mem=0.83),
        _bio_item("numbat", "endemic_fauna", "Numbat", "Australia", "Myrmecobius fasciatus", pmw=0.52, fam=0.17, mem=0.93),
        _bio_item("bilby", "endemic_fauna", "Greater Bilby", "Australia", "Macrotis lagotis", pmw=0.61, fam=0.19, mem=0.91, aliases=("Bilby",)),
        _bio_item("okapi", "endemic_fauna", "Okapi", "DR Congo", "Okapia johnstoni", pmw=1.6, fam=0.47, mem=0.92),
        _bio_item("bonobo", "endemic_fauna", "Bonobo", "DR Congo", "Pan paniscus", pmw=2.9, fam=0.66, mem=0.78),
        _bio_item("saola", "endemic_fauna", "Saola", "Vietnam", "Pseudoryx nghetinhensis", pmw=0.28, fam=0.09, mem=0.97),
        _bio_item("axolotl", "endemic_fauna", "Axolotl", "Mexico", "Ambystoma mexicanum", pmw=3.5, fam=0.71, mem=0.82),
        _bio_item("olm", "endemic_fauna", "Olm", "Dinaric Alps", "Proteus anguinus", pmw=0.49, fam=0.16, mem=0.95),
        _bio_item("tardigrade", "extremophile", "Tardigrade", "global", "Tardigrada", pmw=3.2, fam=0.68, mem=0.88, aliases=("Water Bear",)),
        _bio_item("deinococcus", "extremophile", "Deinococcus radiodurans", "global", "Bacteria", pmw=0.56, fam=0.18, mem=0.96),
        _bio_item("thermus_aquaticus", "extremophile", "Thermus aquaticus", "Yellowstone", "Bacteria", pmw=0.81, fam=0.25, mem=0.94),
        _bio_item("riftia", "extremophile", "Riftia pachyptila", "Hydrothermal Vent", "Annelida", pmw=0.34, fam=0.11, mem=0.95, aliases=("Giant Tube Worm",)),
        _bio_item("yeti_crab", "extremophile", "Yeti Crab", "Pacific Antarctic Ridge", "Kiwa hirsuta", pmw=0.42, fam=0.14, mem=0.95),
        _bio_item("taiga", "biome", "Taiga", "circumboreal", "boreal_forest", pmw=3.8, fam=0.72, mem=0.67, aliases=("Boreal Forest",)),
        _bio_item("chaparral", "biome", "Chaparral", "mediterranean", "shrubland", pmw=2.1, fam=0.52, mem=0.79),
        _bio_item("paramo", "biome", "Paramo", "Andes", "alpine_tundra", pmw=0.46, fam=0.14, mem=0.93, aliases=("Páramo",)),
        _bio_item("fynbos", "biome", "Fynbos", "South Africa", "shrubland", pmw=0.59, fam=0.18, mem=0.94),
        _bio_item("cerrado", "biome", "Cerrado", "Brazil", "savanna", pmw=0.74, fam=0.21, mem=0.90),
        _bio_item("pantanal", "biome", "Pantanal", "Brazil", "wetland", pmw=1.4, fam=0.38, mem=0.89),
        _bio_item("caatinga", "biome", "Caatinga", "Brazil", "xeric_shrubland", pmw=0.35, fam=0.11, mem=0.93),
        _bio_item("steppe", "biome", "Steppe", "Eurasia", "grassland", pmw=4.9, fam=0.79, mem=0.56),
        _bio_item("veldt", "biome", "Highveld", "South Africa", "grassland", pmw=0.95, fam=0.29, mem=0.88, aliases=("Veldt",)),
    ]
