"""Curated botanical crops, textile fibers, spices, fermented foods, and beverages."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _cul_item(
    cid: str,
    etype: str,
    name: str,
    origin: str,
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
        canonical_id=f"bot_cul:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Culinary & Everyday", "Biology & Medicine"),
        aliases=tuple(recs),
        attributes={"origin": origin.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="fao-crop-origins-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r2",
    )


def load_botanical_culinary_origins_entities() -> list[CanonicalEntity]:
    """Return curated world spices, heirloom grains, fermented dishes, and textiles."""
    return [
        _cul_item("cardamom", "spice", "Cardamom", "India", {"part": "seed_pod"}, pmw=4.1, fam=0.69, mem=0.58),
        _cul_item("saffron", "spice", "Saffron", "Iran", {"part": "stigma"}, pmw=5.8, fam=0.77, mem=0.52),
        _cul_item("asafoetida", "spice", "Asafoetida", "Afghanistan", {"part": "resin"}, pmw=0.44, fam=0.14, mem=0.95, aliases=("Hing",)),
        _cul_item("sumac", "spice", "Sumac", "Levant", {"part": "berry"}, pmw=1.9, fam=0.42, mem=0.81),
        _cul_item("mahlab", "spice", "Mahlab", "Syria", {"part": "cherry_kernel"}, pmw=0.18, fam=0.06, mem=0.93, aliases=("Mahleb",)),
        _cul_item("fenugreek", "spice", "Fenugreek", "Mediterranean", {"part": "seed"}, pmw=2.1, fam=0.46, mem=0.78, aliases=("Methi",)),
        _cul_item("galangal", "spice", "Galangal", "Indonesia", {"part": "rhizome"}, pmw=0.79, fam=0.22, mem=0.88),
        _cul_item("star_anise", "spice", "Star Anise", "China", {"part": "pericarp"}, pmw=2.6, fam=0.55, mem=0.73),
        _cul_item("allspice", "spice", "Allspice", "Jamaica", {"part": "berry"}, pmw=2.4, fam=0.58, mem=0.69, aliases=("Pimento",)),
        _cul_item("grains_of_paradise", "spice", "Grains of Paradise", "West Africa", {"part": "seed"}, pmw=0.22, fam=0.07, mem=0.96, aliases=("Melegueta Pepper",)),
        _cul_item("long_pepper", "spice", "Long Pepper", "India", {"part": "catkin"}, pmw=0.31, fam=0.10, mem=0.92, aliases=("Pippali",)),
        _cul_item("ajwain", "spice", "Ajwain", "Egypt", {"part": "fruit"}, pmw=0.35, fam=0.11, mem=0.91, aliases=("Carom Seeds",)),
        _cul_item("nigella", "spice", "Nigella", "Southwest Asia", {"part": "seed"}, pmw=0.68, fam=0.19, mem=0.89, aliases=("Kalonji", "Black Cumin")),
        _cul_item("annatto", "spice", "Annatto", "South America", {"part": "seed"}, pmw=0.74, fam=0.21, mem=0.88, aliases=("Achiote",)),
        _cul_item("teff", "grain", "Teff", "Ethiopia", {"family": "Poaceae"}, pmw=0.91, fam=0.24, mem=0.91),
        _cul_item("fonio", "grain", "Fonio", "West Africa", {"family": "Poaceae"}, pmw=0.27, fam=0.08, mem=0.94),
        _cul_item("amaranth", "grain", "Amaranth", "Mesoamerica", {"family": "Amaranthaceae"}, pmw=1.8, fam=0.41, mem=0.83),
        _cul_item("kamut", "grain", "Kamut", "Middle East", {"family": "Poaceae"}, pmw=0.61, fam=0.19, mem=0.86, aliases=("Khorasan Wheat",)),
        _cul_item("spelt", "grain", "Spelt", "Near East", {"family": "Poaceae"}, pmw=2.2, fam=0.53, mem=0.74, aliases=("Dinkel",)),
        _cul_item("einkorn", "grain", "Einkorn", "Anatolia", {"family": "Poaceae"}, pmw=0.52, fam=0.16, mem=0.90),
        _cul_item("farro", "grain", "Farro", "Italy", {"family": "Poaceae"}, pmw=1.7, fam=0.45, mem=0.79, aliases=("Emmer",)),
        _cul_item("buckwheat", "grain", "Buckwheat", "Southeast Asia", {"family": "Polygonaceae"}, pmw=3.5, fam=0.68, mem=0.59),
        _cul_item("quinoa", "grain", "Quinoa", "Andes", {"family": "Amaranthaceae"}, pmw=8.4, fam=0.85, mem=0.39),
        _cul_item("sorghum", "grain", "Sorghum", "Northeast Africa", {"family": "Poaceae"}, pmw=2.9, fam=0.51, mem=0.76),
        _cul_item("injera", "fermented_food", "Injera", "Ethiopia", {"starter": "teff"}, pmw=0.88, fam=0.28, mem=0.91),
        _cul_item("tempeh", "fermented_food", "Tempeh", "Indonesia", {"starter": "Rhizopus"}, pmw=2.4, fam=0.58, mem=0.73),
        _cul_item("natto", "fermented_food", "Natto", "Japan", {"starter": "Bacillus"}, pmw=0.95, fam=0.29, mem=0.89),
        _cul_item("kombucha", "fermented_food", "Kombucha", "East Asia", {"starter": "SCOBY"}, pmw=4.7, fam=0.74, mem=0.52),
        _cul_item("kefir", "fermented_food", "Kefir", "Caucasus", {"starter": "grains"}, pmw=3.1, fam=0.62, mem=0.67),
        _cul_item("kimchi", "fermented_food", "Kimchi", "Korea", {"starter": "lactobacillus"}, pmw=7.6, fam=0.84, mem=0.41),
        _cul_item("miso", "fermented_food", "Miso", "Japan", {"starter": "koji"}, pmw=6.2, fam=0.81, mem=0.46),
        _cul_item("doenjang", "fermented_food", "Doenjang", "Korea", {"starter": "meju"}, pmw=0.39, fam=0.13, mem=0.90),
        _cul_item("garum", "fermented_food", "Garum", "Mediterranean", {"starter": "anchovy"}, pmw=0.66, fam=0.19, mem=0.94),
        _cul_item("skyr", "fermented_food", "Skyr", "Iceland", {"starter": "dairy"}, pmw=1.4, fam=0.36, mem=0.84),
        _cul_item("kvass", "fermented_food", "Kvass", "Eastern Europe", {"starter": "rye_bread"}, pmw=0.59, fam=0.17, mem=0.91),
        _cul_item("pulque", "fermented_food", "Pulque", "Mexico", {"starter": "agave"}, pmw=0.48, fam=0.15, mem=0.92),
        _cul_item("pina_fiber", "textile", "Pina Fiber", "Philippines", {"source": "pineapple_leaf"}, pmw=0.19, fam=0.06, mem=0.95, aliases=("Piña",)),
        _cul_item("ramie", "textile", "Ramie", "East Asia", {"source": "Boehmeria"}, pmw=0.42, fam=0.12, mem=0.91),
        _cul_item("kapok", "textile", "Kapok", "Mesoamerica", {"source": "Ceiba"}, pmw=0.58, fam=0.18, mem=0.89),
        _cul_item("alpaca_wool", "textile", "Alpaca", "Peru", {"source": "Vicugna"}, pmw=4.3, fam=0.73, mem=0.56),
        _cul_item("vicuna_wool", "textile", "Vicuna", "Andes", {"source": "Vicugna_vicugna"}, pmw=0.62, fam=0.19, mem=0.92, aliases=("Vicuña",)),
    ]
