"""Curated gemstones, igneous/metamorphic rocks, rare earth minerals, and crystals."""

from __future__ import annotations

from rare_signal.models_types import AliasRecord, CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


def _rock(
    cid: str,
    etype: str,
    name: str,
    rock_group: str,
    hardness: float,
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
        canonical_id=f"geo_rock:{cid}",
        display_name=name,
        normalized_name=fold_unicode(name),
        entity_type=etype,
        categories=("Science & Chemistry", "Geography"),
        aliases=tuple(recs),
        attributes={"group": rock_group.lower(), "mohs_hardness": hardness},
        corpus_frequency_pmw=pmw,
        contextual_familiarity=fam,
        editorial_memorability=mem,
        type_rarity=0.45,
        source_ref="ima-minerals-2026:gems",
        source_license="CC0-1.0",
        revision_id="rs-corpus-2026.12.05-r5",
    )


def load_earth_rocks_gemstones_entities() -> list[CanonicalEntity]:
    """Return curated igneous/metamorphic rocks and rare gemstones."""
    return [
        _rock("alexandrite", "gemstone", "Alexandrite", "chrysoberyl", 8.5, pmw=0.64, fam=0.21, mem=0.93),
        _rock("tanzanite", "gemstone", "Tanzanite", "zoisite", 6.5, pmw=0.88, fam=0.29, mem=0.91),
        _rock("benitoite", "gemstone", "Benitoite", "cyclosilicate", 6.2, pmw=0.14, fam=0.05, mem=0.98),
        _rock("painite", "gemstone", "Painite", "borate", 8.0, pmw=0.19, fam=0.07, mem=0.97),
        _rock("tsavorite", "gemstone", "Tsavorite", "garnet", 7.2, pmw=0.29, fam=0.10, mem=0.94),
        _rock("tourmaline", "gemstone", "Tourmaline", "borosilicate", 7.5, pmw=1.8, fam=0.47, mem=0.83),
        _rock("peridot", "gemstone", "Peridot (gem)", "olivine", 6.8, pmw=1.9, fam=0.51, mem=0.81),
        _rock("spinel", "gemstone", "Spinel", "oxide", 8.0, pmw=0.91, fam=0.27, mem=0.90),
        _rock("kunzite", "gemstone", "Kunzite", "spodumene", 6.8, pmw=0.38, fam=0.12, mem=0.92),
        _rock("lapis_lazuli", "gemstone", "Lapis Lazuli", "metamorphic", 5.5, pmw=2.4, fam=0.59, mem=0.84),
        _rock("obsidian", "rock", "Obsidian", "igneous", 5.5, pmw=5.2, fam=0.84, mem=0.49),
        _rock("pumice", "rock", "Pumice", "igneous", 6.0, pmw=2.9, fam=0.69, mem=0.68),
        _rock("pegmatite", "rock", "Pegmatite", "igneous", 6.5, pmw=0.62, fam=0.19, mem=0.91),
        _rock("kimberlite", "rock", "Kimberlite", "igneous", 5.5, pmw=0.71, fam=0.22, mem=0.93),
        _rock("komatiite", "rock", "Komatiite", "igneous", 5.0, pmw=0.18, fam=0.06, mem=0.96),
        _rock("gneiss", "rock", "Gneiss", "metamorphic", 6.5, pmw=1.7, fam=0.45, mem=0.87),
        _rock("schist", "rock", "Schist", "metamorphic", 4.5, pmw=1.5, fam=0.41, mem=0.86),
        _rock("eclogite", "rock", "Eclogite", "metamorphic", 6.8, pmw=0.24, fam=0.08, mem=0.95),
        _rock("travertine", "rock", "Travertine", "sedimentary", 4.5, pmw=1.9, fam=0.49, mem=0.80),
        _rock("dolostone", "rock", "Dolostone", "sedimentary", 3.8, pmw=0.44, fam=0.14, mem=0.90),
        _rock("chert", "rock", "Chert", "sedimentary", 7.0, pmw=0.95, fam=0.31, mem=0.88),
        _rock("arkose", "rock", "Arkose", "sedimentary", 6.2, pmw=0.26, fam=0.09, mem=0.94),
    ]
