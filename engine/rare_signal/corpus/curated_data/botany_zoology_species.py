"""Curated botany and zoology species registry with binomial Latin aliases."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _sp(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
    latin_binomial: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
) -> CanonicalEntity:
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Biology & Nature",),
        aliases=(
            AliasRecord(surface=name, normalized=fold_unicode(name), language="en"),
            AliasRecord(surface=latin_binomial, normalized=fold_unicode(latin_binomial), language="la"),
        ),
        attributes={"binomial": latin_binomial.lower(), **attrs},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.40,
        source_ref="gbif-col-cc-by-snapshot-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_botany_zoology_species_entities() -> list[CanonicalEntity]:
    """Return curated animal, bird, and botanical species with Latin binomial aliases."""
    return [
        _sp("animal", "snow_leopard", "animal", "Snow leopard", "Panthera uncia", {"class": "mammal", "continent": "asia"}, pmw=5.4, fam=0.79, mem=0.49),
        _sp("animal", "clouded_leopard", "animal", "Clouded leopard", "Neofelis nebulosa", {"class": "mammal", "continent": "asia"}, pmw=1.3, fam=0.28, mem=0.88),
        _sp("animal", "maned_wolf", "animal", "Maned wolf", "Chrysocyon brachyurus", {"class": "mammal", "continent": "south america"}, pmw=1.4, fam=0.29, mem=0.89),
        _sp("animal", "viscacha", "animal", "Viscacha", "Lagidium viscacia", {"class": "mammal", "continent": "south america"}, pmw=0.5, fam=0.12, mem=0.92),
        _sp("animal", "gerenuk", "animal", "Gerenuk", "Litocranius walleri", {"class": "mammal", "continent": "africa"}, pmw=0.7, fam=0.16, mem=0.93),
        _sp("animal", "klipspringer", "animal", "Klipspringer", "Oreotragus oreotragus", {"class": "mammal", "continent": "africa"}, pmw=0.6, fam=0.14, mem=0.91),
        _sp("animal", "kinkajou", "animal", "Kinkajou", "Potos flavus", {"class": "mammal", "continent": "south america"}, pmw=1.2, fam=0.26, mem=0.88),
        _sp("animal", "coati", "animal", "Coati", "Nasua nasua", {"class": "mammal", "continent": "south america"}, pmw=1.8, fam=0.35, mem=0.83),
        _sp("animal", "babirusa", "animal", "Babirusa", "Babyrousa babyrussa", {"class": "mammal", "continent": "asia"}, pmw=0.6, fam=0.14, mem=0.93),
        _sp("animal", "solenodon", "animal", "Solenodon", "Solenodon paradoxus", {"class": "mammal", "continent": "north america"}, pmw=0.4, fam=0.10, mem=0.94),
        _sp("animal", "desman", "animal", "Pyrenean desman", "Galemys pyrenaicus", {"class": "mammal", "continent": "europe"}, pmw=0.3, fam=0.08, mem=0.94),
        _sp("animal", "genet", "animal", "Common genet", "Genetta genetta", {"class": "mammal", "continent": "europe"}, pmw=0.9, fam=0.20, mem=0.89),
        _sp("animal", "markhor", "animal", "Markhor", "Capra falconeri", {"class": "mammal", "continent": "asia"}, pmw=1.1, fam=0.23, mem=0.91),
        _sp("animal", "takhi", "animal", "Przewalski's horse", "Equus ferus przewalskii", {"class": "mammal", "continent": "asia"}, pmw=1.5, fam=0.31, mem=0.88),
        _sp("animal", "bonobo", "animal", "Bonobo", "Pan paniscus", {"class": "mammal", "continent": "africa"}, pmw=4.9, fam=0.71, mem=0.58),
        _sp("animal", "mandrill", "animal", "Mandrill", "Mandrillus sphinx", {"class": "mammal", "continent": "africa"}, pmw=3.2, fam=0.58, mem=0.69),
        _sp("animal", "gelada", "animal", "Gelada", "Theropithecus gelada", {"class": "mammal", "continent": "africa"}, pmw=0.8, fam=0.17, mem=0.92),
        _sp("animal", "narwhal_whale", "animal", "Bowhead whale", "Balaena mysticetus", {"class": "mammal", "marine": True}, pmw=1.7, fam=0.34, mem=0.85),
        _sp("animal", "vaquita_porpoise", "animal", "Irrawaddy dolphin", "Orcaella brevirostris", {"class": "mammal", "marine": True}, pmw=1.2, fam=0.25, mem=0.88),
        _sp("bird", "lyrebird", "bird", "Lyrebird", "Menura novaehollandiae", {"flightless": False, "continent": "oceania"}, pmw=1.6, fam=0.33, mem=0.89),
        _sp("bird", "bowerbird", "bird", "Bowerbird", "Ptilonorhynchus violaceus", {"flightless": False, "continent": "oceania"}, pmw=1.4, fam=0.29, mem=0.88),
        _sp("bird", "oilbird", "bird", "Oilbird", "Steatornis caripensis", {"flightless": False, "continent": "south america"}, pmw=0.5, fam=0.12, mem=0.93),
        _sp("bird", "takahe", "bird", "Takahe", "Porphyrio hochstetteri", {"flightless": True, "continent": "oceania"}, pmw=0.7, fam=0.15, mem=0.93),
        _sp("bird", "keabird", "bird", "Kea", "Nestor notabilis", {"flightless": False, "continent": "oceania"}, pmw=1.9, fam=0.38, mem=0.85),
        _sp("bird", "ptarmigan_bird", "bird", "Lammergeier", "Gypaetus barbatus", {"flightless": False, "continent": "europe"}, pmw=0.6, fam=0.14, mem=0.92),
        _sp("plant", "bristlecone", "plant", "Bristlecone pine", "Pinus longaeva", {"tree": True, "continent": "north america"}, pmw=2.1, fam=0.41, mem=0.84),
        _sp("plant", "monkey_puzzle", "plant", "Monkey puzzle tree", "Araucaria araucana", {"tree": True, "continent": "south america"}, pmw=1.5, fam=0.32, mem=0.88),
        _sp("plant", "dragon_blood", "plant", "Dragon's blood tree", "Dracaena cinnabari", {"tree": True, "continent": "asia"}, pmw=1.2, fam=0.26, mem=0.91),
        _sp("plant", "sundew", "plant", "Sundew", "Drosera rotundifolia", {"tree": False, "carnivorous": True}, pmw=1.8, fam=0.36, mem=0.85),
        _sp("plant", "pitcher_plant", "plant", "Pitcher plant", "Nepenthes rajah", {"tree": False, "carnivorous": True}, pmw=3.2, fam=0.56, mem=0.71),
        _sp("plant", "corpse_flower", "plant", "Titan arum", "Amorphophallus titanum", {"tree": False, "continent": "asia"}, pmw=1.9, fam=0.39, mem=0.86),
        _sp("plant", "kudzu", "plant", "Kudzu", "Pueraria montana", {"tree": False, "continent": "asia"}, pmw=3.4, fam=0.55, mem=0.72),
    ]
