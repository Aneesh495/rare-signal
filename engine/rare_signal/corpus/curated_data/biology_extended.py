"""Extended biology entities: marine life, reptiles, insects, and fungi."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _bx(
    prefix: str,
    cid: str,
    etype: str,
    name: str,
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
        aliases=(AliasRecord(surface=name, normalized=fold_unicode(name)),),
        attributes=attrs,
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.41,
        source_ref="catalogue-of-life-snapshot-2026:extended",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r1",
    )


def load_biology_extended_entities() -> list[CanonicalEntity]:
    """Return marine fauna, reptiles, insects, and notable flora/fungi."""
    return [
        _bx("animal", "coelacanth", "animal", "Coelacanth", {"class": "fish", "marine": True}, pmw=1.6, fam=0.31, mem=0.90),
        _bx("animal", "nautilus", "animal", "Nautilus", {"class": "cephalopod", "marine": True}, pmw=5.1, fam=0.66, mem=0.64),
        _bx("animal", "cuttlefish", "animal", "Cuttlefish", {"class": "cephalopod", "marine": True}, pmw=4.3, fam=0.62, mem=0.66),
        _bx("animal", "beluga", "animal", "Beluga", {"class": "mammal", "marine": True}, pmw=6.8, fam=0.79, mem=0.49),
        _bx("animal", "vaquita", "animal", "Vaquita", {"class": "mammal", "marine": True}, pmw=0.9, fam=0.20, mem=0.92),
        _bx("animal", "tuatara", "animal", "Tuatara", {"class": "reptile", "continent": "oceania"}, pmw=1.1, fam=0.23, mem=0.91),
        _bx("animal", "gharial", "animal", "Gharial", {"class": "reptile", "continent": "asia"}, pmw=0.8, fam=0.18, mem=0.92),
        _bx("animal", "komodo_dragon", "animal", "Komodo dragon", {"class": "reptile", "continent": "asia"}, pmw=5.4, fam=0.77, mem=0.52),
        _bx("animal", "chameleon", "animal", "Chameleon", {"class": "reptile", "continent": "africa"}, pmw=9.8, fam=0.91, mem=0.28),
        _bx("animal", "cicada", "animal", "Cicada", {"class": "insect", "continent": "north america"}, pmw=4.9, fam=0.68, mem=0.60),
        _bx("animal", "tardigrade", "animal", "Tardigrade", {"class": "tardigrada", "microscopic": True}, pmw=2.9, fam=0.48, mem=0.83),
        _bx("animal", "mantis_shrimp", "animal", "Mantis shrimp", {"class": "crustacean", "marine": True}, pmw=2.4, fam=0.44, mem=0.85),
        _bx("animal", "caracal", "animal", "Caracal", {"class": "mammal", "continent": "africa"}, pmw=1.7, fam=0.33, mem=0.84),
        _bx("animal", "serval", "animal", "Serval", {"class": "mammal", "continent": "africa"}, pmw=1.9, fam=0.36, mem=0.82),
        _bx("animal", "ocelot", "animal", "Ocelot", {"class": "mammal", "continent": "south america"}, pmw=3.4, fam=0.56, mem=0.69),
        _bx("animal", "margay", "animal", "Margay", {"class": "mammal", "continent": "south america"}, pmw=0.6, fam=0.14, mem=0.93),
        _bx("animal", "ibex", "animal", "Ibex", {"class": "mammal", "continent": "europe"}, pmw=2.8, fam=0.46, mem=0.77),
        _bx("animal", "chamois", "animal", "Chamois", {"class": "mammal", "continent": "europe"}, pmw=2.2, fam=0.39, mem=0.81),
        _bx("bird", "secretary_bird", "bird", "Secretarybird", {"flightless": False, "continent": "africa"}, pmw=1.2, fam=0.25, mem=0.89),
        _bx("bird", "puffin", "bird", "Puffin", {"flightless": False, "marine": True, "continent": "europe"}, pmw=7.1, fam=0.83, mem=0.45),
        _bx("bird", "hoopoe", "bird", "Hoopoe", {"flightless": False, "continent": "europe"}, pmw=0.9, fam=0.19, mem=0.92),
        _bx("bird", "booby", "bird", "Blue-footed booby", {"flightless": False, "marine": True, "continent": "south america"}, pmw=2.6, fam=0.51, mem=0.78),
        _bx("plant", "wollemia", "plant", "Wollemi pine", {"tree": True, "continent": "oceania"}, pmw=0.5, fam=0.12, mem=0.93),
        _bx("plant", "mangrove", "plant", "Mangrove", {"tree": True, "marine": True}, pmw=8.2, fam=0.81, mem=0.44),
        _bx("plant", "morel", "plant", "Morel", {"fungus": True, "continent": "north america"}, pmw=2.8, fam=0.49, mem=0.77),
        _bx("plant", "chanterelle", "plant", "Chanterelle", {"fungus": True, "continent": "europe"}, pmw=2.1, fam=0.42, mem=0.81),
    ]
