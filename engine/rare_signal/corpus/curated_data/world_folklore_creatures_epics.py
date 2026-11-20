"""Curated mythological creatures, heroic epics, folkloric motifs, and cosmos deities."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _folk(
    cid: str,
    etype: str,
    name: str,
    tradition: str,
    domain: str,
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
        canonical_id=f"folk_myth:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Literature & Mythology",),
        aliases=tuple(recs),
        attributes={"tradition": tradition.lower(), "domain": domain.lower()},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.46,
        source_ref="thompson-motif-index-2026",
        source_license="CC-BY-4.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_world_folklore_creatures_entities() -> list[CanonicalEntity]:
    """Return curated mythological creatures, folkloric figures, and world deities."""
    return [
        _folk("quetzalcoatl_myth", "mythological_figure", "Quetzalcoatl", "Mesoamerican", "feathered_serpent", pmw=1.8, fam=0.51, mem=0.89),
        _folk("tezcatlipoca", "mythological_figure", "Tezcatlipoca", "Mesoamerican", "smoking_mirror", pmw=0.49, fam=0.16, mem=0.95),
        _folk("amaterasu", "mythological_figure", "Amaterasu", "Japanese", "solar_kami", pmw=1.6, fam=0.44, mem=0.89),
        _folk("susanoo", "mythological_figure", "Susanoo", "Japanese", "storm_kami", pmw=1.1, fam=0.33, mem=0.90),
        _folk("izanagi", "mythological_figure", "Izanagi", "Japanese", "creator_kami", pmw=0.94, fam=0.29, mem=0.91),
        _folk("cuchulainn", "mythological_figure", "Cu Chulainn", "Celtic", "ulster_hero", pmw=0.88, fam=0.28, mem=0.93, aliases=("Cú Chulainn",)),
        _folk("morrigan", "mythological_figure", "The Morrigan", "Celtic", "sovereignty", pmw=0.95, fam=0.31, mem=0.90, aliases=("Morrígan",)),
        _folk("brigid", "mythological_figure", "Brigid", "Celtic", "poetry_forge", pmw=1.2, fam=0.36, mem=0.87),
        _folk("inanna", "mythological_figure", "Inanna", "Mesopotamian", "venus_war", pmw=1.4, fam=0.41, mem=0.91, aliases=("Ishtar",)),
        _folk("enkidu", "mythological_figure", "Enkidu", "Mesopotamian", "wild_hero", pmw=1.3, fam=0.39, mem=0.90),
        _folk("marduk", "mythological_figure", "Marduk", "Mesopotamian", "babylon_patron", pmw=1.7, fam=0.46, mem=0.86),
        _folk("tiamat", "mythological_figure", "Tiamat", "Mesopotamian", "primordial_sea", pmw=1.5, fam=0.43, mem=0.89),
        _folk("simurgh", "myth_creature", "Simurgh", "Persian", "benevolent_bird", pmw=0.58, fam=0.18, mem=0.95),
        _folk("roc_bird", "myth_creature", "Roc", "Arabian", "giant_bird", pmw=0.82, fam=0.27, mem=0.91),
        _folk("kitsune", "myth_creature", "Kitsune", "Japanese", "fox_spirit", pmw=2.4, fam=0.59, mem=0.81),
        _folk("tanuki", "myth_creature", "Tanuki", "Japanese", "shapeshifter", pmw=1.5, fam=0.42, mem=0.88),
        _folk("kelpie", "myth_creature", "Kelpie", "Scottish", "water_horse", pmw=1.1, fam=0.35, mem=0.90),
        _folk("selkie", "myth_creature", "Selkie", "Orkney", "seal_folk", pmw=0.94, fam=0.31, mem=0.92),
        _folk("bunyip", "myth_creature", "Bunyip", "Australian Aboriginal", "billabong", pmw=0.72, fam=0.24, mem=0.93),
        _folk("qilin", "myth_creature", "Qilin", "Chinese", "auspicious_chimerid", pmw=0.86, fam=0.27, mem=0.92, aliases=("Kirin",)),
        _folk("garuda_myth", "myth_creature", "Garuda", "Hindu/Buddhist", "solar_eagle", pmw=1.9, fam=0.51, mem=0.85),
        _folk("ouroboros", "myth_creature", "Ouroboros", "Egyptian/Greek", "serpent_cycle", pmw=1.7, fam=0.48, mem=0.89),
    ]
