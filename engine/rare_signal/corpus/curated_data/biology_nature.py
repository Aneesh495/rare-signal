"""Curated biology, zoology, paleontology, and botany entity registry."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _bio(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
    attrs: dict[str, object],
    *,
    pmw: float,
    fam: float,
    mem: float,
    aliases: tuple[str, ...] = (),
) -> CanonicalEntity:
    alias_recs = [AliasRecord(surface=name, normalized=fold_unicode(name))] + [
        AliasRecord(surface=a, normalized=fold_unicode(a)) for a in aliases
    ]
    return CanonicalEntity(
        canonical_id=f"{prefix}:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Biology & Nature",),
        aliases=tuple(alias_recs),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.38,
        source_ref="catalogue-of-life-snapshot-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_biology_entities() -> list[CanonicalEntity]:
    """Return animals, birds, dinosaurs, and botanical plants/trees."""
    animals = [
        _bio("animal", "platypus", "animal", "Platypus", {"class": "mammal", "marsupial": False, "monotreme": True, "continent": "oceania"}, pmw=7.8, fam=0.79, mem=0.52),
        _bio("animal", "echidna", "animal", "Echidna", {"class": "mammal", "monotreme": True, "continent": "oceania"}, pmw=2.4, fam=0.41, mem=0.83),
        _bio("animal", "okapi", "animal", "Okapi", {"class": "mammal", "continent": "africa"}, pmw=1.8, fam=0.35, mem=0.89),
        _bio("animal", "axolotl", "animal", "Axolotl", {"class": "amphibian", "continent": "north america"}, pmw=5.2, fam=0.64, mem=0.72),
        _bio("animal", "pangolin", "animal", "Pangolin", {"class": "mammal", "continent": "asia"}, pmw=4.1, fam=0.56, mem=0.76),
        _bio("animal", "capybara", "animal", "Capybara", {"class": "mammal", "continent": "south america"}, pmw=6.4, fam=0.71, mem=0.63),
        _bio("animal", "narwhal", "animal", "Narwhal", {"class": "mammal", "marine": True}, pmw=5.9, fam=0.72, mem=0.61),
        _bio("animal", "wombat", "animal", "Wombat", {"class": "mammal", "marsupial": True, "continent": "oceania"}, pmw=4.7, fam=0.65, mem=0.66),
        _bio("animal", "quokka", "animal", "Quokka", {"class": "mammal", "marsupial": True, "continent": "oceania"}, pmw=2.1, fam=0.39, mem=0.86),
        _bio("animal", "numbat", "animal", "Numbat", {"class": "mammal", "marsupial": True, "continent": "oceania"}, pmw=0.8, fam=0.18, mem=0.92),
        _bio("animal", "tarsier", "animal", "Tarsier", {"class": "mammal", "continent": "asia"}, pmw=1.5, fam=0.29, mem=0.85),
        _bio("animal", "aye_aye", "animal", "Aye-aye", {"class": "mammal", "continent": "africa"}, pmw=1.3, fam=0.27, mem=0.89),
        _bio("animal", "fossa", "animal", "Fossa", {"class": "mammal", "continent": "africa"}, pmw=1.1, fam=0.23, mem=0.9),
        _bio("animal", "binturong", "animal", "Binturong", {"class": "mammal", "continent": "asia"}, pmw=0.7, fam=0.16, mem=0.93),
        _bio("animal", "manatee", "animal", "Manatee", {"class": "mammal", "marine": True}, pmw=6.2, fam=0.74, mem=0.58),
        _bio("animal", "dugong", "animal", "Dugong", {"class": "mammal", "marine": True}, pmw=1.9, fam=0.34, mem=0.84),
        _bio("animal", "tapir", "animal", "Tapir", {"class": "mammal", "continent": "south america"}, pmw=2.6, fam=0.43, mem=0.78),
        _bio("animal", "aardvark", "animal", "Aardvark", {"class": "mammal", "continent": "africa"}, pmw=3.8, fam=0.6, mem=0.68),
        _bio("animal", "tenrec", "animal", "Tenrec", {"class": "mammal", "continent": "africa"}, pmw=0.6, fam=0.14, mem=0.91),
        _bio("animal", "saiga", "animal", "Saiga", {"class": "mammal", "continent": "asia"}, pmw=1.0, fam=0.2, mem=0.9),
    ]

    birds = [
        _bio("bird", "kiwi", "bird", "Kiwi", {"flightless": True, "continent": "oceania"}, pmw=14.0, fam=0.82, mem=0.45),
        _bio("bird", "cassowary", "bird", "Cassowary", {"flightless": True, "continent": "oceania"}, pmw=2.7, fam=0.44, mem=0.82),
        _bio("bird", "kakapo", "bird", "Kakapo", {"flightless": True, "continent": "oceania"}, pmw=1.5, fam=0.28, mem=0.91),
        _bio("bird", "shoebill", "bird", "Shoebill", {"flightless": False, "continent": "africa"}, pmw=1.4, fam=0.27, mem=0.89),
        _bio("bird", "quetzal", "bird", "Quetzal", {"flightless": False, "continent": "north america"}, pmw=2.1, fam=0.35, mem=0.86),
        _bio("bird", "hoatzin", "bird", "Hoatzin", {"flightless": False, "continent": "south america"}, pmw=0.7, fam=0.15, mem=0.93),
        _bio("bird", "albatross", "bird", "Albatross", {"flightless": False, "marine": True}, pmw=9.5, fam=0.75, mem=0.5),
        _bio("bird", "ptarmigan", "bird", "Ptarmigan", {"flightless": False, "continent": "europe"}, pmw=1.3, fam=0.24, mem=0.88),
        _bio("bird", "kestrel", "bird", "Kestrel", {"flightless": False, "continent": "europe"}, pmw=3.4, fam=0.47, mem=0.72),
    ]

    dinosaurs = [
        _bio("dinosaur", "tyrannosaurus", "dinosaur", "Tyrannosaurus", {"period": "cretaceous", "diet": "carnivore"}, pmw=18.0, fam=0.96, mem=0.15, aliases=("T. rex", "Tyrannosaurus rex")),
        _bio("dinosaur", "triceratops", "dinosaur", "Triceratops", {"period": "cretaceous", "diet": "herbivore"}, pmw=11.0, fam=0.91, mem=0.25),
        _bio("dinosaur", "stegosaurus", "dinosaur", "Stegosaurus", {"period": "jurassic", "diet": "herbivore"}, pmw=8.4, fam=0.86, mem=0.32),
        _bio("dinosaur", "velociraptor", "dinosaur", "Velociraptor", {"period": "cretaceous", "diet": "carnivore"}, pmw=12.0, fam=0.9, mem=0.27),
        _bio("dinosaur", "ankylosaurus", "dinosaur", "Ankylosaurus", {"period": "cretaceous", "diet": "herbivore"}, pmw=3.6, fam=0.58, mem=0.68),
        _bio("dinosaur", "brontosaurus", "dinosaur", "Brontosaurus", {"period": "jurassic", "diet": "herbivore"}, pmw=5.9, fam=0.8, mem=0.45),
        _bio("dinosaur", "iguanodon", "dinosaur", "Iguanodon", {"period": "cretaceous", "diet": "herbivore"}, pmw=1.8, fam=0.35, mem=0.83),
        _bio("dinosaur", "therizinosaurus", "dinosaur", "Therizinosaurus", {"period": "cretaceous", "diet": "herbivore"}, pmw=1.3, fam=0.28, mem=0.89),
        _bio("dinosaur", "pachycephalosaurus", "dinosaur", "Pachycephalosaurus", {"period": "cretaceous", "diet": "herbivore"}, pmw=1.6, fam=0.33, mem=0.86),
        _bio("dinosaur", "compsognathus", "dinosaur", "Compsognathus", {"period": "jurassic", "diet": "carnivore"}, pmw=1.1, fam=0.24, mem=0.88),
        _bio("dinosaur", "deinonychus", "dinosaur", "Deinonychus", {"period": "cretaceous", "diet": "carnivore"}, pmw=1.4, fam=0.29, mem=0.87),
    ]

    plants = [
        _bio("plant", "baobab", "plant", "Baobab", {"tree": True, "continent": "africa"}, pmw=3.1, fam=0.52, mem=0.77),
        _bio("plant", "ginkgo", "plant", "Ginkgo", {"tree": True, "continent": "asia"}, pmw=6.2, fam=0.63, mem=0.65),
        _bio("plant", "sequoia", "plant", "Sequoia", {"tree": True, "continent": "north america"}, pmw=7.1, fam=0.7, mem=0.56),
        _bio("plant", "welwitschia", "plant", "Welwitschia", {"tree": False, "continent": "africa"}, pmw=0.5, fam=0.11, mem=0.94),
        _bio("plant", "rafflesia", "plant", "Rafflesia", {"tree": False, "continent": "asia"}, pmw=1.2, fam=0.24, mem=0.9),
        _bio("plant", "edelweiss", "plant", "Edelweiss", {"tree": False, "continent": "europe"}, pmw=3.5, fam=0.5, mem=0.78),
        _bio("plant", "jacaranda", "plant", "Jacaranda", {"tree": True, "continent": "south america"}, pmw=2.4, fam=0.38, mem=0.82),
        _bio("plant", "cypress", "plant", "Cypress", {"tree": True, "continent": "europe"}, pmw=9.8, fam=0.72, mem=0.47),
    ]

    return animals + birds + dinosaurs + plants
