"""Curated medicinal plants, iconic tree genera, orchids, and carnivorous flora."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _bot(
    cid: str,
    etype: str,
    name: str,
    origin: str,
    family: str,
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
        canonical_id=f"bot_flora:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Biology & Nature",),
        aliases=tuple(recs),
        attributes={"origin": origin.lower(), "family": family.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="kew-plants-of-world-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_botany_medicinal_trees_entities() -> list[CanonicalEntity]:
    """Return curated ancient trees, carnivorous plants, and medicinal botanicals."""
    return [
        _bot("ginkgo", "tree", "Ginkgo biloba", "China", "Ginkgoaceae", pmw=2.4, fam=0.61, mem=0.84, aliases=("Maidenhair Tree",)),
        _bot("wollemia", "tree", "Wollemi Pine", "Australia", "Araucariaceae", pmw=0.39, fam=0.13, mem=0.96),
        _bot("baobab", "tree", "Baobab", "Madagascar/Africa", "Malvaceae", pmw=2.6, fam=0.64, mem=0.82),
        _bot("dragon_blood_tree", "tree", "Dragon Blood Tree", "Socotra", "Asparagaceae", pmw=0.64, fam=0.21, mem=0.94),
        _bot("bristlecone_pine", "tree", "Bristlecone Pine", "United States", "Pinaceae", pmw=1.1, fam=0.34, mem=0.91),
        _bot("monkey_puzzle", "tree", "Monkey Puzzle Tree", "Chile", "Araucariaceae", pmw=1.3, fam=0.39, mem=0.89),
        _bot("quiver_tree", "tree", "Quiver Tree", "Namibia", "Asphodelaceae", pmw=0.32, fam=0.10, mem=0.95),
        _bot("banyan", "tree", "Banyan", "India", "Moraceae", pmw=2.8, fam=0.67, mem=0.73),
        _bot("jacaranda", "tree", "Jacaranda", "South America", "Bignoniaceae", pmw=1.8, fam=0.47, mem=0.85),
        _bot("kokerboom", "tree", "Ceiba", "Neotropics", "Malvaceae", pmw=0.71, fam=0.22, mem=0.89, aliases=("Silk-cotton Tree",)),
        _bot("nepenthes", "carnivorous_plant", "Nepenthes", "Borneo", "Nepenthaceae", pmw=0.78, fam=0.25, mem=0.93, aliases=("Tropical Pitcher Plant",)),
        _bot("sundew", "carnivorous_plant", "Sundew", "global", "Droseraceae", pmw=0.92, fam=0.31, mem=0.91, aliases=("Drosera",)),
        _bot("butterwort", "carnivorous_plant", "Butterwort", "Northern Hemisphere", "Lentibulariaceae", pmw=0.41, fam=0.14, mem=0.94, aliases=("Pinguicula",)),
        _bot("bladderwort", "carnivorous_plant", "Bladderwort", "global", "Lentibulariaceae", pmw=0.46, fam=0.15, mem=0.94, aliases=("Utricularia",)),
        _bot("cobra_lily", "carnivorous_plant", "Darlingtonia californica", "Oregon/California", "Sarraceniaceae", pmw=0.31, fam=0.10, mem=0.96, aliases=("Cobra Lily",)),
        _bot("welwitschia", "rare_plant", "Welwitschia", "Namib Desert", "Welwitschiaceae", pmw=0.35, fam=0.12, mem=0.97),
        _bot("rafflesia", "rare_plant", "Rafflesia arnoldii", "Sumatra", "Rafflesiaceae", pmw=0.74, fam=0.25, mem=0.95, aliases=("Corpse Flower",)),
        _bot("titan_arum", "rare_plant", "Titan Arum", "Sumatra", "Araceae", pmw=0.95, fam=0.32, mem=0.92, aliases=("Amorphophallus titanum",)),
        _bot("cinchona", "medicinal_plant", "Cinchona", "Andes", "Rubiaceae", pmw=0.69, fam=0.22, mem=0.92),
        _bot("sweet_wormwood", "medicinal_plant", "Artemisia annua", "China", "Asteraceae", pmw=0.58, fam=0.18, mem=0.93),
        _bot("foxglove", "medicinal_plant", "Foxglove", "Europe", "Plantaginaceae", pmw=2.1, fam=0.57, mem=0.79, aliases=("Digitalis purpurea",)),
        _bot("willow_bark", "medicinal_plant", "White Willow", "Eurasia", "Salicaceae", pmw=1.4, fam=0.41, mem=0.84),
    ]
